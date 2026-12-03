# CHƯƠNG 4. TRIỂN KHAI HỆ THỐNG

## 4.1. Môi trường cài đặt và kiến trúc triển khai

Hệ thống JVN được phát triển và chạy thử nghiệm trên môi trường tách biệt giữa hai kho mã nguồn đặt trong cùng thư mục dự án: `jvn-server` (Django 6.0.7 + DRF 3.17.1) và `jvn-client` (Next.js 16.2.10 + React 19.2.4 + TypeScript 5). Để mô phỏng chính xác cơ chế phân vùng 3 tên miền phụ trong môi trường phát triển cục bộ, tệp cấu hình `hosts` của hệ điều hành ánh xạ ba tên miền `jvn.com`, `tuyendung.jvn.com` và `admin.jvn.com` về `127.0.0.1`, kết hợp cấu hình `ALLOWED_HOSTS` và `CORS_ALLOWED_ORIGINS` trong `jvn_api_server/settings/base.py`.

```mermaid
flowchart LR
    subgraph DevHost["Máy chủ triển khai cục bộ / thử nghiệm"]
        Next["Next.js Server (:3000)\njvn.com | tuyendung.jvn.com | admin.jvn.com"]
        Django["Django API Server (:8000)\njvn_api_server"]
        CeleryW["Celery Worker\n(Gửi email, bulk notif)"]
        CeleryB["Celery Beat\n(close_expired_jobs_task)"]
        PG[("PostgreSQL (:5432)")]
        Redis[("Redis (:6379)")]
    end

    Cloud["Cloudinary API\n(Lưu CV, Logo, GPKD)"]
    SMTP["SMTP Server\n(TLS)"]
    Google["Google OAuth2"]

    Next -- "BFF -> HTTP + Bearer JWT" --> Django
    Django --> PG
    Django --> Redis
    Django --> Cloud
    Django --> Google
    Redis --> CeleryW
    CeleryB --> Redis
    CeleryW --> PG
    CeleryW --> SMTP
```

*Hình 4.1. Kiến trúc triển khai cục bộ và môi trường chạy dịch vụ JVN*

Các tham số nhạy cảm như `SECRET_KEY`, chuỗi kết nối PostgreSQL, `REDIS_URL`, khóa `CLOUDINARY_*`, thông tin `EMAIL_HOST_*` và `GOOGLE_CLIENT_ID` đều được nạp từ tệp `.env` qua thư viện `python-dotenv`, không đưa trực tiếp vào mã nguồn. Bảng 4.1 tổng hợp các thông số bảo mật JWT và giới hạn tần suất yêu cầu được cấu hình mặc định trên backend.

*Bảng 4.1. Cấu hình các tham số JWT và giới hạn tần suất (Throttling)*

| Nhóm cấu hình | Tham số | Giá trị | Mục đích |
| :--- | :--- | :--- | :--- |
| SimpleJWT | `ACCESS_TOKEN_LIFETIME` | 15 phút | Giới hạn thời gian tồn tại của access token |
| SimpleJWT | `REFRESH_TOKEN_LIFETIME` | 7 ngày | Duy trì phiên đăng nhập không cần nhập lại mật khẩu |
| SimpleJWT | `ROTATE_REFRESH_TOKENS` | `True` | Cấp refresh token mới sau mỗi lần làm mới phiên |
| SimpleJWT | `BLACKLIST_AFTER_ROTATION` | `True` | Đưa refresh token cũ vào danh sách đen ngay sau khi xoay vòng |
| DRF Throttling | `anon` | 30 yêu cầu/phút | Hạn chế thu thập dữ liệu tự động từ khách chưa đăng nhập |
| DRF Throttling | `user` | 100 yêu cầu/phút | Bảo vệ tài nguyên máy chủ trước yêu cầu dày đặc |
| DRF Throttling | `login` | 5 yêu cầu/phút | Ngăn tấn công dò mật khẩu (brute-force) tại điểm cuối đăng nhập |
| DRF Permissions | `DEFAULT_PERMISSION_CLASSES` | `IsAuthenticated`, `IsAuthenticatedAndNotLocked` | Chặn mọi yêu cầu chưa đăng nhập hoặc từ tài khoản đã bị khóa |

