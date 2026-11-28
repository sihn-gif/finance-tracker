# Bảng test case

Cột "Kết quả thực tế" lấy từ `pytest` (25 test, tất cả đạt tại thời điểm tạo file). Uyên bổ sung các dòng TC13 trở đi.

| Mã | Chức năng | Mô tả | Đầu vào | Kết quả mong đợi | Thực tế | Đạt? |
|---|---|---|---|---|---|---|
| TC01 | Thêm giao dịch | Số tiền không hợp lệ | 0, -5, "abc", rỗng | Báo lỗi, không lưu | Báo lỗi | Đạt |
| TC02 | Thêm giao dịch | Ngày không hợp lệ | "2026-13-01", "01/11/2026", rỗng | Báo lỗi | Báo lỗi | Đạt |
| TC03 | Thêm giao dịch | Danh mục không tồn tại | category_id = 9999 | Báo lỗi | Báo lỗi | Đạt |
| TC04 | Báo cáo | Tháng không có giao dịch | Tháng trống | Thu 0, chi 0, còn lại 0 | Đúng | Đạt |
| TC05 | Báo cáo | Giao dịch sát ranh giới tháng | 30/11, 1/12, 31/10 | Chỉ tính các giao dịch trong tháng 11 | Đúng | Đạt |
| TC06 | Báo cáo | Tháng 12 sang năm mới | 31/12 và 1/1 | 1/1 không tính vào tháng 12 | Đúng | Đạt |
| TC07 | Báo cáo | Chi theo danh mục, sắp xếp | Ăn uống 50k+30k, Giải trí 200k | Giải trí 200k, Ăn uống 80k | Đúng | Đạt |
| TC08 | Ngân sách | Các mức cảnh báo | 0%, 79%, 80%, 99%, 100%, 150% | ok, ok, warning, warning, exceeded, exceeded | Đúng | Đạt |
| TC09 | Ngân sách | Trạng thái theo chi tiêu thực | Hạn mức 1 triệu, chi 850k | 85%, warning | Đúng | Đạt |
| TC10 | Ngân sách | Đặt trùng danh mục + tháng | Đặt 2 lần | Lần 2 báo lỗi | Báo lỗi | Đạt |
| TC11 | Ngân sách | Đặt cho danh mục thu | Danh mục "Lương" | Báo lỗi | Báo lỗi | Đạt |
| TC12 | Xóa giao dịch | Xóa 2 lần | Cùng id | Lần 1 xóa được, lần 2 báo lỗi | Đúng | Đạt |
| TC13 | (Uyên thêm) | Ghi chú quá 200 ký tự | | | | |
| TC14 | (Uyên thêm) | Ngân sách hạn mức = 0 | | | | |
| TC15 | (Uyên thêm) | Sửa giao dịch với số tiền âm | | | | |
