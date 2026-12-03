# CHƯƠNG 2. PHÂN TÍCH YÊU CẦU

## 2.1. Các tác nhân và phân quyền hệ thống

Hệ thống tuyển dụng trực tuyến JVN phục vụ bốn nhóm tác nhân chính, trong đó có một nhóm người dùng chưa xác thực và ba nhóm tài khoản tương ứng với trường `role` trong mô hình `Account`:

1. **Khách (Guest / Anonymous):** Người dùng chưa đăng nhập truy cập vào tên miền chính `jvn.com`. Khách có thể tìm kiếm và lọc danh sách tin tuyển dụng công khai (`PUBLISHED`, chưa xóa mềm, chưa bị ẩn do khóa, chưa quá hạn), xem chi tiết tin tuyển dụng, xem danh sách doanh nghiệp nổi bật và trang chi tiết công ty.
2. **Ứng viên (Seeker):** Người tìm việc sử dụng không gian `jvn.com`. Sau khi đăng nhập, ứng viên quản lý hồ sơ cá nhân, tải lên nhiều CV, nộp đơn ứng tuyển, lưu tin, theo dõi công ty, báo cáo tin hoặc công ty vi phạm và nhận thông báo cập nhật trạng thái đơn.
3. **Nhà tuyển dụng (Company):** Đại diện doanh nghiệp làm việc trên tên miền phụ `tuyendung.jvn.com`. Nhà tuyển dụng quản lý thông tin công ty, thực hiện xác thực tài khoản (xác thực email, nộp giấy phép kinh doanh), đề xuất danh mục nghề nghiệp, đăng và chỉnh sửa tin tuyển dụng, duyệt đơn ứng tuyển của ứng viên và xem bảng điều khiển thống kê hiệu quả tuyển dụng.
4. **Quản trị viên (Admin):** Nhân sự vận hành hệ thống trên tên miền phụ `admin.jvn.com`. Quản trị viên giám sát số liệu toàn hệ thống, kiểm duyệt giấy phép kinh doanh, danh mục và tin tuyển dụng, xử lý báo cáo vi phạm, khóa/mở khóa tài khoản ứng viên hoặc doanh nghiệp và tra cứu lịch sử khóa tài khoản.

Bên cạnh đó, hệ thống tương tác với ba dịch vụ bên ngoài với vai trò tác nhân phụ: **Google OAuth 2.0** (xác thực đăng nhập nhanh), **Cloudinary** (lưu trữ tệp CV, logo và giấy phép kinh doanh) và **SMTP Server** (gửi thư điện tử xác thực, đặt lại mật khẩu và thông báo qua Celery).

*Bảng 2.1. Phân quyền theo vai trò trong hệ thống JVN*

| Nhóm chức năng | Khách | Ứng viên (SEEKER) | Nhà tuyển dụng (COMPANY) | Quản trị viên (ADMIN) |
| :--- | :---: | :---: | :---: | :---: |
| Xem và tìm kiếm tin công khai, công ty | Có | Có | Có | Có |
| Quản lý CV cá nhân, đặt CV mặc định | Không | Có | Không | Không |
| Ứng tuyển, lưu tin, theo dõi công ty | Không | Có | Không | Không |
| Báo cáo tin tuyển dụng / doanh nghiệp vi phạm | Không | Có | Không | Không |
| Nộp giấy phép kinh doanh, xem cấp xác thực | Không | Không | Có | Không |
| Đăng, sửa, xóa mềm tin tuyển dụng | Không | Không | Có (yêu cầu cấp >= 2) | Không |
| Đề xuất danh mục mới (chờ duyệt) | Không | Không | Có (yêu cầu cấp >= 2) | Tạo duyệt ngay |
| Xem và chuyển trạng thái đơn ứng tuyển | Không | Chỉ xem đơn của mình | Chỉ đơn thuộc tin của mình | Không |
| Duyệt tin tuyển dụng, danh mục, GPKD | Không | Không | Không | Có |
| Xử lý báo cáo vi phạm (Resolve / Dismiss) | Không | Không | Không | Có |
| Khóa / mở khóa tài khoản, xem lịch sử khóa | Không | Không | Không | Có |
| Xem thống kê dashboard | Không | Không | Thống kê của công ty | Thống kê toàn hệ thống |

## 2.2. Biểu đồ Use Case tổng quát

Quan hệ giữa ba tác nhân đã xác thực và các nhóm ca sử dụng chính của hệ thống JVN được mô hình hóa ở Hình 2.1.

