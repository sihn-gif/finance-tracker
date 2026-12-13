# Vai trò Nhóm & Câu hỏi Phản biện Bản Beta (`team_presentation_qa.md`)

## 1. Tóm tắt vai trò 3 thành viên

| Thành viên | Vai trò | Phần phụ trách chính |
|---|---|---|
| **Nguyễn Trung Sinh** | Tech Lead & Backend | Kiến trúc 3 lớp (`web_routes.py` → `finance_service.py` → `database_models.py`), đăng ký/đăng nhập & đổi tài khoản, cô lập dữ liệu `user_id`, xuất CSV bảng ngày, deploy PythonAnywhere. |
| **Huỳnh Hồng Nhung** | Frontend & UX/UI | Giao diện 3 cột Sáng/Tối, icon tờ tiền VNĐ, biểu đồ cột theo ngày, ô dự đoán số tiền thông minh (`1k..10tr`, `2tr3`...), nút `+ Thêm` danh mục riêng, chọn Ngày/Tháng/Năm tiếng Việt & Usability Testing. |
| **Trần Tố Uyên** | QA/Test & Báo cáo | Kiểm thử tự động `tests/test_finance_app.py`, bảng test case `docs/test_cases_beta.md`, kiểm chứng định dạng CSV trên Excel và hoàn thiện báo cáo đồ án. |

---

## 2. Câu hỏi mô phỏng Giảng viên hỏi

1. **Hỏi chung:** *"Làm sao nhóm kiểm soát để AI code đúng mục đích người dùng chứ không chạy sai ngầm?"*
   - **Đáp:** Nhóm chốt rõ quy tắc nghiệp vụ (tiền lưu số nguyên VNĐ > 0, mỗi tài khoản chỉ thấy giao dịch và danh mục riêng của mình, báo cáo CSV phải khớp tổng thu − tổng chi theo từng ngày) và khóa chặt bằng bộ unit/route test `pytest` chạy xanh 100% trước khi đưa lên GitHub.
2. **Hỏi Sinh (Backend):** *"Khi người dùng bấm `+ Thêm` tạo mục mới (ví dụ `Dạy thêm`), tài khoản khác có bị nhìn thấy mục đó không?"*
   - **Đáp:** Không. Mục mặc định hệ thống có `user_id = NULL` để ai cũng có sẵn bộ khung chuẩn, còn mục người dùng tự thêm lưu `user_id` của chính tài khoản đó nên hoàn toàn riêng tư.
3. **Hỏi Nhung (UX/UI):** *"Ô dự đoán số tiền và bộ chọn tháng hoạt động khác gì cách làm thông thường?"*
   - **Đáp:** Bình thường vùng gợi ý ẩn hoàn toàn cho đỡ rối mắt; chỉ khi người dùng gõ số (như `23` hay `500`), hệ thống mới tự tính các bội số tiền Việt hợp lý (`23k, 230k, 2tr3` hoặc `500k, 5tr, 500tr`). Cột phải dùng lưới `Tháng 1..Tháng 12` tiếng Việt 100% thay cho lịch mặc định tiếng Anh của trình duyệt.
4. **Hỏi Uyên (Testing & CSV):** *"File CSV xuất ra có cấu trúc thế nào và làm sao mở trên Excel không lỗi tiếng Việt?"*
   - **Đáp:** File gắn UTF-8 BOM (`\ufeff`) ở đầu, gồm 4 cột `Ngày | Thu | Chi | Số dư` trải từ ngày 1 đến cuối tháng (nhiều khoản trong ngày tự xuống dòng trong cùng 1 ô) và chốt dòng `Tổng kết` ở cuối với `Tổng thu`, `Tổng chi` và `Tổng thu − Tổng chi`.