## 4.2. Triển khai các mô-đun cốt lõi phía Backend

Toàn bộ 7 ứng dụng nghiệp vụ đang hoạt động (`accounts`, `resumes`, `jobs`, `applications`, `companies`, `notifications`, `reports`) được đặt trong thư mục `jvn-server/apps/` và thêm vào `sys.path` tại `settings/base.py`. Mô-đun `chats` hiện có khung cấu trúc thư mục (`selectors.py`, `urls.py`, `middleware.py`) phục vụ mở rộng nhắn tin thời gian thực ở giai đoạn sau và chưa gắn vào `INSTALLED_APPS`.

### 4.2.1. Phân quyền, chống IDOR và kiểm tra tệp dùng chung (`core`)

Thư mục `core/` tập trung các thành phần bảo mật và kiểm tra dữ liệu dùng chung cho mọi ứng dụng:

- **Lớp quyền `IsAuthenticatedAndNotLocked` (`core/permission.py`):** Được gắn vào `DEFAULT_PERMISSION_CLASSES` của DRF. Sau khi xác nhận `request.user.is_authenticated`, lớp này kiểm tra `request.user.is_locked`; nếu tài khoản đã bị khóa, hệ thống lập tức ném `PermissionDenied` kèm mã `code: 'account_locked'`. Nhờ vậy, một tài khoản vừa bị quản trị viên khóa sẽ mất quyền gọi API ngay lập tức mà không cần chờ access token 15 phút hết hạn.
- **Chống lỗ hổng IDOR (`get_owned_or_403`):** Trước khi cho phép sửa hoặc xóa tài nguyên (như `JobPost`, `CV`, `Application`), tầng service gọi `get_owned_or_403(user=user, profile_attr='company', obj=job_post, owner_field='company')`. Nếu đối tượng không thuộc hồ sơ của người dùng hiện tại, hàm trả về HTTP 403.
- **Kiểm tra tệp tải lên (`validate_file` trong `core/validator.py`) và tải CV trực tiếp có ký số (Signed Direct Upload):** Đối với giấy phép kinh doanh và luồng dự phòng, `validate_file` áp dụng 3 lớp kiểm tra tuần tự (dung lượng ≤ 5 MB, phần mở rộng hợp lệ, khớp MIME type). Riêng tính năng tải CV ứng viên được tối ưu theo mô hình **Signed Direct Upload**: trình duyệt gửi metadata (`filename`, `file_size`, `content_type`) tới `POST /api/resumes/cv/upload-signature/` để backend kiểm tra hợp lệ và dùng `CLOUDINARY_API_SECRET` ký tham số (`folder='JVN/cvs'`, `public_id='seeker_<user_id>_<uuid>'`, `timestamp`); sau đó trình duyệt đẩy thẳng tệp nhị phân lên Cloudinary mà không đi qua Next.js BFF hay Django, cuối cùng chỉ gửi `file_public_id` dạng JSON về `POST /api/resumes/cv/`. Backend xác minh tiền tố `JVN/cvs/seeker_<user_id>_` để chống giả mạo tệp của người khác trước khi lưu DB, giúp giảm tải hoàn toàn băng thông và bộ nhớ cho máy chủ ứng dụng.

### 4.2.2. Xác thực tài khoản, Google OAuth và xác thực doanh nghiệp (`accounts`)

Mô hình `Account` kế thừa `AbstractUser`, bỏ trường `username` và sử dụng `email` (duy nhất) làm định danh đăng nhập (`USERNAME_FIELD = 'email'`). Khi đăng ký qua `create_user_service`, hệ thống bọc quá trình tạo `Account` cùng bản ghi hồ sơ `JobSeeker` hoặc `Company` trong `transaction.atomic()` để tránh tình trạng tồn tại tài khoản mà thiếu hồ sơ đi kèm.

Đối với đăng nhập Google (`google_login_service`), backend nhận `google_token`, gọi `id_token.verify_oauth2_token` với `GOOGLE_CLIENT_ID` để xác minh chữ ký phía Google. Nếu email chưa có trong hệ thống, dịch vụ tạo tài khoản mới với mật khẩu ngẫu nhiên và đánh dấu `set_unusable_password()`; nếu email đã tồn tại nhưng gắn với vai trò khác, hệ thống từ chối để tránh xung đột vai trò.

