# P-F · Phụ lục F — Bổ sung API và WebSocket contract

> Phụ lục chi tiết P-F của Hang MU Master Specification v3.1 (kế thừa gói v2.1). Đặc tả chính (chương 00–41) thắng khi có chỗ lệch. Mọi nhãn [CẦN PHÊ DUYỆT] và [ĐỀ XUẤT MẶC ĐỊNH] cũ đã được giải quyết ở chương 02 (APR-001): nội dung không nằm trong bảng "Ghi đè v3.1" dưới đây là ĐÃ CHỐT; phương án nào khác với quyết định ở 02 thì không dùng; giá trị tham số cuối cùng nằm ở 40_Phu_luc_Cau_hinh. Số mục là số riêng của phụ lục này.

## Ghi đè v3.1

| Mục | Bị thay thế | Quy định v3.0 | Chương |
| --- | --- | --- | --- |
| F.3 | `AUTH_OTP_INVALID` dùng chung cho mọi lỗi OTP | Thêm `AUTH_OTP_LOCKED`, `AUTH_OTP_RESEND_TOO_SOON` (10_AUTH) | 03 |
| F.5 | Token không chứa tuổi | Token chứa `age_band` (chỉ `18_plus`) | 03 |
| F.8 | Không có batch cho phòng trận | Batch `rt.room.batch_interval_ms = 300` | 03 |
| F.7 | `POST /auth/social/{provider}`, `/auth/password/*`, `PUT /me/password` | Bỏ ở MVP; thêm các endpoint ở 10.6 | 10 |
| F.2 HM-API-210 | Feed xếp hạng phân trang trên snapshot `feed.hot` | MVP chỉ keyset `(published_at, id)`; snapshot [V1] | 12 |
| F.3 | Thiếu mã lỗi sửa quá hạn, nội dung bị chặn | Thêm 409 `COMM_EDIT_WINDOW_CLOSED`, 422 `COMM_CONTENT_BLOCKED` | 12 |
| F.5 HM-API-215 | Server nhận jpeg, png, webp, heic; video theo DEC-017; "scan theo Phụ lục C/J" | Server chỉ nhận `image/jpeg`, `image/png`, `image/webp` tĩnh; HEIC chuyển trên thiết bị; không video; pipeline R20–R31; thêm `purpose = group_avatar`; gate R20 | 12 |
| F.7 | `PATCH /comments/{id}` "chờ Phụ lục E xác nhận"; `GET /search` loại "theo DEC-054" | `PATCH /comments/{id}` thuộc MVP; `type` ∈ `posts`, `users`; thêm `GET /users/{id}/posts`, `GET /comments/{id}/replies`, `GET /users/mention-candidates` | 12 |
| F.7 schema `post`, `comment`; F.3 | Không có `audience_restriction`; không có lỗi theo tuổi | Thêm trường `audience_restriction`; dùng `MINR_AGE_RESTRICTED`, `MINR_PLAYTIME_EXCEEDED` của 22 | 12 |
| F.3 | Thiếu mã lỗi CHAT, ROOM | Thêm `CHAT_CONSENT_REQUIRED`, `CHAT_MESSAGE_REJECTED`, `CHAT_REQUEST_PENDING`, `CHAT_OWNER_MUST_TRANSFER`, `ROOM_NOT_OPEN`, `ROOM_BUSY` | 13 |
| F.6 HM-CHAT-209 | Read receipt, typing, presence sau flag OFF | [V1], không flag, không code | 13 |
| F.8 bảng sự kiện, lệnh client | `typing.update`, `presence.update`, `conversation.read` của người khác; `typing.start`, `typing.stop` | Bỏ khỏi MVP; thêm `room.restriction`; `message.created` thêm `sender`, `collapsed` | 13 |
| F.7 `DELETE /messages/{id}` | Thu hồi tin | Không xây ở MVP | 13 |
| F.7 `GET /fixtures/{id}/room` | "Theo DEC-015", chưa có response | MVP, response 13.6; thêm endpoint lời mời, `/me/chat-settings`, admin phòng (13.6) | 13 |
| F.7 admin `GET /admin/content/{type}/{id}` | Tin riêng trong `modr.context.messages_window = 20` tin quanh tin bị báo cáo | Chỉ snapshot tin được đính kèm có đồng ý; không API đọc hội thoại DM, nhóm | 13 |
| F.3 | Thiếu mã lỗi theo tuổi ở CHAT, ROOM | Dùng `MINR_AGE_RESTRICTED`, `MINR_GUARDIAN_DISABLED`, `MINR_PLAYTIME_EXCEEDED` của chương 22, chỉ về tình trạng của chính người gọi (HM-CHAT-522) | 13 |
| §F.7 | Chỉ có `GET /fixtures`, `GET /fixtures/{id}/events`; `/admin/fixtures/{id}/void, /rescore` dùng để sửa kết quả | Thêm `GET /fixtures/featured`, `/competitions/{id}/standings` và nhóm `/admin/match/*` (14.6), gồm `confirm-result`, `confirm-status`, `provider-usage`; không có `/events`, `/lineups` ở MVP; sửa kết quả sau xác nhận chỉ qua `/admin/match/overrides` | 14 |
| §F.7 | `POST /webhooks/{provider}` có thể dùng cho provider | Không có webhook dữ liệu bóng đá | 14 |
| §F.8 | `fixture.updated` không có `timeline_version`; không có frame event trên kênh fixture | Chỉ frame `fixture.updated` (thêm `result_status`, `live_coverage`, `active_provider_display`); không frame sự kiện trận ở MVP; không replay | 14 |
| F.7 dòng `GET /prediction-rules/{version}; GET /me/predictions` | Không có rule hiện hành | Thêm `GET /prediction-rules/current`, `GET /prediction-seasons`, `GET /users/{id}/prediction-stats` (15.6) | 15 |
| F.7 dòng `GET /leaderboards?scope=&period=` | Scope `month`, `friends`, `all`; tham số `period` | Chỉ `fixture` (kèm `fixture_id`) và `season` (kèm `season_id`) | 15 |
| F.7 dòng admin `POST /admin/prediction-rules…, /admin/fixtures/{id}/void, /rescore` | Endpoint và quyền `pred.rule.manage`, `pred.ops` | Admin API ở 15.6: resolutions có hai người duyệt; quyền tách `propose`/`approve` | 15 |
| F.3 bảng 409 | — | Thêm `PRED_SECOND_APPROVER_REQUIRED`, `PRED_SEASON_OVERLAP` | 15 |
| F.7 | `POST /ai/messages/{id}/regenerate`; báo cáo `POST /ai/messages/{id}/reports` chưa có quy tắc trùng | Bỏ regenerate; thêm `POST /ai/messages/{id}/cancel`, `GET /ai/usage`; báo cáo trùng trả 200 cùng bản ghi | 16 |
| F.4 | Lớp `ai`: `ratelimit.ai.per_minute = 5` | Dùng `ai.quota.burst_per_minute = 5` (một bucket) | 16 |
| F.3 | Danh mục mã lỗi thiếu mã AI | Thêm `AI_CONSENT_REQUIRED`, `AI_GENERATION_IN_PROGRESS`, `AI_TEMPORARILY_UNAVAILABLE` | 16 |
| §F.7 | `PUT, DELETE /me/devices/{installation_id}`; tham chiếu "Phụ lục N N.2, N.4" | `PUT, DELETE /me/push-tokens/{installation_id}`; schema preferences, read-all (`up_to_updated_at`), counters theo 17.6 | 17 |
| F.7 | `GET /me/reports` MVP "nếu Phụ lục E có màn" | Ngoài MVP | 18 |
| F.7 | Unblock bằng `POST /users/{id}/unblock` "§18.3"; PUT/DELETE block tự nhiên idempotent | `POST /users/{id}/block`, `POST /users/{id}/unblock`, idempotent tự nhiên | 18 |
| F.7 admin | `GET /admin/content/{type}/{id}` xem tin riêng trong `modr.context.messages_window = 20` tin quanh tin bị báo cáo | Chỉ `GET /admin/cases/{id}/evidence` (snapshot tin đính kèm có đồng ý); không API đọc hội thoại (DEC-047) | 18 |
| F.7 admin | Danh sách endpoint kiểm duyệt | Bảng admin 18.6 (thêm approve, premod, keyword, evidence, legal) | 18 |
| F.7 admin match override, settle | Sửa kết quả 4-eyes là đường chốt khi tự chốt tắt; bật `match.settle.auto_enabled` qua gate | Xác nhận một người ở hàng chờ (M4); 4-eyes chỉ cho sửa sau xác nhận (M5); `match.settle.auto_enabled = false` cố định | 19 |
| F.7 admin `GET /admin/users…`, `POST …/sessions/revoke` | Permission `support.user.read`, `support.session.revoke` | `user.read`, `user.session.revoke`; PII theo D1–D2 | 19 |
| F.7 admin config | `POST /admin/config/changes/{id}/approve`; permission `config.read`, `config.request`, `config.approve` | Duyệt qua `POST /admin/approvals/{id}/approve`; permission theo nhóm key (C3) | 19 |
| F.7 admin staff, audit | `GET, POST, DELETE /admin/staff/{id}/roles`, `system.role.manage` | `POST /admin/staff/{id}/roles` tạo approval `role_grant`; `DELETE` thu hồi ngay; permission `staff.manage`, `staff.approve` | 19 |
| F.7 admin jobs | `GET /admin/jobs/failed; POST /admin/jobs/{id}/retry` | `/admin/ops/jobs`, `/admin/ops/dead-events` (19.6), permission `ops.jobs` | 19 |
| F.7 admin wallets | `POST /admin/wallets/{user_id}/adjustments` | Không có ở MVP [V1] | 19 |
| F.5 scope `admin` | "Staff đăng nhập portal + MFA (§20)" không nêu cơ chế | Cookie phiên qua BFF, WebAuthn, network allowlist, idle 15 phút, tối đa 8 giờ, step-up 10 phút (19.3.1) | 19 |

