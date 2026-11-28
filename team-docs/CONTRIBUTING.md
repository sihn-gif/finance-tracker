# Quy tắc làm việc nhóm

## Quy trình mỗi việc
1. Nhận một Issue (có gán tên mình).
2. Cập nhật code mới nhất: `git checkout main` → `git pull`.
3. Tạo nhánh: `git checkout -b feature/ten-viec` (ví dụ `feature/report-page`).
4. Làm việc, chạy thử bằng `python run.py`, chạy `pytest` phải **xanh hết**.
5. Commit nhỏ, rõ: `git add .` → `git commit -m "Add monthly report page"`.
6. Đẩy lên: `git push -u origin feature/ten-viec`.
7. Vào GitHub bấm **Compare & pull request**, ghi rõ đã làm gì, gán Sinh review.
8. Sinh review xong sẽ merge. Sau đó mọi người `git checkout main` → `git pull`.

## Không được làm
- Không commit trực tiếp lên `main`.
- Không đẩy `venv/`, `instance/`, `*.db` (đã có trong `.gitignore`).
- Không đưa mật khẩu/token vào code.
- Không merge khi `pytest` đỏ.

## Cấu trúc code (để biết sửa ở đâu)
- Logic và kiểm tra dữ liệu: `app/services.py` (viết test cho phần này)
- Các đường dẫn web: `app/routes.py`
- Giao diện: `app/templates/`
- Bảng dữ liệu: `app/models.py`

## Khi bị kẹt
Kẹt quá 1-2 tiếng thì nhắn nhóm, kèm: đang làm việc gì, lệnh vừa chạy, nội dung lỗi (copy nguyên văn).

## Dùng AI
Được dùng để giải thích và gợi ý, nhưng mỗi người phải hiểu và giải thích được phần mình làm khi demo.