```mermaid
flowchart LR
    Seeker((Ứng viên))
    Company((Nhà tuyển dụng))
    Admin((Quản trị viên))

    subgraph JVN["Hệ thống tuyển dụng trực tuyến JVN"]
        UC1["Đăng ký / Đăng nhập / Google OAuth"]
        UC2["Tìm kiếm & lọc tin tuyển dụng"]
        UC3["Quản lý hồ sơ CV & Thẻ kỹ năng"]
        UC4["Ứng tuyển & Theo dõi trạng thái đơn"]
        UC5["Lưu tin & Theo dõi doanh nghiệp"]
        UC6["Báo cáo vi phạm (Tin / Công ty)"]
        UC7["Nhận thông báo (Polling)"]
        UC8["Xác thực Email & Nộp GPKD"]
        UC9["Đăng / Sửa / Xóa mềm tin tuyển dụng"]
        UC10["Đề xuất danh mục 2 tầng"]
        UC11["Duyệt đơn ứng tuyển & Đặt lịch phỏng vấn"]
        UC12["Xem Dashboard nhà tuyển dụng"]
        UC13["Kiểm duyệt GPKD, Danh mục, Tin đăng"]
        UC14["Xử lý báo cáo vi phạm (Cascade)"]
        UC15["Khóa / Mở khóa tài khoản & Xem Audit Log"]
        UC16["Xem Dashboard toàn hệ thống"]
    end

    Seeker --- UC1
    Seeker --- UC2
    Seeker --- UC3
    Seeker --- UC4
    Seeker --- UC5
    Seeker --- UC6
    Seeker --- UC7

    Company --- UC1
    Company --- UC7
    Company --- UC8
    Company --- UC9
    Company --- UC10
    Company --- UC11
    Company --- UC12

    Admin --- UC1
    Admin --- UC7
    Admin --- UC13
    Admin --- UC14
    Admin --- UC15
    Admin --- UC16
```

*Hình 2.1. Biểu đồ Use Case tổng quát hệ thống tuyển dụng JVN*

## 2.3. Phân tích yêu cầu chức năng chi tiết

### 2.3.1. Xác thực tài khoản doanh nghiệp theo cấp độ 0 đến 3

Để ngăn tình trạng tài khoản ảo đăng tin tuyển dụng lừa đảo ngay sau khi tạo, JVN định nghĩa cơ chế xác thực doanh nghiệp gồm 4 cấp độ (0 đến 3), được tính động dựa trên trạng thái xác thực email, trạng thái giấy phép kinh doanh và lịch sử vi phạm đã được quản trị viên xác nhận (Bảng 2.2).

*Bảng 2.2. Ma trận cấp độ xác thực doanh nghiệp (0 đến 3)*

| Cấp độ | Điều kiện đạt được | Quyền hạn tương ứng |
| :---: | :--- | :--- |
| Cấp 0 | Tài khoản mới tạo, `email_verified = False`. | Chỉ được cập nhật thông tin cơ bản và yêu cầu gửi email xác thực; bị chặn tạo tin và tạo danh mục (HTTP 403). |
| Cấp 1 | Đã xác thực email (`email_verified = True`), nhưng `business_cert_status != APPROVED` (chưa nộp, đang chờ duyệt hoặc bị từ chối). | Được nộp hoặc nộp lại tệp giấy phép kinh doanh (PDF/DOC/DOCX/JPG/PNG, tối đa 5 MB); vẫn bị chặn tạo tin và tạo danh mục (HTTP 403). |
| Cấp 2 | Đã xác thực email và giấy phép kinh doanh đã được quản trị viên duyệt (`APPROVED`), nhưng doanh nghiệp từng có ít nhất một báo cáo vi phạm ở trạng thái `RESOLVED` (đối với công ty hoặc tin của công ty). | Được phép tạo tin tuyển dụng và đề xuất danh mục mới (các yêu cầu vẫn đi qua hàng chờ kiểm duyệt). |
| Cấp 3 | Đạt đầy đủ điều kiện cấp 2 và hiện không có báo cáo vi phạm nào ở trạng thái `RESOLVED`. | Trạng thái doanh nghiệp đã xác thực GPKD và chưa ghi nhận vi phạm bị xác nhận, hiển thị trên trang trạng thái xác thực doanh nghiệp (hạ về cấp 2 ngay khi có báo cáo `RESOLVED`). |

Liên kết xác thực email được ký số bằng `TimestampSigner` của Django với `salt='email-verification'` và thời hạn hiệu lực 30 phút (`1800` giây). Nếu người dùng đăng nhập bằng Google OAuth và Google xác nhận email hợp lệ (`email_verified = True`), hệ thống tự động đánh dấu tài khoản đã xác thực email.

