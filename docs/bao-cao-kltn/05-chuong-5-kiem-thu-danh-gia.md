# CHƯƠNG 5. KIỂM THỬ VÀ ĐÁNH GIÁ

## 5.1. Chiến lược và môi trường kiểm thử

Để đảm bảo các quy tắc nghiệp vụ cốt lõi (kiểm duyệt tin, chống báo cáo trùng, xử lý dây chuyền, khóa tài khoản, phân quyền vai trò và chống IDOR) vận hành chính xác trước khi triển khai, đề tài xây dựng bộ kiểm thử tự động phía backend sử dụng `django.test.TestCase` và `rest_framework.test.APIClient`.

Môi trường và nguyên tắc kiểm thử được thiết lập nhất quán trên toàn bộ 20 tệp kiểm thử:

1. **Cô lập dữ liệu kiểm thử:** Mỗi ca kiểm thử tự khởi tạo dữ liệu cần thiết thông qua các hàm trợ giúp dùng chung tại `apps/applications/tests/utils.py` (`make_account`, `make_company`, `make_seeker`, `make_job`, `make_cv`), chạy trên cơ sở dữ liệu PostgreSQL thử nghiệm tạm thời do Django quản lý và tự động khôi phục sau mỗi ca.
2. **Xác thực trực tiếp trên `APIClient`:** Sử dụng `client.force_authenticate(user=...)` đối với các ca kiểm thử nghiệp vụ để cô lập phạm vi kiểm tra; riêng nhóm đăng nhập/đăng ký (`test_register_login.py`) gọi trực tiếp các điểm cuối HTTP thực tế.
3. **Giả lập dịch vụ bên ngoài:** Các tác vụ bất đồng bộ của Celery được giả lập bằng `@patch('celery.app.task.Task.delay')` nhằm tránh gửi email thật hoặc phụ thuộc Redis đang chạy; tương tự, tệp tải lên được giả lập trong bộ nhớ để không ghi dữ liệu rác lên Cloudinary.
4. **Kiểm chứng trực tiếp trạng thái cơ sở dữ liệu:** Mọi thao tác cập nhật đều gọi `refresh_from_db()` trước khi đối chiếu giá trị thực tế lưu trong PostgreSQL (ví dụ kiểm tra đúng chuỗi `"PUBLISHED"`, `"PENDING"`, `"REJECTED"`, cờ `is_hidden_by_lock` và bản ghi `AccountLockHistory`).

## 5.2. Tổng hợp các nhóm kiểm thử tự động

Bộ kiểm thử tự động của hệ thống JVN bao gồm **109 ca kiểm thử** phân bố trên 20 tệp thuộc toàn bộ **7/7 ứng dụng nghiệp vụ** (Bảng 5.1). Các kịch bản tập trung vào luồng nghiệp vụ chính, tải CV trực tiếp có ký số (Signed Direct Upload), các điều kiện biên, tác vụ nền Celery và các tình huống bảo mật thường gặp.

*Bảng 5.1. Tổng hợp các nhóm kiểm thử tự động backend của hệ thống JVN*

