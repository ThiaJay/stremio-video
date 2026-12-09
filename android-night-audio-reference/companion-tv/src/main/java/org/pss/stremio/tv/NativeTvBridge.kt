package org.pss.stremio.tv

import java.security.MessageDigest
import java.time.Instant

const val MAX_STORY_ITEMS = 10_000
private const val MAX_STABLE_ID_LENGTH = 240
private const val MAX_RELEASED_AT_LENGTH = 64

/** Shared canonical-account admission bounds retained for all Android title-action owners. */
object CanonicalWatchedBounds {
    const val MAX_CANONICAL_EPISODES = 10_000
    const val MAX_STABLE_ID_LENGTH = 240
    const val MAX_RELEASED_AT_LENGTH = 64
}

/**
 * Native Android TV integration boundary for the existing fork Stremio Core contracts.
 * This code has no Android or network dependencies and never contacts a Stremio account.
 * The private client owns binding it to its player and action dispatcher.
 */
enum class SkipKind { Intro, Recap, Outro, Preview }
enum class SkipMode { Ask, Always, Never }

data class CoreSkipSegment(
    val kind: SkipKind,
    val generation: Long,
    val videoId: String,
    val fromMs: Long,
    val toMs: Long,
    val durationMs: Long,
    val mode: SkipMode,
    val active: Boolean,
    val dismissed: Boolean,
    val seekToMs: Long?
)

data class TvPlaybackState(
    val generation: Long,
    val videoId: String,
    val positionMs: Long,
    val durationMs: Long,
    val loaded: Boolean,
    val paused: Boolean = false,
    val buffering: Boolean = false,
    val seeking: Boolean = false,
    val switchingSource: Boolean = false,
    val menuOpen: Boolean = false,
    val nextVideoPopupOpen: Boolean = false
)

data class SegmentIdentity(val generation: Long, val videoId: String, val kind: SkipKind, val fromMs: Long, val toMs: Long)

data class SkipPresentation(val label: String, val focusedIdentity: SegmentIdentity)

/** Core's DismissSkipSegment action must be processed before the current-media seek. */
data class NativeSkipCommand(val dismissCoreAction: Map<String, Any>, val seekWithinCurrentMediaMs: Long)

class TvSkipCoordinator(private val maxConsumption: Int = 64, private val creditsSafetyTailMs: Long = 1500) {
    init { require(maxConsumption in 1..64 && creditsSafetyTailMs >= 1000) }
    private val consumed = LinkedHashSet<SegmentIdentity>()
    private var generation: Long? = null

    private fun identity(s: CoreSkipSegment) = SegmentIdentity(s.generation, s.videoId, s.kind, s.fromMs, s.toMs)

    private fun safeCandidate(s: CoreSkipSegment, p: TvPlaybackState): Boolean {
        if (generation != null && p.generation < generation!!) return false
        if (s.mode == SkipMode.Never || s.kind == SkipKind.Preview || !s.active || s.dismissed) return false
        if (!p.loaded || p.menuOpen || p.nextVideoPopupOpen || p.buffering || p.seeking || p.switchingSource) return false
        if (s.videoId.isBlank() || p.videoId != s.videoId || s.generation < 0 || s.generation != p.generation) return false
        if (s.durationMs <= 0 || p.durationMs != s.durationMs || s.fromMs < 0) return false
        if (s.toMs <= s.fromMs || s.toMs > s.durationMs || s.seekToMs != s.toMs) return false
        if (p.positionMs < s.fromMs || p.positionMs >= s.toMs) return false
        // Seeking right to media end may synthesise an Ended event, or start the next episode.
        if (s.kind == SkipKind.Outro && s.toMs >= s.durationMs - creditsSafetyTailMs) return false
        return true
    }

    private fun acceptGeneration(p: TvPlaybackState) {
        if (generation == null || p.generation > generation!!) {
            generation = p.generation
            consumed.clear()
        }
    }

    private fun safe(s: CoreSkipSegment, p: TvPlaybackState): Boolean {
        if (!safeCandidate(s, p)) return false
        // Rejected callbacks must not advance the generation or clear one-use consumption.
        acceptGeneration(p)
        return p.generation == generation
    }

    @Synchronized
    fun presentation(s: CoreSkipSegment?, p: TvPlaybackState): SkipPresentation? {
        if (s == null || s.mode != SkipMode.Ask || !safe(s, p)) return null
        val id = identity(s)
        if (consumed.contains(id) || consumed.size >= maxConsumption) return null
        return SkipPresentation(
            when (s.kind) {
                SkipKind.Intro -> "Skip Intro"
                SkipKind.Recap -> "Skip Recap"
                SkipKind.Outro -> "Skip Credits"
                SkipKind.Preview -> return null
            },
            id
        )
    }

    @Synchronized
    fun manual(s: CoreSkipSegment?, p: TvPlaybackState, focused: SegmentIdentity?, remoteKey: String): NativeSkipCommand? {
        if (s == null || s.mode != SkipMode.Ask || focused != identity(s)) return null
        if (remoteKey != "DPAD_CENTER" && remoteKey != "ENTER") return null
        return consume(s, p)
    }

    @Synchronized
    fun automatic(s: CoreSkipSegment?, p: TvPlaybackState): NativeSkipCommand? {
        if (s == null || s.mode != SkipMode.Always || p.paused) return null
        return consume(s, p)
    }

