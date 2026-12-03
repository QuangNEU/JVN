# CHƯƠNG 1. TỔNG QUAN

## 1.1. Bối cảnh tuyển dụng trực tuyến tại Việt Nam

Thị trường tuyển dụng trực tuyến tại Việt Nam phát triển mạnh trong giai đoạn chuyển đổi số doanh nghiệp. Phần lớn quy trình tìm việc hiện nay diễn ra trên web và thiết bị di động: ứng viên tạo hồ sơ CV, lọc tin theo khu vực, mức lương và kỹ năng; doanh nghiệp đăng tin, sàng lọc hồ sơ và đặt lịch phỏng vấn tập trung trên một nền tảng. Cách làm này rút ngắn đáng kể thời gian tiếp cận giữa hai phía so với phương thức nộp hồ sơ giấy hoặc thông báo truyền thống.

Dù vậy, thực tế vận hành các cổng việc làm vẫn tồn tại nhiều bất cập ảnh hưởng trực tiếp đến niềm tin của người dùng:

1. **Tin tuyển dụng kém chất lượng và dấu hiệu lừa đảo:** Nhiều tài khoản mới tạo có thể đăng tin ngay mà không qua bước xác minh tư cách pháp nhân. Nội dung thường chứa các cụm từ câu kéo như "việc nhẹ lương cao", "thu nhập khủng", yêu cầu chuyển khoản trước hoặc điều hướng ứng viên sang liên kết ngoài để thu thập dữ liệu cá nhân.
2. **Lỗ hổng hậu kiểm khi chỉnh sửa tin:** Một số hệ thống chỉ kiểm duyệt lúc tạo tin lần đầu. Sau khi tin đã xuất bản công khai, đối tượng xấu chỉnh sửa tiêu đề hoặc mô tả sang nội dung vi phạm mà hệ thống không đưa tin quay về hàng chờ kiểm duyệt.
3. **Tin hết hạn và dữ liệu rác:** Tin tuyển dụng quá hạn nộp hồ sơ vẫn nằm trên danh sách công khai nếu nhà tuyển dụng quên đóng thủ công, khiến ứng viên tốn công nộp hồ sơ vào vị trí không còn tuyển.
4. **Xử lý báo cáo vi phạm thiếu nhất quán:** Khi nhiều ứng viên cùng báo cáo một tin lừa đảo hoặc một doanh nghiệp vi phạm, quản trị viên phải xử lý từng bản ghi rời rạc. Nếu hai quản trị viên mở cùng một báo cáo và thao tác đồng thời, hệ thống có thể ghi đè trạng thái hoặc gửi thông báo trùng lặp.
5. **Tổ chức ngành nghề thiếu quy chuẩn:** Khi cho phép doanh nghiệp tự do thêm danh mục công việc mà không giới hạn độ sâu phân cấp hay kiểm duyệt, cây danh mục nhanh chóng phình to, trùng lặp và gây khó khăn cho bộ lọc tìm kiếm.

Những vấn đề trên cho thấy một hệ thống tuyển dụng trực tuyến cần được thiết kế chặt chẽ ngay từ tầng kiến trúc nghiệp vụ: kiểm soát tư cách doanh nghiệp trước khi đăng tin, tách biệt rõ trạng thái kiểm duyệt nội dung, tự động hóa việc đóng tin hết hạn và cung cấp công cụ kiểm soát tập trung cho quản trị viên.

## 1.2. Khảo sát các nền tảng tuyển dụng hiện có

Để rút ra các bài học thiết kế cho JVN, đề tài tiến hành khảo sát trải nghiệm người dùng và thông tin tính năng công khai (tính đến tháng 11/2026) trên bốn nền tảng tuyển dụng phổ biến đang hoạt động tại thị trường Việt Nam gồm TopCV (`topcv.vn`), ITviec (`itviec.com`), VietnamWorks (`vietnamworks.com`) và LinkedIn (`linkedin.com`).

### 1.2.1. TopCV

