package org.pss.stremio.tv

import org.junit.Assert.*
import org.junit.Test
import java.time.Instant
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicReference

class SessionBoundCanonicalWatchedAccountAdapterTest {
    private val videos = mutableListOf(
        CanonicalEpisode("s1e1", 1, 1, "2025-01-01T00:00:00Z"),
        CanonicalEpisode("s1e2", 1, 2, "2025-02-01T00:00:00Z")
    )
    private val storyOrder = mutableListOf("s1e1", "s1e2")
    private val watchedIds = mutableListOf("s1e1")

    private fun snapshot() = SeriesAccountSnapshot(
        accountFingerprint = "e42d7e53410d2b56b8b2845d4b72f636525398936628d9dc57b1bd05e70991db",
        libraryItemFingerprint = "eedcc034ebb7fa577dc44f97629720b47f3f6882727a8b3b0215aa5e5dd35f3a",
        seriesId = "series",
        readyMetaId = "series",
        metaReady = true,
        libraryReady = true,
        videos = videos,
        storyOrder = storyOrder,
        storyOrderVersion = 1,
        now = Instant.parse("2026-10-28T03:00:00Z")
    )

    private inner class Host : CanonicalWatchedAccountHostPort {
        var epoch = 7L
        var observedEpoch = 7L
        var value = snapshot()
        var rejectDispatch = false
        var throwObserve = false
        var throwDispatch = false
        var incrementEpochOnDispatch = false
        var mutateSnapshotOnDispatch = false
        var mutateWatchedOnDispatch = false
        var mutateResumeOnDispatch = false
        var dispatchEntered: CountDownLatch? = null
        var dispatchRelease: CountDownLatch? = null
        var epochSequence = ArrayDeque<Long>()
        var epochReads = 0
        var observeCalls = 0
        var resumeVideoId: String? = "s1e2"
        var resumeTimeOffset = 42_000L
        val sent = mutableListOf<Map<String, Any>>()
        val dispatchedEpochs = mutableListOf<Long>()
        val dispatchedExpectations = mutableListOf<CanonicalWatchedDispatchExpectation>()

        override fun sessionEpoch(): Long {
            epochReads += 1
            return if (epochSequence.isEmpty()) epoch else epochSequence.removeFirst()
        }

        override fun observe(): CanonicalWatchedAccountObservation? {
            observeCalls += 1
            if (throwObserve) throw IllegalStateException("bounded test")
            return CanonicalWatchedAccountObservation(
                observedEpoch,
                value,
                watchedIds,
                resumeVideoId,
                resumeTimeOffset
            )
        }

        override fun dispatchTitleWatched(
            expected: CanonicalWatchedDispatchExpectation,
            message: Map<String, Any>
        ): Boolean {
            dispatchedExpectations.add(expected)
            dispatchedEpochs.add(expected.sessionEpoch)
            if (mutateSnapshotOnDispatch) {
                value = value.copy(libraryItemFingerprint = "c42d7e53410d2b56b8b2845d4b72f636525398936628d9dc57b1bd05e70991db")
            }
            if (mutateWatchedOnDispatch && "s1e2" !in watchedIds) watchedIds.add("s1e2")
            if (mutateResumeOnDispatch) resumeTimeOffset += 1L
            if (expected.sessionEpoch != epoch ||
                expected.snapshot != value ||
                expected.readback != currentReadback()
            ) return false
            if (throwDispatch) throw IllegalStateException("bounded test")
            dispatchEntered?.countDown()
            dispatchRelease?.await(5, TimeUnit.SECONDS)
            sent.add(message)
            if (incrementEpochOnDispatch) epoch += 1
            return !rejectDispatch
        }

        private fun currentReadback() = CanonicalWatchedStateReadback(
            accountFingerprint = value.accountFingerprint,
            libraryItemFingerprint = value.libraryItemFingerprint,
            seriesId = value.seriesId,
            watchedVideoIds = watchedIds.toList(),
            resumeVideoId = resumeVideoId,
            resumeTimeOffset = resumeTimeOffset
        )
    }

    private fun seriesCommand(watched: Boolean = true): Map<String, Any> =
        mapOf("action" to "MetaDetails", "args" to
            mapOf("action" to "MarkAsWatched", "args" to watched))

