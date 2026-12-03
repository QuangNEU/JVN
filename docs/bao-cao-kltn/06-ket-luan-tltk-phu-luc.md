# KẾT LUẬN

Khóa luận **"Xây dựng hệ thống tuyển dụng trực tuyến JVN"** đã hoàn thành mục tiêu xây dựng một nền tảng tuyển dụng hoàn chỉnh cả phía máy chủ (Django 6.0, Django REST Framework, PostgreSQL, Celery, Redis, Cloudinary) và phía giao diện (Next.js 16 App Router, TypeScript, Tailwind CSS, Zustand, TanStack Query).

Về mặt kiến trúc và bảo mật, hệ thống triển khai thành công mô hình Backend for Frontend (BFF) lưu giữ cặp mã JWT trong cookie `httpOnly` kết hợp `sameSite=lax`, xoay vòng và thu hồi token, đồng thời phân tách không gian hoạt động của ba vai trò (Ứng viên, Nhà tuyển dụng, Quản trị viên) trên ba tên miền phụ từ cùng một mã nguồn Next.js. Phía backend tuân thủ cấu trúc 4 tầng (`views -> services -> selectors -> serializers`) và phân tầng phụ thuộc rõ ràng giữa 7 ứng dụng nghiệp vụ, giúp tách biệt logic đọc/ghi và tránh lỗi `circular import`.

Về mặt nghiệp vụ, JVN đã hiện thực hóa các cơ chế kiểm soát chất lượng và an toàn dữ liệu: xác thực doanh nghiệp phân cấp từ 0 đến 3, sàng lọc nội dung tin tuyển dụng tự động kết hợp duyệt thủ công và bắt buộc duyệt lại khi sửa nội dung, tải CV trực tiếp có ký số lên Cloudinary, cây danh mục 2 tầng bắt buộc gắn nút lá, quy trình ứng tuyển 7 trạng thái kèm thông báo bất đồng bộ qua Celery, báo cáo vi phạm xử lý dây chuyền với khóa dòng `select_for_update()`, khóa/mở khóa tài khoản tách biệt theo vai trò kèm nhật ký kiểm toán `AccountLockHistory`, và cơ chế thông báo qua HTTP Polling 30 giây. Toàn bộ hệ thống backend đã được kiểm chứng qua **109 ca kiểm thử tự động** phủ đủ **7/7 ứng dụng nghiệp vụ** chạy trên PostgreSQL với tỷ lệ đạt **100%**, độ bao phủ mã nguồn (**Code Coverage**) đạt **97%** và vượt qua bài kiểm thử chịu tải đọc bằng **Locust** ở mức **50 người dùng đồng thời** (1.177 yêu cầu, 0% lỗi, 60,20 req/s), đi kèm tài liệu API chuẩn OpenAPI/Swagger (`/api/docs/`) và cấu hình đóng gói Docker Compose.

Trong giai đoạn tiếp theo, hệ thống có nền tảng kiến trúc sẵn sàng để hoàn thiện nhắn tin thời gian thực qua WebSocket, bổ sung xác thực tên miền và OTP SMS thật, tích hợp mô hình học máy gợi ý việc làm và tiến hành kiểm thử chịu tải trước khi mở rộng quy mô vận hành.

---

# TÀI LIỆU THAM KHẢO

[1] Django Software Foundation, "Django Documentation (Version 6.0)," [Trực tuyến]. Có sẵn: https://docs.djangoproject.com/en/6.0/. [Truy cập ngày: 25-11-2026].

[2] Encode OSS Ltd., "Django REST Framework Documentation," [Trực tuyến]. Có sẵn: https://www.django-rest-framework.org/. [Truy cập ngày: 25-11-2026].

[3] The PostgreSQL Global Development Group, "PostgreSQL Documentation: Explicit Locking and Partial Unique Indexes," [Trực tuyến]. Có sẵn: https://www.postgresql.org/docs/current/explicit-locking.html. [Truy cập ngày: 25-11-2026].

[4] M. Jones, J. Bradley, và N. Sakimura, "JSON Web Token (JWT)," IETF RFC 7519, tháng 5/2015. [Trực tuyến]. Có sẵn: https://datatracker.ietf.org/doc/html/rfc7519. [Truy cập ngày: 25-11-2026].

[5] Celery Project, "Celery: Distributed Task Queue Documentation," [Trực tuyến]. Có sẵn: https://docs.celeryq.dev/. [Truy cập ngày: 25-11-2026].

[6] Vercel Inc., "Next.js App Router Documentation," [Trực tuyến]. Có sẵn: https://nextjs.org/docs/app. [Truy cập ngày: 25-11-2026].

[7] TanStack, "TanStack Query (React Query) Documentation," [Trực tuyến]. Có sẵn: https://tanstack.com/query/latest. [Truy cập ngày: 25-11-2026].

[8] OWASP Foundation, "OWASP Top Ten Web Application Security Risks (A01: Broken Access Control, A03: Injection, A07: Identification and Authentication Failures)," [Trực tuyến]. Có sẵn: https://owasp.org/www-project-top-ten/. [Truy cập ngày: 25-11-2026].

[9] IETF OAuth Working Group, "OAuth 2.0 for Browser-Based Applications (Backend for Frontend Pattern)," Internet-Draft. [Trực tuyến]. Có sẵn: https://datatracker.ietf.org/doc/html/draft-ietf-oauth-browser-based-apps. [Truy cập ngày: 25-11-2026].

