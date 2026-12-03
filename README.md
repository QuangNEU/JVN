# JVN — Hệ thống Tuyển dụng Trực tuyến

Đề tài: **Xây dựng hệ thống tuyển dụng trực tuyến JVN** — Khoa Công nghệ thông tin, Đại học Kinh tế Quốc dân (NEU).

## 1. Giới thiệu & Điểm nổi bật kiến trúc
- **Kiến trúc BFF & 3 tên miền phụ:** Lưu JWT trong `httpOnly` cookie trên Next.js Route Handlers (`/api/**`), tách 3 không gian độc lập:
  - Ứng viên: `http://jvn.com:3000`
  - Nhà tuyển dụng: `http://tuyendung.jvn.com:3000`
  - Quản trị viên: `http://admin.jvn.com:3000`
- **Backend phân tầng 4 lớp:** `views → services → selectors → serializers`, đồ thị phụ thuộc rõ ràng trên 7 ứng dụng nghiệp vụ (`accounts`, `resumes`, `jobs`, `applications`, `companies`, `notifications`, `reports`).
- **Tải CV trực tiếp có ký số (Signed Direct Upload):** Backend ký tham số qua `POST /api/resumes/cv/upload-signature/`, trình duyệt gửi thẳng tệp PDF/DOCX lên Cloudinary, giảm tải băng thông/RAM cho máy chủ.
- **Kiểm soát chất lượng & an toàn dữ liệu:** Xác thực doanh nghiệp cấp 0–3, sàng lọc tin tuyển dụng tự động (`check_job_content`), duyệt lại khi sửa nội dung (`CONTENT_FIELDS`), xử lý báo cáo vi phạm dây chuyền chống race condition (`select_for_update`), khóa tài khoản kèm nhật ký kiểm toán (`AccountLockHistory`).
- **Kiểm thử & Hiệu năng:** **109/109 ca kiểm thử tự động đạt (100%)**, độ bao phủ mã nguồn (**Code Coverage**) đạt **97%**, kiểm thử chịu tải **Locust 50 người dùng đồng thời** đạt **60,20 req/s (0% lỗi)**.

## 2. Cấu trúc thư mục
```text
├── Readme.md                # Tài liệu mô tả và hướng dẫn cài đặt
└── Source/
    ├── docker-compose.yml   # Đóng gói toàn bộ 6 dịch vụ (DB, Redis, API, Celery, FE)
    ├── jvn-server/          # Backend Django 6.0 + DRF + PostgreSQL + Celery + Redis
    │   ├── apps/            # 7 ứng dụng nghiệp vụ + khung chats
    │   ├── core/            # Phân quyền, chống IDOR, validator, exception handler
    │   ├── jvn_api_server/  # Settings, URLs, Swagger (/api/docs/), Celery
    │   ├── requirements/    # Danh sách thư viện Python (base.txt)
    │   └── locustfile.py    # Kịch bản kiểm thử chịu tải Locust
    └── jvn-client/          # Frontend Next.js 16 (App Router) + TypeScript + Tailwind + BFF
```

## 3. Hướng dẫn cài đặt và chạy (từ mã nguồn giải nén)

### Bước 1: Chuẩn bị biến môi trường & tệp `hosts`
1. Mở thư mục `Source/` sau khi giải nén:
   ```powershell
   cd Source
   ```
2. Tạo tệp cấu hình môi trường từ file mẫu:
   ```powershell
   copy jvn-server\.env.example jvn-server\.env
   copy jvn-client\.env.example jvn-client\.env.local
   ```
   *(Điền các giá trị `SECRET_KEY`, `DB_*`, `EMAIL_*`, `CLOUDINARY_*` vào `jvn-server\.env`.)*
3. Cấu hình tệp `hosts` của hệ điều hành (`C:\Windows\System32\drivers\etc\hosts` trên Windows hoặc `/etc/hosts` trên Linux/macOS) trỏ 3 tên miền phụ về `127.0.0.1`:
   ```text
   127.0.0.1 jvn.com
   127.0.0.1 tuyendung.jvn.com
   127.0.0.1 admin.jvn.com
   ```

### Bước 2 (Cách A): Chạy nhanh toàn bộ hệ thống bằng Docker Compose
```powershell
docker compose up --build -d
```
*(Hệ thống tự động chạy PostgreSQL, Redis, migrate CSDL, nạp dữ liệu mẫu `seed_data`, Celery Worker/Beat và Next.js Frontend.)*

### Bước 2 (Cách B): Chạy trực tiếp trên máy cục bộ (Local)
Yêu cầu máy đã cài **Python 3.12+**, **Node.js 20+**, **PostgreSQL** và **Redis**:

1. **Khởi chạy Backend (`jvn-server`):**
   ```powershell
   cd jvn-server
   python -m venv venv
   .\venv\Scripts\activate
   pip install -r requirements\base.txt
   python manage.py migrate
   python manage.py seed_data
   python manage.py runserver
   ```
2. **Khởi chạy Frontend (`jvn-client`) ở cửa sổ dòng lệnh mới:**
   ```powershell
   cd jvn-client
   npm install
   npm run dev
   ```

## 4. Tài khoản Demo (`manage.py seed_data`)
| Vai trò | Cổng truy cập | Email | Mật khẩu |
| :--- | :--- | :--- | :--- |
| Quản trị viên | `http://admin.jvn.com:3000/login` | `admin@jvn.com` | `Admin@123` |
| Nhà tuyển dụng | `http://tuyendung.jvn.com:3000/login` | `hr@fptsoftware.jvn.com` | `Company@123` |
| Ứng viên | `http://jvn.com:3000/login` | `nguyenvanan@jvn.com` | `Seeker@123` |
| Tài liệu API | `http://127.0.0.1:8000/api/docs/` | *(Công khai)* | — |

## 5. Chạy kiểm thử tự động & Kiểm thử chịu tải
```powershell
cd jvn-server
.\venv\Scripts\python.exe -m coverage run --source=apps,core --omit="*/migrations/*,*/tests/*,*/tests.py,*/management/*,apps/chats/*,*/admin.py,*/apps.py,*/__init__.py" manage.py test accounts.tests applications.tests companies.tests jobs.tests notifications.tests reports.tests resumes.tests
.\venv\Scripts\python.exe -m coverage report -m
locust -f locustfile.py --host=http://127.0.0.1:8001 --headless -u 50 -r 10 -t 20s
```
