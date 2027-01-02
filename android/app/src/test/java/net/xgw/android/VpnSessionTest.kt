package net.xgw.android

import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.util.concurrent.CountDownLatch
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit

class VpnSessionTest {
    private val executor = Executors.newSingleThreadExecutor()
    private val lifecycle = VpnLifecycle(executor)
    private val busy = CountDownLatch(1)
    private fun CountDownLatch.ready() = await(3, TimeUnit.SECONDS)

    @After fun cleanup() {
        executor.shutdownNow()
        assertTrue(executor.awaitTermination(3, TimeUnit.SECONDS))
    }

    @Test(timeout = 8000) fun stopDoesNotWaitOnCallerAndNextStartWaitsForCleanup() {
        val caller = Thread.currentThread()
        val entered = CountDownLatch(1)
        val forced = CountDownLatch(1)
        val released = CountDownLatch(1)
        val order = mutableListOf<String>()
        val first = VpnSession(lifecycle, {
            order.add("term:$it:${Thread.currentThread() === caller}")
        }, {
            order.add("kill:$it")
            forced.countDown()
        }, graceMs = 50)
        first.start(busy::countDown) {
            it.started(41)
            entered.countDown()
            forced.ready()
            it.exited()
            order.add("close")
        }
        assertTrue(entered.ready())
        first.shutdown()
        val second = VpnSession(lifecycle, {}, {})
        second.start(busy::countDown) {
            order.add("start")
            released.countDown()
        }
        assertTrue(released.ready())
        assertEquals(1L, busy.count)
        assertEquals(listOf("term:41:false", "kill:41", "close", "start"), order)
        second.shutdown()
    }

    @Test(timeout = 8000) fun stopDuringLaunchAndDuringBackoff() {
        val entered = CountDownLatch(1)
        val proceed = CountDownLatch(1)
        val signalled = CountDownLatch(1)
        val finished = CountDownLatch(1)
        val session = VpnSession(lifecycle, {}, { if (it == 42) signalled.countDown() })
        session.start(busy::countDown) {
            entered.countDown()
            proceed.ready()
            it.started(42)
            it.pause(60_000)
            it.exited()
            finished.countDown()
        }
        assertTrue(entered.ready())
        session.shutdown()
        proceed.countDown()
        assertTrue(signalled.ready())
        assertTrue(finished.ready())
    }

    @Test(timeout = 8000) fun refusesAnotherStartWhileTheOldWorkerStillOwnsResources() {
        val entered = CountDownLatch(1)
        val release = CountDownLatch(1)
        val started = CountDownLatch(1)
        val first = VpnSession(lifecycle, {}, {}, graceMs = 10)
        first.start(busy::countDown) {
            it.started(41)
            entered.countDown()
            release.await(6, TimeUnit.SECONDS)
            it.exited()
        }
        try {
            assertTrue(entered.ready())
            first.shutdown()
            val next = VpnSession(lifecycle, {}, {})
            next.start(busy::countDown) { started.countDown() }
            assertTrue(busy.ready())
            assertEquals(1L, started.count)
        } finally {
            release.countDown()
        }
    }

    @Test(timeout = 8000) fun queuedStopCancelsLaunch() {
        val gate = CountDownLatch(1)
        val started = CountDownLatch(1)
        executor.execute { gate.ready() }
        val session = VpnSession(lifecycle, {}, {})
        session.start(busy::countDown) { started.countDown() }
        session.shutdown()
        gate.countDown()
        executor.submit {}.get(3, TimeUnit.SECONDS)
        assertEquals(1L, started.count)
        assertTrue(session.stopping)
    }

    @Test(timeout = 8000) fun reloadStopsOnlyItsOwnRunningChildOnce() {
        val entered = CountDownLatch(1)
        val signals = mutableListOf<Int>()
        val session = VpnSession(lifecycle, { signals.add(it) }, {})
        session.start(busy::countDown) {
            it.started(7)
            entered.countDown()
            it.pause(60_000)
        }
        assertTrue(entered.ready())
        session.reload()
        session.reload()
        executor.submit {}.get(3, TimeUnit.SECONDS)
        session.exited()
        assertTrue(session.wasReloaded())
        assertFalse(session.wasReloaded())
        session.shutdown()
        executor.submit {}.get(3, TimeUnit.SECONDS)
        assertEquals(listOf(7), signals)
    }
}
