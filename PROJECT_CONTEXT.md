# PROJECT_CONTEXT: Personal Finance Tracker (Nhóm 3, Mini-project 1.1)

> Tóm tắt bối cảnh dự án môn Software Engineering (`MAMA22IU21`, HCMC International University — Giảng viên: Assoc. Prof. Dr. Tran Manh Ha).

## 1. Bối cảnh & Mục tiêu
- **Đề tài:** Problem 1.1 Personal Finance Tracker. Ứng dụng quản lý thu chi, phân loại danh mục, ngân sách tháng, quỹ tiết kiệm và trực quan hóa đa biểu đồ.
- **Sản phẩm nộp (hạn 2026-12-16):**
  - **D1 (70%):** Báo cáo thiết kế & cài đặt (< 10 trang A4).
  - **D2 (30%):** Demo trực tiếp ứng dụng & vấn đáp nhóm.

## 2. Thành viên Nhóm 3

| Thành viên | MSSV | Vai trò chính |
|---|---|---|
| Nguyễn Trung Sinh | MAMAIU22124 | Tech Lead, Backend/Auth/DB, Deploy, Review & Merge PR |
| Huỳnh Hồng Nhung | MAMAIU22139 | Frontend UI/UX (4 cột Apple/Claude, `/report`), Usability Testing |
| Trần Tố Uyên | MAMAIU22146 | Unit Testing (68 tests), Test Cases, Xuất CSV, Tài liệu & Báo cáo |

## 3. Công nghệ & Kiến trúc
- **Stack:** Python 3.11+, Flask, Flask-SQLAlchemy, SQLite, Jinja2 + CSS thuần, Chart.js 4.4, pytest.
- **Kiến trúc 3 lớp:** `routes.py` (điều hướng web mỏng + session auth) → `services.py` (toàn bộ nghiệp vụ & validation) → `models.py` (ORM SQLite).
- **Live Demo:** `https://sinhpy.pythonanywhere.com/`

## 4. Mô hình dữ liệu & Tính năng hiện tại
1. **Đa tài khoản riêng tư (`User`):** Đăng ký / Đăng nhập bằng tên đăng nhập & mật khẩu (không cần email), mật khẩu băm bằng `werkzeug.security`. Mỗi tài khoản lưu độc lập giao dịch, ngân sách, danh mục riêng và Quỹ Heo Bích.
2. **10 Danh mục mặc định (`Category`):**
   - Thu nhập: `Lương`, `Tiền được thưởng`, `Thu nhập khác`.
   - Chi tiêu: `Ăn uống`, `Giải trí`, `Học tập`, `Hoá đơn`, `Đi lại`, `Nhà ở`, `Khác` (+ người dùng tự tạo thêm).
3. **Giao diện 4 cột phong cách Apple / Claude AI (`index.html`, `style.css`):**
   - **Cột 1:** Công tắc gạt Sáng/Tối, menu icon tinh gọn, và **Banner Quỹ Heo Bích** (`PiggySaving`) để nạp tiết kiệm.
   - **Cột 2 (Thu nhập) & Cột 3 (Chi tiêu + Ngân sách):** Mặc định `0 vnđ`, chọn nhanh mệnh giá `1k`–`500k`, lưới icon danh mục trực quan, chọn `Ngày · Tháng · Năm` bằng click hoặc cuộn chuột.
   - **Cột 4 (Phân tích đa biểu đồ):** Chọn kỳ (`Ngày · Tuần · Tháng · Năm`) và 5 dạng biểu đồ (`Vòng Donut`, `Tròn Pie`, `Cột Bar`, `Cực Polar`, `So sánh Thu/Chi/Heo Bích`).
4. **Báo cáo & Tiện ích:** Trang `/report` đối chiếu tháng trước + biểu đồ 6 tháng; xuất CSV UTF-8 BOM; script `python seed.py` mỗi lần chạy tự sinh thêm 1 tài khoản demo mới (`demo1`, `demo2`... / mật khẩu `1234`) với 12 tháng dữ liệu.
5. **Kiểm thử:** **68 unit & integration tests** (`tests/test_services.py`) đều đạt 100%.

## 5. Hướng dẫn cho AI Agent
1. Giữ nguyên kiến trúc 3 lớp (`routes.py` mỏng, logic ở `services.py`, template kế thừa `base.html`).
2. Tiền luôn lưu `int` VND; validation ném `ValueError` tiếng Việt; mọi truy vấn dữ liệu người dùng phải lọc theo `user_id`.
3. Mọi thay đổi phải giữ `pytest` xanh 100% và giải thích ngắn gọn, dễ hiểu để cả 3 thành viên nắm vững khi vấn đáp.
