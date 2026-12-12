# Hướng dẫn Vai trò Nhóm & Mô phỏng Phản biện (Presentation Q&A)

**Dự án:** Personal Finance Tracker (Nhóm 3 — Mini-project 1.1)  
**Demo:** https://sinhpy.pythonanywhere.com/

---

## Phần 1: Tóm gọn vai trò & nhiệm vụ của 3 thành viên

| Thành viên | Vai trò chính | Nhiệm vụ cốt lõi cần nắm |
|---|---|---|
| **Nguyễn Trung Sinh** | **Tech Lead & Backend** | Thiết kế kiến trúc 3 lớp (`routes.py` → `services.py` → `models.py`), hệ thống Đăng ký/Đăng nhập băm mật khẩu & cô lập dữ liệu theo `user_id`, logic nghiệp vụ (CRUD giao dịch, ngân sách 80%/100%, Quỹ Heo Bích, thống kê Ngày/Tuần/Tháng/Năm), tự động nâng cấp SQLite, review PR và deploy PythonAnywhere. |
| **Huỳnh Hồng Nhung** | **Frontend & Usability** | Phụ trách giao diện 4 cột phong cách Apple / Claude AI (Cột 1 Menu + Quỹ Heo Bích, Cột 2 Thu nhập, Cột 3 Chi tiêu & Ngân sách, Cột 4 Đa biểu đồ), công tắc gạt Sáng/Tối, trải nghiệm nhập nhanh mệnh giá `1k–500k` & cuộn chuột chọn ngày, trang `/report`, và **Usability Testing** 2–3 người dùng thực tế. |
| **Trần Tố Uyên** | **QA/Test & Tài liệu** | Kiểm soát chất lượng qua **68 unit & integration tests** (`tests/test_services.py`), lập bảng test case (`docs/test-cases.md`), phụ trách luồng Sửa giao dịch & Xuất CSV (UTF-8 BOM cho Excel), sơ đồ ERD/Class/Use Case và hoàn thiện **Báo cáo (< 10 trang A4)**. |

---

## Phần 2: Mô phỏng câu hỏi phản biện của Giảng viên (kèm gợi ý trả lời)

> **Nguyên tắc trả lời:** Thầy biết nhóm được phép dùng AI viết code, nên thầy sẽ hỏi **"vì sao thiết kế như vậy mới đúng mục đích người dùng/đề bài, và làm sao kiểm soát để AI không code sai?"**.

### A. Câu hỏi chung cho cả nhóm (Bản chất dự án & Kiểm soát AI)

1. **Thầy hỏi:** *"AI viết code rất nhanh, vậy làm sao nhóm biết code chạy đúng yêu cầu khách hàng chứ không bị lỗi ngầm?"*
   - **Trả lời:** Nhóm kiểm soát bằng 2 lớp: thứ nhất là định nghĩa rõ quy tắc nghiệp vụ (tiền lưu số nguyên VND > 0, dữ liệu tài khoản nào chỉ tài khoản đó thấy, ngân sách chỉ áp cho mục Chi, cảnh báo đúng 80%/100%); thứ hai là bộ **68 test tự động (`pytest`)** kiểm tra cả luồng đúng lẫn luồng nhập sai/tấn công chéo tài khoản. Mọi thay đổi đều phải vượt qua 68 test trước khi merge PR.

2. **Thầy hỏi:** *"Cho ví dụ code vẫn chạy không báo lỗi Python nhưng lại sai mục đích thực tế của khách hàng?"*
   - **Trả lời:**
     - Người dùng A đăng nhập nhưng lại xem hoặc xóa được giao dịch/Quỹ Heo Bích của người dùng B (thiếu lọc `user_id`).
     - Lưu mật khẩu dạng chữ thường vào DB thay vì băm (`password_hash`), hoặc lưu tiền bằng `float` gây sai số lẻ.
     - Cho phép xóa danh mục mặc định hoặc danh mục đang có giao dịch làm hỏng lịch sử chi tiêu.

---

### B. Câu hỏi trọng tâm cho **Sinh** (Backend, Bảo mật & Database)

1. **Thầy hỏi:** *"Làm sao hệ thống đảm bảo mỗi tài khoản lưu thông tin hoàn toàn độc lập, và mật khẩu được bảo vệ thế nào?"*
   - **Trả lời:** Bảng `User` không lưu mật khẩu gốc mà dùng `generate_password_hash` và `check_password_hash` của `werkzeug.security`. Các bảng `Transaction`, `Budget`, `PiggySaving` và `Category` tự tạo đều có khóa ngoại `user_id`. Mọi hàm trong `services.py` đều lọc theo `user_id` của phiên đăng nhập hiện tại; nếu user B cố gửi request xóa ID giao dịch của user A, hệ thống sẽ từ chối ngay.

2. **Thầy hỏi:** *"Tại sao tách `routes.py` và `services.py`? Và làm sao thống kê Ngày, Tuần, Tháng, Năm không bị sót ngày cuối kỳ?"*
   - **Trả lời:** `routes.py` chỉ lo nhận HTTP và kiểm tra session đăng nhập, còn `services.py` giữ toàn bộ tính toán để `pytest` gọi trực tiếp cực nhanh. Để không bao giờ sót ngày 28/29/30/31 hay lỗi tháng 12 sang năm mới, hàm `period_bounds()` và `month_bounds()` luôn dùng **nửa khoảng `[ngày bắt đầu, ngày đầu kỳ kế tiếp)`**.

