# Slide Bảo vệ Khóa luận Tốt nghiệp — Hệ thống Tuyển dụng Trực tuyến JVN

---

## Slide 1: Trang bìa
- **Đề tài:** Xây dựng hệ thống tuyển dụng trực tuyến JVN
- **Đơn vị:** Khoa Công nghệ thông tin — Đại học Kinh tế Quốc dân (NEU)
- **Sinh viên thực hiện:** Nguyễn Minh Quang (MSV: 11236185 — Lớp CNTT 65C)
- **Giảng viên hướng dẫn:** ThS. Nguyễn Hùng Việt
- **Thời gian:** Tháng 11/2026

---

## Slide 2: Bài toán đặt ra & Thách thức thiết kế
**Bài toán nghiệp vụ:**
- **3 vai trò tách biệt:** Ứng viên (tìm việc, quản lý CV, ứng tuyển 7 trạng thái) — Nhà tuyển dụng (đăng tin, duyệt hồ sơ, thống kê) — Quản trị viên (kiểm duyệt, xử lý vi phạm).
- **Kiểm soát chất lượng 2 lớp:** Xác thực doanh nghiệp theo cấp độ trước khi đăng tin; phát hiện từ khóa vi phạm và buộc duyệt lại khi sửa nội dung.
- **Vận hành nhất quán:** Danh mục 2 tầng, tự động đóng tin hết hạn, xử lý báo cáo dây chuyền và lưu vết khóa tài khoản.

**Thách thức kỹ thuật:**
- **Bảo mật phiên & phân quyền:** Tránh lưu JWT ở `localStorage` (XSS), chặn truy cập chéo cổng/vai trò và lỗ hổng IDOR.
- **Đồng thời & toàn vẹn dữ liệu:** Chống *race condition* khi xử lý báo cáo vi phạm hoặc cập nhật nhiều bảng.
- **Kiến trúc & Hiệu năng:** Loại bỏ `circular import`, giảm tải server khi upload CV, đảm bảo chất lượng qua kiểm thử tự động.

---

## Slide 3: Giải pháp đề xuất — Hệ thống JVN
1. **Kiến trúc BFF & 3 cổng tên miền phụ** *(cấu hình `hosts`/Docker)*:
   - 1 codebase Next.js điều hướng qua `proxy.ts`: `jvn.com` (Ứng viên), `tuyendung.jvn.com` (NTD), `admin.jvn.com` (Quản trị).
   - JWT lưu hoàn toàn trong `httpOnly` cookie (`access` 15 phút, `refresh` 7 ngày, `sameSite=lax`); xoay vòng & blacklist refresh token.
   - Chặn IDOR (`get_owned_or_403`) và khóa phiên tức thời (`IsAuthenticatedAndNotLocked`).
2. **Kiểm soát chất lượng tin đăng khép kín:**
   - **Xác thực NTD 4 cấp (0–3):** Email (cấp 1) → Duyệt GPKD (cấp 2, được đăng tin) → Không có vi phạm `RESOLVED` (cấp 3).
   - **Sàng lọc 2 lớp:** Tự động (`check_job_content`) + duyệt thủ công; sửa `CONTENT_FIELDS` quay lại `PENDING`.
   - **Danh mục 2 tầng** (chỉ gắn nút lá đã duyệt) + **Celery Beat** tự động đóng tin quá hạn.
3. **Tối ưu vận hành & An toàn dữ liệu:**
   - Xử lý báo cáo dây chuyền với `@transaction.atomic` + `select_for_update()`.
   - Khóa NTD tự động ẩn tin đang mở và ghi nhật ký `AccountLockHistory`.
   - **Signed Direct Upload:** Trình duyệt tải CV thẳng lên Cloudinary.

---

## Slide 4: Phương pháp thiết kế & Hạ tầng (Approach & Infrastructure)
**Luồng kiến trúc tổng thể:**
`Browser (3 Subdomains)` → `Next.js 16 BFF (proxy.ts + /api/**)` → `Django 6.0 + DRF (4-Layer)` → `PostgreSQL 16` + `Redis / Celery`

**Approach (Kiến trúc phần mềm):**
- **Backend 4 tầng:** `views → services → selectors → serializers` (tách truy vấn đọc SQL khỏi giao dịch ghi `@transaction.atomic`).
- **Đồ thị phụ thuộc 1 chiều (7 apps):** `core → notifications → accounts → resumes → jobs → applications / reports → companies` *(model `Company` đặt ở `accounts`; app `companies` phụ trách thống kê/dashboard nên không gây `circular import`)*.
- **Frontend:** Zustand (trạng thái phiên) + TanStack Query (cache, polling 30s) + Axios interceptor xếp hàng refresh token.

**Infrastructure (Hạ tầng & Đóng gói):**
- **Docker Compose (6 services):** `db` (PostgreSQL 16), `redis` (Redis 7), `backend`, `celery-worker`, `celery-beat`, `frontend`.
- **Tác vụ bất đồng bộ:** Kích hoạt `.delay()` trong `transaction.on_commit` (email xác thực, cập nhật trạng thái đơn, thông báo hàng loạt).
- **Tích hợp ngoài:** Cloudinary, Google OAuth 2.0, SMTP Server, Swagger/OpenAPI (`/api/docs/`).

---

