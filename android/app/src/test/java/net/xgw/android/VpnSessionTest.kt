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

    @Test(timeout = 8000) fun reloadDuringNativeStartRetiresLateChildOnce() {
        val signals = mutableListOf<Int>()
        val session = VpnSession(lifecycle, { signals.add(it) }, {})
        assertTrue(session.beginLaunch())
        session.reload()
        session.reload()
        executor.submit {}.get(3, TimeUnit.SECONDS)
        assertTrue(signals.isEmpty())
        assertFalse(session.started(71))
        assertEquals(listOf(71), signals)
        session.exited()
        assertTrue(session.wasReloaded())
        assertFalse(session.wasReloaded())
        assertTrue(session.beginLaunch())
        assertTrue(session.started(72))
        session.exited()
        assertFalse(session.wasReloaded())
        assertEquals(listOf(71), signals)
    }

    @Test(timeout = 8000) fun reloadBeforeLaunchAndBetweenAttemptsNeedsNoSignal() {
        val signals = mutableListOf<Int>()
        val session = VpnSession(lifecycle, { signals.add(it) }, {})
        for (child in listOf(81, 82)) {
            session.reload()
            executor.submit {}.get(3, TimeUnit.SECONDS)
            assertTrue(session.beginLaunch())
            assertTrue(session.started(child))
            session.exited()
            assertFalse(session.wasReloaded())
        }
        assertTrue(signals.isEmpty())
    }

    @Test(timeout = 8000) fun stopWinsOverReloadDuringLaunch() {
        val signals = mutableListOf<String>()
        val session = VpnSession(lifecycle, { signals.add("term:$it") }, { signals.add("kill:$it") })
        assertTrue(session.beginLaunch())
        session.reload()
        executor.submit {}.get(3, TimeUnit.SECONDS)
        session.shutdown()
        assertFalse(session.started(91))
        session.exited()
        assertFalse(session.beginLaunch())
        assertEquals(listOf("kill:91"), signals)
    }

    @Test(timeout = 8000) fun lateReloadDoesNotSignalAnotherSession() {
        val signals = mutableListOf<Int>()
        val previous = VpnSession(lifecycle, { signals.add(it) }, {})
        assertTrue(previous.beginLaunch())
        assertTrue(previous.started(101))
        previous.exited()
        previous.shutdown()
        val next = VpnSession(lifecycle, { signals.add(it) }, {})
        assertTrue(next.beginLaunch())
        previous.reload()
        executor.submit {}.get(3, TimeUnit.SECONDS)
        assertTrue(next.started(101))
        assertFalse(next.wasReloaded())
        next.exited()
        assertTrue(signals.isEmpty())
    }

    @Test(timeout = 8000) fun repeatedUpdatesDuringRestartRetireEachObsoleteChildOnce() {
        val signals = mutableListOf<Int>()
        val session = VpnSession(lifecycle, { signals.add(it) }, {})
        for (child in listOf(111, 112)) {
            assertTrue(session.beginLaunch())
            session.reload()
            executor.submit {}.get(3, TimeUnit.SECONDS)
            assertFalse(session.started(child))
            session.reload()
            executor.submit {}.get(3, TimeUnit.SECONDS)
            session.exited()
            assertTrue(session.wasReloaded())
        }
        assertTrue(session.beginLaunch())
        assertTrue(session.started(113))
        session.exited()
        assertFalse(session.wasReloaded())
        assertEquals(listOf(111, 112), signals)
    }

    @Test(timeout = 8000) fun backgroundSaveWhileWorkerIsStartingReachesNextLaunch() {
        val readingOld = CountDownLatch(1)
        val releaseStart = CountDownLatch(1)
        val ready = CountDownLatch(1)
        val signals = mutableListOf<Int>()
        val published = mutableListOf<Int>()
        val session = VpnSession(lifecycle, { signals.add(it) }, {})
        try {
            session.start(busy::countDown) {
                if (!it.beginLaunch()) return@start
                readingOld.countDown()
                if (!releaseStart.ready()) return@start
                if (it.started(121)) published.add(121)
                it.exited()
                if (!it.wasReloaded() || !it.beginLaunch()) return@start
                if (it.started(122)) published.add(122)
                ready.countDown()
                it.pause(60_000)
                it.exited()
            }
            assertTrue(readingOld.ready())
            session.reload()
            executor.submit {}.get(3, TimeUnit.SECONDS)
            releaseStart.countDown()
            assertTrue(ready.ready())
            assertEquals(listOf(121), signals)
            assertEquals(listOf(122), published)
        } finally {
            releaseStart.countDown()
            session.shutdown()
            executor.submit {}.get(3, TimeUnit.SECONDS)
        }
    }
}
