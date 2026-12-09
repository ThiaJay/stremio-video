package org.pss.stremio.tv

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class NativeCompanionAcceptanceReceiptTest {
    private val source = "41cf6794ba4200b839c53531555f0f3998df4cbb01a4d5cb0b94e3ca5e23947d"
    private val executor = "8fba13dab71d6fdd8a9b9db1f06e81315dfbfd69167b6097f724604db3c91cdf"
    private val device = "263a4dbe41488fb87214b0032339dbb9f0c8da14c16dfcf13084bf3c2552eca5"
    private val attempt = "c7ce66d0fb14e3c2d4d920918cc6cc7e488668b08dddeb7b85e44de3b9f3eb01"
    private val evaluatedAt = "2026-11-03T03:00:00.000Z"

    private fun expected(
        contractSourceSha256: String? = source,
        executorSourceSha256: String? = executor,
        companionInputAttemptId: String? = attempt,
        deviceIdentityDigest: String? = device,
        deviceModel: String? = "AFTKRT",
        appPackage: String? = "com.stremio.one",
        appVersion: String? = "1.11.2",
        expectedTextSha256: String? = NativeCompanionAcceptanceReceipt.digestExpectedText("bounded query")
    ) = ExpectedCompanionAcceptance(
        contractSourceSha256,
        executorSourceSha256,
        companionInputAttemptId,
        deviceIdentityDigest,
        deviceModel,
        appPackage,
        appVersion,
        expectedTextSha256
    )

    private fun receipt(
        schemaVersion: Int? = 3,
        contractId: String? = NativeCompanionAcceptanceReceipt.CONTRACT_ID,
        contractSourceSha256: String? = source,
        executorSourceSha256: String? = executor,
        executorReviewed: Boolean? = true,
        companionInputAttemptId: String? = attempt,
        deviceIdentityDigest: String? = device,
        deviceModel: String? = "AFTKRT",
        deviceIdentityStatus: String? = NativeCompanionTextEntryPolicy.VERIFIED_CURRENT_DEVICE,
        appPackage: String? = "com.stremio.one",
        appVersion: String? = "1.11.2",
        route: String? = NativeCompanionTextEntryPolicy.VERIFIED_OFFICIAL_FIRE_TV_APP,
        observationStartedAt: String? = "2026-11-03T02:54:00.000Z",
        observationCompletedAt: String? = "2026-11-03T02:55:00.000Z",
        explicitCompanionInputGesture: Boolean? = true,
        searchSurfaceBefore: String? = "stremio",
        typedSearchFocused: Boolean? = true,
        sensitiveInput: Boolean? = false,
        audioCaptured: Boolean? = false,
        accountMutation: Boolean? = false,
        settingsMutation: Boolean? = false,
        playbackStarted: Boolean? = false,
        expectedText: String? = "bounded query",
        readBackText: String? = expectedText,
        searchSurfaceAfter: String? = "stremio",
        resultsRemainInStremio: Boolean? = true
    ) = CompanionAcceptanceReceipt(
        schemaVersion,
        contractId,
        contractSourceSha256,
        executorSourceSha256,
        executorReviewed,
        companionInputAttemptId,
        deviceIdentityDigest,
        deviceModel,
        deviceIdentityStatus,
        appPackage,
        appVersion,
        route,
        observationStartedAt,
        observationCompletedAt,
        explicitCompanionInputGesture,
        searchSurfaceBefore,
        typedSearchFocused,
        sensitiveInput,
        audioCaptured,
        accountMutation,
        settingsMutation,
        playbackStarted,
        expectedText,
        readBackText,
        searchSurfaceAfter,
        resultsRemainInStremio
    )

    @Test fun exactFreshSourceBoundReceiptIsAcceptedWithoutQueryProjection() {
        val result = NativeCompanionAcceptanceReceipt.validate(
            receipt(), expected(), evaluatedAt
        )
        assertTrue(result.accepted)
        assertEquals("COMPANION_TEXT_ENTRY_ACCEPTED", result.reason)
        assertEquals(device, result.deviceIdentityDigest)
        assertEquals("com.stremio.one", result.appPackage)
        assertEquals("1.11.2", result.appVersion)
        assertEquals("2026-11-03T02:54:00.000Z", result.observationStartedAt)
        assertEquals("2026-11-03T02:55:00.000Z", result.observationCompletedAt)
        val fields = CompanionAcceptanceValidation::class.java.declaredFields.map { it.name }
        assertFalse(fields.any { it.contains("text", ignoreCase = true) })
        assertFalse(result.toString().contains("bounded query"))
        assertFalse(receipt().toString().contains("bounded query"))
    }

    @Test fun acceptedReceiptAloneCanPromoteCompanionPolicy() {
        val decision = NativeCompanionAcceptanceReceipt.validateAndPlan(
            receipt(), expected(), evaluatedAt
        )
        assertTrue(decision.validation.accepted)
        assertEquals("ACCEPT_COMPANION_TEXT_ENTRY", decision.plan.action)
        assertTrue(decision.plan.acceptance)
    }

    @Test fun nullAndUnsupportedContractsFailClosed() {
        assertEquals(
            "INVALID_INPUT",
            NativeCompanionAcceptanceReceipt.validate(null, expected(), evaluatedAt).reason
        )
        assertEquals(
            "INVALID_INPUT",
            NativeCompanionAcceptanceReceipt.validate(receipt(), null, evaluatedAt).reason
        )
        assertEquals(
            "UNSUPPORTED_RECEIPT_CONTRACT",
            NativeCompanionAcceptanceReceipt.validate(receipt(schemaVersion = 2), expected(), evaluatedAt).reason
        )
        assertEquals(
            "UNSUPPORTED_RECEIPT_CONTRACT",
            NativeCompanionAcceptanceReceipt.validate(receipt(contractId = "other"), expected(), evaluatedAt).reason
        )
    }

    @Test fun exactReviewedSourceBindingIsMandatory() {
        val invalid = listOf(
            receipt(contractSourceSha256 = "A".repeat(64)),
            receipt(contractSourceSha256 = "d".repeat(64)),
            receipt(executorSourceSha256 = "short"),
            receipt(executorSourceSha256 = "d".repeat(64)),
            receipt(executorReviewed = false),
            receipt(executorReviewed = null)
        )
        for (value in invalid) {
            assertEquals(
                "SOURCE_BINDING_NOT_VERIFIED",
                NativeCompanionAcceptanceReceipt.validate(value, expected(), evaluatedAt).reason
            )
        }
    }

    @Test fun expectedReviewedExecutorBindingIsMandatory() {
        val invalid = listOf(
            expected(executorSourceSha256 = null),
            expected(executorSourceSha256 = "short"),
            expected(executorSourceSha256 = "B".repeat(64)),
            expected(executorSourceSha256 = "d".repeat(64))
        )
        for (value in invalid) {
            assertEquals(
                "SOURCE_BINDING_NOT_VERIFIED",
                NativeCompanionAcceptanceReceipt.validate(receipt(), value, evaluatedAt).reason
            )
        }
    }

    @Test fun receiptAndExpectedMustBindTheSameCurrentInputAttempt() {
        val otherAttempt = "d9298a10d1b0735837dc4bd85dac641b0f3cef27a47e5d53a54f2f3f5b2fcffa"
        val invalid = listOf(
            receipt(companionInputAttemptId = null),
            receipt(companionInputAttemptId = "0".repeat(64)),
            receipt(companionInputAttemptId = "ab".repeat(32)),
            receipt(companionInputAttemptId = otherAttempt)
        )
        for (value in invalid) {
            assertEquals(
                "ATTEMPT_BINDING_NOT_VERIFIED",
                NativeCompanionAcceptanceReceipt.validate(value, expected(), evaluatedAt).reason
            )
        }
        assertEquals(
            "ATTEMPT_BINDING_NOT_VERIFIED",
            NativeCompanionAcceptanceReceipt.validate(
                receipt(),
                expected(companionInputAttemptId = otherAttempt),
                evaluatedAt
            ).reason
        )
    }

    @Test fun exactPrivateDeviceIdentityAndModelAreMandatory() {
        val invalid = listOf(
            receipt(deviceIdentityDigest = "d".repeat(64)),
            receipt(deviceIdentityDigest = "raw-device-name"),
            receipt(deviceModel = "other"),
            receipt(deviceModel = null),
            receipt(deviceIdentityStatus = "unknown")
        )
        for (value in invalid) {
            assertEquals(
                "DEVICE_IDENTITY_NOT_VERIFIED",
                NativeCompanionAcceptanceReceipt.validate(value, expected(), evaluatedAt).reason
            )
        }
    }

    @Test fun exactAppVersionAndOfficialRouteAreMandatory() {
        val invalid = listOf(
            receipt(appPackage = "org.thiajay.stremiotvcompanion"),
            receipt(appPackage = null),
            receipt(appVersion = "1.11.3"),
            receipt(appVersion = " 1.11.2"),
            receipt(route = "unknown")
        )
        for (value in invalid) {
            assertEquals(
                "APP_OR_ROUTE_MISMATCH",
                NativeCompanionAcceptanceReceipt.validate(value, expected(), evaluatedAt).reason
            )
        }
    }

    @Test fun selfConsistentNonOfficialPackageCannotClaimOfficialRoute() {
        val appPackage = "com.example.fake"
        val result = NativeCompanionAcceptanceReceipt.validate(
            receipt(appPackage = appPackage),
            expected(appPackage = appPackage),
            evaluatedAt
        )
        assertFalse(result.accepted)
        assertEquals("APP_OR_ROUTE_MISMATCH", result.reason)
    }

    @Test fun observationIntervalMustBeCanonicalOrderedBoundedAndFresh() {
        assertTrue(
            NativeCompanionAcceptanceReceipt.validate(
                receipt(
                    observationStartedAt = "2026-11-03T02:49:59.999Z",
                    observationCompletedAt = "2026-11-03T02:59:59.999Z"
                ), expected(), evaluatedAt
            ).accepted
        )
        assertTrue(
            NativeCompanionAcceptanceReceipt.validate(
                receipt(
                    observationStartedAt = "2026-11-03T02:59:30.000Z",
                    observationCompletedAt = "2026-11-03T03:00:30.000Z"
                ), expected(), evaluatedAt
            ).accepted
        )
        val invalid = listOf(
            receipt(
                observationStartedAt = "2026-11-03T02:55:00.000Z",
                observationCompletedAt = "2026-11-03T02:55:00.000Z"
            ),
            receipt(
                observationStartedAt = "2026-11-03T02:56:00.000Z",
                observationCompletedAt = "2026-11-03T02:55:00.000Z"
            ),
            receipt(
                observationStartedAt = "2026-11-03T02:49:59.998Z",
                observationCompletedAt = "2026-11-03T03:00:00.000Z"
            ),
            receipt(observationCompletedAt = "2026-11-03T02:49:59.999Z"),
            receipt(observationCompletedAt = "2026-11-03T03:00:30.001Z"),
            receipt(observationStartedAt = "not-a-time"),
            receipt(observationCompletedAt = "2026-11-03T02:55:00Z")
        )
        for (value in invalid) {
            assertEquals(
                "STALE_OR_INVALID_OBSERVATION_INTERVAL",
                NativeCompanionAcceptanceReceipt.validate(value, expected(), evaluatedAt).reason
            )
        }
    }

    @Test fun explicitFocusedStremioInputPreconditionsAreMandatory() {
        val invalid = listOf(
            receipt(explicitCompanionInputGesture = false),
            receipt(searchSurfaceBefore = "fire-tv-global"),
            receipt(typedSearchFocused = false)
        )
        for (value in invalid) {
            assertEquals(
                "INPUT_PRECONDITION_NOT_PROVEN",
                NativeCompanionAcceptanceReceipt.validate(value, expected(), evaluatedAt).reason
            )
        }
    }

    @Test fun everyPreservationInvariantMustBeExplicitlyFalse() {
        val invalid = listOf(
            receipt(sensitiveInput = true),
            receipt(audioCaptured = true),
            receipt(accountMutation = true),
            receipt(settingsMutation = true),
            receipt(playbackStarted = true),
            receipt(audioCaptured = null)
        )
        for (value in invalid) {
            assertEquals(
                "PRESERVATION_INVARIANT_FAILED",
                NativeCompanionAcceptanceReceipt.validate(value, expected(), evaluatedAt).reason
            )
        }
    }

    @Test fun exactBoundedTextReadbackIsMandatory() {
        val invalid = listOf(
            receipt(expectedText = "", readBackText = ""),
            receipt(expectedText = " padded", readBackText = " padded"),
            receipt(expectedText = "x".repeat(161), readBackText = "x".repeat(161)),
            receipt(expectedText = "one", readBackText = "two"),
            receipt(expectedText = null, readBackText = null),
            receipt(expectedText = "line\nbreak", readBackText = "line\nbreak"),
            receipt(expectedText = "\uD800", readBackText = "\uD800")
        )
        for (value in invalid) {
            assertEquals(
                "EXACT_TEXT_DELIVERY_NOT_PROVEN",
                NativeCompanionAcceptanceReceipt.validate(value, expected(), evaluatedAt).reason
            )
        }
    }

    @Test fun expectedTextDigestBindsReceiptToCurrentRequest() {
        val digest = NativeCompanionAcceptanceReceipt.digestExpectedText("bounded query")
        assertEquals(
            "f1ade0a4523592cbbc760a1c2eb905e507e99d9cfbc264252d1d2bdc5ca99a73",
            digest
        )
        assertTrue(
            NativeCompanionAcceptanceReceipt.validate(
                receipt(),
                expected(expectedTextSha256 = digest),
                evaluatedAt
            ).accepted
        )
    }

    @Test fun selfConsistentDifferentTextCannotReplaceCurrentRequest() {
        val result = NativeCompanionAcceptanceReceipt.validate(
            receipt(expectedText = "different", readBackText = "different"),
            expected(),
            evaluatedAt
        )
        assertFalse(result.accepted)
        assertEquals("EXPECTED_TEXT_BINDING_NOT_VERIFIED", result.reason)
    }

    @Test fun invalidExpectedDigestFailsClosedWithoutQueryProjection() {
        for (digest in listOf<String?>(null, "short", "A".repeat(64), "d".repeat(64))) {
            val result = NativeCompanionAcceptanceReceipt.validate(
                receipt(),
                expected(expectedTextSha256 = digest),
                evaluatedAt
            )
            assertFalse(result.accepted)
            assertEquals("EXPECTED_TEXT_BINDING_NOT_VERIFIED", result.reason)
            assertFalse(result.toString().contains("bounded query"))
        }
    }

    @Test fun periodicOrNullSourceAndDeviceDigestsCannotManufactureAuthority() {
        val placeholders = listOf(
            "0".repeat(64),
            "ab".repeat(32),
            "abcd".repeat(16),
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        )
        for (placeholder in placeholders) {
            assertEquals(
                "SOURCE_BINDING_NOT_VERIFIED",
                NativeCompanionAcceptanceReceipt.validate(
                    receipt(contractSourceSha256 = placeholder), expected(), evaluatedAt
                ).reason
            )
            assertEquals(
                "DEVICE_IDENTITY_NOT_VERIFIED",
                NativeCompanionAcceptanceReceipt.validate(
                    receipt(deviceIdentityDigest = placeholder), expected(), evaluatedAt
                ).reason
            )
        }
    }

    @Test fun malformedUnicodeCannotAcquireRequestBinding() {
        for (value in listOf("\uD800", "\uDC00", "ok\uD800tail", "line\nbreak")) {
            assertNull(NativeCompanionAcceptanceReceipt.digestExpectedText(value))
        }
        assertTrue(NativeCompanionAcceptanceReceipt.digestExpectedText("emoji \uD83D\uDE00") != null)
    }

    @Test fun resultsMustRemainInsideStremio() {
        for (value in listOf(
            receipt(searchSurfaceAfter = "fire-tv-global"),
            receipt(resultsRemainInStremio = false),
            receipt(resultsRemainInStremio = null)
        )) {
            assertEquals(
                "IN_APP_RESULT_RETENTION_NOT_PROVEN",
                NativeCompanionAcceptanceReceipt.validate(value, expected(), evaluatedAt).reason
            )
        }
    }

    @Test fun rejectedReceiptPreservesTypedSearchWithoutAcceptance() {
        val decision = NativeCompanionAcceptanceReceipt.validateAndPlan(
            receipt(readBackText = "different"), expected(), evaluatedAt
        )
        assertFalse(decision.validation.accepted)
        assertEquals("PRESERVE_TYPED_SEARCH", decision.plan.action)
        assertEquals(
            "COMPANION_ACCEPTANCE_RECEIPT_EXACT_TEXT_DELIVERY_NOT_PROVEN",
            decision.plan.reason
        )
        assertFalse(decision.plan.acceptance)
        assertNull(decision.validation.deviceIdentityDigest)
    }

    @Test fun receiptSchemaCarriesNoRawIdentityOrAudioPayload() {
        val fields = CompanionAcceptanceReceipt::class.java.declaredFields.map { it.name }.toSet()
        assertFalse(fields.any { it.contains("serial", ignoreCase = true) })
        assertFalse(fields.any { it.contains("address", ignoreCase = true) })
        assertFalse(fields.any { it.contains("ip", ignoreCase = true) })
        assertFalse(fields.any { it.contains("audioData", ignoreCase = true) })
        assertFalse(fields.any { it.contains("transcript", ignoreCase = true) })
        assertTrue("deviceIdentityDigest" in fields)
        val expectedFields = ExpectedCompanionAcceptance::class.java.declaredFields.map { it.name }
        assertFalse(expectedFields.any { it == "expectedText" || it == "query" })
        assertTrue("executorSourceSha256" in expectedFields)
        assertTrue("expectedTextSha256" in expectedFields)
        assertFalse(expected().toString().contains(expected().expectedTextSha256!!))
        assertFalse(expected().toString().contains(expected().executorSourceSha256!!))
    }
}
