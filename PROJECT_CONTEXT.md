# PROJECT_CONTEXT: Personal Finance Tracker (Nhóm 3, Mini-project 1.1)

> File này tóm tắt toàn bộ bối cảnh dự án để một AI agent/IDE assistant đọc và hỗ trợ đúng hướng. Hãy đọc hết trước khi đề xuất hoặc sửa code.

## 1. Bối cảnh môn học

- **Môn:** Software Engineering, mã MAMA22IU21, HCMC International University. Giảng viên: Assoc. Prof. Dr. Tran Manh Ha.
- **Thời gian:** 2026-10-24 đến 2026-12-16 (6 tuần). Cập nhật 2026-11-28, tức **đầu Tuần 6** (còn khoảng 18 ngày). Hạn chi tiết xem `docs/tasks.md`.
- **Đề tài:** Problem 1.1 Personal Finance Tracker (100 điểm). Ứng dụng ghi thu/chi, phân loại giao dịch, đặt ngân sách theo tháng, trực quan hóa chi tiêu.
- **Tính năng bắt buộc:** CRUD giao dịch, cảnh báo ngân sách, biểu đồ theo danh mục, báo cáo tháng.
- **Trọng tâm SE:** data modeling, validation, reporting, unit testing.
- **Sản phẩm nộp:**
  - D1 (70%): báo cáo mô tả thiết kế và cài đặt, **dưới 10 trang A4**.
  - D2 (30%): demo ứng dụng.
- **Timeline gợi ý của môn:** T1 yêu cầu/kế hoạch, T2 thiết kế (UML, DB schema, wireframe), T3 cài đặt lõi, T4 hoàn thiện tính năng và xử lý lỗi, T5 test và sửa lỗi, T6 deploy/tài liệu/demo.

## 2. Nhóm và năng lực

| Thành viên | MSSV | Vai trò | Trình độ |
|---|---|---|---|
| Nguyễn Trung Sinh | MAMAIU22124 | Tech lead / backend, review và merge | Biết code một chút (mạnh nhất nhóm) |
| Huỳnh Hồng Nhung | MAMAIU22139 | Frontend / giao diện / usability testing | Newbie |
| Trần Tố Uyên | MAMAIU22146 | Test / tài liệu / báo cáo | Newbie |

**Quan trọng cho AI agent:** cả nhóm là người mới. Hãy giải thích code đơn giản, từng bước, ưu tiên cách làm dễ hiểu hơn cách làm "hay". Không tự ý viết lại cả dự án hoặc đưa vào framework phức tạp. Cả ba phải hiểu code vì khi demo giảng viên có thể hỏi bất kỳ ai. Khi giúp, hãy giải thích **vì sao** chứ không chỉ đưa code.

## 3. Công nghệ

- Python 3.11+, Flask, Flask-SQLAlchemy, SQLite
- Giao diện: Jinja2 template + CSS thuần + Chart.js (CDN)
- Test: pytest
- Quản lý code: Git + GitHub (repo Private: `https://github.com/sihn-gif/finance-tracker`)
- Deploy dự kiến (Tuần 6): PythonAnywhere hoặc Render (gói miễn phí)
- Công cụ phụ: VS Code (hoặc Antigravity), DB Browser for SQLite, Thunder Client/Postman, draw.io/Figma

## 4. Cấu trúc project hiện có

```
finance-tracker/
├── app/
│   ├── __init__.py          # create_app(config): khởi tạo Flask, DB, seed danh mục mặc định
│   ├── models.py            # Category, Transaction, Budget
│   ├── services.py          # Logic nghiệp vụ + validation (nơi test)
│   ├── routes.py            # Các route web, gọi services
│   └── templates/index.html # Giao diện dashboard (1 trang)
├── tests/test_services.py   # 25 unit test (đang xanh)
├── seed.py                  # Tạo dữ liệu mẫu 3 tháng
├── run.py                   # Chạy app (python run.py -> http://127.0.0.1:5000)
├── requirements.txt         # flask, flask-sqlalchemy, pytest
├── .gitignore
└── README.md
```

Cách chạy: `python -m venv venv` → kích hoạt venv → `pip install -r requirements.txt` → `python seed.py` (tuỳ chọn) → `python run.py`. Test: `pytest`.

## 5. Thiết kế dữ liệu và quy tắc nghiệp vụ

**Bảng:**
- `Category(id, name unique, type: "income"|"expense")`. Danh mục mặc định: Lương, Thu nhập khác (thu); Ăn uống, Đi lại, Nhà ở, Giải trí, Học tập, Khác (chi).
- `Transaction(id, amount Integer, date Date, note ≤200, category_id FK)`.
- `Budget(id, category_id FK, month "YYYY-MM", limit_amount Integer)` với **UniqueConstraint(category_id, month)**.

**Quy tắc (đã cài trong `services.py`):**
- Tiền lưu **số nguyên VND**, không dùng float.
- Số tiền phải là số nguyên > 0; ngày đúng định dạng `YYYY-MM-DD`; danh mục phải tồn tại.
- Ngân sách chỉ cho danh mục **chi tiêu**; không trùng cùng danh mục + tháng; hạn mức > 0.
- Cảnh báo ngân sách: `ok` (< 80%), `warning` (≥ 80%), `exceeded` (≥ 100%).
- Lọc theo tháng dùng khoảng `[ngày 1, ngày 1 tháng sau)`; tháng 12 chuyển sang tháng 1 năm sau.
- Lỗi validation ném `ValueError` với thông điệp tiếng Việt; route bắt và hiển thị bằng `flash`.

**Hàm chính trong `services.py`:** `add_transaction`, `delete_transaction`, `list_transactions`, `month_summary`, `spending_by_category`, `set_budget`, `budget_status`, `budget_level`, `parse_amount`, `parse_date`, `month_bounds`.

