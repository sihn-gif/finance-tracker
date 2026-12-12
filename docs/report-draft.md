# Báo cáo Đồ án Môn Software Engineering (MAMA22IU21)

**Đề tài:** Personal Finance Tracker (Mini-project 1.1)  
**Nhóm 3:** Nguyễn Trung Sinh (`MAMAIU22124`) · Huỳnh Hồng Nhung (`MAMAIU22139`) · Trần Tố Uyên (`MAMAIU22146`)  
**Giảng viên hướng dẫn:** Assoc. Prof. Dr. Tran Manh Ha  
**Ngày hoàn thành:** `[CẦN BỔ SUNG: ngày nộp]` · **Link demo:** https://sinhpy.pythonanywhere.com/

---

## 1. Giới thiệu

Personal Finance Tracker là ứng dụng web quản lý tài chính cá nhân giúp người dùng tạo tài khoản riêng tư (không cần email), ghi chép nhanh các khoản thu nhập, chi tiêu và tiền tiết kiệm (**Quỹ Heo Bích**), đặt hạn mức ngân sách theo tháng kèm cảnh báo tự động, đồng thời trực quan hóa dòng tiền dưới nhiều dạng biểu đồ theo Ngày, Tuần, Tháng và Năm.

---

## 2. Yêu cầu và User Stories

| Mã | Nhu cầu người dùng | Tiêu chí chấp nhận chính |
|---|---|---|
| US1 | Đăng ký / đăng nhập tài khoản riêng | Chỉ cần username + mật khẩu (băm an toàn); dữ liệu tách biệt hoàn toàn theo `user_id` |
| US2 | Nhập nhanh thu nhập & chi tiêu | Mặc định `0 vnđ`, chọn nhanh mệnh giá `1k`–`500k`, ô danh mục icon, cuộn chuột chọn `Ng·Th·Năm` |
| US3 | Xem, sửa, xóa giao dịch | Tách rõ cột Khoản thu và Khoản chi theo tháng; sửa/xóa cập nhật ngay tổng thu, chi, số dư |
| US4 | Đặt ngân sách & nhận cảnh báo | Chỉ đặt cho danh mục chi, hạn mức > 0; cảnh báo `< 80%` (`ok`), `≥ 80%` (`warning`), `≥ 100%` (`exceeded`) |
| US5 | Tích luỹ Quỹ Heo Bích | Nạp/xóa khoản tiết kiệm riêng ngay trên cột menu trái, cộng dồn tổng quỹ tích luỹ |
| US6 | Phân tích đa biểu đồ & đa kỳ | 4 kỳ (`Ngày`, `Tuần`, `Tháng`, `Năm`) × 5 chế độ biểu đồ (`Vòng`, `Tròn`, `Cột`, `Cực`, `Thu/Chi`) |
| US7 | Báo cáo tháng chuyên sâu | Trang `/report` đối chiếu thu/chi với tháng trước và biểu đồ cột xu hướng 6 tháng |
| US8 | Xuất CSV & Quản lý danh mục | Tải `.csv` UTF-8 BOM cho Excel; thêm/xóa danh mục riêng, bảo vệ 10 danh mục mặc định hệ thống |

---

## 3. Thiết kế hệ thống

### 3.1. Kiến trúc 3 lớp

```mermaid
flowchart LR
    U["Trình duyệt (Jinja2 + Chart.js)"] -->|HTTP GET/POST| R["routes.py (Điều hướng & Session Auth)"]
    R -->|Gọi hàm theo user_id| S["services.py (Nghiệp vụ & Validation)"]
    S -->|ORM SQLAlchemy| M["models.py (SQLite Database)"]
```

Toàn bộ logic nghiệp vụ và kiểm tra dữ liệu tập trung trong `app/services.py`, cho phép kiểm thử độc lập bằng `pytest` mà không phụ thuộc giao diện.

### 3.2. Mô hình dữ liệu (ERD)

```mermaid
erDiagram
    USER ||--o{ CATEGORY : "tự tạo"
    USER ||--o{ TRANSACTION : "sở hữu"
    USER ||--o{ BUDGET : "đặt"
    USER ||--o{ PIGGY_SAVING : "tích luỹ"
    CATEGORY ||--o{ TRANSACTION : "phân loại"
    CATEGORY ||--o{ BUDGET : "áp dụng"

    USER {
        int id PK
        string username UK
        string password_hash
    }
    CATEGORY {
        int id PK
        string name
        string type "income | expense"
        int user_id FK "NULL = mặc định"
    }
    TRANSACTION {
        int id PK
        int amount "VND nguyên > 0"
        date date
        string note "<= 200 ký tự"
        int category_id FK
        int user_id FK
    }
    BUDGET {
        int id PK
        int category_id FK
        string month "YYYY-MM"
        int limit_amount "VND nguyên > 0"
        int user_id FK
    }
    PIGGY_SAVING {
        int id PK
        int amount "VND nguyên > 0"
        date date
        string note "<= 120 ký tự"
        int user_id FK
    }
```