    private fun consume(s: CoreSkipSegment, p: TvPlaybackState): NativeSkipCommand? {
        if (!safe(s, p) || consumed.size >= maxConsumption) return null
        val id = identity(s)
        if (!consumed.add(id)) return null
        val dismiss = mapOf<String, Any>(
            "action" to "Player",
            "args" to mapOf(
                "action" to "DismissSkipSegment",
                "args" to mapOf(
                    "generation" to s.generation,
                    "kind" to s.kind.name,
                    "from" to s.fromMs,
                    "to" to s.toMs
                )
            )
        )
        return NativeSkipCommand(dismiss, s.toMs)
    }
}

data class CanonicalEpisode(
    val id: String,
    val season: Int,
    val episode: Int,
    val releasedAt: String?
)

enum class StoryContinuationTrigger { ManualNext, NaturalEnd }

data class StoryPlaybackSnapshot(
    val generation: Long,
    val seriesId: String,
    val videoId: String,
    val accountFingerprint: String,
    val libraryItemFingerprint: String,
    val positionMs: Long,
    val durationMs: Long,
    val loaded: Boolean,
    val ended: Boolean = false,
    val buffering: Boolean = false,
    val seeking: Boolean = false,
    val switchingSource: Boolean = false,
    val modalOpen: Boolean = false,
    val nextVideoPopupOpen: Boolean = false
)

data class StoryContinuationIntent(
    val trigger: StoryContinuationTrigger,
    val generation: Long,
    val seriesId: String,
    val fromVideoId: String,
    val nextVideoId: String,
    val accountFingerprint: String,
    val libraryItemFingerprint: String,
    val catalogueFingerprint: String
)

private data class StoryContinuationConsumptionIdentity(
    val generation: Long,
    val seriesId: String,
    val videoId: String
)

data class SeriesAccountSnapshot(
    val accountFingerprint: String,
    val libraryItemFingerprint: String,
    val seriesId: String,
    val readyMetaId: String,
    val metaReady: Boolean,
    val libraryReady: Boolean,
    val videos: List<CanonicalEpisode>,
    val storyOrder: List<String>?,
    val storyOrderVersion: Int?,
    val now: Instant,
    val mediaType: String = "series"
)

sealed interface WatchedScope {
    data object Series : WatchedScope
    data class Season(val number: Int) : WatchedScope
}

data class WatchedPlan(
    val scope: WatchedScope,
    val watched: Boolean,
    val selectedIds: List<String>,
    val confirmation: String,
    val fingerprint: String
)

enum class SeriesViewMode { Seasons, StoryOrder }
enum class SeriesMenuAction { ShowSeasons, ShowStoryOrder, MarkReleasedWatched, MarkReleasedUnwatched }

data class TvSeriesMenuItem(
    val action: SeriesMenuAction,
    val label: String,
    val focusable: Boolean = true
)

data class TvSeriesMenuPresentation(
    val activeView: SeriesViewMode,
    val items: List<TvSeriesMenuItem>,
    val snapshotFingerprint: String
)

sealed interface TvSeriesMenuSelection {
    data class View(val mode: SeriesViewMode) : TvSeriesMenuSelection
    data class Watched(val plan: WatchedPlan) : TvSeriesMenuSelection
}

enum class MobileSeriesAction { MarkReleasedWatched, MarkReleasedUnwatched }

data class MobileSeriesActionItem(
    val action: MobileSeriesAction,
    val label: String,
    val tappable: Boolean = true
)

data class MobileSeriesActionsPresentation(
    val items: List<MobileSeriesActionItem>,
    val snapshotFingerprint: String
)

data class MobileSeriesActionSelection(val plan: WatchedPlan)

enum class SeasonWatchedAction { MarkSeasonWatched, MarkSeasonUnwatched }

data class TvSeasonActionItem(
    val action: SeasonWatchedAction,
    val label: String,
    val planFingerprint: String,
    val focusable: Boolean = true
)

data class TvSeasonActionsPresentation(
    val seasonNumber: Int,
    val items: List<TvSeasonActionItem>
)

data class MobileSeasonActionItem(
    val action: SeasonWatchedAction,
    val label: String,
    val planFingerprint: String,
    val tappable: Boolean = true
)

data class MobileSeasonActionsPresentation(
    val seasonNumber: Int,
    val items: List<MobileSeasonActionItem>
)

data class SeasonWatchedSelection(val plan: WatchedPlan)

data class MobileSeriesViewItem(
    val mode: SeriesViewMode,
    val label: String,
    val tappable: Boolean = true
)

data class MobileSeriesViewsPresentation(
    val activeView: SeriesViewMode,
    val items: List<MobileSeriesViewItem>,
    val videos: List<CanonicalEpisode>,
    val snapshotFingerprint: String
)

data class MobileSeriesViewSelection(val mode: SeriesViewMode)

data class SeriesWatchedMarkerSnapshot(
    val accountFingerprint: String,
    val libraryItemFingerprint: String,
    val seriesId: String,
    val watchedVideoIds: Set<String>
)

data class SeriesEpisodeRow(
    val episode: CanonicalEpisode,
    val watched: Boolean
)

data class MobileWatchedConfirmation(
    val confirmationVisible: Boolean,
    val event: String,
    val trustedUserGesture: Boolean,
    val fingerprint: String,
    val unwatchAcknowledged: Boolean = false
)

data class TvWatchedConfirmation(
    val focusOnConfirmation: Boolean,
    val remoteKey: String,
    val fingerprint: String,
    val unwatchAcknowledged: Boolean = false
)

data class CoreWatchedAction(val coreAction: Map<String, Any>)

