# AI_MEMORY.md — Bộ nhớ dùng chung cho mọi AI Agent

> **Đọc file này đầu tiên** trước khi sửa code hoặc trả lời về dự án **Personal Finance Tracker (Nhóm 3 - MAMA22IU21)**.

---

## 1. Thông tin nhanh
- **Repo:** `https://github.com/sihn-gif/finance-tracker`
- **Live Demo:** `https://sinhpy.pythonanywhere.com/`
- **Hạn nộp:** `2026-12-16` (D1 Báo cáo < 10 trang A4: 70%, D2 Demo: 30%)
- **Nhóm 3:**
  - Nguyễn Trung Sinh (`MAMAIU22124`, `sihn-gif`) — Tech Lead, Backend, Auth/DB, Deploy, Review/Merge
  - Huỳnh Hồng Nhung (`MAMAIU22139`, `nhungzoie`) — Frontend UI/UX, Báo cáo tháng, Usability testing
  - Trần Tố Uyên (`MAMAIU22146`, `ttmiuz904-arch`) — Unit Test, Bảng test case, Xuất CSV, Báo cáo
- **Nguyên tắc bắt buộc:** Giữ kiến trúc Flask 3 lớp gọn nhẹ, dễ hiểu, **không** đưa React/Django/ORM khác vào; chạy `pytest -v` xanh 100% trước khi push.

---

## 2. Kiến trúc 3 lớp & Bản đồ File

```text
finance-tracker/
├── app/
│   ├── __init__.py          # create_app(), tự nâng cấp schema SQLite cũ, seed 10 danh mục mặc định
│   ├── models.py            # User, Category, Transaction, Budget, PiggySaving
│   ├── services.py          # TOÀN BỘ logic nghiệp vụ, auth, đa kỳ thống kê, validation (ValueError tiếng Việt)
│   ├── routes.py            # Blueprint `main` (bắt buộc đăng nhập, gọi services theo user_id)
│   ├── static/style.css     # CSS gọn nhẹ phong cách Apple / Claude AI (4 cột desktop, Sáng/Tối)
│   └── templates/
│       ├── base.html             # Layout gốc + công tắc gạt Sáng/Tối (localStorage `ft_theme`)
│       ├── auth.html             # Đăng nhập & Tạo tài khoản (không cần email)
│       ├── index.html            # Dashboard 4 cột (Menu+Heo Bích | Thu nhập | Chi tiêu | Đa biểu đồ)
│       ├── report.html           # Báo cáo tháng + so sánh tháng trước + biểu đồ cột 6 tháng
│       ├── edit_transaction.html # Sửa giao dịch
│       └── categories.html       # Quản lý danh mục riêng + mặc định
├── tests/test_services.py   # 68 unit & route tests (SQLite in-memory `sqlite://`)
├── docs/                    # design.md, user-stories.md, test-cases.md, deploy.md, report-draft.md, presentation-qa.md
├── wsgi.py / run.py         # Entrypoint production (WSGI) và local
└── seed.py                  # Mỗi lần chạy tạo thêm 1 tài khoản demo mới (demo1, demo2.../1234) đủ 12 tháng
```

---

## 3. Mô hình dữ liệu & Quy tắc nghiệp vụ

- **Tiền tệ:** lưu số nguyên `int` (VND), **không dùng `float`**. `parse_amount()` chấp nhận cả số nguyên lẫn chuỗi có dấu chấm phân cách nghìn (`"1.000.000"` → `1000000`).
- **`User(id, username unique, password_hash)`:** Đăng ký/đăng nhập không cần email (`username` 3–40 ký tự, không khoảng trắng; mật khẩu ≥ 4 ký tự, băm bằng `werkzeug.security`).
- **Cô lập dữ liệu (`user_id`):** Mọi `Transaction`, `Budget`, `PiggySaving` và `Category` tự tạo đều gắn `user_id`. Danh mục mặc định hệ thống có `user_id = None` (dùng chung cho mọi tài khoản, không cho phép người dùng xóa).
- **10 Danh mục mặc định:**
  - Thu (`income`): `Lương`, `Tiền được thưởng`, `Thu nhập khác`
  - Chi (`expense`): `Ăn uống`, `Giải trí`, `Học tập`, `Hoá đơn`, `Đi lại`, `Nhà ở`, `Khác`
- **`Budget`:** `UniqueConstraint(user_id, category_id, month)`, chỉ áp dụng cho danh mục `"expense"`. Ngưỡng cảnh báo: `< 80%` (`ok`), `80–99%` (`warning`), `>= 100%` (`exceeded`).
- **`PiggySaving` (Quỹ Heo Bích):** Lưu tiền tiết kiệm bỏ ống riêng từng tài khoản (`amount > 0`, `date`, `note <= 120`, `user_id`).
- **Kỳ thống kê:** `month_bounds(month)` và `period_bounds(period)` dùng nửa khoảng `[start, end)` cho `day`, `week`, `month`, `year`.

---

## 4. Các Route chính (`app/routes.py`)

- `GET/POST /login`, `GET/POST /register`, `GET/POST /logout` — Xác thực người dùng
- `GET /?month=YYYY-MM` — Dashboard 4 cột
- `GET /report?month=YYYY-MM` — Báo cáo tháng & xu hướng 6 tháng
- `POST /transactions`, `GET/POST /transactions/<id>/edit`, `POST /transactions/<id>/delete` — CRUD giao dịch
- `POST /budgets` — Đặt ngân sách tháng
- `POST /piggy`, `POST /piggy/<id>/delete` — Nạp / xóa khoản tiết kiệm Quỹ Heo Bích
- `GET /export?month=YYYY-MM` — Tải CSV (UTF-8 BOM `\ufeff`)
- `GET/POST /categories`, `POST /categories/<id>/delete` — Quản lý danh mục

---

## 5. Kiểm tra bắt buộc trước khi push

```bash
.\venv\Scripts\python.exe -m pytest -v
```
Toàn bộ **68 tests** phải đạt `PASSED`.
