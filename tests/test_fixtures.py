"""Check text-format fixtures against the compiled schemas: positives convert, negatives are rejected."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"
BUF = os.environ.get("BUF", "buf")
TIMEOUT_SECONDS = 60
LARGE_ACCOUNT_ID_JSON = '"9007199254740993"'
SCHEDULED_AT_UTC_JSON = '"2026-11-29T00:00:00.123456Z"'

ENQUEUE_MESSAGE_REQUEST = "elwark.identity.messaging.v1.EnqueueMessageRequest"
ENQUEUE_MESSAGE_RESPONSE = "elwark.identity.messaging.v1.EnqueueMessageResponse"
GET_MESSAGE_STATUS_RESPONSE = "elwark.identity.messaging.v1.GetMessageStatusResponse"
ACCOUNT_EVENT = "elwark.identity.events.v1.AccountEvent"
GET_ACCESS_CONTEXT_RESPONSE = "elwark.identity.security.v1.GetAccessContextResponse"
REPLACE_ACCOUNT_ROLES_REQUEST = "elwark.identity.admin.v1.ReplaceAccountRolesRequest"
GET_ACCOUNT_ROLES_RESPONSE = "elwark.identity.admin.v1.GetAccountRolesResponse"
MESSAGE_REQUEST_SUMMARY = "elwark.identity.admin.v1.MessageRequestSummary"
QUEUE_OVERVIEW_RESPONSE = "elwark.identity.admin.v1.GetMessageQueueOverviewResponse"
LIST_ACCOUNTS_REQUEST = "elwark.identity.admin.v1.ListAccountsRequest"
LICENSE_SUMMARY = "elwark.folio.admin.v1.LicenseSummary"
ISSUE_GIFT_REQUEST = "elwark.folio.admin.v1.IssueGiftRequest"
LIST_LICENSES_REQUEST = "elwark.folio.admin.v1.ListLicensesRequest"
LICENSE_DEVICE_SUMMARY = "elwark.folio.admin.v1.LicenseDeviceSummary"
GET_OVERVIEW_RESPONSE = "elwark.folio.admin.v1.GetOverviewResponse"
FEATURE_FLAG = "elwark.folio.admin.v1.FeatureFlag"
PRODUCT = "elwark.folio.admin.v1.Product"
RELEASE_DETAILS = "elwark.folio.admin.v1.ReleaseDetails"
PREVIEW_FEATURE_ACCESS_REQUEST = "elwark.folio.admin.v1.PreviewFeatureAccessRequest"
REMOVED_PRICE = "elwark.folio.admin.v1.Price"
REMOVED_STAFF_GRANT = "elwark.identity.admin.v1.StaffGrant"
REMOVED_MEMBERSHIP_SUMMARY = "elwark.identity.accounts.v1.MembershipSummary"
REMOVED_CANCEL_MESSAGE_REQUEST = "elwark.identity.messaging.v1.CancelMessageRequest"


@unittest.skipUnless(shutil.which(BUF), "Buf CLI is required for fixture tests")
class FixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory(prefix="elwark-fixtures-")
        cls.image = Path(cls.directory.name) / "image.binpb"
        subprocess.run([BUF, "build", "-o", str(cls.image), "--as-file-descriptor-set"],
                       cwd=ROOT, check=True, capture_output=True, text=True, timeout=TIMEOUT_SECONDS)

    @classmethod
    def tearDownClass(cls):
        cls.directory.cleanup()

    def convert(self, message, kind, case, target):
        source = FIXTURES / message / kind / (case + ".txtpb")
        self.assertTrue(source.is_file(), "Fixture is missing: " + str(source))
        output = Path(self.directory.name) / (message + "." + kind + "." + case + "." + target)

        return subprocess.run([BUF, "convert", str(self.image), "--type", message, "--from", str(source), "--to", str(output)],
                              cwd=ROOT, capture_output=True, text=True, timeout=TIMEOUT_SECONDS), output

    def assertAccepted(self, message, case):
        result, _ = self.convert(message, "positive", case, "binpb")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def assertRejected(self, message, case):
        result, _ = self.convert(message, "negative", case, "binpb")
        self.assertNotEqual(result.returncode, 0, "The negative fixture was accepted: " + case)

    def test_enqueue_message_request_large_account_id_stays_decimal_string(self):
        result, output = self.convert(ENQUEUE_MESSAGE_REQUEST, "positive", "email_with_html_and_scheduled_at_nanos", "json")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(LARGE_ACCOUNT_ID_JSON, output.read_text())

    def test_enqueue_message_request_scheduled_at_is_utc_timestamp(self):
        result, output = self.convert(ENQUEUE_MESSAGE_REQUEST, "positive", "email_with_html_and_scheduled_at_nanos", "json")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(SCHEDULED_AT_UTC_JSON, output.read_text())

    def test_enqueue_message_request_email_with_html_and_scheduled_at_nanos_is_accepted(self):
        self.assertAccepted(ENQUEUE_MESSAGE_REQUEST, "email_with_html_and_scheduled_at_nanos")

    def test_enqueue_message_request_email_without_html_is_accepted(self):
        self.assertAccepted(ENQUEUE_MESSAGE_REQUEST, "email_without_html")

    def test_enqueue_message_request_scheduled_at_absent_is_accepted(self):
        self.assertAccepted(ENQUEUE_MESSAGE_REQUEST, "scheduled_at_absent")

    def test_enqueue_message_request_content_absent_is_accepted(self):
        self.assertAccepted(ENQUEUE_MESSAGE_REQUEST, "content_absent")

    def test_enqueue_message_request_account_id_as_number_is_rejected(self):
        self.assertRejected(ENQUEUE_MESSAGE_REQUEST, "account_id_as_number")

    def test_enqueue_message_request_removed_source_message_id_is_rejected(self):
        self.assertRejected(ENQUEUE_MESSAGE_REQUEST, "removed_source_message_id")

    def test_enqueue_message_request_removed_channel_code_is_rejected(self):
        self.assertRejected(ENQUEUE_MESSAGE_REQUEST, "removed_channel_code")

    def test_enqueue_message_request_scheduled_at_as_string_is_rejected(self):
        self.assertRejected(ENQUEUE_MESSAGE_REQUEST, "scheduled_at_as_string")

    def test_enqueue_message_request_removed_business_payload_is_rejected(self):
        self.assertRejected(ENQUEUE_MESSAGE_REQUEST, "removed_business_payload")

    def test_enqueue_message_response_pending_replayed_is_accepted(self):
        self.assertAccepted(ENQUEUE_MESSAGE_RESPONSE, "pending_replayed")

    def test_enqueue_message_response_removed_expires_at_is_rejected(self):
        self.assertRejected(ENQUEUE_MESSAGE_RESPONSE, "removed_expires_at")

    def test_get_message_status_response_sent_is_accepted(self):
        self.assertAccepted(GET_MESSAGE_STATUS_RESPONSE, "sent")

    def test_get_message_status_response_not_found_is_accepted(self):
        self.assertAccepted(GET_MESSAGE_STATUS_RESPONSE, "not_found")

    def test_get_message_status_response_unknown_status_number_is_accepted(self):
        self.assertAccepted(GET_MESSAGE_STATUS_RESPONSE, "unknown_status_number")

    def test_get_message_status_response_unknown_status_name_is_rejected(self):
        self.assertRejected(GET_MESSAGE_STATUS_RESPONSE, "unknown_status_name")

    def test_get_message_status_response_removed_cancelled_status_is_rejected(self):
        self.assertRejected(GET_MESSAGE_STATUS_RESPONSE, "removed_cancelled_status")

    def test_account_event_account_deleted_is_accepted(self):
        self.assertAccepted(ACCOUNT_EVENT, "account_deleted")

    def test_account_event_event_absent_is_accepted(self):
        self.assertAccepted(ACCOUNT_EVENT, "event_absent")

    def test_account_event_two_event_cases_is_rejected(self):
        self.assertRejected(ACCOUNT_EVENT, "two_event_cases")

    def test_account_event_removed_staff_grant_changed_is_rejected(self):
        self.assertRejected(ACCOUNT_EVENT, "removed_staff_grant_changed")

    def test_get_access_context_response_admitted_is_accepted(self):
        self.assertAccepted(GET_ACCESS_CONTEXT_RESPONSE, "admitted")

    def test_get_access_context_response_denied_with_error_code_is_accepted(self):
        self.assertAccepted(GET_ACCESS_CONTEXT_RESPONSE, "denied_with_error_code")

    def test_get_access_context_response_removed_permissions_revision_is_rejected(self):
        self.assertRejected(GET_ACCESS_CONTEXT_RESPONSE, "removed_permissions_revision")

    def test_get_access_context_response_user_verified_at_as_string_is_rejected(self):
        self.assertRejected(GET_ACCESS_CONTEXT_RESPONSE, "user_verified_at_as_string")

    def test_replace_account_roles_request_owner_and_viewer_roles_is_accepted(self):
        self.assertAccepted(REPLACE_ACCOUNT_ROLES_REQUEST, "owner_and_viewer_roles")

    def test_replace_account_roles_request_empty_roles_is_accepted(self):
        self.assertAccepted(REPLACE_ACCOUNT_ROLES_REQUEST, "empty_roles")

    def test_replace_account_roles_request_removed_application_id_is_rejected(self):
        self.assertRejected(REPLACE_ACCOUNT_ROLES_REQUEST, "removed_application_id")

    def test_replace_account_roles_request_removed_grant_id_is_rejected(self):
        self.assertRejected(REPLACE_ACCOUNT_ROLES_REQUEST, "removed_grant_id")

    def test_get_account_roles_response_roles_with_large_account_id_is_accepted(self):
        self.assertAccepted(GET_ACCOUNT_ROLES_RESPONSE, "roles_with_large_account_id")

    def test_get_account_roles_response_roles_as_number_is_rejected(self):
        self.assertRejected(GET_ACCOUNT_ROLES_RESPONSE, "roles_as_number")

    def test_message_request_summary_pending_with_attempts_is_accepted(self):
        self.assertAccepted(MESSAGE_REQUEST_SUMMARY, "pending_with_attempts")

    def test_message_request_summary_unknown_status_number_is_accepted(self):
        self.assertAccepted(MESSAGE_REQUEST_SUMMARY, "unknown_status_number")

    def test_message_request_summary_removed_message_type_is_rejected(self):
        self.assertRejected(MESSAGE_REQUEST_SUMMARY, "removed_message_type")

    def test_queue_overview_response_queue_counters_is_accepted(self):
        self.assertAccepted(QUEUE_OVERVIEW_RESPONSE, "queue_counters")

    def test_queue_overview_response_removed_unknown_is_rejected(self):
        self.assertRejected(QUEUE_OVERVIEW_RESPONSE, "removed_unknown")

    def test_list_accounts_request_state_filter_is_accepted(self):
        self.assertAccepted(LIST_ACCOUNTS_REQUEST, "state_filter")

    def test_list_accounts_request_removed_application_id_is_rejected(self):
        self.assertRejected(LIST_ACCOUNTS_REQUEST, "removed_application_id")

    def test_license_summary_gift_issued_by_large_account_id_is_accepted(self):
        self.assertAccepted(LICENSE_SUMMARY, "gift_issued_by_large_account_id")

    def test_license_summary_unknown_kind_number_is_accepted(self):
        self.assertAccepted(LICENSE_SUMMARY, "unknown_kind_number")

    def test_license_summary_unknown_kind_name_is_rejected(self):
        self.assertRejected(LICENSE_SUMMARY, "unknown_kind_name")

    def test_license_summary_removed_source_is_rejected(self):
        self.assertRejected(LICENSE_SUMMARY, "removed_source")

    def test_issue_gift_request_gift_to_existing_account_is_accepted(self):
        self.assertAccepted(ISSUE_GIFT_REQUEST, "gift_to_existing_account")

    def test_issue_gift_request_removed_recipient_email_is_rejected(self):
        self.assertRejected(ISSUE_GIFT_REQUEST, "removed_recipient_email")

    def test_list_licenses_request_account_and_kind_filter_is_accepted(self):
        self.assertAccepted(LIST_LICENSES_REQUEST, "account_and_kind_filter")

    def test_list_licenses_request_removed_source_filter_is_rejected(self):
        self.assertRejected(LIST_LICENSES_REQUEST, "removed_source_filter")

    def test_license_device_summary_secure_enclave_device_is_accepted(self):
        self.assertAccepted(LICENSE_DEVICE_SUMMARY, "secure_enclave_device")

    def test_license_device_summary_unknown_key_protection_number_is_accepted(self):
        self.assertAccepted(LICENSE_DEVICE_SUMMARY, "unknown_key_protection_number")

    def test_license_device_summary_unknown_key_protection_name_is_rejected(self):
        self.assertRejected(LICENSE_DEVICE_SUMMARY, "unknown_key_protection_name")

    def test_license_device_summary_removed_machine_label_is_rejected(self):
        self.assertRejected(LICENSE_DEVICE_SUMMARY, "removed_machine_label")

    def test_get_overview_response_with_version_stats_is_accepted(self):
        self.assertAccepted(GET_OVERVIEW_RESPONSE, "with_version_stats")

    def test_get_overview_response_removed_pending_orders_is_rejected(self):
        self.assertRejected(GET_OVERVIEW_RESPONSE, "removed_pending_orders")

    def test_feature_flag_with_channels_is_accepted(self):
        self.assertAccepted(FEATURE_FLAG, "with_channels")

    def test_feature_flag_channels_not_string_is_rejected(self):
        self.assertRejected(FEATURE_FLAG, "channels_not_string")

    def test_product_seats_without_currency_is_accepted(self):
        self.assertAccepted(PRODUCT, "seats_without_currency")

    def test_product_removed_default_currency_is_rejected(self):
        self.assertRejected(PRODUCT, "removed_default_currency")

    def test_release_details_release_with_artifact_is_accepted(self):
        self.assertAccepted(RELEASE_DETAILS, "release_with_artifact")

    def test_release_details_removed_registrations_is_rejected(self):
        self.assertRejected(RELEASE_DETAILS, "removed_registrations")

    def test_preview_feature_access_request_version_and_channel_is_accepted(self):
        self.assertAccepted(PREVIEW_FEATURE_ACCESS_REQUEST, "version_and_channel")

    def test_preview_feature_access_request_removed_registered_build_id_is_rejected(self):
        self.assertRejected(PREVIEW_FEATURE_ACCESS_REQUEST, "removed_registered_build_id")

    def test_removed_price_is_rejected_as_unknown_type(self):
        self.assertRejected(REMOVED_PRICE, "removed_message_type")

    def test_removed_staff_grant_is_rejected_as_unknown_type(self):
        self.assertRejected(REMOVED_STAFF_GRANT, "removed_message_type")

    def test_removed_membership_summary_is_rejected_as_unknown_type(self):
        self.assertRejected(REMOVED_MEMBERSHIP_SUMMARY, "removed_message_type")

    def test_removed_cancel_message_request_is_rejected_as_unknown_type(self):
        self.assertRejected(REMOVED_CANCEL_MESSAGE_REQUEST, "removed_message_type")


if __name__ == "__main__":
    unittest.main()
