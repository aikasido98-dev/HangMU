# Sổ giả định (ASM)

Agent ghi giả định NON-BLOCKER ở đây khi chọn phương án an toàn hơn đặt sau flag hoặc tham số (spec 00 §0.6, 31 §31.8). Tech Lead duyệt trong PR; PO duyệt khi chạm phạm vi hoặc nghiệp vụ.

- Số mới tiếp theo số lớn nhất trong spec (spec 00 §0.8). Spec v3.1 dùng tới ASM-384, nên mục mới bắt đầu từ ASM-385.
- Trường theo P-A1 §A.7.2. Trạng thái: Chờ duyệt → Đã duyệt / Từ chối / Thay bằng DEC-NNN.

| ID | Nội dung | Lý do | Tác động nếu sai | Người duyệt | Liên quan | Hạn xác minh | Trạng thái |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ASM-385 | Môi trường `local` và `ci` dùng giá trị của `staging` cho tham số và flag, trừ khi registry ghi riêng | Spec chỉ cho giá trị production và staging; test cần tính năng bật như staging | Test cục bộ khác staging; sửa một dòng trong `registry.meta.yaml` | Tech Lead | 03 §3.7, 30 §30.2 | Slice 00 | Chờ duyệt |
| ASM-386 | Khi mất nguồn cấu hình quá `config.cache.max_stale_seconds`, flag loại gate và release về `false` (AC-OPS-11 "mọi flag về fail-safe"); kill switch giữ giá trị biết gần nhất vì spec không định nghĩa fail-safe cho kill switch; khởi động không đọc được DB thì gate và release tắt | Tắt kill switch khi mất cấu hình sẽ dừng chat, upload, push không cần thiết | Kill switch không tự tắt khi mất cấu hình | Tech Lead | 03 §3.7, AC-OPS-11 | Slice 00 | Chờ duyệt |
| ASM-387 | Sai method trên route có thật trả `404 NOT_FOUND` thay vì 405 | Spec 03 §3.2.1 không có mã cho 405; 404 không tiết lộ endpoint nào tồn tại | Client phân biệt được 405; thêm mã mới qua CR | Tech Lead | 03 §3.2.1 | Slice 00 | Chờ duyệt |
| ASM-388 | `message` trong envelope lỗi là chuỗi kỹ thuật tiếng Anh cho log; client hiển thị chuỗi tiếng Việt theo `code` | Spec 03 §3.2 ("message chỉ dành cho log") thắng P-F F.3 ("message tiếng Việt theo Accept-Language") theo 00 §0.5 | Nếu PO muốn server trả tiếng Việt thì thêm bảng chuỗi phía server | PO, Tech Lead | 03 §3.2, P-F F.3 | G1 | Chờ duyệt |
| ASM-389 | `audit_seals` chỉ cho role ứng dụng UPDATE hai cột `last_verified_at`, `verify_status` (quyền theo cột + trigger chặn cột khác); không DELETE, không TRUNCATE | Spec 19 §19.7 vừa khai cột kết quả xác minh hằng ngày, vừa ghi bảng chỉ-thêm (REVOKE UPDATE); chỉ cho sửa đúng hai cột là cách chặt nhất vẫn chạy được job xác minh | Nếu PO muốn bảng chỉ-thêm tuyệt đối thì kết quả xác minh chuyển sang bảng hoặc dòng audit riêng | Tech Lead, Safety Lead | 19 §19.7, 03 §3.6 | Slice 03 | Chờ duyệt |
| ASM-390 | Lệnh chưa đăng nhập gửi header `X-Installation-Id` (UUID app sinh khi cài, như `user_devices.installation_id`); phạm vi Idempotency-Key là `device:{installation_id}` | P-F F.4 nói lệnh chưa đăng nhập dùng `installation_id` nhưng spec không đặt tên header | Đổi tên header trong contract ở slice 01 | Tech Lead | P-F F.4, 03 §3.2.2–3.2.3 | Slice 01 | Chờ duyệt |
