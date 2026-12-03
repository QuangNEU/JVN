from datetime import timedelta
from unittest.mock import patch
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from accounts.models import Account
from applications.tests.utils import (
    TEST_CACHES_SETTING,
    make_account,
    make_company,
    make_job,
    make_seeker,
)
from jobs.models import Category, JobPost
from resumes.models import Tag


@override_settings(CACHES=TEST_CACHES_SETTING)
class TestJobsCategoriesSavedAndAdminViews(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = make_account(role=Account.ROLE_CHOICES.ADMIN)
        self.company = make_company(verification_level=2)
        self.seeker = make_seeker()
        self.parent_cat = Category.objects.create(
            title="CNTT", status=Category.Status.APPROVED, created_by=self.admin
        )
        self.leaf_cat = Category.objects.create(
            title="Backend",
            parent=self.parent_cat,
            status=Category.Status.APPROVED,
            created_by=self.admin,
        )
        self.tag = Tag.objects.create(tag_name="Python")

    @patch("celery.app.task.Task.delay")
    def test_category_admin_approve_deny_and_company_resubmit(self, _mock_delay):
        pending_approve = Category.objects.create(
            title="DevOps",
            parent=self.parent_cat,
            status=Category.Status.PENDING,
            created_by=self.company.account,
        )
        pending_deny = Category.objects.create(
            title="Misc",
            parent=self.parent_cat,
            status=Category.Status.PENDING,
            created_by=self.company.account,
        )

        # Public approved categories
        res_pub = self.client.get("/api/jobs/category/public/")
        self.assertEqual(res_pub.status_code, status.HTTP_200_OK)

        # Admin views pending categories
        self.client.force_authenticate(user=self.admin)
        res_adm = self.client.get("/api/jobs/category/?status=PENDING")
        self.assertEqual(res_adm.status_code, status.HTTP_200_OK)

        # Invalid status filter returns 400
        res_bad = self.client.get("/api/jobs/category/?status=INVALID")
        self.assertEqual(res_bad.status_code, status.HTTP_400_BAD_REQUEST)

        # Approve category
        res_ok = self.client.post(f"/api/jobs/category/{pending_approve.id}/approve/")
        self.assertEqual(res_ok.status_code, status.HTTP_200_OK)
        pending_approve.refresh_from_db()
        self.assertEqual(pending_approve.status, Category.Status.APPROVED)

        # Deny category
        res_deny = self.client.post(
            f"/api/jobs/category/{pending_deny.id}/deny/",
            {"reason": "Tên danh mục chưa rõ ràng"},
            format="json",
        )
        self.assertEqual(res_deny.status_code, status.HTTP_200_OK)
        pending_deny.refresh_from_db()
        self.assertEqual(pending_deny.status, Category.Status.REJECTED)

        # Company views own requests & resubmits rejected category
        self.client.force_authenticate(user=self.company.account)
        res_my = self.client.get("/api/jobs/category/my-requests/?status=REJECTED")
        self.assertEqual(res_my.status_code, status.HTTP_200_OK)

        res_resub = self.client.patch(
            f"/api/jobs/category/{pending_deny.id}/resubmit/",
            {"title": "Site Reliability Engineer", "parent": self.parent_cat.id},
            format="json",
        )
        self.assertEqual(res_resub.status_code, status.HTTP_200_OK)
        pending_deny.refresh_from_db()
        self.assertEqual(pending_deny.status, Category.Status.PENDING)

    @patch("celery.app.task.Task.delay")
    def test_job_detail_view_count_company_list_delete_and_expiring_soon(self, _mock_delay):
        job = make_job(
            company=self.company,
            status=JobPost.STATUS.PUBLISH,
            expiration_date=timezone.localdate() + timedelta(days=2),
            view_count=0,
        )

        # Public guest views job -> view_count increments
        res_guest = self.client.get(f"/api/jobs/jobposts/{job.id}/")
        self.assertEqual(res_guest.status_code, status.HTTP_200_OK)
        job.refresh_from_db()
        self.assertEqual(job.view_count, 1)

        # Company owner views own job -> view_count does NOT increment
        self.client.force_authenticate(user=self.company.account)
        res_owner = self.client.get(f"/api/jobs/jobposts/{job.id}/")
        self.assertEqual(res_owner.status_code, status.HTTP_200_OK)
        job.refresh_from_db()
        self.assertEqual(job.view_count, 1)

        # Company lists own jobs and expiring soon jobs
        res_list = self.client.get("/api/jobs/jobposts/?status=PUBLISHED")
        self.assertEqual(res_list.status_code, status.HTTP_200_OK)
        res_exp = self.client.get("/api/jobs/expiring-soon/")
        self.assertEqual(res_exp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res_exp.data), 1)

        # Update tags & category on job
        res_upd = self.client.patch(
            f"/api/jobs/jobposts/{job.id}/",
            {"tag_ids": [self.tag.id], "category_ids": [self.leaf_cat.id]},
            format="json",
        )
        self.assertEqual(res_upd.status_code, status.HTTP_200_OK)

        # Soft delete job
        res_del = self.client.delete(f"/api/jobs/jobposts/{job.id}/")
        self.assertEqual(res_del.status_code, status.HTTP_200_OK)
        job.refresh_from_db()
        self.assertTrue(job.is_deleted)
        self.assertEqual(job.status, JobPost.STATUS.CLOSED)

    def test_saved_jobs_toggle_list_status_and_admin_review_list(self):
        job = make_job(company=self.company, status=JobPost.STATUS.PUBLISH)
        pending_job = make_job(company=self.company, status=JobPost.STATUS.PENDING)

        # Seeker saves job, checks status, lists saved jobs, then unsaves
        self.client.force_authenticate(user=self.seeker.account)
        res_save = self.client.post(f"/api/jobs/saved/{job.id}/")
        self.assertEqual(res_save.status_code, status.HTTP_200_OK)
        self.assertTrue(res_save.data["is_saved"])

        res_status = self.client.get(f"/api/jobs/saved/{job.id}/status/")
        self.assertEqual(res_status.status_code, status.HTTP_200_OK)
        self.assertTrue(res_status.data["is_saved"])

        res_list = self.client.get("/api/jobs/saved/")
        self.assertEqual(res_list.status_code, status.HTTP_200_OK)

        res_unsave = self.client.post(f"/api/jobs/saved/{job.id}/")
        self.assertEqual(res_unsave.status_code, status.HTTP_200_OK)
        self.assertFalse(res_unsave.data["is_saved"])

        # Admin job review list
        self.client.force_authenticate(user=self.admin)
        res_adm = self.client.get("/api/jobs/job-post/admin-review/?status=PENDING")
        self.assertEqual(res_adm.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(res_adm.data), 1)
        self.assertEqual(pending_job.status, JobPost.STATUS.PENDING)