    private fun seasonCommand(season: Int, watched: Boolean): Map<String, Any> =
        mapOf("action" to "MetaDetails", "args" to
            mapOf("action" to "MarkSeasonAsWatched", "args" to listOf(season, watched)))

    @Test fun detachesSnapshotAndWatchedIdsFromHostCollections() {
        val host = Host()
        val adapter = SessionBoundCanonicalWatchedAccountAdapter(host)

        val detachedSnapshot = adapter.currentSnapshot()!!
        val detachedReadback = adapter.currentWatchedState()!!
        videos.add(CanonicalEpisode("s1e3", 1, 3, "2025-03-01T00:00:00Z"))
        storyOrder.add("s1e3")
        watchedIds.add("s1e2")

        assertEquals(listOf("s1e1", "s1e2"), detachedSnapshot.videos.map { it.id })
        assertEquals(listOf("s1e1", "s1e2"), detachedSnapshot.storyOrder)
        assertEquals(listOf("s1e1"), detachedReadback.watchedVideoIds)
        assertEquals("s1e2", detachedReadback.resumeVideoId)
        assertEquals(42_000L, detachedReadback.resumeTimeOffset)
    }

    @Test fun detachedDispatchCollectionsRejectJvmMutationWithoutCorruptingLease() {
        val host = Host()
        val adapter = SessionBoundCanonicalWatchedAccountAdapter(host)

        val detachedSnapshot = adapter.currentSnapshot()!!
        assertThrows(UnsupportedOperationException::class.java) {
            (detachedSnapshot.videos as MutableList<CanonicalEpisode>).add(
                CanonicalEpisode("forged", 1, 99, "2025-03-01T00:00:00Z")
            )
        }
        assertThrows(UnsupportedOperationException::class.java) {
            (detachedSnapshot.storyOrder as MutableList<String>).add("forged")
        }

        val detachedReadback = adapter.currentWatchedState()!!
        assertThrows(UnsupportedOperationException::class.java) {
            (detachedReadback.watchedVideoIds as MutableList<String>).add("forged")
        }

        assertTrue(adapter.dispatch(seriesCommand()))
        assertEquals(1, host.sent.size)
    }

    @Test fun malformedResumeReadbackFailsClosedBeforeDispatch() {
        val host = Host()
        val adapter = SessionBoundCanonicalWatchedAccountAdapter(host)

        host.resumeVideoId = ""
        assertNull(adapter.currentSnapshot())
        host.resumeVideoId = "s1e2"
        host.resumeTimeOffset = -1L
        assertNull(adapter.currentSnapshot())
        host.resumeVideoId = null
        host.resumeTimeOffset = 42_000L
        assertNull(adapter.currentSnapshot())
        assertFalse(adapter.dispatch(seriesCommand()))
        assertEquals(0, host.dispatchedEpochs.size)

        host.resumeTimeOffset = 0L
        assertNotNull(adapter.currentSnapshot())
        val emptyHistory = adapter.currentWatchedState()!!
        assertNull(emptyHistory.resumeVideoId)
        assertEquals(0L, emptyHistory.resumeTimeOffset)
    }

    @Test fun canonicalReadbackRefreshRebindsDispatchLeaseToLatestState() {
        val host = Host()
        val adapter = SessionBoundCanonicalWatchedAccountAdapter(host)
        assertNotNull(adapter.currentSnapshot())

        watchedIds.add("s1e2")
        host.resumeTimeOffset = 21_000L
        val refreshed = adapter.currentWatchedState()!!
        assertEquals(listOf("s1e1", "s1e2"), refreshed.watchedVideoIds)
        assertEquals("s1e2", refreshed.resumeVideoId)
        assertEquals(21_000L, refreshed.resumeTimeOffset)

        assertTrue(adapter.dispatch(seriesCommand()))
        assertEquals(1, host.dispatchedEpochs.size)
    }

    @Test fun watchedOrResumeDriftAfterReadbackRefusesBeforeHostDispatch() {
        val host = Host()
        val adapter = SessionBoundCanonicalWatchedAccountAdapter(host)

        assertNotNull(adapter.currentSnapshot())
        assertNotNull(adapter.currentWatchedState())
        watchedIds.add("s1e2")
        assertFalse(adapter.dispatch(seriesCommand()))

        watchedIds.remove("s1e2")
        assertNotNull(adapter.currentSnapshot())
        assertNotNull(adapter.currentWatchedState())
        host.resumeTimeOffset = 0L
        assertFalse(adapter.dispatch(seriesCommand()))

        host.resumeTimeOffset = 42_000L
        assertNotNull(adapter.currentSnapshot())
        assertNotNull(adapter.currentWatchedState())
        host.resumeVideoId = "s1e1"
        assertFalse(adapter.dispatch(seriesCommand()))

        assertEquals(0, host.dispatchedEpochs.size)
        assertEquals(0, host.sent.size)
    }

