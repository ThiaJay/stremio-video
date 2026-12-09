package org.pss.stremio.tv

import java.time.Instant
import java.lang.reflect.Modifier

private var assertions = 0
private fun checkCase(value: Boolean, message: String) {
    assertions++
    check(value) { "FAIL: $message" }
}

fun main() {
    val skipCoordinatorMethods = TvSkipCoordinator::class.java.declaredMethods
    checkCase(Modifier.isSynchronized(skipCoordinatorMethods.single { it.name == "presentation" }.modifiers),
        "skip presentation generation and consumption state is atomic across callbacks")
    checkCase(Modifier.isSynchronized(skipCoordinatorMethods.single { it.name == "manual" }.modifiers),
        "manual skip validation and one-use consumption are atomic across remote callbacks")
    checkCase(Modifier.isSynchronized(skipCoordinatorMethods.single { it.name == "automatic" }.modifiers),
        "automatic skip validation and one-use consumption are atomic across player callbacks")

    val coordinator = TvSkipCoordinator()
    val base = CoreSkipSegment(SkipKind.Intro, 23, "episode-A", 8000, 37000, 100000, SkipMode.Ask, true, false, 37000)
    val playing = TvPlaybackState(23, "episode-A", 11000, 100000, loaded = true)
    val offer = coordinator.presentation(base, playing)
    checkCase(offer?.label == "Skip Intro", "TV skip intro prompt present")
    checkCase(coordinator.manual(base, playing, offer?.focusedIdentity, "DPAD_DOWN") == null, "navigation does not skip")
    checkCase(coordinator.manual(base, playing, null, "ENTER") == null, "unknown focus fails closed")
    val seek = coordinator.manual(base, playing, offer?.focusedIdentity, "DPAD_CENTER")
    checkCase(seek?.seekWithinCurrentMediaMs == 37000L, "skip uses exact milliseconds")
    checkCase(seek?.dismissCoreAction?.get("action") == "Player", "Core dismiss action routed to Player")
    val nested = seek?.dismissCoreAction?.get("args") as? Map<*, *>
    checkCase(nested?.get("action") == "DismissSkipSegment", "Core action name matches source")
    checkCase(coordinator.manual(base, playing, offer?.focusedIdentity, "ENTER") == null, "no duplicate skip")
    checkCase(coordinator.presentation(base, playing) == null, "rewind does not revive consumed intro")

    val recap = base.copy(kind = SkipKind.Recap, fromMs = 0, toMs = 7000, seekToMs = 7000)
    val recapPlaying = playing.copy(positionMs = 1500)
    checkCase(coordinator.presentation(recap, recapPlaying)?.label == "Skip Recap", "recap is first class")
    val pausedAuto = base.copy(mode = SkipMode.Always)
    fun freshAuto(s: CoreSkipSegment, p: TvPlaybackState) = TvSkipCoordinator().automatic(s, p)
    checkCase(freshAuto(pausedAuto, playing.copy(paused = true)) == null, "paused automatic skip disallowed")
    checkCase(freshAuto(pausedAuto, playing.copy(generation = 24)) == null, "stale generation fails closed")
    checkCase(freshAuto(pausedAuto, playing.copy(nextVideoPopupOpen = true)) == null, "next video popup priority")
    checkCase(freshAuto(pausedAuto, playing.copy(menuOpen = true)) == null, "open menus block automatic skip")
    checkCase(freshAuto(pausedAuto, playing.copy(buffering = true)) == null, "buffering blocks auto")
    checkCase(freshAuto(pausedAuto, playing.copy(seeking = true)) == null, "active seek blocks auto")
    checkCase(freshAuto(pausedAuto, playing.copy(switchingSource = true)) == null, "source switch blocks auto")
    checkCase(freshAuto(pausedAuto, playing.copy(videoId = "episode-B")) == null, "wrong episode blocks auto")
    checkCase(freshAuto(pausedAuto, playing.copy(durationMs = 110000)) == null, "duration drift blocks auto")
    checkCase(freshAuto(pausedAuto, playing.copy(positionMs = 95000)) == null, "outside segment blocks auto")
    checkCase(freshAuto(pausedAuto.copy(mode = SkipMode.Never), playing) == null, "never skips")
    checkCase(freshAuto(pausedAuto.copy(seekToMs = null), playing) == null, "unknown seek target fails closed")
    checkCase(freshAuto(pausedAuto.copy(fromMs = 50000), playing) == null, "invalid boundaries fail closed")
    checkCase(freshAuto(pausedAuto.copy(kind = SkipKind.Preview), playing) == null, "unknown preview not actuated")
    val creditsAtEnd = base.copy(kind = SkipKind.Outro, mode = SkipMode.Always, fromMs = 80000, toMs = 100000, seekToMs = 100000)
    checkCase(freshAuto(creditsAtEnd, playing.copy(positionMs = 85000)) == null, "credits cannot synthesize end event")
    val creditsSafe = creditsAtEnd.copy(toMs = 94000, seekToMs = 94000)
    checkCase(freshAuto(creditsSafe, playing.copy(positionMs = 85000))?.seekWithinCurrentMediaMs == 94000L, "safe credits seek")
    checkCase(freshAuto(pausedAuto, playing)?.seekWithinCurrentMediaMs == 37000L, "valid automatic skip acts only once and in current media")
    val newEpisode = base.copy(generation = 25)
    val newPlayer = playing.copy(generation = 25)
    checkCase(coordinator.presentation(newEpisode, newPlayer) != null, "consumption resets only on new generation")
    checkCase(coordinator.presentation(base, playing) == null, "late older playback generation may not reset controller")

    val skipGenerationIsolation = TvSkipCoordinator()
    checkCase(skipGenerationIsolation.presentation(base, playing) != null,
        "valid current skip generation is accepted before rejected future callbacks")
    val malformedFutureSegment = base.copy(generation = 900)
    val malformedFuturePlayback = playing.copy(generation = 900, loaded = false)
    checkCase(skipGenerationIsolation.presentation(malformedFutureSegment, malformedFuturePlayback) == null,
        "unsafe higher-generation player callback is rejected")
    checkCase(skipGenerationIsolation.presentation(null, playing.copy(generation = 901)) == null,
        "missing higher-generation segment cannot advance skip coordinator")
    checkCase(skipGenerationIsolation.presentation(base, playing) != null,
        "rejected higher-generation callbacks cannot poison legitimate current skip prompt")

    val canonical = listOf(
        CanonicalEpisode("s1e1", 1, 1, "2025-01-01T00:00:00Z"),
        CanonicalEpisode("s1e2", 1, 2, "2025-01-08T00:00:00Z"),
        CanonicalEpisode("s2e1", 2, 1, "2025-02-01T00:00:00Z"),
        CanonicalEpisode("s2e2", 2, 2, "2025-02-08T00:00:00Z"),
        CanonicalEpisode("s3e1", 3, 1, "2035-02-01T00:00:00Z"),
        CanonicalEpisode("special", 0, 1, "2024-01-01T00:00:00Z"),
        CanonicalEpisode("extra", 0, 2, "2024-01-01T00:00:00Z")
    )
    val before = canonical.toList()
    val state = SeriesAccountSnapshot(
        "e42d7e53410d2b56b8b2845d4b72f636525398936628d9dc57b1bd05e70991db",
        "eedcc034ebb7fa577dc44f97629720b47f3f6882727a8b3b0215aa5e5dd35f3a",
        "tt123", "tt123", true, true,
        canonical, listOf("s1e1", "special", "s1e2", "s2e1", "s2e2", "s3e1"), 1,
        Instant.parse("2026-10-12T13:00:00Z"))
    val watched = TvWatchedCoordinator()
    val watchedCoordinatorMethods = TvWatchedCoordinator::class.java.declaredMethods
    checkCase(Modifier.isSynchronized(watchedCoordinatorMethods.single { it.name == "prepareStoryContinuation" }.modifiers),
        "continuation consumption is atomic across concurrent callbacks")
    checkCase(Modifier.isSynchronized(watchedCoordinatorMethods.single { it.name == "isStoryContinuationCurrent" }.modifiers),
        "continuation actuation generation check is atomic with preparation")
    checkCase(Modifier.isSynchronized(watchedCoordinatorMethods.single { it.name == "authorizeStoryContinuation" }.modifiers),
        "final continuation authorization and one-use ledger mutation are atomic")
    checkCase(Modifier.isSynchronized(watchedCoordinatorMethods.single { it.name == "dispatchConfirmed" }.modifiers),
        "watched dispatch check and ledger mutation are atomic across TV and mobile callbacks")
    checkCase(Modifier.isSynchronized(watchedCoordinatorMethods.single { it.name == "reconcileCoreCompletion" }.modifiers),
        "Core completion check and ledger mutation are atomic with watched dispatch")
    val presentation = watched.storyOrderPresentation(state)
    checkCase(presentation?.map { it.id } == listOf("s1e1", "special", "s1e2", "s2e1", "s2e2", "s3e1"), "Story Order presentation preserves exact stable-ID sequence")
    checkCase(presentation?.get(0) === canonical[0], "Story Order presentation preserves original canonical object")
    checkCase(watched.nextStoryEpisode(state, "s1e1") === canonical[5], "Next Episode resolves narrative special by stable identity")
    checkCase(watched.nextStoryEpisode(state, "s3e1") == null, "terminal Story Order episode has no continuation")
    checkCase(watched.nextStoryEpisode(state, "unknown") == null, "unknown current identity fails closed")
    checkCase(watched.nextStoryEpisode(state, " s1e1") == null, "padded current identity fails closed")
    checkCase(watched.nextStoryEpisode(state, "s1e1\\u0000") == null, "control-bearing current identity fails closed")
    checkCase(watched.storyOrderPresentation(state.copy(storyOrder=listOf("s1e1", "s1e1", "s1e2", "s2e1", "s2e2", "s3e1"))) == null, "duplicate Story Order identity fails closed")
    checkCase(watched.storyOrderPresentation(state.copy(storyOrder=listOf("s1e1", "special", "s1e2"))) == null, "incomplete regular-episode coverage fails closed")
    checkCase(watched.storyOrderPresentation(state.copy(storyOrder=listOf("s1e1", "special", "s1e2", "s2e1", "s2e2", "s3e1", "unknown"))) == null, "unknown Story Order identity fails closed")
    checkCase(watched.storyOrderPresentation(state.copy(storyOrder=listOf("s1e1", " special", "s1e2", "s2e1", "s2e2", "s3e1"))) == null, "padded Story Order identity fails closed")
    checkCase(watched.storyOrderPresentation(state.copy(storyOrder=listOf("s1e1", "special\\u0000", "s1e2", "s2e1", "s2e2", "s3e1"))) == null, "control-bearing Story Order identity fails closed")
    val oversizedOrder = (0..MAX_STORY_ITEMS).map { "episode-$it" }
    checkCase(watched.storyOrderPresentation(state.copy(storyOrder=oversizedOrder)) == null, "oversized Story Order fails before lookup")
    val actualControlId = "special" + 0.toChar()
    val controlVideos = canonical.map { if (it.id == "special") it.copy(id = actualControlId) else it }
    val controlOrder = listOf("s1e1", actualControlId, "s1e2", "s2e1", "s2e2", "s3e1")
    checkCase(watched.storyOrderPresentation(state.copy(videos=controlVideos, storyOrder=controlOrder)) == null, "actual control character in canonical identity fails closed")
    checkCase(watched.nextStoryEpisode(state, "s1e1" + 0.toChar()) == null, "actual control character in current identity fails closed")
    val malformedStableIds = listOf(
        "broken-" + 0xD800.toChar(),
        "broken-" + 0xDC00.toChar(),
        "broken-" + 0xD800.toChar() + "x"
    )
    malformedStableIds.forEachIndexed { index, malformedId ->
        val malformedVideos = canonical.map {
            if (it.id == "special") it.copy(id = malformedId) else it
        }
        val malformedOrder = listOf(
            "s1e1", malformedId, "s1e2", "s2e1", "s2e2", "s3e1"
        )
        checkCase(watched.storyOrderPresentation(
            state.copy(videos = malformedVideos, storyOrder = malformedOrder)
        ) == null, "malformed surrogate[$index] canonical and Story Order identity fails closed")
        checkCase(watched.nextStoryEpisode(state, malformedId) == null,
            "malformed surrogate[$index] continuation identity fails closed")
        checkCase(watched.prepare(
            state.copy(seriesId = malformedId, readyMetaId = malformedId),
            WatchedScope.Series,
            true
        ) == null, "malformed surrogate[$index] title identity fails closed")
    }
    val validPairedStableId = buildString {
        append("series-")
        append(0xD83D.toChar())
        append(0xDE00.toChar())
    }
    checkCase(watched.prepare(
        state.copy(seriesId = validPairedStableId, readyMetaId = validPairedStableId),
        WatchedScope.Series,
        true
    ) != null, "valid paired surrogate stable identity remains supported")

    val continuationPlayback = StoryPlaybackSnapshot(
        generation = 41,
        seriesId = "tt123",
        videoId = "s1e1",
        accountFingerprint = state.accountFingerprint,
        libraryItemFingerprint = state.libraryItemFingerprint,
        positionMs = 50000,
        durationMs = 100000,
        loaded = true
    )
    fun freshContinuation(
        playback: StoryPlaybackSnapshot = continuationPlayback,
        trigger: StoryContinuationTrigger = StoryContinuationTrigger.ManualNext,
        event: String = "MANUAL_NEXT",
        trustedUserGesture: Boolean = true
    ) = TvWatchedCoordinator().prepareStoryContinuation(
        state, playback, trigger, event, trustedUserGesture
    )
    malformedStableIds.forEachIndexed { index, malformedId ->
        checkCase(freshContinuation(
            playback = continuationPlayback.copy(videoId = malformedId)
        ) == null, "malformed surrogate[$index] playback identity cannot prepare continuation")
        val malformedSeriesState = state.copy(
            seriesId = malformedId,
            readyMetaId = malformedId
        )
        checkCase(TvWatchedCoordinator().prepareStoryContinuation(
            malformedSeriesState,
            continuationPlayback.copy(seriesId = malformedId),
            StoryContinuationTrigger.ManualNext,
            "MANUAL_NEXT",
            true
        ) == null, "malformed surrogate[$index] series identity cannot prepare continuation")
    }

    val continuation = TvWatchedCoordinator()
    val manualContinuation = continuation.prepareStoryContinuation(
        state, continuationPlayback, StoryContinuationTrigger.ManualNext, "MANUAL_NEXT", true
    )
    checkCase(manualContinuation?.nextVideoId == "special", "manual continuation preserves narrative special stable identity")
    checkCase(manualContinuation?.trigger == StoryContinuationTrigger.ManualNext &&
        manualContinuation.generation == 41L &&
        manualContinuation.seriesId == "tt123" &&
        manualContinuation.fromVideoId == "s1e1", "manual continuation intent binds exact playback identity")
    val boundManual = checkNotNull(manualContinuation)
    checkCase(boundManual.accountFingerprint == state.accountFingerprint &&
        boundManual.libraryItemFingerprint == state.libraryItemFingerprint,
        "continuation intent binds exact account and LibraryItem authority")
    checkCase(boundManual.catalogueFingerprint.length == 64 &&
        boundManual.catalogueFingerprint.all { it in '0'..'9' || it in 'a'..'f' },
        "continuation intent binds a lowercase SHA-256 catalogue identity")
    checkCase(continuation.isStoryContinuationCurrent(boundManual, state, continuationPlayback),
        "unchanged fresh snapshots pass immediate continuation actuation guard")
    checkCase(!TvWatchedCoordinator().isStoryContinuationCurrent(boundManual, state, continuationPlayback),
        "detached coordinator cannot actuate an intent it did not prepare")
    checkCase(!TvWatchedCoordinator().authorizeStoryContinuation(boundManual, state, continuationPlayback),
        "detached coordinator cannot final-authorize an intent it did not prepare")
    val placeholderFingerprints = listOf(
        "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
        "0".repeat(64),
        "f".repeat(64),
        "ab".repeat(32),
        "abcd".repeat(16),
        "01234567".repeat(8),
        "0123456789abcdef".repeat(4),
        "0123456789abcdef0123456789abcdef".repeat(2)
    )
    placeholderFingerprints.forEachIndexed { index, placeholder ->
        val label = "placeholder[$index]"
        checkCase(TvWatchedCoordinator().prepareStoryContinuation(
            state.copy(accountFingerprint = placeholder),
            continuationPlayback.copy(accountFingerprint = placeholder),
            StoryContinuationTrigger.ManualNext,
            "MANUAL_NEXT",
            true
        ) == null, "$label account fingerprint cannot prepare continuation")
        checkCase(TvWatchedCoordinator().prepareStoryContinuation(
            state.copy(libraryItemFingerprint = placeholder),
            continuationPlayback.copy(libraryItemFingerprint = placeholder),
            StoryContinuationTrigger.ManualNext,
            "MANUAL_NEXT",
            true
        ) == null, "$label LibraryItem fingerprint cannot prepare continuation")
        checkCase(!continuation.isStoryContinuationCurrent(
            boundManual.copy(accountFingerprint = placeholder),
            state.copy(accountFingerprint = placeholder),
            continuationPlayback.copy(accountFingerprint = placeholder)
        ), "$label account fingerprint cannot authorize continuation actuation")
        checkCase(!continuation.isStoryContinuationCurrent(
            boundManual.copy(libraryItemFingerprint = placeholder),
            state.copy(libraryItemFingerprint = placeholder),
            continuationPlayback.copy(libraryItemFingerprint = placeholder)
        ), "$label LibraryItem fingerprint cannot authorize continuation actuation")
        checkCase(TvWatchedCoordinator().prepare(
            state.copy(accountFingerprint = placeholder), WatchedScope.Series, true
        ) == null, "$label account fingerprint cannot create watched plan")
        checkCase(TvWatchedCoordinator().prepare(
            state.copy(libraryItemFingerprint = placeholder), WatchedScope.Series, true
        ) == null, "$label LibraryItem fingerprint cannot create watched plan")

        val accountDispatchCoordinator = TvWatchedCoordinator()
        val accountPlan = checkNotNull(accountDispatchCoordinator.prepare(
            state, WatchedScope.Series, true
        ))
        checkCase(accountDispatchCoordinator.confirm(
            accountPlan,
            state.copy(accountFingerprint = placeholder),
            TvWatchedConfirmation(true, "ENTER", accountPlan.fingerprint)
        ) == null, "$label account fingerprint cannot authorize watched dispatch")

        val placeholderMarkers = SeriesWatchedMarkerSnapshot(
            placeholder,
            state.libraryItemFingerprint,
            state.seriesId,
            setOf("s1e1")
        )
        checkCase(TvWatchedCoordinator().seriesEpisodeRows(
            state.copy(accountFingerprint = placeholder),
            SeriesViewMode.StoryOrder,
            placeholderMarkers
        ) == null, "$label account fingerprint cannot authorize marker rendering")
    }
    checkCase(!continuation.isStoryContinuationCurrent(boundManual,
        state.copy(accountFingerprint = "ab".repeat(32)), continuationPlayback),
        "fresh account authority drift blocks continuation actuation")
    checkCase(!continuation.isStoryContinuationCurrent(boundManual,
        state, continuationPlayback.copy(accountFingerprint = "ab".repeat(32))),
        "fresh playback account drift blocks continuation actuation")
    checkCase(!continuation.isStoryContinuationCurrent(boundManual,
        state.copy(libraryItemFingerprint = "cd".repeat(32)), continuationPlayback),
        "fresh LibraryItem authority drift blocks continuation actuation")
    checkCase(!continuation.isStoryContinuationCurrent(boundManual,
        state, continuationPlayback.copy(libraryItemFingerprint = "cd".repeat(32))),
        "fresh playback LibraryItem drift blocks continuation actuation")
    checkCase(!continuation.isStoryContinuationCurrent(boundManual,
        state, continuationPlayback.copy(generation = 42)),
        "fresh generation drift blocks continuation actuation")
    checkCase(!continuation.isStoryContinuationCurrent(boundManual,
        state.copy(seriesId = "tt999", readyMetaId = "tt999"), continuationPlayback),
        "fresh series authority drift blocks continuation actuation")
    checkCase(!continuation.isStoryContinuationCurrent(boundManual,
        state, continuationPlayback.copy(seriesId = "tt999")),
        "fresh playback series drift blocks continuation actuation")
    checkCase(!continuation.isStoryContinuationCurrent(boundManual,
        state, continuationPlayback.copy(videoId = "s1e2")),
        "fresh source-video drift blocks continuation actuation")
    checkCase(!continuation.isStoryContinuationCurrent(boundManual,
        state.copy(storyOrder = listOf("s1e1", "s1e2", "special", "s2e1", "s2e2", "s3e1")),
        continuationPlayback), "fresh next-episode mapping drift blocks continuation actuation")
    checkCase(!continuation.isStoryContinuationCurrent(boundManual,
        state.copy(videos = state.videos.map {
            if (it.id == "special") it.copy(releasedAt = "2024-01-02T00:00:00Z") else it
        }), continuationPlayback), "fresh catalogue metadata drift blocks continuation actuation")
    checkCase(!continuation.isStoryContinuationCurrent(boundManual,
        state.copy(videos = state.videos.reversed()), continuationPlayback),
        "fresh canonical catalogue ordering drift blocks continuation actuation")
    checkCase(!continuation.isStoryContinuationCurrent(boundManual,
        state.copy(storyOrderVersion = 2), continuationPlayback),
        "fresh Story Order version drift blocks continuation actuation")
    checkCase(!continuation.isStoryContinuationCurrent(boundManual,
        state, continuationPlayback.copy(buffering = true)),
        "buffering blocks continuation at actuation")
    checkCase(!continuation.isStoryContinuationCurrent(boundManual,
        state, continuationPlayback.copy(seeking = true)),
        "active seek blocks continuation at actuation")
    checkCase(!continuation.isStoryContinuationCurrent(boundManual,
        state, continuationPlayback.copy(switchingSource = true)),
        "source switch blocks continuation at actuation")
    checkCase(!continuation.isStoryContinuationCurrent(boundManual,
        state, continuationPlayback.copy(modalOpen = true)),
        "open modal blocks continuation at actuation")
    checkCase(!continuation.isStoryContinuationCurrent(boundManual,
        state, continuationPlayback.copy(nextVideoPopupOpen = true)),
        "existing next-video popup blocks continuation at actuation")
    checkCase(!continuation.isStoryContinuationCurrent(boundManual,
        state, continuationPlayback.copy(loaded = false)),
        "unloaded playback blocks continuation at actuation")
    checkCase(!continuation.isStoryContinuationCurrent(boundManual,
        state, continuationPlayback.copy(durationMs = 0)),
        "unknown duration blocks continuation at actuation")
    checkCase(!continuation.isStoryContinuationCurrent(boundManual,
        state, continuationPlayback.copy(positionMs = 100001)),
        "out-of-range position blocks continuation at actuation")
    checkCase(!continuation.isStoryContinuationCurrent(boundManual,
        state, continuationPlayback.copy(ended = true, positionMs = 99900)),
        "ended playback blocks a manual continuation at actuation")
    checkCase(!continuation.isStoryContinuationCurrent(
        boundManual.copy(nextVideoId = "s1e2"), state, continuationPlayback),
        "forged next-video identity fails closed at actuation")
    checkCase(!continuation.isStoryContinuationCurrent(
        boundManual.copy(catalogueFingerprint = "ab".repeat(32)), state, continuationPlayback),
        "forged catalogue identity fails closed at actuation")
    checkCase(!continuation.isStoryContinuationCurrent(
        boundManual.copy(accountFingerprint = "ab".repeat(32)), state, continuationPlayback),
        "forged account authority fails closed at actuation")
    checkCase(continuation.authorizeStoryContinuation(boundManual, state, continuationPlayback),
        "first exact continuation receives final navigation authorization")
    checkCase(!continuation.isStoryContinuationCurrent(boundManual, state, continuationPlayback),
        "final-authorized continuation is no longer current for another dispatch")
    checkCase(!continuation.authorizeStoryContinuation(boundManual, state, continuationPlayback),
        "duplicate final continuation authorization fails closed")
    checkCase(continuation.prepareStoryContinuation(
        state, continuationPlayback, StoryContinuationTrigger.ManualNext, "MANUAL_NEXT", true
    ) == null, "manual continuation is one use per playback identity")
    checkCase(continuation.prepareStoryContinuation(
        state, continuationPlayback.copy(ended = true, positionMs = 99900),
        StoryContinuationTrigger.NaturalEnd, "PLAYBACK_ENDED"
    ) == null, "manual and natural paths share the same one-use identity")
    checkCase(freshContinuation(trustedUserGesture = false) == null, "untrusted manual continuation fails closed")
    checkCase(freshContinuation(event = "PROGRAMMATIC") == null, "programmatic manual continuation fails closed")
    checkCase(freshContinuation(playback = continuationPlayback.copy(ended = true)) == null, "manual continuation cannot consume an ended event")
    val naturalCoordinator = TvWatchedCoordinator()
    val naturalContinuation = naturalCoordinator.prepareStoryContinuation(
        state,
        continuationPlayback.copy(ended = true, positionMs = 99900),
        StoryContinuationTrigger.NaturalEnd,
        "PLAYBACK_ENDED",
        false
    )
    checkCase(naturalContinuation?.nextVideoId == "special" &&
        naturalContinuation.trigger == StoryContinuationTrigger.NaturalEnd, "natural end prepares the same stable-ID continuation")
    val boundNatural = checkNotNull(naturalContinuation)
    checkCase(naturalCoordinator.isStoryContinuationCurrent(boundNatural, state,
        continuationPlayback.copy(ended = true, positionMs = 99900)),
        "unchanged ended playback passes natural continuation actuation guard")
    checkCase(!naturalCoordinator.isStoryContinuationCurrent(boundNatural, state,
        continuationPlayback.copy(ended = false, positionMs = 99900)),
        "natural continuation requires ended state again at actuation")
    checkCase(!naturalCoordinator.isStoryContinuationCurrent(boundNatural, state,
        continuationPlayback.copy(ended = true, positionMs = 90000)),
        "premature natural continuation fails closed again at actuation")
    checkCase(freshContinuation(
        playback = continuationPlayback.copy(positionMs = 99900),
        trigger = StoryContinuationTrigger.NaturalEnd,
        event = "PLAYBACK_ENDED",
        trustedUserGesture = false
    ) == null, "natural continuation requires authoritative ended state")
    checkCase(freshContinuation(
        playback = continuationPlayback.copy(ended = true, positionMs = 90000),
        trigger = StoryContinuationTrigger.NaturalEnd,
        event = "PLAYBACK_ENDED",
        trustedUserGesture = false
    ) == null, "premature ended signal fails closed")
    checkCase(freshContinuation(playback = continuationPlayback.copy(buffering = true)) == null, "buffering blocks continuation")
    checkCase(freshContinuation(playback = continuationPlayback.copy(seeking = true)) == null, "active seek blocks continuation")
    checkCase(freshContinuation(playback = continuationPlayback.copy(switchingSource = true)) == null, "source switch blocks continuation")
    checkCase(freshContinuation(playback = continuationPlayback.copy(modalOpen = true)) == null, "modal blocks continuation")
    checkCase(freshContinuation(playback = continuationPlayback.copy(nextVideoPopupOpen = true)) == null, "existing next-video popup blocks duplicate continuation")
    checkCase(freshContinuation(playback = continuationPlayback.copy(loaded = false)) == null, "unloaded playback cannot continue")
    checkCase(freshContinuation(playback = continuationPlayback.copy(durationMs = 0)) == null, "unknown playback duration fails closed")
    checkCase(freshContinuation(playback = continuationPlayback.copy(positionMs = 100001)) == null, "out-of-range playback position fails closed")
    checkCase(freshContinuation(playback = continuationPlayback.copy(accountFingerprint = "ab".repeat(32))) == null, "account snapshot drift blocks continuation")
    checkCase(freshContinuation(playback = continuationPlayback.copy(libraryItemFingerprint = "cd".repeat(32))) == null, "LibraryItem snapshot drift blocks continuation")
    checkCase(freshContinuation(playback = continuationPlayback.copy(seriesId = "tt999")) == null, "series identity drift blocks continuation")
    checkCase(freshContinuation(playback = continuationPlayback.copy(videoId = "s3e1")) == null, "terminal Story Order identity has no playback intent")
    checkCase(freshContinuation(playback = continuationPlayback.copy(videoId = "s1e1" + 0.toChar())) == null, "control-bearing playback identity fails closed")
    val generationGuard = TvWatchedCoordinator()
    checkCase(generationGuard.prepareStoryContinuation(
        state, continuationPlayback.copy(generation = 42, videoId = "s1e2"),
        StoryContinuationTrigger.ManualNext, "MANUAL_NEXT", true
    )?.nextVideoId == "s2e1", "new playback generation can prepare its exact next stable identity")
    checkCase(generationGuard.prepareStoryContinuation(
        state, continuationPlayback.copy(generation = 41),
        StoryContinuationTrigger.ManualNext, "MANUAL_NEXT", true
    ) == null, "late older playback generation cannot reset continuation state")
    val staleActuationGuard = TvWatchedCoordinator()
    val staleActuationIntent = checkNotNull(staleActuationGuard.prepareStoryContinuation(
        state, continuationPlayback.copy(generation = 41),
        StoryContinuationTrigger.ManualNext, "MANUAL_NEXT", true
    ))
    checkNotNull(staleActuationGuard.prepareStoryContinuation(
        state, continuationPlayback.copy(generation = 42, videoId = "s1e2"),
        StoryContinuationTrigger.ManualNext, "MANUAL_NEXT", true
    ))
    checkCase(!staleActuationGuard.isStoryContinuationCurrent(
        staleActuationIntent, state, continuationPlayback.copy(generation = 41)
    ), "older continuation intent cannot validate after a newer generation becomes active")

    val rejectedGenerationGuard = TvWatchedCoordinator()
    checkCase(rejectedGenerationGuard.prepareStoryContinuation(
        state,
        continuationPlayback.copy(generation = 50, videoId = "s1e1"),
        StoryContinuationTrigger.ManualNext,
        "MANUAL_NEXT",
        true
    )?.nextVideoId == "special", "valid active generation prepares its first continuation")
    checkCase(rejectedGenerationGuard.prepareStoryContinuation(
        state.copy(accountFingerprint = "0".repeat(64)),
        continuationPlayback.copy(
            generation = 1000,
            videoId = "s2e1",
            accountFingerprint = "0".repeat(64)
        ),
        StoryContinuationTrigger.ManualNext,
        "MANUAL_NEXT",
        true
    ) == null, "placeholder callback cannot advance the continuation generation")
    checkCase(rejectedGenerationGuard.prepareStoryContinuation(
        state,
        continuationPlayback.copy(generation = 1001, videoId = "s2e1"),
        StoryContinuationTrigger.ManualNext,
        "PROGRAMMATIC",
        true
    ) == null, "programmatic callback cannot advance the continuation generation")
    checkCase(rejectedGenerationGuard.prepareStoryContinuation(
        state,
        continuationPlayback.copy(generation = 50, videoId = "s1e2"),
        StoryContinuationTrigger.ManualNext,
        "MANUAL_NEXT",
        true
    )?.nextVideoId == "s2e1",
        "rejected higher-generation callbacks cannot poison the valid active generation")

    val continuationDelimiterLeftState = state.copy(
        seriesId = "series|part",
        readyMetaId = "series|part",
        videos = listOf(
            CanonicalEpisode("episode", 1, 1, "2025-01-01T00:00:00Z"),
            CanonicalEpisode("next-left", 1, 2, "2025-01-08T00:00:00Z")
        ),
        storyOrder = listOf("episode", "next-left")
    )
    val continuationDelimiterRightState = state.copy(
        seriesId = "series",
        readyMetaId = "series",
        videos = listOf(
            CanonicalEpisode("part|episode", 1, 1, "2025-01-01T00:00:00Z"),
            CanonicalEpisode("next-right", 1, 2, "2025-01-08T00:00:00Z")
        ),
        storyOrder = listOf("part|episode", "next-right")
    )
    val continuationDelimiterCoordinator = TvWatchedCoordinator()
    checkCase(continuationDelimiterCoordinator.prepareStoryContinuation(
        continuationDelimiterLeftState,
        continuationPlayback.copy(
            generation = 43,
            seriesId = "series|part",
            videoId = "episode"
        ),
        StoryContinuationTrigger.ManualNext,
        "MANUAL_NEXT",
        true
    )?.nextVideoId == "next-left",
        "first delimiter-bearing continuation identity is admitted")
    checkCase(continuationDelimiterCoordinator.prepareStoryContinuation(
        continuationDelimiterRightState,
        continuationPlayback.copy(
            generation = 43,
            seriesId = "series",
            videoId = "part|episode"
        ),
        StoryContinuationTrigger.ManualNext,
        "MANUAL_NEXT",
        true
    )?.nextVideoId == "next-right",
        "structural continuation identity distinguishes delimiter-bearing stable IDs")

    val menu = watched.seriesMenu(state, SeriesViewMode.StoryOrder)
    checkCase(menu?.activeView == SeriesViewMode.StoryOrder, "valid Story Order view remains selected")
    checkCase(menu?.items?.map { it.action } == listOf(
        SeriesMenuAction.ShowSeasons,
        SeriesMenuAction.ShowStoryOrder,
        SeriesMenuAction.MarkReleasedWatched,
        SeriesMenuAction.MarkReleasedUnwatched
    ), "series menu exposes exact view and title actions")
    checkCase(menu?.items?.all { it.focusable } == true, "every TV series menu item is remote focusable")
    checkCase(watched.activateSeriesMenu(menu!!, state, SeriesMenuAction.ShowStoryOrder, "DPAD_DOWN") == null, "remote navigation never activates a menu item")
    checkCase(
        watched.activateSeriesMenu(menu, state, SeriesMenuAction.ShowStoryOrder, "DPAD_CENTER") ==
            TvSeriesMenuSelection.View(SeriesViewMode.StoryOrder),
        "D-pad centre activates Story Order view"
    )
    checkCase(
        watched.activateSeriesMenu(menu, state, SeriesMenuAction.ShowSeasons, "ENTER") ==
            TvSeriesMenuSelection.View(SeriesViewMode.Seasons),
        "Enter activates ordinary seasons view"
    )
    val menuWatched = watched.activateSeriesMenu(menu, state, SeriesMenuAction.MarkReleasedWatched, "ENTER") as? TvSeriesMenuSelection.Watched
    checkCase(menuWatched?.plan?.watched == true && menuWatched.plan.selectedIds.contains("special"), "focused watched action creates released-story confirmation plan")
    val menuUnwatched = watched.activateSeriesMenu(menu, state, SeriesMenuAction.MarkReleasedUnwatched, "DPAD_CENTER") as? TvSeriesMenuSelection.Watched
    checkCase(menuUnwatched?.plan?.watched == false, "focused unwatched action creates separate confirmation plan")
    val invalidStoryState = state.copy(storyOrder=listOf("s1e1", "extra"))
    val fallbackMenu = watched.seriesMenu(invalidStoryState, SeriesViewMode.StoryOrder)
    checkCase(fallbackMenu?.activeView == SeriesViewMode.Seasons, "invalid Story Order request falls back to seasons")
    checkCase(fallbackMenu?.items?.none { it.action == SeriesMenuAction.ShowStoryOrder } == true, "invalid Story Order selector is not exposed")
    checkCase(watched.activateSeriesMenu(fallbackMenu!!, invalidStoryState, SeriesMenuAction.ShowStoryOrder, "ENTER") == null, "absent Story Order item cannot be activated")
    checkCase(watched.activateSeriesMenu(menu, state.copy(libraryReady=false), SeriesMenuAction.MarkReleasedWatched, "ENTER") == null, "stale menu cannot create watched plan after library readiness loss")
    checkCase(watched.activateSeriesMenu(
        menu,
        state.copy(seriesId = "tt999", readyMetaId = "tt999"),
        SeriesMenuAction.MarkReleasedWatched,
        "ENTER"
    ) == null, "stale TV title action cannot cross into another series with the same menu shape")
    val laterSameReleaseMembership = state.copy(now = Instant.parse("2026-10-12T13:00:01Z"))
    checkCase(watched.activateSeriesMenu(
        menu,
        laterSameReleaseMembership,
        SeriesMenuAction.MarkReleasedWatched,
        "ENTER"
    ) is TvSeriesMenuSelection.Watched,
        "ordinary clock drift preserves an unchanged TV released-membership presentation")
    checkCase(watched.activateSeriesMenu(
        menu,
        state.copy(now = Instant.parse("2036-10-12T13:00:00Z")),
        SeriesMenuAction.MarkReleasedWatched,
        "ENTER"
    ) == null, "stale TV title action cannot absorb a newly released episode")
    checkCase(watched.seriesMenu(state.copy(mediaType="movie"), SeriesViewMode.Seasons) == null, "series menu is absent for movie metadata")
    checkCase(watched.seriesMenu(state.copy(metaReady=false), SeriesViewMode.Seasons) == null, "series menu is absent before metadata readiness")

    val mobileStoryView = watched.mobileSeriesViews(state, SeriesViewMode.StoryOrder)
    checkCase(mobileStoryView?.activeView == SeriesViewMode.StoryOrder, "mobile Story Order request remains selected when valid")
    checkCase(mobileStoryView?.videos?.map { it.id } ==
        listOf("s1e1", "special", "s1e2", "s2e1", "s2e2", "s3e1"), "mobile Story Order uses exact stable-ID sequence")
    checkCase(mobileStoryView?.videos?.get(1) === canonical[5], "mobile Story Order preserves original canonical episode object")
    checkCase(mobileStoryView?.items?.map { it.mode } ==
        listOf(SeriesViewMode.Seasons, SeriesViewMode.StoryOrder), "mobile view selector exposes Seasons and Story Order")
    checkCase(mobileStoryView?.items?.all { it.tappable } == true, "mobile view selector exposes explicit tap targets")
    val mobileSeasonsView = watched.mobileSeriesViews(state, SeriesViewMode.Seasons)
    checkCase(mobileSeasonsView?.activeView == SeriesViewMode.Seasons &&
        mobileSeasonsView.videos.first() === canonical.first() &&
        mobileSeasonsView.videos.last() === canonical.last(), "ordinary mobile Seasons preserves canonical objects and ancillary material")
    checkCase(watched.activateMobileSeriesView(
        mobileSeasonsView!!, state, SeriesViewMode.StoryOrder, "PROGRAMMATIC", true
    ) == null, "programmatic mobile view selection fails closed")
    checkCase(watched.activateMobileSeriesView(
        mobileSeasonsView, state, SeriesViewMode.StoryOrder, "TAP", false
    ) == null, "untrusted mobile view tap fails closed")
    checkCase(watched.activateMobileSeriesView(
        mobileSeasonsView, state, SeriesViewMode.StoryOrder, "TAP", true
    ) == MobileSeriesViewSelection(SeriesViewMode.StoryOrder), "trusted tap selects mobile Story Order view")
    checkCase(watched.activateMobileSeriesView(
        mobileStoryView!!, state, SeriesViewMode.Seasons, "TAP", true
    ) == MobileSeriesViewSelection(SeriesViewMode.Seasons), "trusted tap returns to ordinary mobile Seasons")
    val invalidMobileStory = watched.mobileSeriesViews(invalidStoryState, SeriesViewMode.StoryOrder)
    checkCase(invalidMobileStory?.activeView == SeriesViewMode.Seasons, "invalid mobile Story Order falls back to Seasons")
    checkCase(invalidMobileStory?.items?.map { it.mode } == listOf(SeriesViewMode.Seasons), "invalid mobile Story Order selector is omitted")
    checkCase(invalidMobileStory?.videos?.first() === canonical.first(), "mobile fallback retains original canonical Seasons objects")
    checkCase(watched.activateMobileSeriesView(
        invalidMobileStory!!, invalidStoryState, SeriesViewMode.StoryOrder, "TAP", true
    ) == null, "absent mobile Story Order item cannot be activated")
    checkCase(watched.activateMobileSeriesView(
        mobileSeasonsView, state.copy(storyOrderVersion = 2), SeriesViewMode.StoryOrder, "TAP", true
    ) == null, "stale mobile view presentation fails after Story Order changes")
    checkCase(watched.activateMobileSeriesView(
        mobileSeasonsView,
        state.copy(seriesId = "tt999", readyMetaId = "tt999"),
        SeriesViewMode.StoryOrder,
        "TAP",
        true
    ) == null, "stale mobile view cannot cross into another series with the same selector shape")
    val ordinaryMobile = watched.mobileSeriesViews(
        state.copy(storyOrder = null, storyOrderVersion = null), SeriesViewMode.StoryOrder
    )
    checkCase(ordinaryMobile?.activeView == SeriesViewMode.Seasons &&
        ordinaryMobile.items.map { it.mode } == listOf(SeriesViewMode.Seasons), "ordinary metadata remains an unchanged Seasons-only mobile view")
    checkCase(watched.mobileSeriesViews(state.copy(mediaType = "movie"), SeriesViewMode.Seasons) == null, "mobile series view is absent for movie metadata")
    checkCase(watched.mobileSeriesViews(state.copy(metaReady = false), SeriesViewMode.Seasons) == null, "mobile series view waits for metadata readiness")
    checkCase(watched.mobileSeriesViews(
        state.copy(seriesId = " tt123", readyMetaId = " tt123"), SeriesViewMode.Seasons
    ) == null, "mobile series view rejects padded series identity")
    checkCase(watched.mobileSeriesViews(
        state.copy(videos = canonical + canonical.first()), SeriesViewMode.Seasons
    ) == null, "mobile series view rejects duplicate canonical identity")
    checkCase(watched.mobileSeriesViews(
        state.copy(videos = controlVideos, storyOrder = controlOrder), SeriesViewMode.Seasons
    ) == null, "mobile series view rejects control-bearing canonical identity")

    val watchedMarkers = SeriesWatchedMarkerSnapshot(
        state.accountFingerprint,
        state.libraryItemFingerprint,
        state.seriesId,
        setOf("s1e1", "special", "extra")
    )
    malformedStableIds.forEachIndexed { index, malformedId ->
        checkCase(watched.seriesEpisodeRows(
            state,
            SeriesViewMode.Seasons,
            watchedMarkers.copy(watchedVideoIds = setOf(malformedId))
        ) == null, "malformed surrogate[$index] watched marker identity fails closed")
    }
    val storyRows = watched.seriesEpisodeRows(state, SeriesViewMode.StoryOrder, watchedMarkers)
    checkCase(storyRows?.map { it.episode.id } ==
        listOf("s1e1", "special", "s1e2", "s2e1", "s2e2", "s3e1"), "Story Order rows retain exact stable-ID sequence")
    checkCase(storyRows?.map { it.episode.id to it.watched }?.toMap()?.get("special") == true, "narrative special keeps its watched marker by stable ID")
    checkCase(storyRows?.map { it.episode.id to it.watched }?.toMap()?.get("s1e2") == false, "unwatched Story Order episode remains unwatched")
    checkCase(storyRows?.get(1)?.episode === canonical[5], "watched Story Order row preserves original canonical object")
    checkCase(storyRows?.none { it.episode.id == "extra" } == true, "ancillary marker does not inject omitted episode into Story Order")
    val seasonRows = watched.seriesEpisodeRows(state, SeriesViewMode.Seasons, watchedMarkers)
    checkCase(seasonRows?.first()?.episode === canonical.first() &&
        seasonRows?.last()?.episode === canonical.last(), "Seasons watched rows preserve original canonical objects")
    checkCase(seasonRows?.first { it.episode.id == "special" }?.watched == true &&
        seasonRows.first { it.episode.id == "extra" }.watched, "Seasons keeps narrative and ancillary markers on their own IDs")
    val storyMarkerMap = storyRows!!.associate { it.episode.id to it.watched }
    val seasonMarkerMap = seasonRows!!.associate { it.episode.id to it.watched }
    checkCase(storyMarkerMap.all { (id, marker) -> seasonMarkerMap[id] == marker }, "switching views preserves every shared watched marker by stable ID")
    checkCase(watched.seriesEpisodeRows(
        state, SeriesViewMode.StoryOrder, watchedMarkers.copy(watchedVideoIds = emptySet())
    )?.none { it.watched } == true, "empty authoritative marker set renders every Story Order row unwatched")
    val invalidStoryRows = watched.seriesEpisodeRows(invalidStoryState, SeriesViewMode.StoryOrder, watchedMarkers)
    checkCase(invalidStoryRows?.map { it.episode.id } == canonical.map { it.id }, "invalid Story Order marker rendering falls back to canonical Seasons")
    checkCase(invalidStoryRows?.first { it.episode.id == "extra" }?.watched == true, "fallback Seasons retains ancillary marker by stable ID")
    checkCase(watched.seriesEpisodeRows(
        state, SeriesViewMode.Seasons, watchedMarkers.copy(accountFingerprint = "ab".repeat(32))
    ) == null, "account snapshot drift blocks watched marker rendering")
    checkCase(watched.seriesEpisodeRows(
        state, SeriesViewMode.Seasons, watchedMarkers.copy(libraryItemFingerprint = "cd".repeat(32))
    ) == null, "LibraryItem snapshot drift blocks watched marker rendering")
    checkCase(watched.seriesEpisodeRows(
        state, SeriesViewMode.Seasons, watchedMarkers.copy(seriesId = "tt999")
    ) == null, "series identity drift blocks watched marker rendering")
    checkCase(watched.seriesEpisodeRows(
        state, SeriesViewMode.Seasons, watchedMarkers.copy(watchedVideoIds = setOf("unknown"))
    ) == null, "unknown watched marker identity fails closed")
    checkCase(watched.seriesEpisodeRows(
        state, SeriesViewMode.Seasons, watchedMarkers.copy(watchedVideoIds = setOf("s1e1" + 0.toChar()))
    ) == null, "control-bearing watched marker identity fails closed")
    checkCase(watched.seriesEpisodeRows(
        state, SeriesViewMode.Seasons, watchedMarkers.copy(accountFingerprint = "0".repeat(64))
    ) == null, "placeholder account marker snapshot fails closed")
    checkCase(watched.seriesEpisodeRows(
        state.copy(libraryReady = false), SeriesViewMode.Seasons, watchedMarkers
    ) == null, "watched marker rendering requires authoritative LibraryItem readiness")
    checkCase(watched.seriesEpisodeRows(
        state.copy(videos = canonical + canonical.first()), SeriesViewMode.Seasons, watchedMarkers
    ) == null, "duplicate canonical identity blocks watched marker rendering")

    val mobile = watched.mobileSeriesActions(state)
    checkCase(mobile?.items?.map { it.action } == listOf(
        MobileSeriesAction.MarkReleasedWatched,
        MobileSeriesAction.MarkReleasedUnwatched
    ), "mobile series actions expose exact title operations")
    checkCase(mobile?.items?.all { it.tappable } == true, "mobile series actions are explicit tap targets")
    checkCase(watched.activateMobileSeriesAction(mobile!!, state, MobileSeriesAction.MarkReleasedWatched, "PROGRAMMATIC", true) == null, "programmatic mobile activation fails closed")
    checkCase(watched.activateMobileSeriesAction(mobile, state, MobileSeriesAction.MarkReleasedWatched, "TAP", false) == null, "untrusted mobile tap fails closed")
    val mobileWatched = watched.activateMobileSeriesAction(mobile, state, MobileSeriesAction.MarkReleasedWatched, "TAP", true)
    checkCase(mobileWatched?.plan?.watched == true && mobileWatched.plan.selectedIds.contains("special"), "trusted mobile tap creates released-story confirmation plan")
    val mobileUnwatched = watched.activateMobileSeriesAction(mobile, state, MobileSeriesAction.MarkReleasedUnwatched, "TAP", true)
    checkCase(mobileUnwatched?.plan?.watched == false, "mobile unwatched action remains a separate confirmation plan")
    checkCase(watched.activateMobileSeriesAction(mobile, state.copy(libraryReady=false), MobileSeriesAction.MarkReleasedWatched, "TAP", true) == null, "stale mobile action snapshot fails closed")
    checkCase(watched.activateMobileSeriesAction(
        mobile,
        state.copy(seriesId = "tt999", readyMetaId = "tt999"),
        MobileSeriesAction.MarkReleasedWatched,
        "TAP",
        true
    ) == null, "stale mobile title action cannot cross into another series with the same action shape")
    checkCase(watched.activateMobileSeriesAction(
        mobile,
        laterSameReleaseMembership,
        MobileSeriesAction.MarkReleasedWatched,
        "TAP",
        true
    ) is MobileSeriesActionSelection,
        "ordinary clock drift preserves an unchanged mobile released-membership presentation")
    checkCase(watched.mobileSeriesActions(state.copy(mediaType="movie")) == null, "mobile title actions are absent for movie metadata")
    checkCase(watched.mobileSeriesActions(state.copy(accountFingerprint="0".repeat(64))) == null, "mobile title actions require a genuine account fingerprint")
    checkCase(watched.confirmMobile(mobileWatched!!.plan, state, MobileWatchedConfirmation(false, "TAP_CONFIRM", true, mobileWatched.plan.fingerprint)) == null, "hidden mobile confirmation cannot dispatch")
    checkCase(watched.confirmMobile(mobileWatched.plan, state, MobileWatchedConfirmation(true, "PROGRAMMATIC", true, mobileWatched.plan.fingerprint)) == null, "programmatic mobile confirmation cannot dispatch")
    checkCase(watched.confirmMobile(mobileWatched.plan, state, MobileWatchedConfirmation(true, "TAP_CONFIRM", false, mobileWatched.plan.fingerprint)) == null, "untrusted mobile confirmation cannot dispatch")
    checkCase(watched.confirmMobile(mobileUnwatched!!.plan, state, MobileWatchedConfirmation(true, "TAP_CONFIRM", true, mobileUnwatched.plan.fingerprint)) == null, "mobile unwatch requires separate acknowledgement")
    val mobileConfirmed = watched.confirmMobile(mobileWatched.plan, state, MobileWatchedConfirmation(true, "TAP_CONFIRM", true, mobileWatched.plan.fingerprint))
    checkCase(mobileConfirmed?.coreAction?.get("action") == "MetaDetails", "trusted mobile confirmation returns the existing Core title action")
    checkCase(watched.confirm(mobileWatched.plan, state, TvWatchedConfirmation(true, "ENTER", mobileWatched.plan.fingerprint)) == null, "one-use dispatch is shared across mobile and TV")

    checkCase(runCatching { TvWatchedCoordinator(0) }.isFailure,
        "watched dispatch capacity cannot be disabled")
    checkCase(runCatching { TvWatchedCoordinator(257) }.isFailure,
        "watched dispatch capacity cannot exceed the fixed safety ceiling")
    val boundedDispatchCoordinator = TvWatchedCoordinator(maxWatchedDispatches = 1)
    val boundedWatchedPlan = boundedDispatchCoordinator.prepare(
        state, WatchedScope.Series, true
    )!!
    val boundedUnwatchedPlan = boundedDispatchCoordinator.prepare(
        state, WatchedScope.Series, false
    )!!
    checkCase(boundedDispatchCoordinator.confirm(
        boundedWatchedPlan,
        state,
        TvWatchedConfirmation(true, "ENTER", boundedWatchedPlan.fingerprint)
    ) != null, "first watched dispatch is admitted within the bounded ledger")
    checkCase(boundedDispatchCoordinator.confirm(
        boundedUnwatchedPlan,
        state,
        TvWatchedConfirmation(true, "ENTER", boundedUnwatchedPlan.fingerprint, true)
    ) == null, "full watched dispatch ledger fails closed without evicting prior identity")
    checkCase(boundedDispatchCoordinator.confirm(
        boundedWatchedPlan,
        state,
        TvWatchedConfirmation(true, "ENTER", boundedWatchedPlan.fingerprint)
    ) == null, "capacity handling never reauthorises a prior watched dispatch")

    val completionCoordinator = TvWatchedCoordinator()
    val completionPlan = completionCoordinator.prepare(state, WatchedScope.Series, true)!!
    val completionDispatch = completionCoordinator.confirm(
        completionPlan,
        state,
        TvWatchedConfirmation(true, "ENTER", completionPlan.fingerprint)
    )!!
    val completedState = state.copy(
        libraryItemFingerprint = "3706a7753f6e5ed9ffb01f9c27acb716650e28775e65b069f8675c16384295c7"
    )
    val completedIds = setOf("s1e1", "s1e2", "s2e1", "s2e2", "special", "extra")
    val coreCompletion = CoreWatchedCompletionSnapshot(
        coreAccepted = true,
        planFingerprint = completionPlan.fingerprint,
        dispatchedCoreAction = completionDispatch.coreAction,
        previousAccountFingerprint = state.accountFingerprint,
        previousLibraryItemFingerprint = state.libraryItemFingerprint,
        accountFingerprint = completedState.accountFingerprint,
        libraryItemFingerprint = completedState.libraryItemFingerprint,
        seriesId = completedState.seriesId,
        watchedVideoIds = completedIds
    )
    checkCase(completionCoordinator.reconcileCoreCompletion(
        completionPlan, state, completedState, coreCompletion.copy(coreAccepted = false)
    ) == null, "rejected Core result cannot reconcile watched markers")
    checkCase(completionCoordinator.reconcileCoreCompletion(
        completionPlan, state, completedState, coreCompletion.copy(planFingerprint = "0".repeat(64))
    ) == null, "completion must bind the exact dispatched plan")
    checkCase(completionCoordinator.reconcileCoreCompletion(
        completionPlan, state, completedState, coreCompletion.copy(dispatchedCoreAction = emptyMap())
    ) == null, "completion must bind the exact dispatched Core action")
    checkCase(completionCoordinator.reconcileCoreCompletion(
        completionPlan, state, completedState,
        coreCompletion.copy(previousLibraryItemFingerprint = "ab".repeat(32))
    ) == null, "completion rejects pre-dispatch LibraryItem drift")
    val switchedAccountState = completedState.copy(accountFingerprint = "ab".repeat(32))
    checkCase(completionCoordinator.reconcileCoreCompletion(
        completionPlan,
        state,
        switchedAccountState,
        coreCompletion.copy(accountFingerprint = switchedAccountState.accountFingerprint)
    ) == null, "completion rejects account switching")
    checkCase(completionCoordinator.reconcileCoreCompletion(
        completionPlan,
        state,
        completedState,
        coreCompletion.copy(libraryItemFingerprint = "cd".repeat(32))
    ) == null, "completion rejects authoritative LibraryItem fingerprint mismatch")
    checkCase(completionCoordinator.reconcileCoreCompletion(
        completionPlan,
        state,
        completedState,
        coreCompletion.copy(watchedVideoIds = completedIds + "unknown")
    ) == null, "completion rejects unknown watched marker identity")
    checkCase(completionCoordinator.reconcileCoreCompletion(
        completionPlan,
        state,
        completedState,
        coreCompletion.copy(watchedVideoIds = setOf("extra"))
    ) == null, "watched completion requires every selected released story ID")
    val reconciledMarkers = completionCoordinator.reconcileCoreCompletion(
        completionPlan, state, completedState, coreCompletion
    )
    checkCase(reconciledMarkers == SeriesWatchedMarkerSnapshot(
        completedState.accountFingerprint,
        completedState.libraryItemFingerprint,
        completedState.seriesId,
        completedIds
    ), "accepted Core readback yields the authoritative stable-ID marker snapshot")
    checkCase(completionCoordinator.reconcileCoreCompletion(
        completionPlan, state, completedState, coreCompletion
    ) == null, "Core completion reconciliation is one use")
    val reconciledRows = completionCoordinator.seriesEpisodeRows(
        completedState, SeriesViewMode.StoryOrder, reconciledMarkers!!
    )
    checkCase(completionPlan.selectedIds.all { id ->
        reconciledRows?.firstOrNull { it.episode.id == id }?.watched == true
    }, "accepted title completion renders all released story markers from Core readback")
    checkCase(reconciledRows?.firstOrNull { it.episode.id == "extra" } == null,
        "authoritative ancillary marker does not inject an omitted episode into Story Order")

    val unwatchCoordinator = TvWatchedCoordinator()
    val unwatchPlan = unwatchCoordinator.prepare(state, WatchedScope.Series, false)!!
    val unwatchDispatch = unwatchCoordinator.confirm(
        unwatchPlan,
        state,
        TvWatchedConfirmation(true, "ENTER", unwatchPlan.fingerprint, true)
    )!!
    val unwatchedState = state.copy(
        libraryItemFingerprint = "9d151c571603b27219099899909cb92d705214e9987abea05ff09734ae146dac"
    )
    val unwatchCompletion = CoreWatchedCompletionSnapshot(
        true,
        unwatchPlan.fingerprint,
        unwatchDispatch.coreAction,
        state.accountFingerprint,
        state.libraryItemFingerprint,
        unwatchedState.accountFingerprint,
        unwatchedState.libraryItemFingerprint,
        unwatchedState.seriesId,
        setOf("extra")
    )
    val unwatchedMarkers = unwatchCoordinator.reconcileCoreCompletion(
        unwatchPlan, state, unwatchedState, unwatchCompletion
    )
    checkCase(unwatchedMarkers?.watchedVideoIds == setOf("extra"),
        "accepted unwatched completion preserves unrelated authoritative markers")
    checkCase(unwatchPlan.selectedIds.none { it in unwatchedMarkers!!.watchedVideoIds },
        "accepted unwatched completion clears every selected released story marker")
    val seasonSurface = TvWatchedCoordinator()
    val tvSeasonActions = seasonSurface.tvSeasonActions(state, 2)
    checkCase(tvSeasonActions?.seasonNumber == 2, "TV season controls bind the active season number")
    checkCase(tvSeasonActions?.items?.map { it.action } == listOf(
        SeasonWatchedAction.MarkSeasonWatched,
        SeasonWatchedAction.MarkSeasonUnwatched
    ), "TV season context exposes watched and unwatched controls")
    checkCase(tvSeasonActions?.items?.all { it.focusable && it.planFingerprint.length == 64 } == true,
        "TV season controls are focusable and snapshot bound")
    checkCase(tvSeasonActions?.items?.none { it.label.contains("Clear Progress") } == true,
        "season watched controls remain distinct from Clear Progress")
    checkCase(seasonSurface.tvSeasonActions(state, 0) == null, "season zero controls stay absent")
    checkCase(seasonSurface.tvSeasonActions(state, -1) == null, "negative season controls stay absent")
    checkCase(seasonSurface.tvSeasonActions(state, 4) == null, "missing season controls stay absent")
    checkCase(seasonSurface.tvSeasonActions(state, 3) == null, "future season controls stay absent")
    checkCase(seasonSurface.activateTvSeasonAction(
        tvSeasonActions!!, state, SeasonWatchedAction.MarkSeasonWatched, "DPAD_DOWN"
    ) == null, "TV season navigation cannot activate a watched action")
    checkCase(seasonSurface.activateTvSeasonAction(
        tvSeasonActions,
        state.copy(libraryItemFingerprint = "ab".repeat(32)),
        SeasonWatchedAction.MarkSeasonWatched,
        "ENTER"
    ) == null, "TV season activation rejects LibraryItem snapshot drift")
    val tvSeasonWatched = seasonSurface.activateTvSeasonAction(
        tvSeasonActions, state, SeasonWatchedAction.MarkSeasonWatched, "DPAD_CENTER"
    )
    checkCase(tvSeasonWatched?.plan?.scope == WatchedScope.Season(2) &&
        tvSeasonWatched.plan.selectedIds == listOf("s2e1", "s2e2"),
        "trusted TV season activation returns the exact canonical season plan")

    val mobileSeasonActions = seasonSurface.mobileSeasonActions(state, 2)
    checkCase(mobileSeasonActions?.items?.map { it.action } == listOf(
        SeasonWatchedAction.MarkSeasonWatched,
        SeasonWatchedAction.MarkSeasonUnwatched
    ), "mobile season context exposes watched and unwatched controls")
    checkCase(mobileSeasonActions?.items?.all { it.tappable && it.planFingerprint.length == 64 } == true,
        "mobile season controls are tappable and snapshot bound")
    checkCase(seasonSurface.activateMobileSeasonAction(
        mobileSeasonActions!!, state, SeasonWatchedAction.MarkSeasonWatched, "PROGRAMMATIC", true
    ) == null, "programmatic mobile season activation fails closed")
    checkCase(seasonSurface.activateMobileSeasonAction(
        mobileSeasonActions, state, SeasonWatchedAction.MarkSeasonWatched, "TAP", false
    ) == null, "untrusted mobile season activation fails closed")
    checkCase(seasonSurface.activateMobileSeasonAction(
        mobileSeasonActions,
        state.copy(accountFingerprint = "cd".repeat(32)),
        SeasonWatchedAction.MarkSeasonWatched,
        "TAP",
        true
    ) == null, "mobile season activation rejects account snapshot drift")
    val mobileSeasonWatched = seasonSurface.activateMobileSeasonAction(
        mobileSeasonActions, state, SeasonWatchedAction.MarkSeasonWatched, "TAP", true
    )
    checkCase(mobileSeasonWatched?.plan == tvSeasonWatched?.plan,
        "TV and mobile season controls resolve the same Core plan")
    val seasonDispatch = seasonSurface.confirmMobile(
        mobileSeasonWatched!!.plan,
        state,
        MobileWatchedConfirmation(true, "TAP_CONFIRM", true, mobileSeasonWatched.plan.fingerprint)
    )
    val seasonDispatchArgs = seasonDispatch?.coreAction?.get("args") as? Map<*, *>
    checkCase(seasonDispatchArgs?.get("action") == "MarkSeasonAsWatched" &&
        seasonDispatchArgs["args"] == listOf(2, true),
        "mobile season confirmation emits the existing exact Core season action")
    checkCase(seasonSurface.confirm(
        tvSeasonWatched!!.plan,
        state,
        TvWatchedConfirmation(true, "ENTER", tvSeasonWatched.plan.fingerprint)
    ) == null, "one-use season dispatch is shared across mobile and TV")

    val seasonCompletedState = state.copy(
        libraryItemFingerprint = "4b56a215d184dd3291afc54283f915452311a5153378392f483513aacfdb11a5"
    )
    val seasonCompletion = CoreWatchedCompletionSnapshot(
        true,
        mobileSeasonWatched.plan.fingerprint,
        seasonDispatch!!.coreAction,
        state.accountFingerprint,
        state.libraryItemFingerprint,
        seasonCompletedState.accountFingerprint,
        seasonCompletedState.libraryItemFingerprint,
        seasonCompletedState.seriesId,
        setOf("s1e1", "s2e1", "s2e2", "extra")
    )
    val seasonMarkers = seasonSurface.reconcileCoreCompletion(
        mobileSeasonWatched.plan, state, seasonCompletedState, seasonCompletion
    )
    checkCase(seasonMarkers?.watchedVideoIds?.containsAll(listOf("s2e1", "s2e2")) == true,
        "Core-accepted season completion exposes both selected stable-ID markers")
    checkCase(seasonMarkers?.watchedVideoIds?.contains("extra") == true,
        "season completion preserves unrelated authoritative markers")

    val mobileSeasonUnwatched = seasonSurface.activateMobileSeasonAction(
        seasonSurface.mobileSeasonActions(state, 1)!!,
        state,
        SeasonWatchedAction.MarkSeasonUnwatched,
        "TAP",
        true
    )
    checkCase(mobileSeasonUnwatched?.plan?.scope == WatchedScope.Season(1) &&
        mobileSeasonUnwatched.plan.watched == false,
        "mobile season unwatched control returns a separate season plan")
    checkCase(seasonSurface.confirmMobile(
        mobileSeasonUnwatched!!.plan,
        state,
        MobileWatchedConfirmation(true, "TAP_CONFIRM", true, mobileSeasonUnwatched.plan.fingerprint)
    ) == null, "season unwatched confirmation requires separate acknowledgement")
    val seasonUnwatchDispatch = seasonSurface.confirmMobile(
        mobileSeasonUnwatched.plan,
        state,
        MobileWatchedConfirmation(
            true, "TAP_CONFIRM", true, mobileSeasonUnwatched.plan.fingerprint, true
        )
    )
    val seasonUnwatchArgs = seasonUnwatchDispatch?.coreAction?.get("args") as? Map<*, *>
    checkCase(seasonUnwatchArgs?.get("action") == "MarkSeasonAsWatched" &&
        seasonUnwatchArgs["args"] == listOf(1, false),
        "acknowledged mobile season unwatched emits the exact Core season action")
    checkCase(seasonSurface.mobileSeasonActions(
        state.copy(videos = canonical.map {
            if (it.id == "s2e2") it.copy(releasedAt = null) else it
        }),
        2
    ) == null, "undated episode suppresses both mobile season controls")

    val title = watched.prepare(state, WatchedScope.Series, true)
    checkCase(title != null && title.selectedIds == listOf("s1e1", "s1e2", "s2e1", "s2e2", "special"), "released story excludes future and ancillary")
    checkCase(watched.prepare(state, WatchedScope.Season(3), true) == null, "future season watched refused")
    checkCase(watched.prepare(state, WatchedScope.Season(3), false) == null, "future season unwatched refused")
    checkCase(watched.prepare(state, WatchedScope.Season(0), true) == null, "season zero refused")
    checkCase(watched.prepare(state, WatchedScope.Season(-1), true) == null, "negative season refused")
    val season = watched.prepare(state, WatchedScope.Season(2), true)
    checkCase(season?.selectedIds == listOf("s2e1", "s2e2"), "canonical season scope")
    checkCase(watched.confirm(season!!, state, TvWatchedConfirmation(true,"DPAD_DOWN",season.fingerprint)) == null, "no mutation on focus navigation")
    checkCase(watched.confirm(season, state, TvWatchedConfirmation(false,"ENTER",season.fingerprint)) == null, "no action without focus")
    checkCase(watched.confirm(season, state.copy(libraryItemFingerprint = "c".repeat(64)), TvWatchedConfirmation(true,"ENTER",season.fingerprint)) == null, "stale watched state fails closed")
    checkCase(watched.confirm(season, state.copy(accountFingerprint = "d".repeat(64)), TvWatchedConfirmation(true,"ENTER",season.fingerprint)) == null, "account switch fails closed")
    val confirmed = watched.confirm(season, state, TvWatchedConfirmation(true,"ENTER",season.fingerprint))
    val nestedAction = confirmed?.coreAction?.get("args") as? Map<*, *>
    checkCase(nestedAction?.get("action") == "MarkSeasonAsWatched", "exact Core season action")
    checkCase(nestedAction?.get("args") == listOf(2,true), "exact season action args")
    checkCase(watched.confirm(season, state, TvWatchedConfirmation(true,"ENTER",season.fingerprint)) == null, "one-use confirmation")
    val futureUnknown = state.copy(videos = canonical.map { if (it.id == "s2e2") it.copy(releasedAt = null) else it })
    checkCase(watched.prepare(futureUnknown, WatchedScope.Season(2), true) == null, "undated season fails closed")
    checkCase(watched.prepare(futureUnknown, WatchedScope.Season(2), false) == null, "undated season unwatch fails closed")
    val remove = watched.prepare(state, WatchedScope.Season(1), false)!!
    checkCase(watched.confirm(remove,state,TvWatchedConfirmation(true,"ENTER",remove.fingerprint)) == null,"unwatch separate acknowledgement")
    checkCase(watched.confirm(remove,state,TvWatchedConfirmation(true,"ENTER",remove.fingerprint,true))?.coreAction?.get("action") == "MetaDetails", "confirmed unwatched uses MetaDetails")
    checkCase(watched.prepare(state.copy(seriesId=" tt123", readyMetaId=" tt123"),WatchedScope.Series,true) == null,"padded series identity refused")
    checkCase(watched.prepare(state.copy(seriesId="tt123" + 0.toChar(), readyMetaId="tt123" + 0.toChar()),WatchedScope.Series,true) == null,"control-bearing series identity refused")
    checkCase(watched.prepare(state.copy(mediaType="movie"),WatchedScope.Series,true) == null,"non series metadata refused")
    checkCase(watched.prepare(state.copy(metaReady=false),WatchedScope.Series,true) == null,"no metadata fails closed")
    checkCase(watched.prepare(state.copy(libraryReady=false),WatchedScope.Series,true) == null,"no library readiness fails closed")
    checkCase(watched.prepare(state.copy(readyMetaId="wrong"),WatchedScope.Series,true) == null,"wrong canonical identity")
    checkCase(watched.prepare(state.copy(accountFingerprint="bad"),WatchedScope.Series,true) == null,"account fingerprint required")
    checkCase(watched.prepare(state.copy(accountFingerprint="0".repeat(64)),WatchedScope.Series,true) == null,"placeholder account fingerprint refused")
    checkCase(watched.prepare(state.copy(libraryItemFingerprint="f".repeat(64)),WatchedScope.Series,true) == null,"placeholder library fingerprint refused")
    checkCase(watched.prepare(state.copy(videos=canonical+canonical.first()),WatchedScope.Series,true) == null,"duplicate ID refused")
    checkCase(watched.prepare(state.copy(storyOrder=listOf("s1e1","extra")),WatchedScope.Series,true)?.selectedIds?.contains("special") == false,"invalid Story Order fails to ordinary episodes")
    val delimiterLeft = state.copy(
        videos = canonical + listOf(
            CanonicalEpisode("a", 0, 1, "u"),
            CanonicalEpisode("b", 0, 2, "v")
        ),
        storyOrder = null,
        storyOrderVersion = null
    )
    val delimiterRight = state.copy(
        videos = canonical + CanonicalEpisode("a/0/1/u|b", 0, 2, "v"),
        storyOrder = null,
        storyOrderVersion = null
    )
    val delimiterCoordinator = TvWatchedCoordinator()
    val delimiterLeftPlan = checkNotNull(
        delimiterCoordinator.prepare(delimiterLeft, WatchedScope.Series, true)
    )
    val delimiterRightPlan = checkNotNull(
        delimiterCoordinator.prepare(delimiterRight, WatchedScope.Series, true)
    )
    checkCase(delimiterLeftPlan.selectedIds == delimiterRightPlan.selectedIds &&
        delimiterLeftPlan.fingerprint != delimiterRightPlan.fingerprint,
        "length-prefixed watched plan identity distinguishes delimiter-bearing catalogue boundaries")
    checkCase(delimiterCoordinator.confirm(
        delimiterLeftPlan,
        delimiterRight,
        TvWatchedConfirmation(true, "ENTER", delimiterLeftPlan.fingerprint)
    ) == null, "delimiter-collision catalogue drift fails closed before Core dispatch")
    checkCase(canonical == before, "synthetic metadata unchanged")
    println("PASS: $assertions native TV skip and watched action safety assertions")
}
