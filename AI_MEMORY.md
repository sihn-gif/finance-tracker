# AI_MEMORY.md — Bộ nhớ kỹ thuật Release v0.1 (Sổ Chi Tiêu VNĐ)

## 1. Tổng quan
- **Repo:** `https://github.com/sihn-gif/finance-tracker` · **Live:** `https://sinhpy.pythonanywhere.com/`
- **Nhóm 3 (MAMA22IU21):** Nguyễn Trung Sinh (`MAMAIU22124`), Huỳnh Hồng Nhung (`MAMAIU22139`), Trần Tố Uyên (`MAMAIU22146`)
- **Kiến trúc 3 lớp:**
  - `app/database_models.py`: `User`, `Category`, `Transaction` (tiền lưu `int` VNĐ > 0, cô lập theo `user_id`).
  - `app/finance_service.py`: Xác thực (`werkzeug.security`), thêm/xoá mục bằng dấu `×` (`remove_category_for_user`), biểu đồ cột ngày + số dư tháng trong 1 truy vấn (`daily_bar_chart_data`).
  - `app/excel_exporter.py`: Sinh file `.xlsx` chuẩn OpenXML (thuần `zipfile`, không thêm dependency) với tiêu đề căn giữa, gộp cột cha `Thu`/`Chi` trên các cột con từng mục, màu dòng xen kẽ và định dạng `100.000.000 VND`.
  - `app/web_routes.py`: Session lưu danh sách `logged_accounts` giúp chuyển nhanh 2–3 tài khoản bằng 1 click (`/switch-to/<id>`) không cần đăng nhập lại; hỗ trợ `Lưu mật khẩu` 30 ngày.

## 2. Quy chuẩn UX/UI v0.1
- **Popup nổi 2 giây:** Mọi thông báo (`Đã đăng nhập.`, `Đã lưu giao dịch.`, `Đã thêm mục...`) hiển thị dạng pill nổi giữa đỉnh màn hình và tự ẩn mượt sau `2000ms`.
- **Không dùng chữ `VD:...`:** Toàn bộ ô nhập dùng placeholder ngắn gọn `Nhập vào đây`; `Tổng thu` và `Tổng chi` không gắn dấu `+/-`.
- **Combo Input Ngày · Tháng · Năm:** Căn chính giữa ô, hỗ trợ đồng thời gõ số trực tiếp, chọn menu thả xuống, bấm `−/+` hoặc cuộn chuột.

## 3. Kiểm thử bắt buộc
Chạy `.\venv\Scripts\python.exe -m pytest -v` → **24/24 passed** trước mọi lần commit.
