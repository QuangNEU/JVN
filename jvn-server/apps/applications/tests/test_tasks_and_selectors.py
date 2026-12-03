from unittest.mock import patch
from django.core import mail
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework import status
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.test import APIClient

from accounts.models import Account
from accounts.tasks import send_verification_email_task
from applications.email import send_application_status_email
from applications.models import Application
from applications.selectors import get_applied_job_ids_selector, is_applied_selector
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
from core.validator import validate_html_tag, validate_tel
from jobs.models import JobPost
from notifications.models import Notification
from notifications.tasks import send_massive_notification_task, send_notification_email_task


@override_settings(
    CACHES=TEST_CACHES_SETTING,
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    DEFAULT_FROM_EMAIL="noreply@jvn.com",
)
class TestTasksEmailsAndSelectors(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.company = make_company(name="Tech Corp", verification_level=2)
        self.seeker = make_seeker()
        self.job = make_job(company=self.company, status=JobPost.STATUS.PUBLISH)
        self.cv = make_cv(seeker=self.seeker)
        self.app = Application.objects.create(
            applicant=self.seeker,
            job_post=self.job,
            cv=self.cv,
            status=Application.Status.INTERVIEWING,
            interview_date=timezone.now(),
        )

    def test_send_application_status_email_all_templates(self):
        mail.outbox.clear()
        send_application_status_email(self.app)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Lịch phỏng vấn", mail.outbox[0].subject)

        self.app.status = Application.Status.HIRED
        send_application_status_email(self.app)
        self.assertEqual(len(mail.outbox), 2)
        self.assertIn("trúng tuyển", mail.outbox[1].subject)

        self.app.status = Application.Status.REJECTED
        self.app.rejected_reason = "Chưa đủ kinh nghiệm"
        send_application_status_email(self.app)
        self.assertEqual(len(mail.outbox), 3)
        self.assertIn("Chưa đủ kinh nghiệm", mail.outbox[2].body)

        # Status without template returns without sending
        self.app.status = Application.Status.WATCHED
        send_application_status_email(self.app)
        self.assertEqual(len(mail.outbox), 3)

    def test_send_application_status_email_task_success_and_missing(self):
        mail.outbox.clear()
        send_application_status_email_task.run(self.app.id)
        self.assertEqual(len(mail.outbox), 1)

        # Non-existent application logs warning and returns cleanly
        send_application_status_email_task.run(999999)
        self.assertEqual(len(mail.outbox), 1)

    def test_notification_and_verification_tasks(self):
        mail.outbox.clear()
        notif = Notification.objects.create(
            recipient=self.seeker.account,
            message="Thông báo kiểm thử",
            link="/applications",
        )
        send_notification_email_task.run(notif.id)
        self.assertEqual(len(mail.outbox), 1)
        # Missing notification returns cleanly
        send_notification_email_task.run(999999)

        # Massive notification task creates notifications for matching accounts
        before = Notification.objects.count()
        send_massive_notification_task.run(
            {"role": Account.ROLE_CHOICES.SEEKER},
            "Tin mới từ công ty",
            "/jobs/1",
            False,
        )
        self.assertGreater(Notification.objects.count(), before)

        # Verification email task
        send_verification_email_task.run("test@jvn.com", "Tester", "http://jvn.com/verify")
        self.assertEqual(len(mail.outbox), 2)

    def test_application_list_endpoints_and_selectors(self):
        # Seeker views own applications with status filter
        self.client.force_authenticate(user=self.seeker.account)
        res_my = self.client.get(f"/api/applications/me/application/?status={Application.Status.INTERVIEWING}")
        self.assertEqual(res_my.status_code, status.HTTP_200_OK)
        my_items = res_my.data["results"] if isinstance(res_my.data, dict) and "results" in res_my.data else res_my.data
        self.assertEqual(len(my_items), 1)

        # Company views applicants for its job post
        self.client.force_authenticate(user=self.company.account)
        res_job = self.client.get(f"/api/applications/job/{self.job.id}/?status={Application.Status.INTERVIEWING}")
        self.assertEqual(res_job.status_code, status.HTTP_200_OK)
        job_items = res_job.data["results"] if isinstance(res_job.data, dict) and "results" in res_job.data else res_job.data
        self.assertEqual(len(job_items), 1)

        # Selectors for applied status
        self.assertTrue(is_applied_selector(user=self.seeker.account, job_post_id=self.job.id))
        self.assertFalse(is_applied_selector(user=self.company.account, job_post_id=self.job.id))
        self.assertEqual(
            get_applied_job_ids_selector(user=self.seeker.account, job_post_ids=[self.job.id]),
            {self.job.id},
        )
        self.assertEqual(
            get_applied_job_ids_selector(user=self.company.account, job_post_ids=[self.job.id]),
            set(),
        )

    def test_core_validators_and_exception_handler(self):
        self.assertEqual(validate_tel("0912345678"), "0912345678")
        with self.assertRaises(Exception):
            validate_tel("12345")

        self.assertEqual(validate_html_tag("Clean text"), "Clean text")
        with self.assertRaises(Exception):
            validate_html_tag("<script>alert(1)</script>")

        # Exception handler formats list/string/403 errors consistently
        resp_list = custom_exception_handler(ValidationError(["Lỗi danh sách"]), {})
        self.assertEqual(resp_list.data["error"], "Lỗi danh sách")

        resp_perm = custom_exception_handler(PermissionDenied(["Không có quyền"]), {})
        self.assertEqual(resp_perm.data["error"], "Không có quyền")
