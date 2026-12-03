# CHƯƠNG 3. THIẾT KẾ HỆ THỐNG

## 3.1. Kiến trúc tổng thể hệ thống

Hệ thống JVN được thiết kế theo mô hình Client-Server tách rời, kết hợp mẫu **Backend for Frontend (BFF)** trên Next.js App Router và máy chủ API RESTful trên Django. Toàn bộ lưu lượng từ trình duyệt đi qua ứng dụng Next.js trước khi gọi tới Django API Server, nhờ đó các khóa xác thực JWT không bao giờ xuất hiện trong mã nguồn hoặc bộ nhớ đọc được của trình duyệt (Hình 3.1).

```mermaid
flowchart TB
    subgraph Client["Trình duyệt người dùng (3 tên miền phụ)"]
        D1["jvn.com (Ứng viên)"]
        D2["tuyendung.jvn.com (Nhà tuyển dụng)"]
        D3["admin.jvn.com (Quản trị viên)"]
    end

    subgraph NextJS["Next.js 16 (Frontend & BFF Layer)"]
        Proxy["proxy.ts (Định tuyến subdomain & Kiểm tra cookie)"]
        Pages["App Router UI (/seeker-app, /employer-app, /admin-app)"]
        BFF["API Route Handlers (/api/** - Đọc/Ghi httpOnly Cookie)"]
    end

    subgraph Backend["Django 6.0 + DRF (jvn-server)"]
        API["REST API (views -> services -> selectors -> serializers)"]
        Worker["Celery Worker & Celery Beat"]
    end

    subgraph Infra["Hạ tầng & Dịch vụ ngoài"]
        PG[("PostgreSQL")]
        Redis[("Redis Broker")]
        Cloud["Cloudinary (CV, Logo, GPKD)"]
        SMTP["SMTP Server (Email)"]
        Google["Google OAuth 2.0"]
    end

    D1 & D2 & D3 --> Proxy
    Proxy --> Pages
    Pages -- "Axios (/api/**, withCredentials)" --> BFF
    BFF -- "HTTP + Authorization: Bearer <JWT>" --> API
    API --> PG
    API --> Cloud
    API --> Google
    API -- "on_commit -> .delay()" --> Redis
    Redis --> Worker
    Worker --> PG
    Worker --> SMTP
```

*Hình 3.1. Kiến trúc tổng thể hệ thống JVN với mô hình BFF và 3 tên miền phụ*

### 3.1.1. Kiến trúc phân tầng Backend

Thay vì viết toàn bộ logic nghiệp vụ vào trong `views.py` hoặc `serializers.py` theo cách mặc định của Django REST Framework (dễ tạo ra các lớp "fat view" hoặc "fat serializer" khó tái sử dụng và khó kiểm thử), JVN tổ chức mỗi ứng dụng Django thành 4 tầng tách biệt (Hình 3.2):

```mermaid
flowchart LR
    Req["HTTP Request"] --> View["views.py\n(Tiếp nhận, phân quyền tầng HTTP, gọi service/selector)"]
    View --> SerIn["serializers.py (Input)\n(Kiểm tra kiểu, định dạng, trường bắt buộc)"]
    View --> Svc["services.py\n(Nghiệp vụ ghi, transaction.atomic, kiểm tra quyền sở hữu, gọi Celery)"]
    View --> Sel["selectors.py\n(Truy vấn đọc tối ưu: select_related, prefetch_related, annotate)"]
    Svc --> Model["models.py\n(Lược đồ DB, ràng buộc, chỉ mục)"]
    Sel --> Model
    Svc --> SerOut["serializers.py (Output)\n(Tuần tự hóa dữ liệu JSON)"]
    Sel --> SerOut
    SerOut --> Res["HTTP Response"]
```

*Hình 3.2. Sơ đồ phân tầng xử lý yêu cầu trong backend (`views -> services -> selectors -> serializers`)*

Sự tách bạch này mang lại lợi ích rõ ràng trong quá trình phát triển và bảo trì: `selectors.py` chỉ chứa các hàm đọc dữ liệu thuần túy, tập trung tối ưu hóa truy vấn SQL (`select_related`, `prefetch_related`, `Subquery`, `annotate`) để tránh lỗi truy vấn N+1; `services.py` giữ toàn bộ thao tác thay đổi trạng thái hệ thống và đảm bảo tính nguyên tử bằng `@transaction.atomic`; còn `serializers.py` chỉ đảm nhiệm kiểm tra định dạng dữ liệu đầu vào và chuyển đổi đối tượng sang JSON.

### 3.1.2. Đồ thị phụ thuộc một chiều giữa các ứng dụng Backend

Một lỗi kiến trúc hay gặp trong các dự án Django nhiều ứng dụng là việc các app nhập chéo lẫn nhau (ví dụ `accounts` gọi `jobs` và `jobs` lại gọi `accounts`), gây ra lỗi `circular import` và làm ranh giới nghiệp vụ bị mờ. JVN giải quyết bài toán này bằng quy tắc **phụ thuộc một chiều** (Hình 3.3 và Bảng 3.1).

```mermaid
flowchart BT
    Core["core (constants, permission, validator, exceptions, pagination)"]
    Notif["notifications"]
    Accounts["accounts"]
    Resumes["resumes"]
    Jobs["jobs"]
    Apps["applications"]
    Reports["reports"]
    Companies["companies (Tổng hợp: dashboard, ranking, lock company)"]

    Core --> Accounts
    Core --> Resumes
    Core --> Jobs
    Core --> Apps
    Core --> Reports
    Core --> Companies

    Notif --> Accounts
    Notif --> Jobs
    Notif --> Apps
    Notif --> Companies

    Accounts --> Resumes
    Accounts --> Jobs
    Accounts --> Apps
    Accounts --> Reports
    Accounts --> Companies

    Resumes --> Jobs
    Resumes --> Apps

    Jobs --> Apps
    Jobs --> Reports
    Jobs --> Companies

    Apps --> Companies
    Reports --> Companies
```