data class CoreWatchedCompletionSnapshot(
    val coreAccepted: Boolean,
    val planFingerprint: String,
    val dispatchedCoreAction: Map<String, Any>,
    val previousAccountFingerprint: String,
    val previousLibraryItemFingerprint: String,
    val accountFingerprint: String,
    val libraryItemFingerprint: String,
    val seriesId: String,
    val watchedVideoIds: Set<String>
)

class TvWatchedCoordinator(private val maxWatchedDispatches: Int = 256) {
    init { require(maxWatchedDispatches in 1..256) }
    private val dispatched = HashMap<String, CoreWatchedAction>()
    private val completed = HashSet<String>()
    private val hexSha = Regex("^[a-f0-9]{64}$")
    private val emptySha256 = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    private val snapshotPlaceholderWidths = listOf(1, 2, 4, 8, 16, 32)
    private val consumedContinuations = HashSet<StoryContinuationConsumptionIdentity>()
    private val authorizedContinuations = HashSet<StoryContinuationConsumptionIdentity>()
    private var continuationGeneration: Long? = null

    private fun validSnapshotFingerprint(value: String): Boolean =
        hexSha.matches(value) &&
            value != emptySha256 &&
            snapshotPlaceholderWidths.none { width ->
                value == value.take(width).repeat(value.length / width)
            }

    private fun hasMalformedSurrogate(value: String): Boolean {
        var index = 0
        while (index < value.length) {
            val codeUnit = value[index].code
            if (codeUnit in 0xD800..0xDBFF) {
                if (index + 1 >= value.length ||
                    value[index + 1].code !in 0xDC00..0xDFFF) return true
                index += 2
            } else {
                if (codeUnit in 0xDC00..0xDFFF) return true
                index++
            }
        }
        return false
    }

    private fun validStableId(value: String): Boolean =
        value.isNotEmpty() &&
            value.length <= MAX_STABLE_ID_LENGTH &&
            value.trim() == value &&
            value.none { it.code in 0..31 || it.code == 127 } &&
            !hasMalformedSurrogate(value)

    private fun validCanonicalEpisode(ep: CanonicalEpisode): Boolean =
        validStableId(ep.id) &&
            ep.season >= 0 &&
            ep.episode >= 0 &&
            (ep.releasedAt?.length ?: 0) <= MAX_RELEASED_AT_LENGTH &&
            (ep.releasedAt == null || !hasMalformedSurrogate(ep.releasedAt))

    private fun released(ep: CanonicalEpisode, now: Instant): Boolean {
        if (ep.releasedAt.isNullOrBlank() || !ep.releasedAt.endsWith("Z")) return false
        val instant = try { Instant.parse(ep.releasedAt) } catch (_: Exception) { return false }
        return !instant.isAfter(now)
    }

    /**
     * Return the optional Story Order view as the original canonical episode objects.
     * Invalid or unsupported hints return null so the client can retain ordinary seasons.
     */
    fun storyOrderPresentation(s: SeriesAccountSnapshot): List<CanonicalEpisode>? {
        val order = s.storyOrder ?: return null
        if (s.storyOrderVersion != 1 || order.isEmpty() || order.size > MAX_STORY_ITEMS) return null
        if (s.videos.isEmpty() || s.videos.size > MAX_STORY_ITEMS) return null
        if (s.videos.any { !validCanonicalEpisode(it) }) return null
        if (s.videos.map { it.id }.toSet().size != s.videos.size) return null
        if (order.any { !validStableId(it) } || order.toSet().size != order.size) return null

        val byId = s.videos.associateBy { it.id }
        if (order.any { it !in byId }) return null
        val regularIds = s.videos.filter { it.season > 0 }.map { it.id }
        if (!order.containsAll(regularIds)) return null
        return order.map { byId.getValue(it) }
    }

    /**
     * Resolve manual or autoplay continuation only inside a validated Story Order view.
     * Unknown, omitted, malformed and terminal identities return null.
     */
    fun nextStoryEpisode(s: SeriesAccountSnapshot, currentVideoId: String): CanonicalEpisode? {
        if (!validStableId(currentVideoId)) return null
        val ordered = storyOrderPresentation(s) ?: return null
        val index = ordered.indexOfFirst { it.id == currentVideoId }
        return if (index >= 0 && index + 1 < ordered.size) ordered[index + 1] else null
    }

    private fun digestLengthPrefixed(fields: Iterable<String?>): String {
        val signature = buildString {
            fields.forEach { value ->
                if (value == null) {
                    append("-1:")
                } else {
                    append(value.toByteArray(Charsets.UTF_8).size)
                    append(':')
                    append(value)
                }
            }
        }.toByteArray(Charsets.UTF_8)
        return MessageDigest.getInstance("SHA-256")
            .digest(signature).joinToString("") { "%02x".format(it) }
    }

    private fun storyContinuationFingerprint(s: SeriesAccountSnapshot): String {
        val fields = ArrayList<String?>()
        fields.add("story-continuation-v1")
        fields.add(s.seriesId)
        fields.add(s.readyMetaId)
        fields.add(s.mediaType)
        fields.add(s.storyOrderVersion?.toString())
        fields.add(s.videos.size.toString())
        s.videos.forEach { ep ->
            fields.add(ep.id)
            fields.add(ep.season.toString())
            fields.add(ep.episode.toString())
            fields.add(ep.releasedAt)
        }
        val order = s.storyOrder
        fields.add(order?.size?.toString())
        order?.forEach { fields.add(it) }

        return digestLengthPrefixed(fields)
    }

