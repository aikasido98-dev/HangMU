# APR-004 — PO đổi phạm vi: web responsive cài được như app thay cho app iOS và Android

| Trường (P-A1 §A.7.4) | Nội dung |
| --- | --- |
| APR-ID | APR-004 |
| Đối tượng | CR-295: bỏ app Flutter iOS và Android khỏi MVP. Người dùng dùng một bản web responsive trên máy tính, laptop và trình duyệt điện thoại, và cài được ra màn hình chính điện thoại như app (PWA). Đảo DEC-014 phần "Ứng dụng iOS và Android từ một codebase Flutter" và "Không có web cho người dùng ở MVP" |
| Phiên bản tài liệu | Master Spec v3.1 (10/11/2026); repo `hangmu` |
| Người duyệt, vai trò | Chủ sản phẩm (PO), chỉ đạo trực tiếp trong phiên làm việc |
| Ngày | 01/12/2026 |
| Nguyên văn | "tôi muốn thay đổi scope để đẩy nhanh tiến bộ. không phát triển app nữa, chỉ phát triển bản web đáp ứng tốt trải nghiệm cả trên pc, laptop và webmobile. trên mobile thì có thể build dạng cài web ra màn hình chính của mobile để dùng như app như thế sẽ đẩy nhanh được tiếp độ phát triển. bạn cập nhật lại requirement và phát triển tiếp cho tôi" |
| Kết quả | Duyệt |
| Điều kiện | (1) Chi tiết áp dụng do agent quyết theo APR-003: bảng ánh xạ requirement ở CR-295, cách làm ở ADR-013. (2) Điều kiện (2), (3) của APR-003 vẫn giữ: không kết luận pháp lý, không deploy production; mọi commit vào `main` qua `just check`. (3) Các câu hỏi pháp lý mới do đổi từ app store sang website ghi ở CR-295 cho Compliance, không tự trả lời. |
| Quy trình được nới | Không thêm. `docs/spec/**` vẫn chỉ đọc: spec v3.1 giữ nguyên như PO giao, thay đổi nằm ở CR-295 và lớp trạng thái `docs/requirements/status.yaml` |
| Bằng chứng | Tin nhắn của PO trong phiên ngày 01/12/2026; `docs/sessions/2026-12-01-w0.md` |
| Ngày kiểm tra chính sách pháp lý | Không áp dụng (không có kết luận pháp lý trong APR này) |