*Hình 3.3. Đồ thị phụ thuộc một chiều giữa các ứng dụng backend*

*Bảng 3.1. Bảng phân tầng phụ thuộc giữa các ứng dụng backend*

| Tầng | Ứng dụng | Phụ thuộc vào | Trách nhiệm chính |
| :--- | :--- | :--- | :--- |
| Tầng nền | `core` | Không (chỉ dùng `accounts.models.Account` ở type hint) | Quyền truy cập (`IsAuthenticatedAndNotLocked`, `get_owned_or_403`), kiểm tra tệp/nội dung, phân trang, xử lý ngoại lệ chung |
| Tầng hạ tầng thông báo | `notifications` | `accounts` (chỉ tham chiếu khóa ngoại `AUTH_USER_MODEL` ở tầng model) | Tạo thông báo đơn lẻ, tạo thông báo hàng loạt qua Celery, đánh dấu đã đọc |
| Tầng danh tính | `accounts` | `core`, `notifications.services` (gọi hàm tạo thông báo ở tầng service) | Mô hình `Account`, `JobSeeker`, `Company`, `Follow`, `AccountLockHistory`, đăng nhập, Google OAuth, xác thực email, GPKD, khóa ứng viên |
| Tầng hồ sơ | `resumes` | `accounts`, `core` | Mô hình `CV`, `Tag`, quản lý CV mặc định, công khai và ký số tải trực tiếp |
| Tầng việc làm | `jobs` | `accounts`, `resumes`, `notifications`, `core` | Mô hình `Category`, `JobPost`, `SavedJob`, kiểm duyệt tin, đóng tin hết hạn |
| Tầng ứng tuyển | `applications` | `accounts`, `jobs`, `resumes`, `notifications`, `core` | Mô hình `Application`, quy trình nộp đơn và cập nhật 7 trạng thái |
| Tầng báo cáo | `reports` | `accounts`, `jobs`, `core` | Mô hình `Report`, chống báo cáo trùng, xử lý dây chuyền với `select_for_update` |
| Tầng tổng hợp (trên cùng) | `companies` | `accounts`, `jobs`, `applications`, `reports`, `notifications`, `core` | Không có model riêng; tính điểm xếp hạng công ty, dashboard công ty và admin, tính cấp xác thực đầy đủ (cấp 3), khóa/mở khóa công ty kèm ẩn/hiện tin |

Cần lưu ý một ngoại lệ có chủ đích ở hai tầng dưới cùng: `notifications.models` giữ khóa ngoại tới `accounts.Account` (`AUTH_USER_MODEL`), trong khi `accounts.services` gọi `notifications.services.create_notification_service` để gửi thông báo khi duyệt/từ chối GPKD hoặc khóa ứng viên. Do ranh giới nhập chéo chỉ diễn ra giữa tầng `services` của `accounts` và `models` của `notifications` (không có hai tệp `models.py` hay hai tệp `services.py` nhập lẫn nhau), hệ thống không phát sinh lỗi `circular import` khi khởi tạo. Toàn bộ năm ứng dụng nghiệp vụ phía trên (`resumes`, `jobs`, `applications`, `reports`, `companies`) tuân thủ hoàn toàn chiều phụ thuộc từ trên xuống; đặc biệt, việc đặt `companies` ở tầng tổng hợp trên cùng giúp các nghiệp vụ liên quan nhiều bảng không làm ô nhiễm tầng `accounts` phía dưới.

## 3.2. Các quyết định thiết kế kỹ thuật trọng tâm

Trong quá trình thiết kế JVN, đề tài đã đối mặt với nhiều bài toán kỹ thuật thực tế và đưa ra 7 quyết định thiết kế chủ chốt sau đây.

### 3.2.1. Áp dụng mẫu BFF giấu JWT trong cookie `httpOnly` trên 3 tên miền phụ

Nếu frontend React/Next.js gọi trực tiếp tới Django API và lưu JWT vào `localStorage`, bất kỳ lỗ hổng XSS nào (kể cả từ thư viện bên thứ ba) đều có thể đọc và đánh cắp cả `accessToken` lẫn `refreshToken` [8], [9]. Do đó, JVN triển khai tầng BFF bằng Next.js Route Handlers (`/api/**`):

