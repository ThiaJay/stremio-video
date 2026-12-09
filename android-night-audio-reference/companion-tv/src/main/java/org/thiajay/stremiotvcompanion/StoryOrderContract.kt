package org.thiajay.stremiotvcompanion

import java.util.Collections

/**
 * Pure Story Order presentation adapter for the isolated Android TV companion.
 *
 * It accepts canonical episode objects, never reconstructs their identity and has
 * no player, account, network or persistence effects. Invalid hints return the
 * ordinary canonical presentation. A next-item result is only an identity-safe
 * override candidate; the host player must still apply its existing readiness,
 * source and continuation gates.
 */
data class CanonicalEpisode(
    val id: String,
    val season: Int,
    val episode: Int?,
    val title: String
)

data class StoryOrderHints(
    val storyOrderVersion: Int?,
    val storyOrder: List<String>?
)

enum class StoryOrderFallbackReason {
    EMPTY_CANONICAL,
    INVALID_CANONICAL_ID,
    INVALID_CANONICAL_COORDINATES,
    DUPLICATE_CANONICAL_ID,
    UNSUPPORTED_VERSION,
    MISSING_ORDER,
    INVALID_ORDER_ID,
    DUPLICATE_ORDER_ID,
    UNKNOWN_ORDER_ID,
    MISSING_REGULAR_EPISODE,
    INPUT_SNAPSHOT_FAILED
}

sealed interface StoryOrderResolution {
    data class Valid(val episodes: List<CanonicalEpisode>) : StoryOrderResolution
    data class CanonicalFallback(val reason: StoryOrderFallbackReason) : StoryOrderResolution
}

enum class NoStoryOverrideReason {
    INVALID_HINT,
    CURRENT_ID_NOT_IN_STORY,
    END_OF_STORY
}

sealed interface NextStoryDecision {
    data class UseCanonicalEpisode(val episode: CanonicalEpisode) : NextStoryDecision
    data class UseExistingContinuation(val reason: NoStoryOverrideReason) : NextStoryDecision
}

object StoryOrderContract {
    private const val MAX_INPUT_ENTRIES = 10_000
    const val MAX_STABLE_ID_LENGTH = 240

    private data class InputSnapshot(
        val canonical: List<CanonicalEpisode>,
        val hints: StoryOrderHints?
    )

    private fun wellFormedUtf16(value: String): Boolean {
        var index = 0
        while (index < value.length) {
            val current = value[index]
            when {
                current.isHighSurrogate() -> {
                    if (index + 1 >= value.length ||
                        !value[index + 1].isLowSurrogate()
                    ) return false
                    index += 2
                }
                current.isLowSurrogate() -> return false
                else -> index += 1
            }
        }
        return true
    }

    private fun validStableId(value: String): Boolean =
        value.isNotEmpty() &&
            value.length <= MAX_STABLE_ID_LENGTH &&
            value.trim() == value &&
            wellFormedUtf16(value) &&
            value.none { it.code in 0..0x1f || it.code == 0x7f }

    private fun <T> snapshotList(value: List<T>, maximum: Int): List<T>? {
        return try {
            val expectedSize = value.size
            if (expectedSize < 0 || expectedSize > maximum) return null
            val iterator = value.iterator()
            val detached = ArrayList<T>(expectedSize)
            repeat(expectedSize) {
                if (!iterator.hasNext()) return null
                detached += iterator.next()
            }
            if (iterator.hasNext()) return null
            Collections.unmodifiableList(detached)
        } catch (_: Exception) {
            null
        } catch (_: LinkageError) {
            null
        }
    }

    private fun snapshotHints(hints: StoryOrderHints): StoryOrderHints? {
        val requested = hints.storyOrder
        val requestedSnapshot = if (requested == null) {
            null
        } else {
            snapshotList(requested, MAX_INPUT_ENTRIES) ?: return null
        }
        return StoryOrderHints(
            storyOrderVersion = hints.storyOrderVersion,
            storyOrder = requestedSnapshot
        )
    }

    private fun snapshotInputs(
        canonical: List<CanonicalEpisode>,
        hints: StoryOrderHints?
    ): InputSnapshot? {
        val canonicalSnapshot = snapshotList(canonical, MAX_INPUT_ENTRIES) ?: return null
        val hintsSnapshot = if (hints == null) null else snapshotHints(hints) ?: return null
        return InputSnapshot(canonicalSnapshot, hintsSnapshot)
    }