    private fun seriesPresentationFingerprint(
        s: SeriesAccountSnapshot,
        watchedPlan: WatchedPlan? = null,
        unwatchedPlan: WatchedPlan? = null
    ): String =
        digestLengthPrefixed(listOf(
            "series-presentation-v2",
            s.accountFingerprint,
            s.libraryItemFingerprint,
            s.metaReady.toString(),
            s.libraryReady.toString(),
            storyContinuationFingerprint(s),
            watchedPlan?.fingerprint,
            unwatchedPlan?.fingerprint
        ))

    /**
     * Prepare a one-use stable-ID continuation intent from a fresh playback and account snapshot.
     * The private client remains responsible for its ordinary playability checks and playback dispatch.
     */
    @Synchronized
    fun prepareStoryContinuation(
        s: SeriesAccountSnapshot,
        playback: StoryPlaybackSnapshot,
        trigger: StoryContinuationTrigger,
        event: String,
        trustedUserGesture: Boolean = false
    ): StoryContinuationIntent? {
        if (playback.generation < 0) return null
        if (!s.metaReady || !s.libraryReady || s.mediaType != "series" ||
            !validStableId(s.seriesId) || s.readyMetaId != s.seriesId) return null
        if (!validStableId(playback.seriesId) || playback.seriesId != s.seriesId ||
            !validStableId(playback.videoId)) return null
        if (!validSnapshotFingerprint(s.accountFingerprint) ||
            !validSnapshotFingerprint(s.libraryItemFingerprint) ||
            !validSnapshotFingerprint(playback.accountFingerprint) ||
            !validSnapshotFingerprint(playback.libraryItemFingerprint) ||
            playback.accountFingerprint != s.accountFingerprint ||
            playback.libraryItemFingerprint != s.libraryItemFingerprint) return null
        if (!playback.loaded || playback.buffering || playback.seeking ||
            playback.switchingSource || playback.modalOpen || playback.nextVideoPopupOpen) return null
        if (playback.durationMs <= 0 || playback.positionMs < 0 ||
            playback.positionMs > playback.durationMs) return null

        when (trigger) {
            StoryContinuationTrigger.ManualNext -> {
                if (!trustedUserGesture || event != "MANUAL_NEXT" || playback.ended) return null
            }
            StoryContinuationTrigger.NaturalEnd -> {
                val endBoundary = (playback.durationMs - 1500).coerceAtLeast(0)
                if (event != "PLAYBACK_ENDED" || !playback.ended ||
                    playback.positionMs < endBoundary) return null
            }
        }

        val next = nextStoryEpisode(s, playback.videoId) ?: return null

        // Rejected callbacks must not advance or clear the one-use generation ledger.
        val activeGeneration = continuationGeneration
        if (activeGeneration == null || playback.generation > activeGeneration) {
            continuationGeneration = playback.generation
            consumedContinuations.clear()
            authorizedContinuations.clear()
        }
        if (playback.generation != continuationGeneration) return null

        val identity = StoryContinuationConsumptionIdentity(
            playback.generation,
            playback.seriesId,
            playback.videoId
        )
        if (!consumedContinuations.add(identity)) return null
        return StoryContinuationIntent(
            trigger = trigger,
            generation = playback.generation,
            seriesId = playback.seriesId,
            fromVideoId = playback.videoId,
            nextVideoId = next.id,
            accountFingerprint = s.accountFingerprint,
            libraryItemFingerprint = s.libraryItemFingerprint,
            catalogueFingerprint = storyContinuationFingerprint(s)
        )
    }

    /**
     * Revalidate a prepared intent against immediately fresh owner snapshots before navigation.
     * This check is read-only: it neither consumes another intent nor dispatches playback.
     */
    @Synchronized
    fun isStoryContinuationCurrent(
        intent: StoryContinuationIntent,
        fresh: SeriesAccountSnapshot,
        playback: StoryPlaybackSnapshot
    ): Boolean {
        val activeGeneration = continuationGeneration
        if (activeGeneration == null || activeGeneration != intent.generation) return false
        if (intent.generation < 0 || playback.generation != intent.generation) return false
        val preparedIdentity = StoryContinuationConsumptionIdentity(
            intent.generation,
            intent.seriesId,
            intent.fromVideoId
        )
        if (!consumedContinuations.contains(preparedIdentity) ||
            authorizedContinuations.contains(preparedIdentity)) return false
        if (!fresh.metaReady || !fresh.libraryReady || fresh.mediaType != "series" ||
            !validStableId(fresh.seriesId) || fresh.readyMetaId != fresh.seriesId) return false
        if (!validStableId(intent.seriesId) || !validStableId(intent.fromVideoId) ||
            !validStableId(intent.nextVideoId) ||
            playback.seriesId != intent.seriesId || playback.videoId != intent.fromVideoId ||
            fresh.seriesId != intent.seriesId) return false
        if (!validSnapshotFingerprint(intent.accountFingerprint) ||
            !validSnapshotFingerprint(intent.libraryItemFingerprint) ||
            !validSnapshotFingerprint(intent.catalogueFingerprint) ||
            !validSnapshotFingerprint(fresh.accountFingerprint) ||
            !validSnapshotFingerprint(fresh.libraryItemFingerprint) ||
            !validSnapshotFingerprint(playback.accountFingerprint) ||
            !validSnapshotFingerprint(playback.libraryItemFingerprint) ||
            fresh.accountFingerprint != intent.accountFingerprint ||
            fresh.libraryItemFingerprint != intent.libraryItemFingerprint ||
            playback.accountFingerprint != intent.accountFingerprint ||
            playback.libraryItemFingerprint != intent.libraryItemFingerprint) return false
        if (!playback.loaded || playback.buffering || playback.seeking ||
            playback.switchingSource || playback.modalOpen || playback.nextVideoPopupOpen) return false
        if (playback.durationMs <= 0 || playback.positionMs < 0 ||
            playback.positionMs > playback.durationMs) return false

        when (intent.trigger) {
            StoryContinuationTrigger.ManualNext -> if (playback.ended) return false
            StoryContinuationTrigger.NaturalEnd -> {
                val endBoundary = (playback.durationMs - 1500).coerceAtLeast(0)
                if (!playback.ended || playback.positionMs < endBoundary) return false
            }
        }

        val next = nextStoryEpisode(fresh, playback.videoId) ?: return false
        if (next.id != intent.nextVideoId) return false
        return storyContinuationFingerprint(fresh) == intent.catalogueFingerprint
    }

