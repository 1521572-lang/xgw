package net.xgw.android

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.net.VpnService
import android.os.Handler
import android.os.Looper
import android.os.ParcelFileDescriptor
import android.os.SystemClock
import org.json.JSONObject
import java.util.concurrent.Executors

/**
 * VPN телефона (А3): интерфейс VpnService, весь трафик телефона — в Xray, запущенный
 * отдельным процессом с дескриптором интерфейса (Native, xgwrun.c). Само приложение
 * исключено из своего VPN: его запросы к шлюзу (Funnel) и соединения Xray с серверами идут
 * напрямую — процесс Xray работает под тем же пользователем Android.
 *
 * Xray завершился сам — перезапуск (до трёх раз подряд); не поднялся — VPN выключается с
 * уведомлением: пока интерфейс открыт, а Xray нет, у телефона нет интернета.
 */
class XgwVpn : VpnService() {
    companion object {
        const val START = "net.xgw.android.vpn.START"
        const val STOP = "net.xgw.android.vpn.STOP"
        const val RELOAD = "net.xgw.android.vpn.RELOAD"
        private const val CHANNEL = "vpn"
        private const val NOTE = 1
        private const val ADDRESS = "10.233.233.1"
        private const val DNS = "10.233.233.2"
        private const val ADDRESS6 = "fd00:7867:7767::1"
        private const val RESTARTS = 3
        // Очередь общая даже при пересоздании службы между STOP и START.
        private val lifecycle = VpnLifecycle(Executors.newSingleThreadExecutor { Thread(it, "vpn-lifecycle") })
        const val REVOKED = "Android отдал VPN другому приложению (например, Tailscale) или его " +
            "выключили в настройках Android"

        /** Состояние для экрана: off, starting, on, error. */
        @Volatile var state: String = "off"
            private set
        @Volatile var detail: String = ""
            private set
        @Volatile var since: Long = 0L
            private set

        fun snapshot(): JSONObject = JSONObject().put("state", state).put("detail", detail).put("since", since)

        fun send(context: Context, action: String) {
            val intent = Intent(context, XgwVpn::class.java).setAction(action)
            if (action == START) context.startForegroundService(intent) else context.startService(intent)
        }

        private fun mark(value: String, text: String = "") {
            if (value != state) since = System.currentTimeMillis()
            state = value
            detail = text
        }
    }

    private lateinit var xray: PhoneXray
    private val ui = Handler(Looper.getMainLooper())
    @Volatile private var active: VpnSession? = null

    override fun onCreate() {
        super.onCreate()
        xray = PhoneXray(this)
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        when (intent?.action) {
            STOP -> {
                shutdown("off", "")
                return START_NOT_STICKY
            }
            RELOAD -> {
                // Запоздалое обновление после STOP не должно оживлять службу.
                val session = active
                if (session == null) {
                    stopSelfResult(startId)
                    return START_NOT_STICKY
                }
                session.reload()
                return START_STICKY
            }
        }
        // START из приложения или запуск системой («VPN всегда», после перезагрузки).
        if (active != null) return START_STICKY
        foreground("Включаю VPN…")
        clearError()
        mark("starting", "Запускаю Xray…")
        val session = VpnSession(lifecycle, { Native.stop(it) }, { android.os.Process.killProcess(it) })
        active = session
        session.start(
            busy = { fail(session, "Предыдущий VPN ещё останавливается. Повторите включение позже") },
            work = { runSession(it) },
        )
        return START_STICKY
    }

    override fun onRevoke() {
        // Android держит один VPN: его забрало другое приложение (чаще всего Tailscale — он сам
        // переподключается при смене сети) или VPN выключили в настройках Android.
        val revoked = active
        ui.post {
            if (revoked != null && active === revoked) {
                shutdown("off", REVOKED)
                notifyError(REVOKED)
            }
        }
    }

    override fun onDestroy() {
        if (active != null) shutdown("off", "")
        super.onDestroy()
    }

    private fun runSession(session: VpnSession) {
        try {
            if (xray.info() == null) {
                fail(session, "Нет списка серверов: откройте приложение, пока есть связь со шлюзом")
                return
            }
            xray.prepare()
            if (session.stopping) return
            val tun = establish()
            if (tun == null) {
                fail(session, "Android не дал разрешения на VPN: включите VPN в приложении ещё раз")
                return
            }
            tun.use { loop(session, it.fd) }
        } catch (exc: Exception) {
            fail(session, exc.message ?: exc.javaClass.simpleName)
        }
    }

