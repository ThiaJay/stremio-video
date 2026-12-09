package org.pss.stremio.tv

import java.util.AbstractMap.SimpleImmutableEntry
import kotlin.collections.AbstractMap
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class NativeCompanionAcceptanceReceiptAdapterTest {
    private val source = "41cf6794ba4200b839c53531555f0f3998df4cbb01a4d5cb0b94e3ca5e23947d"
    private val executor = "8fba13dab71d6fdd8a9b9db1f06e81315dfbfd69167b6097f724604db3c91cdf"
    private val device = "263a4dbe41488fb87214b0032339dbb9f0c8da14c16dfcf13084bf3c2552eca5"
    private val attempt = "c7ce66d0fb14e3c2d4d920918cc6cc7e488668b08dddeb7b85e44de3b9f3eb01"
    private val evaluatedAt = "2026-11-03T04:00:00.000Z"

    @Test fun exactClosedMapAdaptsAndValidatesWithoutQueryProjection() {
        val raw = wire()
        val adapted = NativeCompanionAcceptanceReceiptAdapter.adapt(raw)
        assertTrue(adapted.accepted)
        assertEquals("WIRE_RECEIPT_ADAPTED", adapted.reason)
        assertNotNull(adapted.receipt)
        assertFalse(adapted.toString().contains("bounded query"))

        val decision = NativeCompanionAcceptanceReceiptAdapter.adaptValidateAndPlan(
            raw,
            expected(),
            evaluatedAt
        )
        assertTrue(decision.validation.accepted)
        assertEquals("ACCEPT_COMPANION_TEXT_ENTRY", decision.plan.action)
        assertFalse(decision.toString().contains("bounded query"))
    }

    @Test fun adaptedReceiptCannotBypassExpectedReviewedExecutor() {
        val decision = NativeCompanionAcceptanceReceiptAdapter.adaptValidateAndPlan(
            wire(),
            expected(executorSourceSha256 = "d".repeat(64)),
            evaluatedAt
        )
        assertFalse(decision.validation.accepted)
        assertEquals("EXPECTED_SOURCE_AUTHORITY_INVALID", decision.validation.reason)
        assertEquals("PRESERVE_TYPED_SEARCH", decision.plan.action)
    }

    @Test fun invalidExpectedAuthorityRejectsBeforeHostileWireAccess() {
        val decision = NativeCompanionAcceptanceReceiptAdapter.adaptValidateAndPlan(
            ThrowingEntriesMap(),
            expected(executorSourceSha256 = null),
            evaluatedAt
        )
        assertFalse(decision.validation.accepted)
        assertEquals("EXPECTED_SOURCE_AUTHORITY_INVALID", decision.validation.reason)
        assertEquals("PRESERVE_TYPED_SEARCH", decision.plan.action)
    }

    @Test fun missingAndUnknownKeysRejectClosedSchema() {
        val missing = wire().apply { remove("route") }
        val unknown = wire().apply { put("unknown", "value") }
        val replaced = wire().apply {
            remove("route")
            put("unknown", "value")
        }
        for (value in listOf(missing, unknown, replaced)) {
            val result = NativeCompanionAcceptanceReceiptAdapter.adapt(value)
            assertFalse(result.accepted)
            assertEquals("WIRE_SCHEMA_MISMATCH", result.reason)
            assertNull(result.receipt)
        }
    }

    @Test fun wrongScalarTypesAndNullsRejectBeforeValidation() {
        val invalid = listOf(
            wire().apply { this["schemaVersion"] = 1.0 },
            wire().apply { this["executorReviewed"] = "true" },
            wire().apply { this["resultsRemainInStremio"] = null },
            wire().apply { this["appVersion"] = 112L },
            wire().apply { this["expectedText"] = listOf("bounded query") }
        )
        for (value in invalid) {
            assertEquals(
                "WIRE_TYPE_OR_BOUND_VIOLATION",
                NativeCompanionAcceptanceReceiptAdapter.adapt(value).reason
            )
        }
    }

    @Test fun integralSchemaNumbersRemainTypedForContractValidation() {
        for (three in listOf<Any>(3.toByte(), 3.toShort(), 3, 3L)) {
            val adapted = NativeCompanionAcceptanceReceiptAdapter.adapt(
                wire().apply { this["schemaVersion"] = three }
            )
            assertTrue(adapted.accepted)
            assertEquals(3, adapted.receipt?.schemaVersion)
        }
        assertEquals(
            "UNSUPPORTED_RECEIPT_CONTRACT",
            NativeCompanionAcceptanceReceiptAdapter.adaptValidateAndPlan(
                wire().apply { this["schemaVersion"] = 2L },
                expected(),
                evaluatedAt
            ).validation.reason
        )
    }

    @Test fun oversizedAndControlCharacterTextRejectsWireObject() {
        val invalid = listOf(
            wire().apply { this["expectedText"] = "x".repeat(161) },
            wire().apply { this["deviceModel"] = "AFTKRT\nother" },
            wire().apply { this["observationStartedAt"] = "x".repeat(161) }
        )
        for (value in invalid) {
            assertEquals(
                "WIRE_TYPE_OR_BOUND_VIOLATION",
                NativeCompanionAcceptanceReceiptAdapter.adapt(value).reason
            )
        }
    }

    @Test fun aggregateTextBudgetRejectsIndividuallyBoundedFields() {
        val raw = wire()
        for (key in listOf(
            "contractId",
            "contractSourceSha256",
            "executorSourceSha256",
            "deviceIdentityDigest",
            "deviceModel",
            "deviceIdentityStatus",
            "appPackage"
        )) {
            raw[key] = "x".repeat(160)
        }
        assertEquals(
            "WIRE_TYPE_OR_BOUND_VIOLATION",
            NativeCompanionAcceptanceReceiptAdapter.adapt(raw).reason
        )
    }

    @Test fun throwingMapFailsClosedWithoutEscaping() {
        val result = NativeCompanionAcceptanceReceiptAdapter.adapt(ThrowingEntriesMap())
        assertFalse(result.accepted)
        assertEquals("INVALID_OR_HOSTILE_WIRE_INPUT", result.reason)
    }

    @Test fun iteratorCardinalityDriftFailsClosed() {
        val source = wire().entries.map { it.key to it.value }
        val result = NativeCompanionAcceptanceReceiptAdapter.adapt(
            CardinalityDriftMap(source, source.size - 1)
        )
        assertFalse(result.accepted)
        assertEquals("WIRE_SCHEMA_MISMATCH", result.reason)
    }

    @Test fun surplusIteratorStopsAtClosedSchemaBoundary() {
        val source = wire().entries.map { it.key to it.value }
        val hostile = SurplusIteratorMap(source, surplusEntries = 10_000)
        val result = NativeCompanionAcceptanceReceiptAdapter.adapt(hostile)
        assertFalse(result.accepted)
        assertEquals("WIRE_SCHEMA_MISMATCH", result.reason)
        assertEquals(source.size, hostile.nextCalls)
    }

    @Test fun duplicateIteratorKeyFailsClosed() {
        val source = wire().entries.map { it.key to it.value }.toMutableList()
        source[source.lastIndex] = source.first()
        val result = NativeCompanionAcceptanceReceiptAdapter.adapt(
            CardinalityDriftMap(source, source.size)
        )
        assertFalse(result.accepted)
        assertEquals("WIRE_SCHEMA_MISMATCH", result.reason)
    }

    @Test fun adaptedReceiptIsDetachedFromLaterCallerMutation() {
        val raw = wire()
        val adapted = NativeCompanionAcceptanceReceiptAdapter.adapt(raw)
        raw["readBackText"] = "later mutation"
        raw["resultsRemainInStremio"] = false
        assertEquals("bounded query", adapted.receipt?.readBackText)
        assertEquals(true, adapted.receipt?.resultsRemainInStremio)
        assertTrue(
            NativeCompanionAcceptanceReceipt.validate(
                adapted.receipt,
                expected(),
                evaluatedAt
            ).accepted
        )
    }

    @Test fun rejectedWirePreservesTypedSearchAndNeverInventsAcceptance() {
        val decision = NativeCompanionAcceptanceReceiptAdapter.adaptValidateAndPlan(
            wire().apply { remove("route") },
            expected(),
            evaluatedAt
        )
        assertFalse(decision.validation.accepted)
        assertEquals("RECEIPT_WIRE_WIRE_SCHEMA_MISMATCH", decision.validation.reason)
        assertEquals("PRESERVE_TYPED_SEARCH", decision.plan.action)
        assertFalse(decision.plan.acceptance)
    }

    @Test fun adapterSchemaExposesNoMutationOrAudioPayloadOperation() {
        val fieldNames = CompanionAcceptanceAdaptation::class.java.declaredFields.map { it.name }
        assertFalse(fieldNames.any { it.contains("query", ignoreCase = true) })
        assertFalse(fieldNames.any { it.contains("audio", ignoreCase = true) })
        assertFalse(fieldNames.any { it.contains("microphone", ignoreCase = true) })
        assertFalse(fieldNames.any { it.contains("accountMutation", ignoreCase = true) })
    }

    private fun expected(
        executorSourceSha256: String? = executor,
        companionInputAttemptId: String? = attempt
    ) = ExpectedCompanionAcceptance(
        contractSourceSha256 = source,
        executorSourceSha256 = executorSourceSha256,
        companionInputAttemptId = companionInputAttemptId,
        deviceIdentityDigest = device,
        deviceModel = "AFTKRT",
        appPackage = "com.stremio.one",
        appVersion = "1.11.2",
        expectedTextSha256 = NativeCompanionAcceptanceReceipt.digestExpectedText("bounded query")
    )

    private fun wire() = linkedMapOf<String, Any?>(
        "schemaVersion" to 3L,
        "contractId" to NativeCompanionAcceptanceReceipt.CONTRACT_ID,
        "contractSourceSha256" to source,
        "executorSourceSha256" to executor,
        "executorReviewed" to true,
        "companionInputAttemptId" to attempt,
        "deviceIdentityDigest" to device,
        "deviceModel" to "AFTKRT",
        "deviceIdentityStatus" to NativeCompanionTextEntryPolicy.VERIFIED_CURRENT_DEVICE,
        "appPackage" to "com.stremio.one",
        "appVersion" to "1.11.2",
        "route" to NativeCompanionTextEntryPolicy.VERIFIED_OFFICIAL_FIRE_TV_APP,
        "observationStartedAt" to "2026-11-03T03:54:00.000Z",
        "observationCompletedAt" to "2026-11-03T03:55:00.000Z",
        "explicitCompanionInputGesture" to true,
        "searchSurfaceBefore" to "stremio",
        "typedSearchFocused" to true,
        "sensitiveInput" to false,
        "audioCaptured" to false,
        "accountMutation" to false,
        "settingsMutation" to false,
        "playbackStarted" to false,
        "expectedText" to "bounded query",
        "readBackText" to "bounded query",
        "searchSurfaceAfter" to "stremio",
        "resultsRemainInStremio" to true
    )

    private class ThrowingEntriesMap : AbstractMap<String, Any?>() {
        override val entries: Set<Map.Entry<String, Any?>>
            get() = throw IllegalStateException("hostile map")
    }

    private class CardinalityDriftMap(
        source: List<Pair<String, Any?>>,
        private val advertisedSize: Int
    ) : AbstractMap<String, Any?>() {
        private val detached = source.map { (key, value) ->
            SimpleImmutableEntry<String, Any?>(key, value)
        }
        override val entries: Set<Map.Entry<String, Any?>> =
            object : AbstractSet<Map.Entry<String, Any?>>() {
                override val size: Int
                    get() = advertisedSize

                override fun iterator(): Iterator<Map.Entry<String, Any?>> =
                    detached.iterator()
            }
    }

    private class SurplusIteratorMap(
        source: List<Pair<String, Any?>>,
        private val surplusEntries: Int
    ) : AbstractMap<String, Any?>() {
        private val detached = source.map { (key, value) ->
            SimpleImmutableEntry<String, Any?>(key, value)
        }
        var nextCalls = 0
            private set

        override val entries: Set<Map.Entry<String, Any?>> =
            object : AbstractSet<Map.Entry<String, Any?>>() {
                override val size: Int
                    get() = detached.size

                override fun iterator(): Iterator<Map.Entry<String, Any?>> =
                    object : Iterator<Map.Entry<String, Any?>> {
                        private var index = 0

                        override fun hasNext(): Boolean =
                            index < detached.size + surplusEntries

                        override fun next(): Map.Entry<String, Any?> {
                            if (!hasNext()) throw NoSuchElementException()
                            val current = index++
                            nextCalls += 1
                            return if (current < detached.size) {
                                detached[current]
                            } else {
                                SimpleImmutableEntry("surplus-$current", "hostile")
                            }
                        }
                    }
            }
    }
}
