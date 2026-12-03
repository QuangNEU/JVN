"""Kịch bản kiểm thử chịu tải (Load Testing) cho hệ thống tuyển dụng JVN bằng Locust.

Cài đặt và chạy:
    pip install locust
    locust -f locustfile.py --host=http://127.0.0.1:8000

Hoặc chạy chế độ headless (50 người dùng đồng thời trong 30 giây):
    locust -f locustfile.py --host=http://127.0.0.1:8000 --headless -u 50 -r 10 -t 30s --csv=loadtest_report
"""

import random
from locust import HttpUser, between, task


class JVNPublicBrowserUser(HttpUser):
    """Mô phỏng ứng viên và khách truy cập tìm kiếm việc làm, xem công ty nổi bật."""

    wait_time = between(0.2, 0.8)

    def on_start(self):
        # Mô phỏng mỗi người dùng ảo đến từ một địa chỉ IP khác nhau
        self.client.headers.update({
            "X-Forwarded-For": f"10.{random.randint(1, 254)}.{random.randint(1, 254)}.{random.randint(1, 254)}"
        })
        self.job_ids = []
        self.company_ids = []
        res = self.client.get("/api/jobs/jobposts/public/", name="/api/jobs/jobposts/public/")
        if res.status_code == 200:
            data = res.json()
            results = data.get("results", data) if isinstance(data, dict) else data
            self.job_ids = [item["id"] for item in results if isinstance(item, dict) and "id" in item]

        res_c = self.client.get("/api/companies/featured/", name="/api/companies/featured/")
        if res_c.status_code == 200:
            data = res_c.json()
            if isinstance(data, list):
                self.company_ids = [item["id"] for item in data if isinstance(item, dict) and "id" in item]

    @task(5)
    def search_jobs(self):
        keywords = ["Python", "Frontend", "Backend", ""]
        kw = random.choice(keywords)
        params = {"keyword": kw} if kw else {}
        self.client.get("/api/jobs/jobposts/public/", params=params, name="/api/jobs/jobposts/public/")

    @task(3)
    def view_job_detail(self):
        if self.job_ids:
            job_id = random.choice(self.job_ids)
            self.client.get(f"/api/jobs/jobposts/{job_id}/", name="/api/jobs/jobposts/[id]/")

    @task(2)
    def browse_featured_companies(self):
        self.client.get("/api/companies/featured/", name="/api/companies/featured/")

    @task(2)
    def search_companies(self):
        self.client.get("/api/companies/search/", params={"province": "Hà Nội"}, name="/api/companies/search/")

    @task(1)
    def view_company_detail(self):
        if self.company_ids:
            company_id = random.choice(self.company_ids)
            self.client.get(f"/api/companies/{company_id}/", name="/api/companies/[id]/")

    @task(1)
    def view_categories(self):
        self.client.get("/api/jobs/category/public/", name="/api/jobs/category/public/")