[10] HackSoftware, "Django Styleguide: Services, Selectors and Layered Architecture," [Trực tuyến]. Có sẵn: https://github.com/HackSoftware/Django-Styleguide. [Truy cập ngày: 25-11-2026].

[11] Google Identity, "Verify the Google ID token on your server side," [Trực tuyến]. Có sẵn: https://developers.google.com/identity/gsi/web/guides/verify-google-id-token. [Truy cập ngày: 25-11-2026].

[12] Cloudinary Ltd., "Cloudinary Python SDK & Signed Upload Documentation," [Trực tuyến]. Có sẵn: https://cloudinary.com/documentation/upload_images#signed_upload. [Truy cập ngày: 25-11-2026].

---

# PHỤ LỤC

## Phụ lục A. Cấu trúc thư mục mã nguồn dự án JVN

```text
jvn/
├── jvn-server/                      # Backend Django + DRF
│   ├── jvn_api_server/
│   │   ├── settings/base.py         # Cấu hình chung, JWT, Throttle, Celery, Cloudinary
│   │   ├── celery.py                # Khởi tạo ứng dụng Celery
│   │   └── urls.py                  # Định tuyến gốc /api/*
│   ├── core/
│   │   ├── constants.py             # Hằng số dùng chung (HEADCOUNT_CHOICES, ...)
│   │   ├── exceptions.py            # Chuẩn hóa phản hồi ngoại lệ
│   │   ├── permission.py            # IsAuthenticatedAndNotLocked, have_role, get_owned_or_403
│   │   └── validator.py             # validate_tel, validate_html_tag, validate_file, check_job_content
│   └── apps/
│       ├── accounts/                # Tài khoản, Google OAuth, GPKD, Follow, Lock Seeker
│       ├── resumes/                 # Quản lý CV và Tag kỹ năng
│       ├── jobs/                    # Category 2 tầng, JobPost, SavedJob, Celery close expired
│       ├── applications/            # Ứng tuyển 7 trạng thái, gửi email Celery
│       ├── companies/               # Ranking công ty, Dashboard NTD/Admin, Lock Company, Level 3
│       ├── notifications/           # Thông báo đơn lẻ & hàng loạt
│       ├── reports/                 # Báo cáo vi phạm, cascade resolve & select_for_update
│       └── chats/                   # Khung mở rộng nhắn tin thời gian thực
└── jvn-client/                      # Frontend Next.js 16 (App Router) + BFF
    └── src/
        ├── proxy.ts                 # Phân luồng 3 tên miền phụ & kiểm tra cookie phiên
        ├── services/axios.ts        # Axios client, hàng đợi refresh token, xử lý account_locked
        ├── store/useAuthStore.ts    # Trạng thái phiên người dùng (Zustand)
        ├── features/                # Các mô-đun giao diện, hooks (TanStack Query), services
        └── app/
            ├── api/                 # Tầng BFF Route Handlers (đọc/ghi httpOnly cookie)
            ├── seeker-app/          # Không gian Ứng viên (jvn.com)
            ├── employer-app/        # Không gian Nhà tuyển dụng (tuyendung.jvn.com)
            └── admin-app/           # Không gian Quản trị viên (admin.jvn.com)
```

## Phụ lục B. Hướng dẫn cài đặt và chạy kiểm thử

### 1. Cài đặt và chạy Backend (`jvn-server`)

```powershell
cd jvn-server
.\venv\Scripts\activate
pip install -r requirements\base.txt
python manage.py migrate
python manage.py runserver
```

Chạy Celery Worker và Celery Beat trong hai cửa sổ dòng lệnh riêng:

```powershell
celery -A jvn_api_server worker -l info --pool=solo
celery -A jvn_api_server beat -l info
```

### 2. Khởi tạo dữ liệu mẫu & Chạy toàn bộ bộ kiểm thử tự động (109 ca)

```powershell
cd jvn-server
.\venv\Scripts\python.exe manage.py seed_data
.\venv\Scripts\python.exe -m coverage run --source=apps,core --omit="*/migrations/*,*/tests/*,*/tests.py,*/management/*,apps/chats/*,*/admin.py,*/apps.py,*/__init__.py" manage.py test accounts.tests applications.tests companies.tests jobs.tests notifications.tests reports.tests resumes.tests --verbosity=2
.\venv\Scripts\python.exe -m coverage report -m
```

Truy cập tài liệu API tương tác sau khi khởi chạy backend tại:
- Swagger UI: `http://127.0.0.1:8000/api/docs/`
- ReDoc: `http://127.0.0.1:8000/api/redoc/`
- OpenAPI Schema: `http://127.0.0.1:8000/api/schema/`

### 3. Triển khai nhanh toàn bộ hệ thống bằng Docker Compose

```powershell
docker compose up --build -d
```

### 4. Chạy kịch bản kiểm thử chịu tải (Locust)

```powershell
cd jvn-server
locust -f locustfile.py --host=http://127.0.0.1:8001 --headless -u 50 -r 10 -t 20s --csv=loadtest_report
```

### 5. Cài đặt và chạy Frontend thủ công (`jvn-client`)

```powershell
cd jvn-client
npm install
npm run dev
```

*(Lưu ý: cấu hình tệp `hosts` trỏ `jvn.com`, `tuyendung.jvn.com`, `admin.jvn.com` về `127.0.0.1` để truy cập đồng thời 3 tên miền phụ trên cổng `3000`.)*
