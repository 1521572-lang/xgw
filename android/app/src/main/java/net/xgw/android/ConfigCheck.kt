package net.xgw.android

import java.io.File
import java.io.IOException
import java.util.concurrent.TimeUnit
import kotlin.concurrent.thread

/** Проверяем именно те байты, которые попадут в config.json. Временный файл
 * рядом с конфигом позволяет заменить его одним переименованием. */
internal fun saveCheckedConfig(config: File, text: String, validate: (File) -> String): String {
    val part = File.createTempFile("config-", ".json", config.parentFile)
    try {
        part.writeText(text)
        val problem = validate(part)
        if (problem.isNotEmpty()) return problem
        return if (part.renameTo(config)) "" else "конфиг не сохранён"
    } finally {
        part.delete()
    }
}

/** Пустой ответ означает успех. Ожидание ядра не зависит от EOF в канале диагностики. */
internal fun checkConfigProcess(process: Process, timeoutMs: Long = 30_000): String {
    val limit = 4096
    val tail = StringBuilder(limit)
    try {
        val drain = thread(name = "xray-check-output", isDaemon = true) {
            try {
                process.inputStream.reader(Charsets.UTF_8).use { input ->
                    val chunk = CharArray(2048)
                    while (true) {
                        val count = input.read(chunk)
                        if (count < 0) break
                        synchronized(tail) {
                            tail.append(chunk, 0, count)
                            if (tail.length > limit) tail.delete(0, tail.length - limit)
                        }
                    }
                }
            } catch (_: IOException) {
                // Закрытый канал после остановки: результат определяет код выхода.
            }
        }
        if (!process.waitFor(timeoutMs, TimeUnit.MILLISECONDS)) {
            return "Xray не проверил конфиг за ${timeoutMs / 1000} с"
        }
        val code = process.exitValue()
        if (code == 0) return ""
        // Канал мог остаться у потомка. Диагностика не должна задерживать ответ.
        drain.join(250)
        val output = synchronized(tail) { tail.toString() }
        val line = output.lineSequence().lastOrNull { it.isNotBlank() } ?: "код $code"
        return "Xray не принял конфиг шлюза: ${line.take(300)}"
    } catch (_: InterruptedException) {
        Thread.currentThread().interrupt()
        return "Проверка конфига прервана"
    } finally {
        if (process.isAlive) process.destroyForcibly()
    }
}
