package org.pss.stremio.tv

import java.util.concurrent.atomic.AtomicBoolean
import java.util.concurrent.atomic.AtomicReference
import kotlin.collections.AbstractMap
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class NativeCompanionAcceptanceSessionTest {
    private val source = "41cf6794ba4200b839c53531555f0f3998df4cbb01a4d5cb0b94e3ca5e23947d"
    private val executor = "8fba13dab71d6fdd8a9b9db1f06e81315dfbfd69167b6097f724604db3c91cdf"
    private val device = "263a4dbe41488fb87214b0032339dbb9f0c8da14c16dfcf13084bf3c2552eca5"
    private val attempt = "c7ce66d0fb14e3c2d4d920918cc6cc7e488668b08dddeb7b85e44de3b9f3eb01"
    private val openedAt = "2026-11-03T05:54:00.000Z"
    private val evaluatedAt = "2026-11-03T06:00:00.000Z"

    @Test fun exactReceiptCanBeEvaluatedOnce() {
        val session = session()
        assertNotNull(session)
        val decision = session!!.evaluate(wire(), evaluatedAt)
        assertTrue(decision.validation.accepted)
        assertEquals("ACCEPT_COMPANION_TEXT_ENTRY", decision.plan.action)
    }

    @Test fun duplicateReceiptReplayIsRefusedAfterAcceptance() {
        val session = session()!!
        assertTrue(session.evaluate(wire(), evaluatedAt).validation.accepted)
        val replay = session.evaluate(wire(), evaluatedAt)
        assertFalse(replay.validation.accepted)
        assertEquals("SESSION_ALREADY_CONSUMED", replay.validation.reason)
        assertEquals("PRESERVE_TYPED_SEARCH", replay.plan.action)
    }

    @Test fun rejectedAttemptConsumesSessionBeforeLaterValidReceipt() {
        val session = session()!!
        val rejected = session.evaluate(wire().apply { remove("route") }, evaluatedAt)
        assertEquals("RECEIPT_WIRE_WIRE_SCHEMA_MISMATCH", rejected.validation.reason)
        val later = session.evaluate(wire(), evaluatedAt)
        assertEquals("SESSION_ALREADY_CONSUMED", later.validation.reason)
        assertFalse(later.plan.acceptance)
    }

    @Test fun foreignThreadCannotEvaluateOrClose() {
        val session = session()!!
        val foreignDecision = AtomicReference<CompanionAcceptanceDecision?>()
        val foreignClose = AtomicBoolean(true)
        val thread = Thread {
            foreignDecision.set(session.evaluate(wire(), evaluatedAt))
            foreignClose.set(session.close())
        }
        thread.start()
        thread.join()
        assertEquals("SESSION_OWNER_THREAD_MISMATCH", foreignDecision.get()!!.validation.reason)
        assertFalse(foreignClose.get())
        assertTrue(session.evaluate(wire(), evaluatedAt).validation.accepted)
    }

    @Test fun closeRevokesUnusedSession() {
        val session = session()!!
        assertTrue(session.close())
        assertFalse(session.close())
        val decision = session.evaluate(wire(), evaluatedAt)
        assertEquals("SESSION_CLOSED", decision.validation.reason)
        assertEquals("PRESERVE_TYPED_SEARCH", decision.plan.action)
    }

    @Test fun nullExpectedCannotOpenSession() {
        assertNull(NativeCompanionAcceptanceSession.open(null, openedAt))
    }

    @Test fun sessionRequiresExpectedReviewedExecutorAuthority() {
        for (executor in listOf<String?>(null, "short", "B".repeat(64))) {
            assertNull(
                NativeCompanionAcceptanceSession.open(
                    expected(executorSourceSha256 = executor),
                    openedAt
                )
            )
        }
    }

    @Test fun sessionDiagnosticsExposeNoQueryOrDigest() {
        val expected = expected()
        val session = NativeCompanionAcceptanceSession.open(expected, openedAt)!!
        assertFalse(session.toString().contains("bounded query"))
        assertFalse(session.toString().contains(expected.expectedTextSha256!!))
        val fields = NativeCompanionAcceptanceSession::class.java.declaredFields.map { it.name }
        assertFalse(fields.any { it == "query" || it == "expectedText" })
    }

    @Test fun hostileMapConsumesSessionWithoutEscaping() {
        val session = session()!!
        val first = session.evaluate(ThrowingEntriesMap(), evaluatedAt)
        assertEquals("RECEIPT_WIRE_INVALID_OR_HOSTILE_WIRE_INPUT", first.validation.reason)
        assertEquals(
            "SESSION_ALREADY_CONSUMED",
            session.evaluate(wire(), evaluatedAt).validation.reason
        )
    }

    @Test fun earlierReceiptCannotBeReplayedInLaterSession() {
        val session = NativeCompanionAcceptanceSession.open(
            expected(),
            "2026-11-03T05:56:00.000Z"
        )!!
        val decision = session.evaluate(wire(), evaluatedAt)
        assertFalse(decision.validation.accepted)
        assertEquals("SESSION_OBSERVATION_PRECEDES_REQUEST", decision.validation.reason)
        assertEquals("PRESERVE_TYPED_SEARCH", decision.plan.action)
    }

    @Test fun evaluationClockRollbackIsRefusedAndConsumesSession() {
        val session = NativeCompanionAcceptanceSession.open(
            expected(),
            "2026-11-03T06:01:00.000Z"
        )!!
        val first = session.evaluate(wire(), evaluatedAt)
        assertEquals("SESSION_CLOCK_ROLLBACK", first.validation.reason)
        assertEquals(
            "SESSION_ALREADY_CONSUMED",
            session.evaluate(wire(), "2026-11-03T06:02:00.000Z").validation.reason
        )
    }

    @Test fun expiredSessionIsRefused() {
        val session = NativeCompanionAcceptanceSession.open(
            expected(),
            "2026-11-03T05:49:59.000Z"
        )!!
        val decision = session.evaluate(wire(), evaluatedAt)
        assertEquals("SESSION_EXPIRED", decision.validation.reason)
        assertFalse(decision.plan.acceptance)
    }

    @Test fun invalidSessionOpenTimeCannotOpen() {
        assertNull(NativeCompanionAcceptanceSession.open(expected(), null))
        assertNull(NativeCompanionAcceptanceSession.open(expected(), "not-an-instant"))
    }

    private fun session() =
        NativeCompanionAcceptanceSession.open(expected(), openedAt)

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
        "observationStartedAt" to "2026-11-03T05:55:00.000Z",
        "observationCompletedAt" to "2026-11-03T05:56:00.000Z",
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
}
