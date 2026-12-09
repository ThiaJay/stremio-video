#!/usr/bin/env python3
"""Fail-closed, source-only safeguards for the isolated Android TV companion candidate."""
from __future__ import annotations
import hashlib
import json
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

ROOT=pathlib.Path(__file__).resolve().parents[1]
MANIFEST=ROOT/'src/main/AndroidManifest.xml'
ANDROID='{http://schemas.android.com/apk/res/android}'
SOURCE=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/CompanionTvActivity.kt'
SYNTHETIC_FIXTURES=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/SyntheticAudioFixture.kt'
SYNTHETIC_FIXTURES_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/SyntheticFixtureTest.kt'
SYNTHETIC_CUE_OBSERVER=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/SyntheticSubtitleCueDeliveryObserver.kt'
SYNTHETIC_CUE_OBSERVER_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/SyntheticSubtitleCueDeliveryObserverTest.kt'
SYNTHETIC_TRACK_OBSERVER=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/SyntheticSubtitleTrackStateObserver.kt'
SYNTHETIC_TRACK_OBSERVER_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/SyntheticSubtitleTrackStateObserverTest.kt'
SYNTHETIC_PLAYBACK_EVIDENCE=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/SyntheticSubtitlePlaybackEvidenceObserver.kt'
SYNTHETIC_PLAYBACK_EVIDENCE_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/SyntheticSubtitlePlaybackEvidenceObserverTest.kt'
SYNTHETIC_PREFERENCE_EVIDENCE=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/SyntheticSubtitlePreferenceEvidenceObserver.kt'
SYNTHETIC_PREFERENCE_EVIDENCE_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/SyntheticSubtitlePreferenceEvidenceObserverTest.kt'
SYNTHETIC_RENDER_PIPELINE=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/SyntheticSubtitleRenderPipelineObserver.kt'
SYNTHETIC_RENDER_PIPELINE_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/SyntheticSubtitleRenderPipelineObserverTest.kt'
SYNTHETIC_WINDOW_PIXELS=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/SyntheticSubtitleWindowPixelObserver.kt'
SYNTHETIC_WINDOW_PIXELS_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/SyntheticSubtitleWindowPixelObserverTest.kt'
SYNTHETIC_WINDOW_PIXEL_LEASE=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/SyntheticSubtitleWindowPixelCaptureLease.kt'
SYNTHETIC_WINDOW_PIXEL_LEASE_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/SyntheticSubtitleWindowPixelCaptureLeaseTest.kt'
SYNTHETIC_WINDOW_PIXEL_INSTRUMENTATION=ROOT/'src/androidTest/java/org/thiajay/stremiotvcompanion/CompanionTvPixelCopyInstrumentationTest.kt'
TITLE_WATCHED_INSTRUMENTATION=ROOT/'src/androidTest/java/org/thiajay/stremiotvcompanion/CompanionTvTitleWatchedInstrumentationTest.kt'
MOBILE_TITLE_WATCHED_INSTRUMENTATION=ROOT/'src/androidTest/java/org/thiajay/stremiotvcompanion/MobileTitleWatchedInstrumentationTest.kt'
STORY_ORDER_INSTRUMENTATION=ROOT/'src/androidTest/java/org/thiajay/stremiotvcompanion/CompanionTvStoryOrderInstrumentationTest.kt'
MOBILE_STORY_ORDER_INSTRUMENTATION=ROOT/'src/androidTest/java/org/thiajay/stremiotvcompanion/MobileStoryOrderInstrumentationTest.kt'
SEARCH_FOCUS_INSTRUMENTATION=ROOT/'src/androidTest/java/org/thiajay/stremiotvcompanion/CompanionTvSearchFocusInstrumentationTest.kt'
NATIVE_SUBTITLE_PROVENANCE=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/NativeSubtitlePreferenceProvenance.kt'
NATIVE_SUBTITLE_PROVENANCE_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/NativeSubtitlePreferenceProvenanceTest.kt'
NATIVE_SUBTITLE_STORE=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/NativeSubtitlePreferenceStore.kt'
NATIVE_SUBTITLE_STORE_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/NativeSubtitlePreferenceStoreTest.kt'
NATIVE_SUBTITLE_CODEC=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/NativeSubtitlePreferenceReceiptCodec.kt'
NATIVE_SUBTITLE_CODEC_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/NativeSubtitlePreferenceReceiptCodecTest.kt'
ANDROID_SUBTITLE_STORAGE=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/AndroidSubtitlePreferenceSharedPreferencesPort.kt'
ANDROID_SUBTITLE_STORAGE_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/AndroidSubtitlePreferenceSharedPreferencesPortTest.kt'
SUBTITLE_DIGEST_SOURCE=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/SecureRandomSubtitlePreferenceDigestSource.kt'
SUBTITLE_DIGEST_SOURCE_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/SecureRandomSubtitlePreferenceDigestSourceTest.kt'
ANDROID_SUBTITLE_STORE_OWNER=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/AndroidSubtitlePreferenceStoreOwner.kt'
ANDROID_SUBTITLE_STORE_OWNER_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/AndroidSubtitlePreferenceStoreOwnerTest.kt'
ANDROID_SUBTITLE_CHOICE_SESSION=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/AndroidSubtitlePreferenceChoiceSession.kt'
ANDROID_SUBTITLE_CHOICE_SESSION_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/AndroidSubtitlePreferenceChoiceSessionTest.kt'
ANDROID_SUBTITLE_CHOICE_TRANSACTION=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/AndroidSubtitlePreferenceChoiceTransaction.kt'
ANDROID_SUBTITLE_CHOICE_TRANSACTION_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/AndroidSubtitlePreferenceChoiceTransactionTest.kt'
ANDROID_SUBTITLE_CHOICE_WIDGET_CONTROLLER=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/AndroidSubtitlePreferenceChoiceWidgetController.kt'
ANDROID_SUBTITLE_CHOICE_WIDGET_CONTROLLER_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/AndroidSubtitlePreferenceChoiceWidgetControllerTest.kt'
ANDROID_SUBTITLE_CHOICE_WIDGET_PORT=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/AndroidSubtitlePreferenceChoiceWidgetPort.kt'
ANDROID_SUBTITLE_CHOICE_SCREEN_OWNER=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/AndroidSubtitlePreferenceChoiceScreenOwner.kt'
ANDROID_SUBTITLE_CHOICE_SCREEN_OWNER_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/AndroidSubtitlePreferenceChoiceScreenOwnerTest.kt'
SYNTHETIC_SUBTITLE_HOST=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/SyntheticSubtitlePreferenceHost.kt'
SYNTHETIC_SUBTITLE_HOST_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/SyntheticSubtitlePreferenceHostTest.kt'
PERSISTENT_SYNTHETIC_SUBTITLE_HOST=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/PersistentSyntheticSubtitlePreferenceHost.kt'
PERSISTENT_SYNTHETIC_SUBTITLE_HOST_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/PersistentSyntheticSubtitlePreferenceHostTest.kt'
PERSISTENT_SYNTHETIC_SUBTITLE_SCREEN_OWNER=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/PersistentSyntheticSubtitlePreferenceScreenOwner.kt'
PERSISTENT_SYNTHETIC_SUBTITLE_SCREEN_OWNER_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/PersistentSyntheticSubtitlePreferenceScreenOwnerTest.kt'
NATIVE_SUBTITLE_PLAYBACK_ACTUATOR=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/NativeSubtitlePlaybackPreferenceActuator.kt'
NATIVE_SUBTITLE_PLAYBACK_ACTUATOR_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/NativeSubtitlePlaybackPreferenceActuatorTest.kt'
MEDIA3_SUBTITLE_PLAYBACK_ADAPTER=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/Media3SubtitlePlaybackPreferenceAdapter.kt'
MEDIA3_SUBTITLE_PLAYBACK_ADAPTER_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/Media3SubtitlePlaybackPreferenceAdapterTest.kt'
STORY=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/StoryOrderContract.kt'
STORY_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/StoryOrderContractTest.kt'
MOBILE_STORY=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/MobileStoryOrderController.kt'
MOBILE_STORY_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/MobileStoryOrderControllerTest.kt'
MOBILE_STORY_HOST=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/MobileStoryOrderViewHost.kt'
MOBILE_STORY_HOST_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/MobileStoryOrderViewHostTest.kt'
ANDROID_MOBILE_STORY_WIDGET_PORT=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/AndroidMobileStoryOrderWidgetPort.kt'
ANDROID_MOBILE_STORY_SCREEN_OWNER=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/AndroidMobileStoryOrderScreenOwner.kt'
MOBILE_STORY_ACTIVITY=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/MobileStoryOrderLabActivity.kt'
SYNTHETIC_WATCHED_HOST=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/SyntheticTitleWatchedAccountHost.kt'
SYNTHETIC_WATCHED_HOST_TEST=ROOT/'src/test/java/org/thiajay/stremiotvcompanion/SyntheticTitleWatchedAccountHostTest.kt'
MOBILE_ICON=ROOT/'src/main/res/drawable/companion_mobile_icon.xml'
RECOVERY=ROOT/'src/main/java/org/pss/stremio/tv/NativePlaybackRecoveryPolicy.kt'
RECOVERY_TEST=ROOT/'src/test/java/org/pss/stremio/tv/NativePlaybackRecoveryPolicyTest.kt'
CLASSIFIER=ROOT/'src/main/java/org/pss/stremio/tv/NativeStreamFailureClassifier.kt'
CLASSIFIER_TEST=ROOT/'src/test/java/org/pss/stremio/tv/NativeStreamFailureClassifierTest.kt'
MEDIA3_INTAKE=ROOT/'src/main/java/org/pss/stremio/tv/NativeMedia3FailureIntake.kt'
MEDIA3_INTAKE_TEST=ROOT/'src/test/java/org/pss/stremio/tv/NativeMedia3FailureIntakeTest.kt'
MEDIA3_RETRY_ACTUATOR=ROOT/'src/main/java/org/pss/stremio/tv/NativeMedia3RetryActuator.kt'
MEDIA3_RETRY_ACTUATOR_TEST=ROOT/'src/test/java/org/pss/stremio/tv/NativeMedia3RetryActuatorTest.kt'
COMPANION_TEXT_ENTRY=ROOT/'src/main/java/org/pss/stremio/tv/NativeCompanionTextEntryPolicy.kt'
COMPANION_ACCEPTANCE=ROOT/'src/main/java/org/pss/stremio/tv/NativeCompanionAcceptanceReceipt.kt'
COMPANION_ACCEPTANCE_ADAPTER=ROOT/'src/main/java/org/pss/stremio/tv/NativeCompanionAcceptanceReceiptAdapter.kt'
COMPANION_ACCEPTANCE_SESSION=ROOT/'src/main/java/org/pss/stremio/tv/NativeCompanionAcceptanceSession.kt'
ACTUATOR=ROOT/'src/main/java/org/pss/stremio/tv/NativePlaybackRecoveryActuator.kt'
ACTUATOR_TEST=ROOT/'src/test/java/org/pss/stremio/tv/NativePlaybackRecoveryActuatorTest.kt'
BRIDGE=ROOT/'src/main/java/org/pss/stremio/tv/NativeTvBridge.kt'
BRIDGE_CURRENT_TEST=ROOT/'src/test/java/org/pss/stremio/tv/BridgeSmokeTest.kt'
BRIDGE_LEGACY_TEST=ROOT/'src/test/java/org/pss/stremio/tv/BridgeLegacyHardeningTest.kt'
PORTS=ROOT/'src/main/java/org/pss/stremio/tv/NativeTvPorts.kt'
PORTS_TEST=ROOT/'src/test/java/org/pss/stremio/tv/NativeTvPortsTest.kt'
EPISODE=ROOT/'src/main/java/org/pss/stremio/tv/NativeEpisodeWatchedAction.kt'
TITLE_WATCHED_MENU=ROOT/'src/main/java/org/pss/stremio/tv/NativeTvTitleWatchedMenu.kt'
TITLE_WATCHED_MENU_TEST=ROOT/'src/test/java/org/pss/stremio/tv/NativeTvTitleWatchedMenuTest.kt'
MOBILE_TITLE_WATCHED_MENU=ROOT/'src/main/java/org/pss/stremio/tv/NativeMobileTitleWatchedMenu.kt'
MOBILE_TITLE_WATCHED_MENU_TEST=ROOT/'src/test/java/org/pss/stremio/tv/NativeMobileTitleWatchedMenuTest.kt'
MOBILE_TITLE_HOST_BINDING=ROOT/'src/main/java/org/pss/stremio/tv/NativeMobileTitleWatchedHostBinding.kt'
MOBILE_TITLE_HOST_BINDING_TEST=ROOT/'src/test/java/org/pss/stremio/tv/NativeMobileTitleWatchedHostBindingTest.kt'
TV_TITLE_HOST_BINDING=ROOT/'src/main/java/org/pss/stremio/tv/NativeTvTitleWatchedHostBinding.kt'
TV_TITLE_HOST_BINDING_TEST=ROOT/'src/test/java/org/pss/stremio/tv/NativeTvTitleWatchedHostBindingTest.kt'
TV_TITLE_WIDGET_CONTROLLER=ROOT/'src/main/java/org/pss/stremio/tv/NativeTvTitleWatchedWidgetController.kt'
TV_TITLE_WIDGET_CONTROLLER_TEST=ROOT/'src/test/java/org/pss/stremio/tv/NativeTvTitleWatchedWidgetControllerTest.kt'
ANDROID_TV_TITLE_WIDGET_PORT=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/AndroidTvTitleWatchedWidgetPort.kt'
MOBILE_TITLE_WIDGET_CONTROLLER=ROOT/'src/main/java/org/pss/stremio/tv/NativeMobileTitleWatchedWidgetController.kt'
MOBILE_TITLE_WIDGET_CONTROLLER_TEST=ROOT/'src/test/java/org/pss/stremio/tv/NativeMobileTitleWatchedWidgetControllerTest.kt'
ANDROID_MOBILE_TITLE_WIDGET_PORT=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/AndroidMobileTitleWatchedWidgetPort.kt'
TITLE_WATCHED_VIEW_PORT_RELAY=ROOT/'src/main/java/org/pss/stremio/tv/NativeTitleWatchedViewPortRelay.kt'
TITLE_WATCHED_VIEW_PORT_RELAY_TEST=ROOT/'src/test/java/org/pss/stremio/tv/NativeTitleWatchedViewPortRelayTest.kt'
ANDROID_TITLE_WATCHED_SCREEN_OWNERS=ROOT/'src/main/java/org/thiajay/stremiotvcompanion/AndroidTitleWatchedScreenOwners.kt'
CANONICAL_WATCHED_ACCOUNT_ADAPTER=ROOT/'src/main/java/org/pss/stremio/tv/SessionBoundCanonicalWatchedAccountAdapter.kt'
CANONICAL_WATCHED_ACCOUNT_ADAPTER_TEST=ROOT/'src/test/java/org/pss/stremio/tv/SessionBoundCanonicalWatchedAccountAdapterTest.kt'
BUILD=ROOT/'build.gradle'
CHECKSUM='2d1ffe7adf40f92631b165f141b07b9e6949a7f2b0aae7685f88f326cf3dcfab'

manifest=ET.parse(MANIFEST).getroot()
fail=[]
permission_names=[p.get(ANDROID+'name') for p in manifest.findall('uses-permission') if p.get('{http://schemas.android.com/tools}node')!='remove']
if permission_names:fail.append('permissions_are_not_allowed:'+repr(permission_names))
app=manifest.find('application')
if app is None:fail.append('missing_application')
else:
    if app.get(ANDROID+'banner') != '@drawable/companion_tv_banner':fail.append('leanback_banner_missing')
    if app.get(ANDROID+'allowBackup') != 'false':fail.append('backup_not_disabled')
    if app.get(ANDROID+'usesCleartextTraffic') != 'false':fail.append('cleartext_not_disabled')
    if app.get(ANDROID+'icon') != '@drawable/companion_mobile_icon':
        fail.append('mobile_launcher_icon_missing')
    features={
        feature.get(ANDROID+'name'): feature.get(ANDROID+'required')
        for feature in manifest.findall('uses-feature')
    }
    if features.get('android.software.leanback') != 'false':
        fail.append('leanback_still_required_for_mobile_lab')
    activities=app.findall('activity')
    by_name={activity.get(ANDROID+'name'): activity for activity in activities}
    expected={'.CompanionTvActivity', '.MobileStoryOrderLabActivity'}
    if set(by_name) != expected:fail.append('unexpected_activity_set:'+repr(set(by_name)))
    for activity in activities:
        names=[a.get(ANDROID+'name') for a in activity.findall('.//action')]
        if activity.get(ANDROID+'exported') != 'true':
            fail.append('launcher_activity_not_explicitly_exported')
        if 'android.intent.action.VIEW' in names:fail.append('external_media_view_exposed')
        if any('android.intent.action.BOOT_COMPLETED' in (name or '') for name in names):fail.append('boot_receiver')
    tv=by_name.get('.CompanionTvActivity')
    mobile=by_name.get('.MobileStoryOrderLabActivity')
    tv_categories=[] if tv is None else [c.get(ANDROID+'name') for c in tv.findall('.//category')]
    mobile_categories=[] if mobile is None else [c.get(ANDROID+'name') for c in mobile.findall('.//category')]
    if tv_categories != ['android.intent.category.LEANBACK_LAUNCHER']:
        fail.append('tv_launcher_category_changed')
    if mobile_categories != ['android.intent.category.LAUNCHER']:
        fail.append('mobile_launcher_category_missing_or_broadened')
    if app.findall('service') or app.findall('receiver') or app.findall('provider'):
        fail.append('unexpected_background_component')
BANNER=ROOT/'src/main/res/drawable/companion_tv_banner.xml'
if not BANNER.is_file():
    fail.append('native_tv_banner_resource_missing')
else:
    try:
        b=ET.parse(BANNER).getroot()
        if b.tag!='vector' and not b.tag.endswith('}vector'):
            fail.append('native_tv_banner_not_vector')
        if b.get(ANDROID+'width')!='320dp' or b.get(ANDROID+'height')!='180dp':
            fail.append('native_tv_banner_wrong_dimensions')
    except (ET.ParseError,OSError):
        fail.append('native_tv_banner_invalid_xml')
if not MOBILE_ICON.is_file():
    fail.append('mobile_launcher_icon_resource_missing')
else:
    try:
        icon=ET.parse(MOBILE_ICON).getroot()
        if icon.tag!='vector' and not icon.tag.endswith('}vector'):
            fail.append('mobile_launcher_icon_not_vector')
        if icon.get(ANDROID+'width')!='108dp' or icon.get(ANDROID+'height')!='108dp':
            fail.append('mobile_launcher_icon_wrong_dimensions')
    except (ET.ParseError,OSError):
        fail.append('mobile_launcher_icon_invalid_xml')
if hashlib.sha256(BRIDGE.read_bytes()).hexdigest()!=CHECKSUM:
    fail.append('tested_bridge_modified')
bridge_text=BRIDGE.read_text()
if ('return order.map { byId.getValue(it) }' not in bridge_text or
    'storyOrderPresentation(s) ?: s.videos.filter { it.season > 0 }' not in bridge_text):
    fail.append('series_watched_story_order_narrative_membership_missing')
if ('val runtimeNow = try { Instant.now() } catch (_: Exception) { return null }' not in bridge_text or
    'if (s.now.isAfter(runtimeNow)) return null' not in bridge_text or
    'host snapshot cannot move the release clock forward' not in BRIDGE_LEGACY_TEST.read_text()):
    fail.append('series_watched_release_clock_authority_missing')
if ('private fun digestLengthPrefixed(fields: Iterable<String?>): String' not in bridge_text or
    'fields.add("watched-plan-v2")' not in bridge_text or
    'fields.add(ep.releasedAt)' not in bridge_text or
    'delimiter collision cannot authorise stale watched action' not in
        BRIDGE_LEGACY_TEST.read_text()):
    fail.append('series_watched_structured_fingerprint_missing')
if ('private fun hasMalformedSurrogate(value: String): Boolean' not in bridge_text or
    '!hasMalformedSurrogate(value)' not in bridge_text or
    'private fun validCanonicalEpisode(ep: CanonicalEpisode): Boolean' not in bridge_text or
    '!hasMalformedSurrogate(ep.releasedAt)' not in bridge_text or
    '!validStableId(s.seriesId)' not in bridge_text or
    's.videos.any { !validCanonicalEpisode(it) }' not in bridge_text or
    'order.any { !validStableId(it) }' not in bridge_text or
    's.storyOrder?.any { !validStableId(it) } == true' not in bridge_text or
    'malformed UTF-16 catalogue identity fails closed' not in
        BRIDGE_LEGACY_TEST.read_text() or
    'malformed UTF-16 Story Order identity fails closed' not in
        BRIDGE_LEGACY_TEST.read_text()):
    fail.append('series_watched_utf16_integrity_missing')
if ('private fun validStableId(value: String): Boolean' not in bridge_text or
    'value.trim() == value' not in bridge_text or
    'value.none { it.code in 0..31 || it.code == 127 }' not in bridge_text or
    'padded series identity fails closed' not in
        BRIDGE_LEGACY_TEST.read_text() or
    'control-character catalogue identity fails closed' not in
        BRIDGE_LEGACY_TEST.read_text() or
    'control-character Story Order identity fails closed' not in
        BRIDGE_LEGACY_TEST.read_text()):
    fail.append('series_watched_stable_id_control_boundary_missing')
if ('object CanonicalWatchedBounds' not in bridge_text or
    'const val MAX_CANONICAL_EPISODES = 10_000' not in bridge_text or
    'const val MAX_STORY_ITEMS = 10_000' not in bridge_text or
    'private const val MAX_STABLE_ID_LENGTH = 240' not in bridge_text or
    'private const val MAX_RELEASED_AT_LENGTH = 64' not in bridge_text or
    's.videos.size > MAX_STORY_ITEMS' not in bridge_text or
    '(ep.releasedAt?.length ?: 0) <= MAX_RELEASED_AT_LENGTH' not in bridge_text or
    'externalCanonicalPortCannotBypassAdapterMetadataBounds' not in
        (ROOT/'src/test/java/org/pss/stremio/tv/NativeTvTitleWatchedMenuTest.kt').read_text()):
    fail.append('series_watched_shared_metadata_bounds_missing')
bridge_current_test=BRIDGE_CURRENT_TEST.read_text()
if ('private fun validSnapshotFingerprint(value: String): Boolean' not in bridge_text or
    'snapshotPlaceholderWidths.none' not in bridge_text or
    '$label account fingerprint cannot create watched plan' not in bridge_current_test):
    fail.append('series_watched_snapshot_authority_missing')
if ('fun prepareStoryContinuation(' not in bridge_text or
    'fun isStoryContinuationCurrent(' not in bridge_text or
    'fun authorizeStoryContinuation(' not in bridge_text or
    'first exact continuation receives final navigation authorization' not in bridge_current_test):
    fail.append('series_story_continuation_authority_missing')
if ('fun seriesMenu(' not in bridge_text or
    'fun mobileSeriesViews(' not in bridge_text or
    'fun mobileSeriesActions(' not in bridge_text or
    'fun reconcileCoreCompletion(' not in bridge_text or
    'mobile series actions expose exact title operations' not in bridge_current_test or
    'Core completion reconciliation is one use' not in bridge_current_test):
    fail.append('series_native_presentations_missing')
