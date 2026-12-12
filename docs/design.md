# Thiết kế hệ thống

## 1. Mô hình dữ liệu (ERD)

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
        string username UK "3-40 ký tự"
        string password_hash "Werkzeug hash"
    }
    CATEGORY {
        int id PK
        string name "<= 50 ký tự"
        string type "income | expense"
        int user_id FK "NULL = mặc định hệ thống"
    }
    TRANSACTION {
        int id PK
        int amount "VND nguyên, > 0"
        date date "YYYY-MM-DD"
        string note "<= 200 ký tự"
        int category_id FK
        int user_id FK
    }
    BUDGET {
        int id PK
        int category_id FK
        string month "YYYY-MM"
        int limit_amount "VND nguyên, > 0"
        int user_id FK
    }
    PIGGY_SAVING {
        int id PK
        int amount "VND nguyên, > 0"
        date date "YYYY-MM-DD"
        string note "<= 120 ký tự"
        int user_id FK
    }
```

Ràng buộc toàn vẹn:
- Tiền tệ lưu dạng **số nguyên VND** để tránh sai số làm tròn.
- `CATEGORY` có `UNIQUE(user_id, name)`; `BUDGET` có `UNIQUE(user_id, category_id, month)`.
- Khi nâng cấp từ DB SQLite cũ, `app/__init__.py` tự động chuyển đổi bảng mà không mất dữ liệu.

## 2. Kiến trúc 3 lớp
Trình duyệt (Jinja2 kế thừa `base.html` + Chart.js) → **`routes.py`** (kiểm tra phiên đăng nhập, nhận form, trả HTML/CSV) → **`services.py`** (xác thực, kiểm tra dữ liệu, thống kê đa kỳ) → **`models.py`** (SQLite).

## 3. Các route chính

| Phương thức | Đường dẫn | Chức năng | Trạng thái |
|---|---|---|---|
| GET / POST | `/login`, `/register` | Đăng nhập & Tạo tài khoản (không cần email) | Xong |
| GET / POST | `/logout` | Đăng xuất khỏi phiên làm việc | Xong |
| GET | `/?month=YYYY-MM` | Dashboard 4 cột (Heo Bích, Thu, Chi, Đa biểu đồ) | Xong |
| POST | `/transactions` | Thêm giao dịch thu/chi | Xong |
| GET / POST | `/transactions/<id>/edit` | Sửa giao dịch | Xong |
| POST | `/transactions/<id>/delete` | Xóa giao dịch | Xong |
| POST | `/budgets` | Đặt ngân sách tháng cho danh mục chi | Xong |
| POST | `/piggy` | Nạp tiền tiết kiệm vào Quỹ Heo Bích | Xong |
| POST | `/piggy/<id>/delete` | Xóa khoản nạp Quỹ Heo Bích | Xong |
| GET | `/report?month=YYYY-MM` | Báo cáo tháng & xu hướng 6 tháng | Xong |
| GET | `/export?month=YYYY-MM` | Xuất CSV (UTF-8 BOM) | Xong |
| GET / POST | `/categories` | Xem & thêm danh mục riêng | Xong |
| POST | `/categories/<id>/delete` | Xóa danh mục tự tạo chưa sử dụng | Xong |

## 4. Quy tắc nghiệp vụ
- **Cô lập tài khoản:** Mọi truy vấn và thao tác sửa/xóa đều kiểm tra `user_id` của người đang đăng nhập.
- **Số tiền:** Số nguyên > 0 (hỗ trợ nhập chuỗi tách dấu chấm như `"1.000.000"`).
- **Ngân sách:** Chỉ cho danh mục `expense`; cảnh báo `< 80%` (`ok`), `≥ 80%` (`warning`), `≥ 100%` (`exceeded`).
- **Thống kê đa kỳ:** Nửa khoảng `[start, end)` cho cả 4 kỳ `day`, `week`, `month`, `year`.
