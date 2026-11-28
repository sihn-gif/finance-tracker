# Báo cáo Đồ án Môn Software Engineering (MAMA22IU21)

**Đề tài:** Personal Finance Tracker (Mini-project 1.1)  
**Nhóm 3:** Nguyễn Trung Sinh (`MAMAIU22124`) · Huỳnh Hồng Nhung (`MAMAIU22139`) · Trần Tố Uyên (`MAMAIU22146`)  
**Giảng viên hướng dẫn:** Assoc. Prof. Dr. Tran Manh Ha  
**Ngày hoàn thành:** `[CẦN BỔ SUNG: ngày nộp]` · **Link demo:** `[CẦN BỔ SUNG: URL PythonAnywhere/Render]`

---

## 1. Giới thiệu

Personal Finance Tracker là ứng dụng web giúp cá nhân ghi chép thu/chi hằng ngày, phân loại giao dịch theo danh mục, đặt hạn mức ngân sách theo tháng, cảnh báo khi chi tiêu sắp chạm hoặc vượt ngưỡng, trực quan hóa chi tiêu qua biểu đồ và xem báo cáo tháng.

**Phạm vi:** Ứng dụng chạy cho một người dùng cá nhân trên trình duyệt (máy tính và điện thoại), lưu dữ liệu bằng SQLite. Ngoài phạm vi: đăng nhập nhiều tài khoản, đa tiền tệ, đồng bộ ngân hàng.

---

## 2. Yêu cầu và User Stories

| Mã | Vai trò & Nhu cầu | Tiêu chí chấp nhận chính |
|---|---|---|
| US1 | Thêm giao dịch thu/chi | Số tiền nguyên > 0, ngày `YYYY-MM-DD`, danh mục tồn tại; lưu xong hiện ở danh sách tháng |
| US2 | Xem giao dịch theo tháng | Chọn tháng `YYYY-MM`, giao dịch mới nhất lên đầu; tháng trống có thông báo |
| US3 | Xóa giao dịch | Xóa theo ID, tổng thu/chi/còn lại cập nhật ngay |
| US4 | Sửa giao dịch | Mở form có sẵn dữ liệu cũ, áp dụng cùng quy tắc kiểm tra như khi thêm |
| US5 | Đặt ngân sách tháng | Chỉ đặt cho danh mục chi, hạn mức > 0, không trùng `(danh mục, tháng)` |
| US6 | Cảnh báo ngân sách | `< 80%` bình thường (`ok`), `≥ 80%` sắp hết (`warning`), `≥ 100%` đã vượt (`exceeded`) |
| US7 | Biểu đồ chi tiêu | Biểu đồ tròn (doughnut) theo danh mục trong tháng đang chọn |
| US8 | Báo cáo tháng | Tổng thu/chi/còn lại, bảng theo danh mục, so sánh với tháng trước |
| US9 | Xuất CSV | Tải file `.csv` UTF-8 có BOM gồm ngày, loại, danh mục, ghi chú, số tiền |
| US10 | Quản lý danh mục | Thêm danh mục (tên không trùng); chỉ xóa được khi chưa có giao dịch/ngân sách |

---

## 3. Thiết kế hệ thống

### 3.1. Kiến trúc 3 lớp

```mermaid
flowchart LR
    U[Trình duyệt / Jinja2 HTML + Chart.js] -->|HTTP GET/POST| R[routes.py - Tầng điều hướng mỏng]
    R -->|Gọi hàm & bắt ValueError| S[services.py - Logic nghiệp vụ & Validation]
    S -->|ORM SQLAlchemy| M[models.py - SQLite Database]
```

Logic nghiệp vụ và kiểm tra dữ liệu tập trung toàn bộ trong `app/services.py`, giúp viết unit test độc lập không cần mở trình duyệt.

### 3.2. Mô hình dữ liệu (ERD)

```mermaid
erDiagram
    CATEGORY ||--o{ TRANSACTION : "chứa"
    CATEGORY ||--o{ BUDGET : "áp dụng"
    CATEGORY {
        int id PK
        string name UK "tối đa 50 ký tự"
        string type "income | expense"
    }
    TRANSACTION {
        int id PK
        int amount "VND nguyên, > 0"
        date date "YYYY-MM-DD"
        string note "tối đa 200 ký tự"
        int category_id FK
    }
    BUDGET {
        int id PK
        int category_id FK
        string month "YYYY-MM"
        int limit_amount "VND nguyên, > 0"
    }
```

*Ràng buộc toàn vẹn:* Tiền lưu dạng số nguyên VND để tránh sai số làm tròn của `float`. Bảng `Budget` có `UniqueConstraint(category_id, month)`.

### 3.3. Sơ đồ lớp (Class Diagram)

```mermaid
classDiagram
    class Category {
        +int id
        +str name
        +str type
    }
    class Transaction {
        +int id
        +int amount
        +date date
        +str note
        +int category_id
    }
    class Budget {
        +int id
        +int category_id
        +str month
        +int limit_amount
    }
    Category "1" --> "0..*" Transaction : category
    Category "1" --> "0..*" Budget : category
```

### 3.4. Sơ đồ Use Case

```mermaid
flowchart LR
    User([Người dùng]) --> UC1(Thêm / Sửa / Xóa / Xem giao dịch)
    User --> UC2(Đặt ngân sách & xem cảnh báo)
    User --> UC3(Xem biểu đồ chi tiêu)
    User --> UC4(Xem báo cáo tháng)
    User --> UC5(Xuất file CSV)
    User --> UC6(Quản lý danh mục)
```

