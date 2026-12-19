# Sổ Chi Tiêu VNĐ — Finance Tracker (v1)

Ứng dụng web quản lý thu chi cá nhân đa tài khoản với giao diện 4 cột kiểu Windows 11, biểu đồ cột theo ngày, lịch Windows 11, lịch sử giao dịch chọn/xoá hàng loạt, gợi ý mệnh giá thông minh, tự thêm/xoá mục thu chi riêng, chuyển nhanh nhiều tài khoản và xuất báo cáo Excel (`.xlsx`) 3 chế độ (`Tháng` / `Từ – Đến` / `Năm`).

- **Nhóm 3 (MAMA22IU21):** Nguyễn Trung Sinh · Huỳnh Hồng Nhung · Trần Tố Uyên
- **Công nghệ:** Python 3.11+, Flask, Flask-SQLAlchemy (SQLite), Chart.js, pytest (thuần thư viện chuẩn cho xuất `.xlsx`)
- **Live Demo:** https://sinhpy.pythonanywhere.com/

---

## Cài đặt & Chạy nhanh trên PC

**Cách nhanh (Windows):** Nháy đúp `start_local_web.bat` — script tự tạo `venv`, cài `requirements.txt`, tạo tài khoản mẫu `demo1 / 1234` (nếu chưa có `instance/finance.db`) và mở `http://127.0.0.1:5000`.

**Cách thủ công (Windows / macOS / Linux):**
```bash
git clone https://github.com/sihn-gif/finance-tracker.git
cd finance-tracker

python -m venv venv
venv\Scripts\activate          # Windows (macOS/Linux: source venv/bin/activate)

pip install -r requirements.txt
python create_demo_year.py     # Tạo 1 tài khoản demo 12 tháng mới (demo1, demo2... / mật khẩu: 1234)
python run.py                  # Mở http://127.0.0.1:5000
```

Chạy kiểm thử tự động: `pytest -v` (**28/28 passed**)

---

## Bản đồ File & Chức năng thực tế (v1)

| Đường dẫn | Chức năng trong hệ thống |
|---|---|
| `app/__init__.py` | Khởi tạo Flask, cấu hình phiên 30 ngày & tự nâng cấp SQLite không mất dữ liệu |
| `app/database_models.py` | 3 bảng dữ liệu: `User`, `Category`, `Transaction` (`amount` lưu `Integer` VNĐ) |
| `app/finance_service.py` | Nghiệp vụ cốt lõi: đăng ký/đăng nhập, mục động dấu `×`, CRUD & xoá hàng loạt, thống kê biểu đồ, điều phối xuất Excel |
| `app/excel_exporter.py` | Bộ xuất `.xlsx` thuần Python (`zipfile` + OpenXML): 1 tháng, khoảng `Từ – Đến`, hoặc cả năm (`Tong hop` + sheet chi tiết từng tháng) |
| `app/web_routes.py` | Toàn bộ route web, chuyển nhanh đa tài khoản (`/switch-to/<id>`), xoá hàng loạt, `/export`, `/admin`, `/api/chart` |
| `app/static/vnd_banknote_icon.svg` | Icon tờ tiền VNĐ vector trên tab trình duyệt & thanh menu |
| `app/static/dashboard_theme.css` | Giao diện 4 cột Windows 11 (font `Segoe UI Variable`), Sáng/Tối tương phản cao, căn giữa Cột 2 & checkbox tuỳ biến |
| `app/templates/base_layout.html` | Khung HTML gốc, chống chớp trắng Dark Mode, nút đổi Sáng/Tối & toast nổi 2 giây |
| `app/templates/login_register.html` | Đăng nhập (kèm `Lưu mật khẩu`) & Tạo tài khoản không cần email |
| `app/templates/admin_users.html` | Trang quản trị `/admin` xem danh sách tài khoản, số giao dịch, tạo/xoá user |
| `app/templates/expense_dashboard.html` | Giao diện 4 cột: **Cột 1** (Số dư tháng + Lịch Windows 11) · **Cột 2** (Biểu đồ cột ngày + Lịch sử gom ngày, tìm kiếm & xoá hàng loạt) · **Cột 3** (Nhập Thu/Chi giữ nguyên tab sau khi lưu) · **Cột 4** (Menu dọc 60px: Logo, Avatar, Sáng/Tối, Xuất Excel 3 chế độ) |
| `manage_users.py` | CLI quản lý user (`list` / `add` / `delete`) trên localhost & PythonAnywhere Bash |
| `create_demo_year.py` | Tạo tài khoản demo 12 tháng (hoặc tuỳ chọn `--user --from --to`) |
| `start_local_web.bat` / `run.py` / `wsgi.py` | Khởi chạy tự động trên Windows PC (`start_local_web.bat`, `run.py`) & server PythonAnywhere (`wsgi.py`) |
| `tests/test_finance_app.py` | **28** kịch bản kiểm thử tự động toàn bộ nghiệp vụ, bảo mật `user_id`, giao diện, giữ tab Thu Nhập và cấu trúc XML `.xlsx` |

---

## Tài liệu trong `docs/`

- `docs/system_architecture.md`: Kiến trúc thư mục & bố cục 4 cột
- `docs/final_report_draft.md`: Bản thảo báo cáo đồ án
- `docs/team_presentation_qa.md`: Vai trò 3 thành viên & câu hỏi vấn đáp
- `docs/test_cases_beta.md`: Danh sách 7 nhóm kiểm thử tự động (28/28 passed)
- `docs/pythonanywhere_deploy.md`: Hướng dẫn cập nhật & quản lý user trên PythonAnywhere
