# APR-003 — PO ủy quyền cho agent quyết định và thực hiện

| Trường (P-A1 §A.7.4) | Nội dung |
| --- | --- |
| APR-ID | APR-003 |
| Đối tượng | Mọi quyết định sản phẩm và kỹ thuật còn mở của MVP: gate G1 (Register), DEC Proposed (DEC-058 trở đi), ASM, ứng viên BLOCKER của slice 01–18; merge vào `main` |
| Phiên bản tài liệu | Master Spec v3.1 (10/11/2026); repo `hangmu` |
| Người duyệt, vai trò | Chủ sản phẩm (PO), chỉ đạo trực tiếp trong phiên làm việc |
| Ngày | 12/11/2026 |
| Nguyên văn | "tôi muốn bạn quyết định và thực hiện từ a-z khi hoàn thành sản phẩm nên bạn không cần phải hỏi tôi trước, giải pháp nào tốt nhất thì làm cho tôi" |
| Kết quả | Duyệt có điều kiện |
| Điều kiện | (1) Mỗi quyết định được ghi thành DEC trạng thái Decided "theo APR-003", kèm lý do và phương án bị loại; PO đảo được bất kỳ quyết định nào bằng APR mới. (2) Không áp dụng cho việc chỉ con người làm được: ý kiến luật sư và giấy phép ([XNBN] X-01…X-18), tài khoản store và khóa ký, deploy production, bổ nhiệm Tech Lead (DEC-030). Tính năng phụ thuộc các việc này giữ sau flag với giá trị an toàn của spec. (3) Mọi commit vào `main` phải qua `just check`. |
| Quy trình được nới | AGENTS.md "Không gán ĐÃ CHỐT; quyết định mới chỉ thêm ở trạng thái Proposed" và "không approve, không merge PR" được nới cho agent trong phạm vi trên, tới khi có Tech Lead là người (DEC-030). Spec `docs/spec/**` vẫn chỉ đọc |
| Bằng chứng | `docs/sessions/2026-11-12-s00.md`; quyết định đầu tiên theo APR-003: G1, DEC-058, DEC-059 |
| Ngày kiểm tra chính sách pháp lý | Không áp dụng (không có kết luận pháp lý trong APR này) |