| Ứng dụng | Tệp kiểm thử | Số ca | Nội dung kiểm chứng trọng tâm |
| :--- | :--- | :---: | :--- |
| `accounts` | `test_register_login.py` | 7 | Đăng ký ứng viên/doanh nghiệp, chặn trùng email, đăng nhập đúng/sai mật khẩu, đăng xuất blacklist token |
| `accounts` | `test_auth_and_verification.py` | 5 | Xác thực email hợp lệ, chặn token quá hạn 30 phút, chặn tệp > 5 MB và tệp giả mạo MIME/phần mở rộng |
| `accounts` | `test_follow_and_auth.py` | 5 | Bật/tắt theo dõi doanh nghiệp, danh sách công ty đang theo dõi, kiểm tra trạng thái theo dõi và bảo mật phiên |
| `accounts` | `test_lock_company.py` | 7 | Khóa/mở khóa doanh nghiệp kèm ẩn/khôi phục tin `PUBLISHED`, chặn đăng nhập tài khoản khóa, chặn phiên đang mở (`code=account_locked`), khóa/mở khóa ứng viên, chống khóa lặp, API xem `AccountLockHistory` |
| `accounts` | `test_permissions.py` | 6 | Chặn khách (401), chặn truy cập chéo vai trò giữa Seeker/Company/Admin (403), chống IDOR khi công ty khác sửa/xóa tin (403), unit test `have_role` và `get_owned_or_403` |
| `accounts` | `test_profile_oauth_certs.py` | 4 | Cập nhật hồ sơ Seeker/Company, đổi/quên/đặt lại mật khẩu, đăng nhập Google OAuth (mới, xung đột vai trò, token lỗi), duyệt/từ chối giấy phép kinh doanh và danh sách tài khoản Admin |
| `accounts` | `test_edge_cases_coverage.py` | 4 | Kiểm chứng các điều kiện biên dịch vụ `accounts`/`jobs`, phương thức hiển thị model (`__str__`), bộ kiểm tra mật khẩu mạnh và nhánh `retry` của tác vụ Celery khi lỗi SMTP |
| `applications` | `test_apply.py` | 5 | Nộp đơn thành công (`SENT`), chặn tin hết hạn, chặn tin đã xóa mềm, chặn dùng CV của ứng viên khác, chặn nộp đơn trùng |
| `applications` | `test_application_review.py` | 5 | Duyệt đơn sang `INTERVIEWING` bắt buộc `interview_date`, cập nhật trạng thái kèm tạo thông báo và gửi email Celery, lưu `rejected_reason` khi `REJECTED`, chống IDOR khi công ty khác sửa đơn |
| `applications` | `test_tasks_and_selectors.py` | 5 | Gửi email trạng thái ứng tuyển (3 mẫu), tác vụ Celery (`send_application_status_email_task`, `send_notification_email_task`, `send_massive_notification_task`, `send_verification_email_task`), API xem đơn ứng tuyển, bộ kiểm tra `core/validator.py` và `custom_exception_handler` |
| `companies` | `test_companies.py` | 11 | Xếp hạng công ty nổi bật (`_annotate_company_score`), tìm kiếm/chi tiết công ty, cấp xác thực 0–3 và hạ cấp về 2 khi có báo cáo `RESOLVED`, Dashboard NTD (summary, breakdown 7 trạng thái, tin chờ duyệt), Dashboard Admin (system overview, tỷ lệ chuyển đổi), kiểm tra OpenAPI `/api/schema/` và `/api/docs/` |
| `jobs` | `test_post_workflow.py` | 5 | Tin chứa nội dung sạch vào `PENDING`, tin chứa từ khóa nghi ngờ hoặc URL lạ bị tự động `REJECTED` kèm lý do, sửa trường nội dung (`CONTENT_FIELDS`) đặt lại trạng thái duyệt, chỉ cho phép duyệt tin đang `PENDING` |
| `jobs` | `test_post_review.py` | 3 | Từ chối tin bắt buộc có lý do, tác vụ `close_expired_jobs_task` chỉ đóng tin `PUBLISHED` quá hạn, tin `PENDING` không xuất hiện trên API công khai |
| `jobs` | `test_category_and_verification.py` | 7 | Doanh nghiệp cấp < 2 bị chặn 403 khi tạo tin và tạo danh mục, Admin tạo danh mục được duyệt ngay, chặn tạo danh mục cấp 3, chặn gắn danh mục cha vào `JobPost`, gắn danh mục nút lá thành công |
| `jobs` | `test_public_search.py` | 4 | Tìm kiếm công khai theo từ khóa, địa điểm, khoảng lương, lọc danh mục cha tự mở rộng sang danh mục con, loại trừ tin ẩn/xóa/hết hạn |
| `jobs` | `test_jobs_full_coverage.py` | 3 | Duyệt/từ chối/gửi lại danh mục, tăng `view_count` nguyên tử (chủ tin không tăng), xóa mềm tin, tin sắp hết hạn, lưu/bỏ lưu tin và danh sách tin chờ duyệt Admin |
| `notifications` | `test_notifications.py` | 6 | Tạo thông báo đơn lẻ và hàng loạt, đếm số thông báo chưa đọc, đánh dấu đã đọc một hoặc toàn bộ thông báo, chặn đọc/sửa thông báo của người khác |
| `reports` | `test_report_service.py` | 7 | Chặn báo cáo trùng `JobPost` và `Company`, chỉ Seeker được báo cáo (403/401), `Resolve` và `Dismiss` xử lý dây chuyền các báo cáo `PENDING` cùng mục tiêu, `Dismiss` bắt buộc `admin_note`, Admin thứ 2 xử lý báo cáo đã xong bị từ chối, lọc danh sách báo cáo theo trạng thái |
| `resumes` | `test_resumes.py` | 7 | Tạo, cập nhật, xóa CV, đặt CV mặc định (bỏ mặc định CV cũ), bật/tắt công khai CV, kiểm tra quyền sở hữu CV và danh sách thẻ kỹ năng |
| `resumes` | `test_signed_upload.py` | 3 | Ký tham số tải CV trực tiếp lên Cloudinary (`upload-signature`), chặn tệp/MIME/dung lượng sai, tạo & cập nhật CV qua `file_public_id`, chống giả mạo `public_id` của người khác |
| **Tổng cộng** | **20 tệp kiểm thử** | **109** | **Bao phủ toàn bộ 7/7 ứng dụng nghiệp vụ, Signed Direct Upload, tác vụ nền Celery, bảo mật RBAC/IDOR và toàn vẹn dữ liệu** |