    @Test fun atomicHostExpectationRejectsSameEpochCallbackBoundaryDrift() {
        val metadataHost = Host().apply { mutateSnapshotOnDispatch = true }
        val metadataAdapter = SessionBoundCanonicalWatchedAccountAdapter(metadataHost)
        assertNotNull(metadataAdapter.currentSnapshot())
        assertNotNull(metadataAdapter.currentWatchedState())
        assertFalse(metadataAdapter.dispatch(seriesCommand()))
        assertEquals(1, metadataHost.dispatchedExpectations.size)
        assertEquals(0, metadataHost.sent.size)

        val watchedHost = Host().apply { mutateWatchedOnDispatch = true }
        val watchedAdapter = SessionBoundCanonicalWatchedAccountAdapter(watchedHost)
        assertNotNull(watchedAdapter.currentSnapshot())
        assertNotNull(watchedAdapter.currentWatchedState())
        assertFalse(watchedAdapter.dispatch(seriesCommand()))
        assertEquals(1, watchedHost.dispatchedExpectations.size)
        assertEquals(0, watchedHost.sent.size)

        val resumeHost = Host().apply { mutateResumeOnDispatch = true }
        val resumeAdapter = SessionBoundCanonicalWatchedAccountAdapter(resumeHost)
        assertNotNull(resumeAdapter.currentSnapshot())
        assertNotNull(resumeAdapter.currentWatchedState())
        assertFalse(resumeAdapter.dispatch(seriesCommand()))
        assertEquals(1, resumeHost.dispatchedExpectations.size)
        assertEquals(0, resumeHost.sent.size)
    }

    @Test fun watchedReadbackRequiresMatchingObservedSnapshot() {
        val host = Host()
        val adapter = SessionBoundCanonicalWatchedAccountAdapter(host)
        assertNull(adapter.currentWatchedState())
        assertNotNull(adapter.currentSnapshot())

        host.value = host.value.copy(libraryItemFingerprint = "c42d7e53410d2b56b8b2845d4b72f636525398936628d9dc57b1bd05e70991db")
        assertNull(adapter.currentWatchedState())

        assertNotNull(adapter.currentSnapshot())
        assertNotNull(adapter.currentWatchedState())
    }

    @Test fun failedSnapshotRefreshCannotReviveEarlierLease() {
        val host = Host()
        val adapter = SessionBoundCanonicalWatchedAccountAdapter(host)
        assertNotNull(adapter.currentSnapshot())

        host.throwObserve = true
        assertNull(adapter.currentSnapshot())
        host.throwObserve = false
        assertFalse(adapter.dispatch(seriesCommand()))
        assertEquals(0, host.dispatchedEpochs.size)

        assertNotNull(adapter.currentSnapshot())
        assertTrue(adapter.dispatch(seriesCommand()))
    }

    @Test fun mismatchedReadbackCannotReviveEarlierLeaseAfterIdentityAba() {
        val host = Host()
        val adapter = SessionBoundCanonicalWatchedAccountAdapter(host)
        val original = host.value
        assertNotNull(adapter.currentSnapshot())

        host.value = original.copy(libraryItemFingerprint = "c42d7e53410d2b56b8b2845d4b72f636525398936628d9dc57b1bd05e70991db")
        assertNull(adapter.currentWatchedState())
        host.value = original
        assertFalse(adapter.dispatch(seriesCommand()))
        assertEquals(0, host.dispatchedEpochs.size)

        assertNotNull(adapter.currentSnapshot())
        assertTrue(adapter.dispatch(seriesCommand()))
    }