Quy trình xác thực doanh nghiệp tách thành hai hàm ở hai tầng đúng theo quy tắc phụ thuộc một chiều:

- `get_company_verification_level` trong `accounts/selectors.py` tính cấp cơ bản: trả về `0` nếu chưa xác thực email, `1` nếu giấy phép kinh doanh chưa ở trạng thái `APPROVED`, và `2` nếu đã đủ cả hai. Hàm này được `jobs/services.py` dùng để kiểm soát quyền đăng tin và tạo danh mục.
- `get_full_verification_level` trong `companies/selectors.py` kế thừa kết quả trên và truy vấn thêm bảng `Report`: nếu doanh nghiệp không có báo cáo vi phạm nào ở trạng thái `RESOLVED` (cho công ty hoặc các tin của công ty) thì trả về cấp `3`, ngược lại giữ ở cấp `2`.

### 4.2.3. Quy trình tin tuyển dụng, kiểm tra nội dung và danh mục 2 tầng (`jobs`)

Hàm `check_job_content(title, description)` trong `core/validator.py` thực hiện sàng lọc nội dung tự động theo 3 quy tắc cố định (Bảng 4.2).

*Bảng 4.2. Quy tắc kiểm tra nội dung tin tuyển dụng (`check_job_content`)*

| Thứ tự | Quy tắc kiểm tra | Điều kiện kích hoạt | Lý do trả về (`rejected_reason`) |
| :---: | :--- | :--- | :--- |
| 1 | Từ khóa nghi ngờ | Tiêu đề hoặc mô tả (chuyển chữ thường) chứa cụm từ trong `SUSPICIOUS_KEYWORDS` (ví dụ: `"việc nhẹ lương cao"`, `"thu nhập khủng"`, `"kiếm tiền tại nhà"`, `"chuyển khoản trước"`). | `Chứa từ khóa nghi ngờ: '<từ khóa>'` |
| 2 | Liên kết ngoài | Mô tả chứa URL khớp biểu thức chính quy `https?://\S+\|www\.\S+` không thuộc `ALLOWED_DOMAINS`. | `Chứa liên kết ngoài không xác định` |
| 3 | Độ dài mô tả | Độ dài chuỗi mô tả sau khi cắt khoảng trắng nhỏ hơn 50 ký tự. | `Mô tả công việc quá ngắn` |

Khi gọi `create_post_service`, nếu `is_suspicious` là `True`, tin được lưu ngay với `status = REJECTED` và `rejected_reason`, đồng thời tạo thông báo nhắc nhà tuyển dụng; nếu nội dung sạch, tin mang trạng thái `PENDING` chờ quản trị viên duyệt. Khi quản trị viên gọi `approve_job_post_service`, tin chuyển sang `PUBLISHED` và kích hoạt `create_bulk_notification_service` để gửi thông báo hàng loạt tới tất cả ứng viên đang theo dõi doanh nghiệp đó.

Tại `update_post_service`, tập `CONTENT_FIELDS = {'title', 'descriptions', 'requirement', 'benefit'}` quyết định việc đưa tin về kiểm duyệt lại. Ngoài ra, truy vấn xem chi tiết tin công khai (`get_post_detail_selector`) sử dụng biểu thức nguyên tử `F('view_count') + 1` để tăng lượt xem trực tiếp ở tầng SQL (và không tăng lượt xem khi chính chủ doanh nghiệp tự xem tin của mình), tránh sai lệch bộ đếm khi nhiều ứng viên mở tin cùng lúc.

Đối với tìm kiếm công khai (`public_read_post_service`), queryset lọc chặt theo 4 điều kiện: `status='PUBLISHED'`, `is_deleted=False`, `is_hidden_by_lock=False`, và `expiration_date` bằng `None` hoặc lớn hơn ngày hiện tại. Bộ lọc hỗ trợ kết hợp từ khóa (tiêu đề tin hoặc tên công ty), danh sách địa điểm (tỉnh/thành hoặc phường/xã), khoảng lương giao nhau (`salary_max >= salary_min_filter`, `salary_min <= salary_max_filter`), cấp bậc, hình thức làm việc và danh mục (tự động mở rộng danh mục cha sang danh mục con qua `expand_category_ids`).