## 5.3. Kết quả thực thi kiểm thử và độ bao phủ mã nguồn

Toàn bộ bộ kiểm thử được thực thi trên cơ sở dữ liệu PostgreSQL thật kết hợp công cụ đo độ bao phủ mã nguồn `coverage.py` bằng lệnh:

```powershell
coverage run --source=apps,core --omit="*/migrations/*,*/tests/*,*/tests.py,*/management/*,apps/chats/*,*/admin.py,*/apps.py,*/__init__.py" manage.py test accounts.tests applications.tests companies.tests jobs.tests notifications.tests reports.tests resumes.tests --verbosity=1
coverage report -m
```

Kết quả thực tế ghi nhận **109/109 ca kiểm thử đạt (100%)**, không phát sinh lỗi hệ thống (`System check identified no issues (0 silenced)`) (Bảng 5.2).

*Bảng 5.2. Kết quả thực thi bộ kiểm thử tự động theo từng ứng dụng*

| Ứng dụng | Số tệp test | Số ca kiểm thử | Số ca đạt | Số ca lỗi | Tỷ lệ đạt |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `accounts` | 7 | 38 | 38 | 0 | 100% |
| `applications` | 3 | 15 | 15 | 0 | 100% |
| `companies` | 1 | 11 | 11 | 0 | 100% |
| `jobs` | 5 | 22 | 22 | 0 | 100% |
| `notifications` | 1 | 6 | 6 | 0 | 100% |
| `reports` | 1 | 7 | 7 | 0 | 100% |
| `resumes` | 2 | 10 | 10 | 0 | 100% |
| **Tổng cộng** | **20** | **109** | **109** | **0** | **100%** |

Độ bao phủ mã nguồn (Code Coverage) đo được trên tổng số **2.408 câu lệnh** thực thi phía backend đạt **97%** (2.342 câu lệnh được phủ, 66 câu lệnh chưa phủ) (Bảng 5.3). Toàn bộ tầng `views.py` của 6/7 ứng dụng (`applications`, `companies`, `jobs`, `notifications`, `reports`, `resumes`) và toàn bộ tầng `models.py` của 6/7 ứng dụng đều đạt độ bao phủ **100%**.

*Bảng 5.3. Độ bao phủ mã nguồn (Code Coverage) phía backend theo ứng dụng*

| Mô-đun | Tổng số câu lệnh | Số câu lệnh chưa phủ | Độ bao phủ |
| :--- | :---: | :---: | :---: |
| `applications` | 239 | 1 | 100% |
| `companies` | 227 | 1 | 100% |
| `jobs` | 583 | 10 | 98% |
| `notifications` | 114 | 2 | 98% |
| `reports` | 166 | 3 | 98% |
| `resumes` | 263 | 8 | 97% |
| `core` | 108 | 4 | 96% |
| `accounts` | 708 | 37 | 95% |
| **Tổng cộng** | **2.408** | **66** | **97%** |

Trong quá trình xây dựng và chạy test, hệ thống đã phát hiện và khắc phục kịp thời lỗi phân biệt chữ hoa/chữ thường khi kiểm tra vai trò ở `get_my_verification_status_selector` và chuẩn hóa hằng số `Account.ROLE_CHOICES.COMPANY` tại các selector thống kê của `companies`, đảm bảo sự thống nhất giữa tầng quyền hạn và dữ liệu thực tế.

## 5.4. Kiểm thử chịu tải (Load Testing)

Để đánh giá hiệu năng và độ ổn định của tầng API backend khi có nhiều người dùng truy cập đồng thời, đề tài xây dựng kịch bản kiểm thử chịu tải bằng công cụ **Locust 2.47.0** (`jvn-server/locustfile.py`), mô phỏng **50 người dùng đồng thời** (tốc độ tăng tải 10 người dùng/giây trong 20 giây) liên tục thực hiện các thao tác đọc phổ biến nhất của ứng viên trên cơ sở dữ liệu PostgreSQL thật.

```powershell
locust -f locustfile.py --host=http://127.0.0.1:8001 --headless -u 50 -r 10 -t 20s --csv=loadtest_report
```