    /**
     * Perform the final one-use authorization immediately before the owning client dispatches navigation.
     * Ordinary source, playability and entitlement checks must pass before this method is called.
     */
    @Synchronized
    fun authorizeStoryContinuation(
        intent: StoryContinuationIntent,
        fresh: SeriesAccountSnapshot,
        playback: StoryPlaybackSnapshot
    ): Boolean {
        if (!isStoryContinuationCurrent(intent, fresh, playback)) return false
        return authorizedContinuations.add(StoryContinuationConsumptionIdentity(
            intent.generation,
            intent.seriesId,
            intent.fromVideoId
        ))
    }

    private fun storyMembership(s: SeriesAccountSnapshot): List<CanonicalEpisode> =
        storyOrderPresentation(s) ?: s.videos.filter { it.season > 0 }

    fun prepare(s: SeriesAccountSnapshot, scope: WatchedScope, watched: Boolean): WatchedPlan? {
        if (!s.metaReady || !s.libraryReady || s.mediaType != "series" || !validStableId(s.seriesId) || s.readyMetaId != s.seriesId) return null
        if (!validSnapshotFingerprint(s.accountFingerprint) ||
            !validSnapshotFingerprint(s.libraryItemFingerprint)) return null
        if (s.videos.isEmpty() || s.videos.size > MAX_STORY_ITEMS ||
            s.videos.any { !validCanonicalEpisode(it) }) return null
        if (s.videos.map { it.id }.toSet().size != s.videos.size) return null
        if ((s.storyOrder?.size ?: 0) > MAX_STORY_ITEMS ||
            s.storyOrder?.any { !validStableId(it) } == true) return null
        val runtimeNow = try { Instant.now() } catch (_: Exception) { return null }
        if (s.now.isAfter(runtimeNow)) return null
        val selected: List<CanonicalEpisode> = when (scope) {
            WatchedScope.Series -> storyMembership(s).filter { released(it, s.now) }
            is WatchedScope.Season -> {
                if (scope.number <= 0) return null
                val seasonVideos = s.videos.filter { it.season == scope.number }
                // Current Core MarkSeasonAsWatched changes ALL listed season videos.
                // Refuse both operations rather than modifying future or unknown entries.
                if (seasonVideos.isEmpty() || seasonVideos.any { !released(it, s.now) }) return null
                seasonVideos
            }
        }
        if (selected.isEmpty()) return null
        val ids = selected.map { it.id }.sorted()
        val fields = ArrayList<String?>()
        fields.add("watched-plan-v2")
        fields.add(s.accountFingerprint)
        fields.add(s.libraryItemFingerprint)
        fields.add(s.seriesId)
        fields.add(s.mediaType)
        when (scope) {
            WatchedScope.Series -> {
                fields.add("series")
                fields.add(null)
            }
            is WatchedScope.Season -> {
                fields.add("season")
                fields.add(scope.number.toString())
            }
        }
        fields.add(watched.toString())
        fields.add(ids.size.toString())
        ids.forEach { fields.add(it) }
        val catalogue = s.videos.sortedBy { it.id }
        fields.add(catalogue.size.toString())
        catalogue.forEach { ep ->
            fields.add(ep.id)
            fields.add(ep.season.toString())
            fields.add(ep.episode.toString())
            fields.add(ep.releasedAt)
        }
        val order = s.storyOrder
        fields.add(order?.size?.toString())
        order?.forEach { fields.add(it) }
        fields.add(s.storyOrderVersion?.toString())
        val fingerprint = digestLengthPrefixed(fields)
        val text = if (watched) "Mark" else "Remove watched status from"
        val scopeLabel = when (scope) {
            WatchedScope.Series -> "this series"
            is WatchedScope.Season -> "season ${scope.number}"
        }
        return WatchedPlan(scope, watched, ids, "$text ${ids.size} released episodes in $scopeLabel", fingerprint)
    }