### 4.2.4. Ứng tuyển, báo cáo vi phạm, xếp hạng công ty và khóa tài khoản (`applications`, `reports`, `companies`)

Trong `applications/services.py`, `apply_job_services` thực hiện đầy đủ 5 bước kiểm tra trước khi tạo bản ghi `Application`: vai trò `jobseeker`, tin chưa xóa mềm và ở trạng thái `PUBLISHED`, tin chưa quá hạn, CV thuộc sở hữu người nộp, và chưa tồn tại đơn ứng tuyển trùng lặp. Khi nhà tuyển dụng cập nhật trạng thái đơn (`update_application_status`), hệ thống kiểm tra quyền sở hữu thông qua bộ lọc `job_post__company = user.company`, lưu `interview_date` hoặc `rejected_reason` tương ứng, tạo bản ghi `Notification` và đăng ký tác vụ `send_application_status_email_task.delay(application.id)` trong `transaction.on_commit`.

Trong `reports/services.py`, hàm `_finalize_report_service` được bọc trong `@transaction.atomic`, dùng `get_object_or_404(Report.objects.select_for_update(), pk=report_id, status=Report.Status.PENDING)` để khóa dòng mục tiêu trước khi chạy câu lệnh `UPDATE` hàng loạt trên các báo cáo `PENDING` trùng mục tiêu. Ở tầng bảng dữ liệu, hai ràng buộc `UniqueConstraint` có điều kiện (`condition=Q(target_type='JOB_POST')` và `condition=Q(target_type='COMPANY')`) đảm bảo một ứng viên không thể báo cáo lặp cùng một đối tượng ngay cả khi gửi hai yêu cầu song song.

Trong `companies/selectors.py`, xếp hạng doanh nghiệp nổi bật (`_annotate_company_score`) được tính trực tiếp bằng 4 truy vấn con (`Subquery` kết hợp `OuterRef` và `Coalesce`) trên PostgreSQL để tránh nhân chéo bản ghi khi nối nhiều bảng `COUNT` theo công thức (4.1):

Score = PromotedBonus + 3 × N_followers + 2 × N_active_jobs + N_applications + N_saved   (4.1)

Trong đó `PromotedBonus = 10.000` nếu doanh nghiệp được gắn cờ `is_promoted = True`, ngược lại bằng `0`; `N_followers`, `N_active_jobs`, `N_applications`, `N_saved` lần lượt là số lượt theo dõi, số tin tuyển dụng đang mở, tổng số đơn ứng tuyển và tổng số lượt lưu tin của doanh nghiệp. Công thức (4.1) giúp đưa các doanh nghiệp nổi bật hoặc có mức độ tương tác cao lên đầu trang chủ mà chỉ cần một truy vấn cơ sở dữ liệu duy nhất.

### 4.2.5. Xử lý tác vụ nền và lập lịch tự động bằng Celery

Các tác vụ bất đồng bộ và định kỳ được khai báo tập trung theo từng ứng dụng và tự động phát hiện qua `app.autodiscover_tasks()` trong `jvn_api_server/celery.py` (Bảng 4.3).

*Bảng 4.3. Các tác vụ bất đồng bộ và lịch chạy định kỳ bằng Celery*

| Tên tác vụ | Vị trí | Kích hoạt | Chức năng |
| :--- | :--- | :--- | :--- |
| `send_verification_email_task` | `accounts/tasks.py` | `transaction.on_commit` khi gửi email xác thực | Gửi email chứa liên kết ký số (hạn 30 phút) tới người dùng |
| `send_application_status_email_task` | `applications/tasks.py` | `transaction.on_commit` khi NTD đổi trạng thái đơn | Gửi email thông báo trạng thái hồ sơ (kèm ngày phỏng vấn hoặc lý do từ chối) |
| `send_notification_email_task` | `notifications/tasks.py` | `transaction.on_commit` khi `send_email=True` | Gửi email đi kèm thông báo quan trọng (từ chối tin/danh mục, khóa tài khoản) |
| `send_massive_notification_task` | `notifications/tasks.py` | `transaction.on_commit` khi duyệt tin mới hoặc sửa tin | Tạo hàng loạt thông báo cho người theo dõi công ty hoặc toàn bộ Admin |
| `close_expired_jobs_task` | `jobs/tasks.py` | Định kỳ qua `django-celery-beat` | Tự động chuyển các tin `PUBLISHED` có `expiration_date < today` sang `CLOSED` |

