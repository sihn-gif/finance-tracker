# Hướng dẫn deploy (PythonAnywhere & Render)

> **Lưu ý bảo mật:** Không đưa `SECRET_KEY` thật, mật khẩu, hoặc token vào code/GitHub. Mặc định `run.py` tắt `debug` khi chạy trên server.

---

## Phương án chính: PythonAnywhere (`https://sinhpy.pythonanywhere.com/`)

### 1. Cài đặt lần đầu trên Bash Console
```bash
git clone https://github.com/sihn-gif/finance-tracker.git
cd finance-tracker
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python seed.py
```
> **Ghi chú về `python seed.py`:** Mỗi lần chạy lệnh này sẽ **tự động tạo thêm 1 tài khoản demo mới** (`demo1`, `demo2`, `demo3`... với mật khẩu `1234`) kèm dữ liệu thu chi & Quỹ Heo Bích trải dài **12 tháng (1 năm)**, **không xóa dữ liệu** của các tài khoản đang có.

### 2. Cấu hình tab Web (PythonAnywhere)
1. **Source code & Working directory:** `/home/sinhpy/finance-tracker`
2. **Virtualenv:** `/home/sinhpy/finance-tracker/venv`
3. **WSGI configuration file:**
   ```python
   import os
   import sys

   project_home = "/home/sinhpy/finance-tracker"
   if project_home not in sys.path:
       sys.path.insert(0, project_home)

   os.environ["SECRET_KEY"] = "<chuoi-bi-mat-ngau-nhien-dai>"

   from wsgi import application
   ```
4. Bấm **Save** → vào tab **Web** bấm **Reload `sinhpy.pythonanywhere.com`**.

### 3. Cập nhật code mới sau khi merge Pull Request
Mở Bash Console chạy:
```bash
cd ~/finance-tracker
git pull origin main
```
Sau đó bấm **Reload** ở tab **Web**. Hàm `_ensure_sqlite_schema()` trong `app/__init__.py` sẽ tự động nâng cấp cấu trúc bảng SQLite cũ lên đa người dùng mà không làm mất dữ liệu.

---

## Phương án dự phòng: Render
- **Build Command:** `pip install -r requirements.txt && pip install gunicorn && python seed.py`
- **Start Command:** `gunicorn wsgi:application`
- **Environment Variable:** `SECRET_KEY` (Generate trên Render).
