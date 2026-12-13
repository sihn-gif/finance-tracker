# Sổ Chi Tiêu VNĐ — Finance Tracker (Release v0.1)

Ứng dụng web quản lý thu chi cá nhân đa tài khoản với biểu đồ cột theo ngày, dự đoán mệnh giá thông minh ngay khi nhập, tự thêm/xoá mục thu chi riêng, chuyển đổi nhanh nhiều tài khoản trên cùng trình duyệt và xuất báo cáo Excel (`.xlsx`) gộp cột chuyên nghiệp.

- **Nhóm 3 (MAMA22IU21):** Nguyễn Trung Sinh · Huỳnh Hồng Nhung · Trần Tố Uyên
- **Công nghệ:** Python 3.11+, Flask, Flask-SQLAlchemy (SQLite), Chart.js, pytest (thuần thư viện chuẩn cho xuất `.xlsx`)
- **Live Demo:** https://sinhpy.pythonanywhere.com/

---

## Cài đặt & Chạy nhanh trên PC

```bash
git clone https://github.com/sihn-gif/finance-tracker.git
cd finance-tracker

python -m venv venv
venv\Scripts\activate          # Windows (macOS/Linux: source venv/bin/activate)

pip install -r requirements.txt
python create_demo_year.py     # Tạo 1 tài khoản demo 12 tháng mới (demo1, demo2... / mật khẩu: 1234)
python run.py                  # Mở http://127.0.0.1:5000 (hoặc nháy đúp start_local_web.bat trên Windows)
```

Chạy kiểm thử tự động: `pytest -v` (**24/24 passed**)

---

## Bản đồ File & Chức năng thực tế (v0.1)

| Đường dẫn | Chức năng trong hệ thống |
|---|---|
| `app/__init__.py` | Khởi tạo Flask, cấu hình phiên đăng nhập 30 ngày & tự nâng cấp SQLite |
| `app/database_models.py` | 3 bảng dữ liệu: `User` (Tài khoản), `Category` (Mục thu/chi), `Transaction` (Giao dịch VNĐ) |
| `app/finance_service.py` | Nghiệp vụ cốt lõi: đăng ký/đăng nhập, thêm/xoá mục bằng dấu `×`, biểu đồ cột ngày & tổng hợp số dư |
| `app/excel_exporter.py` | Bộ xuất báo cáo tháng `.xlsx` thuần Python: gộp cột cha `Thu`/`Chi`, chia cột con từng mục, màu xen kẽ, căn giữa, định dạng `100.000.000 VND` |
| `app/web_routes.py` | Các route web, chuyển nhanh đa tài khoản (`/switch-to/<id>`) & xuất Excel (`/export`) |
| `app/static/vnd_banknote_icon.svg` | Icon tờ tiền VNĐ trên tab trình duyệt & góc trái trên cùng |
| `app/static/dashboard_theme.css` | Giao diện Sáng / Tối hài hoà, popup nổi tự ẩn sau 2 giây & bố cục 3 cột |
| `app/templates/base_layout.html` | Khung HTML gốc, nút icon Sáng/Tối & hệ thống popup nổi 2 giây |
| `app/templates/login_register.html` | Đăng nhập (kèm `Lưu mật khẩu`) & Tạo tài khoản không cần email |
| `app/templates/expense_dashboard.html` | Giao diện chính 3 cột: **Cột trái** (Đổi nhanh tài khoản `▾`, icon Sáng/Tối, Tải Excel) · **Cột giữa** (Biểu đồ cột ngày, Dự đoán số tiền, Mục thu/chi + dấu `×` + nút `Thêm`, Ngày/Tháng/Năm căn giữa vừa gõ vừa chọn) · **Cột phải** (Số dư tháng & Chọn Tháng/Năm tiếng Việt) |
| `create_demo_year.py` | Mỗi lần chạy tạo thêm 1 tài khoản demo 12 tháng mới |
| `start_local_web.bat` / `run.py` / `wsgi.py` | Bật nhanh trên Windows PC (`start_local_web.bat`, `run.py`) & chạy server PythonAnywhere (`wsgi.py`) |
| `tests/test_finance_app.py` | 24 kịch bản kiểm thử tự động toàn bộ nghiệp vụ, giao diện và cấu trúc XML của file `.xlsx` |

---

## Tài liệu trong `docs/`

- `docs/system_architecture.md`: Sơ đồ ERD & kiến trúc 3 lớp
- `docs/final_report_draft.md`: Bản thảo báo cáo đồ án (< 10 trang A4)
- `docs/team_presentation_qa.md`: Vai trò 3 thành viên & câu hỏi mô phỏng vấn đáp
- `docs/test_cases_beta.md`: Danh sách kịch bản kiểm thử tự động v0.1
- `docs/pythonanywhere_deploy.md`: Hướng dẫn cập nhật lên PythonAnywhere
