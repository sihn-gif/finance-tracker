# Hướng dẫn cập nhật Bản Beta lên PythonAnywhere (`pythonanywhere_deploy.md`)

1. Sau khi merge nhánh Beta vào `main` trên GitHub, mở **Bash Console** tại `pythonanywhere.com`:
   ```bash
   cd ~/finance-tracker
   git pull origin main
   ```
2. *(Tuỳ chọn)* Tạo thêm 1 tài khoản demo 1 năm dữ liệu mới (`demo1`, `demo2`... / mật khẩu `1234`):
   ```bash
   source venv/bin/activate
   python create_demo_year.py
   ```
3. Mở tab **Web** trên PythonAnywhere → bấm nút xanh **Reload `sinhpy.pythonanywhere.com`**.
   *(File `wsgi.py` giữ nguyên cổng `application = create_app()`, database SQLite hiện có sẽ tự động nâng cấp an toàn).*
