# Báo cáo Đồ án Môn Software Engineering (MAMA22IU21) — Bản Beta

**Đề tài:** Personal Finance Tracker (Sổ Chi Tiêu VNĐ)  
**Nhóm 3:** Nguyễn Trung Sinh (`MAMAIU22124`) · Huỳnh Hồng Nhung (`MAMAIU22139`) · Trần Tố Uyên (`MAMAIU22146`)  
**Giảng viên hướng dẫn:** Assoc. Prof. Dr. Tran Manh Ha  
**Link Demo:** https://sinhpy.pythonanywhere.com/

---

## 1. Giới thiệu
Sổ Chi Tiêu VNĐ là ứng dụng web quản lý thu chi cá nhân đa tài khoản với giao diện 3 cột tinh gọn: theo dõi dòng tiền trực tiếp trên **biểu đồ cột theo ngày**, nhập tiền nhanh nhờ **thuật toán dự đoán mệnh giá thông minh**, cho phép từng tài khoản tự tạo thêm mục thu/chi riêng, xem số dư theo tháng tiếng Việt và tải báo cáo CSV tổng hợp theo từng ngày trong tháng.

## 2. Kiến trúc & Cơ sở dữ liệu
- **3 lớp rõ ràng:** `web_routes.py` (điều hướng & session) → `finance_service.py` (nghiệp vụ & kiểm tra dữ liệu) → `database_models.py` (SQLite ORM).
- **3 bảng cốt lõi:**
  - `User(id, username, password_hash)`: Đăng ký/đăng nhập không cần email, băm mật khẩu bằng `werkzeug.security`.
  - `Category(id, name, type, user_id)`: Gồm 7 mục mặc định (`Tiền Lương`, `Tiền Thưởng` | `Giải Trí`, `Hoá Đơn`, `Học Tập`, `Đi Lại`, `Ăn Uống`) và các mục riêng do từng tài khoản bấm **`+ Thêm`**.
  - `Transaction(id, amount, date, note, category_id, user_id)`: Lưu số nguyên VNĐ (`> 0`), cô lập hoàn toàn giữa các tài khoản.

## 3. Điểm nhấn Trải nghiệm Người dùng (UX/UI)
1. **Cột Trái:** Icon tờ tiền VNĐ (`vnd_banknote_icon.svg`), thông tin tài khoản đang dùng kèm nút **Đổi tài khoản** / **Đăng xuất**, thanh gạt **Chế độ Sáng / Tối**, và nút **Tải báo cáo CSV**.
2. **Cột Giữa:**
   - **Biểu đồ cột theo ngày:** Trực quan hóa thu nhập và chi tiêu từ ngày 01 đến cuối tháng.
   - **Dự đoán số tiền thông minh:** Ẩn hoàn toàn khi chưa gõ để giữ giao diện sạch; khi gõ `1` tự gợi ý `1k, 10k, 100k, 1tr, 10tr`, gõ `23` gợi ý `23k, 230k, 2tr3, 23tr`, gõ `500` gợi ý `500k, 5tr, 50tr, 500tr`.
   - **Bộ chọn Ngày · Tháng · Năm tiếng Việt:** Bấm `−/+`, chọn danh sách, cuộn con lăn chuột hoặc chọn nhanh `Hôm nay` / `Hôm qua`.
3. **Cột Phải:** Hiển thị rõ **Số dư tháng** (Tổng thu − Tổng chi) và bảng chọn **Tháng 1 .. Tháng 12** hoàn toàn bằng tiếng Việt.
4. **Xuất CSV chuẩn Excel:** Bảng 4 cột `Ngày | Thu | Chi | Số dư` liệt kê từng ngày trong tháng kèm dòng `Tổng kết` cuối bảng (UTF-8 BOM).

## 4. Kiểm thử & Phân công
- **Kiểm thử tự động (`tests/test_finance_app.py`):** 100% test cases đạt (`pytest -v`), bao phủ validation số tiền/ngày, cô lập đa tài khoản, tạo mục riêng qua JSON, biểu đồ ngày và định dạng xuất CSV.
- **Phân công:**
  - **Nguyễn Trung Sinh:** Kiến trúc 3 lớp, DB & xác thực đa tài khoản, xuất CSV, deploy PythonAnywhere.
  - **Huỳnh Hồng Nhung:** Thiết kế giao diện 3 cột Sáng/Tối, biểu đồ cột ngày, dự đoán mệnh giá & usability testing.
  - **Trần Tố Uyên:** Kiểm thử tự động `pytest`, kịch bản test case và biên soạn báo cáo.