### 2.3.2. Quy trình đăng tin, kiểm tra nội dung và duyệt lại khi chỉnh sửa

Luồng nghiệp vụ đăng tin và kiểm duyệt tin tuyển dụng được thiết kế nhằm giảm tải cho quản trị viên đối với các tin vi phạm rõ ràng, đồng thời ngăn chặn hành vi "đăng tin sạch rồi sửa thành nội dung lừa đảo" (Hình 2.2).

```mermaid
flowchart TD
    A["Nhà tuyển dụng gửi yêu cầu tạo/sửa JobPost"] --> B{"Cấp xác thực >= 2?"}
    B -- "Không" --> B1["Trả lỗi HTTP 403"]
    B -- "Có" --> C{"Danh mục hợp lệ và là nút lá?"}
    C -- "Không" --> C1["Trả lỗi HTTP 400"]
    C -- "Có" --> D["Chạy check_job_content(title, descriptions)"]
    D --> E{"Phát hiện dấu hiệu nghi ngờ?"}
    E -- "Có (từ khóa cấm / URL lạ / mô tả < 50 ký tự)" --> F["Lưu trạng thái REJECTED + rejected_reason"]
    F --> F1["Gửi thông báo (và email khi sửa tin) cho NTD"]
    E -- "Không" --> G["Lưu trạng thái PENDING"]
    G --> H["Quản trị viên xem danh sách chờ duyệt"]
    H --> I{"Quyết định của Admin"}
    I -- "Duyệt (Approve)" --> J["Chuyển trạng thái PUBLISHED"]
    J --> J1["Celery gửi thông báo hàng loạt cho người theo dõi công ty"]
    I -- "Từ chối (Reject + lý do)" --> K["Chuyển trạng thái REJECTED + rejected_reason"]
    K --> K1["Gửi thông báo + email cho NTD"]
    J --> L["NTD chỉnh sửa trường nội dung (title, descriptions, requirement, benefit)"]
    L --> D
    J --> M["Celery Beat chạy định kỳ: expiration_date < hôm nay"]
    M --> N["Tự động chuyển trạng thái CLOSED"]
```

*Hình 2.2. Biểu đồ hoạt động quy trình đăng tin và kiểm duyệt tin tuyển dụng*

Khi nhà tuyển dụng cập nhật tin đã xuất bản, hệ thống phân biệt rõ hai nhóm trường dữ liệu. Nếu chỉ thay đổi các trường quản trị không ảnh hưởng nội dung (như hạn nộp, số lượng tuyển, mức lương), tin giữ nguyên trạng thái hiện tại. Ngược lại, nếu bất kỳ trường nào trong tập `CONTENT_FIELDS = {'title', 'descriptions', 'requirement', 'benefit'}` thay đổi, dịch vụ lập tức chạy lại `check_job_content`: nếu vi phạm sẽ tự động chuyển về `REJECTED`, còn nếu sạch sẽ đưa về `PENDING` và gửi thông báo hàng loạt tới tất cả quản trị viên để duyệt lại.

### 2.3.3. Quy trình ứng tuyển và theo dõi trạng thái hồ sơ

Ứng viên chỉ được nộp đơn vào tin tuyển dụng ở trạng thái `PUBLISHED`, chưa bị xóa mềm (`is_deleted = False`) và chưa quá `expiration_date`. Hệ thống kiểm tra CV được chọn phải thuộc sở hữu của chính ứng viên đó (ngăn chặn hành vi dùng `cv_id` của người khác) và ràng buộc mỗi ứng viên chỉ được nộp một đơn duy nhất cho mỗi tin tuyển dụng (cả ở tầng service lẫn ràng buộc `UniqueConstraint` trong PostgreSQL).

Sau khi đơn được tạo ở trạng thái `SENT`, nhà tuyển dụng sở hữu tin tuyển dụng có thể cập nhật tiến trình xử lý qua 7 trạng thái: `SENT` (Đã gửi), `RECEIVED` (Đã nhận), `WATCHED` (Đã xem), `SUITABLE` (Phù hợp), `INTERVIEWING` (Phỏng vấn, bắt buộc có ngày phỏng vấn `interview_date`), `HIRED` (Đã trúng tuyển) và `REJECTED` (Từ chối, lưu kèm `rejected_reason`). Mỗi lần chuyển trạng thái, hệ thống tạo một bản ghi thông báo trong bảng `Notification` và xếp lịch tác vụ Celery gửi email cập nhật chi tiết tới ứng viên (Hình 2.3).

