# Bộ câu hỏi & trả lời bảo vệ đồ án (Team Presentation Q&A)

## 1. Phân chia vai trò nhóm (3 thành viên)
- **Thành viên 1 (Backend & Database):** Thiết kế `User`, `Category`, `Transaction` (`database_models.py`), logic nghiệp vụ (`finance_service.py`), bảo mật session & cô lập dữ liệu giữa các tài khoản.
- **Thành viên 2 (Frontend & UX/UI):** Thiết kế bố cục 4 cột Windows 11 (`dashboard_theme.css`), lịch tương tác, biểu đồ Chart.js, form nhập thông minh & giữ trạng thái tab.
- **Thành viên 3 (Export, Admin & QA):** Xây dựng `excel_exporter.py` (xuất `.xlsx` 3 chế độ không cần thư viện ngoài), trang `/admin` + `manage_users.py`, và bộ test `pytest` (28 test cases).

## 2. Câu hỏi trọng tâm thường gặp
- **Làm sao đảm bảo user A không xoá/sửa nhầm dữ liệu của user B?**
  Mọi truy vấn đều lọc kèm `user_id == g.user.id` (kể cả xoá hàng loạt `bulk_delete_transactions`), có test tự động `test_bulk_delete_only_own_transactions` kiểm chứng.
- **Tại sao chọn xuất `.xlsx` trực tiếp bằng XML + `zipfile` thay vì CSV?**
  CSV mở bằng Excel dễ lỗi font tiếng Việt và không hỗ trợ gộp ô, tô màu xen kẽ hay nhiều sheet. Xuất `.xlsx` chuẩn OOXML giúp giữ nguyên format đẹp cho cả 3 chế độ (`Tháng`, `Từ – Đến`, `Năm`).
- **Làm sao để khi lưu Thu Nhập không bị nhảy về Chi Tiêu?**
  Server lưu `active_kind` và `active_cat_id` vào Flask `session`, redirect kèm `?kind=income` và template render sẵn đúng tab ngay từ đầu.
