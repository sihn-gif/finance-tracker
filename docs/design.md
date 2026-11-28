# Thiết kế hệ thống

## 1. Mô hình dữ liệu (ERD)

```mermaid
erDiagram
    CATEGORY ||--o{ TRANSACTION : "có"
    CATEGORY ||--o{ BUDGET : "có"
    CATEGORY {
        int id PK
        string name UK
        string type "income | expense"
    }
    TRANSACTION {
        int id PK
        int amount "VND, > 0"
        date date
        string note "<= 200 ký tự"
        int category_id FK
    }
    BUDGET {
        int id PK
        int category_id FK
        string month "YYYY-MM"
        int limit_amount "VND, > 0"
    }
```

Ràng buộc: `BUDGET` có UNIQUE (category_id, month). Tiền lưu số nguyên VND để tránh lỗi làm tròn.

## 2. Kiến trúc 3 lớp
Trình duyệt → **routes.py** (nhận form, hiển thị) → **services.py** (kiểm tra dữ liệu, tính toán) → **models.py** (SQLite). Logic nằm ở services nên test được mà không cần mở trình duyệt.

## 3. Các route
| Phương thức | Đường dẫn | Chức năng | Trạng thái |
|---|---|---|---|
| GET | `/?month=YYYY-MM` | Dashboard | Xong |
| POST | `/transactions` | Thêm giao dịch | Xong |
| POST | `/transactions/<id>/delete` | Xóa giao dịch | Xong |
| POST | `/budgets` | Đặt ngân sách | Xong |
| GET/POST | `/transactions/<id>/edit` | Sửa giao dịch | Xong (chờ merge) |
| GET | `/report?month=YYYY-MM` | Báo cáo tháng | Nhánh `feature/report-page` (chờ merge) |
| GET | `/export?month=YYYY-MM` | Xuất CSV | Xong (chờ merge) |
| GET/POST | `/categories` | Xem và thêm danh mục | Xong (chờ merge) |
| POST | `/categories/<id>/delete` | Xóa danh mục chưa dùng | Xong (chờ merge) |

## 4. Quy tắc nghiệp vụ
- Số tiền: số nguyên > 0. Ngày: `YYYY-MM-DD`. Danh mục phải tồn tại.
- Ngân sách chỉ cho danh mục chi; không trùng (danh mục, tháng).
- Mức cảnh báo: dưới 80% `ok`, từ 80% `warning`, từ 100% `exceeded`.
- Lọc tháng theo khoảng [ngày 1, ngày 1 tháng sau); tháng 12 sang tháng 1 năm sau.

## 5. Use case
Một tác nhân: Người dùng. Các use case: Thêm / Xem / Sửa / Xóa giao dịch, Đặt ngân sách, Xem cảnh báo, Xem biểu đồ, Xem báo cáo tháng, Xuất CSV.
(Uyên vẽ sơ đồ use case và class diagram bằng draw.io dựa trên mục này.)
