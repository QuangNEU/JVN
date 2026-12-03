<!-- TRANG BÌA -->

<div align="center">

**ĐẠI HỌC KINH TẾ QUỐC DÂN**
**KHOA CÔNG NGHỆ THÔNG TIN**

---

# KHÓA LUẬN TỐT NGHIỆP

## XÂY DỰNG HỆ THỐNG TUYỂN DỤNG TRỰC TUYẾN JVN

</div>

| Thông tin | Chi tiết |
| :--- | :--- |
| **Tên sinh viên** | Nguyễn Minh Quang |
| **Mã sinh viên** | 11236185 |
| **Lớp** | Công nghệ thông tin 65C |
| **Ngành** | Công nghệ thông tin |
| **Khoa** | Công nghệ thông tin |
| **Giảng viên hướng dẫn** | ThS. Nguyễn Hùng Việt |

<div align="center">

*Hà Nội, tháng 11/2026*

</div>

---

# LỜI CAM ĐOAN

Em xin cam đoan rằng khóa luận tốt nghiệp với đề tài **"Xây dựng hệ thống tuyển dụng trực tuyến JVN"** là công trình do em tự nghiên cứu và thực hiện dưới sự hướng dẫn khoa học của ThS. Nguyễn Hùng Việt. Toàn bộ mã nguồn, số liệu kiểm thử, kết quả triển khai và nội dung trình bày trong báo cáo là trung thực, phản ánh đúng những gì đã xây dựng trong quá trình thực hiện đề tài, chưa từng được công bố trong bất kỳ công trình nghiên cứu nào khác, trừ các tài liệu đã được trích dẫn theo quy định.

Em xin cam kết mọi nội dung tham khảo đều được trích dẫn đầy đủ, rõ ràng, tuân thủ quy định về liêm chính học thuật của nhà trường. Em xin chịu hoàn toàn trách nhiệm về tính trung thực của khóa luận này.

*Hà Nội, ngày 26 tháng 11 năm 2026*
**Sinh viên thực hiện**
*(Ký, ghi rõ họ tên)*

---

# LỜI CẢM ƠN

Trước hết, em xin gửi lời cảm ơn chân thành đến Ban Giám hiệu cùng quý thầy cô Khoa Công nghệ thông tin, Đại học Kinh tế Quốc dân đã truyền đạt kiến thức nền tảng và chuyên ngành trong suốt quá trình em học tập tại trường.

Đặc biệt, em xin bày tỏ lòng biết ơn sâu sắc đến ThS. Nguyễn Hùng Việt, người đã trực tiếp định hướng đề tài, góp ý về kiến trúc hệ thống, quy trình kiểm duyệt và cách trình bày báo cáo để em hoàn thiện khóa luận tốt nghiệp này.

Em cũng xin cảm ơn gia đình và bạn bè đã động viên, hỗ trợ và đóng góp ý kiến trong quá trình kiểm thử giao diện cũng như trải nghiệm người dùng của hệ thống JVN.

Do giới hạn về thời gian thực hiện và kinh nghiệm thực tế, báo cáo khó tránh khỏi một số thiếu sót. Em rất mong nhận được ý kiến đóng góp từ quý thầy cô trong hội đồng để tiếp tục hoàn thiện hệ thống trong thời gian tới.

Em xin chân thành cảm ơn!

**Sinh viên thực hiện**
Nguyễn Minh Quang

---

# DANH MỤC CÁC TỪ VIẾT TẮT