## 4.3. Triển khai phía Frontend và tầng BFF

### 4.3.1. Định tuyến 3 tên miền phụ và bảo vệ tuyến (`proxy.ts`)

Phía giao diện sử dụng Next.js 16 App Router, tổ chức mã nguồn theo 3 khu vực ứng dụng riêng biệt nằm chung một dự án (`jvn-client/src/app/`), được điều phối bởi `src/proxy.ts` dựa trên header `host` và hai cookie `accessToken`, `userRole` (Bảng 4.4).

*Bảng 4.4. Cấu trúc phân vùng giao diện theo 3 tên miền phụ trên Next.js*

| Tên miền phụ | Thư mục App Router | Vai trò được phép | Các trang chính đã triển khai |
| :--- | :--- | :--- | :--- |
| `jvn.com` | `src/app/seeker-app/` | Khách & `SEEKER` | Trang chủ, Tìm việc (`/jobs`, `/jobs/[id]`), Tin đã lưu (`/jobs/saved`), Doanh nghiệp (`/companies`, `/companies/[id]`, `/companies/following`), Quản lý CV (`/cvs`), Đơn ứng tuyển (`/applications`), Hồ sơ (`/profile`), Xác thực email, Quên/đặt lại mật khẩu |
| `tuyendung.jvn.com` | `src/app/employer-app/` | `COMPANY` | Trang giới thiệu NTD, Đăng nhập/Đăng ký/Xác thực email, Dashboard thống kê (`/dashboard`), Quản lý tin & xem ứng viên (`/jobs`, `/jobs/[id]`, `/jobs/[id]/edit`), Đề xuất danh mục (`/category`), Hồ sơ doanh nghiệp & nộp GPKD (`/profile`) |
| `admin.jvn.com` | `src/app/admin-app/` | `ADMIN` | Đăng nhập quản trị (`/login`), Dashboard toàn hệ thống (`/dashboard`), Quản lý tài khoản & khóa/mở khóa (`/accounts`), Duyệt giấy phép kinh doanh (`/business-certs`), Duyệt danh mục (`/categories`), Kiểm duyệt tin tuyển dụng (`/job-posts`), Xử lý báo cáo vi phạm (`/reports`) |

Các tuyến dùng chung như `/forgot-password` và `/reset-password` được chuyển về `/seeker-app` để tái sử dụng giao diện. Đối với các trang yêu cầu đăng nhập (ví dụ `/cvs`, `/profile`, `/application` bên ứng viên; `/jobs`, `/applicants`, `/dashboard` bên nhà tuyển dụng; toàn bộ trang trừ `/login` bên quản trị), `proxy.ts` tự động chuyển hướng về `/login` nếu thiếu `accessToken` hoặc sai `userRole`.

### 4.3.2. Tầng BFF, Axios Interceptor và quản lý trạng thái

Tất cả lời gọi API từ trình duyệt đi qua thực thể `axiosClient` (`src/services/axios.ts`) với `baseURL: '/api'` và `withCredentials: true`. Bộ chặn phản hồi (response interceptor) xử lý tập trung 3 tình huống quan trọng:

1. **Tài khoản bị khóa tức thời:** Khi nhận mã lỗi `error.response.data.code === 'account_locked'`, trình duyệt lập tức gọi `POST /api/auth/logout` để xóa cookie phiên và chuyển hướng về `/login?reason=locked`.
2. **Làm mới token an toàn khi có nhiều yêu cầu đồng thời:** Khi nhận HTTP 401 trên các đường dẫn ngoài `/auth/login`, `/auth/refresh`, `/auth/register`, interceptor kiểm tra cờ `isRefreshing`. Yêu cầu đầu tiên gọi `POST /api/auth/refresh` (Route Handler phía server Next.js đọc `refreshToken` từ cookie `httpOnly` và đổi lấy cặp token mới từ Django). Các yêu cầu 401 đến trong lúc đang chờ được xếp vào `failedQueue` và tự động gửi lại sau khi làm mới thành công, tránh lỗi xoay vòng token trùng lặp.
3. **Phản hồi giới hạn tần suất (HTTP 429):** Interceptor đọc header `retry-after` từ phản hồi và đính kèm vào đối tượng lỗi (`error.retryAfter`) để giao diện hiển thị thời gian chờ cho người dùng.