3. **Thầy hỏi:** *"Khi cập nhật code mới lên PythonAnywhere đang có sẵn file SQLite cũ thì xử lý sao để không sập web?"*
   - **Trả lời:** Trong `app/__init__.py` có hàm `_ensure_sqlite_schema()` tự động kiểm tra cấu trúc bảng SQLite khi khởi động, bổ sung cột `user_id` và cập nhật ràng buộc `UNIQUE(user_id, ...)` mà vẫn giữ nguyên dữ liệu cũ. Ngoài ra lệnh `python seed.py` mỗi lần chạy sẽ tự tạo thêm tài khoản `demo1`, `demo2`... với 1 năm dữ liệu mẫu để demo rất tiện.

---

### C. Câu hỏi trọng tâm cho **Nhung** (Frontend 4 cột, UX/UI & Usability)

1. **Thầy hỏi:** *"Vì sao giao diện trên laptop chia làm 4 cột và bỏ các ô nhập chữ rườm rà?"*
   - **Trả lời:** Để người dùng nhìn toàn cảnh trên 1 màn hình mà không phải cuộn nhiều: **Cột 1** là Menu + công tắc Sáng/Tối + **Quỹ Heo Bích** (tiết kiệm); **Cột 2** chuyên nhập & xem **Thu nhập**; **Cột 3** chuyên **Chi tiêu & Ngân sách**; **Cột 4** là **Biểu đồ đa chế độ**. Thay vì bắt gõ nhiều số 0, nhóm để mặc định `0 vnđ` kèm các nút mệnh giá `1k` đến `500k` bấm cộng dồn rất nhanh và chọn `Ngày · Tháng · Năm` bằng cách lăn con lăn chuột.

2. **Thầy hỏi:** *"Bên cột biểu đồ hỗ trợ những góc nhìn nào cho người dùng?"*
   - **Trả lời:** Người dùng có thể kết hợp **4 kỳ thời gian** (`Ngày`, `Tuần`, `Tháng`, `Năm`) với **5 kiểu biểu đồ** (`Vòng Donut`, `Tròn Pie`, `Cột ngang`, `Biểu đồ Cực`, và `So sánh Thu / Chi / Heo Bích`) chuyển đổi tức thì bằng Chart.js không cần tải lại trang.

3. **Thầy hỏi:** *"Qua Usability Testing với người ngoài nhóm, em rút ra cải thiện gì?"*
   - **Trả lời:** Người dùng thích thao tác bấm nút mệnh giá (`10k, 50k, 100k...`), chọn danh mục bằng icon trực quan (*Ăn uống, Giải trí, Học tập, Hoá đơn...*) và gạt Sáng/Tối ngay đầu menu hơn là phải gõ tay toàn bộ hay mở nhiều trang phụ.

---

### D. Câu hỏi trọng tâm cho **Uyên** (Testing 68 cases, CSV & Báo cáo)

1. **Thầy hỏi:** *"Bộ 68 test trong `tests/test_services.py` kiểm tra những nhóm lỗi quan trọng nào?"*
   - **Trả lời:** Gồm 5 nhóm chính: (1) Validation đầu vào & chuỗi tiền có dấu chấm `"1.000.000"`; (2) Đăng ký, đăng nhập và **cô lập dữ liệu chéo giữa 2 tài khoản** (`alice` không bao giờ bị `bob` xem/sửa/xóa giao dịch hay Quỹ Heo Bích); (3) Thống kê đa kỳ Ngày/Tuần/Tháng/Năm & báo cáo 6 tháng; (4) Cảnh báo ngân sách 80%/100%; (5) Bảo vệ danh mục mặc định & xuất CSV.

2. **Thầy hỏi:** *"File CSV xuất ra xử lý thế nào để mở bằng Microsoft Excel không bị lỗi font tiếng Việt hay vỡ cột khi ghi chú có dấu phẩy?"*
   - **Trả lời:** Hàm `export_transactions_csv()` gắn ký tự **UTF-8 BOM (`\ufeff`)** ở đầu file để Excel nhận diện đúng bảng mã tiếng Việt, đồng thời dùng `csv.writer` chuẩn của Python để tự bọc ngoặc kép khi ghi chú chứa dấu phẩy hoặc dấu nháy kép.

3. **Thầy hỏi:** *"Vì sao không cho xóa danh mục như `Ăn uống`, `Hoá đơn` hay danh mục đã có giao dịch?"*
   - **Trả lời:** Các danh mục mặc định (`user_id = None`) được khóa bảo vệ để mọi tài khoản luôn có đủ nhóm thu/chi chuẩn. Với danh mục người dùng tự thêm, nếu đã có giao dịch hoặc ngân sách gắn vào thì hệ thống cũng chặn xóa để đảm bảo toàn vẹn dữ liệu lịch sử.
