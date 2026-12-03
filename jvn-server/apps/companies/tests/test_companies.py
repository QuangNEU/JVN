from datetime import timedelta
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from accounts.models import Account, Follow
from applications.models import Application
from applications.tests.utils import (
    TEST_CACHES_SETTING,
    make_account,
    make_company,
    make_cv,
    make_job,
    make_seeker,
)
from companies.selectors import get_full_verification_level
from jobs.models import JobPost, SavedJob
from reports.models import Report


@override_settings(CACHES=TEST_CACHES_SETTING)
class TestCompaniesPublicAndRanking(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_featured_companies_ranking_score_formula(self):
        """Promoted company ranks first; organic score follows 3*followers + 2*active_jobs + apps + saved."""
        c_low = make_company(name="Low Score Corp", is_promoted=False)
        c_mid = make_company(name="Mid Score Corp", is_promoted=False)
        make_company(name="Promoted Corp", is_promoted=True)

        # Give c_mid 2 followers (6) + 1 published job (2) + 1 app (1) + 1 saved (1) = 10
        seeker1 = make_seeker()
        seeker2 = make_seeker()
        Follow.objects.create(job_seeker=seeker1, company=c_mid)
        Follow.objects.create(job_seeker=seeker2, company=c_mid)
        job_mid = make_job(company=c_mid, status=JobPost.STATUS.PUBLISH)
        # Deleted / pending jobs should not count as active
        make_job(company=c_mid, status=JobPost.STATUS.PENDING)
        make_job(company=c_mid, status=JobPost.STATUS.PUBLISH, is_deleted=True)
        cv1 = make_cv(seeker=seeker1)
        Application.objects.create(
            applicant=seeker1,
            job_post=job_mid,
            cv=cv1,
            status=Application.Status.SENT,
        )
        SavedJob.objects.create(job_seeker=seeker2, job_post=job_mid)

        # Give c_low 1 active job (2)
        make_job(company=c_low, status=JobPost.STATUS.PUBLISH)

        res = self.client.get("/api/companies/featured/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        names = [item["name"] for item in res.data]
        self.assertEqual(names[:3], ["Promoted Corp", "Mid Score Corp", "Low Score Corp"])

        mid_item = res.data[1]
        self.assertEqual(mid_item["followers_count"], 2)
        self.assertEqual(mid_item["active_jobs_count"], 1)

    def test_search_companies_filters_by_keyword_industry_and_province(self):
        make_company(name="FPT Software", industry="Cong nghe thong tin", province="Ha Noi")
        make_company(name="VNG Corporation", industry="Game", province="Ho Chi Minh")

        res = self.client.get("/api/companies/search/?keyword=FPT&province=Ha%20Noi")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 1)
        self.assertEqual(res.data["results"][0]["name"], "FPT Software")

        res_ind = self.client.get("/api/companies/search/?industry=Game")
        self.assertEqual(res_ind.status_code, status.HTTP_200_OK)
        self.assertEqual(res_ind.data["count"], 1)
        self.assertEqual(res_ind.data["results"][0]["name"], "VNG Corporation")

    def test_company_detail_success_and_not_found(self):
        company = make_company(name="Detail Corp", description="Mo ta chi tiet")
        res = self.client.get(f"/api/companies/{company.account_id}/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["name"], "Detail Corp")
        self.assertEqual(res.data["description"], "Mo ta chi tiet")

        res_404 = self.client.get("/api/companies/999999/")
        self.assertEqual(res_404.status_code, status.HTTP_404_NOT_FOUND)


@override_settings(CACHES=TEST_CACHES_SETTING)
class TestCompanyVerificationLevel(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_full_verification_levels_0_1_3_and_drop_to_2_on_resolved_report(self):
        c0 = make_company(verification_level=0)
        c1 = make_company(verification_level=1)
        c3 = make_company(verification_level=2)

        self.assertEqual(get_full_verification_level(company=c0), 0)
        self.assertEqual(get_full_verification_level(company=c1), 1)
        self.assertEqual(get_full_verification_level(company=c3), 3)

        # Verify API endpoint returns level 3 for clean approved company
        self.client.force_authenticate(user=c3.account)
        res = self.client.get("/api/companies/me/verification-status/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["verification_level"], 3)

        # Add a RESOLVED report against the company -> drops to level 2
        seeker = make_seeker()
        Report.objects.create(
            reporter=seeker.account,
            target_type=Report.TargetType.COMPANY,
            company=c3,
            reason="Vi pham chinh sach tuyen dung",
            status=Report.Status.RESOLVED,
        )
        res_after = self.client.get("/api/companies/me/verification-status/")
        self.assertEqual(res_after.status_code, status.HTTP_200_OK)
        self.assertEqual(res_after.data["verification_level"], 2)

    def test_full_verification_drops_to_2_on_resolved_job_post_report(self):
        company = make_company(verification_level=2)
        job = make_job(company=company, status=JobPost.STATUS.PUBLISH)
        seeker = make_seeker()

        # Pending report does NOT drop level 3
        report = Report.objects.create(
            reporter=seeker.account,
            target_type=Report.TargetType.JOB_POST,
            job_post=job,
            reason="Tin tuyen dung nghi ngo lua dao",
            status=Report.Status.PENDING,
        )
        self.assertEqual(get_full_verification_level(company=company), 3)

        # Resolving the report drops company to level 2
        report.status = Report.Status.RESOLVED
        report.save(update_fields=["status"])
        self.assertEqual(get_full_verification_level(company=company), 2)

    def test_my_verification_status_blocks_non_company(self):
        seeker = make_seeker()
        self.client.force_authenticate(user=seeker.account)
        res = self.client.get("/api/companies/me/verification-status/")
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)


@override_settings(CACHES=TEST_CACHES_SETTING)
class TestCompanyAndAdminDashboards(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.company = make_company(name="Dashboard Corp", verification_level=2)
        self.other_company = make_company(name="Other Corp", verification_level=2)
        self.admin = make_account(role=Account.ROLE_CHOICES.ADMIN)
        self.seeker1 = make_seeker()
        self.seeker2 = make_seeker()

    def test_company_dashboard_summary_and_permissions(self):
        j1 = make_job(company=self.company, status=JobPost.STATUS.PUBLISH, view_count=12)
        make_job(company=self.company, status=JobPost.STATUS.PENDING, view_count=5)
        j_other = make_job(company=self.other_company, status=JobPost.STATUS.PUBLISH, view_count=100)

        cv1 = make_cv(seeker=self.seeker1)
        cv2 = make_cv(seeker=self.seeker2)
        Application.objects.create(applicant=self.seeker1, job_post=j1, cv=cv1, status=Application.Status.SENT)
        Application.objects.create(applicant=self.seeker2, job_post=j_other, cv=cv2, status=Application.Status.SENT)

        self.client.force_authenticate(user=self.company.account)
        res = self.client.get("/api/companies/dashboard-summary/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["active_job_count"], 1)
        self.assertEqual(res.data["total_applications"], 1)
        self.assertEqual(res.data["total_views"], 17)

        # Seeker cannot access company dashboard
        self.client.force_authenticate(user=self.seeker1.account)
        res_403 = self.client.get("/api/companies/dashboard-summary/")
        self.assertEqual(res_403.status_code, status.HTTP_403_FORBIDDEN)

    def test_application_status_breakdown_excludes_deleted_jobs(self):
        j_active = make_job(company=self.company, status=JobPost.STATUS.PUBLISH)
        j_deleted = make_job(company=self.company, status=JobPost.STATUS.PUBLISH, is_deleted=True)
        cv1 = make_cv(seeker=self.seeker1)
        cv2 = make_cv(seeker=self.seeker2)

        Application.objects.create(applicant=self.seeker1, job_post=j_active, cv=cv1, status=Application.Status.SENT)
        Application.objects.create(applicant=self.seeker2, job_post=j_active, cv=cv2, status=Application.Status.INTERVIEWING)
        Application.objects.create(applicant=self.seeker1, job_post=j_deleted, cv=cv1, status=Application.Status.HIRED)

        self.client.force_authenticate(user=self.company.account)
        res = self.client.get("/api/companies/application-status-breakdown/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        counts = {item["status"]: item["count"] for item in res.data}
        self.assertEqual(len(counts), len(Application.Status.choices))
        self.assertEqual(counts[Application.Status.SENT], 1)
        self.assertEqual(counts[Application.Status.INTERVIEWING], 1)
        self.assertEqual(counts[Application.Status.HIRED], 0)

    def test_jobs_pending_review_returns_only_jobs_with_pending_apps(self):
        j_pending = make_job(company=self.company, title="Job With Pending", status=JobPost.STATUS.PUBLISH)
        j_done = make_job(company=self.company, title="Job All Reviewed", status=JobPost.STATUS.PUBLISH)
        cv1 = make_cv(seeker=self.seeker1)
        cv2 = make_cv(seeker=self.seeker2)

        Application.objects.create(applicant=self.seeker1, job_post=j_pending, cv=cv1, status=Application.Status.SENT)
        Application.objects.create(applicant=self.seeker2, job_post=j_pending, cv=cv2, status=Application.Status.RECEIVED)
        Application.objects.create(applicant=self.seeker1, job_post=j_done, cv=cv1, status=Application.Status.HIRED)

        self.client.force_authenticate(user=self.company.account)
        res = self.client.get("/api/companies/jobs-pending-review/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data), 1)
        self.assertEqual(res.data[0]["title"], "Job With Pending")
        self.assertEqual(res.data[0]["pending_count"], 2)

    def test_admin_system_overview_and_job_conversion(self):
        old_date = timezone.localdate() - timedelta(days=5)
        recent_date = timezone.localdate()

        j_old_with_app = make_job(company=self.company, status=JobPost.STATUS.PUBLISH)
        j_old_no_app = make_job(company=self.company, status=JobPost.STATUS.PUBLISH)
        j_recent = make_job(company=self.company, status=JobPost.STATUS.PUBLISH)
        JobPost.objects.filter(pk=j_old_with_app.pk).update(date_posted=old_date)
        JobPost.objects.filter(pk=j_old_no_app.pk).update(date_posted=old_date)
        JobPost.objects.filter(pk=j_recent.pk).update(date_posted=recent_date)

        cv1 = make_cv(seeker=self.seeker1)
        Application.objects.create(applicant=self.seeker1, job_post=j_old_with_app, cv=cv1, status=Application.Status.SENT)

        # Company is blocked from admin endpoints
        self.client.force_authenticate(user=self.company.account)
        self.assertEqual(self.client.get("/api/companies/system-overview/").status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.get("/api/companies/job-conversion/").status_code, status.HTTP_403_FORBIDDEN)

        # Admin gets accurate metrics
        self.client.force_authenticate(user=self.admin)
        res_overview = self.client.get("/api/companies/system-overview/")
        self.assertEqual(res_overview.status_code, status.HTTP_200_OK)
        self.assertEqual(res_overview.data["total_companies"], 2)
        self.assertEqual(res_overview.data["total_seekers"], 2)
        self.assertEqual(res_overview.data["total_active_jobs"], 3)
        self.assertEqual(res_overview.data["total_applications"], 1)

        res_conv = self.client.get("/api/companies/job-conversion/")
        self.assertEqual(res_conv.status_code, status.HTTP_200_OK)
        self.assertEqual(res_conv.data["total_jobs"], 2)
        self.assertEqual(res_conv.data["jobs_with_applications"], 1)
        self.assertEqual(res_conv.data["jobs_without_applications"], 1)
        self.assertEqual(res_conv.data["conversion_rate"], 50.0)

    def test_openapi_schema_and_swagger_ui_accessible(self):
        res_schema = self.client.get("/api/schema/")
        self.assertEqual(res_schema.status_code, status.HTTP_200_OK)
        res_docs = self.client.get("/api/docs/")
        self.assertEqual(res_docs.status_code, status.HTTP_200_OK)