java_text=SOURCE.read_text()
synthetic_fixtures=SYNTHETIC_FIXTURES.read_text() if SYNTHETIC_FIXTURES.is_file() else ''
synthetic_fixtures_test=SYNTHETIC_FIXTURES_TEST.read_text() if SYNTHETIC_FIXTURES_TEST.is_file() else ''
synthetic_cue_observer=SYNTHETIC_CUE_OBSERVER.read_text() if SYNTHETIC_CUE_OBSERVER.is_file() else ''
synthetic_cue_observer_test=SYNTHETIC_CUE_OBSERVER_TEST.read_text() if SYNTHETIC_CUE_OBSERVER_TEST.is_file() else ''
synthetic_track_observer=SYNTHETIC_TRACK_OBSERVER.read_text() if SYNTHETIC_TRACK_OBSERVER.is_file() else ''
synthetic_track_observer_test=SYNTHETIC_TRACK_OBSERVER_TEST.read_text() if SYNTHETIC_TRACK_OBSERVER_TEST.is_file() else ''
synthetic_playback_evidence=SYNTHETIC_PLAYBACK_EVIDENCE.read_text() if SYNTHETIC_PLAYBACK_EVIDENCE.is_file() else ''
synthetic_playback_evidence_test=SYNTHETIC_PLAYBACK_EVIDENCE_TEST.read_text() if SYNTHETIC_PLAYBACK_EVIDENCE_TEST.is_file() else ''
synthetic_preference_evidence=SYNTHETIC_PREFERENCE_EVIDENCE.read_text() if SYNTHETIC_PREFERENCE_EVIDENCE.is_file() else ''
synthetic_preference_evidence_test=SYNTHETIC_PREFERENCE_EVIDENCE_TEST.read_text() if SYNTHETIC_PREFERENCE_EVIDENCE_TEST.is_file() else ''
synthetic_render_pipeline=SYNTHETIC_RENDER_PIPELINE.read_text() if SYNTHETIC_RENDER_PIPELINE.is_file() else ''
synthetic_render_pipeline_test=SYNTHETIC_RENDER_PIPELINE_TEST.read_text() if SYNTHETIC_RENDER_PIPELINE_TEST.is_file() else ''
synthetic_window_pixels=SYNTHETIC_WINDOW_PIXELS.read_text() if SYNTHETIC_WINDOW_PIXELS.is_file() else ''
synthetic_window_pixels_test=SYNTHETIC_WINDOW_PIXELS_TEST.read_text() if SYNTHETIC_WINDOW_PIXELS_TEST.is_file() else ''
synthetic_window_pixel_lease=SYNTHETIC_WINDOW_PIXEL_LEASE.read_text() if SYNTHETIC_WINDOW_PIXEL_LEASE.is_file() else ''
synthetic_window_pixel_lease_test=SYNTHETIC_WINDOW_PIXEL_LEASE_TEST.read_text() if SYNTHETIC_WINDOW_PIXEL_LEASE_TEST.is_file() else ''
synthetic_window_pixel_instrumentation=SYNTHETIC_WINDOW_PIXEL_INSTRUMENTATION.read_text() if SYNTHETIC_WINDOW_PIXEL_INSTRUMENTATION.is_file() else ''
title_watched_instrumentation=TITLE_WATCHED_INSTRUMENTATION.read_text() if TITLE_WATCHED_INSTRUMENTATION.is_file() else ''
mobile_title_watched_instrumentation=MOBILE_TITLE_WATCHED_INSTRUMENTATION.read_text() if MOBILE_TITLE_WATCHED_INSTRUMENTATION.is_file() else ''
story_order_instrumentation=STORY_ORDER_INSTRUMENTATION.read_text() if STORY_ORDER_INSTRUMENTATION.is_file() else ''
mobile_story_order_instrumentation=MOBILE_STORY_ORDER_INSTRUMENTATION.read_text() if MOBILE_STORY_ORDER_INSTRUMENTATION.is_file() else ''
search_focus_instrumentation=SEARCH_FOCUS_INSTRUMENTATION.read_text() if SEARCH_FOCUS_INSTRUMENTATION.is_file() else ''
native_subtitle_provenance=NATIVE_SUBTITLE_PROVENANCE.read_text() if NATIVE_SUBTITLE_PROVENANCE.is_file() else ''
native_subtitle_provenance_test=NATIVE_SUBTITLE_PROVENANCE_TEST.read_text() if NATIVE_SUBTITLE_PROVENANCE_TEST.is_file() else ''
native_subtitle_store=NATIVE_SUBTITLE_STORE.read_text() if NATIVE_SUBTITLE_STORE.is_file() else ''
native_subtitle_store_test=NATIVE_SUBTITLE_STORE_TEST.read_text() if NATIVE_SUBTITLE_STORE_TEST.is_file() else ''
native_subtitle_codec=NATIVE_SUBTITLE_CODEC.read_text() if NATIVE_SUBTITLE_CODEC.is_file() else ''
native_subtitle_codec_test=NATIVE_SUBTITLE_CODEC_TEST.read_text() if NATIVE_SUBTITLE_CODEC_TEST.is_file() else ''
android_subtitle_storage=ANDROID_SUBTITLE_STORAGE.read_text() if ANDROID_SUBTITLE_STORAGE.is_file() else ''
android_subtitle_storage_test=ANDROID_SUBTITLE_STORAGE_TEST.read_text() if ANDROID_SUBTITLE_STORAGE_TEST.is_file() else ''
subtitle_digest_source=SUBTITLE_DIGEST_SOURCE.read_text() if SUBTITLE_DIGEST_SOURCE.is_file() else ''
subtitle_digest_source_test=SUBTITLE_DIGEST_SOURCE_TEST.read_text() if SUBTITLE_DIGEST_SOURCE_TEST.is_file() else ''
android_subtitle_store_owner=ANDROID_SUBTITLE_STORE_OWNER.read_text() if ANDROID_SUBTITLE_STORE_OWNER.is_file() else ''
android_subtitle_store_owner_test=ANDROID_SUBTITLE_STORE_OWNER_TEST.read_text() if ANDROID_SUBTITLE_STORE_OWNER_TEST.is_file() else ''
android_subtitle_choice_session=ANDROID_SUBTITLE_CHOICE_SESSION.read_text() if ANDROID_SUBTITLE_CHOICE_SESSION.is_file() else ''
android_subtitle_choice_session_test=ANDROID_SUBTITLE_CHOICE_SESSION_TEST.read_text() if ANDROID_SUBTITLE_CHOICE_SESSION_TEST.is_file() else ''
android_subtitle_choice_transaction=ANDROID_SUBTITLE_CHOICE_TRANSACTION.read_text() if ANDROID_SUBTITLE_CHOICE_TRANSACTION.is_file() else ''
android_subtitle_choice_transaction_test=ANDROID_SUBTITLE_CHOICE_TRANSACTION_TEST.read_text() if ANDROID_SUBTITLE_CHOICE_TRANSACTION_TEST.is_file() else ''
android_subtitle_choice_widget_controller=ANDROID_SUBTITLE_CHOICE_WIDGET_CONTROLLER.read_text() if ANDROID_SUBTITLE_CHOICE_WIDGET_CONTROLLER.is_file() else ''
android_subtitle_choice_widget_controller_test=ANDROID_SUBTITLE_CHOICE_WIDGET_CONTROLLER_TEST.read_text() if ANDROID_SUBTITLE_CHOICE_WIDGET_CONTROLLER_TEST.is_file() else ''
android_subtitle_choice_widget_port=ANDROID_SUBTITLE_CHOICE_WIDGET_PORT.read_text() if ANDROID_SUBTITLE_CHOICE_WIDGET_PORT.is_file() else ''
android_subtitle_choice_screen_owner=ANDROID_SUBTITLE_CHOICE_SCREEN_OWNER.read_text() if ANDROID_SUBTITLE_CHOICE_SCREEN_OWNER.is_file() else ''
android_subtitle_choice_screen_owner_test=ANDROID_SUBTITLE_CHOICE_SCREEN_OWNER_TEST.read_text() if ANDROID_SUBTITLE_CHOICE_SCREEN_OWNER_TEST.is_file() else ''
synthetic_subtitle_host=SYNTHETIC_SUBTITLE_HOST.read_text() if SYNTHETIC_SUBTITLE_HOST.is_file() else ''
synthetic_subtitle_host_test=SYNTHETIC_SUBTITLE_HOST_TEST.read_text() if SYNTHETIC_SUBTITLE_HOST_TEST.is_file() else ''
persistent_synthetic_subtitle_host=PERSISTENT_SYNTHETIC_SUBTITLE_HOST.read_text() if PERSISTENT_SYNTHETIC_SUBTITLE_HOST.is_file() else ''
persistent_synthetic_subtitle_host_test=PERSISTENT_SYNTHETIC_SUBTITLE_HOST_TEST.read_text() if PERSISTENT_SYNTHETIC_SUBTITLE_HOST_TEST.is_file() else ''
persistent_synthetic_subtitle_screen_owner=PERSISTENT_SYNTHETIC_SUBTITLE_SCREEN_OWNER.read_text() if PERSISTENT_SYNTHETIC_SUBTITLE_SCREEN_OWNER.is_file() else ''
persistent_synthetic_subtitle_screen_owner_test=PERSISTENT_SYNTHETIC_SUBTITLE_SCREEN_OWNER_TEST.read_text() if PERSISTENT_SYNTHETIC_SUBTITLE_SCREEN_OWNER_TEST.is_file() else ''
native_subtitle_playback_actuator=NATIVE_SUBTITLE_PLAYBACK_ACTUATOR.read_text() if NATIVE_SUBTITLE_PLAYBACK_ACTUATOR.is_file() else ''
native_subtitle_playback_actuator_test=NATIVE_SUBTITLE_PLAYBACK_ACTUATOR_TEST.read_text() if NATIVE_SUBTITLE_PLAYBACK_ACTUATOR_TEST.is_file() else ''
media3_subtitle_playback_adapter=MEDIA3_SUBTITLE_PLAYBACK_ADAPTER.read_text() if MEDIA3_SUBTITLE_PLAYBACK_ADAPTER.is_file() else ''
media3_subtitle_playback_adapter_test=MEDIA3_SUBTITLE_PLAYBACK_ADAPTER_TEST.read_text() if MEDIA3_SUBTITLE_PLAYBACK_ADAPTER_TEST.is_file() else ''
story=STORY.read_text() if STORY.is_file() else ''
story_test=STORY_TEST.read_text() if STORY_TEST.is_file() else ''
mobile_story=MOBILE_STORY.read_text() if MOBILE_STORY.is_file() else ''
mobile_story_test=MOBILE_STORY_TEST.read_text() if MOBILE_STORY_TEST.is_file() else ''
mobile_story_host=MOBILE_STORY_HOST.read_text() if MOBILE_STORY_HOST.is_file() else ''
mobile_story_host_test=MOBILE_STORY_HOST_TEST.read_text() if MOBILE_STORY_HOST_TEST.is_file() else ''
android_mobile_story_widget_port=ANDROID_MOBILE_STORY_WIDGET_PORT.read_text() if ANDROID_MOBILE_STORY_WIDGET_PORT.is_file() else ''
android_mobile_story_screen_owner=ANDROID_MOBILE_STORY_SCREEN_OWNER.read_text() if ANDROID_MOBILE_STORY_SCREEN_OWNER.is_file() else ''
mobile_story_activity=MOBILE_STORY_ACTIVITY.read_text() if MOBILE_STORY_ACTIVITY.is_file() else ''
synthetic_watched_host=SYNTHETIC_WATCHED_HOST.read_text() if SYNTHETIC_WATCHED_HOST.is_file() else ''
synthetic_watched_host_test=SYNTHETIC_WATCHED_HOST_TEST.read_text() if SYNTHETIC_WATCHED_HOST_TEST.is_file() else ''
if ('class MobileStoryOrderLabActivity : Activity()' not in mobile_story_activity or
    'AndroidMobileStoryOrderScreenOwner.create(' not in mobile_story_activity or
    'createdStory.render(MobileStoryOrderMode.STORY)' not in mobile_story_activity):
    fail.append('mobile_story_launcher_composition_missing')
if ('current.consumeSelection()' not in mobile_story_activity or
    'current.render(MobileStoryOrderMode.STORY)' not in mobile_story_activity):
    fail.append('mobile_story_selection_mailbox_or_rerender_missing')
if (not all(fragment in search_focus_instrumentation for fragment in (
        'KeyCharacterMap.load(KeyCharacterMap.VIRTUAL_KEYBOARD)',
        '.getEvents(BOUNDARY_INPUT.toCharArray())',
        'instrumentation.sendKeySync(event)',
        'SystemClock.sleep(KEY_EVENT_SETTLE_MS)',
        'awaitInputText(BOUNDARY_INPUT, 5_000L)',
        'candidate.text.toString() == expected',
        'input!!.text.toString() == BOUNDARY_INPUT',
    )) or any(fragment in search_focus_instrumentation for fragment in (
        'setText(BOUNDARY_INPUT)',
        'instrumentation.sendStringSync(BOUNDARY_INPUT)',
    ))):
    fail.append('typed_search_real_input_or_bounded_delivery_gate_missing')
if ('AndroidMobileTitleWatchedScreenOwner.create(' not in mobile_story_activity or
    'createdWatched.render(1)' not in mobile_story_activity or
    'current.consumeOutcome()' not in mobile_story_activity):
    fail.append('mobile_title_action_lab_composition_or_mailbox_missing')
if ('ui.removeCallbacks(outcomePump)' not in mobile_story_activity or
    'storyOwner?.close()' not in mobile_story_activity or
    'watchedOwner?.close()' not in mobile_story_activity or
    'subtitleOwner?.close()' not in mobile_story_activity or
    'override fun onDestroy()' not in mobile_story_activity):
    fail.append('mobile_lab_lifecycle_close_missing')
if ('local:mobile-watched:1:1' not in mobile_story_activity or
    'watchedHost.watchedIds().toSet()' not in mobile_story_activity or
    'currentStory.refreshWatchedStableIds(' not in mobile_story_activity or
    'Synthetic local metadata and watched state only.' not in mobile_story_activity or
    'change production watched history' not in mobile_story_activity):
    fail.append('mobile_lab_synthetic_disclosure_missing')
allowed_pss_imports={
    'import org.pss.stremio.tv.NativeMobileTitleWatchedOutcome',
    'import org.pss.stremio.tv.TvWatchedCoordinator',
}
actual_pss_imports={
    line for line in mobile_story_activity.splitlines()
    if line.startswith('import org.pss.stremio.tv.')
}
if actual_pss_imports != allowed_pss_imports:
    fail.append('mobile_lab_unreviewed_pss_surface:'+repr(actual_pss_imports))
if any(token in mobile_story_activity for token in [
    'androidx.media3', 'android.net.', 'java.net.',
    'getIntent(', 'intent.get', 'startActivity(', 'startService(',
    'ContentResolver', 'AccountManager', 'Datastore'
]):
    fail.append('mobile_lab_external_or_player_surface')
if ('Looper.getMainLooper()' not in mobile_story_activity or
    'ui.post(outcomePump)' not in mobile_story_activity or
    'ui.postDelayed(this, OUTCOME_POLL_MS)' not in mobile_story_activity):
    fail.append('mobile_lab_main_thread_mailbox_pump_missing')
if not all(x in mobile_story_activity for x in [
    'PersistentSyntheticSubtitlePreferenceScreenOwner.open(',
    'PersistentSyntheticSubtitlePreferenceHost.Namespace.MOBILE',
    'getSharedPreferences(SYNTHETIC_SUBTITLE_STATE_PREFS, MODE_PRIVATE)',
    'getSharedPreferences(SYNTHETIC_SUBTITLE_RECEIPT_PREFS, MODE_PRIVATE)',
    'val initialSubtitle = createdSubtitle?.initialState()',
    'createdSubtitle.renderInitial()',
    'current.currentPreference()',
    'current.renderSettings()',
    'current.consumeOutcome()'
]):
    fail.append('mobile_subtitle_lab_composition_or_mailbox_missing')
if not all(x in mobile_story_activity for x in [
    'Explicitly Off when no choice is stored.',
    'own app-private preference and provenance receipt',
    'The mobile and TV lab namespaces are independent.',
    'Current enabled state has no matching same-installation receipt and is ',
    'not admitted as consent.',
    'Production Stremio preferences were not read or changed.',
    'unverified rollback; ',
    'the subtitle lab is held closed.'
]):
    fail.append('mobile_subtitle_lab_disclosure_or_hold_missing')
if ('private const val SYNTHETIC_SUBTITLE_RECEIPT_PREFS' not in mobile_story_activity or
    '"synthetic_mobile_subtitle_receipt_v1"' not in mobile_story_activity or
    'private const val SYNTHETIC_SUBTITLE_STATE_PREFS' not in mobile_story_activity or
    '"synthetic_mobile_subtitle_state_v1"' not in mobile_story_activity or
    '"synthetic_tv_subtitle_state_v1"' in mobile_story_activity):
    fail.append('mobile_subtitle_lab_private_namespaces_missing')
if not all(x in java_text for x in [
    'PersistentSyntheticSubtitlePreferenceScreenOwner.open(',
    'PersistentSyntheticSubtitlePreferenceHost.Namespace.TV',
    'getSharedPreferences(SYNTHETIC_TV_SUBTITLE_STATE_PREFS, MODE_PRIVATE)',
    'getSharedPreferences(SYNTHETIC_TV_SUBTITLE_RECEIPT_PREFS, MODE_PRIVATE)',
    'val initialSubtitle = createdSubtitle?.initialState()',
    'createdSubtitle.renderInitial()',
    'current.currentPreference()',
    'current.renderSettings()',
    'pollSubtitleOutcome()',
    'current.consumeOutcome()'
]):
    fail.append('tv_subtitle_lab_composition_or_mailbox_missing')
if not all(x in java_text for x in [
    "this TV lab's app-private state, which starts explicitly Off.",
    "this TV lab's preference and provenance receipt may be stored.",
    'The TV and mobile lab namespaces are independent.',
    'Current enabled TV state has no matching same-installation receipt and is ',
    'not admitted as consent.',
    'Production Stremio preferences were not read or changed.',
    'unverified rollback; ',
    'the TV subtitle lab is held closed.'
]):
    fail.append('tv_subtitle_lab_disclosure_or_hold_missing')
if not all(x in java_text for x in [
    'subtitleOwner?.close()',
    'ui.removeCallbacks(refresh)',
    'override fun onDestroy()'
]):
    fail.append('tv_subtitle_lab_lifecycle_close_missing')
if ('private const val SYNTHETIC_TV_SUBTITLE_RECEIPT_PREFS' not in java_text or
    '"synthetic_tv_subtitle_receipt_v1"' not in java_text or
    'private const val SYNTHETIC_TV_SUBTITLE_STATE_PREFS' not in java_text or
    '"synthetic_tv_subtitle_state_v1"' not in java_text or
    '"synthetic_mobile_subtitle_receipt_v1"' in java_text):
    fail.append('tv_subtitle_lab_private_receipt_namespace_missing')
if not all(x in java_text for x in [
    'Media3SubtitlePlaybackPreferenceAdapter.open(',
    'createdSubtitle.currentPlaybackPreference()',
    'NativeSubtitlePlaybackPreferenceActuator.Trigger.PREFERENCE_CHANGE',
    'NativeSubtitlePlaybackPreferenceActuator.Trigger.INITIAL_LOAD',
    'NativeSubtitlePlaybackPreferenceActuator.Trigger.EPISODE_TRANSITION',
    'NativeSubtitlePlaybackPreferenceActuator.Trigger.RECOVERY',
    'reason == Player.MEDIA_ITEM_TRANSITION_REASON_AUTO',
    'sourceId = if (fixtureLoaded) SYNTHETIC_SOURCE_ID else ""',
    'nextEpisodeRequested = false',
    'subtitlePlayback?.close()',
    'subtitlePlayback = null',
    'private const val SYNTHETIC_SOURCE_ID = "local:synthetic-wav"'
]):
    fail.append('tv_subtitle_media3_lab_binding_missing')
if java_text.find('subtitlePlayback?.close()') > java_text.find('subtitleOwner?.close()'):
    fail.append('tv_subtitle_media3_close_order_weakened')
if not all(x in synthetic_subtitle_host for x in [
    'internal class SyntheticSubtitlePreferenceHost',
    'AndroidSubtitlePreferenceChoiceSession.SnapshotPort',
    'AndroidSubtitlePreferenceChoiceTransaction.ApplicationPort',
    'private var current = snapshot(enabled = false)',
    'expected != current',
    'sessionPreference = beforePreference.copy(enabled = enabled)',
    'transition !== lastIssued',
    'current != transition.after'
]):
    fail.append('synthetic_subtitle_host_exact_transaction_contract_missing')
if any(x in synthetic_subtitle_host for x in [
    'android.content', 'SharedPreferences', 'DataStore', 'AccountManager',
    'java.net.', 'http://', 'https://', 'getAuthKey', 'System.getenv', 'Log.d('
]):
    fail.append('synthetic_subtitle_host_forbidden_surface')
if not all(x in synthetic_subtitle_host for x in [
    'private val ownerThread = Thread.currentThread()',
    'private var closed = false',
    'fun close(): Boolean',
    'lastIssued = null',
    'value.copy(sessionPreference = value.sessionPreference?.copy())'
]):
    fail.append('synthetic_subtitle_host_lifecycle_or_detachment_missing')
if not all(x in synthetic_subtitle_host_test for x in [
    'startsExplicitlyOffWithFixedSyntheticBinding',
    'enabledChoiceChangesOnlyEnabledValue',
    'explicitOffChangesOnlyEnabledValue',
    'staleExpectedSnapshotCannotApply',
    'exactIssuedRollbackRestoresBeforeSnapshot',
    'forgedAndCrossHostTransitionsCannotRollback',
    'newerChoiceRevokesOlderRollbackObject',
    'foreignThreadCannotReadApplyRollbackOrClose',
    'closeRevokesEveryFutureOperation'
]):
    fail.append('synthetic_subtitle_host_regressions_missing')
if not all(x in persistent_synthetic_subtitle_host for x in [
    'internal class PersistentSyntheticSubtitlePreferenceHost private constructor',
    'enum class Namespace(internal val legacyKey: String, internal val key: String)',
    'synthetic.mobile.subtitle.enabled.v1',
    'synthetic.mobile.subtitle.enabled.v2',
    'synthetic.tv.subtitle.enabled.v1',
    'synthetic.tv.subtitle.enabled.v2',
    'AndroidSubtitlePreferenceChoiceSession.SnapshotPort',
    'AndroidSubtitlePreferenceChoiceTransaction.ApplicationPort',
    'private data class MigrationState',
    'if (before.current.present) return !before.legacy.present',
    'if (!before.legacy.present) return true',
    'val committed = writeMigrationState(after)',
    'if (committed && exactReadback == after) return true',
    'if (exactReadback == after) restoreMigrationState(before, after)',
    'writeSlot(editor, namespace.legacyKey, state.legacy)',
    'writeSlot(editor, namespace.key, state.current)',
    'if (host.migrateLegacyState())',
    'val first = readState()',
    'val second = readState()',
    'editor.commit()',
    'if (transition !== issued.transition)',
    'if (current != issued.after)',
    'if (leases[namespace] === token) leases.remove(namespace)'
]):
    fail.append('persistent_synthetic_subtitle_host_exact_contract_missing')
if any(x in persistent_synthetic_subtitle_host for x in [
    'AccountManager', 'java.net.', 'http://', 'https://', 'getAuthKey',
    'System.getenv', 'Log.d(', 'clear()', 'MODE_MULTI_PROCESS'
]):
    fail.append('persistent_synthetic_subtitle_host_forbidden_surface')
if not all(x in persistent_synthetic_subtitle_host_test for x in [
    'absentStateStartsOffOnFirstRunWithoutWriting',
    'enabledChoicePersistsAcrossFreshOwner',
    'explicitOffPersistsAcrossFreshOwner',
    'legacyEnabledMigratesAtomicallyToCurrentKey',
    'legacyExplicitOffMigratesWithoutBecomingFirstRun',
    'currentAndLegacyCollisionFailsClosedWithoutMutation',
    'corruptLegacyTypeFailsClosedWithoutMutation',
    'migrationCommitRefusalPreservesLegacyAndUnrelatedState',
    'postMigrationDriftIsPreservedWithoutAcceptance',
    'mobileAndTvNamespacesRemainIndependent',
    'exactRollbackRestoresAbsentStorageShape',
    'exactRollbackRestoresStoredEnabledValue',
    'staleExpectedSnapshotCannotWrite',
    'forgedAndCrossNamespaceTransitionsCannotRollback',
    'commitRefusalPreservesPriorStateAndUnrelatedKeys',
    'corruptTypeFailsClosedWithoutOverwrite',
    'postCommitDriftIsPreservedAndCannotBeRolledBack',
    'acceptedTransactionPersistsStateAndInstallationReceipt',
    'receiptCommitFailureRestoresExactAbsentState',
    'ownerThreadCloseAndNamespaceLeaseFailClosed'
]):
    fail.append('persistent_synthetic_subtitle_host_regressions_missing')
if not all(x in persistent_synthetic_subtitle_screen_owner for x in [
    'internal class PersistentSyntheticSubtitlePreferenceScreenOwner private constructor',
    'if (statePreferences === receiptPreferences) return null',
    'PersistentSyntheticSubtitlePreferenceHost.open(',
    'val surface = host.presentationSurface()',
    'val preference = host.readPreferenceSnapshot()?.sessionPreference',
    'val stored = screen.loadStoredPreference()',
    'fun currentPlaybackPreference()',
    'val preference = host.readPreferenceSnapshot()',
    '?.sessionPreference ?: return null',
    'val enabled = preference.enabled ?: return null',
    'stored?.get("kind") == "same-installation-setting"',
    'Admission.ENABLED_SAME_INSTALLATION',
    'Admission.ENABLED_UNADMITTED',
    'val screenClosed = screen.close()',
    'val hostClosed = host.close()',
    'private val ownerThread = Thread.currentThread()'
]):
    fail.append('persistent_synthetic_subtitle_screen_owner_contract_missing')
if any(x in persistent_synthetic_subtitle_screen_owner for x in [
    'AccountManager', 'DataStore', 'java.net.', 'http://', 'https://',
    'getAuthKey', 'System.getenv', 'Log.d(', 'catch (_: Throwable)'
]):
    fail.append('persistent_synthetic_subtitle_screen_owner_forbidden_surface')
if not all(x in persistent_synthetic_subtitle_screen_owner_test for x in [
    'identicalStateAndReceiptObjectIsRefusedBeforeLease',
    'explicitOffDoesNotReadOrManufactureReceiptAdmission',
    'enabledStateWithoutExactReceiptRemainsUnadmitted',
    'enabledStateIsAdmittedOnlyThroughScreenReceiptValidator',
    'explicitOffPlaybackPreferenceDoesNotReadReceipt',
    'enabledPlaybackPreferenceRequiresExactStoredReceipt',
    'compositeOwnsRenderOutcomeRerenderAndScreenFirstClose',
    'failedRenderPoisonsBothScreenAndStateLease',
    'constructionFailureAndForeignThreadCannotLeakAuthority'
]):
    fail.append('persistent_synthetic_subtitle_screen_owner_regressions_missing')
if not all(x in persistent_synthetic_subtitle_screen_owner_test for x in [
    'assertNull(open(preferences, preferences, MOBILE, ScreenFixture()))',
    'assertEquals(0, fixture.port!!.loadCalls)',
    'assertEquals(ENABLED_UNADMITTED, owner.initialState()!!.admission)',
    'assertEquals(ENABLED_SAME_INSTALLATION, owner.initialState()!!.admission)',
    'NativeSubtitlePlaybackPreferenceActuator.Preference(false, false)',
    'NativeSubtitlePlaybackPreferenceActuator.Preference(true, true)',
    'NativeSubtitlePlaybackPreferenceActuator.Preference(true, false)',
    'assertTrue(screenClosedWhileStateLeased.get())',
    'assertFalse(foreignClose.get())'
]):
    fail.append('persistent_synthetic_subtitle_screen_owner_adversarial_assertions')
if not all(x in native_subtitle_playback_actuator for x in [
    'internal class NativeSubtitlePlaybackPreferenceActuator(',
    'enum class Trigger',
    'PREFERENCE_CHANGE',
    'EPISODE_TRANSITION',
    'RECOVERY',
    'enum class SelectionOrigin',
    'MANUAL',
    'sameInstallationReceipt',
    'if (origin == SelectionOrigin.MANUAL) return null',
    'preference.enabled && preference.sameInstallationReceipt',
    'Action.APPLY_AUTOMATIC',
    'Action.CLEAR_AUTOMATIC',
    'issued = null',
    'if (lease !== accepted) return false',
    'if (finalPreference != lease.preference || finalSnapshot != lease.snapshot) return false',
    'actionPort.apply(lease.action, lease.trigger, lease.snapshot)',
    'private val ownerThread = Thread.currentThread()'
]):
    fail.append('native_subtitle_playback_actuator_exact_contract_missing')
