# User stories và tiêu chí chấp nhận

Người dùng: một cá nhân muốn theo dõi thu chi hằng tháng.

| ID | Là một người dùng, tôi muốn... | Tiêu chí chấp nhận | Trạng thái |
|---|---|---|---|
| US1 | Thêm một giao dịch thu hoặc chi | Nhập số tiền, ngày, danh mục, ghi chú; số tiền > 0, ngày hợp lệ; giao dịch hiện trong danh sách tháng đó | Xong |
| US2 | Xem các giao dịch theo tháng | Chọn tháng, thấy giao dịch mới nhất trước; tháng trống có thông báo | Xong |
| US3 | Xóa một giao dịch | Bấm Xóa, giao dịch biến mất, tổng cập nhật | Xong |
| US4 | Sửa một giao dịch nhập sai | Mở form sửa với dữ liệu cũ, lưu xong danh sách và tổng cập nhật, áp dụng cùng quy tắc kiểm tra như khi thêm | Xong (trên nhánh feature, chờ merge PR) |
| US5 | Đặt ngân sách tháng cho từng danh mục chi | Mỗi danh mục chỉ có 1 ngân sách/tháng; hạn mức > 0; không đặt cho danh mục thu | Xong |
| US6 | Được cảnh báo khi gần vượt ngân sách | Từ 80% hiện "sắp hết", từ 100% hiện "đã vượt", thanh tiến độ đổi màu | Xong |
| US7 | Xem biểu đồ chi tiêu theo danh mục | Biểu đồ tròn theo tháng đang chọn; tháng không có chi thì hiện thông báo | Xong |
| US8 | Xem báo cáo tháng | Tổng thu, chi, còn lại; bảng theo danh mục; so với tháng trước | Nhung làm trên `feature/report-page` (chờ review & merge) |
| US9 | Xuất giao dịch ra CSV | Tải file .csv của tháng đang chọn gồm ngày, danh mục, ghi chú, số tiền | Xong (trên nhánh feature, chờ merge PR) |

## Ngoài phạm vi (không làm)
Đăng nhập nhiều người dùng, nhiều loại tiền tệ, đồng bộ ngân hàng, ứng dụng di động riêng.