`[CẦN BỔ SUNG: Ảnh sơ đồ Use Case và Class Diagram vẽ chi tiết bằng draw.io do Uyên thực hiện nếu muốn thay sơ đồ Mermaid]`

---

## 4. Cài đặt

- **Công nghệ:** Python 3.14, Flask 3.1, Flask-SQLAlchemy 3.1, SQLite, Jinja2, Chart.js 4.4 (CDN), pytest 9.2.
- **Quy tắc nghiệp vụ chính:**
  - `parse_amount`, `parse_date`, `month_bounds` kiểm tra chặt dữ liệu đầu vào; lỗi ném `ValueError` tiếng Việt để route `flash`.
  - Lọc giao dịch theo tháng bằng nửa khoảng `[ngày 1, ngày 1 tháng sau)`, xử lý riêng tháng 12 sang tháng 1 năm sau.
  - Ghi chú quá 200 ký tự được cắt gọn còn 200 ký tự ở tầng service.
  - Xuất CSV dùng module `csv` chuẩn với tiền tố BOM `\ufeff` để Microsoft Excel hiển thị đúng tiếng Việt.
  - Không cho xóa danh mục nếu đã phát sinh giao dịch hoặc ngân sách liên kết.
- **Cấu hình bảo mật khi deploy:** `SECRET_KEY` đọc từ biến môi trường, `debug` tắt mặc định trong `run.py`, chạy qua `wsgi.py` trên PythonAnywhere.

`[CẦN BỔ SUNG: Ảnh chụp màn hình Dashboard (chế độ sáng/tối hoặc mobile)]`  
`[CẦN BỔ SUNG: Ảnh chụp màn hình Trang Sửa giao dịch & Quản lý danh mục]`  
`[CẦN BỔ SUNG: Ảnh chụp màn hình Trang Báo cáo tháng]`

---

## 5. Kiểm thử và Đánh giá khả năng sử dụng (Usability)

- **Kiểm thử tự động:** Chạy `pytest -v` trên SQLite trong bộ nhớ (`sqlite://`) qua `tests/test_services.py`.
- **Kết quả:** **52/52 test cases đạt (PASSED)**, không có test bỏ qua (`[CẦN BỔ SUNG: cập nhật tổng số test nếu thêm test cho /report sau khi merge]`).

| Nhóm kiểm thử | Số test | Nội dung chính |
|---|---|---|
| Validation đầu vào | 10 | Số tiền ≤ 0 / chữ / rỗng, ngày sai định dạng, danh mục không tồn tại |
| Tổng hợp & ranh giới tháng | 4 | Tháng trống = 0, ngày đầu/cuối tháng, chuyển năm tháng 12 → 1, sắp xếp chi tiêu |
| Ngân sách & cảnh báo | 11 | Ngưỡng 80%/100%, trùng danh mục-tháng, chặn danh mục thu, hạn mức ≤ 0 |
| CRUD giao dịch & route | 14 | Thêm/xóa/sửa, chuyển giao dịch sang tháng khác, cắt ghi chú > 200 ký tự, HTTP 200/302 |
| Xuất CSV | 3 | File có BOM UTF-8, escape dấu phẩy/nháy kép, tháng trống, route tải file |
| Quản lý danh mục & cấu hình | 10 | Thêm không trùng (không phân biệt hoa/thường), chặn xóa khi có giao dịch/ngân sách, `SECRET_KEY` |

- **Kiểm thử khả năng sử dụng (Usability testing):**  
  `[CẦN BỔ SUNG: Kết quả thử nghiệm 2–3 người dùng ngoài nhóm do Nhung thực hiện: tỷ lệ hoàn thành tác vụ, thời gian thao tác, điểm gây bối rối và cải thiện giao diện đã làm]`

---

## 6. Phân công công việc và Bài học kinh nghiệm

| Thành viên | Nhiệm vụ chính |
|---|---|
| Nguyễn Trung Sinh | Thiết kế kiến trúc/DB, bộ lõi dịch vụ & test ban đầu, quản lý danh mục, sửa giao dịch, xuất CSV, deploy, review & merge PR |
| Huỳnh Hồng Nhung | Trang báo cáo tháng `/report` (so sánh tháng trước, biểu đồ 6 tháng), tối ưu giao diện mobile, usability testing |
| Trần Tố Uyên | Mở rộng bảng test case, sơ đồ Use Case/Class, khung và biên tập báo cáo, kiểm thử chức năng |

**Bài học:** Tách riêng `services.py` khỏi `routes.py` giúp kiểm thử nhanh bằng `pytest` và phát hiện sớm lỗi thực tế (ví dụ hàm `LOWER()` của SQLite không hỗ trợ chữ tiếng Việt có dấu nên đã chuyển sang so sánh trong Python). Làm việc theo nhánh `feature/*` và Pull Request giúp nhóm tránh ghi đè code của nhau.

---

## 7. Kết luận

Nhóm đã hoàn thành ứng dụng Personal Finance Tracker đáp ứng đầy đủ các tính năng cốt lõi (CRUD giao dịch, ngân sách và cảnh báo, biểu đồ trực quan, báo cáo tháng, xuất CSV, quản lý danh mục) với kiến trúc 3 lớp rõ ràng và bộ test tự động đạt 100%. Hướng phát triển tiếp theo (nếu mở rộng): hỗ trợ nhiều người dùng với đăng nhập và sao lưu dữ liệu định kỳ.