if any(x in native_subtitle_playback_actuator for x in [
    'import android.', 'androidx.media3', 'ExoPlayer(', 'AccountManager',
    'java.net.', 'http://', 'https://', 'getAuthKey', 'System.getenv',
    'Log.d(', 'catch (_: Throwable)'
]):
    fail.append('native_subtitle_playback_actuator_forbidden_surface')
if not all(x in native_subtitle_playback_actuator_test for x in [
    'explicitOffClearsOnlyAutomaticSelection',
    'explicitOffPreservesManualSelectionAcrossEpisodeTransition',
    'explicitOffWithNoSelectedTrackNeedsNoPlayerMutation',
    'admittedEnabledAppliesAutomaticOnlyWhenNothingIsSelected',
    'admittedEnabledNeverReplacesManualSelection',
    'unadmittedEnabledCannotApplyAutomaticSelection',
    'playerIdentityDriftConsumesLeaseBeforePortCall',
    'preferenceOrReceiptDriftConsumesLeaseBeforePortCall',
    'forgedCrossInstanceAndDuplicateLeasesFailClosed',
    'transitionAndUnsafePlayerStatesCannotPrepare',
    'unstableThrowingAndRejectedPortsFailClosed',
    'foreignThreadCannotPrepareExecuteOrClose'
]):
    fail.append('native_subtitle_playback_actuator_regressions_missing')
if not all(x in media3_subtitle_playback_adapter for x in [
    'internal class Media3SubtitlePlaybackPreferenceAdapter private constructor(',
    'NativeSubtitlePlaybackPreferenceActuator(',
    'NativeSubtitlePlaybackPreferenceActuator.SelectionOrigin.MANUAL',
    'C.TRACK_TYPE_TEXT in parameters.disabledTrackTypes',
    'parameters.overrides.keys.any',
    'it.type == C.TRACK_TYPE_TEXT',
    'player.isCommandAvailable(Player.COMMAND_SET_TRACK_SELECTION_PARAMETERS)',
    '.setTrackTypeDisabled(C.TRACK_TYPE_TEXT, disabled)',
    'if (readState() != expected || expected.manualTextOverride',
    'val first = player.trackSelectionParameters',
    'val second = player.trackSelectionParameters',
    'second.overrides.keys.none { it.type == C.TRACK_TYPE_TEXT }',
    'private val ownerThread = Thread.currentThread()',
    'fun close(): Boolean',
    'fun currentSelectionOrigin()',
    'private fun readStableMediaState()',
    'fun open(',
    'internal fun openForTest('
]):
    fail.append('media3_subtitle_playback_adapter_exact_contract_missing')
if any(x in media3_subtitle_playback_adapter for x in [
    'AccountManager', 'DataStore', 'java.net.', 'http://', 'https://',
    'getAuthKey', 'System.getenv', 'Log.d(', 'catch (_: Throwable)',
    'clearOverrides', 'setOverrideForType', 'setPreferredTextLanguage'
]):
    fail.append('media3_subtitle_playback_adapter_forbidden_surface')
if not all(x in media3_subtitle_playback_adapter_test for x in [
    'explicitOffDisablesOnlyAutomaticTextSelection',
    'admittedEnabledReenablesAutomaticTextSelection',
    'unadmittedEnabledCannotLeaveAutomaticSelectionEnabled',
    'manualOverrideAlwaysBlocksPlayerMutation',
    'unchangedPolicyRequiresNoMedia3Mutation',
    'contextAndMediaDriftFailClosedBeforeMutation',
    'rejectedAndConcurrentMedia3WritesAreNotAccepted',
    'stableSelectionOriginIsExposedWithoutMutation',
    'unstableClosedAndForeignSelectionOriginReadsFailClosed',
    'ownerThreadAndCloseRevokeAdapter'
]):
    fail.append('media3_subtitle_playback_adapter_regressions_missing')
if ('class SyntheticTitleWatchedAccountHost' not in synthetic_watched_host or
    ': CanonicalWatchedAccountHostPort' not in synthetic_watched_host or
    'private val epoch = 1L' not in synthetic_watched_host):
    fail.append('synthetic_watched_host_missing_or_unbounded')
if ('message.keys != setOf("action", "args")' not in synthetic_watched_host or
    'inner.keys != setOf("action", "args")' not in synthetic_watched_host or
    '"MarkAsWatched"' not in synthetic_watched_host or
    '"MarkSeasonAsWatched"' not in synthetic_watched_host):
    fail.append('synthetic_watched_host_exact_dispatch_gate_missing')
if ('TvWatchedCoordinator()' not in synthetic_watched_host or
    '.prepare(snapshot, WatchedScope.Series, markWatched)' not in synthetic_watched_host or
    '.filter { it.season == season && released(it) }' not in synthetic_watched_host):
    fail.append('synthetic_watched_host_core_story_membership_or_season_gate_missing')
if not all(x in synthetic_watched_host for x in [
    '"local:mobile-watched:0:2"',
    '"local:mobile-watched:1:3"',
    '"local:mobile-watched:0:99"',
    '"2035-01-03T00:00:00Z"'
]):
    fail.append('synthetic_watched_host_narrative_future_ancillary_fixture_missing')
if ('snapshot.videos.map { it.copy() }' not in synthetic_watched_host or
    'watchedVideoIds = watched.toList()' not in synthetic_watched_host):
    fail.append('synthetic_watched_host_detached_observation_missing')
if ('expected != currentDispatchExpectation()' not in synthetic_watched_host or
    'CanonicalWatchedDispatchExpectation(' not in synthetic_watched_host or
    synthetic_watched_host.count('@Synchronized') < 3):
    fail.append('synthetic_watched_host_atomic_expectation_missing')
if ('resumeVideoId: String? = "local:mobile-watched:0:99"' not in synthetic_watched_host or
    'resumeTimeOffset = 42_000L' not in synthetic_watched_host or
    'resumeTimeOffset = 0L' not in synthetic_watched_host or
    'fun resumeState(): Pair<String?, Long>' not in synthetic_watched_host):
    fail.append('synthetic_watched_host_core_resume_consequence_missing')
if any(name not in synthetic_watched_host_test for name in [
    'seriesActionUsesReleasedValidatedStoryMembership',
    'seasonActionIsBoundedToRequestedSyntheticSeason',
    'malformedOrStaleDispatchNeverMutatesSyntheticState',
    'sameEpochStaleExpectationCannotApplyASecondMutation',
    'tvHostBindingAppliesOnlyLocalSyntheticSeriesState',
    'observationsAndReadbackListsAreDetached',
    'titleUnwatchedPreservesSyntheticResumeState',
]):
    fail.append('synthetic_watched_host_regressions_missing')
recovery=RECOVERY.read_text() if RECOVERY.is_file() else ''
recovery_test=RECOVERY_TEST.read_text() if RECOVERY_TEST.is_file() else ''
classifier=CLASSIFIER.read_text() if CLASSIFIER.is_file() else ''
classifier_test=CLASSIFIER_TEST.read_text() if CLASSIFIER_TEST.is_file() else ''
media3_intake=MEDIA3_INTAKE.read_text() if MEDIA3_INTAKE.is_file() else ''
media3_intake_test=MEDIA3_INTAKE_TEST.read_text() if MEDIA3_INTAKE_TEST.is_file() else ''
media3_retry_actuator=MEDIA3_RETRY_ACTUATOR.read_text() if MEDIA3_RETRY_ACTUATOR.is_file() else ''
media3_retry_actuator_test=MEDIA3_RETRY_ACTUATOR_TEST.read_text() if MEDIA3_RETRY_ACTUATOR_TEST.is_file() else ''
companion_text_entry=COMPANION_TEXT_ENTRY.read_text() if COMPANION_TEXT_ENTRY.is_file() else ''
companion_acceptance=COMPANION_ACCEPTANCE.read_text() if COMPANION_ACCEPTANCE.is_file() else ''
companion_acceptance_adapter=COMPANION_ACCEPTANCE_ADAPTER.read_text() if COMPANION_ACCEPTANCE_ADAPTER.is_file() else ''
companion_acceptance_session=COMPANION_ACCEPTANCE_SESSION.read_text() if COMPANION_ACCEPTANCE_SESSION.is_file() else ''
actuator=ACTUATOR.read_text() if ACTUATOR.is_file() else ''
actuator_test=ACTUATOR_TEST.read_text() if ACTUATOR_TEST.is_file() else ''
ports=PORTS.read_text()
ports_test=PORTS_TEST.read_text()
episode=EPISODE.read_text()
title_watched_menu=TITLE_WATCHED_MENU.read_text() if TITLE_WATCHED_MENU.is_file() else ''
title_watched_menu_test=TITLE_WATCHED_MENU_TEST.read_text() if TITLE_WATCHED_MENU_TEST.is_file() else ''
mobile_title_watched_menu=MOBILE_TITLE_WATCHED_MENU.read_text() if MOBILE_TITLE_WATCHED_MENU.is_file() else ''
mobile_title_watched_menu_test=MOBILE_TITLE_WATCHED_MENU_TEST.read_text() if MOBILE_TITLE_WATCHED_MENU_TEST.is_file() else ''
mobile_title_host_binding=MOBILE_TITLE_HOST_BINDING.read_text() if MOBILE_TITLE_HOST_BINDING.is_file() else ''
mobile_title_host_binding_test=MOBILE_TITLE_HOST_BINDING_TEST.read_text() if MOBILE_TITLE_HOST_BINDING_TEST.is_file() else ''
tv_title_host_binding=TV_TITLE_HOST_BINDING.read_text() if TV_TITLE_HOST_BINDING.is_file() else ''
tv_title_host_binding_test=TV_TITLE_HOST_BINDING_TEST.read_text() if TV_TITLE_HOST_BINDING_TEST.is_file() else ''
tv_title_widget_controller=TV_TITLE_WIDGET_CONTROLLER.read_text() if TV_TITLE_WIDGET_CONTROLLER.is_file() else ''
tv_title_widget_controller_test=TV_TITLE_WIDGET_CONTROLLER_TEST.read_text() if TV_TITLE_WIDGET_CONTROLLER_TEST.is_file() else ''
android_tv_title_widget_port=ANDROID_TV_TITLE_WIDGET_PORT.read_text() if ANDROID_TV_TITLE_WIDGET_PORT.is_file() else ''
mobile_title_widget_controller=MOBILE_TITLE_WIDGET_CONTROLLER.read_text() if MOBILE_TITLE_WIDGET_CONTROLLER.is_file() else ''
mobile_title_widget_controller_test=MOBILE_TITLE_WIDGET_CONTROLLER_TEST.read_text() if MOBILE_TITLE_WIDGET_CONTROLLER_TEST.is_file() else ''
android_mobile_title_widget_port=ANDROID_MOBILE_TITLE_WIDGET_PORT.read_text() if ANDROID_MOBILE_TITLE_WIDGET_PORT.is_file() else ''
title_watched_view_port_relay=TITLE_WATCHED_VIEW_PORT_RELAY.read_text() if TITLE_WATCHED_VIEW_PORT_RELAY.is_file() else ''
title_watched_view_port_relay_test=TITLE_WATCHED_VIEW_PORT_RELAY_TEST.read_text() if TITLE_WATCHED_VIEW_PORT_RELAY_TEST.is_file() else ''
android_title_watched_screen_owners=ANDROID_TITLE_WATCHED_SCREEN_OWNERS.read_text() if ANDROID_TITLE_WATCHED_SCREEN_OWNERS.is_file() else ''
canonical_watched_account_adapter=CANONICAL_WATCHED_ACCOUNT_ADAPTER.read_text() if CANONICAL_WATCHED_ACCOUNT_ADAPTER.is_file() else ''
canonical_watched_account_adapter_test=CANONICAL_WATCHED_ACCOUNT_ADAPTER_TEST.read_text() if CANONICAL_WATCHED_ACCOUNT_ADAPTER_TEST.is_file() else ''
gradle=BUILD.read_text()
if "applicationId 'org.thiajay.stremiotvcompanion'" not in gradle:fail.append('app_package_changed')
if not re.search(r"EXTERNAL_SOURCE_ENABLED'\s*,\s*'false'",gradle):fail.append('external_source_gate_missing')
if not re.search(r"STREMIO_ACCOUNT_WRITES_ENABLED'\s*,\s*'false'",gradle):fail.append('account_gate_missing')
if 'TvSkipCoordinator' not in java_text or 'NightAudioMedia3Processor' not in java_text or 'ExoPlayer.Builder' not in java_text:
    fail.append('real_media3_bridge_or_pcm_missing')
if 'player.seekTo(ms)' not in java_text or 'fun seekWithinSelectedVideo' not in ports:
    fail.append('same_media_seek_binding_missing')
if (not all(fragment in ports for fragment in (
        'private const val MAX_ISSUED_PLANS = 16',
        'private val ownerThread = Thread.currentThread()',
        'prepared[plan.fingerprint] = plan',
        'val exact = prepared[plan.fingerprint] ?: return false',
        'if (exact !== plan) return false',
        'failClosedPortCall { account.currentSnapshot() }',
        'private fun <T> snapshotList(source: List<T>, maximum: Int)',
        'private fun snapshotAccountState(raw: SeriesAccountSnapshot)',
        'val state = currentSnapshotOrNull() ?: return null',
        'val finalState = currentSnapshotOrNull() ?: return false',
        'coordinator.prepare(finalState, plan.scope, plan.watched)',
        'if (finalPlan != plan) return false',
        'failClosedPortCall { account.dispatch(command.coreAction) } ?: false',
        'fun close(): Boolean',
    )) or ports.find('prepared.remove(plan.fingerprint)') > ports.find('val fresh = currentSnapshotOrNull()') or
    ports.find('val finalState = currentSnapshotOrNull()') > ports.find('account.dispatch(command.coreAction)') or
    not all(name in ports_test for name in (
        'copiedOrForeignTitlePlanCannotDispatch',
        'duplicateTitlePreparationAndFailedRefreshAreConsumed',
        'titleAccountPortFailuresFailClosedAndDispatchAttemptIsOneShot',
        'titleFinalPreDispatchSnapshotDriftFailsClosed',
        'titleFinalPreDispatchSnapshotFailureFailsClosed',
        'titleActuatorOwnerThreadAndCloseRevokeAccess',
        'titleActuatorSnapshotsHostCatalogueExactlyOnce',
        'titleActuatorRejectsDeclaredCatalogueCardinalityMismatch',
    ))):
    fail.append('title_watched_actuator_instance_lifecycle_or_exception_gate_missing')
if 'MarkVideoAsWatched' not in episode or 'canonicalVideoFromReadyMetaDetails' not in episode:
    fail.append('individual_episode_core_action_not_present')
episode_test=(ROOT/'src/test/java/org/pss/stremio/tv/NativeEpisodeWatchedActionTest.kt').read_text()
if ('prepared[plan.fingerprint] = plan' not in episode or
    'val exact = prepared[plan.fingerprint] ?: return false' not in episode or
    'if (exact !== plan) return false' not in episode or
    episode.find('prepared.remove(plan.fingerprint)') > episode.find('val fresh = buildPlan(') or
    'port.currentSnapshot()' not in episode):
    fail.append('episode_account_refresh_or_one_shot_not_enforced')
if ('private const val MAX_ISSUED_PLANS = 16' not in episode or
    'prepared.size + consumed.size >= MAX_ISSUED_PLANS' not in episode or
    not all(name in episode_test for name in (
        'copiedOrForeignActuatorPlanCannotDispatch',
        'duplicatePreparationIsRefused',
        'failedRefreshConsumesExactIssuedPlan',
    ))):
    fail.append('individual_episode_instance_issuance_or_resource_cap_missing')
if not all(fragment in episode for fragment in (
    'val runtimeNow = try { Instant.now() } catch (_: Exception) { return null }',
    'if (state.now.isAfter(runtimeNow)) return null',
)) or 'hostSnapshotCannotAdvanceIndividualEpisodeReleaseClock' not in (ROOT/'src/test/java/org/pss/stremio/tv/NativeEpisodeWatchedActionTest.kt').read_text():
    fail.append('individual_episode_release_clock_authority_missing')
if not all(fragment in episode for fragment in (
    'failClosedPortCall { port.currentSnapshot() }',
    'failClosedPortCall { port.dispatch(command) } ?: false',
    'catch (_: Exception)',
    'catch (_: LinkageError)',
)) or not all(name in episode_test for name in (
    'hostSnapshotAndInitialVideoFailuresFailClosedWithoutEscaping',
    'refreshedAndFinalVideoFailuresFailClosedWithoutDispatch',
    'dispatchFailureFailsClosedAndConsumesThePlan',
)):
    fail.append('individual_episode_host_port_exception_boundary_missing')
if not all(fragment in episode for fragment in (
    'private val ownerThread = Thread.currentThread()',
    'if (!onOwnerThread() || closed || prepared.size + consumed.size >= MAX_ISSUED_PLANS) return null',
    'if (!onOwnerThread() || closed || !request.focusOnConfirmation',
    'fun close(): Boolean',
    'private fun onOwnerThread(): Boolean = Thread.currentThread() === ownerThread',
)) or not all(name in episode_test for name in (
    'crossThreadAccessFailsClosedWithoutConsumingOwnerPlan',
    'closeRevokesPreparedPlanAndAllFutureAccess',
)):
    fail.append('individual_episode_owner_thread_or_lifecycle_gate_missing')
if not all(fragment in episode for fragment in (
    'videoFingerprint',
    'snapshotCoreVideo(videoSource)',
    'snapshotCoreVideo(secondSource)',
    'val finalPlan = buildPlan(plan.stableVideoId, plan.markWatched) ?: return false',
    'if (finalPlan != plan) return false',
    'MAX_CANONICAL_VIDEO_DEPTH',
    'MAX_CANONICAL_VIDEO_NODES',
    'MAX_CANONICAL_VIDEO_COLLECTION_ENTRIES',
    'MAX_CANONICAL_VIDEO_STRING_LENGTH',
    'MAX_CANONICAL_VIDEO_TOTAL_STRING_LENGTH',
    'Cyclic Core Video metadata',
)):
    fail.append('core_video_double_read_or_bounded_snapshot_missing')
if not all(name in episode_test for name in (
    'finalAccountDriftAfterDispatchPayloadReadFailsClosed',
    'finalAccountSnapshotFailureAfterDispatchPayloadReadFailsClosed',
)):
    fail.append('individual_episode_final_account_revalidation_missing')
if not all(fragment in episode for fragment in (
    'is Int -> "i32:$value"',
    'is Long -> "i64:$value"',
    '"f32:${java.lang.Integer.toUnsignedString(value.toRawBits(), 16)}"',
    '"f64:${java.lang.Long.toUnsignedString(value.toRawBits(), 16)}"',
)):
    fail.append('core_video_numeric_type_fingerprint_missing')
if ('class NativeTvTitleWatchedMenu' not in title_watched_menu or
    'class NativeTvTitleWatchedAction internal constructor' not in title_watched_menu):
    fail.append('native_tv_title_watched_menu_missing')
if ('val snapshot = snapshotOrNull() ?: return emptyList()' not in title_watched_menu or
    'coordinatorFor(watched).prepare(snapshot, scope, watched)' not in title_watched_menu):
    fail.append('title_watched_menu_not_built_from_one_fresh_core_snapshot')
if ('val record = issued[action.actionId] ?: return NativeTvTitleWatchedOutcome.REFUSED\n        issued.clear()' not in title_watched_menu or
    'record.action !== action' not in title_watched_menu or
    'account.currentSnapshot()' not in title_watched_menu):
    fail.append('title_watched_menu_issuance_or_fresh_read_missing')
if ('focusedActionId != action.actionId' not in title_watched_menu or
    'remoteKey != "ENTER" && remoteKey != "DPAD_CENTER"' not in title_watched_menu or
    'unwatchAcknowledged = unwatchAcknowledged' not in title_watched_menu):
    fail.append('title_watched_remote_focus_or_unwatch_confirmation_missing')
if ('val finalSnapshot = snapshotOrNull()' not in title_watched_menu or
    'if (finalSnapshot != fresh || finalPlan != record.plan ||' not in title_watched_menu or
    'snapshotList(\n                it.videos,' not in title_watched_menu or
    'snapshotList(order, CanonicalWatchedBounds.MAX_CANONICAL_EPISODES)' not in
        title_watched_menu or
    'finalSnapshotAfterWatchedReadbackDriftFailsBeforeDispatch' not in title_watched_menu_test):
    fail.append('title_watched_final_account_metadata_revalidation_missing')
if ('Thread.currentThread() === ownerThread' not in title_watched_menu or
    'private var closed = false' not in title_watched_menu or
    'const val MAX_PRESENTED_ACTIONS = 4' not in title_watched_menu):
    fail.append('title_watched_thread_lifecycle_or_bound_missing')
if ('interface CanonicalWatchedStatePort : StremioAccountPort' not in title_watched_menu or
    'DISPATCHED_PENDING_READBACK' not in title_watched_menu or
    'private var pendingReadback: PendingReadback? = null' not in title_watched_menu or
    'if (!confirmPendingReadback(snapshot)) return emptyList()' not in title_watched_menu or
    'if (currentPlan != pending.plan) return false' not in title_watched_menu or
    'coordinators[!pending.plan.watched] = TvWatchedCoordinator()' not in title_watched_menu or
    'coordinatorFor(record.plan.watched).confirm(' not in title_watched_menu or
    'if (currentPlan.selectedIds != pending.plan.selectedIds)' in title_watched_menu or
    'snapshotList(\n            state.watchedVideoIds,' not in title_watched_menu or
    'state.watchedVideoIds.size != state.watchedVideoIds.toSet().size' not in title_watched_menu):
    fail.append('title_watched_canonical_post_write_readback_gate_missing')
if ('val canonicalVideoIds = snapshot.videos.map { it.id }.toSet()' not in title_watched_menu or
    'canonicalVideoIds.containsAll(state.watchedVideoIds)' not in title_watched_menu or
    'state.resumeVideoId in canonicalVideoIds' not in title_watched_menu):
    fail.append('title_watched_unknown_canonical_id_gate_missing')
if ('val before: CanonicalWatchedStateReadback' not in title_watched_menu or
    'beforeIds + selectedIds' not in title_watched_menu or
    'beforeIds - selectedIds' not in title_watched_menu or
    'state.resumeVideoId == pending.before.resumeVideoId' not in title_watched_menu or
    'state.resumeTimeOffset == 0L' not in title_watched_menu or
    'state.resumeTimeOffset == pending.before.resumeTimeOffset' not in title_watched_menu):
    fail.append('title_watched_exact_membership_or_core_resume_readback_missing')
if ('private val account: CanonicalWatchedStatePort' not in title_watched_menu or
    'account: CanonicalWatchedStatePort' not in mobile_title_watched_menu or
    'account: CanonicalWatchedStatePort' not in mobile_title_host_binding or
    'account: CanonicalWatchedStatePort' not in tv_title_host_binding or
    any('account: StremioAccountPort' in source for source in [
        title_watched_menu,
        mobile_title_watched_menu,
        mobile_title_host_binding,
        tv_title_host_binding
    ]) or
    '(account as? CanonicalWatchedStatePort)' in title_watched_menu):
    fail.append('android_title_ui_canonical_readback_port_not_mandatory')
if ('NativeTvTitleWatchedMenu(' in java_text or 'NativeTvTitleWatchedAction(' in java_text):
    fail.append('title_watched_menu_wired_to_synthetic_activity')
if ('val record = issued[action.actionId] ?: return NativeTvTitleWatchedOutcome.REFUSED\n        issued.clear()' not in title_watched_menu):
    fail.append('tv_title_watched_activation_does_not_revoke_generation')
if any(name not in title_watched_menu_test for name in [
    'readyCoreSnapshotPresentsFourTitleActionsWithoutWriting',
    'futureEpisodeSuppressesUnsafeSeasonActions',
    'externalCanonicalPortCannotBypassAdapterMetadataBounds',
    'externalCanonicalPortIsBoundedBeforeCollectionCopy',
    'externalCanonicalReadbackIsBoundedBeforeDispatch',
    'focusAndRemoteConfirmationDispatchExactSeriesAction',
    'activatingOneActionRevokesEverySiblingFromThatGeneration',
    'unwatchRequiresAcknowledgementAndPresentationIsOneShot',
    'accountDriftRefusesPresentedAction',
    'finalSnapshotAfterWatchedReadbackDriftFailsBeforeDispatch',
    'staleAndForgedActionsCannotExecute',
    'ownerThreadAndCloseFailClosed',
    'snapshotAndDispatchExceptionsFailClosed',
    'canonicalReadbackRearmsOnlyOppositeWatchedDirection',
    'acceptedDispatchBlocksNewGenerationUntilCanonicalReadbackMatches',
    'pendingReadbackCannotCrossAccountOrLibraryIdentity',
    'mismatchedOrDuplicateCanonicalReadbackNeverReopensGeneration',
    'unknownCanonicalWatchedIdNeverReopensGeneration',
    'throwingCanonicalWatchedCollectionFailsClosedWithoutEscaping',
    'seriesWatchedRequiresExactMembershipAndClearedResumeReadback',
    'seriesUnwatchedPreservesResumeAndRejectsUnselectedMutation'
]):
    fail.append('native_tv_title_watched_menu_regressions_missing')
if ('class NativeMobileTitleWatchedMenu' not in mobile_title_watched_menu or
    'class NativeMobileTitleWatchedAction internal constructor' not in mobile_title_watched_menu):
    fail.append('native_mobile_title_watched_menu_missing')
if ('private val delegate = NativeTvTitleWatchedMenu(coordinator, account)' not in mobile_title_watched_menu or
    'val delegated = delegate.present(seasonNumber)' not in mobile_title_watched_menu):
    fail.append('mobile_title_watched_menu_bypasses_guarded_core_delegate')
if ('const val SEMANTIC_ACTIVATION = "ACTIVATE"' not in mobile_title_watched_menu or
    'semanticEvent != SEMANTIC_ACTIVATION' not in mobile_title_watched_menu or
    'selectedActionId != action.actionId' not in mobile_title_watched_menu):
    fail.append('mobile_semantic_accessibility_activation_gate_missing')
if ('val record = issued[action.actionId] ?: return NativeMobileTitleWatchedOutcome.REFUSED\n        issued.clear()' not in mobile_title_watched_menu or
    mobile_title_watched_menu.find('val record = issued[action.actionId]') > mobile_title_watched_menu.find('delegate.activate(')):
    fail.append('mobile_title_action_not_consumed_before_core_delegate')