    /**
     * Build the remote-focusable series menu without dispatching any Core or account action.
     * Invalid Story Order falls back to seasons; watched actions appear only when a fresh plan exists.
     */
    fun seriesMenu(s: SeriesAccountSnapshot, requestedView: SeriesViewMode): TvSeriesMenuPresentation? {
        if (!s.metaReady || s.mediaType != "series" || !validStableId(s.seriesId) || s.readyMetaId != s.seriesId) return null
        val storyAvailable = storyOrderPresentation(s) != null
        val activeView = if (requestedView == SeriesViewMode.StoryOrder && storyAvailable) {
            SeriesViewMode.StoryOrder
        } else {
            SeriesViewMode.Seasons
        }
        val items = mutableListOf(
            TvSeriesMenuItem(SeriesMenuAction.ShowSeasons, "Seasons")
        )
        if (storyAvailable) {
            items.add(TvSeriesMenuItem(SeriesMenuAction.ShowStoryOrder, "Story Order"))
        }
        val watchedPlan = prepare(s, WatchedScope.Series, true)
        val unwatchedPlan = prepare(s, WatchedScope.Series, false)
        if (watchedPlan != null) {
            items.add(TvSeriesMenuItem(SeriesMenuAction.MarkReleasedWatched, "Mark all released episodes watched"))
        }
        if (unwatchedPlan != null) {
            items.add(TvSeriesMenuItem(SeriesMenuAction.MarkReleasedUnwatched, "Mark all released episodes unwatched"))
        }
        return TvSeriesMenuPresentation(
            activeView,
            items,
            seriesPresentationFingerprint(s, watchedPlan, unwatchedPlan)
        )
    }

    /**
     * Accept only a focused item from the exact menu shape still valid on a fresh snapshot.
     * Watched selections create a confirmation plan; they do not dispatch it.
     */
    fun activateSeriesMenu(
        presented: TvSeriesMenuPresentation,
        fresh: SeriesAccountSnapshot,
        focused: SeriesMenuAction?,
        remoteKey: String
    ): TvSeriesMenuSelection? {
        if (focused == null || (remoteKey != "ENTER" && remoteKey != "DPAD_CENTER")) return null
        val current = seriesMenu(fresh, presented.activeView) ?: return null
        if (current != presented || current.items.none { it.focusable && it.action == focused }) return null
        return when (focused) {
            SeriesMenuAction.ShowSeasons -> TvSeriesMenuSelection.View(SeriesViewMode.Seasons)
            SeriesMenuAction.ShowStoryOrder -> {
                if (storyOrderPresentation(fresh) == null) null
                else TvSeriesMenuSelection.View(SeriesViewMode.StoryOrder)
            }
            SeriesMenuAction.MarkReleasedWatched ->
                prepare(fresh, WatchedScope.Series, true)?.let { TvSeriesMenuSelection.Watched(it) }
            SeriesMenuAction.MarkReleasedUnwatched ->
                prepare(fresh, WatchedScope.Series, false)?.let { TvSeriesMenuSelection.Watched(it) }
        }
    }

    /**
     * Build the Android mobile Seasons / Story Order selector from original canonical objects.
     * Invalid or unsupported Story Order remains an ordinary Seasons presentation.
     */
    fun mobileSeriesViews(
        s: SeriesAccountSnapshot,
        requestedView: SeriesViewMode
    ): MobileSeriesViewsPresentation? {
        if (!s.metaReady || s.mediaType != "series" ||
            !validStableId(s.seriesId) || s.readyMetaId != s.seriesId) return null
        if (s.videos.isEmpty() || s.videos.size > MAX_STORY_ITEMS ||
            s.videos.any { !validCanonicalEpisode(it) } ||
            s.videos.map { it.id }.toSet().size != s.videos.size) return null

        val story = storyOrderPresentation(s)
        val activeView = if (requestedView == SeriesViewMode.StoryOrder && story != null) {
            SeriesViewMode.StoryOrder
        } else {
            SeriesViewMode.Seasons
        }
        val items = mutableListOf(MobileSeriesViewItem(SeriesViewMode.Seasons, "Seasons"))
        if (story != null) {
            items.add(MobileSeriesViewItem(SeriesViewMode.StoryOrder, "Story Order"))
        }
        val videos = if (activeView == SeriesViewMode.StoryOrder) story!! else s.videos
        return MobileSeriesViewsPresentation(
            activeView,
            items,
            videos,
            seriesPresentationFingerprint(s)
        )
    }

    /**
     * Reconcile watched markers by stable video ID for either Seasons or Story Order.
     * Marker identity must match the same authoritative account and LibraryItem snapshot.
     */
    fun seriesEpisodeRows(
        s: SeriesAccountSnapshot,
        viewMode: SeriesViewMode,
        markers: SeriesWatchedMarkerSnapshot
    ): List<SeriesEpisodeRow>? {
        if (!s.libraryReady || !validSnapshotFingerprint(s.accountFingerprint) ||
            !validSnapshotFingerprint(s.libraryItemFingerprint)) return null
        if (!validSnapshotFingerprint(markers.accountFingerprint) ||
            !validSnapshotFingerprint(markers.libraryItemFingerprint) ||
            !validStableId(markers.seriesId)) return null
        if (markers.accountFingerprint != s.accountFingerprint ||
            markers.libraryItemFingerprint != s.libraryItemFingerprint ||
            markers.seriesId != s.seriesId) return null
        if (markers.watchedVideoIds.size > MAX_STORY_ITEMS ||
            markers.watchedVideoIds.any { !validStableId(it) }) return null

        val presentation = mobileSeriesViews(s, viewMode) ?: return null
        val canonicalIds = s.videos.map { it.id }.toSet()
        if (markers.watchedVideoIds.any { it !in canonicalIds }) return null
        return presentation.videos.map { episode ->
            SeriesEpisodeRow(episode, episode.id in markers.watchedVideoIds)
        }
    }

