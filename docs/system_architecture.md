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

## 3. Sơ đồ ERD (Database SQLite — `instance/finance.db`)

```mermaid
erDiagram
    USER {
        int id PK "Khoá chính tự tăng"
        string username UK "Tối đa 40 ký tự, không trùng"
        string password_hash "Mật khẩu đã băm (werkzeug)"
        string hidden_categories "ID mục mặc định user đã ẩn"
    }

    CATEGORY {
        int id PK "Khoá chính tự tăng"
        string name "Tên mục (UK cùng user_id)"
        string type "income hoặc expense"
        int user_id FK "NULL = mặc định dùng chung"
    }

    TRANSACTION {
        int id PK "Khoá chính tự tăng"
        int amount "Số nguyên dương VNĐ"
        date date "Ngày giao dịch (YYYY-MM-DD)"
        string note "Ghi chú ngắn (≤ 200 ký tự)"
        int category_id FK "Thuộc danh mục nào"
        int user_id FK "Chủ sở hữu giao dịch"
    }

    USER ||--o{ CATEGORY : "tạo mục riêng"
    USER ||--o{ TRANSACTION : "sở hữu"
    CATEGORY ||--o{ TRANSACTION : "phân loại"
```

- **`UNIQUE (user_id, name)` trên `CATEGORY`:** Trong 1 tài khoản không trùng tên mục, nhưng 2 tài khoản khác nhau vẫn tạo được mục trùng tên.
- **`amount` kiểu `INTEGER`:** Tiền VNĐ lưu số nguyên để tránh sai số dấu phẩy động của `FLOAT`.
- **Cô lập dữ liệu:** Mọi thao tác xem/sửa/xoá đều lọc kèm `user_id == g.user.id`.