Theo khảo sát trên cổng công khai của TopCV, nền tảng nổi bật ở hệ sinh thái tạo CV trực tuyến theo mẫu và lượng tin tuyển dụng lớn trên đa dạng ngành nghề. Hệ thống hỗ trợ lọc việc làm theo địa điểm, mức lương, cấp bậc và có cơ chế gắn nhãn doanh nghiệp đã xác thực giấy phép kinh doanh. Tuy nhiên, với quy mô tin đăng đại trà lớn mỗi ngày, việc phát sinh tin trùng lặp hoặc tin từ đơn vị môi giới là thách thức thường trực, đòi hỏi cơ chế báo cáo vi phạm và lọc nội dung chặt chẽ.

### 1.2.2. ITviec

ITviec tập trung chuyên sâu vào lĩnh vực công nghệ thông tin, chú trọng chất lượng tin đăng và đánh giá môi trường làm việc của doanh nghiệp. Điểm mạnh quan sát được là hệ thống thẻ kỹ năng (skill tags) rõ ràng, quy trình kiểm duyệt tin trước khi xuất bản và giao diện tối giản. Mặt hạn chế là phạm vi ngành nghề tập trung chủ yếu vào khối CNTT và phân khúc gói dịch vụ hướng nhiều tới doanh nghiệp có ngân sách tuyển dụng ổn định.

### 1.2.3. VietnamWorks

VietnamWorks là một trong những cổng việc làm lâu đời tại Việt Nam, có tập doanh nghiệp lớn và quy trình quản lý hồ sơ ứng viên tương đối đầy đủ cho bộ phận nhân sự, kèm thống kê lượt xem và tiến trình ứng tuyển. Nhược điểm là giao diện chứa nhiều tầng thông tin, một số luồng thao tác còn tương đối phức tạp đối với người dùng mới.

### 1.2.4. LinkedIn

LinkedIn kết hợp mạng xã hội nghề nghiệp với nền tảng tuyển dụng toàn cầu, cho phép theo dõi doanh nghiệp, xem hồ sơ công khai, nhận thông báo việc làm mới và ứng tuyển nhanh. Tuy nhiên, LinkedIn chưa tối ưu sâu theo cấu trúc hành chính tỉnh/thành và phường/xã tại Việt Nam, đồng thời các tính năng tuyển dụng chuyên sâu (Recruiter) nằm trong nhóm dịch vụ trả phí cao.

*Bảng 1.1. So sánh tổng quan một số nền tảng tuyển dụng phổ biến (khảo sát công khai tháng 11/2026)*

| Tiêu chí | TopCV | ITviec | VietnamWorks | LinkedIn | Định hướng của JVN |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Phạm vi ngành nghề | Đa ngành | Chuyên CNTT | Đa ngành | Toàn cầu, đa ngành | Đa ngành, cấu trúc danh mục 2 tầng có kiểm duyệt |
| Xác thực doanh nghiệp | Xác thực GPKD | Duyệt thủ công bởi đội ngũ | Xác thực GPKD | Xác thực email công ty / trang tổ chức | Xác thực phân cấp 0 đến 3 (email, GPKD, lịch sử vi phạm) |
| Kiểm duyệt tin đăng | Kết hợp tự động và thủ công | Duyệt chặt trước khi đăng | Duyệt trước khi đăng | Kiểm duyệt tự động | Lọc từ khóa/URL tự động, duyệt thủ công, sửa nội dung bắt duyệt lại |
| Phân tách không gian người dùng | Tách cổng NTD riêng | Tách cổng NTD riêng | Tách cổng NTD riêng | Chung giao diện, nâng cấp Recruiter | Tách 3 tên miền phụ (Ứng viên, NTD, Quản trị) trên cùng codebase Next.js |
| Quản lý báo cáo vi phạm | Có báo cáo tin | Có phản hồi hỗ trợ | Có báo cáo tin | Có báo cáo nội dung | Báo cáo tin và công ty, xử lý dây chuyền + khóa bi quan chống tranh chấp |

## 1.3. Bài toán đặt ra và mục tiêu hệ thống JVN

Từ khảo sát thực tế và các hạn chế kỹ thuật đã phân tích, hệ thống tuyển dụng trực tuyến JVN được xây dựng để giải quyết đồng thời hai lớp bài toán: nghiệp vụ tuyển dụng an toàn và kiến trúc phần mềm dễ bảo trì.

### 1.3.1. Mục tiêu chức năng