| Từ viết tắt | Tiếng Anh | Tiếng Việt |
| :--- | :--- | :--- |
| ACID | Atomicity, Consistency, Isolation, Durability | Nguyên tử, Nhất quán, Cô lập, Bền vững |
| API | Application Programming Interface | Giao diện lập trình ứng dụng |
| BFF | Backend for Frontend | Tầng trung gian máy chủ phục vụ giao diện |
| CORS | Cross-Origin Resource Sharing | Chia sẻ tài nguyên giữa các nguồn gốc khác nhau |
| CRUD | Create, Read, Update, Delete | Tạo, Đọc, Cập nhật, Xóa |
| CSRF | Cross-Site Request Forgery | Giả mạo yêu cầu liên trang |
| CV | Curriculum Vitae | Sơ yếu lý lịch / Hồ sơ ứng tuyển |
| DB | Database | Cơ sở dữ liệu |
| DRF | Django REST Framework | Thư viện xây dựng REST API trên Django |
| ERD | Entity Relationship Diagram | Biểu đồ thực thể liên kết |
| GPKD | Business Registration Certificate | Giấy phép kinh doanh |
| HTTP | HyperText Transfer Protocol | Giao thức truyền tải siêu văn bản |
| HTTPS | HyperText Transfer Protocol Secure | Giao thức truyền tải siêu văn bản bảo mật |
| IDOR | Insecure Direct Object Reference | Tham chiếu đối tượng trực tiếp không an toàn |
| JSON | JavaScript Object Notation | Định dạng trao đổi dữ liệu JSON |
| JWT | JSON Web Token | Chuỗi mã thông báo xác thực định dạng JSON |
| MIME | Multipurpose Internet Mail Extensions | Chuẩn định danh loại nội dung tệp |
| NTD | Employer (Nhà tuyển dụng) | Nhà tuyển dụng |
| OAuth | Open Authorization | Giao thức ủy quyền mở |
| ORM | Object-Relational Mapping | Ánh xạ đối tượng và cơ sở dữ liệu quan hệ |
| RBAC | Role-Based Access Control | Kiểm soát truy cập dựa trên vai trò |
| REST | Representational State Transfer | Kiến trúc chuyển giao trạng thái biểu diễn |
| SMTP | Simple Mail Transfer Protocol | Giao thức truyền tải thư điện tử |
| SQL | Structured Query Language | Ngôn ngữ truy vấn có cấu trúc |
| SSR | Server-Side Rendering | Kết xuất giao diện phía máy chủ |
| UI / UX | User Interface / User Experience | Giao diện người dùng / Trải nghiệm người dùng |
| URL | Uniform Resource Locator | Địa chỉ tài nguyên trên mạng |
| XSS | Cross-Site Scripting | Tấn công chèn mã kịch bản liên trang |

---

# DANH MỤC BẢNG

| Bảng | Tên bảng | Chương |
| :--- | :--- | :--- |
| Bảng 1.1 | So sánh một số nền tảng tuyển dụng trực tuyến phổ biến | Chương 1 |
| Bảng 1.2 | Tổng hợp các công nghệ sử dụng trong hệ thống JVN | Chương 1 |
| Bảng 2.1 | Phân quyền theo vai trò trong hệ thống JVN | Chương 2 |
| Bảng 2.2 | Ma trận cấp độ xác thực doanh nghiệp (0 đến 3) | Chương 2 |
| Bảng 2.3 | Yêu cầu phi chức năng và chỉ tiêu kiểm chứng | Chương 2 |
| Bảng 3.1 | Bảng phân tầng phụ thuộc giữa các ứng dụng backend | Chương 3 |
| Bảng 3.2 | So sánh cơ chế Polling và WebSocket cho tính năng thông báo | Chương 3 |
| Bảng 3.3 | Cấu trúc các bảng dữ liệu cốt lõi trong PostgreSQL | Chương 3 |
| Bảng 3.4 | Danh sách API nhóm Tài khoản và Xác thực (`accounts`) | Chương 3 |
| Bảng 3.5 | Danh sách API nhóm Tin tuyển dụng và Danh mục (`jobs`) | Chương 3 |
| Bảng 3.6 | Danh sách API nhóm Hồ sơ CV và Thẻ kỹ năng (`resumes`) | Chương 3 |
| Bảng 3.7 | Danh sách API nhóm Ứng tuyển (`applications`) | Chương 3 |
| Bảng 3.8 | Danh sách API nhóm Doanh nghiệp và Thống kê (`companies`) | Chương 3 |
| Bảng 3.9 | Danh sách API nhóm Thông báo và Báo cáo (`notifications`, `reports`) | Chương 3 |
| Bảng 4.1 | Cấu hình các tham số JWT và giới hạn tần suất (Throttling) | Chương 4 |
| Bảng 4.2 | Quy tắc kiểm tra nội dung tin tuyển dụng (`check_job_content`) | Chương 4 |
| Bảng 4.3 | Các tác vụ bất đồng bộ và lịch chạy định kỳ bằng Celery | Chương 4 |
| Bảng 4.4 | Cấu trúc phân vùng giao diện theo 3 tên miền phụ trên Next.js | Chương 4 |
| Bảng 5.1 | Tổng hợp các nhóm kiểm thử tự động backend của hệ thống JVN | Chương 5 |
| Bảng 5.2 | Kết quả thực thi bộ kiểm thử tự động theo từng ứng dụng | Chương 5 |
| Bảng 5.3 | Độ bao phủ mã nguồn (Code Coverage) phía backend theo ứng dụng | Chương 5 |
| Bảng 5.4 | Kết quả kiểm thử chịu tải bằng Locust (50 người dùng đồng thời) | Chương 5 |
| Bảng 5.5 | Đối chiếu kết quả triển khai với yêu cầu đặt ra | Chương 5 |

