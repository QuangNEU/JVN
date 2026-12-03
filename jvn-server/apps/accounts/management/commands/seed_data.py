from datetime import timedelta
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from accounts.models import Account, Company, Follow, JobSeeker
from applications.models import Application
from jobs.models import Category, JobPost, SavedJob
from notifications.models import Notification
from reports.models import Report
from resumes.models import CV, Tag


class Command(BaseCommand):
    help = "Khởi tạo bộ dữ liệu mẫu đầy đủ (idempotent) phục vụ demo và chụp ảnh 3 cổng JVN."

    @transaction.atomic
    def handle(self, *args, **options):
        now = timezone.now()
        today = timezone.localdate()

        # 1. Admin account
        admin, _ = Account.objects.get_or_create(
            email="admin@jvn.com",
            defaults={
                "name": "Quản trị viên JVN",
                "role": Account.ROLE_CHOICES.ADMIN,
                "email_verified": True,
                "is_staff": True,
                "is_superuser": True,
            },
        )
        admin.set_password("Admin@123")
        admin.save()

        # 2. 6 Companies (Level 3 promoted, Level 3 normal, Level 1 pending)
        companies_spec = [
            {
                "email": "hr@fptsoftware.jvn.com",
                "name": "FPT Software",
                "industry": "Công nghệ thông tin",
                "province": "Hà Nội",
                "ward": "Cầu Giấy",
                "exact_address": "17 Duy Tân, Cầu Giấy, Hà Nội",
                "headcount": "1000+",
                "is_promoted": True,
                "cert_status": Company.CertStatus.APPROVED,
                "description": "Công ty phần mềm hàng đầu Việt Nam chuyên về chuyển đổi số, Cloud và AI.",
            },
            {
                "email": "careers@vng.jvn.com",
                "name": "VNG Corporation",
                "industry": "Công nghệ & Giải trí số",
                "province": "Hồ Chí Minh",
                "ward": "Quận 7",
                "exact_address": "Z06 Đường số 13, Tân Thuận Đông, Quận 7, TP.HCM",
                "headcount": "1000+",
                "is_promoted": True,
                "cert_status": Company.CertStatus.APPROVED,
                "description": "Hệ sinh thái công nghệ Zalo, ZaloPay, VNG Cloud và Game Studios.",
            },
            {
                "email": "jobs@viettel.jvn.com",
                "name": "Viettel Digital",
                "industry": "Viễn thông & Tài chính số",
                "province": "Hà Nội",
                "ward": "Nam Từ Liêm",
                "exact_address": "Lô D26 Khu đô thị mới Cầu Giấy, Hà Nội",
                "headcount": "500-1000",
                "is_promoted": False,
                "cert_status": Company.CertStatus.APPROVED,
                "description": "Đơn vị phát triển nền tảng thanh toán số Viettel Money và dữ liệu lớn.",
            },
            {
                "email": "talent@momo.jvn.com",
                "name": "Ví điện tử MoMo",
                "industry": "Fintech",
                "province": "Hồ Chí Minh",
                "ward": "Quận 7",
                "exact_address": "Phú Mỹ Hưng Tower, Quận 7, TP.HCM",
                "headcount": "1000+",
                "is_promoted": False,
                "cert_status": Company.CertStatus.APPROVED,
                "description": "Siêu ứng dụng tài chính hàng đầu Việt Nam với hơn 30 triệu người dùng.",
            },
            {
                "email": "recruit@shopee.jvn.com",
                "name": "Shopee Vietnam",
                "industry": "Thương mại điện tử",
                "province": "Hà Nội",
                "ward": "Ba Đình",
                "exact_address": "Tầng 17, Capital Place, 29 Liễu Giai, Ba Đình, Hà Nội",
                "headcount": "1000+",
                "is_promoted": False,
                "cert_status": Company.CertStatus.APPROVED,
                "description": "Nền tảng thương mại điện tử hàng đầu Đông Nam Á.",
            },
            {
                "email": "tuyendung@startupx.jvn.com",
                "name": "StartupX Tech",
                "industry": "Fintech",
                "province": "Đà Nẵng",
                "ward": "Hải Châu",
                "exact_address": "88 Bạch Đằng, Hải Châu, Đà Nẵng",
                "headcount": "50-100",
                "is_promoted": False,
                "cert_status": Company.CertStatus.PENDING,
                "description": "Công ty khởi nghiệp công nghệ tài chính đang chờ duyệt giấy phép kinh doanh.",
            },
        ]

        companies = []
        for spec in companies_spec:
            acc, _ = Account.objects.get_or_create(
                email=spec["email"],
                defaults={
                    "name": spec["name"],
                    "role": Account.ROLE_CHOICES.COMPANY,
                    "email_verified": True,
                },
            )
            acc.set_password("Company@123")
            acc.save()
            comp, _ = Company.objects.update_or_create(
                account=acc,
                defaults={
                    "industry": spec["industry"],
                    "province": spec["province"],
                    "ward": spec["ward"],
                    "exact_address": spec["exact_address"],
                    "headcount": spec["headcount"],
                    "is_promoted": spec["is_promoted"],
                    "business_cert_status": spec["cert_status"],
                    "description": spec["description"],
                },
            )
            companies.append(comp)

        # 3. 6 Job Seekers
        seekers_spec = [
            ("nguyenvanan@jvn.com", "Nguyễn Văn An", "JUNIOR"),
            ("tranthibinh@jvn.com", "Trần Thị Bình", "FRESHER"),
            ("lehoangcuong@jvn.com", "Lê Hoàng Cường", "SENIOR"),
            ("phamminhdung@jvn.com", "Phạm Minh Dũng", "JUNIOR"),
            ("vuthiha@jvn.com", "Vũ Thị Hà", "INTERN"),
            ("doquanghuy@jvn.com", "Đỗ Quang Huy", "SENIOR"),
        ]
        seekers = []
        cvs = []
        for email, name, level in seekers_spec:
            acc, _ = Account.objects.get_or_create(
                email=email,
                defaults={
                    "name": name,
                    "role": Account.ROLE_CHOICES.SEEKER,
                    "email_verified": True,
                },
            )
            acc.set_password("Seeker@123")
            acc.save()
            seeker, _ = JobSeeker.objects.get_or_create(account=acc)
            seekers.append(seeker)

        # 4. Tags
        tag_names = [
            "Python", "Django", "PostgreSQL", "Next.js", "TypeScript",
            "Docker", "Redis", "React", "Java", "Spring Boot",
            "Kubernetes", "AWS", "QA", "Node.js", "Go",
        ]
        tags = {name: Tag.objects.get_or_create(tag_name=name)[0] for name in tag_names}

        for idx, (email, name, level) in enumerate(seekers_spec):
            cv, _ = CV.objects.get_or_create(
                job_seeker=seekers[idx],
                title=f"CV {level.title()} Software Engineer - {name}",
                defaults={
                    "file": f"JVN/cvs/seeker_{seekers[idx].account_id}_sample.pdf",
                    "level": level,
                    "is_default": True,
                    "is_public": True,
                },
            )
            cv.tags.set([tags["Python"], tags["Django"], tags["PostgreSQL"], tags["Docker"]])
            cvs.append(cv)

        # 5. Two-level Categories (Approved + 2 Pending for Admin queue)
        cat_it, _ = Category.objects.get_or_create(
            title="Công nghệ thông tin", parent=None,
            defaults={"status": Category.Status.APPROVED, "created_by": admin},
        )
        cat_be, _ = Category.objects.get_or_create(
            title="Backend Developer", parent=cat_it,
            defaults={"status": Category.Status.APPROVED, "created_by": admin},
        )
        cat_fe, _ = Category.objects.get_or_create(
            title="Frontend Developer", parent=cat_it,
            defaults={"status": Category.Status.APPROVED, "created_by": admin},
        )
        cat_mobile, _ = Category.objects.get_or_create(
            title="Mobile Developer", parent=cat_it,
            defaults={"status": Category.Status.APPROVED, "created_by": admin},
        )
        cat_qa, _ = Category.objects.get_or_create(
            title="QA / Automation Tester", parent=cat_it,
            defaults={"status": Category.Status.APPROVED, "created_by": admin},
        )

        cat_data, _ = Category.objects.get_or_create(
            title="Dữ liệu & AI", parent=None,
            defaults={"status": Category.Status.APPROVED, "created_by": admin},
        )
        cat_de, _ = Category.objects.get_or_create(
            title="Data Engineer", parent=cat_data,
            defaults={"status": Category.Status.APPROVED, "created_by": admin},
        )
        cat_ai, _ = Category.objects.get_or_create(
            title="AI / Machine Learning", parent=cat_data,
            defaults={"status": Category.Status.APPROVED, "created_by": admin},
        )

        cat_infra, _ = Category.objects.get_or_create(
            title="Hạ tầng & Cloud", parent=None,
            defaults={"status": Category.Status.APPROVED, "created_by": admin},
        )
        cat_devops, _ = Category.objects.get_or_create(
            title="DevOps / SRE", parent=cat_infra,
            defaults={"status": Category.Status.APPROVED, "created_by": admin},
        )

        cat_product, _ = Category.objects.get_or_create(
            title="Sản phẩm & Thiết kế", parent=None,
            defaults={"status": Category.Status.APPROVED, "created_by": admin},
        )
        Category.objects.get_or_create(
            title="UI/UX Designer", parent=cat_product,
            defaults={"status": Category.Status.APPROVED, "created_by": admin},
        )
        Category.objects.get_or_create(
            title="Product Manager", parent=cat_product,
            defaults={"status": Category.Status.APPROVED, "created_by": admin},
        )

        cat_finance, _ = Category.objects.get_or_create(
            title="Tài chính & Ngân hàng", parent=None,
            defaults={"status": Category.Status.APPROVED, "created_by": admin},
        )
        Category.objects.get_or_create(
            title="Chuyên viên Phân tích Tài chính", parent=cat_finance,
            defaults={"status": Category.Status.APPROVED, "created_by": admin},
        )

        cat_mkt, _ = Category.objects.get_or_create(
            title="Kinh doanh & Marketing", parent=None,
            defaults={"status": Category.Status.APPROVED, "created_by": admin},
        )
        Category.objects.get_or_create(
            title="Digital Marketing", parent=cat_mkt,
            defaults={"status": Category.Status.APPROVED, "created_by": admin},
        )
        Category.objects.get_or_create(
            title="Business Development", parent=cat_mkt,
            defaults={"status": Category.Status.APPROVED, "created_by": admin},
        )

        # Pending categories proposed by Company for Admin Review Queue
        Category.objects.get_or_create(
            title="Blockchain Engineer", parent=cat_it,
            defaults={"status": Category.Status.PENDING, "created_by": companies[0].account},
        )
        Category.objects.get_or_create(
            title="MLOps Engineer", parent=cat_data,
            defaults={"status": Category.Status.PENDING, "created_by": companies[1].account},
        )

        # 6. 12 Job Posts (9 PUBLISHED for full 3x3 grid + 3 PENDING for Admin queue)
        jobs_spec = [
            {
                "company": companies[0],
                "title": "Senior Python / Django Backend Developer",
                "descriptions": "Thiết kế và phát triển hệ thống REST API hiệu năng cao sử dụng Django, PostgreSQL, Celery và Redis cho khách hàng doanh nghiệp.",
                "requirement": "Tối thiểu 2 năm kinh nghiệm Python/Django, am hiểu tối ưu truy vấn SQL, Docker và kiến trúc BFF.",
                "benefit": "Lương tháng 13, thưởng hiệu suất theo quý, bảo hiểm FPT Care, làm việc Hybrid linh hoạt.",
                "type": JobPost.TYPE.HYBRID, "status": JobPost.STATUS.PUBLISH, "level": "SENIOR",
                "experience_requirement": "2-4 năm", "salary_min": 28000000, "salary_max": 45000000,
                "date_posted": now - timedelta(days=5), "expiration_date": today + timedelta(days=2),
                "view_count": 312, "categories": [cat_be], "tags": [tags["Python"], tags["Django"], tags["PostgreSQL"], tags["Redis"]],
            },
            {
                "company": companies[1],
                "title": "Frontend Engineer (Next.js / TypeScript)",
                "descriptions": "Xây dựng giao diện web hiệu năng cao với Next.js App Router, TypeScript, Tailwind CSS và TanStack Query cho hàng triệu người dùng.",
                "requirement": "Thành thạo React/Next.js, hiểu rõ SSR, quản lý trạng thái và tối ưu Core Web Vitals.",
                "benefit": "Thu nhập cạnh tranh, hỗ trợ ăn trưa, phòng gym miễn phí tại Campus Quận 7.",
                "type": JobPost.TYPE.FULLTIME, "status": JobPost.STATUS.PUBLISH, "level": "JUNIOR",
                "experience_requirement": "1-3 năm", "salary_min": 20000000, "salary_max": 35000000,
                "date_posted": now - timedelta(days=4), "expiration_date": today + timedelta(days=20),
                "view_count": 245, "categories": [cat_fe], "tags": [tags["React"], tags["Next.js"], tags["TypeScript"]],
            },
            {
                "company": companies[2],
                "title": "Kỹ sư Dữ liệu (Data Engineer - Python / Spark)",
                "descriptions": "Xây dựng đường ống dữ liệu lớn xử lý hàng trăm triệu giao dịch mỗi ngày cho nền tảng tài chính số Viettel Money.",
                "requirement": "Thành thạo Python, SQL nâng cao, Spark/Airflow và có kinh nghiệm tối ưu kho dữ liệu PostgreSQL/ClickHouse.",
                "benefit": "Thưởng quý, phụ cấp ăn trưa, khám sức khỏe định kỳ và lộ trình thăng tiến rõ ràng.",
                "type": JobPost.TYPE.FULLTIME, "status": JobPost.STATUS.PUBLISH, "level": "JUNIOR",
                "experience_requirement": "2 năm", "salary_min": 25000000, "salary_max": 40000000,
                "date_posted": now - timedelta(days=6), "expiration_date": today + timedelta(days=18),
                "view_count": 198, "categories": [cat_de], "tags": [tags["Python"], tags["PostgreSQL"], tags["Docker"]],
            },
            {
                "company": companies[3],
                "title": "Senior Java / Spring Boot Backend Engineer",
                "descriptions": "Phát triển hệ thống thanh toán lõi chịu tải cao, đảm bảo tính nhất quán dữ liệu và độ sẵn sàng 99,99%.",
                "requirement": "Từ 3 năm kinh nghiệm Java/Spring Boot, Kafka, Redis và hệ thống phân tán.",
                "benefit": "Gói ESOP hấp dẫn, bảo hiểm cao cấp cho người thân, môi trường Fintech năng động.",
                "type": JobPost.TYPE.HYBRID, "status": JobPost.STATUS.PUBLISH, "level": "SENIOR",
                "experience_requirement": "3-5 năm", "salary_min": 35000000, "salary_max": 55000000,
                "date_posted": now - timedelta(days=3), "expiration_date": today + timedelta(days=25),
                "view_count": 284, "categories": [cat_be], "tags": [tags["Java"], tags["Spring Boot"], tags["Redis"]],
            },
            {
                "company": companies[4],
                "title": "DevOps / Site Reliability Engineer (Kubernetes)",
                "descriptions": "Vận hành cụm Kubernetes quy mô lớn, tự động hóa CI/CD và giám sát hiệu năng hệ thống thương mại điện tử.",
                "requirement": "Kinh nghiệm Docker, Kubernetes, Terraform, Prometheus/Grafana và hệ điều hành Linux.",
                "benefit": "Lương thưởng cạnh tranh top thị trường, 15 ngày phép năm, hỗ trợ thiết bị làm việc.",
                "type": JobPost.TYPE.FULLTIME, "status": JobPost.STATUS.PUBLISH, "level": "SENIOR",
                "experience_requirement": "2-4 năm", "salary_min": 30000000, "salary_max": 50000000,
                "date_posted": now - timedelta(days=2), "expiration_date": today + timedelta(days=22),
                "view_count": 176, "categories": [cat_devops], "tags": [tags["Docker"], tags["Kubernetes"], tags["AWS"]],
            },
            {
                "company": companies[0],
                "title": "QA Automation Engineer (Playwright / Python)",
                "descriptions": "Thiết kế bộ kiểm thử tự động E2E và API cho các sản phẩm Web/Mobile, tích hợp trực tiếp vào pipeline CI/CD.",
                "requirement": "Thành thạo Playwright/Selenium, Pytest hoặc Postman, tư duy kiểm thử biên tốt.",
                "benefit": "Làm việc Hybrid, đào tạo chứng chỉ ISTQB miễn phí, thưởng dự án theo quý.",
                "type": JobPost.TYPE.HYBRID, "status": JobPost.STATUS.PUBLISH, "level": "JUNIOR",
                "experience_requirement": "1-2 năm", "salary_min": 16000000, "salary_max": 26000000,
                "date_posted": now - timedelta(days=5), "expiration_date": today + timedelta(days=1),
                "view_count": 154, "categories": [cat_qa], "tags": [tags["Python"], tags["QA"], tags["Docker"]],
            },
            {
                "company": companies[1],
                "title": "Backend Engineer (Golang / Microservices)",
                "descriptions": "Xây dựng các dịch vụ nhắn tin và thông báo thời gian thực phục vụ hàng chục triệu người dùng đồng thời.",
                "requirement": "Kinh nghiệm Golang, gRPC, Redis, PostgreSQL và hiểu rõ concurrency.",
                "benefit": "Thu nhập lên đến 15 tháng lương/năm, du lịch công ty hàng năm.",
                "type": JobPost.TYPE.FULLTIME, "status": JobPost.STATUS.PUBLISH, "level": "SENIOR",
                "experience_requirement": "2-3 năm", "salary_min": 32000000, "salary_max": 48000000,
                "date_posted": now - timedelta(days=1), "expiration_date": today + timedelta(days=28),
                "view_count": 132, "categories": [cat_be], "tags": [tags["Go"], tags["Redis"], tags["Docker"]],
            },
            {
                "company": companies[3],
                "title": "Fresher Frontend Developer (React / TypeScript)",
                "descriptions": "Tham gia phát triển các mini-app và cổng quản trị đối tác trên nền tảng React, TypeScript và REST API.",
                "requirement": "Sinh viên năm cuối hoặc mới tốt nghiệp CNTT, nắm chắc JavaScript/TypeScript và React Hooks.",
                "benefit": "Có mentor 1-1 hướng dẫn, cơ hội lên chính thức sau 2 tháng thử việc.",
                "type": JobPost.TYPE.FULLTIME, "status": JobPost.STATUS.PUBLISH, "level": "FRESHER",
                "experience_requirement": "Dưới 1 năm", "salary_min": 12000000, "salary_max": 18000000,
                "date_posted": now - timedelta(days=1), "expiration_date": today + timedelta(days=30),
                "view_count": 219, "categories": [cat_fe], "tags": [tags["React"], tags["TypeScript"], tags["Next.js"]],
            },
            {
                "company": companies[0],
                "title": "Thực tập sinh Python / AI Engineer",
                "descriptions": "Hỗ trợ nhóm R&D xây dựng bài toán xử lý ngôn ngữ tự nhiên tiếng Việt và hệ thống gợi ý việc làm.",
                "requirement": "Biết Python cơ bản, có kiến thức nền về học máy và cơ sở dữ liệu quan hệ.",
                "benefit": "Phụ cấp thực tập 6-8 triệu/tháng, hỗ trợ dấu xác nhận thực tập và đề tài tốt nghiệp.",
                "type": JobPost.TYPE.PARTTIME, "status": JobPost.STATUS.PUBLISH, "level": "INTERN",
                "experience_requirement": "Không yêu cầu", "salary_min": 6000000, "salary_max": 8000000,
                "date_posted": now, "expiration_date": today + timedelta(days=26),
                "view_count": 187, "categories": [cat_ai], "tags": [tags["Python"], tags["Django"]],
            },
            # 3 PENDING jobs for Admin Review Queue
            {
                "company": companies[0],
                "title": "Data Platform Engineer (Python / PostgreSQL)",
                "descriptions": "Phát triển đường ống dữ liệu ETL, kho dữ liệu phân tích và hệ thống giám sát chất lượng dữ liệu thời gian thực.",
                "requirement": "Kinh nghiệm Python, SQL nâng cao, Airflow/Celery và triển khai trên Docker.",
                "benefit": "Đào tạo chứng chỉ AWS/GCP miễn phí, thưởng dự án hấp dẫn.",
                "type": JobPost.TYPE.REMOTE, "status": JobPost.STATUS.PENDING, "level": "JUNIOR",
                "experience_requirement": "1-2 năm", "salary_min": 20000000, "salary_max": 35000000,
                "date_posted": None, "expiration_date": today + timedelta(days=30),
                "view_count": 0, "categories": [cat_de], "tags": [tags["Python"], tags["PostgreSQL"], tags["Docker"]],
            },
            {
                "company": companies[2],
                "title": "Mobile Developer (React Native / TypeScript)",
                "descriptions": "Phát triển ứng dụng di động đa nền tảng tối ưu trải nghiệm người dùng trên iOS và Android.",
                "requirement": "Có ít nhất 1 năm kinh nghiệm React Native, hiểu rõ Redux/Zustand và REST API.",
                "benefit": "Chế độ bảo hiểm đầy đủ, phụ cấp điện thoại và ăn trưa.",
                "type": JobPost.TYPE.FULLTIME, "status": JobPost.STATUS.PENDING, "level": "JUNIOR",
                "experience_requirement": "1-2 năm", "salary_min": 18000000, "salary_max": 30000000,
                "date_posted": None, "expiration_date": today + timedelta(days=25),
                "view_count": 0, "categories": [cat_mobile], "tags": [tags["React"], tags["TypeScript"]],
            },
            {
                "company": companies[4],
                "title": "Node.js Backend Developer (E-commerce API)",
                "descriptions": "Xây dựng các dịch vụ API giỏ hàng, khuyến mãi và tích hợp đối tác vận chuyển bằng Node.js và TypeScript.",
                "requirement": "Thành thạo Node.js/NestJS, PostgreSQL, Redis và viết unit test tốt.",
                "benefit": "Môi trường quốc tế, thưởng cuối năm hấp dẫn.",
                "type": JobPost.TYPE.HYBRID, "status": JobPost.STATUS.PENDING, "level": "JUNIOR",
                "experience_requirement": "1-3 năm", "salary_min": 22000000, "salary_max": 34000000,
                "date_posted": None, "expiration_date": today + timedelta(days=20),
                "view_count": 0, "categories": [cat_be], "tags": [tags["Node.js"], tags["TypeScript"], tags["Redis"]],
            },
        ]

        created_jobs = []
        for spec in jobs_spec:
            cats = spec.pop("categories")
            job_tags = spec.pop("tags")
            job, _ = JobPost.objects.get_or_create(
                company=spec["company"],
                title=spec["title"],
                defaults=spec,
            )
            job.category.set(cats)
            job.tags.set(job_tags)
            created_jobs.append(job)

        # 7. Applications covering ALL 7 statuses for FPT Software's Recharts dashboard!
        fpt_apps = [
            (seekers[0], created_jobs[0], cvs[0], Application.Status.INTERVIEWING, now + timedelta(days=2), ""),
            (seekers[1], created_jobs[0], cvs[1], Application.Status.SENT, None, ""),
            (seekers[2], created_jobs[0], cvs[2], Application.Status.HIRED, None, ""),
            (seekers[3], created_jobs[0], cvs[3], Application.Status.SUITABLE, None, ""),
            (seekers[4], created_jobs[0], cvs[4], Application.Status.REJECTED, None, "Chưa đủ kinh nghiệm thực tế với Django."),
            (seekers[5], created_jobs[0], cvs[5], Application.Status.WATCHED, None, ""),
            (seekers[1], created_jobs[5], cvs[1], Application.Status.RECEIVED, None, ""),
            (seekers[3], created_jobs[5], cvs[3], Application.Status.SENT, None, ""),
            (seekers[4], created_jobs[8], cvs[4], Application.Status.SENT, None, ""),
            # Apps for other companies (so Admin conversion funnel looks realistic)
            (seekers[0], created_jobs[1], cvs[0], Application.Status.WATCHED, None, ""),
            (seekers[1], created_jobs[1], cvs[1], Application.Status.INTERVIEWING, now + timedelta(days=3), ""),
            (seekers[2], created_jobs[2], cvs[2], Application.Status.SUITABLE, None, ""),
            (seekers[5], created_jobs[3], cvs[5], Application.Status.HIRED, None, ""),
        ]
        for seeker, job, cv, st, iv_date, rej_reason in fpt_apps:
            Application.objects.get_or_create(
                applicant=seeker,
                job_post=job,
                defaults={
                    "cv": cv,
                    "status": st,
                    "interview_date": iv_date,
                    "rejected_reason": rej_reason,
                    "cover_letter": f"Xin chào {job.company.account.name}, tôi rất quan tâm đến vị trí {job.title}.",
                },
            )

        # 8. Follows, SavedJobs, Notifications, Reports
        for seeker in seekers[:4]:
            Follow.objects.get_or_create(job_seeker=seeker, company=companies[0])
        for seeker in seekers[:3]:
            Follow.objects.get_or_create(job_seeker=seeker, company=companies[1])
        Follow.objects.get_or_create(job_seeker=seekers[0], company=companies[2])

        SavedJob.objects.get_or_create(job_seeker=seekers[0], job_post=created_jobs[1])
        SavedJob.objects.get_or_create(job_seeker=seekers[0], job_post=created_jobs[3])

        Notification.objects.get_or_create(
            recipient=seekers[0].account,
            message="Hồ sơ ứng tuyển vị trí Senior Python / Django Backend Developer đã được mời phỏng vấn.",
            defaults={"link": "/applications"},
        )
        Notification.objects.get_or_create(
            recipient=companies[0].account,
            message="Bạn có 3 hồ sơ ứng tuyển mới đang chờ xem xét.",
            defaults={"link": "/jobs"},
        )

        # Pending reports for Admin Review Queue
        Report.objects.get_or_create(
            reporter=seekers[1].account,
            job_post=created_jobs[4],
            target_type=Report.TargetType.JOB_POST,
            defaults={
                "reason": "Mô tả mức lương chưa khớp với thông tin trao đổi qua điện thoại.",
                "status": Report.Status.PENDING,
            },
        )
        Report.objects.get_or_create(
            reporter=seekers[4].account,
            company=companies[5],
            target_type=Report.TargetType.COMPANY,
            defaults={
                "reason": "Địa chỉ văn phòng công ty chưa rõ ràng, đề nghị quản trị viên xác minh.",
                "status": Report.Status.PENDING,
            },
        )

        self.stdout.write(self.style.SUCCESS("Đã khởi tạo bộ dữ liệu mẫu đầy đủ cho JVN!"))
        self.stdout.write("  Admin   : admin@jvn.com / Admin@123")
        self.stdout.write("  Company : hr@fptsoftware.jvn.com / Company@123 (Level 3, 7 trạng thái hồ sơ)")
        self.stdout.write("  Company : careers@vng.jvn.com / Company@123 (Level 3)")
        self.stdout.write("  Seeker  : nguyenvanan@jvn.com / Seeker@123")