Kết quả đo đạc thực tế trên một tiến trình máy chủ phát triển Django đơn lẻ ghi nhận tổng cộng **1.177 yêu cầu** với **0 lỗi (tỷ lệ thành công 100%)**, thông lượng trung bình đạt **60,20 yêu cầu/giây (RPS)**, thời gian phản hồi trung vị (**p50**) là **280 ms** và phân vị thứ 95 (**p95**) là **500 ms** (Bảng 5.4).

*Bảng 5.4. Kết quả kiểm thử chịu tải bằng Locust (50 người dùng đồng thời)*

| Điểm cuối API (`GET`) | Số yêu cầu | Số lỗi | TB (ms) | p50 (ms) | p95 (ms) | p99 (ms) | Thông lượng (req/s) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `/api/jobs/jobposts/public/` | 437 | 0 (0%) | 296 | 280 | 520 | 710 | 22,35 |
| `/api/jobs/jobposts/[id]/` | 225 | 0 (0%) | 325 | 310 | 540 | 680 | 11,51 |
| `/api/companies/featured/` | 218 | 0 (0%) | 273 | 260 | 460 | 520 | 11,15 |
| `/api/companies/search/` | 140 | 0 (0%) | 290 | 280 | 470 | 550 | 7,16 |
| `/api/jobs/category/public/` | 83 | 0 (0%) | 288 | 270 | 490 | 550 | 4,24 |
| `/api/companies/[id]/` | 74 | 0 (0%) | 257 | 240 | 380 | 410 | 3,78 |
| **Tổng hợp (Aggregated)** | **1.177** | **0 (0%)** | **294** | **280** | **500** | **660** | **60,20** |

Kết quả cho thấy các truy vấn đọc có sử dụng `select_related`, `prefetch_related`, chỉ mục ghép và 4 truy vấn con (`Subquery`) trong `_annotate_company_score` xử lý ổn định ở mức 50 người dùng đồng thời trên máy chủ phát triển đơn tiến trình mà không phát sinh lỗi HTTP. Tuy nhiên, bài đo này mới dừng ở phạm vi thử nghiệm ngắn hạn (20 giây) trên các API đọc công khai, chưa bao gồm kịch bản hỗn hợp đọc/ghi có xác thực và chưa đo đạc thực tế trên môi trường production đa worker (Gunicorn/Nginx) hay có lớp đệm Redis.

## 5.5. Đánh giá tổng thể đối chiếu với yêu cầu

Bảng 5.5 đối chiếu kết quả hiện thực hóa của hệ thống JVN với các mục tiêu chức năng và phi chức năng đặt ra ở Chương 1 và Chương 2.

*Bảng 5.5. Đối chiếu kết quả triển khai với yêu cầu đặt ra*

| Hạng mục | Yêu cầu ban đầu | Kết quả đạt được trên JVN | Trạng thái |
| :--- | :--- | :--- | :---: |
| Kiến trúc BFF & 3 tên miền phụ | Giấu JWT trong `httpOnly` cookie; tách giao diện Ứng viên, NTD, Admin | Hoàn thiện Route Handlers `/api/**`, `proxy.ts` định tuyến 3 subdomain, Axios refresh queue chống gọi trùng | Đạt |
| Xác thực doanh nghiệp 0 đến 3 | Kiểm soát quyền đăng tin/tạo danh mục từ cấp 2 trở lên | Hoàn thiện tính cấp 0-2 trong `accounts`, cấp 3 dựa trên lịch sử vi phạm `Report` trong `companies` | Đạt |
| Kiểm duyệt tin & chống lách luật | Sàng lọc từ khóa/URL; sửa nội dung bắt duyệt lại | Hoàn thiện `check_job_content`, `CONTENT_FIELDS`, tự động đóng tin hết hạn qua Celery Beat | Đạt |
| Quản lý danh mục 2 tầng | Tối đa 2 cấp; tin chỉ gắn nút lá; tìm kiếm tự mở rộng | Hoàn thiện kiểm tra độ sâu, `get_valid_leaf_categories` và `expand_category_ids` | Đạt |
| Báo cáo vi phạm & chống race condition | Chặn trùng; xử lý dây chuyền; khóa dòng khi 2 Admin duyệt | Hoàn thiện `UniqueConstraint` có điều kiện và `select_for_update()` trong `reports/services.py` | Đạt |
| Khóa tài khoản & Audit Trail | Tách luồng Seeker/Company; ẩn tin khi khóa công ty; lưu lịch sử | Hoàn thiện 2 đường API riêng, `AccountLockHistory`, `IsAuthenticatedAndNotLocked` chặn phiên ngay lập tức | Đạt |
| Thông báo, Dashboard & Tài liệu API | Polling nhẹ không WebSocket; thống kê NTD/Admin; tài liệu API chuẩn OpenAPI | Hoàn thiện Polling 30 giây, đầy đủ widget Recharts, Swagger/ReDoc (`drf-spectacular`) và cấu hình Docker Compose | Đạt |
| Kiểm thử tự động, Độ bao phủ & Chịu tải | Kiểm chứng nghiệp vụ, bảo mật, độ bao phủ mã nguồn và hiệu năng tải | Đạt **109/109 ca kiểm thử (100% pass)** phủ 7/7 app, **Code Coverage 97%**, tải đọc **50 VU đạt 60,20 req/s (0% lỗi)** | Đạt |

