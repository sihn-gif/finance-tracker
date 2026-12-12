# Hướng dẫn Vai trò Nhóm & Mô phỏng Phản biện (Presentation Q&A)

**Dự án:** Personal Finance Tracker (Nhóm 3 — Mini-project 1.1)

---

## Phần 1: Tóm gọn vai trò & nhiệm vụ của 3 thành viên

| Thành viên | Vai trò chính | Nhiệm vụ cốt lõi cần nắm |
|---|---|---|
| **Nguyễn Trung Sinh** | **Tech Lead & Backend** | Thiết kế kiến trúc 3 lớp (`routes.py` → `services.py` → `models.py`), quản lý DB (SQLite), viết logic nghiệp vụ & validation (CRUD giao dịch, ngân sách, cảnh báo 80%/100%, quản lý danh mục), review & merge PR trên GitHub, deploy app lên mạng. |
| **Huỳnh Hồng Nhung** | **Frontend & Usability** | Phụ trách giao diện người dùng (Dashboard, trang Báo cáo tháng `/report`, responsive mobile), đảm bảo trải nghiệm dễ dùng (chọn nhanh mệnh giá, lọc nhanh, biểu đồ trực quan), thực hiện **Usability Testing** với 2–3 người ngoài nhóm và thu thập phản hồi để cải thiện UI. |
| **Trần Tố Uyên** | **QA/Test & Tài liệu** | Hiểu và kiểm soát chất lượng qua **55 unit test** (`tests/test_services.py`), lập bảng test case (`docs/test-cases.md`), phụ trách tính năng Sửa giao dịch & Xuất CSV (UTF-8 BOM), tổng hợp sơ đồ (Use Case, Class, ERD) và hoàn thiện **Báo cáo (< 10 trang A4)**. |

---

## Phần 2: Mô phỏng câu hỏi phản biện của Giảng viên (kèm gợi ý trả lời)

> **Nguyên tắc trả lời:** Thầy không hỏi *"em gõ dòng code này thế nào"*, mà hỏi **"tại sao làm như vậy mới đúng yêu cầu khách hàng/đề bài, và làm sao biết AI không code sai mục đích?"**.

### A. Câu hỏi chung cho cả nhóm (Kiểm tra hiểu bản chất dự án)

1. **Thầy hỏi:** *"Nếu AI tự viết code hết, làm sao nhóm biết AI code đúng yêu cầu bài toán chứ không phải chạy đại cho có?"*
   - **Trả lời:** Nhóm không giao đề bài chung chung mà chia nhỏ thành **User Stories** (`US1–US9`) và **quy tắc nghiệp vụ cụ thể** (ví dụ: tiền phải là số nguyên VND, không âm; ngân sách chỉ đặt cho danh mục Chi; cảnh báo đúng mốc 80% và 100%). Sau khi AI viết, nhóm đối chiếu bằng **55 unit test tự động** (`pytest`) và test tay trên giao diện. Nếu sai logic, test sẽ báo đỏ ngay.

2. **Thầy hỏi:** *"Thế nào là code chạy được nhưng sai mục đích khách hàng?"*
   - **Trả lời:** Ví dụ:
     - Cho phép lưu số tiền là số thực (`float`) như `50000.5` hoặc số âm `-10000` → sai thực tế tiền VND và làm sai lệch tổng thu/chi.
     - Cho phép xóa danh mục đang có giao dịch → làm mất dữ liệu lịch sử hoặc lỗi khóa ngoại.
     - Giao diện chỉ đẹp trên máy tính nhưng vỡ khung trên điện thoại → người dùng thực tế không nhập chi tiêu nhanh được.

---

### B. Câu hỏi trọng tâm cho **Sinh** (Backend, Kiến trúc & Data)

1. **Thầy hỏi:** *"Tại sao không viết hết logic vào `routes.py` luôn cho nhanh, tách ra `services.py` làm gì?"*
   - **Trả lời:** Để tách biệt **tầng điều hướng web (`routes.py`)** và **tầng nghiệp vụ (`services.py`)**. Nhờ vậy, `pytest` có thể test trực tiếp các hàm trong `services.py` mà không cần giả lập trình duyệt, code dễ bảo trì và đúng chuẩn kiến trúc 3 lớp.

2. **Thầy hỏi:** *"Làm sao đảm bảo lọc giao dịch theo tháng không bị sót ngày cuối tháng (28, 29, 30, 31) hoặc lỗi tháng 12?"*
   - **Trả lời:** Trong `services.py`, hàm `month_bounds()` dùng **nửa khoảng `[ngày 1 tháng này, ngày 1 tháng sau)`** (lớn hơn hoặc bằng ngày 1 và nhỏ hơn ngày 1 tháng kế tiếp), riêng tháng 12 thì chuyển sang tháng 1 năm sau. Cách này không bao giờ phụ thuộc số ngày trong tháng.

