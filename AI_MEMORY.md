# AI_MEMORY.md — Bộ nhớ kỹ thuật (Sổ Chi Tiêu VNĐ — v1)

## 1. Tổng quan
- **Repo:** `https://github.com/sihn-gif/finance-tracker` · **Live:** `https://sinhpy.pythonanywhere.com/`
- **Nhóm 3 (MAMA22IU21):** Nguyễn Trung Sinh (`MAMAIU22124` · Tech Lead/Backend/DB/Excel/Deploy), Huỳnh Hồng Nhung (`MAMAIU22139` · Frontend/UX-UI), Trần Tố Uyên (`MAMAIU22146` · QA/Test/Demo/Docs)
- **Kiến trúc 3 lớp:**
  - `app/database_models.py`: `User`, `Category`, `Transaction` (tiền lưu `Integer` VNĐ > 0, cô lập theo `user_id`).
  - `app/finance_service.py`: Xác thực (`werkzeug.security`), thêm/xoá mục bằng dấu `×` (`remove_category_for_user`), xoá hàng loạt an toàn (`delete_transactions`), biểu đồ ngày/ngày lẻ/năm, điều phối xuất Excel 3 chế độ.
  - `app/excel_exporter.py`: Sinh file `.xlsx` chuẩn OpenXML (thuần `zipfile`, không thêm dependency) với sheet `Tong hop` + sheet chi tiết từng tháng (`Thang MM-YYYY`), gom theo `(t.date, t.category_id)`.
  - `app/web_routes.py`: Session lưu `logged_accounts` (đổi nhanh 1-click an toàn), `active_kind` / `active_cat_id` / `last_tx_date` (giữ nguyên tab Thu Nhập sau khi lưu), `/admin`, `/transactions/bulk-delete`, `/export`, `/api/chart`.
- **Quản trị & Khởi chạy:** `manage_users.py` (`list`/`add`/`delete`), `/admin` (`admin`/`admin`), `start_local_web.bat` (tự tạo `venv`, cài `requirements.txt`, tạo `demo1/1234`).

## 2. Quy chuẩn UX/UI v1
- **Bố cục 4 cột Windows 11:** Cột 1 (Số dư + Lịch Windows 11) · Cột 2 giữa màn hình (Biểu đồ cột sắc nét 2x + Lịch sử gom ngày, tìm kiếm & xoá hàng loạt) · Cột 3 (Form nhập Thu/Chi) · Cột 4 ghim mép phải (`60px`, logo/avatar/sáng-tối/xuất Excel 3 chế độ).
- **Popup nổi 2 giây:** Tự ẩn mượt sau `2000ms`.
- **Không dùng chữ `VD:...`:** Placeholder gọn `Nhập vào đây`; `Tổng thu` / `Tổng chi` không gắn dấu `+/-`.

## 3. Kiểm thử bắt buộc
Chạy `.\venv\Scripts\python.exe -m pytest -v` → **28/28 passed** trước mọi lần commit.