- Khi đăng nhập tại `/api/auth/login`, Route Handler gọi sang Django `/api/accounts/login/`, tách hai trường `access` và `refresh` ra khỏi phản hồi JSON và gắn vào cookie với cờ `httpOnly: true`, `sameSite: 'lax'`, `secure` ở môi trường production (`accessToken` sống 15 phút, `refreshToken` sống 7 ngày). Chỉ thông tin hồ sơ không nhạy cảm (`user`) và cookie `userRole` (dùng cho định tuyến) được trả về trình duyệt.
- **Phòng chống CSRF khi dùng cookie:** Vì cookie xác thực được trình duyệt tự động đính kèm theo tên miền, JVN kết hợp cờ `sameSite: 'lax'` (chặn trình duyệt gửi cookie trên các yêu cầu thay đổi trạng thái `POST`/`PATCH`/`DELETE` từ trang ngoài) cùng yêu cầu nội dung JSON (`Content-Type: application/json`, không thể gửi qua biểu mẫu HTML cross-site thông thường mà không kích hoạt CORS preflight) [8].
- Mọi lời gọi API từ trình duyệt gửi tới `/api/**` cùng nguồn gốc (same-origin) với `withCredentials: true`. Route Handler phía server Next.js đọc `accessToken` từ cookie, gắn vào header `Authorization: Bearer <token>` rồi chuyển tiếp sang Django.
- Một mã nguồn Next.js duy nhất phục vụ 3 tên miền phụ (`jvn.com`, `tuyendung.jvn.com`, `admin.jvn.com`) thông qua `src/proxy.ts`. Tệp proxy kiểm tra header `host`, viết lại đường dẫn nội bộ sang `/seeker-app`, `/employer-app` hoặc `/admin-app`, đồng thời chặn truy cập trái vai trò ngay ở biên mạng trước khi kết xuất trang.

### 3.2.2. Đặt logic kiểm tra nội dung tin (`check_job_content`) ở tầng Service thay vì Serializer

Một câu hỏi thiết kế quan trọng là nên đặt bộ lọc nội dung tin tuyển dụng (`check_job_content`) ở serializer hay service. Nếu đặt ở serializer và ném `ValidationError`, tin vi phạm sẽ bị từ chối ngay ở mức HTTP 400 và không để lại bản ghi nào trong cơ sở dữ liệu phục vụ theo dõi lịch sử vi phạm.

Trong JVN, `check_job_content(title, description)` chỉ trả về cặp giá trị `(is_suspicious, reason)` mà không ném ngoại lệ. Hàm `create_post_service` và `update_post_service` dùng kết quả này để quyết định trạng thái lưu vào DB (`REJECTED` kèm `rejected_reason` nếu nghi ngờ, hoặc `PENDING` nếu bình thường), đồng thời tạo thông báo phù hợp. Cách tách này giữ đúng trách nhiệm phân tầng theo HackSoftware Styleguide [10]: serializer kiểm tra định dạng hợp lệ, còn service quyết định chuyển đổi trạng thái nghiệp vụ. Hiện tại hệ thống vẫn trả `rejected_reason` (có nêu từ khóa bị bắt) để nhà tuyển dụng biết lý do chỉnh sửa; ở phiên bản mở rộng có thể ẩn chi tiết từ khóa và bổ sung cảnh báo tự động cho quản trị viên khi một tài khoản bị từ chối liên tiếp nhiều lần.

### 3.2.3. Bắt buộc duyệt lại khi chỉnh sửa các trường nội dung của `JobPost`

Để bịt lỗ hổng "đăng tin sạch để qua kiểm duyệt, sau đó sửa nội dung sang lừa đảo", hàm `update_post_service` định nghĩa tập trường nhạy cảm `CONTENT_FIELDS = {'title', 'descriptions', 'requirement', 'benefit'}`. Khi cập nhật tin, dịch vụ kiểm tra giao giữa các trường gửi lên và `CONTENT_FIELDS`. Nếu có thay đổi về nội dung, tin lập tức chạy lại `check_job_content(title, descriptions)` (bộ lọc tự động hiện quét tiêu đề và mô tả chính; các thay đổi trên `requirement` và `benefit` vẫn buộc tin quay về trạng thái `PENDING` để quản trị viên duyệt thủ công kèm thông báo hàng loạt tới toàn bộ Admin). Ngược lại, các cập nhật không đụng vào nội dung (ví dụ gia hạn `expiration_date` hoặc điều chỉnh `headcount`) không làm gián đoạn trạng thái `PUBLISHED` của tin.

### 3.2.4. Xử lý báo cáo dây chuyền theo mục tiêu và chống tranh chấp bằng `select_for_update`

Khi một tin tuyển dụng lừa đảo bị nhiều ứng viên báo cáo, quản trị viên không nên phải bấm duyệt từng bản ghi rời rạc. Hàm `_finalize_report_service` xác định bộ lọc mục tiêu (`_get_related_target_filter`) theo cặp `(target_type, job_post)` hoặc `(target_type, company)`, sau đó cập nhật đồng loạt tất cả các báo cáo `PENDING` còn lại trỏ tới cùng mục tiêu sang cùng trạng thái kết thúc (`RESOLVED` hoặc `DISMISSED`) kèm ghi chú tự động.

Để tránh tình huống hai quản trị viên cùng mở một báo cáo (`report_id`) và gửi yêu cầu xử lý đồng thời (race condition), truy vấn lấy báo cáo sử dụng `get_object_or_404(Report.objects.select_for_update(), pk=report_id, status=Report.Status.PENDING)` bên trong khối `@transaction.atomic`. PostgreSQL sẽ khóa dòng dữ liệu đó cho giao dịch thứ nhất; giao dịch thứ hai phải chờ giao dịch thứ nhất hoàn tất, sau đó truy vấn không còn tìm thấy bản ghi ở trạng thái `PENDING` và trả về HTTP 404 thay vì ghi đè trạng thái đã chốt. Cần lưu ý phạm vi khóa hiện tại bảo vệ trên cùng một `report_id`; trong trường hợp hiếm gặp hai quản trị viên xử lý đồng thời hai `report_id` khác nhau nhưng trỏ tới cùng một mục tiêu (một người `Resolve`, một người `Dismiss`), phiên bản mở rộng cần khóa bi quan thêm trên bản ghi mục tiêu (`JobPost` hoặc `Company`) để đảm bảo nhất quán tuyệt đối.