3. **Thầy hỏi:** *"Nếu người dùng đặt 2 ngân sách cho cùng 1 danh mục trong cùng 1 tháng thì sao?"*
   - **Trả lời:** Database có ràng buộc `UniqueConstraint(category_id, month)` ở bảng `Budget`, và logic ở `set_budget()` sẽ cập nhật/chặn trùng lặp, đồng thời chỉ cho phép đặt ngân sách cho danh mục `expense` (chi tiêu), không cho đặt cho `income` (thu nhập).

---

### C. Câu hỏi trọng tâm cho **Nhung** (Frontend, UX/UI & Usability)

1. **Thầy hỏi:** *"Trang Dashboard có quá nhiều thông tin, em thiết kế sao để người dùng không bị rối và thao tác nhanh?"*
   - **Trả lời:** Giao diện chia rõ tầng thông tin: trên cùng là **4 thẻ KPI** (Số dư ròng, Thu, Chi, Chi TB/ngày) để nhìn lướt tình hình; bên dưới chia 2 cột — bên trái xem **Biểu đồ phân bổ & Lịch sử giao dịch**, bên phải **Nhập giao dịch nhanh** (có sẵn nút chọn nhanh `50k, 100k, 200k, 500k` và tự lọc danh mục theo loại Thu/Chi). Trên điện thoại tự chuyển về 1 cột và có thanh điều hướng đáy.

2. **Thầy hỏi:** *"Usability testing em làm với ai, họ gặp khó khăn gì và nhóm đã sửa gì?"*
   - **Trả lời:** *(Nhung trả lời theo kết quả thực tế test 2–3 bạn ngoài nhóm: ví dụ ban đầu người dùng hay chọn nhầm danh mục Thu khi đang nhập Chi, nên nhóm thêm nút chuyển `Chi tiêu / Thu nhập` tự động lọc danh sách danh mục tương ứng; hoặc thêm nút chọn nhanh mệnh giá để đỡ gõ nhiều số 0).*

3. **Thầy hỏi:** *"Trang Báo cáo tháng `/report` khác gì với Dashboard?"*
   - **Trả lời:** Dashboard tập trung vào **thao tác hằng ngày trong 1 tháng**. Còn `/report` tập trung vào **phân tích & đối chiếu**: so sánh tổng thu/chi với tháng trước (tăng/giảm bao nhiêu %) và hiển thị biểu đồ xu hướng 6 tháng gần nhất.

---

### D. Câu hỏi trọng tâm cho **Uyên** (Testing, Validation & Tài liệu)

1. **Thầy hỏi:** *"Em giải thích ý nghĩa của 55 unit test? Nếu thiếu test thì rủi ro gì?"*
   - **Trả lời:** 55 unit test trong `tests/test_services.py` kiểm tra toàn bộ các trường hợp hợp lệ và ngoại lệ (tiền `<= 0`, ngày sai định dạng, ghi chú `> 200` ký tự, ngưỡng cảnh báo ngân sách 80% / 100%, xóa danh mục đang có giao dịch...). Nếu không có test, khi AI sửa một chỗ (ví dụ sửa UI hay thêm tính năng mới), rất dễ vô tình làm hỏng logic cũ mà không biết.

2. **Thầy hỏi:** *"Tính năng Xuất CSV có vấn đề gì hay gặp với tiếng Việt và xử lý thế nào?"*
   - **Trả lời:** Nếu xuất CSV UTF-8 thông thường, mở bằng Excel trên Windows sẽ bị lỗi font tiếng Việt. Nhóm đã xử lý bằng cách thêm **UTF-8 BOM** ở đầu file CSV xuất ra từ `/export`, nên mở bằng Excel hiển thị đúng dấu tiếng Việt và đúng các cột.

3. **Thầy hỏi:** *"Khi sửa một giao dịch (ví dụ đổi từ Chi sang Thu hoặc đổi ngày sang tháng khác), hệ thống xử lý thế nào?"*
   - **Trả lời:** Hàm `update_transaction()` kiểm tra lại toàn bộ validation như lúc thêm mới (số tiền `> 0`, ngày hợp lệ, danh mục tồn tại). Sau khi lưu, trang tự chuyển về đúng tháng của ngày giao dịch vừa sửa để người dùng thấy ngay kết quả cập nhật.

---

## Mẹo nhỏ trước khi lên thuyết trình

- Mỗi bạn nên **tự chạy `python run.py` và `pytest` trên máy mình ít nhất 1 lần** để quen tay.
- Khi thầy hỏi câu nào không nhớ chi tiết tên hàm, cứ trả lời **đúng bản chất luồng hoạt động và lý do nghiệp vụ** (như gợi ý ở trên) — đó là điều giảng viên đánh giá cao nhất.