if ('Thread.currentThread() === ownerThread' not in mobile_title_watched_menu or
    'private var closed = false' not in mobile_title_watched_menu or
    'return delegate.close()' not in mobile_title_watched_menu):
    fail.append('mobile_title_thread_or_lifecycle_guard_missing')
if ('NativeMobileTitleWatchedMenu(' in java_text or 'NativeMobileTitleWatchedAction(' in java_text):
    fail.append('mobile_title_watched_menu_wired_to_synthetic_activity')
if ('val record = issued[action.actionId] ?: return NativeMobileTitleWatchedOutcome.REFUSED\n        issued.clear()' not in mobile_title_watched_menu):
    fail.append('mobile_title_watched_activation_does_not_revoke_generation')
if any(name not in mobile_title_watched_menu_test for name in [
    'mobilePresentationMirrorsFourGuardedTitleActionsWithoutWriting',
    'semanticAccessibilityActivationDispatchesExactSeriesAction',
    'mobileActivationRevokesEverySiblingFromThatGeneration',
    'rawPointerAndLongPressEventsNeverImplyConsent',
    'mobileUnwatchRequiresAcknowledgementAndConsumesIssuance',
    'futureEpisodeStillSuppressesUnsafeMobileSeasonActions',
    'staleSelectedAndForgedMobileActionsFailClosed',
    'accountDriftAndRejectedDispatchFailClosedOnMobile',
    'mobileOwnerThreadAndCloseRevokeOutstandingActions',
    'mobileAcceptedDispatchCannotReissueBeforeCanonicalReadback'
]):
    fail.append('native_mobile_title_watched_menu_regressions_missing')
if ('class NativeMobileTitleWatchedHostBinding' not in mobile_title_host_binding or
    'interface NativeMobileTitleWatchedViewPort' not in mobile_title_host_binding or
    'class NativeMobileTitleWatchedViewAction internal constructor' not in mobile_title_host_binding):
    fail.append('native_mobile_title_host_binding_missing')
if ('private val menu = NativeMobileTitleWatchedMenu(coordinator, account)' not in mobile_title_host_binding or
    'menu.activate(' not in mobile_title_host_binding):
    fail.append('mobile_host_binding_bypasses_canonical_core_menu')
if ('view.replaceTitleActions(viewActions.toList())' not in mobile_title_host_binding or
    'view.clearTitleActions()' not in mobile_title_host_binding):
    fail.append('mobile_host_render_or_clear_port_missing')
if ('record.viewAction === action' not in mobile_title_host_binding or
    'action.mobileFor(bindingSeal)' not in mobile_title_host_binding or
    'selectedActionId == action.actionId' not in mobile_title_host_binding):
    fail.append('mobile_host_exact_object_or_selection_gate_missing')
if ('issued.remove(action.actionId)' not in mobile_title_host_binding or
    mobile_title_host_binding.find('issued.remove(action.actionId)') > mobile_title_host_binding.find('menu.activate(')):
    fail.append('mobile_host_action_not_consumed_before_core_menu')
if ('revokeRenderedGeneration()' not in mobile_title_host_binding or
    'menu.present(lastSeasonNumber)' not in mobile_title_host_binding):
    fail.append('mobile_host_generation_revocation_missing')
if ('Thread.currentThread() === ownerThread' not in mobile_title_host_binding or
    'private var closed = false' not in mobile_title_host_binding or
    'val menuClosed = menu.close()' not in mobile_title_host_binding or
    'fun isOperational(): Boolean = onOwnerThread() && !closed' not in mobile_title_host_binding):
    fail.append('mobile_host_thread_or_lifecycle_guard_missing')
if ('NativeMobileTitleWatchedHostBinding(' in java_text or
    'NativeMobileTitleWatchedViewAction(' in java_text):
    fail.append('mobile_title_host_binding_wired_to_synthetic_activity')
if any(name not in mobile_title_host_binding_test for name in [
    'hostRenderPublishesFourDisplayModelsWithoutWriting',
    'exactSemanticViewActionDispatchesAndClearsWholeGeneration',
    'rawPointerAndLongPressCallbacksNeverImplyHostConsent',
    'staleOrForgedViewObjectsRevokeCurrentPresentation',
    'unwatchAcknowledgementPassesOnlyThroughExactIssuedViewAction',
    'accountDriftAndRejectedDispatchClearHostPresentation',
    'futureEpisodeFilteringSurvivesRealHostBoundary',
    'rejectedOrThrowingViewPortPermanentlyPoisonsBinding',
    'hostOwnerThreadAndCloseRevokeOutstandingCallbacks',
    'mobileHostCannotRenderAgainWhileAcceptedWriteLacksReadback',
    'mobileHostOperationalStateDistinguishesFatalFailureFromPendingReadback'
]):
    fail.append('native_mobile_title_host_binding_regressions_missing')
if ('class NativeTvTitleWatchedHostBinding' not in tv_title_host_binding or
    'interface NativeTvTitleWatchedViewPort' not in tv_title_host_binding or
    'class NativeTvTitleWatchedViewAction internal constructor' not in tv_title_host_binding):
    fail.append('native_tv_title_host_binding_missing')
if ('private val menu = NativeTvTitleWatchedMenu(coordinator, account)' not in tv_title_host_binding or
    'menu.activate(' not in tv_title_host_binding):
    fail.append('tv_host_binding_bypasses_canonical_core_menu')
if ('view.replaceTitleActions(viewActions.toList())' not in tv_title_host_binding or
    'view.clearTitleActions()' not in tv_title_host_binding):
    fail.append('tv_host_render_or_clear_port_missing')
if ('record.viewAction === action' not in tv_title_host_binding or
    'action.menuFor(bindingSeal)' not in tv_title_host_binding or
    'focusedActionId == action.actionId' not in tv_title_host_binding):
    fail.append('tv_host_exact_object_or_focus_gate_missing')
if ('remoteKey = remoteKey' not in tv_title_host_binding or
    'focusedActionId = focusedActionId' not in tv_title_host_binding):
    fail.append('tv_host_remote_confirmation_not_delegated')
if ('issued.remove(action.actionId)' not in tv_title_host_binding or
    tv_title_host_binding.find('issued.remove(action.actionId)') > tv_title_host_binding.find('menu.activate(')):
    fail.append('tv_host_action_not_consumed_before_core_menu')
if ('revokeRenderedGeneration()' not in tv_title_host_binding or
    'menu.present(lastSeasonNumber)' not in tv_title_host_binding):
    fail.append('tv_host_generation_revocation_missing')
if ('Thread.currentThread() === ownerThread' not in tv_title_host_binding or
    'private var closed = false' not in tv_title_host_binding or
    'val menuClosed = menu.close()' not in tv_title_host_binding or
    'fun isOperational(): Boolean = onOwnerThread() && !closed' not in tv_title_host_binding):
    fail.append('tv_host_thread_or_lifecycle_guard_missing')
if ('val focusable: Boolean = true' not in tv_title_host_binding or
    'val requiresAcknowledgement: Boolean = !watched' not in tv_title_host_binding):
    fail.append('tv_host_focus_or_destructive_metadata_missing')
if ('NativeTvTitleWatchedHostBinding(' in java_text or
    'NativeTvTitleWatchedViewAction(' in java_text):
    fail.append('tv_title_host_binding_wired_to_synthetic_activity')
if any(name not in tv_title_host_binding_test for name in [
    'tvHostRenderPublishesFourFocusableModelsWithoutWriting',
    'enterOnExactFocusedTvActionDispatchesAndClearsGeneration',
    'dpadCenterIsTheOnlyAlternateAcceptedTvConfirmation',
    'focusMismatchAndOtherRemoteKeysFailClosedAndRevoke',
    'staleOrForgedTvViewObjectsRevokeCurrentPresentation',
    'tvUnwatchRequiresAcknowledgementOnExactIssuedAction',
    'tvAccountDriftAndRejectedDispatchClearPresentation',
    'futureEpisodeFilteringSurvivesTvHostBoundary',
    'rejectedOrThrowingTvViewPortPermanentlyPoisonsBinding',
    'clearFailureAfterAppliedTvActionClosesWithoutReplay',
    'tvHostOwnerThreadAndCloseRevokeOutstandingCallbacks',
    'tvHostCannotRenderAgainWhileAcceptedWriteLacksReadback',
    'tvHostOperationalStateDistinguishesFatalFailureFromPendingReadback'
]):
    fail.append('native_tv_title_host_binding_regressions_missing')
if ('class NativeTvTitleWatchedWidgetController' not in tv_title_widget_controller or
    'class NativeTvTitleWatchedWidget internal constructor' not in tv_title_widget_controller or
    'class NativeTvTitleWatchedWidgetIntent internal constructor' not in tv_title_widget_controller or
    'class NativeTvTitleWatchedConfirmation internal constructor' not in tv_title_widget_controller):
    fail.append('native_tv_title_widget_controller_missing')
if ('val boundedActions = snapshotActions(actions) ?: return null' not in tv_title_widget_controller or
    'boundedActions.map { it.actionId }.toSet().size != boundedActions.size' not in tv_title_widget_controller or
    'it.confirmation.isBlank() || !it.focusable' not in tv_title_widget_controller):
    fail.append('tv_widget_generation_validation_missing')
if ('expectedSize > NativeTvTitleWatchedMenu.MAX_PRESENTED_ACTIONS' not in tv_title_widget_controller or
    'if (iterator.hasNext()) return null' not in tv_title_widget_controller or
    'underreportedTvWidgetGenerationStopsBeforeUnboundedIteration' not in tv_title_widget_controller_test):
    fail.append('tv_widget_generation_exact_bound_missing')
if ('record.widget !== widget' not in tv_title_widget_controller or
    'widget.actionFor(controllerSeal)' not in tv_title_widget_controller or
    'focusedActionId != widget.actionId' not in tv_title_widget_controller):
    fail.append('tv_widget_exact_object_or_focus_gate_missing')
if ('if (keyAction != KEY_ACTION_UP) return null' not in tv_title_widget_controller or
    'remoteKey != KEY_ENTER && remoteKey != KEY_DPAD_CENTER' not in tv_title_widget_controller):
    fail.append('tv_widget_remote_keyup_gate_missing')
if ('val record = issued.remove(widget.actionId)' not in tv_title_widget_controller or
    tv_title_widget_controller.find('issued.clear()', tv_title_widget_controller.find('fun consume(')) >
        tv_title_widget_controller.find('widget.actionFor(controllerSeal)')):
    fail.append('tv_widget_generation_not_revoked_before_validation')
if ('Thread.currentThread() === ownerThread' not in tv_title_widget_controller or
    'fun clear(): Boolean' not in tv_title_widget_controller or
    'fun close(): Boolean' not in tv_title_widget_controller):
    fail.append('tv_widget_thread_or_lifecycle_guard_missing')
if ('confirmableIntent !== intent' not in tv_title_widget_controller or
    'pendingConfirmation !== confirmation' not in tv_title_widget_controller or
    '!confirmation.issuedBy(confirmationSeal)' not in tv_title_widget_controller or
    'fun invalidateConfirmation(): Boolean' not in tv_title_widget_controller):
    fail.append('tv_widget_confirmation_exact_lease_missing')
if (tv_title_widget_controller.count('pendingConfirmation = null') != 5 or
    tv_title_widget_controller.count('confirmableIntent = null') != 5 or
    tv_title_widget_controller.count(
        'confirmableIntent = null\n        pendingConfirmation = null'
    ) != 4):
    fail.append('tv_widget_confirmation_lifecycle_revocation_missing')
if ('class AndroidTvTitleWatchedWidgetPort' not in android_tv_title_widget_port or
    ': NativeTvTitleWatchedViewPort' not in android_tv_title_widget_port or
    'private val controller = NativeTvTitleWatchedWidgetController()' not in android_tv_title_widget_port):
    fail.append('actual_android_tv_title_widget_port_missing')
if ('Looper.myLooper() === Looper.getMainLooper()' not in android_tv_title_widget_port or
    '!view.hasFocus()' not in android_tv_title_widget_port or
    'KeyEvent.KEYCODE_ENTER' not in android_tv_title_widget_port or
    'KeyEvent.KEYCODE_DPAD_CENTER' not in android_tv_title_widget_port):
    fail.append('android_tv_widget_main_thread_focus_or_remote_gate_missing')
if ('.setPositiveButton("Confirm")' not in android_tv_title_widget_port or
    '.setNegativeButton("Cancel")' not in android_tv_title_widget_port or
    '.setOnCancelListener { resolve(false) }' not in android_tv_title_widget_port):
    fail.append('android_tv_unwatch_confirmation_or_cancel_gate_missing')
if ('result.intent.action' not in android_tv_title_widget_port or
    'result.intent.focusedActionId' not in android_tv_title_widget_port or
    'result.intent.remoteKey' not in android_tv_title_widget_port):
    fail.append('android_tv_widget_exact_callback_gate_missing')
if ('isClickable = true' not in android_tv_title_widget_port or
    'setOnLongClickListener { true }' not in android_tv_title_widget_port or
    'setOnClickListener' not in android_tv_title_widget_port or
    'activateWidget(' not in android_tv_title_widget_port or
    'NativeTvTitleWatchedWidgetController.KEY_ENTER' not in android_tv_title_widget_port):
    fail.append('android_tv_widget_semantic_activation_gate_missing')
if ('activeConfirmationDialog' not in android_tv_title_widget_port or
    'controller.invalidateConfirmation()' not in android_tv_title_widget_port or
    'controller.beginConfirmation(intent)' not in android_tv_title_widget_port or
    'controller.resolveConfirmation(' not in android_tv_title_widget_port or
    'dialog.dismiss()' not in android_tv_title_widget_port):
    fail.append('android_tv_stale_confirmation_dialog_gate_missing')
if ('AndroidTvTitleWatchedWidgetPort(' in java_text or
    'NativeTvTitleWatchedWidgetController(' in java_text):
    fail.append('android_tv_title_widget_port_wired_to_synthetic_activity')
if any(name not in tv_title_widget_controller_test for name in [
    'widgetControllerBuildsFocusableModelsWithoutActivation',
    'actionUpEnterReturnsExactIntentAndRevokesWidgetGeneration',
    'actionUpDpadCenterReturnsExactIntent',
    'keyDownDoesNotConsumeWidgetGeneration',
    'focusMismatchAndOtherRemoteKeyRevokeWidgetGeneration',
    'staleAndForgedWidgetObjectsCannotActivate',
    'malformedOrNonFocusableWidgetGenerationFailsClosed',
    'widgetOwnerThreadClearAndCloseFailClosed',
    'destructiveConfirmationLeaseReturnsExactIntentOnce',
    'replacementInvalidatesStaleConfirmationWithoutRevokingCurrentLease',
    'forgedAndForeignConfirmationCallbacksPreserveOwnerLease',
    'clearAndCloseRevokePendingConfirmations'
]):
    fail.append('native_tv_title_widget_controller_regressions_missing')
if ('class NativeMobileTitleWatchedWidgetController' not in mobile_title_widget_controller or
    'class NativeMobileTitleWatchedWidget internal constructor' not in mobile_title_widget_controller or
    'class NativeMobileTitleWatchedWidgetIntent internal constructor' not in mobile_title_widget_controller or
    'class NativeMobileTitleWatchedConfirmation internal constructor' not in mobile_title_widget_controller):
    fail.append('native_mobile_title_widget_controller_missing')
if ('val boundedActions = snapshotActions(actions) ?: return null' not in mobile_title_widget_controller or
    'boundedActions.map { it.actionId }.toSet().size != boundedActions.size' not in mobile_title_widget_controller or
    'it.confirmation.isBlank()' not in mobile_title_widget_controller):
    fail.append('mobile_widget_generation_validation_missing')
if ('expectedSize > NativeMobileTitleWatchedMenu.MAX_PRESENTED_ACTIONS' not in mobile_title_widget_controller or
    'if (iterator.hasNext()) return null' not in mobile_title_widget_controller or
    'underreportedMobileWidgetGenerationStopsBeforeUnboundedIteration' not in mobile_title_widget_controller_test):
    fail.append('mobile_widget_generation_exact_bound_missing')
if ('record.widget !== widget' not in mobile_title_widget_controller or
    'widget.actionFor(controllerSeal)' not in mobile_title_widget_controller or
    'selectedActionId != widget.actionId' not in mobile_title_widget_controller):
    fail.append('mobile_widget_exact_object_or_selection_gate_missing')
if ('semanticEvent != NativeMobileTitleWatchedMenu.SEMANTIC_ACTIVATION' not in mobile_title_widget_controller):
    fail.append('mobile_widget_semantic_activation_gate_missing')
if ('val record = issued.remove(widget.actionId)' not in mobile_title_widget_controller or
    mobile_title_widget_controller.find('issued.clear()', mobile_title_widget_controller.find('fun consume(')) >
        mobile_title_widget_controller.find('widget.actionFor(controllerSeal)')):
    fail.append('mobile_widget_generation_not_revoked_before_validation')
if ('Thread.currentThread() === ownerThread' not in mobile_title_widget_controller or
    'fun clear(): Boolean' not in mobile_title_widget_controller or
    'fun close(): Boolean' not in mobile_title_widget_controller):
    fail.append('mobile_widget_thread_or_lifecycle_guard_missing')
if ('confirmableIntent !== intent' not in mobile_title_widget_controller or
    'pendingConfirmation !== confirmation' not in mobile_title_widget_controller or
    '!confirmation.issuedBy(confirmationSeal)' not in mobile_title_widget_controller or
    'fun invalidateConfirmation(): Boolean' not in mobile_title_widget_controller):
    fail.append('mobile_widget_confirmation_exact_lease_missing')
if (mobile_title_widget_controller.count('pendingConfirmation = null') != 5 or
    mobile_title_widget_controller.count('confirmableIntent = null') != 5 or
    mobile_title_widget_controller.count(
        'confirmableIntent = null\n        pendingConfirmation = null'
    ) != 4):
    fail.append('mobile_widget_confirmation_lifecycle_revocation_missing')
if ('class AndroidMobileTitleWatchedWidgetPort' not in android_mobile_title_widget_port or
    ': NativeMobileTitleWatchedViewPort' not in android_mobile_title_widget_port or
    'private val controller = NativeMobileTitleWatchedWidgetController()' not in android_mobile_title_widget_port):
    fail.append('actual_android_mobile_title_widget_port_missing')
if ('Looper.myLooper() === Looper.getMainLooper()' not in android_mobile_title_widget_port or
    'setOnClickListener' not in android_mobile_title_widget_port or
    'setOnLongClickListener { true }' not in android_mobile_title_widget_port):
    fail.append('android_mobile_widget_main_thread_or_semantic_click_gate_missing')
if ('.setPositiveButton("Confirm")' not in android_mobile_title_widget_port or
    '.setNegativeButton("Cancel")' not in android_mobile_title_widget_port or
    '.setOnCancelListener { resolve(false) }' not in android_mobile_title_widget_port):
    fail.append('android_mobile_unwatch_confirmation_or_cancel_gate_missing')
if ('result.intent.action' not in android_mobile_title_widget_port or
    'result.intent.selectedActionId' not in android_mobile_title_widget_port or
    'result.intent.semanticEvent' not in android_mobile_title_widget_port or
    'setOnTouchListener' in android_mobile_title_widget_port):
    fail.append('android_mobile_widget_exact_callback_or_raw_touch_gate_missing')
if ('activeConfirmationDialog' not in android_mobile_title_widget_port or
    'controller.invalidateConfirmation()' not in android_mobile_title_widget_port or
    'controller.beginConfirmation(intent)' not in android_mobile_title_widget_port or
    'controller.resolveConfirmation(' not in android_mobile_title_widget_port or
    'dialog.dismiss()' not in android_mobile_title_widget_port):
    fail.append('android_mobile_stale_confirmation_dialog_gate_missing')
if ('AndroidMobileTitleWatchedWidgetPort(' in java_text or
    'NativeMobileTitleWatchedWidgetController(' in java_text):
    fail.append('android_mobile_title_widget_port_wired_to_synthetic_activity')
if any(name not in mobile_title_widget_controller_test for name in [
    'mobileWidgetControllerBuildsDisplayModelsWithoutActivation',
    'semanticMobileClickReturnsExactIntentAndRevokesGeneration',
    'nonSemanticMobileEventNeverActivatesAndRevokesGeneration',
    'mobileSelectionMismatchRevokesWidgetGeneration',
    'staleAndForgedMobileWidgetObjectsCannotActivate',
    'malformedMobileWidgetGenerationFailsClosed',
    'mobileWidgetPreservesDestructiveAcknowledgementMetadata',
    'mobileWidgetOwnerThreadClearAndCloseFailClosed',
    'destructiveMobileConfirmationLeaseReturnsExactIntentOnce',
    'mobileReplacementInvalidatesStaleConfirmationWithoutRevokingCurrentLease',
    'forgedAndForeignMobileConfirmationCallbacksPreserveOwnerLease',
    'mobileClearAndCloseRevokePendingConfirmations'
]):
    fail.append('native_mobile_title_widget_controller_regressions_missing')
if ('class NativeMobileTitleWatchedViewPortRelay : NativeMobileTitleWatchedViewPort' not in title_watched_view_port_relay or
    'class NativeTvTitleWatchedViewPortRelay : NativeTvTitleWatchedViewPort' not in title_watched_view_port_relay):
    fail.append('mobile_or_tv_title_view_port_relay_missing')
if (title_watched_view_port_relay.count('if (delegate != null || view === this) return poison()') != 2 or
    title_watched_view_port_relay.count('delegate = view') != 2):
    fail.append('title_view_port_relay_one_time_bind_missing')
if (title_watched_view_port_relay.count('Thread.currentThread() === ownerThread') != 2 or
    title_watched_view_port_relay.count('fun close(): Boolean') != 2):
    fail.append('title_view_port_relay_thread_or_close_guard_missing')
if (title_watched_view_port_relay.count('if (!accepted) return poison()') != 4 or
    title_watched_view_port_relay.count('catch (_: Exception)') != 2 or
    title_watched_view_port_relay.count('catch (_: LinkageError)') != 2):
    fail.append('title_view_port_relay_rejection_or_exception_poison_missing')
if ('class AndroidMobileTitleWatchedScreenOwner private constructor' not in android_title_watched_screen_owners or
    'class AndroidTvTitleWatchedScreenOwner private constructor' not in android_title_watched_screen_owners):
    fail.append('actual_android_title_screen_composition_owners_missing')
if (android_title_watched_screen_owners.count('Looper.myLooper() !== Looper.getMainLooper()') != 4 or
    android_title_watched_screen_owners.count('Thread.currentThread() === ownerThread') != 2):
    fail.append('android_title_screen_main_owner_thread_gate_missing')
if ('NativeMobileTitleWatchedHostBinding(coordinator, account, relay)' not in android_title_watched_screen_owners or
    'NativeTvTitleWatchedHostBinding(coordinator, account, relay)' not in android_title_watched_screen_owners or
    'private var ready = relay.bind(port)' not in android_title_watched_screen_owners):
    fail.append('android_title_screen_host_widget_composition_missing')
if ('import org.pss.stremio.tv.CanonicalWatchedStatePort' not in android_title_watched_screen_owners or
    android_title_watched_screen_owners.count('account: CanonicalWatchedStatePort') != 4 or
    'account: StremioAccountPort' in android_title_watched_screen_owners):
    fail.append('android_title_screen_canonical_readback_port_not_mandatory')
if ('class SessionBoundCanonicalWatchedAccountAdapter' not in canonical_watched_account_adapter or
    ': CanonicalWatchedStatePort' not in canonical_watched_account_adapter or
    'interface CanonicalWatchedAccountHostPort' not in canonical_watched_account_adapter):
    fail.append('session_bound_canonical_watched_account_adapter_missing')
if ('val before = host.sessionEpoch()' not in canonical_watched_account_adapter or
    'raw.sessionEpoch != before' not in canonical_watched_account_adapter or
    'val after = host.sessionEpoch()' not in canonical_watched_account_adapter or
    'after != before' not in canonical_watched_account_adapter):
    fail.append('canonical_account_epoch_sandwich_missing')
if ('private fun <T> snapshotList(source: List<T>, maximum: Int)' not in
        canonical_watched_account_adapter or
    'val expectedSize = source.size' not in canonical_watched_account_adapter or
    'if (expectedSize < 0 || expectedSize > maximum) return null' not in
        canonical_watched_account_adapter or
    'if (iterator.hasNext()) return null' not in canonical_watched_account_adapter or
    'snapshotList(raw.watchedVideoIds,' not in canonical_watched_account_adapter or
    'snapshotList(raw.videos, MAX_CANONICAL_EPISODES)' not in
        canonical_watched_account_adapter or
    'snapshotList(it, MAX_CANONICAL_EPISODES)' not in canonical_watched_account_adapter or
    'detachedDispatchCollectionsRejectJvmMutationWithoutCorruptingLease' not in
        canonical_watched_account_adapter_test or
    'detachedHostCollectionsMustRespectBoundsAfterIteration' not in
        canonical_watched_account_adapter_test):
    fail.append('canonical_account_host_collections_not_detached')
if ('val resumeVideoId: String?' not in canonical_watched_account_adapter or
    'val resumeTimeOffset: Long' not in canonical_watched_account_adapter or
    'raw.resumeTimeOffset < 0L' not in canonical_watched_account_adapter or
    'resumeVideoId = raw.resumeVideoId' not in canonical_watched_account_adapter or
    'resumeTimeOffset = raw.resumeTimeOffset' not in canonical_watched_account_adapter or
    'malformedResumeReadbackFailsClosedBeforeDispatch' not in canonical_watched_account_adapter_test):
    fail.append('canonical_account_core_resume_readback_contract_missing')
if ('message.keys != setOf("action", "args")' not in canonical_watched_account_adapter or
    '"MarkAsWatched"' not in canonical_watched_account_adapter or
    '"MarkSeasonAsWatched"' not in canonical_watched_account_adapter or
    'else -> return null' not in canonical_watched_account_adapter):
    fail.append('canonical_account_dispatch_not_narrowly_allowlisted')