### 3.2.5. Tách hai đường khóa tài khoản theo vai trò thay vì dùng một API chung

Khóa một tài khoản ứng viên và khóa một tài khoản doanh nghiệp có hệ quả nghiệp vụ hoàn toàn khác nhau: khóa ứng viên chỉ cần bật cờ `is_locked` và ghi nhật ký, trong khi khóa doanh nghiệp còn phải ẩn toàn bộ tin tuyển dụng đang `PUBLISHED` (`is_hidden_by_lock = True`) và khôi phục lại đúng những tin đó khi mở khóa. Nếu gộp chung thành một endpoint duy nhất trong `accounts`, ứng dụng `accounts` buộc phải nhập `JobPost` từ `jobs`, phá vỡ kiến trúc phụ thuộc một chiều. Do đó, JVN tách rõ hai cặp đường dẫn:

- `/api/accounts/<id>/lock-seeker/` và `/unlock-seeker/` nằm trong `accounts`.
- `/api/companies/<id>/lock-company/` và `/unlock-company/` nằm trong `companies`.

Cả hai luồng đều kiểm tra chặt `role` của tài khoản đích (ví dụ gọi `lock-seeker` với ID của một doanh nghiệp sẽ trả về 404) và ghi chung vào bảng kiểm toán `AccountLockHistory`.

### 3.2.6. Chọn Polling 30 giây thay vì WebSocket cho tính năng thông báo

Ở giai đoạn triển khai hiện tại, hệ thống sử dụng cơ chế HTTP Polling thông qua TanStack Query (`useUnreadNotificationCount` gọi `GET /api/notifications/unread-count/` mỗi 30 giây, kèm `refetchIntervalInBackground: false`) thay vì mở kết nối WebSocket liên tục bằng Django Channels. Bảng 3.2 tổng hợp lý do lựa chọn này.

*Bảng 3.2. So sánh cơ chế Polling và WebSocket cho tính năng thông báo*

| Tiêu chí | HTTP Polling (30 giây) | WebSocket (Django Channels) | Đánh giá cho JVN |
| :--- | :--- | :--- | :--- |
| Yêu cầu độ trễ nghiệp vụ | Độ trễ tối đa 30 giây. | Tức thời (< 1 giây). | Thông báo tuyển dụng (duyệt tin, đổi trạng thái đơn) không đòi hỏi độ trễ mili-giây như nhắn tin. |
| Chi phí hạ tầng & vận hành | Dùng chung WSGI/HTTP hiện có, không cần giữ kết nối dài hạn. | Cần chạy ASGI server (Daphne/Uvicorn), cấu hình Channel Layer qua Redis, quản lý ngắt/kết nối lại. | Polling giảm độ phức tạp triển khai và lỗi rơi kết nối sau proxy/load balancer. |
| Tải truy vấn | Truy vấn `COUNT(*)` trên chỉ mục `(recipient, is_read)` rất nhẹ; tự dừng khi người dùng ẩn tab trình duyệt. | Giữ bộ nhớ RAM cho từng kết nối mở đồng thời. | Với quy mô vừa, Polling tối ưu hơn về chi phí tài nguyên và dễ kiểm soát qua DRF Throttling. |
| Tính tương thích BFF | Đi thẳng qua Route Handler `/api/notifications/unread-count` với `httpOnly` cookie có sẵn. | Cần cơ chế truyền/xác thực cookie hoặc ticket riêng trên giao thức `ws://`. | Polling giữ nguyên mô hình bảo mật BFF mà không cần ngoại lệ. |

### 3.2.7. Giới hạn cây danh mục 2 tầng và bắt buộc gắn nút lá cho `JobPost`

Cây danh mục không giới hạn độ sâu thường đòi hỏi truy vấn đệ quy (`WITH RECURSIVE`) tốn chi phí hoặc gây phân mảnh dữ liệu khi doanh nghiệp tạo các nhánh quá sâu. JVN giới hạn độ sâu tối đa 2 tầng (cha và con). Khi gán danh mục cho `JobPost`, hàm `get_valid_leaf_categories` sử dụng `annotate(approved_children_count=Count('children', filter=Q(children__status='APPROVED'))).filter(approved_children_count=0)` để đảm bảo mọi danh mục được gắn đều là nút lá đã duyệt. Nhờ đó, dữ liệu tin tuyển dụng luôn gắn với chuyên ngành cụ thể nhất, trong khi chức năng tìm kiếm theo danh mục cha vẫn tìm được toàn bộ tin thuộc các nhánh con nhờ hàm `expand_category_ids`.

## 3.3. Thiết kế cơ sở dữ liệu

### 3.3.1. Biểu đồ thực thể liên kết (ERD)

Cơ sở dữ liệu PostgreSQL của JVN gồm 13 bảng nghiệp vụ chính (không tính các bảng hệ thống của Django, SimpleJWT token blacklist và `django_celery_beat`). Quan hệ giữa các thực thể được thể hiện ở Hình 3.4.

