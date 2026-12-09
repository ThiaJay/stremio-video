package org.pss.stremio.tv

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Test

class NativeCompanionTextEntryPolicyTest {
    private val attempt = "c7ce66d0fb14e3c2d4d920918cc6cc7e488668b08dddeb7b85e44de3b9f3eb01"
    private val otherAttempt = "d9298a10d1b0735837dc4bd85dac641b0f3cef27a47e5d53a54f2f3f5b2fcffa"

    private fun facts(
        searchSurfaceActive: Boolean? = true,
        typedSearchFocused: Boolean? = true,
        explicitCompanionInputGesture: Boolean? = true,
        companionInputAttemptId: String? = attempt,
        sensitiveInput: Boolean? = false,
        deliveryConfirmedInStremio: Boolean? = false,
        deliveryAttemptId: String? = if (deliveryConfirmedInStremio == true) attempt else null,
        resultsRemainInStremio: Boolean? = false,
        resultsAttemptId: String? = if (resultsRemainInStremio == true) attempt else null,
        companionRoute: String? = NativeCompanionTextEntryPolicy.VERIFIED_OFFICIAL_FIRE_TV_APP,
        companionSessionIdentity: String? = NativeCompanionTextEntryPolicy.VERIFIED_CURRENT_DEVICE
    ) = CompanionTextEntryFacts(
        searchSurfaceActive,
        typedSearchFocused,
        explicitCompanionInputGesture,
        companionInputAttemptId,
        sensitiveInput,
        deliveryConfirmedInStremio,
        deliveryAttemptId,
        resultsRemainInStremio,
        resultsAttemptId,
        companionRoute,
        companionSessionIdentity
    )

    @Test fun supportedRouteIsOnlyOfferedBeforeLiveAcceptance() {
        val plan = NativeCompanionTextEntryPolicy.plan(facts())
        assertEquals("OFFER_COMPANION_TEXT_ENTRY", plan.action)
        assertEquals("SUPPORTED_TEXT_ROUTE_AWAITING_ACCEPTANCE", plan.reason)
        assertFalse(plan.acceptance)
    }

    @Test fun deliveryAndResultsRequireTheSeparateSourceBoundReceipt() {
        assertFalse(
            NativeCompanionTextEntryPolicy.plan(
                facts(deliveryConfirmedInStremio = true)
            ).acceptance
        )
        val observed = NativeCompanionTextEntryPolicy.plan(
            facts(deliveryConfirmedInStremio = true, resultsRemainInStremio = true)
        )
        assertEquals("REQUIRE_SOURCE_BOUND_ACCEPTANCE_RECEIPT", observed.action)
        assertEquals("DELIVERY_OBSERVED_RECEIPT_REQUIRED", observed.reason)
        assertFalse(observed.acceptance)
    }

    @Test fun staleOrCrossAttemptObservationsCannotAdvanceThePlanner() {
        for (value in listOf(
            facts(
                deliveryConfirmedInStremio = true,
                deliveryAttemptId = otherAttempt,
                resultsRemainInStremio = true
            ),
            facts(
                deliveryConfirmedInStremio = true,
                resultsRemainInStremio = true,
                resultsAttemptId = otherAttempt
            )
        )) {
            val result = NativeCompanionTextEntryPolicy.plan(value)
            assertEquals("PRESERVE_TYPED_SEARCH", result.action)
            assertEquals("ACCEPTANCE_NOT_BOUND_TO_CURRENT_INPUT", result.reason)
            assertFalse(result.acceptance)
        }
    }

    @Test fun placeholderAttemptIdentitiesFailClosed() {
        for (value in listOf<String?>(
            null,
            "0".repeat(64),
            "ab".repeat(32),
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        )) {
            val result = NativeCompanionTextEntryPolicy.plan(
                facts(companionInputAttemptId = value)
            )
            assertEquals("INVALID_OR_INCOMPLETE_FACTS", result.reason)
            assertFalse(result.acceptance)
        }
    }