## 5.6. Hạn chế hiện tại và hướng phát triển

Bên cạnh các kết quả đã đạt được, hệ thống JVN vẫn còn một số hạn chế nhất định do giới hạn về thời gian và phạm vi khóa luận:

1. **Tính năng nhắn tin thời gian thực chưa hoàn thiện:** Mô-đun `chats` mới dừng ở mức khung cấu trúc (`selectors.py`, `urls.py`, `middleware.py`), chưa hoàn thiện tầng service và kết nối WebSocket thời gian thực giữa ứng viên và nhà tuyển dụng.
2. **Xác thực doanh nghiệp cấp 3 và số điện thoại còn mang tính logic nội bộ:** Cấp 3 hiện được suy ra từ việc doanh nghiệp đã duyệt GPKD và chưa có báo cáo vi phạm `RESOLVED`, chưa tích hợp xác minh quyền sở hữu tên miền công ty thật qua bản ghi DNS TXT hoặc email theo tên miền doanh nghiệp. Tương tự, số điện thoại mới dừng ở kiểm tra định dạng regex Việt Nam, chưa tích hợp gửi mã OTP qua SMS thật.
3. **Bộ lọc nội dung tin tuyển dụng dựa trên quy tắc tĩnh và chưa đo tỷ lệ chính xác thực nghiệm:** Hàm `check_job_content` kiểm tra theo danh sách từ khóa cố định (`SUSPICIOUS_KEYWORDS`) và biểu thức chính quy URL trên `title` và `descriptions` (chưa quét `requirement`, `benefit`), chưa đánh giá định lượng tỷ lệ chặn đúng/chặn nhầm (Precision/Recall) trên tập dữ liệu tin tuyển dụng thực tế.
4. **Chưa có kiểm thử tự động cho tầng Frontend/BFF và kiểm thử người dùng quy mô lớn:** Bộ 109 ca kiểm thử (độ bao phủ 97%) tập trung vào backend API; tầng Frontend/BFF (luồng refresh token đồng thời, `proxy.ts`, giao diện Next.js) mới được kiểm chứng thủ công, chưa có bộ kiểm thử tự động đầu cuối (Playwright/Cypress) và chưa tổ chức khảo sát đánh giá trải nghiệm người dùng có định lượng. Ngoài ra, kịch bản chịu tải Locust mới đo trên các thao tác đọc ở môi trường cục bộ và cờ `secure` của cookie chưa được kiểm chứng trên môi trường HTTPS production thật.

Từ những hạn chế trên, hướng phát triển tiếp theo của hệ thống JVN tập trung vào 4 hạng mục cụ thể:

- Hoàn thiện mô-đun nhắn tin 1-1 và nhóm chat thời gian thực giữa ứng viên và nhà tuyển dụng bằng Django Channels, Redis Channel Layer và WebSocket.
- Xây dựng mô hình gợi ý việc làm phù hợp (Job Recommendation) dựa trên kỹ năng trong CV, lịch sử xem/lưu tin và hồ sơ ứng tuyển bằng kỹ thuật xử lý ngôn ngữ tự nhiên và học máy.
- Nâng cấp quy trình xác thực: bổ sung xác thực số điện thoại bằng OTP SMS và xác thực tên miền doanh nghiệp thật (Domain Verification) cho cấp độ 3, đồng thời mở rộng khóa bi quan theo đối tượng mục tiêu (`JobPost`/`Company`) cho quy trình duyệt báo cáo.
- Nâng cấp bộ kiểm tra nội dung tin đăng bằng mô hình phân loại văn bản kèm đánh giá Precision/Recall, bổ sung kiểm thử E2E giao diện/BFF (Playwright) và đo tải hỗn hợp đọc/ghi trên môi trường production sử dụng HTTPS, Gunicorn và Nginx.
