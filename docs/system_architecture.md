# Kiến trúc hệ thống — Sổ chi tiêu (Finance Tracker)

## 1. Cấu trúc thư mục
- `run.py` — Điểm khởi chạy Flask dev server (`http://127.0.0.1:5000`).
- `manage_users.py` — Công cụ CLI quản lý tài khoản (`list`, `add`, `delete`).
- `app/__init__.py` — Khởi tạo Flask app, SQLite (`instance/finance.db`), đăng ký blueprint.
- `app/database_models.py` — 3 bảng chính: `User`, `Category`, `Transaction`.
- `app/finance_service.py` — Logic nghiệp vụ: xác thực, danh mục, giao dịch, thống kê biểu đồ (`day`/`month`/`year`), xoá hàng loạt, xuất Excel.
- `app/excel_exporter.py` — Tạo file `.xlsx` chuẩn OOXML (không cần thư viện ngoài): 1 tháng, khoảng `Từ – Đến`, hoặc cả năm (`Tong hop` + sheet chi tiết từng tháng).
- `app/web_routes.py` — Các route web, API `/api/chart`, `/export`, `/transactions/bulk-delete`, `/admin`.
- `app/templates/` — `base_layout.html`, `login_register.html`, `expense_dashboard.html`, `admin_users.html`.
- `app/static/dashboard_theme.css` — Giao diện 4 cột (tối ưu Windows 11, font Segoe UI Variable, Light/Dark mode).
- `tests/test_finance_app.py` — Bộ test tự động `pytest` (28 test cases).

## 2. Bố cục Dashboard (4 cột)
1. **Cột 1 (Trái):** Số dư tháng + Lịch Windows 11 (chấm xanh/cam theo ngày có thu/chi, xem nhanh giao dịch theo ngày).
2. **Cột 2 (Giữa màn hình):** Biểu đồ cột theo ngày/tháng/năm + Lịch sử giao dịch nhóm theo ngày (lọc Thu/Chi, tìm `Ngày/Tháng/Năm`, chọn & xoá hàng loạt, sửa từng dòng).
3. **Cột 3 (Phải giữa):** Form nhập Thu Nhập / Chi Tiêu (gợi ý số tiền thông minh, danh mục tuỳ chỉnh, giữ nguyên tab đang chọn sau khi lưu).
4. **Cột 4 (Thanh dọc góc phải):** Logo, Avatar (Đổi tài khoản nhanh / Đăng xuất), nút Sáng/Tối, nút Xuất báo cáo Excel (3 chế độ: `Tháng`, `Từ – Đến`, `Năm`).
