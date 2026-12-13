# Kiến trúc hệ thống Bản Beta (`system_architecture.md`)

## 1. Sơ đồ dữ liệu (ERD)

```mermaid
erDiagram
    USER ||--o{ CATEGORY : "tự thêm mục riêng"
    USER ||--o{ TRANSACTION : "sở hữu"
    CATEGORY ||--o{ TRANSACTION : "phân loại"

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
        int amount "VNĐ nguyên > 0"
        date date "YYYY-MM-DD"
        string note "<= 200 ký tự"
        int category_id FK
        int user_id FK
    }
```

## 2. Luồng hoạt động 3 lớp
1. **Giao diện (`app/templates/` + `app/static/`):** Hiển thị bố cục 3 cột, biểu đồ cột theo ngày (Chart.js), gợi ý mệnh giá thông minh khi gõ số, tạo nhanh mục mới qua AJAX và chọn Ngày/Tháng/Năm tiếng Việt.
2. **Điều hướng (`app/web_routes.py`):** Kiểm tra phiên đăng nhập (`session["user_id"]`), hỗ trợ đăng xuất / chuyển đổi tài khoản, nhận dữ liệu giao dịch và xuất báo cáo CSV.
3. **Nghiệp vụ (`app/finance_service.py`):** Kiểm tra chặt đầu vào, cô lập dữ liệu theo `user_id`, tổng hợp thu/chi theo từng ngày trong tháng và xuất bảng CSV chuẩn Excel.
