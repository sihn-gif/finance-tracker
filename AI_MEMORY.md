# AI_MEMORY.md — Bộ nhớ dùng chung cho mọi AI Agent

> **Đọc file này đầu tiên** trước khi sửa code hoặc trả lời về dự án **Personal Finance Tracker (Nhóm 3 - MAMA22IU21)**. File này là nguồn sự thật thống nhất để các AI (Antigravity, Claude, ChatGPT, Cursor...) hiểu toàn bộ kiến trúc, quy ước, số liệu và trạng thái hiện tại.

---

## 1. Thông tin nhanh
- **Repo:** `https://github.com/sihn-gif/finance-tracker`
- **Live Demo:** `https://sinhpy.pythonanywhere.com/`
- **Hạn nộp:** `2026-12-16` (D1 Báo cáo < 10 trang A4: 70%, D2 Demo: 30%)
- **Nhóm 3:**
  - Nguyễn Trung Sinh (`MAMAIU22124`, `sihn-gif`) — Tech Lead, Backend, Deploy, Review/Merge
  - Huỳnh Hồng Nhung (`MAMAIU22139`, `nhungzoie`) — Frontend, Báo cáo tháng, Usability testing
  - Trần Tố Uyên (`MAMAIU22146`, `ttmiuz904-arch`) — Test, Bảng test case, Hoàn thiện báo cáo
- **Nguyên tắc bắt buộc:** Cả nhóm là người mới → giữ code đơn giản, dễ đọc, **không** thêm React/Django/ORM khác; giải thích bằng tiếng Việt ngắn gọn khi sửa.

---

## 2. Kiến trúc 3 lớp & Bản đồ File

```text
finance-tracker/
├── app/
│   ├── __init__.py          # create_app(config), SECRET_KEY từ env, seed danh mục mặc định
│   ├── models.py            # Category, Transaction, Budget (SQLite via Flask-SQLAlchemy)
│   ├── services.py          # TOÀN BỘ logic nghiệp vụ, tính toán, validation (ném ValueError tiếng Việt)
│   ├── routes.py            # Blueprint `main` (mỏng, chỉ nhận HTTP và gọi services)
│   ├── static/style.css     # CSS dùng chung (tone hồng phấn kiểu MoMo, dark mode, responsive)
│   └── templates/
│       ├── index.html            # Tổng quan (Dashboard kiểu ví điện tử)
│       ├── report.html           # Báo cáo tháng + so sánh tháng trước + biểu đồ 6 tháng
│       ├── edit_transaction.html # Sửa giao dịch
│       └── categories.html       # Quản lý danh mục
├── tests/test_services.py   # 55 unit/integration tests (SQLite in-memory `sqlite://`)
├── docs/                    # design.md, user-stories.md, test-cases.md, deploy.md, report-draft.md
├── wsgi.py / run.py         # Entrypoint production (WSGI) và local (FLASK_DEBUG=1)
└── seed.py                  # Dữ liệu mẫu 3 tháng (random.seed(42))
```

---

## 3. Mô hình dữ liệu & Quy tắc nghiệp vụ

- **Tiền tệ:** lưu số nguyên `int` (VND), **không dùng `float`**.
- **`Category(id, name unique, type)`:** `type` là `"income"` hoặc `"expense"`. Không phân biệt hoa/thường khi kiểm tra trùng tên (so sánh bằng `.lower()` trong Python vì SQLite `LOWER()` không xử lý chữ tiếng Việt có dấu).
- **`Transaction(id, amount > 0, date, note <= 200, category_id FK)`:** ghi chú > 200 ký tự tự cắt còn 200.
- **`Budget(id, category_id FK, month "YYYY-MM", limit_amount > 0)`:** `UniqueConstraint(category_id, month)`, chỉ cho danh mục `"expense"`.
- **Cảnh báo ngân sách:** `< 80%` → `ok`, `80–99%` → `warning`, `>= 100%` → `exceeded`.
- **Lọc tháng:** dùng nửa khoảng `[ngày 1, ngày 1 tháng sau)` qua `month_bounds(month)`.

---

## 4. API nội bộ (`app/services.py`) & Routes (`app/routes.py`)

### Các hàm trong `services.py`
- **Danh mục:** `ensure_default_categories()`, `list_categories()`, `add_category(name, type_)`, `delete_category(category_id)` (chặn xóa nếu còn transaction hoặc budget).
- **Validation & Thời gian:** `parse_amount(value)`, `parse_date(value)`, `month_bounds(month)`, `shift_month(month, delta)`, `diff_info(curr, prev)`.
- **Giao dịch:** `get_transaction(id)`, `add_transaction(...)`, `update_transaction(...)`, `delete_transaction(id)`, `list_transactions(month)`, `export_transactions_csv(month)` (UTF-8 BOM `\ufeff`).
- **Báo cáo & Chỉ số UX:** `month_summary(month)`, `spending_by_category(month)`, `dashboard_insights(month)` (tính trung bình chi/ngày, tỷ lệ tiết kiệm, top danh mục, bảng phân bổ `%`, so sánh tháng trước), `month_report_data(month)` (xu hướng 6 tháng + đối chiếu danh mục).
- **Ngân sách:** `budget_level(spent, limit)`, `set_budget(category_id, month, limit)`, `budget_status(month)` (kèm `remaining`), `budget_overview(month)`.

### Các Route (`bp = Blueprint("main", __name__)`)
- `GET /?month=YYYY-MM` — Dashboard tổng quan
- `GET /report?month=YYYY-MM` — Báo cáo tháng & biểu đồ 6 tháng
- `POST /transactions` — Thêm giao dịch
- `GET/POST /transactions/<id>/edit` — Sửa giao dịch
- `POST /transactions/<id>/delete` — Xóa giao dịch
- `POST /budgets` — Đặt ngân sách
- `GET /export?month=YYYY-MM` — Tải CSV
- `GET/POST /categories` & `POST /categories/<id>/delete` — Quản lý danh mục

---

## 5. Lệnh kiểm tra nhanh cho AI Agent
```cmd
venv\Scripts\activate
pytest -v
```
**Quy tắc trước khi kết thúc mọi sửa đổi:** chạy `pytest -v` phải đạt **100% passed** (hiện tại: **55 passed**), không bỏ qua hoặc xóa test, không đưa mật khẩu/token vào repo.