---

# DANH MỤC HÌNH

| Hình | Tên hình | Chương |
| :--- | :--- | :--- |
| Hình 2.1 | Biểu đồ Use Case tổng quát hệ thống tuyển dụng JVN | Chương 2 |
| Hình 2.2 | Biểu đồ hoạt động quy trình đăng tin và kiểm duyệt tin tuyển dụng | Chương 2 |
| Hình 2.3 | Biểu đồ hoạt động quy trình ứng tuyển và duyệt hồ sơ | Chương 2 |
| Hình 2.4 | Biểu đồ hoạt động quy trình báo cáo vi phạm và xử lý dây chuyền | Chương 2 |
| Hình 3.1 | Kiến trúc tổng thể hệ thống JVN với mô hình BFF và 3 tên miền phụ | Chương 3 |
| Hình 3.2 | Sơ đồ phân tầng xử lý yêu cầu trong backend (`views -> services -> selectors -> serializers`) | Chương 3 |
| Hình 3.3 | Đồ thị phụ thuộc một chiều giữa các ứng dụng backend | Chương 3 |
| Hình 3.4 | Biểu đồ thực thể liên kết (ERD) cơ sở dữ liệu JVN | Chương 3 |
| Hình 3.5 | Biểu đồ tuần tự luồng đăng nhập BFF và làm mới token đồng thời | Chương 3 |
| Hình 3.6 | Biểu đồ tuần tự luồng tạo và cập nhật tin tuyển dụng kèm kiểm duyệt nội dung | Chương 3 |
| Hình 3.7 | Biểu đồ tuần tự luồng xử lý báo cáo vi phạm với `select_for_update` | Chương 3 |
| Hình 3.8 | Biểu đồ tuần tự luồng khóa và mở khóa tài khoản doanh nghiệp | Chương 3 |
| Hình 4.1 | Kiến trúc triển khai cục bộ và môi trường chạy dịch vụ JVN | Chương 4 |
| Hình 4.2 | Giao diện trang chủ và tìm kiếm việc làm của ứng viên (`jvn.com`) | Chương 4 |
| Hình 4.3 | Giao diện quản lý tin tuyển dụng và bảng điều khiển nhà tuyển dụng (`tuyendung.jvn.com`) | Chương 4 |
| Hình 4.4 | Giao diện kiểm duyệt tin, chứng nhận doanh nghiệp và báo cáo vi phạm (`admin.jvn.com`) | Chương 4 |

---

# MỞ ĐẦU

## 1. Tính cấp thiết của đề tài

Tuyển dụng trực tuyến đã trở thành kênh kết nối chính giữa ứng viên và doanh nghiệp tại Việt Nam, đặc biệt trong khối ngành công nghệ thông tin và dịch vụ văn phòng. Số lượng tin tuyển dụng đăng tải mỗi ngày rất lớn, nhưng chất lượng kiểm soát đầu vào ở nhiều hệ thống vẫn chưa theo kịp tốc độ tăng trưởng. Ứng viên thường xuyên gặp các tin đăng mạo danh doanh nghiệp, nội dung có dấu hiệu lừa đảo ("việc nhẹ lương cao", dẫn sang liên kết ngoài không rõ nguồn gốc), hoặc tin đã hết hạn nhưng vẫn hiển thị công khai.