Hệ thống đáp ứng đầy đủ các nhóm chức năng chính cho ba vai trò:

- **Đối với Ứng viên (Seeker):** Đăng ký, đăng nhập bằng email/mật khẩu hoặc tài khoản Google, xác thực email, quên và đặt lại mật khẩu; quản lý nhiều hồ sơ CV (tải tệp PDF/DOC/DOCX lên Cloudinary, đặt CV mặc định, bật/tắt công khai, gắn thẻ kỹ năng); tìm kiếm và lọc tin tuyển dụng theo từ khóa, địa điểm (tỉnh/thành, phường/xã), mức lương, cấp bậc, hình thức làm việc, danh mục; lưu tin tuyển dụng; theo dõi doanh nghiệp; nộp đơn ứng tuyển kèm thư giới thiệu và theo dõi 7 trạng thái xử lý hồ sơ; báo cáo tin đăng hoặc doanh nghiệp vi phạm; nhận thông báo cập nhật trạng thái đơn ứng tuyển và tin mới từ công ty đang theo dõi.
- **Đối với Nhà tuyển dụng (Company):** Đăng ký tài khoản doanh nghiệp trên tên miền phụ riêng (`tuyendung.jvn.com`); hoàn thiện hồ sơ công ty (logo, quy mô, ngành nghề, mã số thuế, địa chỉ); thực hiện xác thực tài khoản theo lộ trình cấp độ (xác thực email để lên cấp 1, nộp giấy phép kinh doanh và được quản trị viên duyệt để đạt cấp 2, duy trì trạng thái không có báo cáo vi phạm bị xác nhận để đạt cấp 3); đề xuất danh mục nghề nghiệp mới trong cây 2 tầng và gửi lại khi bị từ chối; đăng, sửa, xóa mềm tin tuyển dụng; quản lý danh sách hồ sơ ứng tuyển theo từng tin, chuyển trạng thái hồ sơ (kèm lịch phỏng vấn hoặc lý do từ chối) và tự động gửi thông báo, email cho ứng viên; theo dõi bảng điều khiển tổng quan (số tin đang mở, tổng đơn ứng tuyển, tổng lượt xem, phân bố trạng thái hồ sơ, tin sắp hết hạn, tin có hồ sơ chờ xử lý).
- **Đối với Quản trị viên (Admin):** Đăng nhập trên cổng quản trị riêng (`admin.jvn.com`); xem bảng điều khiển toàn hệ thống (tổng doanh nghiệp, tổng ứng viên, tin đang mở, tổng đơn ứng tuyển, tỷ lệ chuyển đổi tin có ứng viên); duyệt hoặc từ chối giấy phép kinh doanh của doanh nghiệp; duyệt hoặc từ chối danh mục mới đề xuất; duyệt hoặc từ chối tin tuyển dụng đang chờ; xử lý báo cáo vi phạm (giải quyết hoặc bác bỏ kèm ghi chú, tự động xử lý dây chuyền các báo cáo trùng mục tiêu); khóa và mở khóa tài khoản ứng viên hoặc doanh nghiệp theo hai luồng tách biệt, tự động ẩn/khôi phục tin đang mở của doanh nghiệp bị khóa và lưu vết đầy đủ trong lịch sử khóa tài khoản.

### 1.3.2. Mục tiêu phi chức năng

