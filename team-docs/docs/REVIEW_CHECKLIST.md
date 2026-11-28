# Checklist review và đánh giá

Dùng khi review Pull Request của nhau, hoặc đánh giá bản cuối trước khi nộp.

## A. Chạy được không
- [ ] `git pull`, cài mới theo README trên máy sạch vẫn chạy
- [ ] `pytest` xanh hết
- [ ] `python run.py` mở được trang chủ, không lỗi đỏ ở terminal

## B. Chức năng (thử bằng tay)
- [ ] Thêm giao dịch hợp lệ → hiện trong danh sách, tổng cập nhật
- [ ] Nhập sai (số âm, ngày sai) → có thông báo lỗi dễ hiểu
- [ ] Đặt ngân sách → cảnh báo ở 80% và 100%
- [ ] Biểu đồ đúng với số liệu; tháng trống không bị lỗi
- [ ] Sửa, xóa giao dịch hoạt động
- [ ] Trang báo cáo và xuất CSV đúng số liệu

## C. Chất lượng code
- [ ] Logic nằm trong `services.py`, không viết lẫn vào `routes.py`
- [ ] Tiền dùng số nguyên, không dùng số thập phân
- [ ] Hàm mới có test, có cả trường hợp biên
- [ ] Tên biến, hàm dễ đọc; không để code thừa hoặc print gỡ lỗi

## D. Giao diện
- [ ] Thử ở màn hình điện thoại (F12)
- [ ] Chữ rõ, nút bấm được, thông báo lỗi dễ hiểu
- [ ] Trang trống (chưa có dữ liệu) có hướng dẫn

## E. Trước khi nộp
- [ ] Báo cáo dưới 10 trang A4, có ERD, use case, bảng test
- [ ] Đã deploy, link mở được, có dữ liệu demo
- [ ] Không có mật khẩu/token trong code; `SECRET_KEY` đã đổi, `debug` đã tắt khi deploy
- [ ] Cả ba giải thích được từng phần của dự án

## Cách ghi nhận xét
Nêu rõ: file nào, dòng nào, vấn đề gì, gợi ý sửa. Góp ý nhẹ nhàng, tập trung vào code.