## Slide 5: Cơ sở dữ liệu & Dữ liệu thực nghiệm
**Lược đồ PostgreSQL (13 bảng nghiệp vụ chính):**
- *Danh tính & Kiểm toán:* `Account`, `JobSeeker`, `Company`, `AccountLockHistory`, `Follow`.
- *Hồ sơ & Tuyển dụng:* `CV`, `Tag`, `Category` (2 tầng), `JobPost`, `SavedJob`, `Application` (7 trạng thái).
- *Thông báo & Báo cáo:* `Notification` (index `(recipient, is_read)`), `Report` (2 `UniqueConstraint` có điều kiện).

**Dữ liệu thực nghiệm & Kiểm thử (`manage.py seed_data`):**
- **Tài khoản:** 1 Admin, **6 Doanh nghiệp** (5 Level 3 + 1 Pending GPKD), **6 Ứng viên**.
- **Nội dung:** Cây `Category` 2 tầng (Approved + 2 Pending), **12 JobPost** (9 `PUBLISHED` + 3 `PENDING`), bộ `Tag` kỹ năng.
- **Tương tác:** `Application` phủ đủ **7 trạng thái** cho biểu đồ thống kê, kèm `Follow`, `SavedJob`, `Notification`, `Report`.
- **Dữ liệu kiểm thử tự động:** Cô lập qua factory helpers trên PostgreSQL test DB, tự động rollback sau mỗi ca.

---

## Slide 6: Kỹ thuật & Các tình huống đối chứng (Techniques & Cases)
| Case / Kỹ thuật | Cách làm thông thường (Baseline) | Giải pháp & Kết quả trên JVN |
| :--- | :--- | :--- |
| **1. Kiểm duyệt tin (`check_job_content`)** | Chặn ở Serializer, trả HTTP 400 → mất dấu tin vi phạm. | Đặt ở **Service**: lưu `REJECTED` + `rejected_reason`; sửa `CONTENT_FIELDS` buộc quay lại `PENDING`. |
| **2. Tranh chấp báo cáo (`select_for_update`)** | Không khóa dòng → 2 Admin duyệt cùng `report_id` gây ghi đè. | Khóa dòng trong `@transaction.atomic` → Admin 1 xử lý dây chuyền; Admin 2 nhận **HTTP 404**. |
| **3. Thông báo (Polling vs WebSocket)** | WebSocket (ASGI + Channel Layer) tốn RAM, phức tạp auth qua BFF. | **Polling 30s** (`refetchIntervalInBackground: false`) qua BFF cookie, `COUNT(*)` trên index. |
| **4. Upload CV & Xếp hạng NTD** | Upload qua server tốn RAM; join nhiều bảng `COUNT` gây nhân chéo. | **Signed Direct Upload** lên Cloudinary; **4 `Subquery` + `OuterRef`** tính hạng trong 1 query. |

---

## Slide 7: Kết quả kiểm thử & Đánh giá (Evaluation Results)
**1. Kiểm thử tự động Backend (Django TestCase + DRF APIClient trên PostgreSQL):**
- **109 / 109 ca kiểm thử đạt (100%)** trên **20 tệp test**, phủ đủ **7/7 ứng dụng** (`accounts`: 38, `jobs`: 22, `applications`: 15, `companies`: 11, `resumes`: 10, `reports`: 7, `notifications`: 6).
- **Code Coverage đạt 97%** trên `apps` & `core` (2.342 / 2.408 câu lệnh; `applications` & `companies` 100%, `jobs`/`notifications`/`reports` 98%, `resumes` 97%, `core` 96%, `accounts` 95%).

**2. Kiểm thử chịu tải đọc (Locust 2.47.0 — 50 CCU, 20 giây):**
- **1.177 yêu cầu** trên **6 GET endpoint công khai**, **0% lỗi (100% thành công)**.
- Thông lượng TB **60,20 req/s**; phản hồi **TB 294 ms**, **p50 = 280 ms**, **p95 = 500 ms** *(trên 1 tiến trình Django dev)*.

**3. Đối chiếu mục tiêu:** Hoàn thành **7/7 nhóm yêu cầu** chức năng và phi chức năng đề ra.

---

## Slide 8: Tổng kết & Hướng phát triển (Overview & Future Work)
**Tổng kết (Overview):**
- Hoàn thiện hệ thống tuyển dụng trực tuyến **JVN Full-stack** (Django 6 + Next.js 16 BFF + PostgreSQL + Celery/Redis + Cloudinary + Docker Compose).
- Bảo mật phiên `httpOnly`, phân quyền RBAC/IDOR chặt chẽ, kiểm duyệt 2 lớp, xử lý báo cáo chống race condition; đạt **109/109 test (97% coverage)** và **60,20 req/s** tải đọc.

**Hạn chế & Hướng phát triển (Future Work):**
- **Tính năng mở rộng:** Hoàn thiện nhắn tin thời gian thực (`chats` + Django Channels/WebSocket) và gợi ý việc làm (NLP/ML từ kỹ năng CV).
- **Nâng cấp bảo mật & đồng thời:** Tích hợp **OTP SMS**, **DNS TXT Domain Verification**, và khóa bi quan ở đối tượng cha (`JobPost`/`Company`) khi 2 Admin duyệt 2 report khác ID cùng lúc.
- **Kiểm thử & Triển khai:** Đo Precision/Recall cho bộ lọc tin, bổ sung **E2E test (Playwright)** cho BFF và đo tải hỗn hợp (đọc + ghi) trên **Gunicorn + Nginx + HTTPS**.