- **Bảo mật phiên đăng nhập:** Access token và refresh token của JWT được giữ hoàn toàn trong cookie `httpOnly` thông qua tầng BFF của Next.js; mã JavaScript phía trình duyệt không thể đọc token, hạn chế rủi ro đánh cắp phiên qua tấn công XSS. Refresh token được xoay vòng (`ROTATE_REFRESH_TOKENS`) và đưa vào danh sách đen sau khi dùng hoặc đăng xuất (`BLACKLIST_AFTER_ROTATION`).
- **Kiểm soát truy cập và chống lạm dụng:** Mọi API yêu cầu xác thực đều đi qua lớp kiểm tra tài khoản bị khóa (`IsAuthenticatedAndNotLocked`), kiểm tra vai trò và quyền sở hữu đối tượng (`get_owned_or_403`) để ngăn lỗ hổng IDOR. Hệ thống áp dụng giới hạn tần suất yêu cầu (rate limiting) ở mức 30 yêu cầu/phút cho khách, 100 yêu cầu/phút cho người dùng đã đăng nhập và 5 yêu cầu/phút cho điểm cuối đăng nhập.
- **Toàn vẹn dữ liệu và xử lý đồng thời:** Các thao tác thay đổi nhiều bảng được bọc trong `transaction.atomic()`; xử lý báo cáo vi phạm dùng khóa mức dòng (`select_for_update()`) để tránh xung đột khi hai quản trị viên cùng thao tác; các tác vụ gửi email và thông báo hàng loạt chỉ được đẩy vào hàng đợi Celery sau khi giao dịch cơ sở dữ liệu cam kết thành công (`transaction.on_commit`).
- **Khả năng bảo trì và mở rộng:** Mã nguồn backend tách bạch thành 4 tầng trách nhiệm (`views -> services -> selectors -> serializers`) và tuân thủ đồ thị phụ thuộc một chiều giữa các ứng dụng Django, tránh phụ thuộc vòng tròn (`circular import`).
- **Tính tin cậy qua kiểm thử tự động:** Các luồng nghiệp vụ trọng yếu và kiểm soát phân quyền đều có bộ kiểm thử tự động chạy độc lập trên cơ sở dữ liệu thử nghiệm mà không phụ thuộc dịch vụ mạng bên ngoài.

## 1.4. Cơ sở lý thuyết và công nghệ sử dụng

Trước khi lựa chọn công nghệ cụ thể, đề tài dựa trên bốn nhóm nguyên lý kỹ thuật nền tảng cho các ứng dụng web hiện đại:

- **An toàn xác thực, kiểm soát truy cập và mẫu BFF:** Theo danh mục rủi ro OWASP Top 10 [8], ba lỗ hổng phổ biến nhất trên ứng dụng web là *Broken Access Control* (A01 — gồm truy cập chéo vai trò và IDOR), *Injection* (A03) và *Identification and Authentication Failures* (A07). Với kiến trúc tách rời SPA/SSR và REST API, việc lưu JWT [4] trong `localStorage` khiến token dễ bị trích xuất khi xảy ra XSS. Tài liệu chuẩn hóa của IETF OAuth Working Group khuyến nghị mẫu **Backend for Frontend (BFF)** [9]: đẩy token về tầng máy chủ trung gian và chỉ giao tiếp với trình duyệt qua cookie `httpOnly`, `sameSite=lax`, giúp giảm bề mặt tấn công XSS đồng thời hạn chế rủi ro CSRF.
- **Kiểm soát đồng thời trong cơ sở dữ liệu quan hệ:** Khi nhiều giao dịch cùng cập nhật một tài nguyên (ví dụ hai quản trị viên cùng xử lý một báo cáo vi phạm), có hai chiến lược chính là *khóa lạc quan* (optimistic locking — dùng cột phiên bản và thử lại khi xung đột) và *khóa bi quan* (pessimistic locking — dùng `SELECT ... FOR UPDATE` trong PostgreSQL [3] để tuần tự hóa truy cập trên bản ghi). Với nghiệp vụ kiểm duyệt có hành động phụ dây chuyền, khóa bi quan đảm bảo giao dịch thứ hai chờ giao dịch thứ nhất hoàn tất và không gây ghi đè trạng thái.
- **Phân tầng trách nhiệm trong kiến trúc backend:** Theo khuyến nghị thiết kế ứng dụng Django quy mô vừa và lớn (HackSoftware Django Styleguide [10]), việc tách rõ tầng đọc (`selectors`), tầng ghi/nghiệp vụ (`services`), tầng xác thực đầu vào (`serializers`) và tầng giao tiếp HTTP (`views`) giúp mã nguồn dễ kiểm thử đơn vị và hạn chế lặp logic.

Trên cơ sở các nguyên lý trên, hệ thống JVN được xây dựng theo kiến trúc tách rời giữa máy chủ API (Backend) và giao diện web (Frontend), kết hợp các dịch vụ hạ tầng hỗ trợ xử lý nền và lưu trữ tệp. Bảng 1.2 tóm tắt các công nghệ chính cùng phiên bản thực tế đang chạy trong dự án.

