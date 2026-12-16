# Danh sách Test Cases (Pytest — 28/28 Passed)

Chạy toàn bộ kiểm thử bằng lệnh:
```bash
.\venv\Scripts\python.exe -m pytest -v
```

## Các nhóm test chính trong `tests/test_finance_app.py`
1. **Validate số tiền & ngày:** Từ chối số `<= 0`, chữ, `None`, số thập phân; hỗ trợ định dạng dấu chấm (`1.000.000`); từ chối ngày sai định dạng.
2. **Danh mục (Categories):** Tự tạo danh mục mặc định, thêm nhanh danh mục theo từng tài khoản, xoá danh mục bằng dấu `×`, từ chối danh mục không hợp lệ.
3. **Xác thực & Đa tài khoản:** Chưa đăng nhập tự chuyển về `/login`; validate đăng ký; chuyển đổi nhanh giữa nhiều tài khoản trong cùng trình duyệt.
4. **Biểu đồ & Giao diện:** Dữ liệu biểu đồ theo `day`, `month`, `year`; không có placeholder `VD:` hay dấu `+/-` thừa.
5. **Lịch sử & Bảo mật dữ liệu:** Sửa/xoá từng giao dịch và **xoá hàng loạt (`/transactions/bulk-delete`)** có kiểm tra cô lập dữ liệu (user B không thể sửa/xoá giao dịch của user A).
6. **Xuất Excel (`.xlsx`):** Kiểm tra file xuất theo tháng và theo năm (`bao-cao-nam-2026.xlsx`), đúng định dạng VND và màu xen kẽ.
7. **Giữ trạng thái form nhập:** Lưu giao dịch ở tab **Thu Nhập** vẫn giữ nguyên tab `income`, danh mục và ngày vừa chọn.
