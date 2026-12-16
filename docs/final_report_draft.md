# Báo cáo Đồ án — Sổ chi tiêu (Finance Tracker)

## 1. Tổng quan
**Sổ chi tiêu** là ứng dụng web quản lý thu chi cá nhân bằng Python (Flask + SQLite), hỗ trợ đa tài khoản, trực quan hoá dòng tiền theo ngày/tháng/năm và xuất báo cáo Excel nhiều sheet.

## 2. Các chức năng đã hoàn thiện
- **Quản lý tài khoản:** Đăng ký, đăng nhập (băm mật khẩu bằng `werkzeug.security`), chuyển đổi nhanh nhiều tài khoản trong cùng trình duyệt, trang quản trị `/admin` và CLI `manage_users.py`.
- **Nhập liệu thông minh:** Phân tách Thu Nhập / Chi Tiêu, gợi ý số tiền nhanh (`1k`, `10k`, `100k`, `1tr`...), thêm/xoá danh mục tuỳ chỉnh theo từng tài khoản, giữ nguyên tab và danh mục đang chọn sau khi lưu.
- **Theo dõi & Lịch sử:** Biểu đồ cột Chart.js theo ngày/tháng/năm; Lịch Windows 11 đánh dấu ngày có thu/chi; Lịch sử giao dịch nhóm theo ngày, tìm kiếm theo `Ngày/Tháng/Năm`, sửa từng dòng và chọn/xoá hàng loạt.
- **Xuất báo cáo Excel (`.xlsx`):** Hỗ trợ 3 chế độ (`Tháng`, `Từ – Đến`, `Năm`) với sheet `Tong hop` và các sheet chi tiết từng tháng.

## 3. Kiểm thử & Triển khai
- **Kiểm thử tự động:** `pytest` đạt **28/28 passed**.
- **Triển khai:** Đã deploy lên PythonAnywhere (`https://sinhpy.pythonanywhere.com/`) và đồng bộ mã nguồn trên GitHub (`main`).
