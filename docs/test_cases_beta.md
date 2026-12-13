# Bảng Test Case Release v0.1 (`test_cases_beta.md`)

Chạy kiểm thử: `pytest -v` (`tests/test_finance_app.py` — **24/24 PASSED**).

| Mã | Nhóm chức năng | Kịch bản kiểm tra | Kết quả mong đợi | Trạng thái |
|---|---|---|---|---|
| TC01 | Validation số tiền | Nhập `0`, `-5`, `"abc"`, `None`, `""`, `True`, `"12.5"` | Báo lỗi `ValueError`, không lưu DB | Đạt |
| TC02 | Định dạng VNĐ | Nhập `"1.000.000"`, `"2.300.000"`, `"500.000"` | Đọc đúng thành số nguyên `1000000`, `2300000`, `500000` | Đạt |
| TC03 | Validation ngày & mục | Ngày sai (`"2026-13-01"`, `"01/12/2026"`), `category_id` lạ | Báo lỗi tiếng Việt rõ ràng | Đạt |
| TC04 | Danh mục chuẩn & dọn mục cũ | Khởi tạo DB có sót mục thừa cũ | Tự chuẩn hoá về đúng 7 mục gốc (`Tiền Lương`, `Tiền Thưởng` \| `Giải Trí`, `Hoá Đơn`, `Học Tập`, `Đi Lại`, `Ăn Uống`) | Đạt |
| TC05 | Thêm mục (`+ Thêm`) & Xoá (`×`) | `alice` thêm mục riêng, xoá mục riêng & ẩn mục mặc định | Tài khoản `bob` không bị ảnh hưởng; luôn giữ tối thiểu 1 mục mỗi loại | Đạt |
| TC06 | Đổi nhanh đa tài khoản (`▾`) | Đăng nhập `acc_one` rồi thêm `acc_two`, bấm `/switch-to/<id>` | Đổi qua lại tức thì không cần nhập lại mật khẩu; dữ liệu cô lập tuyệt đối | Đạt |
| TC07 | Biểu đồ cột theo ngày | Giao dịch ngày `01/12/2026`, `31/12/2026` và `01/01/2027` | Mảng 31 ngày tháng 12 tính đúng ngày đầu & cuối tháng, tách biệt năm sau | Đạt |
| TC08 | Xuất báo cáo Excel (`.xlsx`) | Thu `100.000.000`, chi nhiều mục kèm ghi chú trong tháng | File `bao-cao-2026-12.xlsx` hợp lệ chuẩn XML, căn giữa, gộp cột cha `Thu`/`Chi`, tách cột con từng mục, màu xen kẽ và định dạng `100.000.000 VND` | Đạt |
| TC09 | Chuẩn UX/UI sạch gọn | Kiểm tra HTML `/login`, `/register`, `/?month=2026-12` | Có `Lưu mật khẩu`, không còn chữ `VD:`, placeholder `Nhập vào đây`, Tổng thu/chi không gắn dấu `+/-` | Đạt |