    @Test fun failedDispatchPreconditionsConsumeLeaseBeforeIdentityAba() {
        val host = Host()
        val adapter = SessionBoundCanonicalWatchedAccountAdapter(host)
        val original = host.value
        assertNotNull(adapter.currentSnapshot())

        host.value = original.copy(libraryItemFingerprint = "c42d7e53410d2b56b8b2845d4b72f636525398936628d9dc57b1bd05e70991db")
        assertFalse(adapter.dispatch(seriesCommand()))
        host.value = original
        assertFalse(adapter.dispatch(seriesCommand()))
        assertEquals(0, host.dispatchedEpochs.size)

        assertNotNull(adapter.currentSnapshot())
        assertTrue(adapter.dispatch(seriesCommand()))
    }

    @Test fun dispatchAcceptsOnlyExactTitleWatchedCommands() {
        val host = Host()
        val adapter = SessionBoundCanonicalWatchedAccountAdapter(host)
        assertNotNull(adapter.currentSnapshot())

        assertFalse(adapter.dispatch(mapOf("action" to "Player", "args" to true)))
        assertFalse(adapter.dispatch(seriesCommand()))
        assertEquals(0, host.sent.size)

        assertNotNull(adapter.currentSnapshot())
        assertTrue(adapter.dispatch(seriesCommand()))
        assertEquals(seriesCommand(), host.sent.single())

        assertNotNull(adapter.currentSnapshot())
        assertTrue(adapter.dispatch(seasonCommand(1, false)))
        assertEquals(seasonCommand(1, false), host.sent.last())

        assertNotNull(adapter.currentSnapshot())
        assertFalse(adapter.dispatch(seasonCommand(0, true)))
        assertEquals(2, host.sent.size)
    }

    @Test fun dispatchBindsHostCallToObservedSessionEpoch() {
        val host = Host()
        val adapter = SessionBoundCanonicalWatchedAccountAdapter(host)
        assertNotNull(adapter.currentSnapshot())

        host.epoch = 8L
        host.epochSequence.addAll(listOf(7L, 7L))
        assertFalse(adapter.dispatch(seriesCommand()))
        assertEquals(listOf(7L), host.dispatchedEpochs)
        assertEquals(0, host.sent.size)
        assertFalse(adapter.dispatch(seriesCommand()))
    }

    @Test fun dispatchConsumesSnapshotLeaseBeforeRejectedHostCall() {
        val host = Host().apply { rejectDispatch = true }
        val adapter = SessionBoundCanonicalWatchedAccountAdapter(host)
        assertNotNull(adapter.currentSnapshot())

        assertFalse(adapter.dispatch(seriesCommand()))
        assertFalse(adapter.dispatch(seriesCommand()))
        assertEquals(1, host.sent.size)

        assertNotNull(adapter.currentSnapshot())
        assertFalse(adapter.dispatch(seriesCommand()))
        assertEquals(2, host.sent.size)
    }

    @Test fun sessionEpochDriftFailsClosed() {
        val host = Host()
        val adapter = SessionBoundCanonicalWatchedAccountAdapter(host)
        host.epochSequence.addAll(listOf(7L, 8L))
        assertNull(adapter.currentSnapshot())

        host.epoch = 7L
        host.observedEpoch = 8L
        assertNull(adapter.currentSnapshot())

        host.observedEpoch = 7L
        assertNotNull(adapter.currentSnapshot())
        host.incrementEpochOnDispatch = true
        assertFalse(adapter.dispatch(seriesCommand()))
        assertEquals(1, host.sent.size)
    }

    @Test fun closedAdapterNeverTouchesHostCallbacks() {
        val host = Host()
        val adapter = SessionBoundCanonicalWatchedAccountAdapter(host)
        assertTrue(adapter.close())

        assertNull(adapter.currentSnapshot())
        assertNull(adapter.currentWatchedState())
        assertFalse(adapter.dispatch(seriesCommand()))
        assertEquals(0, host.epochReads)
        assertEquals(0, host.observeCalls)
        assertEquals(0, host.dispatchedEpochs.size)
    }

    @Test fun ownedScreenConstructionExceptionRevokesAdapterWithoutHostAccess() {
        val host = Host()
        var captured: SessionBoundCanonicalWatchedAccountAdapter? = null

        val result = CanonicalWatchedScreenConstructionBoundary.owned<String>(host) { account ->
            captured = account
            throw IllegalStateException("bounded construction failure")
        }

        assertNull(result)
        assertNotNull(captured)
        assertNull(captured!!.currentSnapshot())
        assertEquals(0, host.epochReads)
        assertEquals(0, host.observeCalls)
        assertEquals(0, host.dispatchedEpochs.size)
    }

