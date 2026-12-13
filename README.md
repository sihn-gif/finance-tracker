# Sổ Chi Tiêu VNĐ — Finance Tracker (Bản Beta)

Ứng dụng web quản lý thu chi cá nhân đa tài khoản với biểu đồ cột theo ngày, dự đoán mệnh giá thông minh ngay khi nhập, tự thêm danh mục riêng cho từng tài khoản và xuất báo cáo CSV theo bảng ngày chuẩn Excel.

- **Nhóm 3 (MAMA22IU21):** Nguyễn Trung Sinh · Huỳnh Hồng Nhung · Trần Tố Uyên
- **Công nghệ:** Python 3.11+, Flask, Flask-SQLAlchemy (SQLite), Chart.js, pytest
- **Live Demo:** https://sinhpy.pythonanywhere.com/

---

## Cài đặt & Chạy nhanh

```bash
git clone https://github.com/sihn-gif/finance-tracker.git
cd finance-tracker

python -m venv venv
venv\Scripts\activate          # Windows (macOS/Linux: source venv/bin/activate)

pip install -r requirements.txt
python create_demo_year.py     # Tạo 1 tài khoản demo 12 tháng mới (demo1, demo2... / mật khẩu: 1234)
python run.py                  # Mở http://127.0.0.1:5000
```

Chạy kiểm thử tự động: `pytest -v`

---

## Sơ đồ tên file & Chức năng hoạt động thực tế của Web

| Tên file | Chức năng thực tế trong hệ thống |
|---|---|
| `app/__init__.py` | Khởi tạo Flask, tự động nâng cấp SQLite và nạp danh mục mặc định |
| `app/database_models.py` | 3 bảng dữ liệu cốt lõi: `User` (Tài khoản), `Category` (Mục thu/chi), `Transaction` (Giao dịch VNĐ) |
| `app/finance_service.py` | Toàn bộ xử lý nghiệp vụ: đăng ký/đăng nhập, thêm mục riêng, biểu đồ cột theo ngày, số dư tháng & xuất CSV |
| `app/web_routes.py` | Điều hướng web (`/login`, `/register`, `/switch-account`, `/`, `/transactions`, `/categories/quick`, `/export`) |
| `app/static/vnd_banknote_icon.svg` | Icon tờ tiền VNĐ hiển thị trên tab trình duyệt & góc trái trên cùng của ứng dụng |
| `app/static/dashboard_theme.css` | Bộ giao diện Sáng / Tối ấm áp (phong cách Apple / Claude AI) và bố cục 3 cột |
| `app/templates/base_layout.html` | Khung HTML chung, gắn favicon tờ tiền VNĐ và thanh gạt Chế độ Sáng / Tối |
| `app/templates/login_register.html` | Màn hình Đăng nhập / Tạo tài khoản (không cần email) + chọn nhanh tài khoản vừa dùng |
| `app/templates/expense_dashboard.html` | Giao diện chính 3 cột: **Cột trái** (Tài khoản, Đổi TK, Sáng/Tối, Tải CSV) · **Cột giữa** (Biểu đồ cột ngày, Nhập tiền dự đoán thông minh, Danh mục + nút Thêm, Chọn Ngày/Tháng/Năm & Ghi chú) · **Cột phải** (Số dư tháng & Chọn Tháng Tiếng Việt) |
| `create_demo_year.py` | Mỗi lần chạy tạo thêm 1 tài khoản mới (`demo1`, `demo2`...) với đầy đủ dữ liệu thu chi 1 năm |
| `run.py` / `wsgi.py` | Chạy ứng dụng trên máy cá nhân (`run.py`) và trên máy chủ PythonAnywhere (`wsgi.py`) |
| `tests/test_finance_app.py` | Bộ kiểm thử tự động toàn bộ nghiệp vụ, giao diện, cô lập đa tài khoản và định dạng xuất CSV |

---

## Tài liệu đi kèm trong `docs/`

- `docs/system_architecture.md`: Kiến trúc 3 lớp, sơ đồ ERD và quy tắc nghiệp vụ bản Beta
- `docs/final_report_draft.md`: Bản thảo báo cáo đồ án (< 10 trang A4)
- `docs/team_presentation_qa.md`: Vai trò 3 thành viên & câu hỏi mô phỏng vấn đáp với giảng viên
- `docs/test_cases_beta.md`: Bảng đối chiếu các kịch bản kiểm thử tự động
- `docs/pythonanywhere_deploy.md`: Hướng dẫn cập nhật bản Beta lên PythonAnywhere