Về quản lý trạng thái, `useAuthStore` (Zustand) lưu thông tin cơ bản của phiên đăng nhập trên bộ nhớ client, trong khi toàn bộ dữ liệu nghiệp vụ (danh sách tin, hồ sơ, thống kê biểu đồ Recharts, thông báo) sử dụng các custom hook của TanStack Query đặt trong `src/features/<module>/hooks/`. Riêng tính năng thông báo sử dụng `useUnreadNotificationCount` với `refetchInterval: 30 * 1000` và `refetchIntervalInBackground: false` để chỉ cập nhật chuông thông báo khi người dùng đang mở tab trình duyệt.

## 4.4. Minh họa giao diện hệ thống đã triển khai

### 4.4.1. Giao diện cổng Ứng viên (`jvn.com`)

Trang chủ và trang tìm kiếm việc làm cung cấp thanh tìm kiếm theo từ khóa, bộ lọc địa điểm 2 cấp (Tỉnh/Thành phố và Phường/Xã thông qua `ProvinceWardSelect` và `LocationPickerModal`), bộ lọc mức lương, hình thức làm việc, cấp bậc và cây danh mục 2 tầng (`CategoryCheckboxTree`). Tại trang chi tiết tin tuyển dụng, ứng viên có thể chọn CV mặc định hoặc tải CV mới, nhập thư giới thiệu, lưu tin, theo dõi công ty hoặc gửi báo cáo vi phạm qua `ReportButton`.

> **[Vị trí chèn ảnh chụp màn hình giao diện trang chủ và tìm kiếm việc làm của ứng viên (`jvn.com`)]**

*Hình 4.2. Giao diện trang chủ và tìm kiếm việc làm của ứng viên (`jvn.com`)*

### 4.4.2. Giao diện cổng Nhà tuyển dụng (`tuyendung.jvn.com`)

Bảng điều khiển nhà tuyển dụng hiển thị 4 thẻ tổng quan (tin đang mở, hồ sơ ứng tuyển, lượt xem tin, trung bình hồ sơ/tin), biểu đồ phân bố 7 trạng thái hồ sơ ứng tuyển dựng bằng Recharts (`ApplicationStatusBreakdownWidget`), danh sách tin có hồ sơ chưa xử lý (`JobsPendingReviewWidget`) và danh sách tin sắp hết hạn trong 3 ngày tới (`ExpiringJobsWidget`). Trang hồ sơ hiển thị rõ cấp độ xác thực hiện tại (0 đến 3) cùng biểu mẫu nộp lại giấy phép kinh doanh nếu từng bị từ chối.

> **[Vị trí chèn ảnh chụp màn hình giao diện quản lý tin tuyển dụng và bảng điều khiển nhà tuyển dụng (`tuyendung.jvn.com`)]**

*Hình 4.3. Giao diện quản lý tin tuyển dụng và bảng điều khiển nhà tuyển dụng (`tuyendung.jvn.com`)*

### 4.4.3. Giao diện cổng Quản trị viên (`admin.jvn.com`)

Cổng quản trị tập trung các hàng đợi kiểm duyệt theo từng phân hệ: tổng quan hệ thống và phễu chuyển đổi tin tuyển dụng (`SystemOverviewWidget`, `JobConversionFunnelWidget`), duyệt giấy phép kinh doanh, duyệt danh mục đề xuất (`AdminCategoryReviewList`), duyệt tin tuyển dụng (`AdminJobPostReviewList`), xử lý báo cáo vi phạm (`AdminReportReviewList`) và quản lý khóa/mở khóa tài khoản kèm xem bảng lịch sử kiểm toán (`AccountLockHistory`).

> **[Vị trí chèn ảnh chụp màn hình giao diện kiểm duyệt tin, chứng nhận doanh nghiệp và báo cáo vi phạm (`admin.jvn.com`)]**

*Hình 4.4. Giao diện kiểm duyệt tin, chứng nhận doanh nghiệp và báo cáo vi phạm (`admin.jvn.com`)*