**Route hiện có:** `GET /` (dashboard, tham số `?month=YYYY-MM`), `POST /transactions`, `POST /transactions/<id>/delete`, `POST /budgets`.

## 6. Trạng thái hiện tại

**Đã xong trên `main`:** thêm/xem/xóa giao dịch, đặt ngân sách theo tháng, cảnh báo 80%/100%, tổng thu/chi/còn lại, biểu đồ tròn chi tiêu theo danh mục, dữ liệu mẫu, 25 unit test.

**Đã cài đặt trên các nhánh `feature/*` (chờ review/merge):** sửa giao dịch (`feature/edit-transaction`), xuất CSV (`feature/export-csv`), test bổ sung + bảng test case (`feature/more-tests`), chuẩn bị deploy `wsgi.py` & `docs/deploy.md` (`feature/deploy-prep`), quản lý danh mục (`feature/manage-categories`), bản nháp báo cáo `docs/report-draft.md` (`feature/docs-and-report-draft`). Trang báo cáo `/report` đã có trên nhánh `origin/feature/report-page` của Nhung (chờ review & merge).

**Còn cần hoàn thiện / cần Nhung & Uyên thực hiện:** review và merge các PR vào `main`, chuyển logic tính toán của `/report` sang `services.py` + viết test cho `/report`, usability testing 2–3 người (Nhung), vẽ sơ đồ draw.io nếu cần & bổ sung ảnh chụp màn hình vào báo cáo (Uyên), deploy thực tế lên PythonAnywhere (Sinh).

## 7. Công việc còn lại (mỗi việc = 1 GitHub Issue)

**Sinh (backend / tech lead)**
- Quản lý danh mục (thêm/xóa; không cho xóa danh mục đang có giao dịch).
- Review và merge Pull Request của hai bạn mỗi 1-2 ngày.
- Hướng dẫn Uyên làm tính năng sửa giao dịch.
- Deploy (Tuần 6).

**Nhung (frontend)**
- Trang báo cáo tháng `/report`: tổng thu/chi/còn lại, bảng chi theo danh mục, so sánh với tháng trước, chọn tháng. Tạo `app/templates/report.html`, tái dùng `month_summary()` và `spending_by_category()`.
- Cải thiện giao diện, kiểm tra trên điện thoại, thêm biểu đồ cột thu/chi theo tháng nếu còn thời gian.
- Usability testing với 2-3 người ngoài nhóm (ghi thành công/thất bại, thời gian, chỗ bối rối) để đưa vào báo cáo.

**Uyên (test / tài liệu)**
- Đọc hiểu `tests/test_services.py`, chạy `pytest -v`.
- Bảng test case (Mã | Mô tả | Đầu vào | Mong đợi | Thực tế | Đạt/Không), thêm ít nhất 10 trường hợp mới.
- Viết thêm test (ví dụ: ghi chú > 200 ký tự, tháng trống, ngân sách = 0).
- Tính năng **Sửa giao dịch**: `update_transaction()` trong `services.py` (mẫu từ `add_transaction`), route `/transactions/<id>/edit`, form sửa, kèm test.
- Xuất CSV giao dịch trong tháng: route `/export?month=YYYY-MM`.
- Dựng khung báo cáo (< 10 trang A4): Giới thiệu, User stories, Use-case + Class diagram, ERD, Thiết kế UI, Kiểm thử, Kết luận.

**Ưu tiên nếu bị trễ:** CRUD ổn định (có sửa) → ngân sách + cảnh báo → một loại biểu đồ → báo cáo tháng → tính năng cộng điểm (xuất CSV, so sánh tháng).

## 8. Quy trình làm việc nhóm

- Không commit trực tiếp lên `main`. Mỗi việc một nhánh `feature/ten-viec`, mở Pull Request, Sinh review rồi merge.
- Trước khi push: `pytest` phải xanh hết.
- Commit message ngắn, rõ (ví dụ: `Add edit transaction`).
- Theo dõi bằng GitHub Issues + GitHub Projects (To do / Doing / Done).
- Họp 15-20 phút đầu tuần và giữa tuần. Kẹt quá 1-2 tiếng thì hỏi ngay.
- Seed dữ liệu: `python seed.py`. Test dùng DB trong bộ nhớ (`sqlite://`), không đụng dữ liệu thật.

## 9. Hướng dẫn cho AI agent khi hỗ trợ

1. **Giữ nguyên kiến trúc:** route mỏng, logic ở `services.py`, giao diện ở `templates/`. Không thêm framework mới (React, Django, ORM khác) nếu không được yêu cầu.
2. **Mọi logic mới phải có unit test** trong `tests/` theo kiểu hiện có (fixture `app`, helper `cat(name)`).
3. **Giữ quy ước:** tiền là `int` VND; validation ném `ValueError` thông điệp tiếng Việt; giao diện tiếng Việt, câu ngắn, rõ hành động.
4. **Giải thích bằng ngôn ngữ đơn giản**, chỉ rõ file nào, hàm nào, vì sao sửa. Đề xuất thay đổi nhỏ, từng bước.
5. **Không làm thay hoàn toàn:** với việc của Nhung và Uyên, hướng dẫn và để họ tự gõ/sửa, vì họ phải hiểu code để trả lời khi demo.
6. **Chú ý giới hạn báo cáo** (< 10 trang) và tiêu chí chấm (thiết kế, validation, test, báo cáo, demo). Ưu tiên bản đơn giản, chạy mượt, có test hơn bản nhiều tính năng nhưng hay lỗi.
7. Trước khi nhờ thay đổi lớn, hãy hỏi người dùng đang ở nhánh nào và đã `pytest` xanh chưa.