adapter_dispatch = canonical_watched_account_adapter[
    canonical_watched_account_adapter.find('override fun dispatch('):
    canonical_watched_account_adapter.find('fun close(): Boolean')
]
if ('latestLease = null' not in adapter_dispatch or
    adapter_dispatch.find('latestLease = null') >
        adapter_dispatch.find('host.dispatchTitleWatched(dispatchExpectation, command)')):
    fail.append('canonical_account_lease_not_consumed_before_dispatch')
if ('data class CanonicalWatchedDispatchExpectation(' not in canonical_watched_account_adapter or
    'val snapshot: SeriesAccountSnapshot' not in canonical_watched_account_adapter or
    'val readback: CanonicalWatchedStateReadback' not in canonical_watched_account_adapter or
    'host.dispatchTitleWatched(dispatchExpectation, command)' not in canonical_watched_account_adapter or
    'atomicHostExpectationRejectsSameEpochCallbackBoundaryDrift' not in
        canonical_watched_account_adapter_test):
    fail.append('canonical_account_atomic_complete_state_dispatch_missing')
if ('Thread.currentThread() === ownerThread' not in canonical_watched_account_adapter or
    'private val lifecycleLock = Any()' not in canonical_watched_account_adapter or
    canonical_watched_account_adapter.count('synchronized(lifecycleLock)') != 4 or
    '@Volatile\n    private var closed = false' not in canonical_watched_account_adapter or
    'fun close(): Boolean = synchronized(lifecycleLock)' not in
        canonical_watched_account_adapter):
    fail.append('canonical_account_owner_thread_or_close_missing')
if ('SessionBoundCanonicalWatchedAccountAdapter(' in java_text or
    'CanonicalWatchedAccountHostPort' in java_text):
    fail.append('canonical_account_adapter_wired_to_synthetic_activity')
if ('latestLease = null\n        val observation = observeOrNull()' not in
        canonical_watched_account_adapter):
    fail.append('canonical_account_failed_refresh_retains_snapshot_lease')
if ('if (observation == null || observation.identity != expected.identity) {' not in
        canonical_watched_account_adapter or
    'latestLease = null\n                return@synchronized null' not in
        canonical_watched_account_adapter):
    fail.append('canonical_account_failed_readback_retains_snapshot_lease')
if ('val expected = latestLease ?: return@synchronized false\n        latestLease = null' not in
        canonical_watched_account_adapter):
    fail.append('canonical_account_dispatch_preconditions_retain_snapshot_lease')
if ('private data class DispatchLease(' not in canonical_watched_account_adapter or
    'latestLease = DispatchLease(observation.identity, observation.readback)' not in
        canonical_watched_account_adapter or
    'observation.readback != expected.readback' not in canonical_watched_account_adapter or
    'canonicalReadbackRefreshRebindsDispatchLeaseToLatestState' not in
        canonical_watched_account_adapter_test or
    'watchedOrResumeDriftAfterReadbackRefusesBeforeHostDispatch' not in
        canonical_watched_account_adapter_test):
    fail.append('canonical_account_watched_resume_dispatch_lease_missing')
if any(name not in canonical_watched_account_adapter_test for name in [
    'detachesSnapshotAndWatchedIdsFromHostCollections',
    'detachedDispatchCollectionsRejectJvmMutationWithoutCorruptingLease',
    'canonicalReadbackRefreshRebindsDispatchLeaseToLatestState',
    'watchedOrResumeDriftAfterReadbackRefusesBeforeHostDispatch',
    'atomicHostExpectationRejectsSameEpochCallbackBoundaryDrift',
    'watchedReadbackRequiresMatchingObservedSnapshot',
    'failedSnapshotRefreshCannotReviveEarlierLease',
    'mismatchedReadbackCannotReviveEarlierLeaseAfterIdentityAba',
    'failedDispatchPreconditionsConsumeLeaseBeforeIdentityAba',
    'dispatchAcceptsOnlyExactTitleWatchedCommands',
    'dispatchConsumesSnapshotLeaseBeforeRejectedHostCall',
    'dispatchBindsHostCallToObservedSessionEpoch',
    'sessionEpochDriftFailsClosed',
    'closedAdapterNeverTouchesHostCallbacks',
    'ownedScreenConstructionExceptionRevokesAdapterWithoutHostAccess',
    'ownedScreenNullRevokesButSuccessfulConstructionTransfersLifecycle',
    'externalScreenConstructionFailuresAreContainedWithoutOwnership',
    'foreignThreadCloseRevokesWithoutHostAccess',
    'foreignCloseWaitsForInFlightOwnerDispatchThenRevokes',
    'screenOwnedLeaseForeignRevokeStopsAccountWithoutHostAccess',
    'externalScreenAccountLeaseNeverOwnsCallerPort',
    'screenOwnedLeaseTerminationRequestIsStickyAndRevokesAccount',
    'externalScreenLeaseTerminationNeverOwnsCallerPort',
    'throwingHostCollectionsAndCallbacksFailClosed'
]):
    fail.append('canonical_account_adapter_regressions_missing')
if (android_title_watched_screen_owners.count('pendingOutcome != null) return false') != 2 or
    android_title_watched_screen_owners.count('val outcome = host.activate(') != 2 or
    android_title_watched_screen_owners.count('pendingOutcome = outcome') != 2):
    fail.append('android_title_screen_one_outcome_mailbox_missing')
if (android_title_watched_screen_owners.count('fun consumeOutcome()') != 2 or
    android_title_watched_screen_owners.count('pendingOutcome = null') < 8 or
    android_title_watched_screen_owners.count(
        'ownedAccountLease.isTerminationRequested() || !host.isOperational()'
    ) != 2 or
    android_title_watched_screen_owners.count('return outcome') != 4):
    fail.append('android_title_screen_outcome_consumption_missing')
if (android_title_watched_screen_owners.count('val hostClosed = host.close()') != 2 or
    android_title_watched_screen_owners.count('val relayClosed = relay.close()') != 2):
    fail.append('android_title_screen_lifecycle_close_missing')
if (android_title_watched_screen_owners.count(
        'val rendered = host.render(seasonNumber)'
    ) != 2 or
    android_title_watched_screen_owners.count(
        'if (!rendered && !host.isOperational()) poison()'
    ) != 2 or
    android_title_watched_screen_owners.count(
        'if (!host.isOperational()) {\n            ownedAccountLease.requestTermination()'
    ) != 2):
    fail.append('android_title_screen_fatal_host_liveness_not_propagated')
if (android_title_watched_screen_owners.count('accountHost: CanonicalWatchedAccountHostPort') != 2 or
    android_title_watched_screen_owners.count(
        'CanonicalWatchedScreenConstructionBoundary.owned(accountHost)'
    ) != 2 or
    android_title_watched_screen_owners.count(
        'CanonicalWatchedScreenConstructionBoundary.external'
    ) != 2):
    fail.append('android_title_screen_owned_account_host_overloads_missing')
if ('internal object CanonicalWatchedScreenConstructionBoundary' not in
        canonical_watched_account_adapter or
    'if (owner == null) account.close()' not in canonical_watched_account_adapter or
    'catch (_: Exception)' not in canonical_watched_account_adapter or
    'catch (_: LinkageError)' not in canonical_watched_account_adapter):
    fail.append('android_title_screen_construction_failure_boundary_missing')
if ('class CanonicalWatchedScreenOwnedAccountLease' not in
        canonical_watched_account_adapter or
    'private val terminationRequested = AtomicBoolean(false)' not in
        canonical_watched_account_adapter or
    'private val revoked = AtomicBoolean(false)' not in
        canonical_watched_account_adapter or
    'terminationRequested.set(true)' not in canonical_watched_account_adapter or
    'fun isTerminationRequested(): Boolean = terminationRequested.get()' not in
        canonical_watched_account_adapter or
    'if (!revoked.compareAndSet(false, true)) return true' not in
        canonical_watched_account_adapter):
    fail.append('android_title_screen_owned_account_termination_lease_missing')
if android_title_watched_screen_owners.count(
        'private val ownedAccount: SessionBoundCanonicalWatchedAccountAdapter?'
    ) != 2:
    fail.append('android_title_screen_owned_adapter_not_retained')
if (android_title_watched_screen_owners.count('if (!ready) {') != 2 or
    android_title_watched_screen_owners.count(
        'private val ownedAccountLease = CanonicalWatchedScreenOwnedAccountLease(ownedAccount)'
    ) != 2 or
    android_title_watched_screen_owners.count(
        'ownedAccountLease.requestTermination()'
    ) != 12 or
    android_title_watched_screen_owners.count(
        'ownedAccountLease.isTerminationRequested()'
    ) != 6):
    fail.append('android_title_screen_owned_adapter_failure_or_close_missing')
if (android_title_watched_screen_owners.count(
        'val accountClosed = ownedAccountLease.requestTermination()'
    ) != 2 or
    android_title_watched_screen_owners.count(
        'return hostClosed && relayClosed && accountClosed'
    ) != 2):
    fail.append('android_title_screen_close_does_not_revoke_owned_adapter')
if android_title_watched_screen_owners.count(
        'if (!onMainOwnerThread()) {\n            ownedAccountLease.requestTermination()'
    ) != 4:
    fail.append('android_title_screen_foreign_teardown_or_callback_not_contained')
if (android_title_watched_screen_owners.count(
        'if (ownedAccountLease.isTerminationRequested()) {\n            poison()'
    ) != 2 or
    android_title_watched_screen_owners.count(
        'ownedAccountLease.isTerminationRequested() || !host.isOperational()'
    ) != 2):
    fail.append('android_title_screen_requested_termination_not_cleaned_on_owner_thread')
if any(name in java_text for name in [
        'AndroidMobileTitleWatchedScreenOwner',
        'NativeMobileTitleWatchedViewPortRelay',
        'NativeTvTitleWatchedViewPortRelay'
    ]):
    fail.append('unreviewed_title_screen_surface_wired_to_tv_activity')
if ('AndroidTvTitleWatchedScreenOwner.create(' not in java_text or
    'createdWatched.render(1)' not in java_text or
    'current.consumeOutcome()' not in java_text):
    fail.append('tv_title_action_lab_composition_or_mailbox_missing')
if ('SyntheticTitleWatchedAccountHost()' not in java_text or
    'watchedHost.watchedIds()' not in java_text or
    'current.render(1)' not in java_text):
    fail.append('tv_title_action_synthetic_readback_or_rerender_missing')
if ('watchedOwner?.close()' not in java_text or
    'watchedOwner = null' not in java_text or
    'ui.removeCallbacks(refresh)' not in java_text):
    fail.append('tv_title_action_lab_lifecycle_close_missing')
if ('local in-memory fixture only' not in java_text or
    'cannot read' not in java_text or
    'change a Stremio account' not in java_text):
    fail.append('tv_title_action_synthetic_disclosure_missing')
if any(name in java_text for name in [
        'SessionBoundCanonicalWatchedAccountAdapter(',
        'NativeTvTitleWatchedHostBinding(',
        'NativeTvTitleWatchedViewPortRelay(',
        'CanonicalWatchedStatePort',
        'CanonicalWatchedAccountHostPort'
    ]):
    fail.append('tv_activity_bypasses_reviewed_screen_owner')
if ('NativeTvTitleWatchedOutcome.APPLIED' not in java_text or
    'DISPATCHED_PENDING_READBACK' not in java_text or
    'NativeTvTitleWatchedOutcome.REFUSED' not in java_text):
    fail.append('tv_title_action_outcome_handling_missing')
if ('tvHostBindingAppliesOnlyLocalSyntheticSeriesState' not in
        synthetic_watched_host_test or
    'binding.activate(selected, selected.actionId, "ENTER")' not in
        synthetic_watched_host_test):
    fail.append('tv_title_action_synthetic_host_composition_regression_missing')
if any(name not in title_watched_view_port_relay_test for name in [
    'mobileRelayRefusesBeforeBindingAndDelegatesAfterBinding',
    'mobileRelayCloseClearsAndPermanentlyRevokes',
    'mobileRelayRejectingPortPermanentlyPoisons',
    'mobileRelayThrowingPortPermanentlyPoisons',
    'tvRelayRefusesBeforeBindingAndDelegatesAfterBinding',
    'tvRelayCloseClearsAndPermanentlyRevokes',
    'tvRelayRejectingPortPermanentlyPoisons',
    'tvRelayThrowingPortPermanentlyPoisons',
    'foreignThreadCannotTakeOverOrCloseEitherRelay'
]):
    fail.append('native_title_view_port_relay_regressions_missing')
if 'SnapshotBoundNativeSeekPort' not in java_text or 'SnapshotBoundNativeSeekPort' not in ports:
    fail.append('atomic_enough_main_looper_seek_guard_missing')
if ('watchedButtons' in java_text or
    'watched (unavailable)' in java_text):
    fail.append('stale_disabled_tv_watched_placeholders_present')
if 'StoryOrderContract.presentation' not in java_text or 'StoryOrderContract.next' not in java_text:
    fail.append('story_order_not_bound_to_focusable_local_ui')
if 'storyOrderToggle = button(' not in java_text or 'isFocusable = true' not in java_text:
    fail.append('story_order_tv_focus_path_missing')
if 'canonical.any { it.season > 0 && it.id !in seen }' not in story:
    fail.append('story_order_regular_episode_completeness_guard_missing')
if 'NextStoryDecision.UseExistingContinuation' not in story or 'byId[id]' not in story:
    fail.append('story_order_stable_identity_or_fail_closed_continuation_missing')
if 'assertSame(narrativeSpecial' not in story_test or 'missingRegularEpisodeFailsClosed' not in story_test:
    fail.append('story_order_identity_regression_missing')
if ('private fun validStableId(value: String): Boolean' not in story or
    'value.trim() == value' not in story or
    'value.none { it.code in 0..0x1f || it.code == 0x7f }' not in story or
    'paddedAndControlCharacterIdsFailClosedAcrossPresentationAndContinuation' not in story_test or
    'NoStoryOverrideReason.INVALID_HINT' not in story_test):
    fail.append('story_order_stable_id_control_boundary_missing')
if (('private fun <T> snapshotList(value: List<T>, maximum: Int)' not in story) or
    ('repeat(expectedSize)' not in story) or
    ('if (iterator.hasNext()) return null' not in story) or
    ('Collections.unmodifiableList(detached)' not in story) or
    ('INPUT_SNAPSHOT_FAILED' not in story) or
    ('snapshotHints(hints) ?: return canonicalSnapshot' not in story) or
    ('assertEquals(canonical, fallback)' not in story_test) or
    ('fallback !== canonical' not in story_test)):
    fail.append('story_order_host_collection_snapshot_guard_missing')
if any(name not in story_test for name in [
    'callerMutationCannotChangeDetachedStoryPresentation',
    'changingCardinalityFailsClosedWithoutEscaping',
    'throwingCanonicalCollectionFailsClosedWithoutEscaping'
]):
    fail.append('story_order_host_collection_snapshot_regressions_missing')
if any(token not in mobile_story for token in [
    'class MobileStoryOrderController',
    'StoryOrderContract.resolve(canonicalSnapshot, hints)',
    'snapshotWatchedIds(watchedStableIds, canonicalSnapshot)',
    'watched = watchedSnapshot!!.contains(episode.id)',
    'record.row !== row',
    'semanticEvent != SEMANTIC_SELECTION',
    'activeEpisodes.indexOfFirst { it.id == currentVideoId }'
]):
    fail.append('android_mobile_story_order_controller_missing')
if any(token not in mobile_story for token in [
    'fun refreshWatchedStableIds(source: Set<String>): Boolean',
    'val refreshed = snapshotWatchedIds(source, canonicalSnapshot) ?: return poison()',
    'watchedSnapshot = refreshed',
    'watchedSnapshot = null'
]):
    fail.append('android_mobile_story_order_watched_refresh_guard_missing')
if any(name not in mobile_story_test for name in [
    'mobileStoryModePresentsNarrativeSpecialWithStableIdentity',
    'malformedHintsFallBackToCanonicalAndDisableStoryNext',
    'semanticSelectionRequiresExactIssuedRowAndStableId',
    'rawPointerAndForgedRowsNeverAuthorizeSelection',
    'watchedMarkersStayBoundToStableIdsAcrossPresentationOrder',
    'mobileNextUsesPresentedStableIdentityAndSurvivesCallerMutation',
    'watchedRefreshRevokesRowsAndRebindsMarkersByStableId',
    'ownerThreadAndCloseFailClosed'
]):
    fail.append('android_mobile_story_order_regressions_missing')
if any(token not in mobile_story_host for token in [
    'class MobileStoryOrderViewAction internal constructor',
    'interface MobileStoryOrderViewPort',
    'class MobileStoryOrderHostBinding',
    'const val MAX_PRESENTED_ROWS = 500',
    'record.action === action',
    'action.rowFor(bindingSeal)',
    'semanticEvent == MobileStoryOrderController.SEMANTIC_SELECTION',
    'watched = row.watched',
    'view.replaceStoryRows(mode, actions.toList())',
    'view.clearStoryRows()'
]):
    fail.append('android_mobile_story_order_host_binding_missing')
if any(token not in mobile_story_host for token in [
    'fun refreshWatchedStableIds(',
    'issued.clear()',
    'controller.refreshWatchedStableIds(watchedStableIds)',
    'return render(mode)'
]):
    fail.append('android_mobile_story_order_host_refresh_binding_missing')
if any(name not in mobile_story_host_test for name in [
    'hostRendersStoryRowsWithoutSelecting',
    'hostPreservesWatchedMarkersByStableIdAcrossViewReplacement',
    'exactSemanticActionReturnsOriginalCanonicalAndRevokesGeneration',
    'canonicalModeAndMalformedHintsPreserveOrdinaryRows',
    'rawStaleAndForgedActionsFailClosed',
    'viewReplacementAndClearFailuresPoisonHost',
    'hostNextUsesPresentedStoryIdentityOnly',
    'watchedRefreshClearsOldRowsAndRendersOneExactReplacement',
    'oversizedMobilePresentationFailsClosedBeforeView',
    'hostOwnerThreadAndCloseRevokeOutstandingActions'
]):
    fail.append('android_mobile_story_order_host_regressions_missing')
if any(token not in android_mobile_story_widget_port for token in [
    'class AndroidMobileStoryOrderWidgetPort',
    'Looper.myLooper() === Looper.getMainLooper()',
    'createModeButton(mode)',
    '"Show season order"',
    '"Show story order"',
    '"  • Watched"',
    'setOnLongClickListener { true }',
    'MobileStoryOrderController.SEMANTIC_SELECTION',
    'container.addView(view)'
]):
    fail.append('android_mobile_story_order_widget_port_missing')
if ('setOnTouchListener' in android_mobile_story_widget_port or
    'MotionEvent' in android_mobile_story_widget_port):
    fail.append('android_mobile_story_order_raw_touch_admission')
if any(token not in android_mobile_story_screen_owner for token in [
    'class AndroidMobileStoryOrderScreenOwner private constructor',
    'Looper.myLooper() !== Looper.getMainLooper()',
    'private var pendingSelection: CanonicalEpisode? = null',
    'watchedStableIds: Set<String>',
    'private val host = MobileStoryOrderHostBinding(',
    'fun consumeSelection(): CanonicalEpisode?',
    'pendingSelection != null',
    'return host.next(currentVideoId)',
    'fun refreshWatchedStableIds(',
    'host.refreshWatchedStableIds(watchedStableIds, mode)'
]):
    fail.append('android_mobile_story_order_screen_owner_missing')
if any(name in java_text for name in [
    'MobileStoryOrderHostBinding',
    'AndroidMobileStoryOrderWidgetPort',
    'AndroidMobileStoryOrderScreenOwner'
]):
    fail.append('android_mobile_story_order_wired_to_synthetic_activity')
if any(token in android_mobile_story_screen_owner+android_mobile_story_widget_port for token in [
    'ExoPlayer',
    'StremioAccountPort',
    'http://',
    'https://',
    'getAuthKey',
    'System.getenv'
]):
    fail.append('android_mobile_story_order_ui_crosses_player_account_or_network_boundary')
if 'private val TERMINAL' not in recovery or 'private val RETRYABLE' not in recovery:
    fail.append('classification_first_authority_sets_missing')
if 'playback_health:delegate_to_bounded_playback_recovery' not in recovery:
    fail.append('exact_playback_delegation_missing')
if 'observation?.attemptedRecoveries == null' not in recovery or 'recoveryContextId != value.currentContextId' not in recovery:
    fail.append('bounded_context_ledger_gate_missing')
if (('stop_unbound_shared_recovery_budget' not in recovery) or
    ('stop_shared_recovery_budget_exhausted' not in recovery) or
    ('retryableSourceClassificationRequiresEmptyBoundSharedLedger' not in recovery_test)):
    fail.append('classifier_retry_shared_recovery_budget_gate_missing')
if (('private fun snapshotAttemptHistory(value: List<String>?)' not in recovery) or
    ('val history = snapshotAttemptHistory(value.attemptedRecoveries) ?: return null' not in recovery) or
    ('repeat(expectedSize) { index ->' not in recovery) or
    ('recoveryHistoryIsSnapshottedOnceAndFailuresFailClosed' not in recovery_test)):
    fail.append('native_recovery_history_single_snapshot_missing')
if 'terminalClassificationsCannotBeBypassedByPlayerCapabilities' not in recovery_test:
    fail.append('terminal_composition_regression_missing')
if 'dolbyVisionProfileSevenRecoveryIsOrderedAndNeverLoops' not in recovery_test:
    fail.append('dolby_vision_recovery_order_regression_missing')
if 'data class SanitisedStreamFailureFacts' not in classifier or 'object NativeStreamFailureClassifier' not in classifier:
    fail.append('native_sanitised_stream_classifier_missing')
if 'contractVersion = 1' not in classifier or 'rawLogExportAllowed = false' not in classifier:
    fail.append('native_classifier_preservation_envelope_missing')
if classifier.find('episodeAdvanced && !value.userRequestedNextEpisode') > classifier.find('if (value.playbackHealthEligible)'):
    fail.append('native_classifier_terminal_order_weakened')
if 'delegate_to_bounded_playback_recovery' not in classifier or 'sameEpisodeRetryCount' not in classifier:
    fail.append('native_classifier_delegation_or_retry_budget_missing')
if any(name not in classifier_test for name in ['invalidSanitisedFactsFailClosed','terminalEpisodeResourceContainerAndDecoderStopsWinBeforeDelegation','providerSourceAndTransportOwnExactlyOneSameEpisodeRetry','exactPlaybackDelegationOccursOnlyAfterClassificationClears']):
    fail.append('native_classifier_contract_regressions_missing')
if 'classifierOutputComposesWithNativeBudgetWithoutParallelRetry' not in classifier_test or 'NativePlaybackRecoveryPolicy.plan' not in classifier_test:
    fail.append('native_classifier_policy_composition_regression_missing')
if 'object NativeMedia3FailureIntake' not in media3_intake or 'errorCode: Int' not in media3_intake:
    fail.append('media3_numeric_failure_intake_missing')
if 'httpStatus = null' not in media3_intake or 'playbackHealthEligible = false' not in media3_intake:
    fail.append('media3_intake_invents_http_or_playback_recovery')
if 'error.message' in java_text+media3_intake or 'error.cause' in java_text+media3_intake or 'error: PlaybackException' in media3_intake:
    fail.append('media3_raw_exception_boundary_exposed')
if 'NativeMedia3FailureIntake.classify(error.errorCode)' not in java_text:
    fail.append('media3_player_error_not_bound_to_sanitised_intake')
if any(name not in media3_intake_test for name in ['networkSignalsMapToOneBoundedTransportRetry','genericHttpErrorNeverInventsResponseStatusOrCredentialFailure','parserSignalsStopWithoutInventingMatroskaEvidence','decoderAudioAndDrmSignalsRemainTerminal','unrequestedEpisodeAdvanceWinsBeforeRetryableTransport']):
    fail.append('media3_failure_intake_regressions_missing')
if 'class NativeMedia3RetryActuator' not in media3_retry_actuator or 'interface NativeMedia3RetryPort' not in media3_retry_actuator:
    fail.append('media3_retry_actuator_boundary_missing')
if ('NativeMedia3FailureIntake.sanitise(' not in media3_retry_actuator or
    'observation = PlaybackHealthObservation(' not in media3_retry_actuator or
    'attemptedRecoveries = sharedHistory' not in media3_retry_actuator):
    fail.append('media3_retry_not_composed_through_current_classifier_policy')
snapshot_class=media3_retry_actuator[
    media3_retry_actuator.find('data class NativeMedia3RetrySnapshot'):
    media3_retry_actuator.find('interface NativeMedia3RetryPort')
]
if 'sameEpisodeRetryCount' in snapshot_class:
    fail.append('media3_retry_snapshot_exposes_caller_controlled_attempt_count')
if ('class NativeEpisodeRecoveryBudget private constructor' not in media3_retry_actuator or
    media3_retry_actuator.count('private val budget: NativeEpisodeRecoveryBudget') < 1):
    fail.append('media3_episode_scoped_recovery_budget_missing')
if ('playbackRecoveries.isNotEmpty()' not in media3_retry_actuator or
    media3_retry_actuator.count('classifierRetryReserved') < 5):
    fail.append('classifier_and_playback_budget_not_mutually_exclusive')
if ('internal fun attemptCount(value: NativeMedia3RetrySnapshot): Int?' not in media3_retry_actuator or
    'val sameEpisodeRetryCount = budget.attemptCount(lease) ?: return null' not in media3_retry_actuator or
    'sameEpisodeRetryCount = sameEpisodeRetryCount' not in media3_retry_actuator):
    fail.append('media3_retry_attempt_count_not_owned_by_shared_budget')
if ('if (!budget.reserve(lease)) return null' not in media3_retry_actuator or
    '!budget.contains(prepared.lease)' not in media3_retry_actuator):
    fail.append('media3_retry_not_bound_to_shared_episode_budget')
if ('issuedEpisodeBudgets' in media3_retry_actuator or
    'MAX_EPISODE_BUDGETS' in media3_retry_actuator):
    fail.append('media3_retry_actuator_local_budget_reintroduced')
budget_class=media3_retry_actuator[
    media3_retry_actuator.find('class NativeEpisodeRecoveryBudget'):
    media3_retry_actuator.find('/**\n * Binds the numeric-only Media3 intake')
]
if ('ownerThread = Thread.currentThread()' not in budget_class or
    'Thread.currentThread() === ownerThread' not in budget_class or
    'fun close(): Boolean' not in budget_class or
    'fun reset' in budget_class):
    fail.append('media3_retry_budget_thread_lifecycle_or_reset_guard_missing')