```mermaid
flowchart TD
    A["Ứng viên chọn tin và CV để ứng tuyển"] --> B{"Tin PUBLISHED, chưa xóa, còn hạn?"}
    B -- "Không" --> B1["Từ chối (HTTP 403 / 400)"]
    B -- "Có" --> C{"CV thuộc quyền sở hữu ứng viên?"}
    C -- "Không" --> C1["Từ chối (HTTP 403)"]
    C -- "Có" --> D{"Đã ứng tuyển tin này chưa?"}
    D -- "Rồi" --> D1["Báo lỗi trùng lặp (HTTP 400)"]
    D -- "Chưa" --> E["Tạo Application (status = SENT)"]
    E --> F["NTD xem danh sách đơn theo tin của mình"]
    F --> G["NTD cập nhật trạng thái đơn"]
    G --> H{"Trạng thái là INTERVIEWING?"}
    H -- "Có & thiếu interview_date" --> H1["Lỗi validation (HTTP 400)"]
    H -- "Hợp lệ" --> I["Lưu trạng thái mới + interview_date / rejected_reason"]
    I --> J["Tạo Notification cho ứng viên"]
    J --> K["transaction.on_commit -> Celery gửi email trạng thái"]
```

*Hình 2.3. Biểu đồ hoạt động quy trình ứng tuyển và duyệt hồ sơ*

### 2.3.4. Quy trình quản lý danh mục 2 tầng

Để giữ cho bộ lọc tìm kiếm gọn gàng nhưng vẫn cho phép mở rộng ngành nghề mới, JVN áp dụng mô hình cây danh mục tối đa 2 tầng (danh mục cha ở cấp 1 với `parent = None`, danh mục con ở cấp 2 với `parent` trỏ tới một danh mục cấp 1 đã `APPROVED`).

- Quản trị viên tạo danh mục được duyệt ngay (`APPROVED`).
- Nhà tuyển dụng có cấp xác thực từ 2 trở lên có thể đề xuất danh mục mới ở trạng thái `PENDING`. Nếu bị quản trị viên từ chối (`REJECTED` kèm `rejected_reason`), nhà tuyển dụng có thể chỉnh sửa và gửi duyệt lại (`resubmit`).
- Hệ thống chặn việc tạo danh mục cấp 3 bằng cách kiểm tra `parent.parent_id is not None`.
- Khi gắn danh mục vào `JobPost`, hệ thống bắt buộc mọi danh mục được chọn phải là **nút lá** (không có danh mục con nào đang ở trạng thái `APPROVED`). Khi ứng viên lọc theo danh mục cha ở trang tìm kiếm công khai, hệ thống tự động mở rộng (`expand_category_ids`) để bao gồm tất cả danh mục con đã duyệt của danh mục cha đó.

### 2.3.5. Quy trình báo cáo vi phạm và khóa tài khoản

Ứng viên có thể báo cáo một tin tuyển dụng (`JOB_POST`) hoặc một doanh nghiệp (`COMPANY`). Mỗi người dùng chỉ được gửi một báo cáo cho cùng một mục tiêu nhờ ràng buộc duy nhất có điều kiện trong cơ sở dữ liệu. Khi quản trị viên chọn `Resolve` (xác nhận vi phạm) hoặc `Dismiss` (bác bỏ, bắt buộc nhập `admin_note`), hệ thống khóa dòng báo cáo bằng `select_for_update()` trong giao dịch nguyên tử, cập nhật trạng thái báo cáo đó và tự động cập nhật dây chuyền (cascade) toàn bộ các báo cáo `PENDING` khác trỏ tới cùng mục tiêu (Hình 2.4). Nếu một quản trị viên thứ hai thao tác lên báo cáo đã được xử lý trước đó, câu truy vấn `get_object_or_404(..., status=PENDING)` sẽ không tìm thấy bản ghi chờ duyệt và trả về mã lỗi HTTP 404 thay vì ghi đè trạng thái đã chốt.

```mermaid
flowchart TD
    A["Ứng viên gửi Report (JOB_POST hoặc COMPANY)"] --> B{"Đã báo cáo mục tiêu này chưa?"}
    B -- "Rồi" --> B1["Báo lỗi trùng lặp (HTTP 400)"]
    B -- "Chưa" --> C["Tạo Report (status = PENDING)"]
    C --> D["Quản trị viên mở danh sách báo cáo PENDING"]
    D --> E["Gọi Resolve hoặc Dismiss (bắt buộc admin_note khi Dismiss)"]
    E --> F["Bắt đầu transaction.atomic() + select_for_update()"]
    F --> G{"Bản ghi vẫn ở trạng thái PENDING?"}
    G -- "Không (Admin khác đã xử lý)" --> G1["Trả về xung đột / Không tìm thấy PENDING"]
    G -- "Có" --> H["Cập nhật đồng loạt các Report PENDING cùng mục tiêu"]
    H --> I["Lưu trạng thái, admin_note, reviewed_at cho Report hiện tại"]
```

