# Bảng Test Case Bản Beta (`test_cases_beta.md`)

Chạy kiểm thử: `pytest -v` (`tests/test_finance_app.py`).

| Mã | Nhóm chức năng | Kịch bản kiểm tra | Kết quả mong đợi | Trạng thái |
|---|---|---|---|---|
| TC01 | Validation số tiền | Nhập `0`, `-5`, `"abc"`, `None`, `""`, `True`, `"12.5"` | Báo lỗi `ValueError`, không lưu vào DB | Đạt |
| TC02 | Định dạng VNĐ | Nhập `"1.000.000"`, `"2.300.000"`, `"500.000"` | Chuyển đúng thành số nguyên `1000000`, `2300000`, `500000` | Đạt |
| TC03 | Validation ngày & mục | Ngày sai (`"2026-13-01"`, `"01/12/2026"`), `category_id` lạ | Báo lỗi tiếng Việt rõ ràng | Đạt |
| TC04 | Danh mục mặc định | Khởi tạo ứng dụng mới | Thu: `Tiền Lương`, `Tiền Thưởng`; Chi: `Giải Trí`, `Hoá Đơn`, `Học Tập`, `Đi Lại`, `Ăn Uống` | Đạt |
| TC05 | Nút `+ Thêm` mục riêng | `POST /categories/quick` bởi `alice` | Tạo thành công cho `alice`, tài khoản `bob` không thấy, chặn trùng tên | Đạt |
| TC06 | Bảo vệ & Đổi tài khoản | Chưa đăng nhập vào `/`; gọi `/switch-account` | Chuyển hướng `/login`; xoá phiên cũ và mở màn hình chọn tài khoản | Đạt |
| TC07 | Cô lập đa tài khoản | `sinh_a` có thu/chi, `nhung_b` đăng nhập xem cùng tháng | `nhung_b` có thu `0`, chi `0`, số dư `0` | Đạt |
| TC08 | Biểu đồ cột theo ngày | Giao dịch ngày `01/12/2026`, `31/12/2026` và `01/01/2027` | Mảng 31 ngày tháng 12 tính đúng ngày 1 & 31, không lẫn giao dịch năm 2027 | Đạt |
| TC09 | Xuất báo cáo CSV | Nhiều khoản thu/chi cùng ngày `1/12/2026` | File `bao-cao-2026-12.csv` có BOM UTF-8, 4 cột `Ngày,Thu,Chi,Số dư`, gộp dòng trong ngày và dòng `Tổng kết` chuẩn xác | Đạt |
| TC10 | Giao diện & Icon VNĐ | Tải `/static/vnd_banknote_icon.svg` và `/?year=2026&m=12` | HTTP `200`, hiển thị biểu đồ cột ngày, Số dư Tháng 12/2026 và lưới chọn tháng tiếng Việt | Đạt |