actuator_close=media3_retry_actuator[
    media3_retry_actuator.find('fun close(): Boolean', media3_retry_actuator.find('class NativeMedia3RetryActuator')):
    media3_retry_actuator.find('private fun trustedTransportRetryPlan')
]
if 'budget.close()' in actuator_close:
    fail.append('media3_actuator_close_resets_episode_budget')
if (media3_retry_actuator.count('catch (_: Exception)') < 2 or
    media3_retry_actuator.count('catch (_: LinkageError)') < 2):
    fail.append('media3_retry_port_exception_boundary_missing')
if media3_retry_actuator.find('consumedTokens.add(prepared.token)') > media3_retry_actuator.find(
    'val current = snapshotOrNull() ?: return NativeMedia3RetryOutcome.REFUSED'
):
    fail.append('media3_retry_stale_lease_not_consumed_before_final_snapshot')
if any(name not in media3_retry_actuator_test for name in [
    'firstTransportFailureExecutesOnceAndReservesEpisodeBudget',
    'repeatedPreparationCannotMintAnotherAttemptBeforeOrAfterExecution',
    'rejectedPortExecutionStillConsumesSameEpisodeBudget',
    'finalSnapshotDriftRefusesAndBudgetStaysReserved',
    'episodeBudgetCannotResetThroughGenerationOrSourceChange',
    'terminalAndUnknownMedia3CodesNeverPrepare',
    'episodeAdvanceAndInvalidStateFailClosed',
    'preparedLeaseCannotCrossActuatorInstance',
    'ownerThreadAndCloseRevokeOutstandingLeaseAndFutureUse',
    'snapshotAndExecutionExceptionsFailClosedWithOneShotConsumption',
    'sharedBudgetSurvivesActuatorCloseAndReplacement',
    'retrySnapshotExposesNoCallerControlledAttemptCounter',
    'classifierAndPlaybackRecoveryShareOneExclusiveEpisodeBudget',
    'budgetIdentityThreadAndLifecycleFailClosed'
]):
    fail.append('media3_retry_actuator_regressions_missing')
if 'NativeMedia3RetryActuator(' in java_text:
    fail.append('media3_retry_actuator_wired_without_live_host_review')
if 'class ClassifiedStreamFailure internal constructor' not in recovery or 'private val provenanceSeal: Any' not in recovery or 'data class ClassifiedStreamFailure' in recovery:
    fail.append('classifier_result_not_opaque_or_copy_safe')
if 'NativeStreamFailureClassifier.isAuthentic(value)' not in recovery or 'value.wasIssuedBy(CLASSIFIER_SEAL)' not in classifier:
    fail.append('classifier_authenticity_not_enforced')
if 'facts: SanitisedStreamFailureFacts?' not in recovery or 'val classification = NativeStreamFailureClassifier.classify(facts)' not in recovery:
    fail.append('policy_does_not_reclassify_current_facts')
if 'facts: SanitisedStreamFailureFacts?' not in actuator or 'NativePlaybackRecoveryPolicy.plan(facts, observation)' not in actuator or 'classification: ClassifiedStreamFailure?' in actuator:
    fail.append('actuator_accepts_preclassified_decision')
if any(name not in classifier_test+recovery_test+actuator_test for name in ['classifierAuthenticityCannotBeRecreatedFromMatchingFields','policyExposesNoPreclassifiedDecisionParameter','actuatorExposesNoPreclassifiedDecisionParameter']):
    fail.append('classifier_bypass_regressions_missing')
if 'class NativePlaybackRecoveryActuator' not in actuator or 'interface NativePlaybackRecoveryPort' not in actuator:
    fail.append('native_recovery_actuator_boundary_missing')
if 'val current = snapshotOrNull() ?: return NativeRecoveryExecutionOutcome.REFUSED' not in actuator or 'current != prepared.lease' not in actuator:
    fail.append('final_native_recovery_state_lease_missing')
if actuator.find('consumed.add(prepared.token)') > actuator.find('executeOrFalse(prepared.plan.action)'):
    fail.append('native_recovery_lease_not_consumed_before_port_call')
if actuator.find('consumed.add(prepared.token)') > actuator.find(
    'val current = snapshotOrNull() ?: return NativeRecoveryExecutionOutcome.REFUSED'
):
    fail.append('native_recovery_stale_lease_not_consumed_before_final_snapshot')
if 'watchedStateFingerprint' not in actuator or 'resumeStateFingerprint' not in actuator:
    fail.append('account_state_fingerprint_lease_missing')
if 'issued.add(token)' not in actuator or 'prepared.token !in issued' not in actuator:
    fail.append('actuator_instance_bound_issuance_missing')
if 'preparedLeaseCannotCrossActuatorInstanceOrBeReissued' not in actuator_test:
    fail.append('actuator_cross_instance_replay_regression_missing')
if ('ownerThread = Thread.currentThread()' not in actuator or
    'Thread.currentThread() === ownerThread' not in actuator or
    'Thread.currentThread().id' in actuator):
    fail.append('actuator_player_thread_ownership_missing')
if 'preparationAndExecutionStayOnConstructionThread' not in actuator_test:
    fail.append('actuator_cross_thread_regression_missing')
if 'supportedRecoveryActions' not in actuator or 'plan.action !in lease.supportedRecoveryActions' not in actuator:
    fail.append('actuator_native_capability_binding_missing')
if 'supportedRecoveryActions.sorted().joinToString(",")' not in actuator:
    fail.append('actuator_capability_set_not_bound_to_lease_token')
if (('snapshotRecoveryActions(value.supportedRecoveryActions)' not in actuator) or
    ('Collections.unmodifiableSet(snapshot)' not in actuator) or
    ('recoveryCapabilitiesAreSnapshottedOnceAndFailuresFailClosed' not in actuator_test)):
    fail.append('actuator_capability_set_single_immutable_snapshot_missing')
if any(name not in actuator_test for name in ['unadvertisedNativeCapabilityCannotPrepare','capabilityChangeBeforeExecutionRefuses','malformedCapabilitySetFailsClosed']):
    fail.append('actuator_capability_regressions_missing')
if 'private var closed = false' not in actuator or 'fun close(): Boolean' not in actuator or 'issued.clear()' not in actuator or 'consumed.clear()' not in actuator:
    fail.append('actuator_lifecycle_revocation_missing')
if any(name not in actuator_test for name in ['ownerThreadCloseRevokesOutstandingLeaseAndFutureUse','foreignThreadCannotCloseOrRevokeOwnerLease']):
    fail.append('actuator_lifecycle_regressions_missing')
if 'const val MAX_ISSUED_LEASES = 16' not in actuator or 'issued.size >= MAX_ISSUED_LEASES' not in actuator:
    fail.append('actuator_issued_lease_resource_cap_missing')
if 'sharedEpisodeBudgetSurvivesActuatorReplacementAndRejectsLedgerReset' not in actuator_test:
    fail.append('actuator_shared_budget_replay_regression_missing')
if ('private fun snapshotOrNull()' not in actuator or 'private fun executeOrFalse(action: String)' not in actuator or
        actuator.count('catch (_: Exception)') < 2 or actuator.count('catch (_: LinkageError)') < 2):
    fail.append('actuator_port_exception_boundary_missing')
if actuator.find('consumed.add(prepared.token)') > actuator.find('executeOrFalse(prepared.plan.action)'):
    fail.append('actuator_exception_path_not_consumed_before_call')
if any(name not in actuator_test for name in ['throwingSnapshotDuringPreparationFailsClosed','throwingFinalSnapshotRefusesWithoutExecution','throwingPortExecutionConsumesLeaseAndFailsClosed']):
    fail.append('actuator_port_exception_regressions_missing')
if 'exactPlaybackPlanExecutesOnlyOnce' not in actuator_test or 'rejectedPortExecutionStillConsumesLease' not in actuator_test:
    fail.append('native_recovery_one_shot_regressions_missing')
if 'finalLeaseRejectsVideoSourceOrGenerationDrift' not in actuator_test or 'finalLeaseRejectsWatchedOrResumeFingerprintDrift' not in actuator_test:
    fail.append('native_recovery_final_state_drift_regressions_missing')
if 'terminalAndClassifierPlansNeverPrepare' not in actuator_test:
    fail.append('classifier_exclusive_actuator_regression_missing')
if ('private val budget: NativeEpisodeRecoveryBudget' not in actuator or
    'val authoritativeHistory = budget.playbackHistory(lease) ?: return null' not in actuator or
    '!budget.reservePlayback(lease, plan.action, observation.attemptedRecoveries)' not in actuator or
    '!budget.containsPlayback(prepared.lease, prepared.plan.action)' not in actuator):
    fail.append('playback_actuator_not_bound_to_shared_episode_budget')
if any(name not in actuator_test for name in [
    'sharedEpisodeBudgetSurvivesActuatorReplacementAndRejectsLedgerReset',
    'episodeIdentityAndSharedLifecycleExcludeParallelClassifierAndPlaybackRoutes'
]):
    fail.append('shared_classifier_playback_budget_regressions_missing')
# Native subtitle preference provenance remains a pure translation of
# Foundation PR #70, reached only through the bounded synthetic lab stack.
# These checks prevent enabled/account/language state from becoming implicit
# consent and keep private-client/device acceptance open.
if not all(x in native_subtitle_provenance for x in [
    'bc6f4bd3ff3f5ee3ea801fc2bcf3259b27297e11',
    'c63d4d27de2bbaf1b610c14951d18f260efb2c77',
    'b52a3dbdc27f7a7e13ab586e0bf41d440fee147a',
    'object NativeSubtitlePreferenceProvenance',
    'This pure boundary performs no storage, account, player, network or UI work.'
]):
    fail.append('native_subtitle_provenance_contract_pin')
if not all(x in native_subtitle_provenance for x in [
    '^[0-9a-f]{64}$', 'private val nullDigest = "0".repeat(64)',
    'value != null && value != nullDigest && digest.matches(value)',
    'MAX_SAFE_INTEGER', 'hasExactKeys',
    '"same-installation-setting"', '"explicit-local-choice"',
    '"schemaVersion"', '"preferenceRevision"', '"binding"'
]):
    fail.append('native_subtitle_provenance_exact_schema')
if not all(x in native_subtitle_provenance for x in [
    'lowercase(Locale.ROOT)', "replace('_', '-')",
    'it == "embedded" || it == "external"',
    'sessionEnabled !is Boolean', 'sessionLanguage !is String',
    'globalLanguage !is String', 'sessionSource !is String',
    'return left == right'
]):
    fail.append('native_subtitle_provenance_binding')
if not all(x in native_subtitle_provenance for x in [
    'setOf("first-run", "subtitle-settings")',
    'val choice = event["choice"] as? String ?: return null',
    'choice != "enabled"',
    'sessionPreference?.enabled != true',
    'Both receipt kinds require an explicitly enabled session.',
    'An enabled flag, account hydration or a preferred language is never consent.'
]):
    fail.append('native_subtitle_provenance_explicit_choice')
if not all(x in native_subtitle_provenance for x in [
    'val readbackScope = readback["scope"] as? String ?: return null',
    'readbackScope != "installation-local"',
    'positiveRevision(readback["preferenceRevision"]) != revision',
    '!sameBinding(readback["binding"], stored["binding"])',
    '"kind" to "same-installation-setting"'
]):
    fail.append('native_subtitle_provenance_storage_promotion')
if not all(x in native_subtitle_provenance for x in [
    'preferenceRevision: Any?',
    'val revision = positiveRevision(preferenceRevision) ?: return false',
    'positiveRevision(evidence["preferenceRevision"]) != revision',
    'stored["preferenceRevision"]'
]):
    fail.append('native_subtitle_provenance_current_revision_binding')
if (
    not all(x in native_subtitle_provenance for x in [
        'Collections.unmodifiableMap(LinkedHashMap(value))',
        'This function validates that event and cannot create it.',
        'not prove UI, signed package, private-client or device acceptance.'
    ]) or
    'NativeSubtitlePreferenceProvenance' in java_text or
    not all(x in native_subtitle_provenance_test for x in ['sideBySideFirstRunRequiresLocalChoiceDespiteLanguageDefaults', 'explicitOffRemainsAuthoritativeWithoutInventingConsent', 'sameInstallationReceiptMustBindExactPreferenceAndInstallation', 'sameInstallationReceiptCannotPromoteMissingOrNullEnabledState', 'malformedDigestAndRevisionFailClosed', 'currentRevisionMustMatchReceiptAcrossVerificationChoiceAndIssuance', 'nullDigestCannotVerifyIssueOrPromoteSubtitleAuthority', 'receiptCannotSurviveBoundLanguageOrSourceChange', 'bindingIsNormalisedDetachedAndClosed', 'explicitChoiceAcceptsOnlyReviewedSurfacesAndEnabledSession', 'explicitChoiceEventUsesExactClosedSchema', 'sameInstallationReceiptCannotMasqueradeAsUiChoice', 'exactInstallationLocalReadbackPromotesReceipt', 'promotionRejectsScopeInstallationRevisionAndBindingDrift', 'promotionRejectsInjectedStorageOrReceiptClaimsWithoutMutation', 'hostileAuthorityScalarsFailClosedWithoutExecutingEquality'])
):
    fail.append('native_subtitle_provenance_unwired_regressions')
if not all(x in native_subtitle_provenance for x in [
    'private fun snapshotExactObject(',
    'val expectedSize = source.size',
    'if (expectedSize !in 1..maxEntries) return null',
    'if (count >= expectedSize) return null',
    'if (count != expectedSize) return null',
    'Collections.unmodifiableMap(copy)'
]):
    fail.append('native_subtitle_provenance_single_snapshot')
if not all(x in native_subtitle_provenance for x in [
    'snapshotExactObject(preferenceProvenance, explicitChoiceKeys.size, true)',
    'snapshotExactObject(localChoiceEvent, choiceEventKeys.size, false)',
    'snapshotExactObject(storedReceipt, explicitChoiceKeys.size, true)',
    'snapshotExactObject(storageReadback, storageReadbackKeys.size, true)'
]):
    fail.append('native_subtitle_provenance_snapshot_entrypoints')
if not all(x in native_subtitle_provenance for x in [
    'catch (_: RuntimeException)',
    'catch (_: LinkageError)'
]) or 'catch (_: Throwable)' in native_subtitle_provenance:
    fail.append('native_subtitle_provenance_exception_boundary')
if not all(x in native_subtitle_provenance_test for x in ['callerMapsAreSnapshottedOnceBeforeValidation','throwingTopLevelAndNestedMapsFailClosedWithoutEscaping','iteratorCardinalityDriftFailsClosed','detachedReceiptCannotBeChangedByLaterCallerMutation']):
    fail.append('native_subtitle_provenance_hostile_map_regressions')
if not all(x in native_subtitle_codec for x in [
    'object NativeSubtitlePreferenceReceiptCodec',
    'private const val PREFIX = "nsp1:"',
    'MAX_RAW_BYTES = 823',
    'MAX_ENCODED_LENGTH = 1103',
    'Base64.getUrlEncoder().withoutPadding()',
    'CodingErrorAction.REPORT',
    'receipt.takeIf { encode(it) == candidate }',
    'Collections.unmodifiableMap(LinkedHashMap(value))',
    'val kind = exact["kind"] as? String ?: return null',
    'val choice = exact["choice"] as? String ?: return null',
    'val surfaceValue = exact["surface"] as? String ?: return null',
    'val sessionEnabled = binding["sessionEnabled"] as? Boolean ?: return null',
    'is String -> if (value == "embedded" || value == "external")'
]):
    fail.append('native_subtitle_receipt_codec_contract')
if 'catch (_: Throwable)' in native_subtitle_codec or any(x in native_subtitle_codec for x in [
    'SharedPreferences', 'DataStore', 'android.content', 'http://', 'https://',
    'getAuthKey', 'System.getenv', 'Log.d('
]):
    fail.append('native_subtitle_receipt_codec_forbidden_surface')
if not all(x in native_subtitle_codec_test for x in [
    'canonicalReceiptRoundTripsExactly',
    'mapOrderCannotChangeCanonicalEncoding',
    'reviewedSurfacesHaveDistinctCanonicalValues',
    'malformedPrefixBase64AndTrailingBytesFailClosed',
    'nonCanonicalPaddingAndVersionFailClosed',
    'invalidDigestAndRevisionBoundsCannotEncode',
    'bindingRequiresExactClosedSchemaAndEnabledChoice',
    'nonCanonicalOrOversizedTextFailsClosed',
    'malformedUtf8FailsClosed',
    'decodedTopLevelAndBindingAreImmutable',
    'hostileAuthorityScalarsFailClosedWithoutExecutingEquality'
]):
    fail.append('native_subtitle_receipt_codec_regressions')
if not all(x in native_subtitle_store for x in [
    'class NativeSubtitlePreferenceStore(',
    'interface StoragePort',
    'fun compareAndSetInstallationDigest(',
    'fun compareAndSetPreferenceRevision(',
    'fun compareAndSetPreferenceReceipt(',
    'private fun readStableTuple()',
    'private fun rollback(before: StoredTuple, target: StoredTuple)',
    'val afterDigest = before.copy(',
    'val ownedAfterRevision = afterDigest.copy(',
    'current != before &&',
    'current != afterDigest &&',
    'current != ownedAfterRevision &&',
    'current != target'
]):
    fail.append('native_subtitle_store_atomic_contract')
if not all(x in native_subtitle_store for x in [
    'private val NULL_DIGEST = "0".repeat(64)',
    'value != null && value != NULL_DIGEST && DIGEST.matches(value)',
    'digestSource.nextInstallationDigest()?.takeIf(::validDigest)'
]) or 'nullDigestSourceAndStoredIdentityFailClosedWithoutMutation' not in native_subtitle_store_test:
    fail.append('native_subtitle_store_null_digest_guard')
if not all(x in native_subtitle_store for x in [
    'fun readPreferenceRevision(): StorageRead<String>?',
    'val preferenceRevisionRaw: String?',
    'if (stored.preferenceRevision != revision) return null',
    'private fun canonicalRevision(value: String): Long?',
    'private val REVISION = Regex("^[1-9][0-9]{0,15}$")'
]):
    fail.append('native_subtitle_store_independent_revision_contract')
if not all(x in native_subtitle_store for x in [
    'fun loadStoredPreference(',
    'fun recordExplicitLocalChoice(',
    'fun clearStoredReceiptForExplicitOff(',
    'NativeSubtitlePreferenceProvenance.issueExplicitLocalChoiceReceipt(',
    'NativeSubtitlePreferenceProvenance.promoteStoredPreferenceReceipt('
]):
    fail.append('native_subtitle_store_provenance_composition')
if not all(x in native_subtitle_store for x in [
    'if (readStableTuple() != target) return rejected(rollback(before, target))',
    'if (readStableTuple() != target || readStableTuple() != target)',
    'Any other current value is concurrent drift and is',
    'preserved without an overwrite'
]):
    fail.append('native_subtitle_store_readback_and_drift')
if not all(x in native_subtitle_store for x in [
    'private val ownerThread = Thread.currentThread()',
    'if (!onOwnerThread() || closed)',
    'fun close(): Boolean'
]):
    fail.append('native_subtitle_store_owner_lifecycle')
if 'NativeSubtitlePreferenceStore' in java_text or 'NativeSubtitlePreferenceStore' in mobile_story_activity:
    fail.append('native_subtitle_store_must_remain_unwired')
if 'catch (_: Throwable)' in native_subtitle_store or any(x in native_subtitle_store for x in [
    'SharedPreferences', 'DataStore', 'android.content', 'http://', 'https://',
    'getAuthKey', 'System.getenv', 'Log.d('
]):
    fail.append('native_subtitle_store_forbidden_surface')
if not all(x in native_subtitle_store_test for x in [
    'absentStorageLoadsNoPreference',
    'firstExplicitChoicePersistsAndPromotes',
    'repeatedChoiceIncrementsRevision',
    'changedExplicitChoiceAdvancesIndependentRevision',
    'existingInstallationDigestIsReused',
    'invalidOrThrowingDigestSourceLeavesStorageUntouched',
    'receiptWithoutInstallationDigestFailsWithoutMutation',
    'corruptStoredReceiptFailsWithoutMutation',
    'unstablePrewriteTupleFailsWithoutMutation',
    'digestCompareAndSetRefusalDoesNotWriteReceipt',
    'receiptCompareAndSetRefusalRollsBackGeneratedDigest',
    'falsePositiveReceiptWriteRollsBackExactTuple',
    'unknownConcurrentDriftIsPreservedWithoutRollbackClaim',
    'impossibleHybridConcurrentDriftIsPreservedWithoutRollbackClaim',
    'explicitOffClearsOnlyReceiptAndKeepsInstallationDigest',
    'receiptlessImpossibleTupleFailsClosedWithoutMutation',
    'explicitOffCannotSanitiseReceiptIntoInvalidIdentityTuple',
    'explicitOffThenReenableAdvancesIndependentRevisionAndRejectsReplay',
    'legacyReceiptCanAdvanceOnlyThroughNewExplicitChoice',
    'noncanonicalIndependentRevisionFailsClosedWithoutMutation',
    'explicitOffRefusalLeavesReceiptUntouched',
    'loadingRequiresStableExactReadbackAndBinding',
    'foreignThreadAndClosedStoreFailClosed',
    'corruptConcurrentDriftIsPreservedWithoutRollbackClaim'
]):
    fail.append('native_subtitle_store_regressions')
if not all(x in native_subtitle_store_test for x in [
    'assertFalse(result.rollbackVerified)',
    'assertEquals(foreign, port.receipt)',
    'assertEquals(digest, port.installationDigest)',
    'assertEquals(0, port.digestCasCalls)',
    'assertEquals(0, port.revisionCasCalls)',
    'assertEquals(0, port.receiptCasCalls)'
]):
    fail.append('native_subtitle_store_adversarial_assertions')
if not all(x in android_subtitle_storage for x in [
    'class AndroidSubtitlePreferenceSharedPreferencesPort(',
    ') : NativeSubtitlePreferenceStore.StoragePort',
    'synchronized(preferences)',
    'if (!preferences.contains(key))',
    'preferences.getString(key, null)',
    'if (update == null) editor.remove(key) else editor.putString(key, update)',
    'if (!editor.commit())',
    'readback.ok && readback.value == update',
    'exclusive to this adapter',
    'cross-process atomicity'
]):
    fail.append('android_subtitle_shared_preferences_contract')
if ('AndroidSubtitlePreferenceSharedPreferencesPort' in java_text or
    'AndroidSubtitlePreferenceSharedPreferencesPort' in mobile_story_activity):
    fail.append('android_subtitle_shared_preferences_must_remain_unwired')
if 'catch (_: Throwable)' in android_subtitle_storage or any(x in android_subtitle_storage for x in [
    'import android.content.Context', 'DataStore', 'AccountManager',
    'java.net.', 'http://', 'https://', 'getAuthKey', 'System.getenv',
    'registerOnSharedPreferenceChangeListener', '.apply()', 'Log.d('
]):
    fail.append('android_subtitle_shared_preferences_forbidden_surface')
if not all(x in android_subtitle_storage for x in [
    'private val ownerThread = Thread.currentThread()',
    'if (!onOwnerThread() || closed)',
    'fun close(): Boolean',
    'INSTALLATION_DIGEST_KEY',
    'PREFERENCE_REVISION_KEY',
    'PREFERENCE_RECEIPT_KEY',
    'catch (_: RuntimeException)',
    'catch (_: LinkageError)'
]):
    fail.append('android_subtitle_shared_preferences_lifecycle_or_exception_boundary')
if not all(x in android_subtitle_storage_test for x in [
    'absentSlotsReadAsSuccessfulNullWithoutMutation',
    'exactCommitsUseOnlyTheThreeFixedPrivateKeys',
    'compareAndSetMismatchDoesNotWrite',
    'wrongTypeAndThrowingReadsFailClosed',
    'commitRefusalFailsClosedWithoutAWriteClaim',
    'changedPostCommitReadbackFailsClosedAndPreservesDrift',
    'nullUpdateRemovesOnlyTheExactReceiptSlot',
    'adapterInstancesSharingOneObjectRespectExactCas',
    'editAndCommitExceptionsFailClosed',
    'foreignThreadAndClosedPortFailClosed'
]):
    fail.append('android_subtitle_shared_preferences_regressions')
if not all(x in android_subtitle_storage_test for x in [
    'assertEquals(setOf(DIGEST_KEY, REVISION_KEY, RECEIPT_KEY), fake.snapshot().keys)',
    'assertEquals("__drift__", fake.value(RECEIPT_KEY))',
    'assertEquals("preserved", fake.value("unrelated"))',
    'assertFalse(foreignClose.get())'
]):
    fail.append('android_subtitle_shared_preferences_adversarial_assertions')
if not all(x in subtitle_digest_source for x in [
    'class SecureRandomSubtitlePreferenceDigestSource internal constructor(',
    ') : NativeSubtitlePreferenceStore.DigestSource',
    'constructor() : this(SystemEntropy)',
    'SecureRandom().nextBytes(target)',
    'val bytes = ByteArray(DIGEST_BYTES)',
    'bytes.all { it == 0.toByte() }',
    'const val DIGEST_BYTES = 32',
    'const val HEX = "0123456789abcdef"',
    'bytes.fill(0)'
]):
    fail.append('subtitle_digest_source_contract')
if ('SecureRandomSubtitlePreferenceDigestSource' in java_text or
    'SecureRandomSubtitlePreferenceDigestSource' in mobile_story_activity):
    fail.append('subtitle_digest_source_must_remain_unwired')
if 'catch (_: Throwable)' in subtitle_digest_source or any(x in subtitle_digest_source for x in [
    'android.content', 'SharedPreferences', 'DataStore', 'AccountManager',
    'Settings.Secure', 'Build.SERIAL', 'AdvertisingId', 'UUID.',
    'java.net.', 'http://', 'https://', 'getAuthKey', 'System.getenv', 'Log.d('
]):
    fail.append('subtitle_digest_source_forbidden_surface')