*Hình 2.4. Biểu đồ hoạt động quy trình báo cáo vi phạm và xử lý dây chuyền*

Đối với nghiệp vụ khóa tài khoản, hệ thống tách làm hai luồng độc lập theo vai trò:

- **Khóa/mở khóa Ứng viên** (thuộc ứng dụng `accounts`): cập nhật cờ `is_locked`, ghi nhật ký `AccountLockHistory` (hành động, lý do, người thực hiện, thời điểm) và gửi thông báo kèm email.
- **Khóa/mở khóa Doanh nghiệp** (thuộc ứng dụng `companies`): ngoài các bước tương tự trên, hệ thống tự động ẩn toàn bộ tin tuyển dụng đang ở trạng thái `PUBLISHED` của doanh nghiệp bằng cách đặt `is_hidden_by_lock = True`. Khi mở khóa, các tin có `is_hidden_by_lock = True` được khôi phục lại hiển thị công khai mà không làm thay đổi trạng thái gốc của những tin đã đóng (`CLOSED`) hoặc đang chờ duyệt (`PENDING`).

Tài khoản bị khóa bị chặn đăng nhập ngay tại `login_service`, đồng thời phiên đang hoạt động bị chặn ở mọi API kế tiếp bởi lớp quyền `IsAuthenticatedAndNotLocked` với mã lỗi `code = "account_locked"`, kích hoạt trình duyệt tự động đăng xuất và chuyển về trang đăng nhập kèm thông báo.

## 2.4. Phân tích yêu cầu phi chức năng

Các yêu cầu phi chức năng của hệ thống JVN được cụ thể hóa thành các tiêu chí kiểm chứng ở Bảng 2.3.

*Bảng 2.3. Yêu cầu phi chức năng và chỉ tiêu kiểm chứng*

| Nhóm yêu cầu | Yêu cầu cụ thể | Cơ chế đáp ứng trong JVN |
| :--- | :--- | :--- |
| Bảo mật phiên | Token xác thực không bị đọc bởi mã JS trên trình duyệt; thu hồi được phiên khi đăng xuất. | Lưu `accessToken` (15 phút) và `refreshToken` (7 ngày) trong cookie `httpOnly`, `sameSite=lax` qua tầng BFF; kích hoạt xoay vòng và blacklist refresh token. |
| Bảo mật truy cập | Ngăn truy cập trái vai trò và truy cập dữ liệu của người dùng khác (IDOR). | Kiểm tra vai trò `have_role`, kiểm tra sở hữu `get_owned_or_403`, tách tên miền phụ theo vai trò tại `proxy.ts` và Route Handler đăng nhập. |
| An toàn tệp và dữ liệu | Chặn tải tệp quá lớn, giả mạo định dạng và chèn thẻ HTML độc hại. | `validate_file` kiểm tra dung lượng <= 5 MB, phần mở rộng và MIME type; `validate_html_tag` chặn thẻ HTML; `validate_tel` kiểm tra định dạng SĐT Việt Nam. |
| Chống lạm dụng API | Hạn chế tấn công dò mật khẩu và gửi yêu cầu quá tải. | DRF Throttling: `login` 5 lần/phút, `anon` 30 lần/phút, `user` 100 lần/phút; frontend đọc header `retry-after` khi gặp HTTP 429. |
| Toàn vẹn giao dịch | Không gửi email/thông báo cho dữ liệu bị rollback; không xử lý trùng báo cáo. | `transaction.atomic()`, `transaction.on_commit()` cho tác vụ Celery, `select_for_update()` khi duyệt báo cáo. |
| Khả năng bảo trì | Giảm phụ thuộc chéo giữa các mô-đun; tách biệt rõ tầng xử lý. | Kiến trúc 4 tầng (`views -> services -> selectors -> serializers`) và đồ thị phụ thuộc một chiều giữa 7 ứng dụng nghiệp vụ. |
| Trải nghiệm người dùng | Tự động làm mới token mượt mà khi nhiều API cùng trả về 401; không tiêu tốn tài nguyên khi ẩn tab. | Hàng đợi `failedQueue` trong Axios interceptor gom các yêu cầu 401 khi đang refresh; TanStack Query polling thông báo mỗi 30 giây với `refetchIntervalInBackground: false`. |