```mermaid
erDiagram
    Account ||--o| JobSeeker : "1-1 (role=SEEKER)"
    Account ||--o| Company : "1-1 (role=COMPANY)"
    Account ||--o{ AccountLockHistory : "lock_history"
    Account ||--o{ AccountLockHistory : "performed_by"
    Account ||--o{ Notification : "recipient"
    Account ||--o{ Report : "reporter"
    Account ||--o{ Category : "created_by"

    JobSeeker ||--o{ CV : "cvs"
    JobSeeker ||--o{ Application : "applications"
    JobSeeker ||--o{ SavedJob : "saved_jobs"
    JobSeeker ||--o{ Follow : "following"

    Company ||--o{ JobPost : "job_posts"
    Company ||--o{ Follow : "followers"
    Company ||--o{ Report : "target_company"

    Category ||--o{ Category : "parent (2 levels)"
    JobPost }o--o{ Category : "job_category"
    JobPost }o--o{ Tag : "job_tags"
    CV }o--o{ Tag : "cv_tags"

    JobPost ||--o{ Application : "applications"
    JobPost ||--o{ SavedJob : "saved_by"
    JobPost ||--o{ Report : "target_jobpost"
    CV ||--o{ Application : "used_in"
```

*Hình 3.4. Biểu đồ thực thể liên kết (ERD) cơ sở dữ liệu JVN*

### 3.3.2. Đặc tả các bảng dữ liệu cốt lõi

*Bảng 3.3. Cấu trúc các bảng dữ liệu cốt lõi trong PostgreSQL*

| Bảng (Model) | Khóa chính & Khóa ngoại | Các trường quan trọng | Chỉ mục & Ràng buộc nổi bật |
| :--- | :--- | :--- | :--- |
| `Account` | `id` (PK) | `email` (unique, USERNAME_FIELD), `role` (ADMIN/SEEKER/COMPANY), `name`, `tel`, `email_verified`, `is_locked` | `email` duy nhất; bỏ trường `username` mặc định của Django |
| `AccountLockHistory` | `id` (PK), `account_id` (FK), `performed_by_id` (FK, SET_NULL) | `action` (LOCKED/UNLOCKED), `reason`, `created_at` | Lưu vết toàn bộ lịch sử khóa/mở khóa cho mục đích kiểm toán |
| `JobSeeker` | `account_id` (PK, 1-1 Account) | `github_urls` | Kế thừa khóa chính từ `Account` |
| `Company` | `account_id` (PK, 1-1 Account) | `description`, `headcount`, `province`, `ward`, `exact_address`, `logo`, `website`, `founded_date`, `tax_code`, `industry`, `business_cert_document`, `business_cert_status`, `business_cert_rejected_reason`, `business_cert_reviewed_at`, `is_promoted` | Trạng thái GPKD gồm 4 giá trị (`NOT_SUBMITTED`, `PENDING`, `APPROVED`, `REJECTED`) |
| `Follow` | `id` (PK), `job_seeker_id` (FK), `company_id` (FK) | `created_at` | `unique_together = ('job_seeker', 'company')` |
| `Tag` | `id` (PK) | `tag_name` (unique, max 20) | Dùng chung cho cả `CV` và `JobPost` |
| `CV` | `id` (PK), `job_seeker_id` (FK), `tags` (M2M) | `title`, `file` (Cloudinary), `level` (INTERN/FRESHER/JUNIOR/SENIOR), `is_default`, `is_public`, `created_at` | Cho phép mỗi ứng viên lưu nhiều CV và chọn một CV mặc định |
| `Category` | `id` (PK), `created_by_id` (FK), `parent_id` (FK self) | `title`, `status` (PENDING/APPROVED/REJECTED), `rejected_reason`, `created_at`, `updated_at` | Hỗ trợ phân cấp tối đa 2 tầng kiểm soát ở tầng service |
| `JobPost` | `id` (PK), `company_id` (FK), `tags` (M2M), `category` (M2M) | `title`, `descriptions`, `requirement`, `benefit`, `type` (FULLTIME/PARTTIME/HYBRID/REMOTE), `status` (PUBLISHED/CLOSED/PENDING/REJECTED), `level`, `experience_requirement`, `headcount`, `salary_min`, `salary_max`, `currency`, `is_negotiable`, `date_posted`, `expiration_date`, `is_deleted`, `view_count`, `rejected_reason`, `is_hidden_by_lock` | Chỉ mục: `(status, is_deleted)`, `(company)`, `(date_posted)`; mặc định sắp xếp `-created_at` |
| `SavedJob` | `id` (PK), `job_seeker_id` (FK), `job_post_id` (FK) | `created_at` | `unique_together = ('job_seeker', 'job_post')` |
| `Application` | `id` (PK), `applicant_id` (FK), `job_post_id` (FK), `cv_id` (FK, SET_NULL) | `status` (7 trạng thái), `employer_notes`, `interview_date`, `rejected_reason`, `cover_letter`, `date_applied`, `updated_at` | `UniqueConstraint(fields=['job_post', 'applicant'])`; chỉ mục trên `applicant`, `job_post`, `status` |
| `Notification` | `id` (PK), `recipient_id` (FK) | `message`, `link`, `is_read`, `created_at` | Chỉ mục ghép `(recipient, is_read)` tối ưu cho truy vấn đếm số chưa đọc khi polling |
| `Report` | `id` (PK), `reporter_id` (FK), `company_id` (FK), `job_post_id` (FK) | `target_type` (JOB_POST/COMPANY), `reason`, `status` (PENDING/RESOLVED/DISMISSED), `admin_note`, `created_at`, `reviewed_at` | Chỉ mục `(target_type, status)`; 2 `UniqueConstraint` có điều kiện cho `(reporter, job_post)` và `(reporter, company)` |

## 3.4. Thiết kế tương tác (Biểu đồ tuần tự)

### 3.4.1. Luồng đăng nhập BFF và làm mới token đồng thời