Ở góc độ kỹ thuật, nhiều đồ án và hệ thống tuyển dụng quy mô vừa gặp ba nhóm vấn đề phổ biến khi đưa vào vận hành. Thứ nhất, lưu JWT trong `localStorage` khiến phiên đăng nhập dễ bị đánh cắp nếu phát sinh lỗ hổng XSS, trong khi một tên miền dùng chung cho ứng viên, nhà tuyển dụng và quản trị viên làm tăng rủi ro nhầm lẫn phân quyền. Thứ hai, logic kiểm duyệt và phân quyền thường bị đặt rải rác trong view hoặc serializer, dẫn đến bỏ sót kiểm tra khi cập nhật dữ liệu (chẳng hạn doanh nghiệp đăng tin sạch để qua duyệt, sau đó sửa lại nội dung lừa đảo) hoặc xung đột dữ liệu khi nhiều quản trị viên cùng xử lý một báo cáo vi phạm. Thứ ba, các mối phụ thuộc chéo giữa các mô-đun khiến mã nguồn nhanh chóng rối rắm và khó kiểm thử tự động.

Xuất phát từ thực tế đó, đề tài **"Xây dựng hệ thống tuyển dụng trực tuyến JVN"** được thực hiện nhằm xây dựng một nền tảng tuyển dụng hoàn chỉnh cả phía máy chủ (backend) và giao diện (frontend), tập trung giải quyết bài toán kiểm soát chất lượng tin đăng, xác thực doanh nghiệp nhiều cấp độ, bảo mật phiên đăng nhập theo mô hình BFF và kiểm thử tự động các luồng nghiệp vụ quan trọng.

## 2. Mục tiêu của đề tài

Đề tài hướng đến bốn mục tiêu cụ thể:

1. Xây dựng hệ thống tuyển dụng trực tuyến phục vụ ba nhóm người dùng (Ứng viên, Nhà tuyển dụng, Quản trị viên) trên ba không gian tên miền phụ tách biệt (`jvn.com`, `tuyendung.jvn.com`, `admin.jvn.com`) với cơ chế BFF lưu JWT trong cookie `httpOnly`.
2. Thiết kế và cài đặt các cơ chế kiểm soát chất lượng và an toàn nghiệp vụ: xác thực doanh nghiệp theo 4 cấp độ (0 đến 3), kiểm tra nội dung tin đăng tự động kết hợp duyệt thủ công, bắt buộc duyệt lại khi sửa nội dung tin, hệ thống danh mục 2 tầng bắt buộc gắn nút lá, báo cáo vi phạm có xử lý dây chuyền chống tranh chấp đồng thời bằng `select_for_update`, và quy trình khóa tài khoản tách riêng theo vai trò kèm nhật ký kiểm toán (`AccountLockHistory`).
3. Tổ chức mã nguồn backend theo kiến trúc phân lớp rõ ràng (`views -> services -> selectors -> serializers`) với đồ thị phụ thuộc một chiều giữa các ứng dụng Django, kết hợp Celery và Redis cho các tác vụ bất đồng bộ và lịch đóng tin hết hạn tự động.
4. Xây dựng bộ kiểm thử tự động bao phủ các luồng nghiệp vụ trọng yếu và kiểm soát truy cập (RBAC, chống IDOR, chống tranh chấp dữ liệu), làm cơ sở đánh giá độ tin cậy của hệ thống trước khi mở rộng.

## 3. Đối tượng và phạm vi nghiên cứu

Đối tượng nghiên cứu của đề tài là quy trình nghiệp vụ tuyển dụng trực tuyến, kiến trúc bảo mật phiên đăng nhập cho ứng dụng web hiện đại (BFF + JWT `httpOnly` cookie), và các cơ chế đảm bảo toàn vẹn dữ liệu trong hệ thống nhiều vai trò.

