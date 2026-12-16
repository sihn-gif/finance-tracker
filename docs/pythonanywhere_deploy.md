# Hướng dẫn Deploy lên PythonAnywhere (`sinhpy.pythonanywhere.com`)

## 1. Cập nhật code mới nhất từ GitHub
1. Vào **Dashboard → Consoles → Bash**, chạy:
   ```bash
   cd ~/finance-tracker
   git pull origin main
   ```
   *(Nếu có xung đột file local, chạy `git reset --hard origin/main` rồi `git pull origin main`.)*
2. Vào tab **Web** → bấm nút xanh **Reload sinhpy.pythonanywhere.com**.

## 2. Quản lý tài khoản trên PythonAnywhere
- **Qua Web:** Truy cập `https://sinhpy.pythonanywhere.com/admin` (đăng nhập `admin` / `admin`) để xem danh sách user, tạo user mới hoặc xoá user.
- **Qua Bash Console:**
  ```bash
  cd ~/finance-tracker
  python manage_users.py list
  python manage_users.py add <username> <password>
  python manage_users.py delete <username>
  ```