---


Phụ lục này biến §18.2, §18.3 và §7.4 thành hợp đồng API và realtime đủ để viết OpenAPI/AsyncAPI mà không phải tự đoán; mọi quy tắc là [ĐÃ CHỐT] trừ ô ghi khác.

#### F.1 Định dạng

| ID | Chủ đề | Quy tắc |
|---|---|---|
| HM-API-201 | Tên trường, enum | JSON `snake_case` (khớp §7.4, §17); enum là chuỗi `lower_snake_case`; client sinh từ OpenAPI phải chịu được giá trị enum lạ (hiển thị trung tính), nên thêm giá trị không là breaking change. |
| HM-API-202 | Null và vắng mặt | Response: trường trong schema luôn có mặt, `null` = không có giá trị; trường phụ thuộc quyền khai báo optional và bị lược khi không có quyền. PATCH theo JSON Merge Patch (RFC 7396): vắng = giữ, `null` = xóa (chỉ trường nullable). |
| HM-API-203 | Thời gian | RFC 3339 UTC có `Z`, mili giây, hậu tố `_at`; ngày `YYYY-MM-DD` hậu tố `_date`; thời lượng số nguyên hậu tố `_seconds`. Timestamp client không làm nguồn chuẩn (§7.4); client đổi timezone khi hiển thị (AC-MATCH-03). |
| HM-API-204 | Tiền, điểm | Số nguyên theo đơn vị nhỏ nhất ISO 4217, ví dụ định dạng `{"amount": 10000, "currency": "VND"}` (không phải giá); điểm, Fan Point, MU Coin là integer; cấm float; giá chỉ lấy từ catalog server (§13.4). |
| HM-API-205 | Danh sách | `{"data": [], "next_cursor": null, "has_more": false}` (§18.2); `limit` mặc định `api.page.default_limit` = 20, tối đa `api.page.max_limit` = 50, lịch sử tin nhắn và admin `api.page.max_limit_bulk` = 100; vượt thì cắt, không lỗi; thứ tự cố định theo endpoint. |
| HM-API-206 | Giới hạn, truy vết | Body JSON ≤ `api.request.max_body_kb` = 64; mọi response có `X-Request-Id` (UUIDv7 do server sinh), lặp lại trong lỗi, log, audit; nhận `X-Client-Request-Id` để đối chiếu; propagate `traceparent` (OpenTelemetry). |
| HM-API-207 | Version | `/api/v1`; thêm trường, endpoint, enum không đổi version; breaking change → `/api/v2` chạy song song, bản cũ gửi `Deprecation` và `Sunset` (RFC 8594) tối thiểu `api.deprecation.min_days` = 90 rồi trả 410 `API_VERSION_SUNSET`. Client gửi `X-App-Version`, `X-Platform`; dưới `app.min_supported_version.<platform>` (remote config) → 426 `APP_VERSION_UNSUPPORTED`. |

