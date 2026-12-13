# AI_MEMORY.md — Bộ nhớ kỹ thuật Bản Beta (Sổ Chi Tiêu VNĐ)

## 1. Tổng quan nhanh
- **Repo:** `https://github.com/sihn-gif/finance-tracker` · **Demo:** `https://sinhpy.pythonanywhere.com/`
- **Nhóm 3 (MAMA22IU21):** Nguyễn Trung Sinh (`MAMAIU22124`), Huỳnh Hồng Nhung (`MAMAIU22139`), Trần Tố Uyên (`MAMAIU22146`)
- **Kiến trúc 3 lớp tinh gọn:**
  - `app/database_models.py`: `User`, `Category`, `Transaction` (tiền lưu `int` VNĐ > 0, cô lập theo `user_id`).
  - `app/finance_service.py`: Xác thực (`werkzeug.security`), danh mục mặc định + danh mục riêng từng user, tổng hợp biểu đồ cột theo ngày (`daily_bar_chart_data`), số dư tháng (`month_summary`), xuất báo cáo CSV bảng ngày (`export_monthly_report_csv`).
  - `app/web_routes.py`: Các route `/login`, `/register`, `/logout`, `/switch-account`, `/`, `/transactions`, `/categories/quick`, `/export`.

## 2. Giao diện 3 cột Bản Beta (`app/templates/expense_dashboard.html`)
1. **Cột Trái:** Icon tờ tiền VNĐ (`vnd_banknote_icon.svg`), thông tin tài khoản + nút **Đổi TK** & **Đăng xuất**, thanh gạt **Chế độ Sáng / Tối**, nút **Tải báo cáo CSV**.
2. **Cột Giữa:**
   - **Banner 1:** Biểu đồ cột theo dõi mặc định theo từng ngày trong tháng (`1..31`).
   - **Banner 2:** Chuyển `Thu Nhập` / `Chi Tiêu`, ô nhập tiền kèm **dự đoán số tiền thông minh** (ẩn khi trống/không trỏ chuột; gõ `1` → `1k 10k 100k 1tr 10tr`; gõ `23` → `23k 230k 2tr3 23tr`; gõ `500` → `500k 5tr 50tr 500tr`), lưới mục mặc định (`Tiền Lương`, `Tiền Thưởng` | `Giải Trí`, `Hoá Đơn`, `Học Tập`, `Đi Lại`, `Ăn Uống`) + ô **`+ Thêm`** tạo mục riêng tức thì qua JSON.
   - **Banner 3:** Bộ chọn `Ngày · Tháng · Năm` (nút `−/+`, dropdown tiếng Việt, cuộn chuột, nút `Hôm nay`/`Hôm qua`) + Ghi chú ngắn.
3. **Cột Phải:** Thẻ **Số dư Tháng** + lưới chọn **Tháng 1..Tháng 12** hoàn toàn bằng tiếng Việt.

## 3. Định dạng Báo cáo CSV (`bao-cao-YYYY-MM.csv`)
- UTF-8 BOM (`\ufeff`), 4 cột: `Ngày,Thu,Chi,Số dư`.
- Liệt kê đủ các ngày `1/M/YYYY` → ngày cuối tháng (nhiều khoản trong cùng ngày nối bằng xuống dòng `\n` dạng `Tên mục: số_tiền`), dòng cuối `Tổng kết,<Tổng thu>,<Tổng chi>,<Tổng thu - Tổng chi>`.