    /**
     * Admit only a trusted tap on an item from the exact fresh presentation.
     * The returned selection is a view intent and cannot dispatch playback or account actions.
     */
    fun activateMobileSeriesView(
        presented: MobileSeriesViewsPresentation,
        fresh: SeriesAccountSnapshot,
        selected: SeriesViewMode?,
        event: String,
        trustedUserGesture: Boolean
    ): MobileSeriesViewSelection? {
        if (!trustedUserGesture || event != "TAP" || selected == null) return null
        val current = mobileSeriesViews(fresh, presented.activeView) ?: return null
        if (current != presented || current.items.none { it.tappable && it.mode == selected }) return null
        if (selected == SeriesViewMode.StoryOrder && storyOrderPresentation(fresh) == null) return null
        return MobileSeriesViewSelection(selected)
    }

    /**
     * Build Android mobile title actions without dispatching Core or account writes.
     * The private client must bind these items to its real accessibility-labelled UI.
     */
    fun mobileSeriesActions(s: SeriesAccountSnapshot): MobileSeriesActionsPresentation? {
        if (!s.metaReady || s.mediaType != "series" || !validStableId(s.seriesId) || s.readyMetaId != s.seriesId) return null
        val items = mutableListOf<MobileSeriesActionItem>()
        val watchedPlan = prepare(s, WatchedScope.Series, true)
        val unwatchedPlan = prepare(s, WatchedScope.Series, false)
        if (watchedPlan != null) {
            items.add(MobileSeriesActionItem(MobileSeriesAction.MarkReleasedWatched, "Mark all released episodes watched"))
        }
        if (unwatchedPlan != null) {
            items.add(MobileSeriesActionItem(MobileSeriesAction.MarkReleasedUnwatched, "Mark all released episodes unwatched"))
        }
        return if (items.isEmpty()) null else MobileSeriesActionsPresentation(
            items,
            seriesPresentationFingerprint(s, watchedPlan, unwatchedPlan)
        )
    }

    /**
     * Admit only an explicit trusted tap on an item from the exact presentation still valid.
     * The result remains a confirmation plan and cannot dispatch Core by itself.
     */
    fun activateMobileSeriesAction(
        presented: MobileSeriesActionsPresentation,
        fresh: SeriesAccountSnapshot,
        selected: MobileSeriesAction?,
        event: String,
        trustedUserGesture: Boolean
    ): MobileSeriesActionSelection? {
        if (!trustedUserGesture || event != "TAP" || selected == null) return null
        val current = mobileSeriesActions(fresh) ?: return null
        if (current != presented || current.items.none { it.tappable && it.action == selected }) return null
        val watched = when (selected) {
            MobileSeriesAction.MarkReleasedWatched -> true
            MobileSeriesAction.MarkReleasedUnwatched -> false
        }
        return prepare(fresh, WatchedScope.Series, watched)?.let { MobileSeriesActionSelection(it) }
    }

    /**
     * Build season-context TV controls from the existing bounded Core season plan.
     * Plan fingerprints bind the visible controls to the exact account and LibraryItem snapshot.
     */
    fun tvSeasonActions(
        s: SeriesAccountSnapshot,
        seasonNumber: Int
    ): TvSeasonActionsPresentation? {
        if (seasonNumber <= 0) return null
        val watchedPlan = prepare(s, WatchedScope.Season(seasonNumber), true) ?: return null
        val unwatchedPlan = prepare(s, WatchedScope.Season(seasonNumber), false) ?: return null
        return TvSeasonActionsPresentation(
            seasonNumber,
            listOf(
                TvSeasonActionItem(
                    SeasonWatchedAction.MarkSeasonWatched,
                    "Mark season $seasonNumber watched",
                    watchedPlan.fingerprint
                ),
                TvSeasonActionItem(
                    SeasonWatchedAction.MarkSeasonUnwatched,
                    "Mark season $seasonNumber unwatched",
                    unwatchedPlan.fingerprint
                )
            )
        )
    }

    /**
     * Admit only Enter or D-pad centre on an exact season control recomputed from fresh state.
     * The result is a confirmation plan and cannot dispatch Core by itself.
     */
    fun activateTvSeasonAction(
        presented: TvSeasonActionsPresentation,
        fresh: SeriesAccountSnapshot,
        focused: SeasonWatchedAction?,
        remoteKey: String
    ): SeasonWatchedSelection? {
        if (focused == null || (remoteKey != "ENTER" && remoteKey != "DPAD_CENTER")) return null
        val current = tvSeasonActions(fresh, presented.seasonNumber) ?: return null
        if (current != presented) return null
        val item = current.items.singleOrNull { it.focusable && it.action == focused } ?: return null
        val watched = focused == SeasonWatchedAction.MarkSeasonWatched
        val plan = prepare(fresh, WatchedScope.Season(presented.seasonNumber), watched) ?: return null
        if (plan.fingerprint != item.planFingerprint) return null
        return SeasonWatchedSelection(plan)
    }

    /**
     * Build season-context mobile controls from the same bounded Core season plan.
     */
    fun mobileSeasonActions(
        s: SeriesAccountSnapshot,
        seasonNumber: Int
    ): MobileSeasonActionsPresentation? {
        if (seasonNumber <= 0) return null
        val watchedPlan = prepare(s, WatchedScope.Season(seasonNumber), true) ?: return null
        val unwatchedPlan = prepare(s, WatchedScope.Season(seasonNumber), false) ?: return null
        return MobileSeasonActionsPresentation(
            seasonNumber,
            listOf(
                MobileSeasonActionItem(
                    SeasonWatchedAction.MarkSeasonWatched,
                    "Mark season $seasonNumber watched",
                    watchedPlan.fingerprint
                ),
                MobileSeasonActionItem(
                    SeasonWatchedAction.MarkSeasonUnwatched,
                    "Mark season $seasonNumber unwatched",
                    unwatchedPlan.fingerprint
                )
            )
        )
    }

