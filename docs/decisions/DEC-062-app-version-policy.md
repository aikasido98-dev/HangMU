# DEC-062 — Khóa cấu hình cho `GET /app/version-policy`

| Trường | Nội dung |
| --- | --- |
| ID | DEC-062 |
| Trạng thái | Decided (18/11/2026, theo APR-003) |
| Câu hỏi | 10 §10.6 có `GET /app/version-policy` (`platform`, `app_version` → `min_supported`, `latest`, `force_update`); P-E NAV-03 và P-L §L.5 (bảng rollback) ép cập nhật bằng `app.min_supported_version`; P-F HM-API-207 gọi nó là `app.min_supported_version.<platform>` (remote config). Registry (40) không có khóa nào cho phiên bản app. Đặt khóa thế nào? |
| Bối cảnh | (1) iOS và Android lên store và staged rollout riêng (P-L), nên phiên bản tối thiểu và mới nhất có thể khác nhau theo nền tảng. (2) Ép cập nhật là biện pháp rollback của mobile (P-L §L.5, 03 §3.9): vận hành nâng phiên bản tối thiểu qua ADM-08, không cần deploy. (3) Giá trị sai định dạng sau khi sửa ở ADM-08 không được khóa toàn bộ người dùng. |
| Phương án | **A.** Bốn khóa kiểu `str`: `app.min_supported_version.{android,ios}`, `app.latest_version.{android,ios}`, giá trị ban đầu `1.0.0`; so sánh theo số `major.minor.patch`, bỏ phần pre-release và build. **B.** Một khóa `app.min_supported_version` chung hai nền tảng. *Đổi*: không ép riêng một nền tảng khi bản lỗi chỉ ở một store. **C.** Bỏ endpoint tới khi có app. *Đổi*: app đầu tiên phát hành không có đường ép cập nhật |
| Khuyến nghị mặc định | A |
| BLOCKER / NON-BLOCKER | NON-BLOCKER |
| Chặn gì | `GET /app/version-policy`, màn NAV-03, rollback mobile |
| Owner | Tech Lead, Mobile Lead |
| Hạn | Slice 01 |
| Quyết định · Ngày · Người quyết định · APR | Phương án A, 18/11/2026, agent theo APR-003. (1) `force_update = app_version < min_supported` theo bộ số `major.minor.patch` (thiếu phần nào tính là 0). (2) `app_version` sai định dạng → 422 `VALIDATION_FAILED`. (3) Giá trị cấu hình không đọc được thì không ép cập nhật và ghi log lỗi, vì ép sai làm mọi người dùng mất app. (4) Tên khóa theo P-F HM-API-207 (`app.min_supported_version.<platform>`); `app.latest_version.<platform>` theo cùng mẫu. |