### 3.3. Sơ đồ lớp (Class Diagram) & Use Case

```mermaid
classDiagram
    class User { +int id; +str username; +str password_hash }
    class Category { +int id; +str name; +str type; +int user_id }
    class Transaction { +int id; +int amount; +date date; +str note; +int category_id; +int user_id }
    class Budget { +int id; +int category_id; +str month; +int limit_amount; +int user_id }
    class PiggySaving { +int id; +int amount; +date date; +str note; +int user_id }
    User "1" --> "0..*" Transaction
    User "1" --> "0..*" Budget
    User "1" --> "0..*" PiggySaving
    Category "1" --> "0..*" Transaction
    Category "1" --> "0..*" Budget
```

---

## 4. Cài đặt & Giao diện

- **Công nghệ:** Python 3.11+, Flask, Flask-SQLAlchemy, SQLite, Jinja2 (`base.html`), Chart.js 4.4, pytest.
- **Giao diện 4 cột phong cách Apple / Claude AI:** Tông màu ấm dịu mắt, hỗ trợ gạt Sáng/Tối tức thì lưu qua `localStorage`, tách bạch 4 cột trên màn hình máy tính (Menu & Quỹ Heo Bích · Thu nhập · Chi tiêu & Ngân sách · Biểu đồ đa chế độ) và tự động thu gọn responsive trên điện thoại.
- **Quy tắc dữ liệu chặt chẽ:** Tiền lưu số nguyên VND (`parse_amount` nhận cả `"1.000.000"`), mật khẩu băm qua `werkzeug.security`, lọc kỳ bằng nửa khoảng `[start, end)`, xuất CSV kèm BOM `\ufeff`.

`[CẦN BỔ SUNG: Ảnh chụp màn hình Màn hình Đăng nhập & Dashboard 4 cột (Sáng / Tối)]`  
`[CẦN BỔ SUNG: Ảnh chụp màn hình Trang Báo cáo tháng /report & Quản lý danh mục]`

---

## 5. Kiểm thử và Đánh giá khả năng sử dụng (Usability)

- **Kiểm thử tự động (`pytest -v`):** Đạt **68/68 test cases (100% PASSED)** trên SQLite in-memory.

| Nhóm kiểm thử | Số test | Nội dung kiểm tra |
|---|---|---|
| Validation & Định dạng VND | 13 | Số tiền ≤ 0 / chữ / boolean / số lẻ, chuỗi tách dấu chấm `"1.000.000"`, ngày sai, danh mục sai |
| Xác thực & Cô lập tài khoản | 8 | Redirect `/login`, đăng ký/đăng nhập, băm mật khẩu, chặn user B đọc/sửa/xóa dữ liệu của user A |
| Đa kỳ & Báo cáo 6 tháng | 8 | Tổng hợp `Ngày · Tuần · Tháng · Năm`, ranh giới tháng 12 → tháng 1, đối chiếu 6 tháng `/report` |
| CRUD Giao dịch, CSV & Danh mục | 26 | Thêm/sửa/xóa, cắt ghi chú > 200 ký tự, CSV UTF-8 BOM, bảo vệ danh mục mặc định & danh mục đang dùng |
| Ngân sách & Quỹ Heo Bích | 13 | Cảnh báo 80%/100%, chặn trùng ngân sách, nạp/xóa & cô lập Quỹ Heo Bích theo tài khoản |

- **Kiểm thử khả năng sử dụng (Usability testing):**  
  `[CẦN BỔ SUNG: Kết quả thử nghiệm 2–3 người dùng ngoài nhóm do Nhung thực hiện]`

---

## 6. Phân công công việc & Kết luận

| Thành viên | Nhiệm vụ chính |
|---|---|
| Nguyễn Trung Sinh | Kiến trúc 3 lớp, DB & Auth đa tài khoản, Quỹ Heo Bích, deploy PythonAnywhere, review & merge PR |
| Huỳnh Hồng Nhung | Giao diện 4 cột Apple/Claude AI, trang báo cáo `/report`, tối ưu thao tác nhập nhanh & usability testing |
| Trần Tố Uyên | Bộ 68 unit/route tests, bảng test case, tính năng sửa giao dịch & xuất CSV, biên tập báo cáo |

**Kết luận:** Ứng dụng Personal Finance Tracker hoàn thành toàn bộ yêu cầu cốt lõi lẫn mở rộng (đa tài khoản riêng tư, Quỹ Heo Bích, giao diện 4 cột tối ưu thao tác, đa biểu đồ theo 4 kỳ thời gian) với kiến trúc sạch, dễ bảo trì và 68/68 kiểm thử tự động đạt tuyệt đối.