    @Test fun unknownOrUnavailableRoutePreservesTypedSearch() {
        for (route in listOf("unknown", "unavailable")) {
            val plan = NativeCompanionTextEntryPolicy.plan(facts(companionRoute = route))
            assertEquals("PRESERVE_TYPED_SEARCH", plan.action)
            assertEquals("COMPANION_ROUTE_NOT_VERIFIED", plan.reason)
            assertFalse(plan.acceptance)
        }
    }

    @Test fun differentOrUnknownDeviceCannotBeAccepted() {
        for (identity in listOf("mismatch", "unknown")) {
            val plan = NativeCompanionTextEntryPolicy.plan(
                facts(companionSessionIdentity = identity)
            )
            assertEquals("COMPANION_DEVICE_NOT_VERIFIED", plan.reason)
            assertFalse(plan.acceptance)
        }
    }

    @Test fun missingExplicitGestureNeverOffersCompanionEntry() {
        val plan = NativeCompanionTextEntryPolicy.plan(
            facts(explicitCompanionInputGesture = false)
        )
        assertEquals("EXPLICIT_USER_GESTURE_REQUIRED", plan.reason)
        assertFalse(plan.acceptance)
    }

    @Test fun sensitiveInputIsAlwaysForbidden() {
        val plan = NativeCompanionTextEntryPolicy.plan(facts(sensitiveInput = true))
        assertEquals("SENSITIVE_INPUT_FORBIDDEN", plan.reason)
        assertFalse(plan.acceptance)
    }

    @Test fun inactiveSearchSurfaceCannotOfferCompanionEntry() {
        val plan = NativeCompanionTextEntryPolicy.plan(facts(searchSurfaceActive = false))
        assertEquals("STREMIO_SEARCH_NOT_ACTIVE", plan.reason)
        assertFalse(plan.acceptance)
    }

    @Test fun unfocusedFieldRequestsFocusWithoutAcceptance() {
        val plan = NativeCompanionTextEntryPolicy.plan(facts(typedSearchFocused = false))
        assertEquals("FOCUS_TYPED_SEARCH", plan.action)
        assertEquals("TEXT_FIELD_NOT_FOCUSED", plan.reason)
        assertFalse(plan.acceptance)
    }

    @Test fun nullOrIncompleteFactsFailClosed() {
        assertEquals(
            "INVALID_OR_INCOMPLETE_FACTS",
            NativeCompanionTextEntryPolicy.plan(null).reason
        )
        val incomplete = listOf(
            facts(searchSurfaceActive = null),
            facts(typedSearchFocused = null),
            facts(explicitCompanionInputGesture = null),
            facts(companionInputAttemptId = null),
            facts(sensitiveInput = null),
            facts(deliveryConfirmedInStremio = null),
            facts(deliveryConfirmedInStremio = true, deliveryAttemptId = null),
            facts(resultsRemainInStremio = null),
            facts(resultsRemainInStremio = true, resultsAttemptId = null),
            facts(companionRoute = null),
            facts(companionSessionIdentity = null)
        )
        for (value in incomplete) {
            assertEquals(
                "INVALID_OR_INCOMPLETE_FACTS",
                NativeCompanionTextEntryPolicy.plan(value).reason
            )
        }
    }

    @Test fun unrecognisedRouteAndIdentityFailClosed() {
        assertEquals(
            "INVALID_OR_INCOMPLETE_FACTS",
            NativeCompanionTextEntryPolicy.plan(facts(companionRoute = "claimed-phone-dictation")).reason
        )
        assertEquals(
            "INVALID_OR_INCOMPLETE_FACTS",
            NativeCompanionTextEntryPolicy.plan(facts(companionSessionIdentity = "trusted")).reason
        )
    }

    @Test fun dataObjectsDoNotExposeAnyMutationOrVoiceOperation() {
        val fieldNames = CompanionTextEntryFacts::class.java.declaredFields.map { it.name }.toSet()
        assertFalse(fieldNames.any { it.contains("audio", ignoreCase = true) })
        assertFalse(fieldNames.any { it.contains("microphone", ignoreCase = true) })
        assertFalse(fieldNames.any { it.contains("permission", ignoreCase = true) })
        assertFalse(fieldNames.any { it.contains("locale", ignoreCase = true) })
        assertFalse(fieldNames.any { it.contains("account", ignoreCase = true) })
    }
}