Khi người dùng đăng nhập, tầng BFF kiểm tra tên miền phụ khớp với vai trò trước khi cấp cookie `httpOnly`. Trong quá trình sử dụng, khi `accessToken` hết hạn sau 15 phút và nhiều thành phần giao diện cùng gửi yêu cầu nhận về HTTP 401, bộ chặn phản hồi (`axiosClient` interceptor) sử dụng cờ `isRefreshing` và hàng đợi `failedQueue` để chỉ gọi `POST /api/auth/refresh` một lần duy nhất, sau đó phát lại toàn bộ các yêu cầu đang chờ (Hình 3.5).

```mermaid
sequenceDiagram
    participant Browser as Trình duyệt (Axios)
    participant BFF as Next.js Route Handler
    participant Django as Django API (SimpleJWT)

    Browser->>BFF: POST /api/auth/login (email, password)
    BFF->>Django: POST /api/accounts/login/
    Django-->>BFF: 200 { access, refresh, user }
    BFF->>BFF: Kiểm tra role khớp subdomain
    BFF-->>Browser: 200 { user } + Set-Cookie(accessToken, refreshToken [httpOnly])

    Note over Browser,Django: Sau 15 phút, accessToken hết hạn và 2 API gọi đồng thời
    Browser->>BFF: Request 1 & Request 2
    BFF->>Django: Chuyển tiếp kèm Bearer token hết hạn
    Django-->>BFF: 401 Unauthorized
    BFF-->>Browser: 401 Unauthorized
    Browser->>Browser: Request 1 bật isRefreshing=true, Request 2 vào failedQueue
    Browser->>BFF: POST /api/auth/refresh (kèm refreshToken cookie)
    BFF->>Django: POST /api/accounts/token/refresh/
    Django-->>BFF: 200 { access mới, refresh mới } (xoay vòng & blacklist token cũ)
    BFF-->>Browser: 200 + Set-Cookie mới
    Browser->>Browser: processQueue() rồi gửi lại Request 1 & Request 2
```

*Hình 3.5. Biểu đồ tuần tự luồng đăng nhập BFF và làm mới token đồng thời*

### 3.4.2. Luồng tạo và chỉnh sửa tin tuyển dụng kèm kiểm duyệt

Hình 3.6 mô tả trình tự xử lý khi nhà tuyển dụng tạo mới hoặc chỉnh sửa nội dung tin tuyển dụng, bao gồm kiểm tra cấp xác thực, kiểm tra danh mục nút lá, bộ lọc `check_job_content` và gửi thông báo bất đồng bộ qua Celery.

```mermaid
sequenceDiagram
    participant Company as Nhà tuyển dụng
    participant View as CompanyJobPostView / DetailView
    participant Svc as jobs.services
    participant Val as check_job_content
    participant DB as PostgreSQL
    participant Celery as Celery / Redis

    Company->>View: POST /api/jobs/jobposts/ (hoặc PATCH /<id>/)
    View->>Svc: create_post_service / update_post_service
    Svc->>DB: Kiểm tra get_company_verification_level >= 2
    Svc->>DB: Kiểm tra get_valid_leaf_categories(category_ids)
    Svc->>Val: check_job_content(title, descriptions)
    Val-->>Svc: (is_suspicious, reason)
    alt is_suspicious == True
        Svc->>DB: Lưu JobPost (status=REJECTED, rejected_reason=reason)
        Svc->>DB: Tạo Notification cho NTD
        Svc->>Celery: on_commit kích hoạt gửi email (nếu là thao tác sửa tin)
    else Nội dung sạch
        Svc->>DB: Lưu JobPost (status=PENDING)
        Svc->>Celery: on_commit kích hoạt thông báo hàng loạt cho Admin (khi sửa tin)
    end
    Svc-->>View: JobPost
    View-->>Company: 201 Created / 200 OK
```

*Hình 3.6. Biểu đồ tuần tự luồng tạo và cập nhật tin tuyển dụng kèm kiểm duyệt nội dung*

### 3.4.3. Luồng xử lý báo cáo vi phạm chống tranh chấp đồng thời

Hình 3.7 thể hiện cách PostgreSQL khóa mức dòng (`select_for_update`) giúp ngăn xung đột khi hai quản trị viên cùng bấm xử lý một báo cáo.

```mermaid
sequenceDiagram
    participant A1 as Admin 1
    participant A2 as Admin 2
    participant Svc as reports.services
    participant DB as PostgreSQL

    A1->>Svc: POST /api/reports/<id>/resolve/
    A2->>Svc: POST /api/reports/<id>/dismiss/ (gần như cùng lúc)
    Svc->>DB: [TX1] BEGIN SELECT Report WHERE id và status=PENDING FOR UPDATE
    Svc->>DB: [TX2] BEGIN SELECT FOR UPDATE (phải chờ khóa từ TX1)
    Svc->>DB: [TX1] UPDATE các Report PENDING cùng target thành RESOLVED
    Svc->>DB: [TX1] UPDATE Report hiện tại thành RESOLVED và COMMIT
    Svc-->>A1: 200 OK
    DB-->>Svc: [TX2] Khóa được giải phóng, không còn bản ghi status='PENDING'
    Svc-->>A2: 404 / 409 Conflict (báo cáo đã được xử lý)
```

*Hình 3.7. Biểu đồ tuần tự luồng xử lý báo cáo vi phạm với `select_for_update`*

### 3.4.4. Luồng khóa và mở khóa tài khoản doanh nghiệp

Hình 3.8 minh họa luồng khóa doanh nghiệp thuộc ứng dụng `companies`, cho thấy cách hệ thống đảm bảo đồng bộ giữa trạng thái tài khoản, hiển thị tin tuyển dụng và phiên đang hoạt động của doanh nghiệp đó.

