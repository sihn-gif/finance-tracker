# Bảng test case

Cột "Kết quả thực tế" lấy trực tiếp từ `pytest -v` (**68/68 test cases đạt 100%** trên SQLite in-memory `sqlite://`). Ghi chú giao dịch quá 200 ký tự được cắt gọn còn 200 ký tự ở tầng `services.py`.

| Mã | Chức năng | Mô tả | Đầu vào | Kết quả mong đợi | Thực tế | Đạt? |
|---|---|---|---|---|---|---|
| TC01 | Thêm giao dịch | Số tiền không hợp lệ | `0`, `-5`, `"abc"`, `None`, `""`, `True`, `"12.5"` | Báo lỗi `ValueError`, không lưu | Báo lỗi (7/7 case) | Đạt |
| TC02 | Định dạng tiền | Chuỗi VND có dấu chấm phân cách nghìn | `"1.000.000"`, `"50.000"`, `"2.350.000"` | Đọc đúng thành số nguyên `1000000`, `50000`, `2350000` | Đúng | Đạt |
| TC03 | Thêm giao dịch | Ngày không hợp lệ | `"2026-13-01"`, `"01/11/2026"`, `""`, `None` | Báo lỗi định dạng `YYYY-MM-DD` | Báo lỗi (4/4 case) | Đạt |
| TC04 | Thêm giao dịch | Danh mục không tồn tại | `category_id = 9999` | Báo lỗi | Báo lỗi | Đạt |
| TC05 | Báo cáo | Tháng trống | `"2026-11"` chưa có dữ liệu | Thu `0`, chi `0`, còn lại `0` | Đúng | Đạt |
| TC06 | Báo cáo | Ranh giới đầu/cuối tháng & tháng 12 | `30/11`, `01/12`, `31/10`, `31/12` → `01/01` | Chỉ tính giao dịch thuộc đúng nửa khoảng `[đầu tháng, đầu tháng sau)` | Đúng | Đạt |
| TC07 | Đa kỳ thống kê | Tổng hợp Ngày / Tuần / Tháng / Năm | Các giao dịch ngày 18/11, tuần 16/11, tháng 11, tháng 05 | `multi_period_dashboard_data` tách đúng tổng & danh mục cho 4 kỳ | Đúng | Đạt |
| TC08 | Ngân sách | Các ngưỡng cảnh báo | `0%`, `79%`, `80%`, `99%`, `100%`, `150%` | `ok`, `ok`, `warning`, `warning`, `exceeded`, `exceeded` | Đúng (6/6 case) | Đạt |
| TC09 | Ngân sách | Trùng danh mục+tháng, đặt cho mục Thu, hạn mức ≤ 0 | Đặt trùng, đặt cho `"Lương"`, `limit <= 0` | Báo lỗi tương ứng | Báo lỗi | Đạt |
| TC10 | Xác thực Web | Truy cập `/` khi chưa đăng nhập | `GET /` không có session | Redirect `302` về `/login` | Đúng | Đạt |
| TC11 | Đăng ký & Đăng nhập | Kiểm tra tên đăng nhập & mật khẩu | Username `< 3` ký tự, có dấu cách, trùng tên, mật khẩu `< 4` ký tự, sai xác nhận | Từ chối dữ liệu sai; băm mật khẩu & đăng nhập không phân biệt hoa/thường | Đúng | Đạt |
| TC12 | Cô lập đa tài khoản | Hai tài khoản `alice` và `bob` độc lập | `alice` tạo giao dịch, ngân sách, danh mục riêng | `bob` thấy tổng = 0, không thấy danh mục riêng và không thể sửa/xóa dữ liệu của `alice` | Đúng | Đạt |
| TC13 | Sửa & Xóa giao dịch | Cập nhật số tiền, đổi ngày sang tháng khác, xóa 2 lần | `update_transaction`, `delete_transaction`, route `/edit` | Cập nhật đúng tổng cả 2 tháng; xóa lần 2 báo lỗi | Đúng | Đạt |
| TC14 | Xuất CSV | Tiếng Việt có dấu, dấu phẩy & nháy kép, tháng trống | Ghi chú `Cơm tấm, "đặc biệt"` | File có UTF-8 BOM (`\ufeff`), đủ 5 cột, escape chuẩn cho Excel | Đúng | Đạt |
| TC15 | Quản lý danh mục | Thêm mới, xóa danh mục rỗng vs đang dùng / mặc định | Xóa danh mục có giao dịch/ngân sách hoặc danh mục mặc định hệ thống | Rỗng xóa được; đang dùng hoặc danh mục mặc định bị chặn xóa | Đúng | Đạt |
| TC16 | Báo cáo 6 tháng | Đối chiếu qua ranh giới năm `/report` | Dữ liệu `2025-12` và `2026-01` | Tính đúng `%` tăng/giảm và mảng 6 tháng xu hướng, HTTP `200` | Đúng | Đạt |
| TC17 | Quỹ Heo Bích & Hoá đơn | Nạp/xóa tiết kiệm & cô lập giữa các user | `piggy_a` nạp `100.000`, `piggy_b` thử xóa của `piggy_a` | Danh mục `Hoá đơn` có sẵn; `piggy_b` không thấy/không xóa được quỹ của `piggy_a` | Đúng | Đạt |