    /**
     * Admit only a trusted tap on an exact season control recomputed from fresh state.
     */
    fun activateMobileSeasonAction(
        presented: MobileSeasonActionsPresentation,
        fresh: SeriesAccountSnapshot,
        selected: SeasonWatchedAction?,
        event: String,
        trustedUserGesture: Boolean
    ): SeasonWatchedSelection? {
        if (!trustedUserGesture || event != "TAP" || selected == null) return null
        val current = mobileSeasonActions(fresh, presented.seasonNumber) ?: return null
        if (current != presented) return null
        val item = current.items.singleOrNull { it.tappable && it.action == selected } ?: return null
        val watched = selected == SeasonWatchedAction.MarkSeasonWatched
        val plan = prepare(fresh, WatchedScope.Season(presented.seasonNumber), watched) ?: return null
        if (plan.fingerprint != item.planFingerprint) return null
        return SeasonWatchedSelection(plan)
    }

    @Synchronized
    private fun dispatchConfirmed(
        plan: WatchedPlan,
        fresh: SeriesAccountSnapshot,
        fingerprint: String,
        unwatchAcknowledged: Boolean
    ): CoreWatchedAction? {
        if (fingerprint != plan.fingerprint || (!plan.watched && !unwatchAcknowledged)) return null
        val current = prepare(fresh, plan.scope, plan.watched) ?: return null
        if (current != plan || dispatched.containsKey(plan.fingerprint) ||
            dispatched.size >= maxWatchedDispatches) return null
        val action = when (val scope = plan.scope) {
            WatchedScope.Series -> mapOf<String, Any>("action" to "MarkAsWatched", "args" to plan.watched)
            is WatchedScope.Season -> mapOf<String, Any>("action" to "MarkSeasonAsWatched", "args" to listOf(scope.number, plan.watched))
        }
        val dispatchedAction = CoreWatchedAction(mapOf("action" to "MetaDetails", "args" to action))
        dispatched[plan.fingerprint] = dispatchedAction
        return dispatchedAction
    }

    /**
     * Accept an authoritative post-dispatch Core readback and expose stable-ID marker state.
     * This method performs no Core dispatch and no account or LibraryItem write.
     */
    @Synchronized
    fun reconcileCoreCompletion(
        plan: WatchedPlan,
        before: SeriesAccountSnapshot,
        after: SeriesAccountSnapshot,
        completion: CoreWatchedCompletionSnapshot
    ): SeriesWatchedMarkerSnapshot? {
        val exactDispatch = dispatched[plan.fingerprint] ?: return null
        if (!completion.coreAccepted || completion.planFingerprint != plan.fingerprint ||
            completion.dispatchedCoreAction != exactDispatch.coreAction ||
            completed.contains(plan.fingerprint)) return null

        val currentPlan = prepare(before, plan.scope, plan.watched) ?: return null
        if (currentPlan != plan ||
            completion.previousAccountFingerprint != before.accountFingerprint ||
            completion.previousLibraryItemFingerprint != before.libraryItemFingerprint ||
            completion.accountFingerprint != after.accountFingerprint ||
            completion.libraryItemFingerprint != after.libraryItemFingerprint ||
            completion.seriesId != after.seriesId) return null

        if (!after.metaReady || !after.libraryReady || after.mediaType != "series" ||
            !validStableId(after.seriesId) || after.readyMetaId != after.seriesId ||
            !validSnapshotFingerprint(after.accountFingerprint) ||
            !validSnapshotFingerprint(after.libraryItemFingerprint) ||
            after.accountFingerprint != before.accountFingerprint ||
            after.seriesId != before.seriesId) return null

        if (after.videos != before.videos ||
            after.storyOrder != before.storyOrder ||
            after.storyOrderVersion != before.storyOrderVersion) return null

        val canonicalIds = after.videos.map { it.id }.toSet()
        if (canonicalIds.size != after.videos.size ||
            completion.watchedVideoIds.size > MAX_STORY_ITEMS ||
            completion.watchedVideoIds.any { !validStableId(it) || it !in canonicalIds }) return null

        if (plan.watched) {
            if (!completion.watchedVideoIds.containsAll(plan.selectedIds)) return null
        } else if (plan.selectedIds.any { it in completion.watchedVideoIds }) {
            return null
        }

        completed.add(plan.fingerprint)
        return SeriesWatchedMarkerSnapshot(
            after.accountFingerprint,
            after.libraryItemFingerprint,
            after.seriesId,
            completion.watchedVideoIds.toSet()
        )
    }

    fun confirm(plan: WatchedPlan, fresh: SeriesAccountSnapshot, c: TvWatchedConfirmation): CoreWatchedAction? {
        if (!c.focusOnConfirmation || (c.remoteKey != "ENTER" && c.remoteKey != "DPAD_CENTER")) return null
        return dispatchConfirmed(plan, fresh, c.fingerprint, c.unwatchAcknowledged)
    }

    fun confirmMobile(plan: WatchedPlan, fresh: SeriesAccountSnapshot, c: MobileWatchedConfirmation): CoreWatchedAction? {
        if (!c.confirmationVisible || !c.trustedUserGesture || c.event != "TAP_CONFIRM") return null
        return dispatchConfirmed(plan, fresh, c.fingerprint, c.unwatchAcknowledged)
    }
}