    private fun canonicalFailure(
        canonical: List<CanonicalEpisode>
    ): StoryOrderFallbackReason? {
        if (canonical.isEmpty()) return StoryOrderFallbackReason.EMPTY_CANONICAL
        if (canonical.any { !validStableId(it.id) }) {
            return StoryOrderFallbackReason.INVALID_CANONICAL_ID
        }
        if (canonical.any { it.season < 0 || (it.episode != null && it.episode < 0) }) {
            return StoryOrderFallbackReason.INVALID_CANONICAL_COORDINATES
        }
        if (canonical.map { it.id }.toSet().size != canonical.size) {
            return StoryOrderFallbackReason.DUPLICATE_CANONICAL_ID
        }
        return null
    }

    private fun resolveSnapshot(snapshot: InputSnapshot): StoryOrderResolution {
        val canonical = snapshot.canonical
        val hints = snapshot.hints
        canonicalFailure(canonical)?.let { reason ->
            return StoryOrderResolution.CanonicalFallback(reason)
        }
        if (hints?.storyOrderVersion != 1) {
            return StoryOrderResolution.CanonicalFallback(StoryOrderFallbackReason.UNSUPPORTED_VERSION)
        }
        val requested = hints.storyOrder
        if (requested.isNullOrEmpty()) {
            return StoryOrderResolution.CanonicalFallback(StoryOrderFallbackReason.MISSING_ORDER)
        }

        val byId = canonical.associateBy { it.id }
        val seen = LinkedHashSet<String>()
        val ordered = ArrayList<CanonicalEpisode>(requested.size)
        for (id in requested) {
            if (!validStableId(id)) {
                return StoryOrderResolution.CanonicalFallback(StoryOrderFallbackReason.INVALID_ORDER_ID)
            }
            if (!seen.add(id)) {
                return StoryOrderResolution.CanonicalFallback(StoryOrderFallbackReason.DUPLICATE_ORDER_ID)
            }
            val original = byId[id]
                ?: return StoryOrderResolution.CanonicalFallback(StoryOrderFallbackReason.UNKNOWN_ORDER_ID)
            ordered += original
        }

        if (canonical.any { it.season > 0 && it.id !in seen }) {
            return StoryOrderResolution.CanonicalFallback(StoryOrderFallbackReason.MISSING_REGULAR_EPISODE)
        }
        return StoryOrderResolution.Valid(Collections.unmodifiableList(ordered))
    }

    fun resolve(
        canonical: List<CanonicalEpisode>,
        hints: StoryOrderHints?
    ): StoryOrderResolution {
        val snapshot = snapshotInputs(canonical, hints)
            ?: return StoryOrderResolution.CanonicalFallback(
                StoryOrderFallbackReason.INPUT_SNAPSHOT_FAILED
            )
        return resolveSnapshot(snapshot)
    }

    fun presentation(
        canonical: List<CanonicalEpisode>,
        hints: StoryOrderHints?,
        storyOrderSelected: Boolean
    ): List<CanonicalEpisode> {
        val canonicalSnapshot = snapshotList(canonical, MAX_INPUT_ENTRIES) ?: return emptyList()
        if (canonicalFailure(canonicalSnapshot) != null) return emptyList()
        if (!storyOrderSelected) return canonicalSnapshot

        val hintsSnapshot = if (hints == null) {
            null
        } else {
            snapshotHints(hints) ?: return canonicalSnapshot
        }
        return when (
            val resolved = resolveSnapshot(InputSnapshot(canonicalSnapshot, hintsSnapshot))
        ) {
            is StoryOrderResolution.Valid -> resolved.episodes
            is StoryOrderResolution.CanonicalFallback -> canonicalSnapshot
        }
    }

    fun next(
        canonical: List<CanonicalEpisode>,
        hints: StoryOrderHints?,
        currentVideoId: String
    ): NextStoryDecision {
        if (!validStableId(currentVideoId)) {
            return NextStoryDecision.UseExistingContinuation(
                NoStoryOverrideReason.INVALID_HINT
            )
        }
        val snapshot = snapshotInputs(canonical, hints)
            ?: return NextStoryDecision.UseExistingContinuation(
                NoStoryOverrideReason.INVALID_HINT
            )
        val resolved = resolveSnapshot(snapshot)
        if (resolved !is StoryOrderResolution.Valid) {
            return NextStoryDecision.UseExistingContinuation(NoStoryOverrideReason.INVALID_HINT)
        }
        val index = resolved.episodes.indexOfFirst { it.id == currentVideoId }
        if (index < 0) {
            return NextStoryDecision.UseExistingContinuation(
                NoStoryOverrideReason.CURRENT_ID_NOT_IN_STORY
            )
        }
        if (index + 1 >= resolved.episodes.size) {
            return NextStoryDecision.UseExistingContinuation(NoStoryOverrideReason.END_OF_STORY)
        }
        return NextStoryDecision.UseCanonicalEpisode(resolved.episodes[index + 1])
    }
}