Về phạm vi triển khai, hệ thống JVN bao gồm toàn bộ backend viết bằng Django 6.0 và Django REST Framework trên cơ sở dữ liệu PostgreSQL, hàng đợi Celery kết hợp Redis, lưu trữ tệp CV và chứng nhận doanh nghiệp trên Cloudinary, cùng frontend viết bằng Next.js 16 (App Router), TypeScript, Tailwind CSS, Zustand và TanStack Query. Các chức năng đã hoàn thiện gồm xác thực tài khoản (email/mật khẩu và Google OAuth), quản lý hồ sơ và CV, đăng và kiểm duyệt tin tuyển dụng, ứng tuyển và theo dõi trạng thái hồ sơ, lưu tin, theo dõi công ty, danh mục 2 tầng, báo cáo vi phạm, khóa/mở khóa tài khoản, thông báo qua polling và bảng điều khiển thống kê cho nhà tuyển dụng lẫn quản trị viên.

Một số tính năng nằm ngoài phạm vi hoàn thiện của khóa luận này và được đưa vào hướng phát triển gồm: nhắn tin thời gian thực hoàn chỉnh qua WebSocket (hiện mới có khung mô-đun `chats`), nhóm chat, gợi ý việc làm bằng học máy, xác thực số điện thoại qua SMS thật, xác thực tên miền doanh nghiệp tự động qua bản ghi DNS và kiểm thử chịu tải quy mô lớn.

## 4. Phương pháp nghiên cứu

Đề tài kết hợp ba phương pháp chính:

- Khảo sát thực tiễn và phân tích tài liệu: tổng hợp quy trình vận hành của các nền tảng tuyển dụng phổ biến tại Việt Nam (TopCV, ITviec, VietnamWorks, LinkedIn) cùng các chuẩn bảo mật ứng dụng web (OWASP, OAuth 2.0, JWT, BFF) để xác định yêu cầu và lựa chọn giải pháp kỹ thuật.
- Phân tích và thiết kế hướng đối tượng kết hợp mô hình hóa UML: sử dụng biểu đồ Use Case, biểu đồ hoạt động, biểu đồ thực thể liên kết (ERD) và biểu đồ tuần tự để chuẩn hóa luồng nghiệp vụ trước khi lập trình.
- Thực nghiệm, kiểm thử tự động và đánh giá hiệu năng: cài đặt đầy đủ hệ thống, viết bộ kiểm thử đơn vị và kiểm thử tích hợp API bằng `Django TestCase`, `DRF APIClient` kết hợp đo độ bao phủ mã nguồn (`coverage.py`) trên cơ sở dữ liệu PostgreSQL, đồng thời sử dụng **Locust** để kiểm thử chịu tải cơ bản trên các điểm cuối đọc công khai (50 người dùng đồng thời).

## 5. Bố cục báo cáo

Ngoài phần Mở đầu, Kết luận, Tài liệu tham khảo và Phụ lục, nội dung chính của báo cáo được tổ chức thành 5 chương:

- **Chương 1. Tổng quan:** Trình bày bối cảnh tuyển dụng trực tuyến, phân tích ưu nhược điểm của các nền tảng hiện có, xác định bài toán và cơ sở công nghệ sử dụng trong JVN.
- **Chương 2. Phân tích yêu cầu:** Mô tả các tác nhân, biểu đồ Use Case tổng quát, phân tích chi tiết các luồng nghiệp vụ trọng tâm và các yêu cầu phi chức năng.
- **Chương 3. Thiết kế hệ thống:** Trình bày kiến trúc tổng thể, mô hình BFF 3 tên miền phụ, kiến trúc phân lớp backend, phụ thuộc ứng dụng một chiều, thiết kế cơ sở dữ liệu, các biểu đồ tuần tự, các quyết định thiết kế kỹ thuật và đặc tả API RESTful.
- **Chương 4. Triển khai hệ thống:** Trình bày môi trường cài đặt, cách hiện thực hóa các mô-đun cốt lõi phía backend và frontend, tích hợp Celery/Redis/Cloudinary và minh họa giao diện thực tế.
- **Chương 5. Kiểm thử và đánh giá:** Trình bày chiến lược kiểm thử, kết quả chạy bộ kiểm thử tự động, đối chiếu với yêu cầu đề ra, phân tích hạn chế hiện tại và hướng phát triển.