    private fun establish(): ParcelFileDescriptor? {
        val builder = Builder()
            .setSession("XGW")
            .setMtu(1500)
            .addAddress(ADDRESS, 30)
            .addRoute("0.0.0.0", 0)
            .addAddress(ADDRESS6, 126)
            .addRoute("::", 0)
            .addDnsServer(DNS)
            .addDisallowedApplication(packageName)
            .setConfigureIntent(screen())
        builder.setUnderlyingNetworks(null)
        return builder.establish()
    }

    /** Поток Xray: запуск, ожидание, перезапуск. PR_SET_PDEATHSIG в xgwrun.c — к этому потоку. */
    private fun loop(session: VpnSession, fd: Int) {
        var failures = 0
        while (session.beginLaunch()) {
            val started = SystemClock.elapsedRealtime()
            val servers = xray.info()?.optInt("servers") ?: 0
            val argv = arrayOf(xray.exe, "run", "-config", xray.config.path)
            val child = Native.start(argv, xray.env(), fd, xray.log.path)
            if (child < 0) {
                fail(session, "Xray не запустился (ошибка ${-child})")
                return
            }
            // Устаревший процесс тоже надо дождаться, но показывать его включённым нельзя.
            if (session.started(child)) publish(session, "on", "", servers)
            val code = try {
                Native.waitFor(child)
            } finally {
                session.exited()
            }
            if (session.stopping) break
            if (session.wasReloaded()) {
                publish(session, "starting", "Новый список серверов — перезапускаю Xray…")
                continue
            }
            if (SystemClock.elapsedRealtime() - started > 60_000) failures = 0
            failures += 1
            val why = if (code > 128) "остановлен (сигнал ${code - 128})" else "завершился (код $code)"
            if (failures > RESTARTS) {
                val errors = xray.errors()
                fail(session, "Xray $why ${RESTARTS + 1} раза подряд — VPN выключен, чтобы телефон не остался " +
                    "без интернета" + if (errors.isNotEmpty()) ". Xray: $errors" else "")
                return
            }
            publish(session, "starting", "Xray $why — перезапускаю…")
            session.pause(2_000L * failures)
        }
    }

    private fun publish(session: VpnSession, value: String, text: String, servers: Int = 0) {
        ui.post {
            if (active === session) {
                mark(value, text)
                if (value == "on") channel().notify(NOTE, note("Включён: серверов $servers", true))
            }
        }
    }

    private fun fail(session: VpnSession, text: String) {
        ui.post { if (active === session) shutdown("error", text) }
    }

    private fun shutdown(value: String, text: String) {
        val session = active
        active = null
        session?.shutdown()
        mark(value, text)
        stopForeground(STOP_FOREGROUND_REMOVE)
        if (value == "error") notifyError(text)
        stopSelf()
    }

    private fun screen(): PendingIntent = PendingIntent.getActivity(
        this, 0, Intent(this, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE,
    )

    private fun channel(): NotificationManager {
        val manager = getSystemService(NotificationManager::class.java)
        if (manager.getNotificationChannel(CHANNEL) == null) {
            manager.createNotificationChannel(
                NotificationChannel(CHANNEL, "VPN XGW", NotificationManager.IMPORTANCE_LOW),
            )
        }
        return manager
    }

    private fun note(text: String, ongoing: Boolean): Notification {
        channel()
        val builder = Notification.Builder(this, CHANNEL)
            .setSmallIcon(R.drawable.ic_vpn)
            .setContentTitle("VPN XGW")
            .setContentText(text)
            .setContentIntent(screen())
            .setOngoing(ongoing)
        if (ongoing) {
            val off = PendingIntent.getService(
                this, 1, Intent(this, XgwVpn::class.java).setAction(STOP), PendingIntent.FLAG_IMMUTABLE,
            )
            builder.addAction(Notification.Action.Builder(null, "Выключить", off).build())
        }
        return builder.build()
    }

    private fun foreground(text: String) {
        startForeground(NOTE, note(text, true), ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE)
    }

    private fun notifyError(text: String) {
        channel().notify(NOTE + 1, note("VPN выключен: $text", false))
    }

    /** Новое включение — прежнее «VPN выключен: …» больше не нужно. */
    private fun clearError() {
        channel().cancel(NOTE + 1)
    }
}
