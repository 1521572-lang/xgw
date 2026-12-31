package net.xgw.android

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.util.concurrent.TimeUnit

/** Локальные процессы JVM на Linux, без VPN, Android SDK, адресов и рабочих конфигов. */
class ConfigCheckTest {
    private fun child(script: String): Process =
        ProcessBuilder("/bin/sh", "-c", script).redirectErrorStream(true).start()

    @Test(timeout = 5000) fun noOutputAndNoEof() {
        val process = child("exec sleep 60")
        try {
            assertTrue(checkConfigProcess(process, 200).isNotBlank())
            assertTrue(process.waitFor(2, TimeUnit.SECONDS))
            assertFalse(process.isAlive)
        } finally {
            process.destroyForcibly()
        }
    }

    @Test(timeout = 5000) fun keepsDrainingAfterOutputLimit() {
        val process = child("head -c 1048576 /dev/zero | tr '\\000' x; printf '\\nlast-error\\n' >&2; exit 7")
        val problem = checkConfigProcess(process, 3000)
        assertTrue(problem.endsWith("last-error"))
        assertTrue(problem.length < 400)
        assertEquals(7, process.exitValue())
    }

    @Test(timeout = 5000) fun successNeedsNoDiagnostic() {
        assertEquals("", checkConfigProcess(child("printf OK")))
    }

    @Test(timeout = 5000) fun interruptionReapsChildAndPreservesFlag() {
        val process = child("exec sleep 60")
        try {
            Thread.currentThread().interrupt()
            assertTrue(checkConfigProcess(process).isNotBlank())
            assertTrue(Thread.interrupted())
            assertTrue(process.waitFor(2, TimeUnit.SECONDS))
        } finally {
            Thread.interrupted()
            process.destroyForcibly()
        }
    }
}