```mermaid
sequenceDiagram
    participant Admin as Quản trị viên
    participant Svc as companies.services
    participant DB as PostgreSQL
    participant Celery as Celery / Redis
    participant Comp as Phiên NTD đang mở

    Admin->>Svc: POST /api/companies/<id>/lock-company/ (reason)
    Svc->>DB: Kiểm tra role=COMPANY và is_locked=False
    Svc->>DB: Account.is_locked = True
    Svc->>DB: Tạo bản ghi AccountLockHistory (LOCKED)
    Svc->>DB: JobPost(company, status=PUBLISHED).update(is_hidden_by_lock=True)
    Svc->>DB: Tạo Notification cho NTD
    Svc->>Celery: on_commit kích hoạt gửi email thông báo khóa tài khoản
    Svc-->>Admin: 200 OK

    Comp->>DB: Gửi bất kỳ API nào với accessToken cũ
    Note right of Comp: IsAuthenticatedAndNotLocked chặn ngay
    DB-->>Comp: 403 { code: "account_locked" }
    Comp->>Comp: Axios tự gọi /api/auth/logout và chuyển hướng /login?reason=locked
```

*Hình 3.8. Biểu đồ tuần tự luồng khóa và mở khóa tài khoản doanh nghiệp*

## 3.5. Thiết kế giao diện lập trình ứng dụng (REST API)

Toàn bộ API của JVN tuân theo phong cách REST, sử dụng định dạng JSON, mã trạng thái HTTP chuẩn và phân nhóm theo 7 tiền tố ứng dụng dưới `/api/`.

*Bảng 3.4. Danh sách API nhóm Tài khoản và Xác thực (`/api/accounts/`)*

| Phương thức | Đường dẫn | Quyền truy cập | Mô tả chức năng |
| :--- | :--- | :--- | :--- |
| POST | `/register/` | Public | Đăng ký tài khoản Ứng viên hoặc Nhà tuyển dụng |
| POST | `/login/` | Public (5/phút) | Đăng nhập email/mật khẩu, trả cặp JWT và thông tin người dùng |
| POST | `/google-login/` | Public | Đăng nhập/đăng ký bằng Google ID Token |
| POST | `/token/refresh/` | Public | Làm mới `accessToken` và xoay vòng `refreshToken` |
| POST | `/logout/` | Authenticated | Thu hồi (blacklist) `refreshToken` |
| GET, PATCH | `/profile/` | Authenticated | Xem và cập nhật thông tin hồ sơ theo vai trò |
| POST | `/password/change/` | Authenticated | Đổi mật khẩu khi đã đăng nhập |
| POST | `/password/forgot/`, `/password/reset/` | Public | Gửi liên kết đặt lại mật khẩu và xác nhận mật khẩu mới |
| POST | `/email/send-verification/`, `/email/confirm/` | Auth / Public | Gửi email xác thực (Celery) và xác nhận mã ký số (hạn 30 phút) |
| POST, GET | `/follow/<company_id>/`, `/follow/` | Seeker | Bật/tắt theo dõi công ty, xem danh sách công ty đang theo dõi |
| GET | `/follow/<company_id>/status/` | Seeker | Kiểm tra trạng thái đang theo dõi một công ty |
| POST | `/business-cert/submit/` | Company | Nộp tệp giấy phép kinh doanh (PDF/DOC/DOCX/JPG/PNG <= 5 MB) |
| GET | `/business-cert/` | Admin | Danh sách hồ sơ giấy phép kinh doanh (lọc theo trạng thái) |
| POST | `/business-cert/<company_id>/approve/`, `/reject/` | Admin | Duyệt hoặc từ chối giấy phép kinh doanh kèm thông báo |
| GET | `/admin-list/` | Admin | Danh sách tài khoản (lọc theo vai trò, trạng thái khóa) |
| POST | `/<account_id>/lock-seeker/`, `/unlock-seeker/` | Admin | Khóa/mở khóa tài khoản Ứng viên kèm audit log |
| GET | `/<account_id>/lock-history/` | Admin | Tra cứu lịch sử khóa/mở khóa của một tài khoản |

*Bảng 3.5. Danh sách API nhóm Tin tuyển dụng và Danh mục (`/api/jobs/`)*

| Phương thức | Đường dẫn | Quyền truy cập | Mô tả chức năng |
| :--- | :--- | :--- | :--- |
| GET | `/category/public/` | Public | Cây danh mục 2 tầng đã duyệt (`APPROVED`) |
| POST | `/category/create/` | Company (>= Lv2) / Admin | Đề xuất danh mục mới (`PENDING`) hoặc tạo duyệt ngay (`APPROVED`) |
| GET | `/category/`, `/category/my-requests/` | Admin / Company | Danh sách danh mục theo trạng thái cho Admin hoặc yêu cầu của NTD |
| POST | `/category/<id>/approve/`, `/deny/`, `/resubmit/` | Admin / Company | Duyệt, từ chối kèm lý do, hoặc gửi duyệt lại danh mục bị từ chối |
| GET | `/jobposts/public/` | Public | Tìm kiếm và lọc tin công khai (từ khóa, địa điểm, lương, cấp bậc, hình thức, danh mục) |
| GET, POST | `/jobposts/` | Company (>= Lv2) | Danh sách tin của công ty; tạo tin mới kèm `check_job_content` |
| GET, PATCH, DELETE | `/jobposts/<post_id>/` | Public / Owner Company | Xem chi tiết (tăng `view_count`), sửa tin (duyệt lại nếu đổi nội dung), xóa mềm |
| GET | `/job-post/admin-review/` | Admin | Danh sách tin tuyển dụng phục vụ kiểm duyệt |
| POST | `/job-post/<id>/approve/`, `/reject/` | Admin | Duyệt tin (thông báo người theo dõi) hoặc từ chối kèm lý do |
| GET | `/expiring-soon/` | Company | Lấy tối đa 5 tin sắp hết hạn trong vòng 3 ngày tới |
| POST, GET | `/saved/<job_post_id>/`, `/saved/` | Seeker | Lưu/bỏ lưu tin tuyển dụng; danh sách tin đã lưu |
| GET | `/saved/<job_post_id>/status/` | Public / Seeker | Kiểm tra tin đã được ứng viên lưu hay chưa |