if not all(x in subtitle_digest_source for x in [
    'private val ownerThread = Thread.currentThread()',
    'if (!onOwnerThread() || closed)',
    'fun close(): Boolean',
    'catch (_: RuntimeException)',
    'catch (_: LinkageError)'
]):
    fail.append('subtitle_digest_source_lifecycle_or_exception_boundary')
if not all(x in subtitle_digest_source_test for x in [
    'deterministicEntropyProducesExactLowercaseDigest',
    'eachRequestRequiresFreshEntropy',
    'entropyRefusalReturnsNoIdentity',
    'allZeroEntropyFailsClosed',
    'runtimeAndLinkageFailuresAreContained',
    'entropyBufferIsClearedAfterDigestCreation',
    'callerCannotMutateReturnedDigestThroughEntropyBuffer',
    'foreignThreadAndClosedSourceFailClosed'
]):
    fail.append('subtitle_digest_source_regressions')
if not all(x in subtitle_digest_source_test for x in [
    'assertEquals(32, requested)',
    'assertEquals("02".repeat(32)',
    'assertTrue(retained!!.all { it == 0.toByte() })',
    'assertFalse(foreignClose.get())'
]):
    fail.append('subtitle_digest_source_adversarial_assertions')
if not all(x in android_subtitle_store_owner for x in [
    'class AndroidSubtitlePreferenceStoreOwner private constructor(',
    'AndroidSubtitlePreferenceSharedPreferencesPort(preferences)',
    'SecureRandomSubtitlePreferenceDigestSource()',
    'NativeSubtitlePreferenceStore(storagePort, digestSource)',
    'IdentityHashMap<SharedPreferences, Any>()',
    'if (activeOwners.containsKey(preferences)) return null',
    'activeOwners[preferences] = token',
    'if (activeOwners[preferences] === token)',
    'activeOwners.remove(preferences)'
]):
    fail.append('android_subtitle_store_owner_composition_contract')
if ('AndroidSubtitlePreferenceStoreOwner' in java_text or
    'AndroidSubtitlePreferenceStoreOwner' in mobile_story_activity):
    fail.append('android_subtitle_store_owner_must_remain_unwired')
if 'catch (_: Throwable)' in android_subtitle_store_owner or any(x in android_subtitle_store_owner for x in [
    'import android.content.Context', 'DataStore', 'AccountManager',
    'Settings.Secure', 'Build.SERIAL', 'AdvertisingId', 'UUID.',
    'java.net.', 'http://', 'https://', 'getAuthKey', 'System.getenv',
    'registerOnSharedPreferenceChangeListener', '.apply()', 'Log.d('
]):
    fail.append('android_subtitle_store_owner_forbidden_surface')
if not all(x in android_subtitle_store_owner for x in [
    'private val ownerThread = Thread.currentThread()',
    'if (!onOwnerThread() || closed) return false',
    'closed = true',
    'val storeClosed = store.close()',
    'val digestClosed = digestSource.close()',
    'val storageClosed = storagePort.close()',
    'if (allClosed) releaseLease(preferences, leaseToken)',
    'catch (_: RuntimeException)',
    'catch (_: LinkageError)'
]):
    fail.append('android_subtitle_store_owner_lifecycle_or_lease_boundary')
if not all(x in android_subtitle_store_owner_test for x in [
    'exactPreferencesObjectHasOneProcessLocalOwner',
    'distinctPreferencesObjectsHaveIndependentOwners',
    'loadWithoutReceiptDoesNotGenerateOrWriteIdentity',
    'explicitChoiceComposesDigestStorageAndCanonicalStore',
    'entropyRefusalLeavesEveryPreferenceUntouched',
    'explicitOffClearsOnlyReceiptAndKeepsIdentity',
    'foreignThreadCannotUseCloseOrReleaseOwnerLease',
    'closeRevokesOperationsAndFreshOwnerCanReadReceipt',
    'corruptStoredTypeFailsClosedWithoutOverwrite'
]):
    fail.append('android_subtitle_store_owner_regressions')
if not all(x in android_subtitle_store_owner_test for x in [
    'assertNull(owner(preferences, 0x22))',
    'assertEquals(0, entropyCalls)',
    'assertEquals(setOf(DIGEST_KEY, REVISION_KEY, RECEIPT_KEY), preferences.snapshot().keys)',
    'assertEquals(mapOf("unrelated" to "preserved"), preferences.snapshot())',
    'assertNull(owner(preferences, 0x52))',
    'assertEquals(7, preferences.value(DIGEST_KEY))'
]):
    fail.append('android_subtitle_store_owner_adversarial_assertions')
if not all(x in android_subtitle_store_owner for x in [
    'internal fun recordExplicitLocalChoice(',
    'internal fun clearStoredReceiptForExplicitOff('
]):
    fail.append('android_subtitle_store_mutations_must_remain_module_internal')
if not all(x in android_subtitle_choice_session for x in [
    'class AndroidSubtitlePreferenceChoiceSession private constructor(',
    'enum class Surface(internal val wireValue: String)',
    'FIRST_RUN("first-run")',
    'SUBTITLE_SETTINGS("subtitle-settings")',
    'enum class Choice',
    'class ChoiceLease internal constructor(',
    'fun prepareChoice(',
    'fun commitChoice(',
    'if (lease !== active.lease || lease.issuer !== issuer)',
    'pending = null',
    'if (finalSnapshot != active.snapshot)',
    'storeOwner.recordExplicitLocalChoice(',
    'storeOwner.clearStoredReceiptForExplicitOff('
]):
    fail.append('android_subtitle_choice_session_contract')
if 'catch (_: Throwable)' in android_subtitle_choice_session or any(x in android_subtitle_choice_session for x in [
    'import android.app.', 'import android.view.', 'import android.widget.',
    'AccountManager', 'DataStore', 'java.net.', 'http://', 'https://',
    'getAuthKey', 'System.getenv', 'Log.d('
]):
    fail.append('android_subtitle_choice_session_forbidden_surface')
if not all(x in android_subtitle_choice_session for x in [
    'private val ownerThread = Thread.currentThread()',
    'private var pending: PendingChoice? = null',
    'if (!usable()) return rejected()',
    'val first = snapshotPort.readPreferenceSnapshot()',
    'val second = snapshotPort.readPreferenceSnapshot()',
    'fun cancelChoice(lease: ChoiceLease?): Boolean',
    'fun close(): Boolean',
    'storeOwner.close()',
    'catch (_: RuntimeException)',
    'catch (_: LinkageError)'
]):
    fail.append('android_subtitle_choice_session_lifecycle_or_snapshot_boundary')
if not all(x in android_subtitle_choice_session_test for x in [
    'enabledChoiceRequiresExactIssuedLeaseAndStableSnapshot',
    'duplicatePreparationCannotMintParallelConsent',
    'forgedOrCrossSessionLeaseRevokesDisplayedGeneration',
    'finalSnapshotDriftConsumesLeaseBeforeStorage',
    'unstableAndThrowingSnapshotsFailClosedWithoutMutation',
    'explicitOffRequiresPresentedOffAndClearsOnlyReceipt',
    'cancellationConsumesOnlyTheExactPresentedLease',
    'foreignThreadCannotPrepareCommitCancelOrClose',
    'closeRevokesPendingChoiceAndReleasesStorageOwner'
]):
    fail.append('android_subtitle_choice_session_regressions')
if not all(x in android_subtitle_choice_session_test for x in [
    'assertTrue(preferences.snapshot().isEmpty())',
    'assertFalse(second.commitChoice(firstLease).ok)',
    'assertFalse(session.commitChoice(lease).ok)',
    'assertEquals("preserved", preferences.value("unrelated"))',
    'assertFalse(foreignClose.get())'
]):
    fail.append('android_subtitle_choice_session_adversarial_assertions')
if not all(x in android_subtitle_choice_transaction for x in [
    'class AndroidSubtitlePreferenceChoiceTransaction internal constructor(',
    'interface ApplicationPort',
    'fun applyChoice(',
    'fun rollbackChoice(transition: Transition): Boolean',
    'fun applyAndCommitChoice(',
    'val before = readStableSnapshot()',
    'transition.before == before && exactReadback == transition.after',
    'validSemanticTransition(transition)',
    'session.prepareChoice(surface, choice)',
    'session.commitChoice(lease)',
    'session.loadStoredPreference()',
    'fun loadStoredPreference(): Map<String, Any?>?',
    'if (current != transition.after) return false',
    'applicationPort.rollbackChoice(transition)',
    'return acknowledged && readStableSnapshot() == transition.before'
]):
    fail.append('android_subtitle_choice_transaction_contract')
if ('AndroidSubtitlePreferenceChoiceTransaction' in java_text or
    'AndroidSubtitlePreferenceChoiceTransaction' in mobile_story_activity):
    fail.append('android_subtitle_choice_transaction_must_remain_unwired')
if any(x in android_subtitle_choice_transaction for x in [
    'import android.', 'SharedPreferences', 'AccountManager', 'DataStore',
    'java.net.', 'http://', 'https://', 'getAuthKey', 'System.getenv', 'Log.d(',
    'catch (_: Throwable)'
]):
    fail.append('android_subtitle_choice_transaction_forbidden_surface')
if not all(x in android_subtitle_choice_transaction_test for x in [
    'enabledApplicationCommitsOnlyAfterExactPreferenceReadback',
    'explicitOffAppliesPreferenceThenClearsOnlyReceipt',
    'alreadySelectedPreferenceMayRecordOnlyTheExplicitClick',
    'bindingMutationIsRejectedAndExactPreferenceRollbackSucceeds',
    'receiptCommitFailureRollsBackAppliedPreference',
    'concurrentPreferenceDriftIsPreservedWithoutRollbackClaim',
    'throwingApplicationPortFailsClosedBeforeReceipt',
    'rollbackRefusalIsReportedWithoutOverwritingAppliedState',
    'mismatchedTransitionCannotInventChoiceAuthority',
    'storedPreferenceAdmissionIsOwnerThreadAndLifecycleBound',
    'enabledSnapshotWithoutReceiptIsNeverAdmitted',
    'ownerThreadAndCloseRevokeTransaction'
]):
    fail.append('android_subtitle_choice_transaction_regressions')
if not all(x in android_subtitle_choice_transaction_test for x in [
    'assertEquals(1, fixture.host.applyCalls)',
    'assertEquals(1, fixture.host.rollbackCalls)',
    'assertFalse(result.rollbackVerified)',
    'assertEquals("French", fixture.host.current.globalLanguage)',
    'assertTrue(fixture.preferences.snapshot().isEmpty())',
    'assertFalse(foreignClose.get())'
]):
    fail.append('android_subtitle_choice_transaction_adversarial_assertions')
if not all(x in android_subtitle_choice_widget_controller for x in [
    'class AndroidSubtitlePreferenceChoiceWidget internal constructor(',
    'class AndroidSubtitlePreferenceChoiceWidgetIntent internal constructor(',
    'class AndroidSubtitlePreferenceChoiceWidgetController',
    'fun replace(',
    'fun consume(',
    'val exact = issued.remove(widget.choice)',
    'issued.clear()',
    'pendingIntent = null',
    'exact !== widget',
    'selectedChoice != widget.choice',
    'semanticEvent != SEMANTIC_ACTIVATION',
    'val exact = pendingIntent',
    'return exact === intent',
    'const val SEMANTIC_ACTIVATION = "ACTIVATE"'
]):
    fail.append('android_subtitle_choice_widget_controller_contract')
if any(x in android_subtitle_choice_widget_controller for x in [
    'import android.', 'SharedPreferences', 'AccountManager', 'DataStore',
    'java.net.', 'http://', 'https://', 'getAuthKey', 'System.getenv', 'Log.d(',
    'catch (_: Throwable)'
]):
    fail.append('android_subtitle_choice_widget_controller_forbidden_surface')
if not all(x in android_subtitle_choice_widget_port for x in [
    'class AndroidSubtitlePreferenceChoiceWidgetPort private constructor(',
    'Button(container.context)',
    'contentDescription = widget.label',
    'isFocusable = true',
    'isClickable = true',
    'setOnLongClickListener { true }',
    'setOnClickListener',
    'controller.consume(',
    'removeOwnedViews()',
    'transaction.applyAndCommitChoice(intent.surface, intent.choice)',
    'override fun loadStoredPreference(): Map<String, Any?>?',
    'transaction.loadStoredPreference()',
    'Looper.myLooper() === Looper.getMainLooper()',
    'transaction.close()',
    'applicationPort: AndroidSubtitlePreferenceChoiceTransaction.ApplicationPort'
]):
    fail.append('android_subtitle_choice_widget_port_contract')
if ('AndroidSubtitlePreferenceChoiceWidgetPort' in java_text or
    'AndroidSubtitlePreferenceChoiceWidgetPort' in mobile_story_activity):
    fail.append('android_subtitle_choice_widget_port_must_remain_unwired')
if any(x in android_subtitle_choice_widget_port for x in [
    'setOnTouchListener', 'MotionEvent', 'AccountManager', 'DataStore',
    'java.net.', 'http://', 'https://', 'getAuthKey', 'System.getenv', 'Log.d(',
    'catch (_: Throwable)'
]):
    fail.append('android_subtitle_choice_widget_port_forbidden_surface')
if not all(x in android_subtitle_choice_widget_controller_test for x in [
    'widgetControllerBuildsTwoSemanticChoicesWithoutConsent',
    'semanticClickReturnsExactIntentAndRevokesGeneration',
    'rawPointerOrLongPressNeverAuthorizesAndRevokesGeneration',
    'selectedChoiceMismatchNeverAuthorizesAndRevokesGeneration',
    'forgedOrCrossControllerWidgetCannotAuthorize',
    'replacementMakesEarlierWidgetStale',
    'nullSurfaceClearAndCloseFailClosed',
    'foreignThreadCannotRenderConsumeClearOrClose'
]):
    fail.append('android_subtitle_choice_widget_controller_regressions')
if not all(x in android_subtitle_choice_widget_controller_test for x in [
    'assertEquals(2, widgets.size)',
    'assertNull(controller.consume(widget, widget.choice, event))',
    'assertNull(first.consume(',
    'assertNull(second.consume(',
    'assertFalse(closed.get())'
]):
    fail.append('android_subtitle_choice_widget_controller_adversarial_assertions')
if not all(x in android_subtitle_choice_screen_owner for x in [
    'interface AndroidSubtitlePreferenceChoiceScreenPort',
    'class AndroidSubtitlePreferenceChoiceScreenOwner private constructor()',
    'private var pendingOutcome: AndroidSubtitlePreferenceChoiceOutcome? = null',
    'if (!usable() || pendingOutcome != null) return false',
    'fun consumeOutcome(): AndroidSubtitlePreferenceChoiceOutcome?',
    'fun loadStoredPreference(): Map<String, Any?>?',
    'port?.loadStoredPreference()',
    'pendingOutcome = null',
    'fun close(): Boolean',
    'active?.close() == true',
    'private fun receiveOutcome(outcome: AndroidSubtitlePreferenceChoiceOutcome)',
    'AndroidSubtitlePreferenceChoiceWidgetPort.open(',
    'internal fun openForTest('
]):
    fail.append('android_subtitle_choice_screen_owner_contract')
if any(x in android_subtitle_choice_screen_owner for x in [
    'AccountManager', 'DataStore', 'java.net.', 'http://', 'https://',
    'getAuthKey', 'System.getenv', 'Log.d(', 'catch (_: Throwable)'
]):
    fail.append('android_subtitle_choice_screen_owner_forbidden_surface')
if ': AndroidSubtitlePreferenceChoiceScreenPort' not in android_subtitle_choice_widget_port:
    fail.append('android_subtitle_choice_widget_port_not_screen_owned')
if not all(x in android_subtitle_choice_screen_owner_test for x in [
    'screenHoldsOneOutcomeUntilExplicitConsumption',
    'refusedOutcomeIsHeldWithoutPromotionOrRerender',
    'storedPreferenceAdmissionIsLifecycleBound',
    'duplicateOutcomePermanentlyPoisonsAndClosesPort',
    'renderOrClearRefusalPermanentlyPoisons',
    'throwingPortOperationsAreContainedAndRevokeAuthority',
    'nullOrThrowingFactoryFailsClosed',
    'ownerThreadAndCloseRevokePendingOutcomeAndPort'
]):
    fail.append('android_subtitle_choice_screen_owner_regressions')
if not all(x in android_subtitle_choice_screen_owner_test for x in [
    'assertFalse(owner.render(',
    'assertFalse(owner.clear())',
    'assertSame(outcome, owner.consumeOutcome())',
    'assertEquals(admitted, owner.loadStoredPreference())',
    'assertEquals(1, fixture.port!!.closeCalls)',
    'assertFalse(foreignClose.get())'
]):
    fail.append('android_subtitle_choice_screen_owner_adversarial_assertions')
if not all(x in synthetic_fixtures for x in [
    'object SyntheticSubtitleFixture',
    'WEBVTT',
    '00:00.500 --> 00:02.500',
    '00:04.000 --> 00:06.000',
    '00:08.000 --> 00:10.000',
    'target.readText(Charsets.UTF_8) == CONTENT',
    'Local subtitle fixture readback failed'
]):
    fail.append('synthetic_webvtt_fixture_contract_missing')
if any(x in synthetic_fixtures for x in [
    'java.net.', 'http://', 'https://', 'ContentResolver', 'AccountManager',
    'getAuthKey', 'System.getenv', 'Log.d('
]):
    fail.append('synthetic_webvtt_fixture_forbidden_surface')
if not all(x in synthetic_fixtures_test for x in [
    'localWebVttHasDeterministicCuesAndIsIdempotent',
    'corruptLocalWebVttIsReplacedWithoutTouchingUnrelatedFiles',
    'assertEquals("preserved", unrelated.readText())'
]):
    fail.append('synthetic_webvtt_fixture_regressions_missing')
if not all(x in java_text for x in [
    'SyntheticSubtitleFixture.createIfMissing(cacheDir)',
    'MediaItem.SubtitleConfiguration.Builder(',
    '.setMimeType(MimeTypes.TEXT_VTT)',
    '.setLanguage("en")',
    '.setSelectionFlags(C.SELECTION_FLAG_DEFAULT)',
    '.setSubtitleConfigurations(listOf(subtitleConfiguration))'
]):
    fail.append('synthetic_webvtt_media3_binding_missing')
if not all(x in synthetic_cue_observer for x in [
    'class SyntheticSubtitleCueDeliveryObserver',
    'context.loadGeneration <= highestLoadGeneration',
    'cueTexts.any { it.isBlank() || it !in EXPECTED_CUES }',
    'poisonActiveGeneration()',
    'allExpectedCuesObserved = delivered.containsAll(EXPECTED_CUES)',
    'Thread.currentThread() === ownerThread'
]):
    fail.append('synthetic_subtitle_cue_observer_contract_missing')
if any(x in synthetic_cue_observer for x in [
    'android.', 'androidx.', 'java.net.', 'http://', 'https://', 'ContentResolver',
    'AccountManager', 'getAuthKey', 'System.getenv', 'Log.d('
]):
    fail.append('synthetic_subtitle_cue_observer_forbidden_surface')
if not all(x in synthetic_cue_observer_test for x in [
    'exactFixtureCuesCompleteOnlyTheActiveGeneration',
    'emptyAndDuplicateCallbacksAreBoundedAndIdempotent',
    'changedPlayerIdentityCannotAffectActiveObservation',
    'unknownOrOversizedCueInputPoisonsOnlyThatGeneration',
    'loadGenerationMustIncreaseAndNewGenerationStartsEmpty',
    'abandonThreadOwnershipAndCloseFailClosed',
    'malformedContextNeverStartsObservation'
]):
    fail.append('synthetic_subtitle_cue_observer_regressions_missing')
if not all(x in java_text for x in [
    'override fun onCues(cueGroup: CueGroup)',
    'subtitleCueObserver.observe(cueContext, cueTexts)',
    'subtitleCueObserver.begin(cueContext)',
    'visible output NOT accepted',
    'subtitleCueObserver.close()'
]):
    fail.append('synthetic_subtitle_cue_observer_activity_binding_missing')
if not all(x in synthetic_track_observer for x in [
    'class SyntheticSubtitleTrackStateObserver',
    'context.loadGeneration <= highestLoadGeneration',
    'if (textTracks.size > MAX_TEXT_TRACKS)',
    'State.PRESENT_UNSELECTED',
    'State.PRESENT_SELECTED',
    'application/x-media3-cues',
    'track.codecs == WEBVTT_MIME_TYPE',
    'track.language == EXPECTED_LANGUAGE',
    'track.label == EXPECTED_LABEL',
    'poisonActiveGeneration()',
    'Thread.currentThread() === ownerThread'
]):
    fail.append('synthetic_subtitle_track_observer_contract_missing')
if any(x in synthetic_track_observer for x in [
    'android.', 'androidx.', 'java.net.', 'http://', 'https://', 'ContentResolver',
    'AccountManager', 'getAuthKey', 'System.getenv', 'Log.d('
]):
    fail.append('synthetic_subtitle_track_observer_forbidden_surface')
if not all(x in synthetic_track_observer_test for x in [
    'exactLocalTrackReportsSelectedAndUnselectedWithoutVisualClaim',
    'media3ExtractedCueFormatRetainsExactWebVttIdentity',
    'media3CueFormatWithoutExactWebVttCodecFailsClosed',
    'emptyTrackReportIsAbsentRatherThanAcceptedSelection',
    'unexpectedOrDuplicateTextTrackPoisonsOnlyThatGeneration',
    'oversizedTextTrackInputIsRefusedWithoutStatePromotion',
    'changedIdentityCannotReadOrMutateActiveState',
    'loadGenerationMustIncreaseAndStartsNotReported',
    'ownerThreadAbandonAndCloseRevokeObservation',
    'malformedContextNeverStartsTrackObservation'
]):
    fail.append('synthetic_subtitle_track_observer_regressions_missing')
if not all(x in java_text for x in [
    'override fun onTracksChanged(tracks: Tracks)',
    'subtitleTrackObserver.observe(',
    'group.type != C.TRACK_TYPE_TEXT',
    'sampleMimeType = format.sampleMimeType',
    'codecs = format.codecs',
    'selected = group.isTrackSelected(index)',
    'subtitleTrackObserver.close()'
]):
    fail.append('synthetic_subtitle_track_observer_activity_binding_missing')
if not all(x in synthetic_playback_evidence for x in [
    'class SyntheticSubtitlePlaybackEvidenceObserver',
    'context.loadGeneration <= highestLoadGeneration',
    'Status.CUES_WITHOUT_TRACK_REPORT',
    'Status.SELECTED_ALL_CUES',
    'selectedTrackAndAllCuesObserved = status == Status.SELECTED_ALL_CUES',
    'delivered < deliveredCueCount',
    'Thread.currentThread() === ownerThread'
]):
    fail.append('synthetic_subtitle_playback_evidence_contract_missing')
if any(x in synthetic_playback_evidence for x in [
    'android.', 'androidx.', 'java.net.', 'http://', 'https://', 'ContentResolver',
    'AccountManager', 'getAuthKey', 'System.getenv', 'Log.d('
]):
    fail.append('synthetic_subtitle_playback_evidence_forbidden_surface')
if not all(x in synthetic_playback_evidence_test for x in [
    'selectedTrackAndAllCuesCorrelateWithoutVisualClaim',
    'cuesMayArriveBeforeTrackSelectionAndRemainBounded',
    'absentOrUnselectedTrackNeverProducesCorrelatedAcceptance',
    'malformedCueEvidencePoisonsOnlyItsGeneration',
    'cueCountRegressionPoisonsActiveGeneration',
    'notReportedTrackAndExplicitInvalidationFailClosed',
    'generationThreadAbandonAndCloseAreEnforced',
    'malformedContextNeverStartsPlaybackEvidence'
]):
    fail.append('synthetic_subtitle_playback_evidence_regressions_missing')
if not all(x in java_text for x in [
    'subtitlePlaybackEvidenceObserver.observeCues(',
    'subtitlePlaybackEvidenceObserver.observeTrack(evidenceContext, observed.state)',
    'subtitlePlaybackEvidenceObserver.invalidate(evidenceContext)',
    'subtitlePlaybackEvidenceObserver.begin(evidenceContext)',
    'Media3 subtitle callback correlation',
    'subtitlePlaybackEvidenceObserver.close()'
]):
    fail.append('synthetic_subtitle_playback_evidence_activity_binding_missing')
if not all(x in synthetic_preference_evidence for x in [
    'class SyntheticSubtitlePreferenceEvidenceObserver',
    'Status.UNADMITTED_ENABLED_HELD',
    'Status.MANUAL_SELECTION_HELD',
    'Status.ENABLED_CALLBACKS_COMPLETE',
    'Status.OFF_CALLBACKS_COMPLETE',
    'visibleRenderingAccepted: Boolean = false',
    'activePreference != preference',
    'evidence.context != context.toPlaybackContext()',
    'playbackEnded && !ended',
    'Thread.currentThread() === ownerThread'
]):
    fail.append('synthetic_subtitle_preference_evidence_contract_missing')
if any(x in synthetic_preference_evidence for x in [
    'android.', 'androidx.', 'java.net.', 'http://', 'https://', 'ContentResolver',
    'AccountManager', 'getAuthKey', 'System.getenv', 'Log.d('
]):
    fail.append('synthetic_subtitle_preference_evidence_forbidden_surface')
if not all(x in synthetic_preference_evidence_test for x in [
    'admittedEnabledCompletesOnlyWithAutomaticSelectedTrackAndAllCues',
    'enabledWithoutSameInstallationReceiptIsPermanentlyHeld',
    'manualSelectionCanNeverBecomeAutomaticPreferenceEvidence',
    'explicitOffRequiresUnselectedZeroCueEvidenceAtPlaybackEnd',
    'explicitOffNeverCompletesWhileAutomaticSelectionOrCuesRemain',
    'preferenceOrContextDriftPoisonsOnlyTheActiveGeneration',
    'malformedEvidenceAndPlaybackEndRegressionFailClosed',
    'generationThreadAbandonAndCloseAreEnforced',
    'malformedContextAndImpossibleOffReceiptNeverStart'
]):
    fail.append('synthetic_subtitle_preference_evidence_regressions_missing')
