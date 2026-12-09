package org.pss.stremio.tv

/**
 * Native, side-effect-free binding of Foundation PR #74's companion text-entry
 * contract. A documented keyboard surface is not evidence that text reached
 * Stremio or that results stayed inside Stremio.
 */
data class CompanionTextEntryFacts(
    val searchSurfaceActive: Boolean?,
    val typedSearchFocused: Boolean?,
    val explicitCompanionInputGesture: Boolean?,
    val companionInputAttemptId: String?,
    val sensitiveInput: Boolean?,
    val deliveryConfirmedInStremio: Boolean?,
    val deliveryAttemptId: String?,
    val resultsRemainInStremio: Boolean?,
    val resultsAttemptId: String?,
    val companionRoute: String?,
    val companionSessionIdentity: String?
)

data class CompanionTextEntryPlan(
    val action: String,
    val reason: String,
    val acceptance: Boolean
)

object NativeCompanionTextEntryPolicy {
    const val VERIFIED_OFFICIAL_FIRE_TV_APP = "verified-official-fire-tv-app"
    const val VERIFIED_CURRENT_DEVICE = "verified-current-device"

    private val routes = setOf(
        VERIFIED_OFFICIAL_FIRE_TV_APP,
        "unavailable",
        "unknown"
    )
    private val identities = setOf(
        VERIFIED_CURRENT_DEVICE,
        "mismatch",
        "unknown"
    )
    private val sha256 = Regex("^[a-f0-9]{64}$")
    private const val NULL_SHA256 =
        "0000000000000000000000000000000000000000000000000000000000000000"
    private const val EMPTY_SHA256 =
        "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"

    fun plan(facts: CompanionTextEntryFacts?): CompanionTextEntryPlan {
        if (facts == null ||
            facts.searchSurfaceActive == null ||
            facts.typedSearchFocused == null ||
            facts.explicitCompanionInputGesture == null ||
            !validAttemptId(facts.companionInputAttemptId) ||
            facts.sensitiveInput == null ||
            facts.deliveryConfirmedInStremio == null ||
            !validObservationBinding(
                facts.deliveryConfirmedInStremio,
                facts.deliveryAttemptId
            ) ||
            facts.resultsRemainInStremio == null ||
            !validObservationBinding(
                facts.resultsRemainInStremio,
                facts.resultsAttemptId
            ) ||
            facts.companionRoute !in routes ||
            facts.companionSessionIdentity !in identities
        ) {
            return preserve("INVALID_OR_INCOMPLETE_FACTS")
        }

        if (facts.searchSurfaceActive != true) {
            return preserve("STREMIO_SEARCH_NOT_ACTIVE")
        }
        if (facts.typedSearchFocused != true) {
            return CompanionTextEntryPlan(
                action = "FOCUS_TYPED_SEARCH",
                reason = "TEXT_FIELD_NOT_FOCUSED",
                acceptance = false
            )
        }
        if (facts.sensitiveInput == true) {
            return preserve("SENSITIVE_INPUT_FORBIDDEN")
        }
        if (facts.explicitCompanionInputGesture != true) {
            return preserve("EXPLICIT_USER_GESTURE_REQUIRED")
        }
        if (facts.companionRoute != VERIFIED_OFFICIAL_FIRE_TV_APP) {
            return preserve("COMPANION_ROUTE_NOT_VERIFIED")
        }
        if (facts.companionSessionIdentity != VERIFIED_CURRENT_DEVICE) {
            return preserve("COMPANION_DEVICE_NOT_VERIFIED")
        }
        if ((facts.deliveryConfirmedInStremio == true &&
                facts.deliveryAttemptId != facts.companionInputAttemptId) ||
            (facts.resultsRemainInStremio == true &&
                facts.resultsAttemptId != facts.companionInputAttemptId)
        ) {
            return preserve("ACCEPTANCE_NOT_BOUND_TO_CURRENT_INPUT")
        }
        if (facts.deliveryConfirmedInStremio != true ||
            facts.resultsRemainInStremio != true
        ) {
            return CompanionTextEntryPlan(
                action = "OFFER_COMPANION_TEXT_ENTRY",
                reason = "SUPPORTED_TEXT_ROUTE_AWAITING_ACCEPTANCE",
                acceptance = false
            )
        }
        return CompanionTextEntryPlan(
            action = "REQUIRE_SOURCE_BOUND_ACCEPTANCE_RECEIPT",
            reason = "DELIVERY_OBSERVED_RECEIPT_REQUIRED",
            acceptance = false
        )
    }

    private fun validObservationBinding(observed: Boolean, attemptId: String?) =
        if (observed) validAttemptId(attemptId) else attemptId == null

    internal fun validAttemptId(value: String?): Boolean {
        if (value == null || !sha256.matches(value) ||
            value == NULL_SHA256 || value == EMPTY_SHA256
        ) {
            return false
        }
        return !isPeriodicPlaceholder(value)
    }

    private fun isPeriodicPlaceholder(value: String): Boolean {
        for (width in intArrayOf(1, 2, 4, 8, 16, 32)) {
            var periodic = true
            var index = width
            while (index < value.length) {
                if (value[index] != value[index % width]) {
                    periodic = false
                    break
                }
                index += 1
            }
            if (periodic) return true
        }
        return false
    }

    private fun preserve(reason: String) = CompanionTextEntryPlan(
        action = "PRESERVE_TYPED_SEARCH",
        reason = reason,
        acceptance = false
    )
}
