package net.xgw.android

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertThrows
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder
import java.io.File
import java.io.IOException
import java.util.concurrent.TimeUnit

/** Локальные процессы JVM на Linux, без VPN, Android SDK, адресов и рабочих конфигов. */
class ConfigCheckTest {
    private fun child(script: String): Process =
        ProcessBuilder("/bin/sh", "-c", script).redirectErrorStream(true).start()

    @get:Rule val folder = TemporaryFolder()

    private fun previousConfig() = folder.newFile("config.json").apply { writeText("old") }

    private fun assertOnlyConfig(config: File, expected: String) {
        assertEquals(expected, config.readText())
        assertEquals(listOf("config.json"), folder.root.list()?.toList())
    }

    @Test fun replacesOnlyTheValidatedFile() {
        val config = previousConfig()
        val text = """{"name":"новый"}"""
        val result = saveCheckedConfig(config, text) { part ->
            assertEquals(folder.root, part.parentFile)
            assertFalse(part == config)
            assertEquals("old", config.readText())
            assertEquals(text, part.readText())
            ""
        }
        assertEquals("", result)
        assertOnlyConfig(config, text)
    }

    @Test(timeout = 5000) fun rejectedConfigKeepsPreviousFile() {
        val config = previousConfig()
        val result = saveCheckedConfig(config, "bad") {
            checkConfigProcess(child("printf rejected >&2; exit 7"))
        }
        assertTrue(result.endsWith("rejected"))
        assertOnlyConfig(config, "old")
    }

    @Test(timeout = 5000) fun timeoutKeepsPreviousFile() {
        val config = previousConfig()
        val result = saveCheckedConfig(config, "slow") {
            checkConfigProcess(child("exec sleep 60"), 200)
        }
        assertTrue(result.isNotBlank())
        assertOnlyConfig(config, "old")
    }

    @Test(timeout = 5000) fun interruptionKeepsPreviousFile() {
        val config = previousConfig()
        val process = child("exec sleep 60")
        try {
            val result = saveCheckedConfig(config, "interrupted") {
                Thread.currentThread().interrupt()
                checkConfigProcess(process)
            }
            assertTrue(Thread.interrupted())
            assertTrue(result.isNotBlank())
            assertOnlyConfig(config, "old")
        } finally {
            Thread.interrupted()
            process.destroyForcibly()
        }
    }

    @Test fun startFailureCleansTemporaryFile() {
        val config = previousConfig()
        assertThrows(IOException::class.java) {
            saveCheckedConfig(config, "unavailable") { throw IOException("could not start") }
        }
        assertOnlyConfig(config, "old")
    }

    @Test fun failedRenameCleansTemporaryFile() {
        val target = folder.newFolder("config.json")
        assertTrue(saveCheckedConfig(target, "new") { "" }.isNotBlank())
        assertTrue(target.isDirectory)
        assertEquals(listOf("config.json"), folder.root.list()?.toList())
    }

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
