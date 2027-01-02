package net.xgw.android

import java.util.concurrent.CountDownLatch
import java.util.concurrent.Executor
import java.util.concurrent.TimeUnit

/** Одна очередь для всех экземпляров службы. Даже зависший старый поток не удерживает очередь. */
internal class VpnLifecycle(private val executor: Executor) : Executor by executor {
    private var previous: Thread? = null

    fun launch(busy: () -> Unit, work: () -> Unit): Thread? {
        if (previous?.isAlive == true) {
            busy()
            return null
        }
        return Thread({ work() }, "xray").also {
            it.start()
            previous = it
        }
    }
}

/** Один запуск владеет своим TUN и дочерним процессом. Поля соседних запусков не пересекаются. */
internal class VpnSession(
    private val lifecycle: VpnLifecycle,
    private val terminate: (Int) -> Unit,
    private val force: (Int) -> Unit,
    private val graceMs: Long = 3_000,
) {
    private val stop = CountDownLatch(1)
    val stopping: Boolean get() = stop.count == 0L
    private var pid = 0
    private var launching = false
    private var reloading = false
    private var runner: Thread? = null // только в последовательной очереди lifecycle

    fun start(busy: () -> Unit, work: (VpnSession) -> Unit) {
        lifecycle.execute {
            if (!stopping) runner = lifecycle.launch(busy) { work(this) }
        }
    }

    /** До чтения метаданных: с этого момента текущий запуск уже может взять старый файл. */
    @Synchronized fun beginLaunch(): Boolean {
        if (stopping) return false
        launching = true
        return true
    }

    /** Пока Native.start возвращал pid, мог прийти STOP или новый проверенный конфиг. */
    @Synchronized fun started(child: Int): Boolean {
        launching = false
        pid = child
        when {
            stopping -> force(child)
            reloading -> terminate(child)
            else -> return true
        }
        return false
    }

    @Synchronized fun exited() {
        pid = 0
    }

    @Synchronized fun wasReloaded(): Boolean = reloading.also { reloading = false }

    fun pause(delayMs: Long) {
        stop.await(delayMs, TimeUnit.MILLISECONDS)
    }

    fun reload() {
        lifecycle.execute {
            synchronized(this) {
                // Между попытками следующий запуск и так прочитает новый файл.
                if (!stopping && (launching || pid > 0) && !reloading) {
                    reloading = true
                    if (pid > 0) terminate(pid)
                }
            }
        }
    }

    /** Вызывается с main. Сигнал, ожидание и принудительная остановка остаются в очереди. */
    fun shutdown() {
        stop.countDown()
        lifecycle.execute {
            val thread = runner ?: return@execute
            synchronized(this) {
                if (pid > 0) terminate(pid)
            }
            thread.join(graceMs)
            if (thread.isAlive) {
                synchronized(this) {
                    if (pid > 0) force(pid)
                }
                thread.join(500)
                // Пока старый поток не освободил TUN, launch отклонит следующий START.
            }
            runner = null
        }
    }
}
