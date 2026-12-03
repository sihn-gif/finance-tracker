# Bảng test case

Cột "Kết quả thực tế" lấy từ `pytest -v` (55 test trên nhánh hiện tại, tất cả đạt). Ghi chú vượt quá 200 ký tự được quyết định **cắt gọn còn 200 ký tự** ở tầng `services.py` (khớp cột `String(200)` và `maxlength="200"` trên form) để tránh lỗi cắt cụt DB.

| Mã | Chức năng | Mô tả | Đầu vào | Kết quả mong đợi | Thực tế | Đạt? |
|---|---|---|---|---|---|---|
| TC01 | Thêm giao dịch | Số tiền không hợp lệ | 0, -5, "abc", rỗng | Báo lỗi, không lưu | Báo lỗi (5/5 case) | Đạt |
| TC02 | Thêm giao dịch | Ngày không hợp lệ | "2026-13-01", "01/11/2026", rỗng | Báo lỗi | Báo lỗi (4/4 case) | Đạt |
| TC03 | Thêm giao dịch | Danh mục không tồn tại | category_id = 9999 | Báo lỗi | Báo lỗi | Đạt |
| TC04 | Báo cáo | Tháng không có giao dịch | Tháng trống | Thu 0, chi 0, còn lại 0 | Đúng | Đạt |
| TC05 | Báo cáo | Giao dịch sát ranh giới tháng | 30/11, 1/12, 31/10 | Chỉ tính các giao dịch trong tháng 11 | Đúng | Đạt |
| TC06 | Báo cáo | Tháng 12 sang năm mới | 31/12 và 1/1 | 1/1 không tính vào tháng 12 | Đúng | Đạt |
| TC07 | Báo cáo | Chi theo danh mục, sắp xếp | Ăn uống 50k+30k, Giải trí 200k | Giải trí 200k, Ăn uống 80k | Đúng | Đạt |
| TC08 | Ngân sách | Các mức cảnh báo | 0%, 79%, 80%, 99%, 100%, 150% | ok, ok, warning, warning, exceeded, exceeded | Đúng (6/6 case) | Đạt |
| TC09 | Ngân sách | Trạng thái theo chi tiêu thực | Hạn mức 1 triệu, chi 850k | 85%, warning | Đúng | Đạt |
| TC10 | Ngân sách | Đặt trùng danh mục + tháng | Đặt 2 lần | Lần 2 báo lỗi | Báo lỗi | Đạt |
| TC11 | Ngân sách | Đặt cho danh mục thu | Danh mục "Lương" | Báo lỗi | Báo lỗi | Đạt |
| TC12 | Xóa giao dịch | Xóa 2 lần | Cùng id | Lần 1 xóa được, lần 2 báo lỗi | Đúng | Đạt |
| TC13 | Thêm/Sửa giao dịch | Ghi chú quá 200 ký tự | Chuỗi 250 ký tự / 230 ký tự | Cắt còn 200 ký tự, không lỗi | Cắt còn 200 ký tự | Đạt |
| TC14 | Ngân sách | Hạn mức bằng 0 hoặc âm | limit = 0, -10000 | Báo lỗi, không lưu | Báo lỗi (2/2 case) | Đạt |
| TC15 | Sửa giao dịch | Sửa với số tiền không hợp lệ | 0, -100, "abc", None, rỗng | Báo lỗi, giữ nguyên dữ liệu cũ | Báo lỗi (5/5 case) | Đạt |
| TC16 | Sửa giao dịch | Sửa thành công và chuyển sang tháng khác | Đổi số tiền, ngày sang 2026-12-01, danh mục, ghi chú | Cập nhật giao dịch, tổng tháng cũ giảm, tháng mới tăng | Đúng | Đạt |
| TC17 | Sửa giao dịch | Ngày sai / danh mục / id không tồn tại | "05/11/2026", cat=9999, id=9999 | Báo lỗi tương ứng | Báo lỗi | Đạt |
| TC18 | Sửa giao dịch (Web) | GET/POST `/transactions/<id>/edit` | Form hợp lệ, form lỗi, id sai | GET 200, POST hợp lệ 302 đúng tháng, POST lỗi 200 kèm flash, id sai 302 | Đúng | Đạt |
| TC19 | Xuất CSV | Tháng có dữ liệu, tiếng Việt, dấu phẩy & nháy kép | Ghi chú `Cơm tấm, "đặc biệt"` | Có BOM UTF-8 (`\ufeff`), đủ 5 cột, escape đúng | Đúng | Đạt |
| TC20 | Xuất CSV | Tháng trống và tháng sai định dạng | "2026-02" và "2026-99" | Tháng trống chỉ có dòng tiêu đề; tháng sai redirect 302 | Đúng | Đạt |
| TC21 | Route Web | Thêm/xóa giao dịch & đặt ngân sách qua `test_client` | POST `/transactions`, `/budgets`, `/transactions/<id>/delete`, GET `/?month=2026-99` | Trả 302/200 đúng, DB và flash cập nhật | Đúng | Đạt |
| TC22 | Quản lý danh mục | Thêm danh mục hợp lệ | "Thú cưng" (expense), "  Thưởng  " (income) | Lưu thành công, tự cắt khoảng trắng đầu/cuối | Đúng | Đạt |
| TC23 | Quản lý danh mục | Tên rỗng, trùng (khác hoa/thường), hoặc loại sai | "", "   ", "Ăn uống", "ăn uống", type="other" | Báo lỗi, không lưu | Báo lỗi (5/5 case) | Đạt |
| TC24 | Quản lý danh mục | Xóa danh mục chưa dùng vs đang có giao dịch/ngân sách | Xóa danh mục rỗng; xóa danh mục có giao dịch hoặc có ngân sách | Rỗng xóa được; có liên kết báo lỗi không cho xóa | Đúng | Đạt |
| TC25 | Chỉ số UX & Ngân sách | Tính tỷ lệ tiết kiệm, chi TB/ngày, ngân sách còn lại | Thu 10tr, chi 4.5tr (30 ngày), ngân sách 2tr/chi 1.5tr | Tiết kiệm 55%, TB 150k/ngày, còn lại 500k (75%) | Đúng | Đạt |
| TC26 | Báo cáo tháng | Đối chiếu qua ranh giới năm & route `/report` | Dữ liệu 2025-12 và 2026-01, GET `/report?month=2026-01` | So sánh đúng 2026-01 vs 2025-12, 6 tháng xu hướng, HTTP 200 | Đúng | Đạt |
