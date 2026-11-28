# Hướng dẫn deploy (PythonAnywhere & Render)

> **Lưu ý:** Không đưa `SECRET_KEY` thật, mật khẩu, hoặc token vào code/GitHub. Khi chạy trên server, tắt `debug` (mặc định `run.py` đã tắt nếu không đặt `FLASK_DEBUG=1`).

---

## Phương án chính: PythonAnywhere (gói miễn phí, giữ được file SQLite)

### Bước Sinh tự làm trên web PythonAnywhere
1. Đăng ký / đăng nhập tài khoản tại PythonAnywhere (gói Beginner miễn phí).
2. Vào tab **Consoles** → mở **Bash console**.

### Bước chạy lệnh trên Bash console
```bash
git clone https://github.com/sihn-gif/finance-tracker.git
cd finance-tracker
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python seed.py
```
*(Chỉ chạy `python seed.py` **một lần** để tạo dữ liệu mẫu 3 tháng cho demo; lệnh này xóa giao dịch cũ rồi thêm lại.)*

### Bước Sinh tự làm trong tab Web (PythonAnywhere)
1. Vào tab **Web** → bấm **Add a new web app** → chọn **Manual configuration** → chọn **Python 3.11** (khớp phiên bản đã tạo `venv`).
2. Ở mục **Code**:
   - **Source code:** `/home/<ten-tai-khoan>/finance-tracker`
   - **Working directory:** `/home/<ten-tai-khoan>/finance-tracker`
3. Ở mục **Virtualenv:** nhập `/home/<ten-tai-khoan>/finance-tracker/venv`.
4. Mở file **WSGI configuration file** (bấm vào đường dẫn trong mục Code), xóa hết nội dung mẫu và thay bằng:
   ```python
   import os
   import sys

   project_home = "/home/<ten-tai-khoan>/finance-tracker"
   if project_home not in sys.path:
       sys.path.insert(0, project_home)

   os.environ["SECRET_KEY"] = "<chuoi-bi-mat-ngau-nhien-dai>"

   from wsgi import application
   ```
   *(Thay `<ten-tai-khoan>` bằng username PythonAnywhere của Sinh và thay `<chuoi-bi-mat-ngau-nhien-dai>` bằng một chuỗi ngẫu nhiên tự tạo, ví dụ lấy từ `python -c "import secrets; print(secrets.token_hex(32))"`).*
5. Bấm **Save**, quay lại tab **Web**, bấm nút xanh **Reload `<ten-tai-khoan>.pythonanywhere.com`**.
6. Mở link `<ten-tai-khoan>.pythonanywhere.com` để kiểm tra: thấy dữ liệu mẫu, thử thêm/sửa/xóa giao dịch và mở trang báo cáo.

### Cập nhật code mới sau này
Trong Bash console:
```bash
cd ~/finance-tracker
git pull
```
Sau đó bấm **Reload** ở tab **Web** (không cần chạy lại `seed.py` nếu muốn giữ dữ liệu hiện có).

---

## Phương án dự phòng: Render

> **Lưu ý về Render gói miễn phí:** ổ đĩa tạm sẽ reset mỗi lần restart/deploy lại, nên dữ liệu SQLite mới thêm sẽ mất nếu không gắn disk trả phí. Chỉ dùng khi PythonAnywhere gặp trục trặc.

### Bước Sinh tự làm trên Render
1. Đăng nhập Render bằng GitHub → chọn **New +** → **Web Service**.
2. Chọn repo `sihn-gif/finance-tracker`, nhánh `main`.
3. Điền cấu hình:
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt && pip install gunicorn && python seed.py`
   - **Start Command:** `gunicorn wsgi:application`
4. Trong mục **Environment Variables**, thêm biến:
   - `SECRET_KEY`: chuỗi ngẫu nhiên dài (hoặc dùng nút **Generate** của Render).
5. Chọn gói **Free** → bấm **Create Web Service** và chờ deploy xong để lấy link `.onrender.com`.
