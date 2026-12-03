from unittest.mock import patch
from django.test import TestCase, override_settings
from rest_framework import status
from rest_framework.exceptions import NotAuthenticated, ValidationError
from rest_framework.test import APIClient

from accounts.models import Account, AccountLockHistory, Follow
from accounts.services import (
    approve_business_certificate,
    create_user_service,
    google_login_service,
    lock_seeker_service,
    login_service,
    logout,
    reject_business_certificate,
    submit_business_certificate,
    unlock_seeker_service,
)
from accounts.tasks import send_verification_email_task
from applications.models import Application
from applications.tasks import send_application_status_email_task
from applications.tests.utils import (
    TEST_CACHES_SETTING,
    make_account,
    make_company,
    make_cv,
    make_job,
    make_seeker,
)
from core.exceptions import custom_exception_handler
from core.validator import check_job_content, validate_strong_password
from jobs.models import Category, JobPost, SavedJob
from jobs.selectors import is_saved_selector, public_read_post_service
from jobs.services import approve_category_service, deny_category_service, reject_job_post_service
from notifications.models import Notification
from notifications.tasks import send_notification_email_task
from reports.models import Report
from resumes.models import Tag


@override_settings(CACHES=TEST_CACHES_SETTING)
class TestEdgeCasesAndModelStrings(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = make_account(role=Account.ROLE_CHOICES.ADMIN)
        self.company = make_company(name="Edge Corp", verification_level=2, province="Ha Noi", ward="Cau Giay")
        self.seeker = make_seeker()
        self.cat_parent = Category.objects.create(title="IT", status=Category.Status.APPROVED, created_by=self.admin)
        self.cat_leaf = Category.objects.create(
            title="QA", parent=self.cat_parent, status=Category.Status.APPROVED, created_by=self.admin
        )
        self.tag = Tag.objects.create(tag_name="Pytest")
        self.job = make_job(company=self.company, status=JobPost.STATUS.PUBLISH, level="JUNIOR", type=JobPost.TYPE.FULLTIME)
        self.job.category.add(self.cat_leaf)
        self.cv = make_cv(seeker=self.seeker)

    def test_all_model_str_representations(self):
        follow = Follow.objects.create(job_seeker=self.seeker, company=self.company)
        saved = SavedJob.objects.create(job_seeker=self.seeker, job_post=self.job)
        app = Application.objects.create(applicant=self.seeker, job_post=self.job, cv=self.cv)
        notif = Notification.objects.create(recipient=self.seeker.account, message="Hello", link="/")
        report = Report.objects.create(
            reporter=self.seeker.account, target_type=Report.TargetType.JOB_POST, job_post=self.job, reason="Spam"
        )
        lock_hist = AccountLockHistory.objects.create(
            account=self.seeker.account, action=AccountLockHistory.Action.LOCKED, reason="Test", performed_by=self.admin
        )

        for obj in [
            self.admin,
            self.company,
            self.seeker,
            follow,
            lock_hist,
            self.tag,
            self.cv,
            self.cat_leaf,
            self.job,
            saved,
            app,
            notif,
            report,
        ]:
            self.assertTrue(len(str(obj)) > 0)

    def test_accounts_service_edge_cases(self):
        with self.assertRaises(ValueError):
            create_user_service(email="badrole@example.com", password="Password123!", role="INVALID", name="X")

        inactive = make_account(is_active=False)
        with self.assertRaises(ValueError):
            login_service(email=inactive.email, password="password123")

        with self.assertRaises(ValidationError):
            logout(data={"refresh": "invalid.token.here"})

        with patch("accounts.services.id_token.verify_oauth2_token", return_value={"name": "NoEmail"}):
            with self.assertRaises(ValidationError):
                google_login_service(google_token="t", role="SEEKER")

        with patch("accounts.services.id_token.verify_oauth2_token", return_value={"email": "newg@example.com", "name": "G"}):
            with self.assertRaises(ValidationError):
                google_login_service(google_token="t", role="")
            with self.assertRaises(ValidationError):
                google_login_service(google_token="t", role="ADMIN")

        with patch("accounts.services.id_token.verify_oauth2_token", return_value={"email": inactive.email, "name": "I"}):
            with self.assertRaises(ValidationError):
                google_login_service(google_token="t", role="SEEKER")

        # Non-admin cannot approve/reject cert or lock/unlock seeker
        with self.assertRaises(Exception):
            approve_business_certificate(user=self.seeker.account, company_id=self.company.pk)
        with self.assertRaises(Exception):
            reject_business_certificate(user=self.seeker.account, company_id=self.company.pk, reason="x")
        with self.assertRaises(Exception):
            lock_seeker_service(admin_user=self.seeker.account, target_account_id=self.seeker.account_id, reason="x")
        with self.assertRaises(Exception):
            unlock_seeker_service(admin_user=self.seeker.account, target_account_id=self.seeker.account_id)

    def test_jobs_selectors_and_services_edge_cases(self):
        # Full filter combination on public_read_post_service
        qs = public_read_post_service(
            filters={
                "keyword": "Senior",
                "locations": ["Ha Noi"],
                "company_id": self.company.account_id,
                "salary_min": 10000000,
                "salary_max": 40000000,
                "level": "JUNIOR",
                "type": JobPost.TYPE.FULLTIME,
                "category_ids": [self.cat_parent.id],
            }
        )
        self.assertEqual(qs.count(), 1)
        self.assertFalse(is_saved_selector(user=self.company.account, job_post_id=self.job.id))

        # Non-admin permission guards
        with self.assertRaises(Exception):
            deny_category_service(user=self.company.account, category_id=self.cat_leaf.id, reason="x")
        with self.assertRaises(Exception):
            approve_category_service(user=self.company.account, category_id=self.cat_leaf.id)
        with self.assertRaises(Exception):
            reject_job_post_service(user=self.company.account, job_post_id=self.job.id, reason="x")

    def test_validators_exception_handler_and_celery_retry_paths(self):
        with self.assertRaises(Exception):
            validate_strong_password("short")
        is_bad, _ = check_job_content("Title", "Qua ngan")
        self.assertTrue(is_bad)

        resp_401 = custom_exception_handler(NotAuthenticated(), {})
        self.assertEqual(resp_401.status_code, 401)

        # Celery retry paths when email sending raises an exception
        app = Application.objects.create(
            applicant=self.seeker, job_post=self.job, cv=self.cv, status=Application.Status.HIRED
        )
        notif = Notification.objects.create(recipient=self.seeker.account, message="Retry test", link="/")

        with patch("applications.email.send_application_status_email", side_effect=RuntimeError("SMTP down")):
            with self.assertRaises(Exception):
                send_application_status_email_task.run(app.id)

        with patch("notifications.tasks.send_mail", side_effect=RuntimeError("SMTP down")):
            with self.assertRaises(Exception):
                send_notification_email_task.run(notif.id)

        with patch("accounts.tasks.EmailMessage.send", side_effect=RuntimeError("SMTP down")):
            with self.assertRaises(Exception):
                send_verification_email_task.run("a@b.com", "A", "http://jvn.com")
