# Vai trò Nhóm & Câu hỏi Phản biện Release v0.1 (`team_presentation_qa.md`)

## 1. Tóm tắt vai trò 3 thành viên

| Thành viên | Vai trò | Phần phụ trách chính |
|---|---|---|
| **Nguyễn Trung Sinh** | Tech Lead & Backend | Kiến trúc 3 lớp (`web_routes.py` → `finance_service.py` → `database_models.py`), phiên chuyển nhanh đa tài khoản (`logged_accounts`), cô lập dữ liệu `user_id`, bộ xuất báo cáo `.xlsx` (`excel_exporter.py`), deploy PythonAnywhere. |
| **Huỳnh Hồng Nhung** | Frontend & UX/UI | Giao diện 3 cột Sáng/Tối cân đối, icon tờ tiền VNĐ, popup thông báo nổi 2 giây, biểu đồ cột theo ngày, dự đoán mệnh giá thông minh, pill danh mục tự co giãn có nút `×` & `+ Thêm`, ô Ngày/Tháng/Năm căn giữa vừa gõ vừa chọn. |
| **Trần Tố Uyên** | QA/Test & Báo cáo | Bộ 24 test tự động `tests/test_finance_app.py`, bảng test case `docs/test_cases_beta.md`, kiểm chứng cấu trúc XML/cột của file Excel `.xlsx` và hoàn thiện báo cáo đồ án. |

---

## 2. Câu hỏi mô phỏng Giảng viên hỏi

1. **Hỏi chung:** *"Làm sao nhóm đảm bảo AI viết code đúng yêu cầu thực tế của khách hàng?"*
   - **Đáp:** Mọi yêu cầu UX và nghiệp vụ (tiền nguyên VNĐ > 0, cô lập tài khoản, xoá mục vẫn giữ tối thiểu 1 mục hợp lệ, báo cáo Excel gộp đúng cột cha/con và cộng đúng tổng tháng) đều được khoá bằng 24 unit & integration test chạy xanh 100% trước khi phát hành `v0.1`.
2. **Hỏi Sinh (Backend & Bảo mật):** *"Chức năng chuyển nhanh 2–3 tài khoản không cần nhập lại mật khẩu hoạt động thế nào để không bị giả mạo ID người khác?"*
   - **Đáp:** Danh sách `logged_accounts` được lưu trong `session` đã ký mã hoá HMAC bằng `SECRET_KEY` ở phía server. Chỉ những tài khoản đã xác thực mật khẩu hợp lệ trên trình duyệt đó mới có ID trong `logged_accounts`; nếu ai đó tự gõ `/switch-to/999` chưa đăng nhập, server từ chối ngay.
3. **Hỏi Nhung (UX/UI):** *"Nhóm đã xử lý những chi tiết UX nào để người dùng nhập liệu hằng ngày không bị rối?"*
   - **Đáp:** (1) Vùng dự đoán tiền ẩn hoàn toàn khi trống, chỉ hiện gợi ý thông minh (`23k, 230k, 2tr3`) khi gõ số; (2) Ô Ngày/Tháng/Năm căn giữa cho phép vừa gõ số trực tiếp vừa chọn danh sách; (3) Popup thông báo nổi tự tắt sau 2 giây không làm giật khung trang.
4. **Hỏi Uyên (Testing & Báo cáo Excel):** *"Tại sao nhóm nâng cấp từ CSV thuần sang xuất thẳng file `.xlsx` và kiểm thử file đó bằng cách nào?"*
   - **Đáp:** CSV thuần không lưu được ô gộp (merge cells) hay màu dòng xen kẽ và dễ bị gom 1 cột tùy cấu hình vùng Windows. Nhóm viết `excel_exporter.py` sinh chuẩn OpenXML `.xlsx` thuần Python (không tốn thư viện ngoài), và trong `pytest` giải nén kiểm tra trực tiếp cây XML để đảm bảo file mở trên Excel luôn tách đúng cột cha `Thu`/`Chi`, các cột mục con và tổng tiền `100.000.000 VND`.