*Bảng 1.2. Tổng hợp các công nghệ sử dụng trong hệ thống JVN*

| Thành phần | Công nghệ | Phiên bản | Vai trò trong hệ thống |
| :--- | :--- | :--- | :--- |
| Backend Framework | Django & Django REST Framework | Django 6.0.7, DRF 3.17.1 | Xây dựng API RESTful, ORM, xác thực, phân quyền, quản trị |
| Xác thực API | SimpleJWT & Google Auth | SimpleJWT 5.5.1, google-auth 2.56.0 | Phát hành, xoay vòng, thu hồi JWT; xác minh Google ID Token |
| Cơ sở dữ liệu | PostgreSQL (`psycopg2-binary`) | psycopg2 2.9.12 | Lưu trữ dữ liệu quan hệ, hỗ trợ khóa dòng và ràng buộc duy nhất có điều kiện |
| Xử lý bất đồng bộ | Celery, Redis, django-celery-beat | Celery 5.6.3, Redis 8.1.0 | Gửi email xác thực/trạng thái đơn, gửi thông báo hàng loạt, chạy lịch đóng tin hết hạn |
| Lưu trữ tệp đa phương tiện | Cloudinary (`django-cloudinary-storage`) | cloudinary 1.45.0 | Lưu trữ tệp CV, logo công ty, giấy phép kinh doanh |
| Frontend Framework | Next.js (App Router) & React | Next.js 16.2.10, React 19.2.4 | Giao diện web, định tuyến 3 tên miền phụ qua proxy, tầng BFF Route Handlers |
| Ngôn ngữ & Kiểu dáng | TypeScript & Tailwind CSS | TypeScript 5, Tailwind CSS 4 | Kiểm tra kiểu tĩnh, xây dựng giao diện đáp ứng đa thiết bị |
| Quản lý trạng thái & Gọi API | Zustand, TanStack Query, Axios | Zustand 5.0.14, TanStack Query 5.101.4, Axios 1.18.1 | Trạng thái phiên người dùng, cache dữ liệu máy chủ, polling thông báo, hàng đợi refresh token |
| Trực quan hóa dữ liệu | Recharts & Lucide React | Recharts 3.10.1, Lucide 1.25.0 | Biểu đồ thống kê dashboard nhà tuyển dụng và quản trị viên |

### 1.4.1. Django và Django REST Framework

Django là framework web viết bằng Python có sẵn hệ thống ORM mạnh, cơ chế quản lý phiên bản lược đồ (migrations), bảo vệ mật khẩu và quản lý giao dịch cơ sở dữ liệu (`transaction.atomic`). Trong JVN, Django 6.0.7 kết hợp với Django REST Framework 3.17.1 đảm nhận vai trò máy chủ API thuần túy (trả về JSON). DRF cung cấp hệ thống kiểm tra dữ liệu đầu vào (Serializers), cơ chế xác thực có thể mở rộng, phân trang chuẩn hóa và bộ giới hạn tần suất yêu cầu (`AnonRateThrottle`, `UserRateThrottle`, `ScopedRateThrottle`) ngay ở tầng framework [1], [2].

### 1.4.2. PostgreSQL

PostgreSQL là hệ quản trị cơ sở dữ liệu quan hệ mã nguồn mở hỗ trợ đầy đủ tính chất ACID. JVN lựa chọn PostgreSQL vì hai tính năng thực tế phục vụ trực tiếp cho bài toán nghiệp vụ: thứ nhất là hỗ trợ ràng buộc duy nhất có điều kiện (`UniqueConstraint` với tham số `condition`), dùng để chống báo cáo trùng lặp riêng biệt cho từng loại đối tượng (`JOB_POST` và `COMPANY`) trong cùng bảng `Report`; thứ hai là cơ chế khóa bi quan mức dòng (`SELECT ... FOR UPDATE`), dùng trong quy trình xử lý báo cáo vi phạm để ngăn hai quản trị viên xử lý cùng lúc một bản ghi [3].

### 1.4.3. JSON Web Token (SimpleJWT) và Google OAuth 2.0