if not all(x in java_text for x in [
    'subtitlePreferenceEvidenceObserver.begin(',
    'refreshSubtitlePreferenceEvidence()',
    'subtitlePlayback?.currentSelectionOrigin()',
    'player.playbackState == Player.STATE_ENDED',
    'Preference-bound subtitle callback evidence',
    'subtitlePreferenceEvidenceObserver.close()'
]):
    fail.append('synthetic_subtitle_preference_evidence_activity_binding_missing')
if not all(x in synthetic_render_pipeline for x in [
    'class SyntheticSubtitleRenderPipelineObserver',
    'Status.ENABLED_DRAW_PIPELINE_OBSERVED',
    'Status.OFF_EMPTY_DRAW_PIPELINE_OBSERVED',
    'visibleRenderingAccepted: Boolean = false',
    'pixelOutputAccepted: Boolean = false',
    'deviceAcceptance: Boolean = false',
    'evidence.context != context.toPreferenceContext()',
    'revision != cueRevision',
    'state.attached && state.shown',
    'Thread.currentThread() === ownerThread'
]):
    fail.append('synthetic_subtitle_render_pipeline_contract_missing')
if any(x in synthetic_render_pipeline for x in [
    'android.', 'androidx.', 'java.net.', 'http://', 'https://', 'ContentResolver',
    'AccountManager', 'getAuthKey', 'System.getenv', 'Log.d(', 'PixelCopy'
]):
    fail.append('synthetic_subtitle_render_pipeline_forbidden_surface')
if not all(x in synthetic_render_pipeline_test for x in [
    'admittedEnabledRequiresReadyViewAndExactDrawAfterActiveCue',
    'drawBeforePreferenceCallbacksCannotComplete',
    'hiddenDetachedTransparentOrZeroSizedViewNeverCompletes',
    'unadmittedAndManualPreferenceEvidenceRemainHeld',
    'explicitOffRequiresCompletedCallbacksAndEmptyCueDraw',
    'enabledEmptyCueAndOffActiveCueStayWaiting',
    'staleDrawIsIgnoredWithoutPromotingOrPoisoning',
    'contextPreferenceEvidenceAndRevisionDriftFailClosed',
    'malformedContextViewAndCueInputNeverPromote',
    'ownerThreadAbandonAndCloseRevokeObservation'
]):
    fail.append('synthetic_subtitle_render_pipeline_regressions_missing')
if not all(x in java_text for x in [
    'subtitleRenderView = video.subtitleView',
    'addOnDrawListener(subtitleDrawListener)',
    'subtitleRenderPipelineObserver.observeCueGroup(',
    'subtitleRenderPipelineObserver.observePreferenceEvidence(',
    'subtitleRenderPipelineObserver.observeDraw(',
    'visible pixels and device output NOT accepted.',
    'removeOnDrawListener(subtitleDrawListener)',
    'subtitleRenderPipelineObserver.close()'
]):
    fail.append('synthetic_subtitle_render_pipeline_activity_binding_missing')
if not all(x in synthetic_window_pixels for x in [
    'class SyntheticSubtitleWindowPixelObserver',
    'Status.ENABLED_WINDOW_PIXELS_OBSERVED',
    'Status.OFF_DARK_WINDOW_OBSERVED',
    'windowPixelEvidenceComplete: Boolean',
    'visibleRenderingAccepted: Boolean = false',
    'physicalDisplayAccepted: Boolean = false',
    'deviceAcceptance: Boolean = false',
    'argbPixels: IntArray',
    'pixels.forEachIndexed',
    'evidence.drawRevision == revision',
    'Thread.currentThread() === ownerThread'
]):
    fail.append('synthetic_subtitle_window_pixel_contract_missing')
if any(x in synthetic_window_pixels for x in [
    'android.', 'androidx.', 'java.net.', 'http://', 'https://', 'ContentResolver',
    'AccountManager', 'getAuthKey', 'System.getenv', 'Log.d(', 'PixelCopy', 'Bitmap',
    'writeBytes', 'outputStream', 'compress('
]):
    fail.append('synthetic_subtitle_window_pixel_forbidden_surface')
if not all(x in synthetic_window_pixels_test for x in [
    'admittedEnabledAcceptsOnlyBoundedLowerBandWindowPixels',
    'explicitOffAcceptsOnlyOpaqueDarkWindowFrame',
    'enabledFrameWithoutEnoughLowerPixelsFailsClosed',
    'enabledFrameDominatedByUpperPixelsFailsClosed',
    'transparentOrBrightOffFrameFailsClosed',
    'malformedDimensionsAndPixelCountNeverPromote',
    'incompleteOrVisuallyPromotedRenderEvidenceIsRejected',
    'revisionContextAndPreferenceDriftFailClosed',
    'generationThreadAbandonAndCloseRevokePixelObservation'
]):
    fail.append('synthetic_subtitle_window_pixel_regressions_missing')
if not all(x in synthetic_window_pixel_lease for x in [
    'class SyntheticSubtitleWindowPixelCaptureLease',
    'data class Lease',
    'enum class Resolution',
    'Resolution.CURRENT_SUCCESS',
    'Resolution.CURRENT_FAILURE',
    'Resolution.STALE_IGNORED',
    'context.loadGeneration <= current.context.loadGeneration',
    'active !== lease',
    'fun pending(lease: Lease, currentContext: Context?)',
    'Thread.currentThread() === ownerThread'
]):
    fail.append('synthetic_subtitle_window_pixel_capture_lease_missing')
if any(x in synthetic_window_pixel_lease for x in [
    'android.', 'androidx.', 'java.net.', 'http://', 'https://', 'ContentResolver',
    'AccountManager', 'getAuthKey', 'System.getenv', 'Log.d(', 'PixelCopy', 'Bitmap'
]):
    fail.append('synthetic_subtitle_window_pixel_capture_lease_forbidden_surface')
if not all(x in synthetic_window_pixel_lease_test for x in [
    'exactCurrentLeaseCompletesOnce',
    'currentCopyFailureClosesOnlyThatAttempt',
    'sourceNoDataRetryRequiresExactActiveLeaseAndContext',
    'duplicateCaptureForSameCueRevisionIsDenied',
    'newerLoadSupersedesWithoutLateCallbackClearingIt',
    'olderLoadCannotReplaceNewerPendingCapture',
    'laterCueRevisionMayStartAfterResolvedAttempt',
    'currentIdentityOrRevisionDriftFailsCurrentLease',
    'malformedContextNeverCreatesLease',
    'foreignThreadCannotResolveOrClearCurrentLease',
    'exactAbandonAndCloseRevokePendingCapture'
]):
    fail.append('synthetic_subtitle_window_pixel_capture_lease_regressions_missing')
if not all(x in java_text for x in [
    'subtitleWindowPixelObserver.begin(',
    'SyntheticSubtitleWindowPixelObserver.Status.RENDER_PIPELINE_PENDING',
    'boundedSubtitleRuntimeStatusForInstrumentation()',
    'subtitleWindowPixelCaptureLease.begin(captureContext)',
    'subtitleWindowPixelCaptureLease.resolve(',
    'subtitleWindowPixelCaptureLease.abandon(it)',
    'Resolution.STALE_IGNORED',
    'PixelCopy.request(window, rect, bitmap',
    'PixelCopy.ERROR_SOURCE_NO_DATA',
    'window.decorView.postOnAnimation',
    'sourceNoDataRetryAvailable',
    'pending(lease, callbackContext)',
    'enum class SubtitleWindowPixelDiagnostic',
    'SubtitleWindowPixelDiagnostic.OUTSIDE_WINDOW',
    'SubtitleWindowPixelDiagnostic.COPY_SOURCE_NO_DATA',
    'SubtitleWindowPixelDiagnostic.PIXEL_POLICY_REFUSED',
    'diagnostic ${subtitleWindowPixelDiagnostic.name}',
    'bitmap.getPixels(capturedPixels',
    'subtitleWindowPixelObserver.observe(',
    'pixels?.fill(0)',
    'bitmap.eraseColor(Color.TRANSPARENT)',
    'bitmap.recycle()',
    'physical display and device output NOT accepted.',
    'subtitleWindowPixelCaptureLease.close()',
    'subtitleWindowPixelObserver.close()'
]):
    fail.append('synthetic_subtitle_window_pixel_activity_binding_missing')
if not all(x in synthetic_window_pixel_instrumentation for x in [
    'class CompanionTvPixelCopyInstrumentationTest',
    '@RunWith(AndroidJUnit4::class)',
    'ActivityScenario.launch(CompanionTvActivity::class.java)',
    'InstrumentationRegistry.getInstrumentation()',
    'scenario.onActivity',
    'filterIsInstance<ScrollView>()',
    'filterIsInstance<PlayerView>()',
    'button?.clearFocus()',
    'scroll.scrollTo(0, playerView.top)',
    'boundedSubtitleRuntimeStatusForInstrumentation()',
    'SUBTITLE_RUNTIME_STATUS_UNAVAILABLE',
    '@Test',
    'testExplicitOffExecutesMedia3DrawAndWindowPixelCopyOnApi30',
    'testAdmittedEnabledExecutesMedia3CuesDrawAndWindowPixelCopyOnApi30',
    'OFF_DARK_WINDOW_OBSERVED',
    'ENABLED_WINDOW_PIXELS_OBSERVED',
    'physical display and device output NOT accepted',
    'getSharedPreferences(TV_STATE, 0).edit().clear().commit()',
    'getSharedPreferences(TV_RECEIPT, 0).edit().clear().commit()'
]):
    fail.append('synthetic_subtitle_window_pixel_instrumentation_missing')
if any(x in synthetic_window_pixel_instrumentation for x in [
    'android.permission.INTERNET', 'java.net.', 'http://', 'https://',
    'ContentResolver', 'AccountManager', 'getAuthKey', 'System.getenv',
    'Log.d(', 'takeScreenshot', 'UiAutomation', 'writeBytes', 'outputStream'
]):
    fail.append('synthetic_subtitle_window_pixel_instrumentation_forbidden_surface')
if not all(x in java_text for x in [
    'boundedTitleWatchedRuntimeStatusForInstrumentation()',
    'watchedStatus.parent !== controls',
    'it.length <= 2_048'
]):
    fail.append('synthetic_title_watched_bounded_status_surface_missing')
if not all(x in title_watched_instrumentation for x in [
    'class CompanionTvTitleWatchedInstrumentationTest',
    '@RunWith(AndroidJUnit4::class)',
    'ActivityScenario.launch(CompanionTvActivity::class.java)',
    'sendKeyDownUpSync(KeyEvent.KEYCODE_DPAD_DOWN)',
    'candidate.hasFocus()',
    'sendKeyDownUpSync(KeyEvent.KEYCODE_DPAD_CENTER)',
    'boundedTitleWatchedRuntimeStatusForInstrumentation()',
    'testDpadCenterAppliesAndClearsSyntheticSeriesWatchedWithCanonicalReadbackOnApi30',
    'testFrameworkClickAppliesSyntheticSeriesWatchedWithCanonicalReadbackOnApi30',
    'clicked = button.performClick()',
    'Mark all released episodes watched',
    'Mark all released episodes unwatched',
    'Applied to local synthetic watched state.',
    'local:mobile-watched:1:1',
    'local:mobile-watched:1:2',
    'local:mobile-watched:0:2',
    'local:mobile-watched:1:3',
    'local:mobile-watched:0:99',
    'assertTrue(status, status.contains(NARRATIVE_SPECIAL))',
    'assertFalse(status, status.contains(FUTURE_EPISODE))',
    'assertFalse(status, status.contains(ANCILLARY_SPECIAL))',
    'assertStoryMarkers(',
    'expectedWatched = setOf(',
    'activity.boundedStoryOrderRuntimeStatusForInstrumentation()',
    'snapshot.contains(marker) == expectedWatched.contains(id)',
    'assertStoryMarkers(expectedWatched = emptySet())'
]):
    fail.append('synthetic_title_watched_api30_instrumentation_missing')
if any(x in title_watched_instrumentation for x in [
    'android.permission.INTERNET', 'java.net.', 'http://', 'https://',
    'ContentResolver', 'AccountManager', 'getAuthKey', 'System.getenv',
    'Log.d(', 'takeScreenshot', 'UiAutomation', 'writeBytes', 'outputStream'
]):
    fail.append('synthetic_title_watched_instrumentation_forbidden_surface')
if not all(x in title_watched_instrumentation for x in [
    'awaitStableVisibleWindowFocus(5_000L)',
    'root.isShown && root.hasWindowFocus() &&',
    'focusedView?.isShown == true',
    'System.identityHashCode(focusedView)',
    'now - stableSince >= STABLE_WINDOW_FOCUS_MILLIS',
    'STABLE_WINDOW_FOCUS_MILLIS = 500L',
    'SystemClock.sleep(FOCUS_POLL_MILLIS)',
    'awaitRemoteFocus(MARK_SERIES_WATCHED, 64)',
    'awaitRemoteFocus(MARK_SERIES_UNWATCHED, 64)',
    'awaitRemoteDialogFocus(CONFIRM, 8)',
    'sendKeyDownUpSync(KeyEvent.KEYCODE_DPAD_RIGHT)',
    'view?.let { it.isShown && it.hasWindowFocus() && it.hasFocus() }',
    'Synthetic watched IDs: none',
    'Canonical unwatched readback did not re-arm a remotely focusable watched action'
]):
    fail.append('synthetic_title_watched_visible_window_focus_gate_missing')
if not all(x in mobile_title_watched_instrumentation for x in [
    'class MobileTitleWatchedInstrumentationTest',
    '@RunWith(AndroidJUnit4::class)',
    'ActivityScenario.launch(MobileStoryOrderLabActivity::class.java)',
    'testFrameworkClicksApplyAndClearMobileSeriesWatchedWithCanonicalReadbackOnApi30',
    'testFutureEpisodeSuppressesUnsafeMobileSeasonActionsOnApi30',
    'exactButton.performClick()',
    'Mark all released episodes watched',
    'Mark all released episodes unwatched',
    'Mark released season 1 episodes watched',
    'Mark released season 1 episodes unwatched',
    'Applied to local synthetic watched state.',
    'local:mobile-watched:1:1',
    'local:mobile-watched:1:2',
    'local:mobile-watched:0:2',
    'local:mobile-watched:1:3',
    'local:mobile-watched:0:99',
    'assertTrue(status, status.contains(NARRATIVE_SPECIAL))',
    'assertFalse(status, status.contains(FUTURE_EPISODE))',
    'assertFalse(status, status.contains(ANCILLARY_SPECIAL))',
    'filter { it.length <= 2_048 }'
]):
    fail.append('synthetic_mobile_title_watched_api30_instrumentation_missing')
if ('clickUniqueButton(MARK_SERIES_UNWATCHED)' not in
        mobile_title_watched_instrumentation or
    'Synthetic watched IDs: none' not in mobile_title_watched_instrumentation):
    fail.append('synthetic_mobile_title_unwatched_api30_readback_missing')
if not all(x in mobile_title_watched_instrumentation for x in [
    'labels.contains(MARK_SERIES_WATCHED)',
    'labels.contains(MARK_SERIES_UNWATCHED)',
    'assertFalse(labels.toString(), labels.contains(MARK_SEASON_WATCHED))',
    'assertFalse(labels.toString(), labels.contains(MARK_SEASON_UNWATCHED))',
    'labels.any { it.contains(FUTURE_EPISODE_LABEL) }'
]):
    fail.append('synthetic_mobile_unsafe_season_action_suppression_api30_missing')
if "'androidx.test.espresso:espresso-core:3.7.0'" not in gradle:
    fail.append('synthetic_mobile_title_unwatched_espresso_dependency_missing')
if not all(x in mobile_title_watched_instrumentation for x in [
    'import androidx.test.espresso.Espresso.onView',
    'import androidx.test.espresso.action.ViewActions.click',
    'import androidx.test.espresso.matcher.RootMatchers.isDialog',
    'import androidx.test.espresso.matcher.ViewMatchers.withText',
    'onView(withText(CONFIRM)).inRoot(isDialog()).perform(click())',
    'const val CONFIRM = "Confirm"'
]):
    fail.append('synthetic_mobile_title_unwatched_confirmation_missing')
if ('Canonical mobile unwatched readback did not re-arm the watched action' not in
        mobile_title_watched_instrumentation or
    'it.text.toString() == MARK_SERIES_WATCHED' not in
        mobile_title_watched_instrumentation):
    fail.append('synthetic_mobile_title_unwatched_opposite_rearm_missing')
if any(x in mobile_title_watched_instrumentation for x in [
    'android.permission.INTERNET', 'java.net.', 'http://', 'https://',
    'ContentResolver', 'AccountManager', 'getAuthKey', 'System.getenv',
    'Log.d(', 'takeScreenshot', 'UiAutomation', 'writeBytes', 'outputStream'
]):
    fail.append('synthetic_mobile_title_watched_instrumentation_forbidden_surface')
if not all(x in java_text for x in [
    'boundedStoryOrderRuntimeStatusForInstrumentation()',
    'storyOrderToggle.parent !== controls',
    'storyOrderSummary.parent !== controls',
    'val readbackIds = watchedHost.watchedIds().toSet()',
    'it.size <= STORY_CANONICAL.size && canonicalIds.containsAll(it)',
    'watchedIds.contains(it.id)',
    'Markers reflect canonical local watched readback only.',
    'Watched markers held because local readback left the canonical ID set.',
    'No player, account or production watched-state binding.',
    'outcome == NativeTvTitleWatchedOutcome.APPLIED',
    'Story Order markers refreshed from canonical local watched readback.',
    'it.length <= 4_096'
]):
    fail.append('synthetic_story_order_bounded_status_surface_missing')
if not all(x in story_order_instrumentation for x in [
    'class CompanionTvStoryOrderInstrumentationTest',
    '@RunWith(AndroidJUnit4::class)',
    'ActivityScenario.launch(CompanionTvActivity::class.java)',
    'sendKeyDownUpSync(KeyEvent.KEYCODE_DPAD_DOWN)',
    'candidate.hasFocus()',
    'sendKeyDownUpSync(KeyEvent.KEYCODE_DPAD_CENTER)',
    'boundedStoryOrderRuntimeStatusForInstrumentation()',
    'testDpadCenterSelectsStoryOrderAndAdvancesByStableIdOnApi30',
    'testFrameworkClicksSelectStoryOrderAndAdvanceByStableIdOnApi30',
    'toggleClicked = toggle.performClick()',
    'nextClicked = next.performClick()',
    'Presentation: Canonical',
    'Presentation: Story Order',
    'Next Story item (local metadata only)',
    'local:mobile-watched:1:1',
    'local:mobile-watched:0:2',
    'local:mobile-watched:1:2',
    'local:mobile-watched:1:3',
    'local:mobile-watched:0:99',
    'assertNoWatchedMarkers(canonical, shouldContainAncillary = true)',
    'assertNoWatchedMarkers(selected, shouldContainAncillary = false)',
    'assertNoWatchedMarkers(advanced, shouldContainAncillary = false)',
    'local:mobile-watched:0:2 [S0 E2] • Watched',
    'local:mobile-watched:1:2 [S1 E2] • Watched',
    'local:mobile-watched:1:3 [S1 E3] • Watched',
    'Resolved the original canonical object by stable ID.'
]):
    fail.append('synthetic_story_order_api30_instrumentation_missing')
if any(x in story_order_instrumentation for x in [
    'android.permission.INTERNET', 'java.net.', 'http://', 'https://',
    'ContentResolver', 'AccountManager', 'getAuthKey', 'System.getenv',
    'Log.d(', 'takeScreenshot', 'UiAutomation', 'writeBytes', 'outputStream'
]):
    fail.append('synthetic_story_order_instrumentation_forbidden_surface')
if not all(x in story_order_instrumentation for x in [
    'awaitStableVisibleWindowFocus(5_000L)',
    'root.isShown && root.hasWindowFocus() &&',
    'focusedView?.isShown == true',
    'System.identityHashCode(focusedView)',
    'now - stableSince >= STABLE_WINDOW_FOCUS_MILLIS',
    'STABLE_WINDOW_FOCUS_MILLIS = 500L',
    'SystemClock.sleep(FOCUS_POLL_MILLIS)',
    'SystemClock.sleep(REMOTE_MOVE_SETTLE_MILLIS)',
    'awaitRemoteFocus(CANONICAL_LABEL, 64)'
]):
    fail.append('synthetic_story_order_visible_window_focus_gate_missing')
if not all(x in mobile_story_order_instrumentation for x in [
    'class MobileStoryOrderInstrumentationTest',
    '@RunWith(AndroidJUnit4::class)',
    'ActivityScenario.launch(MobileStoryOrderLabActivity::class.java)',
    'testFrameworkClickSwitchesMobileStoryOrderAndSelectsOriginalStableIdOnApi30',
    'exactButton.performClick()',
    'Show season order',
    'Show story order',
    'S0 E2  Narrative special',
    'local:mobile-watched:0:2',
    'local:mobile-watched:0:99',
    'Selection resolved the original synthetic canonical object by stable ID.',
    '• Watched',
    'filter { it.length <= 2_048 }'
]):
    fail.append('synthetic_mobile_story_order_api30_instrumentation_missing')
if not all(x in mobile_title_watched_instrumentation for x in [
    'assertStoryMarkers(',
    'S1 E3  Episode three (future)',
    'row!!.contains(WATCHED_MARKER) == expectedWatched.contains(id)'
]):
    fail.append('synthetic_mobile_title_story_order_refresh_api30_missing')
if any(x in mobile_story_order_instrumentation for x in [
    'android.permission.INTERNET', 'java.net.', 'http://', 'https://',
    'ContentResolver', 'AccountManager', 'getAuthKey', 'System.getenv',
    'Log.d(', 'takeScreenshot', 'UiAutomation', 'writeBytes', 'outputStream'
]):
    fail.append('synthetic_mobile_story_order_instrumentation_forbidden_surface')
if not all(x in companion_text_entry for x in [
    'companionInputAttemptId', 'deliveryAttemptId', 'resultsAttemptId',
    'REQUIRE_SOURCE_BOUND_ACCEPTANCE_RECEIPT',
    'DELIVERY_OBSERVED_RECEIPT_REQUIRED', 'ACCEPTANCE_NOT_BOUND_TO_CURRENT_INPUT',
    'isPeriodicPlaceholder'
]) or 'action = "ACCEPT_COMPANION_TEXT_ENTRY"' in companion_text_entry:
    fail.append('native_companion_planner_receipt_separation_missing')
if not all(x in companion_acceptance for x in [
    'receipt.schemaVersion != 3', 'companionInputAttemptId',
    'observationStartedAt', 'observationCompletedAt',
    'MAX_OBSERVATION_DURATION_MILLIS', 'parseCanonicalMillis',
    'SOURCE_BOUND_ACCEPTANCE_RECEIPT_ACCEPTED'
]):
    fail.append('native_companion_schema3_interval_binding_missing')
if not all(x in companion_acceptance_adapter for x in [
    '"companionInputAttemptId"', '"observationStartedAt"',
    '"observationCompletedAt"', 'copy.keys != keys'
]):
    fail.append('native_companion_closed_wire_schema_stale')
if not all(x in companion_acceptance_session for x in [
    'SESSION_OBSERVATION_PRECEDES_REQUEST',
    'decision.validation.observationStartedAt', 'consumed = true'
]):
    fail.append('native_companion_session_interval_or_replay_gate_missing')
if any(x in companion_text_entry+companion_acceptance+companion_acceptance_adapter+companion_acceptance_session for x in [
    'AudioRecord', 'RECORD_AUDIO', 'startActivity(', 'sendBroadcast(',
    'Settings.Secure', 'Runtime.getRuntime().exec', 'http://', 'https://'
]):
    fail.append('native_companion_contract_gained_device_or_network_side_effect')
if any(x in java_text+synthetic_fixtures+synthetic_fixtures_test+synthetic_cue_observer+synthetic_cue_observer_test+synthetic_track_observer+synthetic_track_observer_test+synthetic_playback_evidence+synthetic_playback_evidence_test+synthetic_preference_evidence+synthetic_preference_evidence_test+synthetic_render_pipeline+synthetic_render_pipeline_test+synthetic_window_pixels+synthetic_window_pixels_test+synthetic_window_pixel_lease+synthetic_window_pixel_lease_test+synthetic_window_pixel_instrumentation+native_subtitle_provenance+native_subtitle_provenance_test+native_subtitle_store+native_subtitle_store_test+native_subtitle_codec+native_subtitle_codec_test+android_subtitle_storage+android_subtitle_storage_test+subtitle_digest_source+subtitle_digest_source_test+android_subtitle_store_owner+android_subtitle_store_owner_test+android_subtitle_choice_session+android_subtitle_choice_session_test+android_subtitle_choice_transaction+android_subtitle_choice_transaction_test+android_subtitle_choice_widget_controller+android_subtitle_choice_widget_controller_test+android_subtitle_choice_widget_port+android_subtitle_choice_screen_owner+android_subtitle_choice_screen_owner_test+synthetic_subtitle_host+synthetic_subtitle_host_test+persistent_synthetic_subtitle_host+persistent_synthetic_subtitle_host_test+persistent_synthetic_subtitle_screen_owner+persistent_synthetic_subtitle_screen_owner_test+native_subtitle_playback_actuator+native_subtitle_playback_actuator_test+media3_subtitle_playback_adapter+media3_subtitle_playback_adapter_test+story+mobile_story+mobile_story_host+android_mobile_story_widget_port+android_mobile_story_screen_owner+mobile_story_activity+classifier+media3_intake+media3_retry_actuator+recovery+actuator+ports+episode+title_watched_menu+mobile_title_watched_menu+mobile_title_host_binding+tv_title_host_binding+tv_title_widget_controller+android_tv_title_widget_port+mobile_title_widget_controller+android_mobile_title_widget_port+title_watched_view_port_relay+android_title_watched_screen_owners+canonical_watched_account_adapter+synthetic_watched_host+synthetic_watched_host_test for x in ['datastorePut','datastoreDelete','http://','https://','getAuthKey','System.getenv','Log.d(']):
    fail.append('account_network_or_credential_surface')
print(json.dumps({'ok':not fail,'checks':545,'issues':fail,'tested_bridge_sha256':CHECKSUM,
                  'production_package':'com.stremio.one','candidate_package':'org.thiajay.stremiotvcompanion'},indent=2))
sys.exit(1 if fail else 0)


