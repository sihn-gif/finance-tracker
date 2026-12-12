# User stories và tiêu chí chấp nhận

Người dùng: cá nhân muốn theo dõi thu chi, ngân sách và quỹ tiết kiệm với tài khoản riêng tư.

| ID | Là một người dùng, tôi muốn... | Tiêu chí chấp nhận | Trạng thái |
|---|---|---|---|
| US1 | Tạo tài khoản & đăng nhập nhanh không cần email | Đăng ký bằng username + mật khẩu (băm an toàn); dữ liệu tách biệt hoàn toàn giữa các tài khoản | Xong |
| US2 | Thêm nhanh giao dịch thu hoặc chi | Mặc định `0 vnđ`, chọn nhanh mệnh giá `1k`–`500k`, chọn danh mục icon, cuộn/click chọn ngày `Ng·Th·Năm` | Xong |
| US3 | Xem danh sách giao dịch theo tháng | Tách rõ cột Khoản thu và Khoản chi của tháng đang chọn, mới nhất lên đầu | Xong |
| US4 | Sửa hoặc xóa giao dịch nhập sai | Cập nhật đúng quy tắc kiểm tra hoặc xóa khỏi tháng, tổng thu/chi/số dư cập nhật ngay | Xong |
| US5 | Đặt ngân sách tháng cho danh mục chi | Mỗi danh mục chi tối đa 1 ngân sách/tháng trên mỗi tài khoản; hạn mức > 0 | Xong |
| US6 | Nhận cảnh báo tiến độ ngân sách | `< 80%` bình thường, `≥ 80%` cảnh báo vàng, `≥ 100%` vượt mức đỏ | Xong |
| US7 | Tích luỹ tiết kiệm vào Quỹ Heo Bích | Nạp/xóa khoản tiết kiệm riêng ngay ở cột trái, cộng dồn tổng quỹ và đối chiếu trên biểu đồ | Xong |
| US8 | Xem đa dạng biểu đồ theo nhiều kỳ | Chuyển đổi tức thì 4 kỳ (`Ngày`, `Tuần`, `Tháng`, `Năm`) × 5 chế độ (`Vòng`, `Tròn`, `Cột`, `Cực`, `Thu/Chi`) | Xong |
| US9 | Xem báo cáo tháng chuyên sâu | Đối chiếu tổng thu/chi/còn lại với tháng trước và biểu đồ cột xu hướng 6 tháng (`/report`) | Xong |
| US10 | Xuất giao dịch ra CSV & quản lý danh mục | Xuất `.csv` UTF-8 BOM mở chuẩn trên Excel; thêm/xóa danh mục riêng, bảo vệ danh mục mặc định | Xong |
| US11 | Chuyển đổi giao diện Sáng / Tối tức thì | Gạt công tắc Sáng/Tối bên trái menu, lưu `localStorage` đồng bộ mọi trang | Xong |

## Ngoài phạm vi
Đa tiền tệ quốc tế, đồng bộ tự động tài khoản ngân hàng, ứng dụng mobile native riêng.