SimpleJWT tích hợp sẵn với DRF để cấp cặp mã `access` (thời hạn 15 phút) và `refresh` (thời hạn 7 ngày). Khi cấu hình `ROTATE_REFRESH_TOKENS = True` và `BLACKLIST_AFTER_ROTATION = True`, mỗi lần làm mới phiên sẽ sinh ra một refresh token mới và vô hiệu hóa token cũ trong cơ sở dữ liệu, giảm thiểu rủi ro tái sử dụng token bị rò rỉ [4]. Bên cạnh đăng nhập truyền thống, hệ thống tích hợp thư viện `google-auth` để xác minh chữ ký `id_token` từ Google OAuth 2.0 ở phía máy chủ theo khuyến nghị của Google Identity [11], giúp người dùng đăng nhập nhanh và tự động đánh dấu đã xác thực email nếu Google đã xác nhận email đó.

### 1.4.4. Celery, Redis và django-celery-beat

Trong một hệ thống tuyển dụng, các thao tác như gửi email xác thực tài khoản, gửi email thông báo kết quả duyệt đơn ứng tuyển hay tạo hàng loạt thông báo cho người theo dõi khi doanh nghiệp đăng tin mới đều tốn thời gian vào/ra mạng hoặc ghi nhiều bản ghi. Nếu thực hiện đồng bộ trong luồng xử lý HTTP, thời gian phản hồi API sẽ tăng cao và dễ gây lỗi quá thời gian chờ khi máy chủ SMTP gặp sự cố.

JVN sử dụng Celery 5.6.3 làm hệ thống hàng đợi tác vụ phân tán với Redis làm message broker, kết hợp `django-celery-beat` để lập lịch tác vụ định kỳ tự động đóng các tin tuyển dụng đã qua ngày hết hạn (`close_expired_jobs_task`) [5]. Mọi lời gọi `.delay()` trong tầng service đều được đặt trong `transaction.on_commit(...)` nhằm bảo đảm bản ghi đã thực sự được ghi vào PostgreSQL trước khi worker của Celery đọc dữ liệu.

### 1.4.5. Cloudinary

Thay vì lưu trực tiếp tệp CV ứng viên, logo doanh nghiệp và bản scan giấy phép kinh doanh trên ổ đĩa cục bộ của máy chủ ứng dụng (gây khó khăn khi sao lưu hoặc mở rộng nhiều máy chủ), JVN tích hợp dịch vụ lưu trữ đám mây Cloudinary [12]. Riêng tệp CV ứng viên hỗ trợ cơ chế tải trực tiếp có ký số (Signed Direct Upload), giúp trình duyệt đẩy tệp thẳng lên Cloudinary sau khi nhận chữ ký từ backend mà không làm tắc băng thông máy chủ ứng dụng.

### 1.4.6. Next.js (App Router), TypeScript, Zustand và TanStack Query

Phía giao diện được xây dựng bằng Next.js 16 (App Router) kết hợp React 19 và TypeScript 5 [6]. Kiến trúc App Router cho phép tổ chức đồng thời các trang giao diện (UI routes) và các điểm cuối API trung gian (Route Handlers tại `src/app/api/**`) trong cùng một ứng dụng, tạo điều kiện triển khai mô hình Backend for Frontend (BFF) [9] mà không cần dựng thêm dịch vụ proxy độc lập. Tệp `src/proxy.ts` đảm nhận việc nhận diện tên miền phụ (`jvn.com`, `tuyendung.jvn.com`, `admin.jvn.com`), viết lại đường dẫn nội bộ tương ứng sang `/seeker-app`, `/employer-app`, `/admin-app` và kiểm tra cookie phiên trước khi trả trang.

Để quản lý trạng thái phía trình duyệt, JVN tách rõ hai nhóm dữ liệu: trạng thái phiên người dùng cục bộ được lưu trong Zustand (nhẹ, ít mã rườm rà), còn dữ liệu từ máy chủ (danh sách việc làm, đơn ứng tuyển, số thông báo chưa đọc) được quản lý bằng TanStack Query [7] để tận dụng cơ chế cache, tự động vô hiệu hóa cache sau khi cập nhật (`invalidateQueries`) và thăm dò định kỳ (`refetchInterval`) cho tính năng thông báo.
