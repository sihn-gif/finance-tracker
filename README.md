# Personal Finance Tracker (Nhóm 3 – Mini-project 1.1)

Ứng dụng web quản lý thu chi cá nhân đa tài khoản (dữ liệu cô lập riêng từng người dùng), tích hợp **Quỹ Heo Bích** tiết kiệm, đặt ngân sách tháng kèm cảnh báo, và phân tích đa biểu đồ theo **Ngày · Tuần · Tháng · Năm**.

- **Nhóm:** Nguyễn Trung Sinh · Huỳnh Hồng Nhung · Trần Tố Uyên
- **Công nghệ:** Python 3.11+, Flask, SQLite (Flask-SQLAlchemy), Chart.js, pytest
- **Live Demo:** `https://sinhpy.pythonanywhere.com/`

## Cài đặt và chạy

```bash
git clone https://github.com/sihn-gif/finance-tracker.git
cd finance-tracker

python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux

pip install -r requirements.txt
python seed.py                 # Tạo thêm 1 tài khoản demo 1 năm (demo1, demo2... / mật khẩu: 1234)
python run.py                  # Mở http://127.0.0.1:5000
```

Chạy kiểm thử tự động: `pytest -v` (**68/68 passed**)

## Cấu trúc thư mục

| Đường dẫn | Vai trò |
|---|---|
| `app/__init__.py` | Khởi tạo Flask, tự động nâng cấp schema SQLite, tạo 10 danh mục mặc định |
| `app/models.py` | Bảng dữ liệu: `User`, `Category`, `Transaction`, `Budget`, `PiggySaving` |
| `app/services.py` | Toàn bộ logic nghiệp vụ, xác thực tài khoản, thống kê đa kỳ & validation |
| `app/routes.py` | Các route web mỏng (nhận HTTP request, gọi `services.py`) |
| `app/static/style.css` | Giao diện Apple / Claude AI ấm áp, 4 cột desktop, Sáng / Tối, responsive |
| `app/templates/` | `base.html`, `auth.html`, `index.html`, `report.html`, `categories.html`, `edit_transaction.html` |
| `tests/test_services.py` | **68 unit & integration tests** trên SQLite in-memory |
| `seed.py` | Tạo 1 tài khoản demo mới với dữ liệu 12 tháng mỗi lần chạy |

## Tính năng nổi bật

- **Đăng ký / Đăng nhập không cần email:** Mã hóa mật khẩu an toàn (`werkzeug.security`), tách riêng hoàn toàn dữ liệu giao dịch, ngân sách, danh mục tự tạo và Quỹ Heo Bích cho từng tài khoản.
- **Giao diện 4 cột phong cách Apple / Claude AI:**
  1. **Cột 1 (Menu & Quỹ Heo Bích):** Công tắc gạt Sáng/Tối tức thì, menu icon tinh gọn, và banner **Quỹ Heo Bích** bỏ ống tiết kiệm.
  2. **Cột 2 (Thu nhập):** Mặc định `0 vnđ`, lưới mệnh giá nhanh `+1.000` đến `500k`, danh mục `Lương`, `Tiền được thưởng`, `Thu nhập khác`, chọn ngày bằng click hoặc **cuộn con lăn chuột**.
  3. **Cột 3 (Chi tiêu & Ngân sách):** Ô icon danh mục trực quan (`Ăn uống`, `Giải trí`, `Học tập`, `Hoá đơn`, `Đi lại`, `Nhà ở`, `Khác`), khung đặt ngân sách cảnh báo 80%/100%.
  4. **Cột 4 (Đa biểu đồ):** Chuyển đổi tức thì 4 kỳ (`Ngày`, `Tuần`, `Tháng`, `Năm`) × 5 chế độ biểu đồ (`Vòng Donut`, `Tròn Pie`, `Cột Bar`, `Cực Polar`, `So sánh Thu/Chi/Heo Bích`).
- **Báo cáo 6 tháng & Xuất CSV:** Trang `/report` đối chiếu tháng trước + xu hướng 6 tháng; xuất CSV chuẩn UTF-8 BOM mở trực tiếp trên Excel không lỗi tiếng Việt.

## Tài liệu dự án

- `AI_MEMORY.md` & `PROJECT_CONTEXT.md`: Ngữ cảnh kiến trúc & quy ước dự án
- `CONTRIBUTING.md`: Quy trình làm việc theo nhánh & Pull Request
- `docs/design.md`: ERD, kiến trúc 3 lớp, danh sách route & quy tắc nghiệp vụ
- `docs/user-stories.md`: User stories (`US1`–`US12`)
- `docs/test-cases.md`: Bảng test case đối chiếu với 68 automated tests
- `docs/report-draft.md`: Bản thảo báo cáo đồ án (< 10 trang A4)
- `docs/presentation-qa.md`: Tài liệu vai trò nhóm & câu hỏi mô phỏng phản biện
- `docs/deploy.md`: Hướng dẫn triển khai lên PythonAnywhere / Render