*Bảng 3.6. Danh sách API nhóm Hồ sơ CV và Thẻ kỹ năng (`/api/resumes/`)*

| Phương thức | Đường dẫn | Quyền truy cập | Mô tả chức năng |
| :--- | :--- | :--- | :--- |
| POST | `/cv/upload-signature/` | Seeker | Kiểm tra metadata và ký tham số tải CV trực tiếp lên Cloudinary (Signed Direct Upload) |
| GET, POST | `/cv/` | Seeker | Danh sách CV của ứng viên; lưu hồ sơ CV mới (qua `file_public_id` đã ký hoặc tệp trực tiếp) |
| GET, DELETE | `/cv/<cv_id>/` | Owner Seeker | Xem chi tiết hoặc xóa CV |
| PATCH | `/cv/<cv_id>/update` | Owner Seeker | Cập nhật tiêu đề, cấp bậc, tệp hoặc thẻ kỹ năng của CV |
| POST | `/cv/<cv_id>/set-default/` | Owner Seeker | Đặt một CV làm hồ sơ mặc định |
| POST | `/cv/<cv_id>/public` | Owner Seeker | Bật/tắt chế độ công khai CV |
| GET | `/tags/` | Public / Auth | Danh sách thẻ kỹ năng dùng chung cho CV và tin tuyển dụng |

*Bảng 3.7. Danh sách API nhóm Ứng tuyển (`/api/applications/`)*

| Phương thức | Đường dẫn | Quyền truy cập | Mô tả chức năng |
| :--- | :--- | :--- | :--- |
| POST | `/apply/<job_post_id>/` | Seeker | Nộp đơn ứng tuyển bằng CV cá nhân kèm thư giới thiệu |
| GET | `/me/application/` | Seeker | Danh sách đơn ứng tuyển đã nộp của ứng viên |
| GET | `/job/<post_id>/` | Owner Company | Danh sách hồ sơ ứng tuyển vào một tin của doanh nghiệp |
| PATCH | `/update_status/<application_id>` | Owner Company | Cập nhật trạng thái đơn (7 trạng thái), gửi thông báo và email |
| GET, POST | `/check-applied/<id>/`, `/check-applied/bulk/` | Seeker | Kiểm tra trạng thái đã ứng tuyển cho một hoặc nhiều tin |

*Bảng 3.8. Danh sách API nhóm Doanh nghiệp và Thống kê (`/api/companies/`)*

| Phương thức | Đường dẫn | Quyền truy cập | Mô tả chức năng |
| :--- | :--- | :--- | :--- |
| GET | `/featured/`, `/search/`, `/<company_id>/` | Public | Doanh nghiệp nổi bật theo điểm xếp hạng, tìm kiếm và chi tiết công ty |
| GET | `/me/verification-status/` | Company | Trả về trạng thái email, GPKD và cấp xác thực đầy đủ (0 đến 3) |
| GET | `/dashboard-summary/` | Company | Tổng tin đang mở, tổng đơn ứng tuyển, tổng lượt xem |
| GET | `/application-status-breakdown/` | Company | Thống kê số lượng đơn theo 7 trạng thái |
| GET | `/jobs-pending-review/` | Company | Top 5 tin đang mở có nhiều đơn ở trạng thái `SENT`/`RECEIVED` nhất |
| GET | `/system-overview/`, `/job-conversion/` | Admin | Thống kê tổng quan toàn hệ thống và tỷ lệ tin có đơn ứng tuyển |
| POST | `/<account_id>/lock-company/`, `/unlock-company/` | Admin | Khóa/mở khóa doanh nghiệp kèm tự động ẩn/khôi phục tin đang mở |

*Bảng 3.9. Danh sách API nhóm Thông báo và Báo cáo (`/api/notifications/`, `/api/reports/`)*

| Phương thức | Đường dẫn | Quyền truy cập | Mô tả chức năng |
| :--- | :--- | :--- | :--- |
| GET | `/api/notifications/` | Authenticated | Danh sách thông báo mới nhất của người dùng |
| GET | `/api/notifications/unread-count/` | Authenticated | Số lượng thông báo chưa đọc (được gọi định kỳ mỗi 30 giây) |
| POST | `/api/notifications/<id>/read/`, `/mark-all-read/` | Authenticated | Đánh dấu đã đọc một hoặc toàn bộ thông báo |
| POST | `/api/reports/` | Seeker | Gửi báo cáo vi phạm đối với tin tuyển dụng hoặc doanh nghiệp |
| GET | `/api/reports/admin/` | Admin | Danh sách báo cáo vi phạm (hỗ trợ lọc theo trạng thái) |
| POST | `/api/reports/<id>/resolve/`, `/dismiss/` | Admin | Giải quyết hoặc bác bỏ báo cáo (kèm xử lý dây chuyền) |
