# Báo cáo Đồ án Môn Software Engineering (MAMA22IU21) — Release v0.1

**Đề tài:** Personal Finance Tracker (Sổ Chi Tiêu VNĐ)  
**Nhóm 3:** Nguyễn Trung Sinh (`MAMAIU22124`) · Huỳnh Hồng Nhung (`MAMAIU22139`) · Trần Tố Uyên (`MAMAIU22146`)  
**Giảng viên hướng dẫn:** Assoc. Prof. Dr. Tran Manh Ha  
**Link Demo:** https://sinhpy.pythonanywhere.com/

---

## 1. Giới thiệu
Sổ Chi Tiêu VNĐ (v0.1) là ứng dụng web quản lý thu chi cá nhân đa tài khoản với giao diện 3 cột cân đối: theo dõi trực quan bằng **biểu đồ cột theo ngày**, nhập tiền nhanh với **gợi ý mệnh giá thông minh**, tuỳ biến thêm/xoá mục thu chi riêng cho từng người dùng, chuyển đổi tức thì giữa nhiều tài khoản trên cùng trình duyệt và xuất **báo cáo Excel (`.xlsx`)** phân cột chuyên nghiệp.

## 2. Kiến trúc 3 lớp & Cơ sở dữ liệu
- **Điều hướng (`app/web_routes.py`):** Quản lý phiên đa tài khoản (`logged_accounts`), lưu đăng nhập 30 ngày, điều phối giao dịch và tải báo cáo.
- **Nghiệp vụ (`app/finance_service.py` & `app/excel_exporter.py`):** Kiểm tra dữ liệu chặt chẽ, cô lập theo `user_id`, tổng hợp thu/chi từng ngày trong 1 truy vấn SQL và đóng gói báo cáo `.xlsx` thuần thư viện chuẩn Python.
- **Dữ liệu (`app/database_models.py`):**
  - `User(id, username, password_hash, hidden_categories)`
  - `Category(id, name, type, user_id)` — 7 mục mặc định (`Tiền Lương`, `Tiền Thưởng` | `Giải Trí`, `Hoá Đơn`, `Học Tập`, `Đi Lại`, `Ăn Uống`) + mục riêng từng tài khoản.
  - `Transaction(id, amount, date, note, category_id, user_id)` — tiền lưu số nguyên VNĐ (`> 0`).

## 3. Điểm nhấn UX/UI & Báo cáo Excel
1. **Cột Trái:** Icon tờ tiền VNĐ (`vnd_banknote_icon.svg`), mũi tên `▾` chuyển nhanh giữa các profile đã đăng nhập trên trình duyệt không cần gõ lại mật khẩu, nút icon Sáng/Tối cạnh tên tài khoản, và nút **Tải báo cáo Excel**.
2. **Cột Giữa:** Biểu đồ cột theo từng ngày trong tháng; ô nhập tiền gợi ý thông minh ngay khi gõ (`1` → `1k..10tr`, `23` → `23k, 230k, 2tr3`); các pill danh mục tự co giãn đủ chữ kèm nút `×` xoá và nút `+ Thêm`; bộ chọn `Ngày · Tháng · Năm` căn giữa vừa gõ số vừa chọn danh sách; popup thông báo nổi tự ẩn sau 2 giây.
3. **Cột Phải:** Hiển thị **Số dư tháng**, `Tổng thu`, `Tổng chi` và bộ chọn **Tháng / Năm** hoàn toàn bằng tiếng Việt (vừa gõ vừa chọn).
4. **Báo cáo Excel (`.xlsx`):** Gộp cột cha `Thu` và `Chi` phía trên các cột nhỏ của từng mục, căn giữa toàn bộ, tô màu dòng ngày xen kẽ và định dạng chuẩn `100.000.000 VND` kèm 2 dòng tổng kết cuối bảng.

## 4. Kiểm thử & Phân công
- **Kiểm thử tự động (`tests/test_finance_app.py`):** **24/24 test cases đạt 100%** (`pytest -v`).
- **Phân công:**
  - **Nguyễn Trung Sinh:** Kiến trúc 3 lớp, DB & đa phiên tài khoản, bộ xuất `.xlsx`, deploy PythonAnywhere.
  - **Huỳnh Hồng Nhung:** Giao diện 3 cột Sáng/Tối, biểu đồ cột ngày, dự đoán mệnh giá, bộ chọn ngày căn giữa & usability testing.
  - **Trần Tố Uyên:** Bộ kiểm thử tự động `pytest`, bảng test case và biên soạn báo cáo.