#### F.2 Định danh, thứ tự, cursor

[SỬA LỖI TÀI LIỆU] §18.2 "UUID IDs" không cho thứ tự, trong khi §7.3 và AC-CHAT-01 đồng bộ "từ last_seen_message_id", §17.1 index chat theo `created_at+id`: `created_at` có thể trùng mili giây và thứ tự commit khác thứ tự thời gian, nên replay theo thời gian có thể sót tin.

| ID | Quy tắc |
|---|---|
| HM-API-208 | Mọi khóa chính là UUIDv7 (RFC 9562; vẫn là UUID, có thứ tự thời gian); sinh ở ứng dụng hoặc bằng `uuidv7()` nếu PostgreSQL ≥ 18 (ASM-011: PostgreSQL managed ≥ 16). |
| HM-CHAT-205 | Tin nhắn có `seq` tăng liên tục theo conversation, cấp trong transaction insert sau khi khóa dòng `conversations` (G.3), nên thứ tự commit trùng thứ tự `seq` và retry không tạo lỗ hổng. `last_seen_message_id` (§7.3) → `after_seq`; `last_read_message_id` (§7.4, §17) → `last_read_seq` [SỬA LỖI TÀI LIỆU]; thay thứ tự (`created_at`, `id`) ở M.13.5. |
| HM-CHAT-206 | Khóa dòng là điểm tuần tự hóa của mỗi phòng; chỉ khi load test P4 chứng minh nghẽn ở Match Room nóng mới chuyển sang ghi theo lô bởi một worker mỗi phòng, không thêm hạ tầng (§0.2 #9). |
| HM-API-209 | Cursor opaque `base64url(payload).base64url(HMAC-SHA256)`, payload `{v, kid, sort_keys, filter_hash, sub_hash, exp}`; sai chữ ký, khác user, khác bộ lọc hoặc quá `api.cursor.ttl_hours` = 24 → 400 `CURSOR_INVALID`. Không mã hóa vì chỉ chứa khóa sắp xếp client đã thấy; xoay khóa giữ khóa cũ tới hết TTL. |
| HM-API-210 | Keyset: feed `(published_at, id)` giảm dần; comment `(created_at, id)`; tin nhắn `seq`; hội thoại `(last_message_at, id)`; thông báo `(updated_at, id)`; leaderboard `(rank, user_id)` trên snapshot. Feed xếp hạng (khi rule được duyệt) phân trang trên snapshot giữ `feed.hot.snapshot_ttl_minutes` = 10, cursor mang `snapshot_id` (AC-COMM-04). |

#### F.3 Error envelope và mã lỗi

Envelope (§18.2): `{"error": {"code", "message", "details", "request_id"}}`; `message` tiếng Việt theo `Accept-Language`, dùng được làm thông báo thân thiện (AC-CHAT-04), UI không hiện `code` (§4.2); lỗi validation trả `details.fields[] = {field, code, message}` để hiện cạnh trường (AC-AUTH-01). Mã lỗi là contract: chỉ thêm, không đổi tên; mã nghiệp vụ có tiền tố module.

| HTTP | Mã | Khi nào |
|---|---|---|
| 400 | BAD_REQUEST, CURSOR_INVALID, AUTH_OTP_INVALID | JSON hỏng, thiếu Idempotency-Key; cursor; OTP sai, hết hạn hoặc đã dùng (một mã, AC-AUTH-02) |
| 401 | AUTH_REQUIRED, AUTH_TOKEN_EXPIRED, AUTH_SESSION_REVOKED, AUTH_CREDENTIALS_INVALID, AUTH_REFRESH_REUSED | Sai đăng nhập dùng thông điệp chung (§5.2); refresh reuse thu hồi mọi session (D.2) |
| 403 | FORBIDDEN, ACCOUNT_SUSPENDED, ACCOUNT_RESTRICTED, ACCOUNT_PENDING_VERIFICATION, FEATURE_DISABLED, CHAT_SEND_NOT_ALLOWED, ROOM_MUTED | Chỉ khi người gọi đã biết tài nguyên tồn tại; không gửi được tin dùng thông điệp chung, không nói là bị chặn |
| 404 | NOT_FOUND | Không tồn tại, đã xóa, bị ẩn/gỡ với người không phải tác giả/staff, hoặc không có quyền biết (AC-CHAT-03, HM-NAV-008) |
| 409 | STATE_TRANSITION_INVALID, IDEMPOTENCY_IN_PROGRESS, COMM_COMMENTS_CLOSED, COMM_MEDIA_NOT_READY, CONV_READ_ONLY, CONV_MEMBER_LIMIT, PRED_LOCKED, PRED_RULE_NOT_PUBLISHED, PRED_FIXTURE_NOT_OPEN, MODR_APPEAL_EXISTS, MODR_APPEAL_WINDOW_CLOSED, ACCOUNT_DELETION_PENDING | Xung đột trạng thái nghiệp vụ |
| 410 | API_VERSION_SUNSET | Chỉ cho version API hết hỗ trợ |
| 412, 428 | PRECONDITION_FAILED, PRECONDITION_REQUIRED | `If-Match` lệch (kèm `current_version`); thiếu `If-Match` |
| 413, 415 | PAYLOAD_TOO_LARGE, MEDIA_TOO_LARGE, MEDIA_TYPE_NOT_ALLOWED | Kích thước, loại tệp |
| 422 | VALIDATION_FAILED, IDEMPOTENCY_KEY_REUSED | Dữ liệu sai; cùng key khác nội dung (M.13.4) |
| 426 | APP_VERSION_UNSUPPORTED | App dưới phiên bản tối thiểu |
| 429 | RATE_LIMITED, SLOW_MODE_ACTIVE, AI_QUOTA_EXCEEDED, AUTH_OTP_ATTEMPTS_EXCEEDED | Kèm `Retry-After`; quota kèm `details.reset_at` |
| 500, 503, 504 | INTERNAL_ERROR, SERVICE_UNAVAILABLE, UPSTREAM_UNAVAILABLE, UPSTREAM_TIMEOUT | Provider dữ liệu/AI lỗi dùng mã UPSTREAM |

- HM-API-211: nội dung bị xóa/ẩn trả 404 với mọi người trừ tác giả (thấy `hidden`, `removed`, `rejected` kèm `moderation_notice_id`) và staff; `deleted` trả 404 cả với tác giả; không dùng 410 cho nội dung vì làm lộ "đã từng tồn tại". Comment còn reply hiển thị trả tombstone trong danh sách (HM-COMM-203).

#### F.4 Idempotency, concurrency, rate limit

| HM-API-212 | Quy tắc Idempotency-Key |
|---|---|
| Bắt buộc | POST tạo tài nguyên hoặc gây tác dụng ngoài (post, comment, report, appeal, conversation, AI message, data export, deletion request, OTP, mua hàng V1) và PUT prediction; thiếu → 400. PUT/DELETE tự nhiên idempotent (reaction, follow, block, mute, read marker) không cần key. Tin nhắn dùng `client_message_id` (HM-CHAT-001). |
| Key, phạm vi | UUID client sinh một lần cho mỗi ý định, giữ qua mọi retry kể cả sau khi mở lại app; phạm vi (người gọi, method + route template) như M.13.4, lệnh chưa đăng nhập dùng `installation_id`; tin nhắn: (sender_id, client_message_id) chung cho REST và WS. |
| Vân tay, TTL | SHA-256 của method, route, path params, body chuẩn hóa; giữ `api.idempotency.ttl_hours` = 24; tin nhắn vĩnh viễn (unique DB). |
| Lặp lại | Đã xong → trả status và body đã lưu, header `Idempotent-Replayed: true`; khác vân tay → 422 `IDEMPOTENCY_KEY_REUSED`. |
| Đồng thời | Key ghi cùng transaction nghiệp vụ, request trùng chờ khóa rồi replay. Lệnh gọi dịch vụ ngoài (OTP, thanh toán) dùng `in_progress`: request trùng nhận 409 `IDEMPOTENCY_IN_PROGRESS` và `Retry-After: 1`; quá `api.idempotency.in_progress_timeout_seconds` = 60 thì được chạy lại. |
| Lưu kết quả | 2xx và lỗi do nội dung request (400, 404, 422); không lưu 401, 403, 409, 412, 429, 5xx để retry được đánh giá lại. |

- HM-API-213: post, comment, nhóm, config admin trả `version` và `ETag`; PATCH bắt buộc `If-Match` (thiếu 428, lệch 412). `/me`, notification preferences, prediction không bắt buộc (một chủ sở hữu, ghi sau thắng) nhưng có thì kiểm. GET fixture, config hỗ trợ `If-None-Match` → 304.
- HM-API-214: header `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset` (giây); 429 kèm `Retry-After` và `details {limit_class, retry_after_seconds}`. Đếm ở Redis theo user; chưa đăng nhập theo IP + `installation_id`, không chỉ IP (§20); REST và WS dùng chung bucket. Giá trị lớp auth, otp có thể bị phụ lục bảo mật (Phụ lục C/J) ghi đè.

| Lớp | Áp cho | Mặc định |
|---|---|---|
| auth | login, OTP verify, reset | `ratelimit.auth.per_identifier_per_hour` = 10; `ratelimit.auth.per_ip_device_per_hour` = 30 |
| otp | gửi, gửi lại OTP | `auth.otp.resend_cooldown_seconds` = 60; `auth.otp.max_sends_per_identifier_per_day` = 5 |
| ugc | tạo/sửa post, comment | `ratelimit.ugc_write.per_minute` = 10 |
| soc | reaction, follow, block, mute, membership | `ratelimit.social_toggle.per_minute` = 60 |
| chat | gửi tin, tổng mọi hội thoại | `ratelimit.chat_send.per_10_seconds` = 10; slow mode tính riêng |
| read, srch | GET; search | `ratelimit.read.per_minute` = 300; `ratelimit.search.per_minute` = 30 |
| ai, upl, rep | câu hỏi AI; presign; report, appeal | `ratelimit.ai.per_minute` = 5 (ngoài quota); `ratelimit.upload.per_hour` = 30; `ratelimit.report.per_hour` = 20 |
| adm | admin API | `ratelimit.admin.per_minute` = 300 |

#### F.5 Phạm vi token và upload

| HM-SEC-201 scope | Cấp khi | Được gọi |
|---|---|---|
| (không token) | — | `/auth/*`, `/legal/*`, `GET /config` phần công khai, `GET /app/version-policy` |
| `pending` | `pending_verification` | OTP, logout, `GET /me` tối thiểu, yêu cầu xóa |
| `user` | `active`, `restricted` | API người dùng; quyền theo đối tượng (owner, membership, visibility, chặn, age cohort) kiểm ở domain service; `restricted` bị chặn lệnh ghi theo D.1 |
| `limited.suspended` [ĐÃ CHỐT theo 02, DEC-048] | Đăng nhập khi `suspended` | `GET /me`, moderation notices, appeals, data export, deletion request, logout; không WebSocket |
| `admin` (audience riêng) | Staff đăng nhập portal + MFA (§20) | `/admin/*`; permission RBAC tra DB, cache `cache.staff_permissions.ttl_seconds` = 60 có invalidation |
| `service` | Worker nội bộ | Endpoint nội bộ; webhook xác thực bằng chữ ký provider (§13.4) |

Token chỉ chứa `sub`, `sid`, `scope`, `aud`, `exp`; không chứa tuổi, cohort, role hay permission. Web giữ refresh token trong cookie `HttpOnly; Secure; SameSite`, access token trong bộ nhớ; mobile dùng secure storage. TTL token do phụ lục bảo mật quy định.

| HM-API-215 bước upload | API | Quy tắc (khớp D.5) |
|---|---|---|
| Xin URL | `POST /media/uploads {purpose, mime_type, size_bytes}` | Theo `upload.limits.<purpose>` trả qua `GET /config` (COMM-02): `avatar` ≤ `upload.limits.avatar.max_bytes` = 5 MB, `post_image` ≤ `upload.limits.post_image.max_bytes` = 10 MB; jpeg, png, webp, heic; video theo DEC-017. Tạo media `pending_upload`; presigned PUT có `Content-Type`, `Content-Length` trong chữ ký, hạn `upload.presign_ttl_seconds` = 900 |
| Tải lên | Client → storage | Bucket quarantine, không phải origin CDN; key `quarantine/{media_id}`, không chứa user hay nickname |
| Xác nhận | `POST /media/{id}/complete` | HEAD object, so kích thước, đọc magic bytes → `uploaded` hoặc `rejected` |
| Xử lý | Worker | Scan theo chính sách Phụ lục C/J, xóa EXIF/GPS, re-encode, tạo biến thể; timeout `media.scan.timeout_seconds` = 120, tối đa `media.scan.max_attempts` = 3; kết quả đẩy `media.updated` |
| Gắn | `POST /posts {media_ids}`, `PATCH /me {avatar_media_id}` | HM-COMM-205; avatar cũ → `deleted` |
| Dọn | Job | `ready` chưa gắn quá `upload.orphan_ttl_hours` = 24 và `pending_upload` quá hạn → `expired`, xóa object; gỡ nội dung → purge CDN trong `media.removal.cdn_purge_sla_minutes` = 15 |

#### F.6 Chat: đường gửi, read marker, tín hiệu riêng tư

- HM-CHAT-207: `POST /messages` là contract chuẩn (OpenAPI, test, queue offline); `message.send` qua WebSocket là đường tối ưu khi socket mở, dùng cùng domain service, validation, rate limit và bucket idempotency. REST trả 201 (mới) hoặc 200 (replay), WS trả `message.ack`; mất kết nối trước ack thì gửi lại đường nào cũng nhận cùng `message_id` (AC-CHAT-02). Cùng `client_message_id` nhưng khác conversation hoặc body → 422. Client tự retry tối đa `chat.client.auto_retry_max` = 3; tin ≤ `chat.message.max_chars` = 2000 ký tự.
- HM-CHAT-208: read marker `PUT /conversations/{id}/read {last_read_seq}` hoặc WS `conversation.read`; server lưu `max(cũ, mới)` không vượt `last_seq`; gửi tin tự nâng marker của người gửi; thay đổi phát `conversation.updated` tới kênh `user:` của chính người đó. Unread = tin `visible` của người khác có `seq > last_read_seq`, hiển thị tối đa `chat.unread.display_cap` = 99.
- HM-CHAT-209 [ĐÃ CHỐT theo 02, DEC-009]: read receipt cho người khác, typing, presence nằm sau `feature.chat.read_receipts.enabled`, `feature.chat.typing.enabled`, `feature.chat.presence.enabled`, mặc định OFF; khi OFF server không nhận và không phát frame tương ứng.

#### F.7 Endpoint bổ sung ngoài §18.3

Ký hiệu: quyền `anon`, `pend`, `user`, `lim` (gồm `limited.suspended`); idem `IK` bắt buộc key, `nat` tự nhiên idempotent; trang `cur` cursor, `seq` theo seq; RL theo F.4. Prefix `/api/v1`; endpoint §18.3 giữ tên.

| Method, path | Quyền | Idem | Trang | RL | Mục đích | Phase |
|---|---|---|---|---|---|---|
| POST /auth/otp/verify; POST /auth/otp/resend | anon, pend | nat; IK | — | auth; otp | Xác minh OTP dùng một lần; gửi lại, phản hồi đồng nhất | MVP (DEC-001) |
| POST /auth/social/{provider} | anon | — | — | auth | Apple/Google ID token → phiên | Theo DEC-001 |
| POST /auth/password/forgot, /reset; PUT /me/password | anon; user | IK, nat; nat | — | otp, auth | Quên, đặt lại (thu hồi mọi session), đổi mật khẩu | MVP nếu dùng password |
| GET /me/sessions; DELETE /me/sessions/{id}; DELETE /me/sessions?scope=others\|all | user | nat | — | read; soc | Danh sách phiên, đăng xuất một hoặc tất cả (AC-AUTH-03) | MVP |
| POST, DELETE /me/deletion-request | user, lim | IK; nat | — | rep | Yêu cầu, hủy xóa tài khoản (HM-AUTH-202) | MVP |
| POST /me/data-exports; GET /me/data-exports/{id} | user, lim | IK | — | rep; read | Xuất dữ liệu bất đồng bộ, link hết hạn sau `privacy.export.download_ttl_hours` = 48 | MVP (§19) |
| POST /media/uploads; POST /media/{id}/complete; GET /media/{id} | user | —; nat; — | — | upl; read | Luồng F.5 | MVP |
| PUT, DELETE /users/{id}/follow; GET /users/{id}/followers, /following | user | nat | cur | soc; read | Follow idempotent (§6.2); danh sách theo DEC-005, lọc chặn | MVP |
| GET /me/blocks | user | — | cur | read | Danh sách chặn; bỏ chặn bằng `POST /users/{id}/unblock` (§18.3), lặp lại trả cùng kết quả | MVP |
| PATCH /posts/{id}; PATCH /comments/{id} | tác giả | If-Match | — | ugc | Sửa nội dung (HM-COMM-201); sửa comment chờ Phụ lục E xác nhận | MVP |
| GET /targets/{type}/{id}/reactions | user | — | cur | read | Danh sách người đã like, lọc chặn | MVP |
| GET, PATCH /conversations/{id} | member; owner, admin | —; If-Match | — | read; ugc | Metadata nhóm (§7.2) | MVP |
| GET, POST /conversations/{id}/members | member; owner, admin | —; IK | cur | read; soc | Danh sách; mời (D.7), tối đa `chat.group.max_members` = 100 | MVP |
| POST /conversations/{id}/membership/accept, /decline | người được mời | nat | — | soc | Phản hồi lời mời (CHAT-07) | MVP |
| PATCH, DELETE /conversations/{id}/members/{user_id} | owner, admin; chính mình | nat | — | soc | Đổi role, chuyển owner; xóa thành viên hoặc rời | MVP |
| PUT, DELETE /conversations/{id}/mute; DELETE /conversations/{id} | member | nat | — | soc | `muted_until`; ẩn hội thoại 1:1 (`hidden_at`) | MVP |
| GET /conversations/{id}/messages?after_seq=&before_seq= | member | — | seq | read | Lịch sử, đồng bộ sau reconnect | MVP |
| PUT /conversations/{id}/read | member | nat | — | chat | HM-CHAT-208 | MVP |
| DELETE /messages/{id} | tác giả | nat | — | chat | Thu hồi tin đã gửi | CR-002/CR-012 (chưa duyệt) |
| GET /fixtures/{id}/room | user | — | — | read | Trạng thái phòng, slow mode, số người, hạn chế của tôi; vào/ra = subscribe WS; lịch sử qua messages API | Theo DEC-015 |
| GET /fixtures?status=&from=&to=&competition_id=; GET /fixtures/{id}/events | user | — | cur | read | Lọc lịch; timeline khi provider có quyền (§8.1) | MVP |
| GET /prediction-rules/{version}; GET /me/predictions?status= | user | — | —; cur | read | Rule đã công bố (§9.2); lịch sử dự đoán (PRED-03) | MVP |
| GET /leaderboards?scope=&period=; GET /leaderboards/me | user | — | cur | read | Scope `fixture`, `month`, `season`, `friends`, `all`, chỉ scope được bật (§9.2); `friends` theo G.4 | MVP |
| GET, POST /ai/conversations; DELETE /ai/conversations/{id}; DELETE /ai/conversations | user | —; IK; nat; nat | cur | read; ai | Danh sách, tạo, xóa một hoặc toàn bộ lịch sử (HM-AI-007) | MVP (định nghĩa Phụ lục H/I) |
| GET /ai/conversations/{id}/messages; GET /ai/messages/{id} | chủ | — | cur | read | Lịch sử; trạng thái D.13 | MVP |
| PUT /ai/messages/{id}/feedback; POST /ai/messages/{id}/reports, /regenerate | chủ | nat; IK | — | soc; rep, ai | Hữu ích/không; report (AC-AI-04); regenerate theo flag | MVP |
| POST /notifications/read-all; GET /me/counters | user | nat; — | — | soc; read | Đọc tất cả; badge thông báo và tin chưa đọc (§3.1) | MVP |
| GET, PUT /me/notification-preferences; PUT, DELETE /me/devices/{installation_id} | user | nat | — | read, soc | Phụ lục N (catalog thông báo) N.2, N.4 | MVP |
| GET /search?q=&type= | user | — | cur | srch | Loại theo DEC-054; nhóm riêng tư không xuất hiện (HM-CHAT-104) | MVP |
| GET /me/reports; GET /me/moderation-notices[/{id}] | user; user, lim | — | cur | read | Trạng thái báo cáo của tôi (nếu Phụ lục E có màn); notice (MODR-02) | MVP |
| POST /appeals; GET /appeals/{id} | user, lim | IK; — | — | rep; read | D.10 | MVP |
| GET /legal/documents/current; GET /me/consents; PUT /me/consents/{type} | anon; user | —; nat | — | read | Văn bản hiện hành; ghi, rút consent có version (§20) | MVP |
| GET /config; GET /app/version-policy?platform= | anon, user | — | — | read | Remote config, flag đã đánh giá cho người gọi, upload limits; phiên bản tối thiểu (ETag) | MVP |

Admin: prefix `/api/v1/admin`, audience `admin`, MFA; mọi lệnh ghi bắt buộc Idempotency-Key, `reason_code` và audit (G.7).

| Method, path | Permission | Mục đích |
|---|---|---|
| GET /admin/cases; POST /admin/cases/{id}/assign, /resolve | modr.case.read, modr.case.update | Report queue (§16.2, AC-MODR-01) |
| POST /admin/moderation-actions; POST /admin/moderation-actions/{id}/revoke | modr.action.create, modr.action.revoke | D.9 |
| GET /admin/appeals; POST /admin/appeals/{id}/decide | modr.appeal.decide | D.10 |
| GET /admin/users?q=; GET /admin/users/{id}; POST /admin/users/{id}/sessions/revoke | support.user.read, support.session.revoke | PII che theo role; mỗi lần xem chi tiết có audit |
| GET /admin/content/{type}/{id} | modr.content.read | Tin nhắn riêng chỉ xem khi gắn case, trong `modr.context.messages_window` = 20 tin quanh tin bị báo cáo |
| GET /admin/config; POST /admin/config/changes; POST /admin/config/changes/{id}/approve | config.read, config.request, config.approve | Người duyệt khác người đề xuất (§16.2) |
| POST /admin/prediction-rules, /admin/prediction-rules/{id}/publish; POST /admin/fixtures/{id}/void, /rescore | pred.rule.manage, pred.ops | Theo DEC-025, cần duyệt |
| GET /admin/audit-logs; GET, POST, DELETE /admin/staff/{id}/roles | audit.read; system.role.manage | Việc đọc audit cũng bị audit; không tự cấp role (G.3) |
| GET /admin/jobs/failed; POST /admin/jobs/{id}/retry | ops.jobs | Failed jobs, DLQ (§16.2) |
| POST /admin/wallets/{user_id}/adjustments; POST /webhooks/{provider} | econ.adjust (dual approval); chữ ký provider | V1 (§13.4) |

Change Request (chưa duyệt) CR-010: mute một người dùng (ẩn bài của họ mà không chặn); spec chỉ có mute hội thoại và phòng.

#### F.8 Giao thức WebSocket (mở rộng §7.4, PROMPT 08)

| ID | Chủ đề | Quy tắc |
|---|---|---|
| HM-RT-201 | Xác thực | `wss://{API_DOMAIN}/ws/v1`, không đặt token trong URL; frame đầu `auth {access_token}` trong `rt.auth.timeout_seconds` = 10, nếu không đóng 4401; server trả `auth.ok {user_id, session_id, server_time}`. Scope `pending`, `limited.suspended` bị đóng 4403. |
| HM-RT-202 | Gia hạn, thu hồi | Server gửi `auth.expiring` trước hạn `rt.reauth.lead_seconds` = 60; client gửi `auth.refresh {access_token}` cùng `sub`, quá hạn thì đóng 4401; sau refresh đánh giá lại mọi subscription. Session bị thu hồi → đóng 4401 ngay qua Redis; suspend → 4403. |
| HM-RT-203 | Heartbeat | Client gửi `ping` mỗi `rt.heartbeat.interval_seconds` = 25; im lặng quá `rt.heartbeat.timeout_seconds` = 60 → đóng 4408. Reconnect backoff lũy thừa có full jitter từ `rt.reconnect.base_ms` = 1000 tới `rt.reconnect.max_ms` = 30000. |
| HM-RT-204 | Envelope | Server: `{"type", "v", "event_id" (UUIDv7), "ts", "channel", "seq", "data"}`; client: `{"type", "v", "request_id", "data"}`, trả lời mang `request_id`. `v` theo từng type, server nhận v hiện tại và v−1; schema AsyncAPI có `x-requirements`. |
| HM-RT-205 | Giới hạn | Frame client ≤ `rt.max_frame_bytes` = 16384 byte (vượt → 1009); tối đa `rt.max_connections_per_user` = 5 (kết nối cũ nhất bị đóng 4409) và `rt.max_subscriptions_per_connection` = 50. |
| HM-RT-206 | Kênh | `user:{id}` tự subscribe (thông báo, counters, `conversation.updated`, membership, media, moderation); `conv:{id}` khi mở chat; `room:{id}`; `fixture:{id}`. Kiểm quyền khi subscribe và khi quyền đổi; mất quyền → `subscription.revoked` và ngừng giao ngay (AC-CHAT-03, AC-CHAT-05). |
| HM-RT-207 | Thứ tự, replay | Thứ tự chỉ bảo đảm trong một conversation theo `seq`. `subscribe {channel, last_seq}` → server đọc DB với cùng bộ lọc hiển thị như REST, tối đa `rt.replay.max_messages` = 200, rồi `replay.done`; nhiều hơn → `replay.truncated`, client tải qua REST (M.13.5). Thấy hở `seq` thì chờ `rt.gap.wait_ms` = 2000 rồi subscribe lại; dedupe theo `message_id`. Kênh `user:` không replay: reconnect thì tải lại counters, danh sách qua REST. |
| HM-RT-208 | Fan-out | Node WS subscribe Redis Pub/Sub `rt:{channel}` cho kênh có client cục bộ; node API publish sau commit (ASM-012: một cụm Redis managed cho cache, rate limit, Pub/Sub, §17.2 phase 1). Pub/Sub rơi gói thì phục hồi bằng `seq`; tác dụng phụ bền đi qua outbox (G.6). Redis lỗi: client poll REST mỗi `rt.fallback.poll_interval_seconds` = 15, gửi tin qua REST vẫn chạy. Không Kafka/NATS (§0.2 #9). |
| HM-RT-209 | Backpressure | Hàng đợi gửi mỗi kết nối tối đa `rt.outbound_queue.max_frames` = 500: kênh `room:` tràn thì bỏ frame chat cũ nhất và gửi `replay.truncated`; `conv:`, `user:` tràn thì đóng 1013 để client resume. Gom `message.batch` mỗi `rt.room.batch_interval_ms` (mặc định 0 = tắt; chỉ bật khi load test chứng minh cần). |
| HM-RT-210 | Rate limit | Chung bucket với REST; vi phạm → frame `error` mã `RATE_LIMITED` hoặc `SLOW_MODE_ACTIVE` kèm `retry_after_ms`; lạm dụng lặp lại → đóng 4429. |

| Sự kiện server bổ sung | Kênh | Data, ghi chú |
|---|---|---|
| message.ack | trả lời lệnh | Thêm `seq`, `replayed`; lỗi gửi dùng frame `error` |
| message.created | conv, room | Thêm `seq`, `type` (`text`, `system`), `system_payload` |
| message.deleted | conv, room | `message_id`, `seq`, `reason`; tombstone không kèm nội dung (D.6); `message.updated` không dùng ở MVP vì tin không sửa được |
| conversation.updated | user | `last_seq`, preview, `unread_count`, `muted_until` |
| conversation.member_changed, conversation.state_changed | conv; user bị ảnh hưởng | D.7 |
| room.state, room.presence | room | `fixture_status`, `room_status`, `slow_mode_seconds`; chỉ số đếm, không danh sách người, tối đa mỗi `rt.room.presence_interval_seconds` = 10 |
| room.event, fixture.updated | room; fixture | Thêm `seq` theo fixture; status, score, `data_updated_at`, `stale` (AC-MATCH-04) |
| typing.update, presence.update, conversation.read của người khác | conv | Chỉ khi flag DEC-009 bật |
| moderation.notice, account.status_changed, notification.created, counters.updated, media.updated | user | Không kèm nội dung ngoài mức cần thiết |
| subscription.revoked, replay.done, replay.truncated, server.draining, error | — | `server.draining {reconnect_after_ms}` trước khi node tắt; `error` dùng mã F.3 |

Lệnh client: `auth`, `auth.refresh`, `ping`, `subscribe`, `unsubscribe`, `message.send`, `conversation.read`, `typing.start`, `typing.stop` (flag). Mã đóng: 1000 bình thường; 1001 server tắt; 1009 frame quá lớn; 1011 lỗi nội bộ; 1013 quá tải; 4400 frame sai; 4401 chưa xác thực hoặc token hết hạn, session bị thu hồi; 4403 không được phép; 4408 heartbeat; 4409 vượt số kết nối; 4429 lạm dụng rate limit.
