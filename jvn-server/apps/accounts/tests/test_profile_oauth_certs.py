from unittest.mock import patch
from django.contrib.auth.tokens import default_token_generator
from django.core import mail
from django.test import TestCase, override_settings
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework import status
from rest_framework.test import APIClient

from accounts.models import Account, Company
from applications.tests.utils import (
    TEST_CACHES_SETTING,
    make_account,
    make_company,
    make_seeker,
)


@override_settings(
    CACHES=TEST_CACHES_SETTING,
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
)
class TestAccountsProfileOAuthAndCerts(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = make_account(role=Account.ROLE_CHOICES.ADMIN)
        self.seeker = make_seeker()
        self.company = make_company(verification_level=1)

    def test_profile_get_and_update_seeker_and_company(self):
        # Seeker GET & PATCH
        self.client.force_authenticate(user=self.seeker.account)
        res_get = self.client.get("/api/accounts/profile/")
        self.assertEqual(res_get.status_code, status.HTTP_200_OK)

        res_patch = self.client.patch(
            "/api/accounts/profile/",
            {"name": "Nguyen Van Updated", "tel": "0987654321"},
            format="json",
        )
        self.assertEqual(res_patch.status_code, status.HTTP_200_OK)
        self.seeker.account.refresh_from_db()
        self.assertEqual(self.seeker.account.name, "Nguyen Van Updated")

        # Company PATCH
        self.client.force_authenticate(user=self.company.account)
        res_comp = self.client.patch(
            "/api/accounts/profile/",
            {"name": "Updated Corp", "description": "Mo ta moi", "industry": "IT"},
            format="json",
        )
        self.assertEqual(res_comp.status_code, status.HTTP_200_OK)
        self.company.refresh_from_db()
        self.assertEqual(self.company.description, "Mo ta moi")

    def test_change_forgot_and_reset_password(self):
        self.client.force_authenticate(user=self.seeker.account)
        # Wrong old password
        res_bad = self.client.post(
            "/api/accounts/password/change/",
            {
                "old_password": "wrong",
                "new_password": "NewPassword123!",
                "confirm_new_password": "NewPassword123!",
            },
            format="json",
        )
        self.assertEqual(res_bad.status_code, status.HTTP_400_BAD_REQUEST)

        # Valid password change
        res_ok = self.client.post(
            "/api/accounts/password/change/",
            {
                "old_password": "password123",
                "new_password": "NewPassword123!",
                "confirm_new_password": "NewPassword123!",
            },
            format="json",
        )
        self.assertEqual(res_ok.status_code, status.HTTP_200_OK)

        # Forgot password sends email
        mail.outbox.clear()
        self.client.force_authenticate(user=None)
        res_forgot = self.client.post(
            "/api/accounts/password/forgot/",
            {"email": self.seeker.account.email},
            format="json",
        )
        self.assertEqual(res_forgot.status_code, status.HTTP_200_OK)
        self.assertEqual(len(mail.outbox), 1)

        # Reset password with valid uid & token
        self.seeker.account.refresh_from_db()
        uid = urlsafe_base64_encode(force_bytes(self.seeker.account.pk))
        token = default_token_generator.make_token(self.seeker.account)
        res_reset = self.client.post(
            "/api/accounts/password/reset/",
            {
                "uid": uid,
                "token": token,
                "new_password": "ResetPassword123!",
                "confirm_new_password": "ResetPassword123!",
            },
            format="json",
        )
        self.assertEqual(res_reset.status_code, status.HTTP_200_OK)
        self.seeker.account.refresh_from_db()
        self.assertTrue(self.seeker.account.check_password("ResetPassword123!"))

        # Invalid uid/token fails cleanly
        res_bad_reset = self.client.post(
            "/api/accounts/password/reset/",
            {
                "uid": "baduid",
                "token": "badtoken",
                "new_password": "ResetPassword123!",
                "confirm_new_password": "ResetPassword123!",
            },
            format="json",
        )
        self.assertEqual(res_bad_reset.status_code, status.HTTP_400_BAD_REQUEST)

    @patch("accounts.services.id_token.verify_oauth2_token")
    def test_google_login_new_existing_wrong_role_and_invalid_token(self, mock_verify):
        # 1. Invalid token
        mock_verify.side_effect = ValueError("Invalid token")
        res_inv = self.client.post(
            "/api/accounts/google-login/",
            {"google_token": "bad", "role": "SEEKER"},
            format="json",
        )
        self.assertEqual(res_inv.status_code, status.HTTP_400_BAD_REQUEST)

        # 2. New seeker via Google
        mock_verify.side_effect = None
        mock_verify.return_value = {
            "email": "google_seeker@example.com",
            "name": "Google Seeker",
            "email_verified": True,
        }
        res_new = self.client.post(
            "/api/accounts/google-login/",
            {"google_token": "valid_token", "role": "SEEKER"},
            format="json",
        )
        self.assertEqual(res_new.status_code, status.HTTP_200_OK)
        self.assertIn("access", res_new.data)

        # 3. Same email trying to login as COMPANY -> rejected
        res_conflict = self.client.post(
            "/api/accounts/google-login/",
            {"google_token": "valid_token", "role": "COMPANY"},
            format="json",
        )
        self.assertEqual(res_conflict.status_code, status.HTTP_400_BAD_REQUEST)

        # 4. New company via Google
        mock_verify.return_value = {
            "email": "google_comp@example.com",
            "name": "Google Corp",
            "email_verified": False,
        }
        res_comp = self.client.post(
            "/api/accounts/google-login/",
            {"google_token": "valid_token_2", "role": "COMPANY"},
            format="json",
        )
        self.assertEqual(res_comp.status_code, status.HTTP_200_OK)

    @patch("celery.app.task.Task.delay")
    def test_admin_business_cert_list_approve_reject_and_admin_account_list(self, _mock_delay):
        c_reject = make_company(verification_level=1)
        self.client.force_authenticate(user=self.admin)

        # List pending business certs
        res_list = self.client.get("/api/accounts/business-cert/?status=PENDING")
        self.assertEqual(res_list.status_code, status.HTTP_200_OK)

        # Approve self.company
        res_app = self.client.post(f"/api/accounts/business-cert/{self.company.pk}/approve/")
        self.assertEqual(res_app.status_code, status.HTTP_200_OK)
        self.company.refresh_from_db()
        self.assertEqual(self.company.business_cert_status, Company.CertStatus.APPROVED)

        # Approving already-approved cert fails
        res_app_again = self.client.post(f"/api/accounts/business-cert/{self.company.pk}/approve/")
        self.assertEqual(res_app_again.status_code, status.HTTP_400_BAD_REQUEST)

        # Reject c_reject
        res_rej = self.client.post(
            f"/api/accounts/business-cert/{c_reject.pk}/reject/",
            {"reason": "Ảnh GPKD bị mờ"},
            format="json",
        )
        self.assertEqual(res_rej.status_code, status.HTTP_200_OK)
        c_reject.refresh_from_db()
        self.assertEqual(c_reject.business_cert_status, Company.CertStatus.REJECTED)

        # Admin account list with filters
        res_accs = self.client.get("/api/accounts/admin-list/?role=COMPANY")
        self.assertEqual(res_accs.status_code, status.HTTP_200_OK)