    @Test fun ownedScreenNullRevokesButSuccessfulConstructionTransfersLifecycle() {
        val rejectedHost = Host()
        var rejected: SessionBoundCanonicalWatchedAccountAdapter? = null
        assertNull(CanonicalWatchedScreenConstructionBoundary.owned<Any>(rejectedHost) {
            rejected = it
            null
        })
        assertNull(rejected!!.currentSnapshot())
        assertEquals(0, rejectedHost.epochReads)

        val acceptedHost = Host()
        var accepted: SessionBoundCanonicalWatchedAccountAdapter? = null
        val screen = Any()
        assertSame(screen, CanonicalWatchedScreenConstructionBoundary.owned(acceptedHost) {
            accepted = it
            screen
        })
        assertNotNull(accepted!!.currentSnapshot())
        assertTrue(accepted!!.close())
    }

    @Test fun externalScreenConstructionFailuresAreContainedWithoutOwnership() {
        assertNull(CanonicalWatchedScreenConstructionBoundary.external<String> {
            throw IllegalStateException("bounded construction failure")
        })
        assertNull(CanonicalWatchedScreenConstructionBoundary.external<String> {
            throw LinkageError("bounded compatibility failure")
        })
    }

    @Test fun foreignThreadCloseRevokesWithoutHostAccess() {
        val host = Host()
        val adapter = SessionBoundCanonicalWatchedAccountAdapter(host)
        val snapshot = AtomicReference<SeriesAccountSnapshot?>()
        val dispatched = AtomicReference<Boolean>()
        val closed = AtomicReference<Boolean>()
        val thread = Thread {
            snapshot.set(adapter.currentSnapshot())
            dispatched.set(adapter.dispatch(seriesCommand()))
            closed.set(adapter.close())
        }
        thread.start()
        thread.join()

        assertNull(snapshot.get())
        assertFalse(dispatched.get())
        assertTrue(closed.get())
        assertNull(adapter.currentSnapshot())
        assertNull(adapter.currentWatchedState())
        assertFalse(adapter.dispatch(seriesCommand()))
        assertFalse(adapter.close())
        assertEquals(0, host.epochReads)
        assertEquals(0, host.observeCalls)
        assertEquals(0, host.dispatchedEpochs.size)
    }

    @Test fun foreignCloseWaitsForInFlightOwnerDispatchThenRevokes() {
        val entered = CountDownLatch(1)
        val release = CountDownLatch(1)
        val adapterReady = CountDownLatch(1)
        val closeStarted = CountDownLatch(1)
        val closeFinished = CountDownLatch(1)
        val ownerFinished = CountDownLatch(1)
        val host = Host().apply {
            dispatchEntered = entered
            dispatchRelease = release
        }
        val adapterRef = AtomicReference<SessionBoundCanonicalWatchedAccountAdapter>()
        val prepared = AtomicReference<Boolean>()
        val dispatched = AtomicReference<Boolean>()
        val closed = AtomicReference<Boolean>()
        val snapshotAfterClose = AtomicReference<SeriesAccountSnapshot?>()
        val dispatchAfterClose = AtomicReference<Boolean>()

        val owner = Thread {
            val adapter = SessionBoundCanonicalWatchedAccountAdapter(host)
            adapterRef.set(adapter)
            prepared.set(adapter.currentSnapshot() != null)
            adapterReady.countDown()
            dispatched.set(adapter.dispatch(seriesCommand()))
            closeFinished.await(5, TimeUnit.SECONDS)
            snapshotAfterClose.set(adapter.currentSnapshot())
            dispatchAfterClose.set(adapter.dispatch(seriesCommand()))
            ownerFinished.countDown()
        }
        owner.start()

        assertTrue(adapterReady.await(5, TimeUnit.SECONDS))
        assertTrue(entered.await(5, TimeUnit.SECONDS))
        val closer = Thread {
            closeStarted.countDown()
            closed.set(adapterRef.get().close())
            closeFinished.countDown()
        }
        closer.start()

        assertTrue(closeStarted.await(5, TimeUnit.SECONDS))
        assertFalse(closeFinished.await(100, TimeUnit.MILLISECONDS))
        release.countDown()
        assertTrue(ownerFinished.await(5, TimeUnit.SECONDS))
        owner.join()
        closer.join()

        assertTrue(prepared.get())
        assertTrue(dispatched.get())
        assertTrue(closed.get())
        assertNull(snapshotAfterClose.get())
        assertFalse(dispatchAfterClose.get())
        assertEquals(1, host.dispatchedEpochs.size)
    }

    @Test fun screenOwnedLeaseForeignRevokeStopsAccountWithoutHostAccess() {
        val host = Host()
        val adapter = SessionBoundCanonicalWatchedAccountAdapter(host)
        val lease = CanonicalWatchedScreenOwnedAccountLease(adapter)
        val revoked = AtomicReference<Boolean>()
        val thread = Thread { revoked.set(lease.revoke()) }
        thread.start()
        thread.join()

        assertTrue(revoked.get())
        assertTrue(lease.revoke())
        assertNull(adapter.currentSnapshot())
        assertFalse(adapter.dispatch(seriesCommand()))
        assertEquals(0, host.epochReads)
        assertEquals(0, host.observeCalls)
        assertEquals(0, host.dispatchedEpochs.size)
    }

    @Test fun externalScreenAccountLeaseNeverOwnsCallerPort() {
        val lease = CanonicalWatchedScreenOwnedAccountLease(null)
        val revoked = AtomicReference<Boolean>()
        val thread = Thread { revoked.set(lease.revoke()) }
        thread.start()
        thread.join()

        assertTrue(revoked.get())
        assertTrue(lease.revoke())
    }

    @Test fun screenOwnedLeaseTerminationRequestIsStickyAndRevokesAccount() {
        val host = Host()
        val adapter = SessionBoundCanonicalWatchedAccountAdapter(host)
        val lease = CanonicalWatchedScreenOwnedAccountLease(adapter)
        val requested = AtomicReference<Boolean>()
        val thread = Thread { requested.set(lease.requestTermination()) }
        thread.start()
        thread.join()

        assertTrue(requested.get())
        assertTrue(lease.isTerminationRequested())
        assertTrue(lease.requestTermination())
        assertNull(adapter.currentSnapshot())
        assertFalse(adapter.dispatch(seriesCommand()))
        assertEquals(0, host.epochReads)
        assertEquals(0, host.observeCalls)
        assertEquals(0, host.dispatchedEpochs.size)
    }

    @Test fun externalScreenLeaseTerminationNeverOwnsCallerPort() {
        val lease = CanonicalWatchedScreenOwnedAccountLease(null)
        assertFalse(lease.isTerminationRequested())

        assertTrue(lease.requestTermination())
        assertTrue(lease.isTerminationRequested())
        assertTrue(lease.requestTermination())
    }

    @Test fun throwingHostCollectionsAndCallbacksFailClosed() {
        val host = Host()
        val adapter = SessionBoundCanonicalWatchedAccountAdapter(host)
        host.value = host.value.copy(videos = object : AbstractList<CanonicalEpisode>() {
            override val size: Int = 1
            override fun get(index: Int): CanonicalEpisode =
                throw IllegalStateException("mutable host wrapper changed")
        })
        assertNull(adapter.currentSnapshot())

        host.value = snapshot()
        host.throwObserve = true
        assertNull(adapter.currentSnapshot())

        host.throwObserve = false
        assertNotNull(adapter.currentSnapshot())
        host.throwDispatch = true
        assertFalse(adapter.dispatch(seriesCommand()))
        assertEquals(0, host.sent.size)
    }

    @Test fun detachedHostCollectionsMustRespectBoundsAfterIteration() {
        val host = Host()
        val adapter = SessionBoundCanonicalWatchedAccountAdapter(host)
        val repeated = CanonicalEpisode("s1e1", 1, 1, "2025-01-01T00:00:00Z")
        host.value = host.value.copy(videos = object : java.util.AbstractList<CanonicalEpisode>() {
            override val size: Int = 1
            override fun get(index: Int): CanonicalEpisode = repeated
            override fun iterator(): MutableIterator<CanonicalEpisode> =
                MutableList(
                    SessionBoundCanonicalWatchedAccountAdapter.MAX_CANONICAL_EPISODES + 1
                ) { repeated }.iterator()
        })

        assertNull(adapter.currentSnapshot())
        assertFalse(adapter.dispatch(seriesCommand()))
        assertEquals(0, host.dispatchedEpochs.size)
    }
}
