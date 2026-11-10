# P-N2 · Phụ lục N (phần 2) — Analytics

> Phụ lục chi tiết P-N2 của Hang MU Master Specification v3.1 (kế thừa gói v2.1). Đặc tả chính (chương 00–41) thắng khi có chỗ lệch. Mọi nhãn [CẦN PHÊ DUYỆT] và [ĐỀ XUẤT MẶC ĐỊNH] cũ đã được giải quyết ở chương 02 (APR-001): nội dung không nằm trong bảng "Ghi đè v3.1" dưới đây là ĐÃ CHỐT; phương án nào khác với quyết định ở 02 thì không dùng; giá trị tham số cuối cùng nằm ở 40_Phu_luc_Cau_hinh. Số mục là số riêng của phụ lục này.

## Ghi đè v3.1

| Mục | Bị thay thế | Quy định v3.0 | Chương |
| --- | --- | --- | --- |
| Analytics sự kiện COMM, SRCH | Ghi khi người dùng đồng ý, không phân biệt tuổi | Không ghi T1 của `under_13`, `13_15`; `16_17` tự đồng ý (DEC-043, 22 §22.5) | 12 |
| ANL.3 | Thuộc tính `method` (`email`, `apple`, `google`); `password_reset_*`; `theme_changed` | Chỉ có `phone`; bỏ sự kiện mật khẩu và đổi theme | 21 |
| ANL.4 | Bảng phương án công cụ | Chốt phương án (a): first-party + Metabase | 21 |
| ANL.5 | Câu về minor và 16–17 | Không ghi T1 cho người dưới 16 tuổi; 16–17 tuổi tự đồng ý (APR-002, 22.5) | 21 |
| ANL.3 | `paywall_viewed`, `purchase_*`, `refund` | [V1], không có trong MVP | 21 |

---


Từ điển này hợp nhất sự kiện §21 và sự kiện mới (`+`) của Phụ lục UX thành một schema giả danh, không chứa nội dung chat/AI, có gate consent, làm chuẩn cho AC-ANL-01 [ĐÃ CHỐT trừ ô ghi khác].

#### ANL.1. Tầng dữ liệu và envelope

- HM-ANL-501: T0 = bộ đếm gộp phía server, không user/device ID, không cần consent (việc coi là dữ liệu không định danh cần luật sư xác nhận); T1 = sự kiện giả danh, chỉ gửi khi có consent `analytics`. Log bảo mật và audit không phải analytics (J.9).
- HM-ANL-502: envelope T1 gồm `event_id` (UUID, dedupe), `event_name`, `schema_version`, `occurred_at` (client, tham khảo), `received_at` (server, chuẩn), `analytics_id`, `session_id`, `platform`, `app_version`, `os_major`, `screen_id`. Cấm user_id, email, SĐT, nickname, IP (chỉ dùng rate limit rồi bỏ), IDFA/AAID, fingerprint, văn bản tự do, ID nội dung do user tạo (post, comment, conversation, message); chỉ cho ID không cá nhân (fixture_id, rule_version). Server áp schema allowlist, bỏ thuộc tính lạ; loại tài khoản synthetic (M.3).

#### ANL.2. Định danh giả danh

HM-ANL-503: `analytics_id` là UUIDv4 ngẫu nhiên trong `analytics_identities` (schema riêng, role Analyst không đọc được), tạo khi user đồng ý; server gắn vào sự kiện theo session, client không gửi user_id. Đồng ý lại sau khi rút → ID mới. Xóa tài khoản hoặc rút consent → xóa mapping và mọi sự kiện của ID đó (HM-PRIV-510, HM-PRIV-512). `session_id` ngẫu nhiên, đổi sau `anl.session.idle_timeout_minutes` không hoạt động. Trước đăng nhập chỉ có T0.

#### ANL.3. Từ điển sự kiện MVP

Cột Lưu: T1 = sự kiện thô giữ `anl.raw_events.retention_days` (đủ so cùng kỳ mùa trước) rồi chỉ còn bảng gộp; "Gộp" = bảng không định danh, rà soát hằng năm.

| Sự kiện | Trigger | Thuộc tính ngoài envelope | PII | Consent | Lưu |
|---|---|---|---|---|---|
| signup_started, otp_requested, otp_verified, age_gate_completed, signup_completed, profile_completed | Server, từng bước | method (email, phone, apple, google), result (enum); age gate: passed/blocked, không ngày sinh | Không (T0) | Không | Gộp |
| login_completed, password_reset_requested, password_reset_completed, session_revoked | Server | method, reason | Không (T0) | Không | Gộp |
| report_submitted, block_created, block_removed, appeal_submitted, moderation_notice_viewed, account_status_viewed | Server | reason_code, target_type, action_type | Không (T0, bảo vệ reporter) | Không | Gộp |
| moderation_action [SỬA LỖI TÀI LIỆU: §21 xếp vào analytics] | Tổng hợp từ `moderation_actions`, không phát sự kiện | action, reason_code, severity, time_to_action | Không | Không | Gộp |
| privacy_updated, consent_withdrawn, terms_accepted, data_export_requested, account_delete_requested, ai_history_deleted | Server; bản gốc ở `user_consents`, audit | field, consent_type, doc_version | Không (T0) | Không | Gộp |
| deeplink_failed, force_update_shown, maintenance_shown | Server | route_pattern, app_version | Không (T0) | Không | Gộp |
| app_opened, screen_viewed | Client | screen_id, entry (organic, push, deeplink) | Giả danh | analytics | T1 |
| profile_updated, profile_viewed, theme_changed | Client | fields_count, is_self, theme | Giả danh | analytics | T1 |
| feed_viewed, post_created, post_edited, comment_created, reaction_added, follow_created | Server xác nhận; feed_viewed: client | filter, has_media, media_count, depth, target_type, source | Giả danh | analytics | T1 |
| search_submitted | Client | type, result_count; không gửi chuỗi tìm | Giả danh | analytics | T1 |
| conversation_started, message_sent, message_request_actioned, group_created, group_updated, member_invited, member_removed | Server | conversation_type (dm, group, request), action; không nội dung, không người nhận | Giả danh | analytics | T1 |
| room_joined | Server | fixture_id, match_status | Giả danh | analytics | T1 |
| fixture_list_viewed, prediction_viewed, prediction_submitted, prediction_edited, result_viewed, leaderboard_viewed, prediction_scored | Client; submitted, scored: server | fixture_id, is_edit, scope, rule_version, points; không tỷ số dự đoán | Giả danh | analytics | T1 |
| ai_question_sent, ai_answer_completed, citation_opened, answer_reported | Server | intent (enum bước phân loại §10.3), latency_ms, citation_count, outcome (answered, refused, no_source), source_domain, reason; không câu hỏi, câu trả lời | Giả danh | analytics | T1 |
| notification_opened, noti_pref_changed, push_prompt_shown, push_permission_result, home_cta_tapped, support_contact_opened | Client | category, enabled, granted, cta | Giả danh | analytics | T1 |
| paywall_viewed, purchase_started, purchase_completed, refund | Ngoài MVP; định nghĩa khi DEC-006, DEC-007 được duyệt; số liệu mua lấy từ ledger/provider | — | — | — | — |

#### ANL.4. Công cụ — DEC-043 [ĐÃ CHỐT theo 02]

| Phương án | Trade-off |
|---|---|
| (a) First-party (khuyến nghị): `POST /api/v1/analytics/events` (batch ≤ `anl.ingest.max_batch_events`) → bảng PostgreSQL phân vùng theo tháng ở schema riêng → Metabase hoặc Grafana | Dùng stack Phase 1 (§17.2), dữ liệu cùng vùng DB chính (DEC-023), không SDK bên thứ ba, consent kiểm ở server; phải tự viết funnel, retention bằng SQL |
| (b) Self-host công cụ product analytics (PostHog, Matomo…) | Có sẵn UI funnel; một số bản self-host kéo theo ClickHouse, Kafka (cần kiểm chứng) — trái §0.2 #9 khi chưa có số đo |
| (c) SaaS (Firebase/GA4, Amplitude, Mixpanel…) | Nhanh, nhiều tính năng; chuyển dữ liệu xuyên biên giới (K-VN-15), SDK thu định danh thiết bị, phải khai privacy label (K-PF-11), có thể vướng K-VN-03; giá theo lượng event chưa có báo giá |

#### ANL.5. Opt-out

HM-ANL-504: consent `analytics` là opt-in, không tick sẵn (HM-LEGAL-008); công tắc ở PRIV-03 là cơ chế opt-out: client ngừng gửi ngay, server kiểm consent lúc ingest và bỏ T1 của user không còn consent (không tin client), purge theo HM-PRIV-512. Không chọn "bật sẵn, cho tắt" vì K-VN-14 trích Luật 91 "Sự im lặng hoặc không phản hồi không được coi là sự đồng ý" — áp dụng cho analytics cần luật sư xác nhận; T0 vẫn đo funnel tổng. Công tắc này là tùy chọn "không theo dõi" của K-VN-17. Minor như người lớn; hiệu lực đồng ý của 16–17 cần luật sư xác nhận.

#### ANL.6. Acceptance criteria

| ID | Given / When | Then |
|---|---|---|
| AC-ANL-51 | User chưa đồng ý / chạy hành trình M.12 | 0 sự kiện T1 ở sink; bộ đếm T0 tăng đúng |
| AC-ANL-52 | Payload có thuộc tính ngoài schema, chuỗi tự do, email/SĐT | Thuộc tính bị bỏ hoặc 422; metric "bị loại" tăng |
| AC-ANL-53 | Xóa tài khoản hoặc rút consent | Mapping và sự kiện của `analytics_id` bị xóa trong hạn HM-PRIV-510, HM-PRIV-512 |
| AC-ANL-54 | Quét schema và mẫu dữ liệu ở sink | Không có IP, user_id, nội dung chat/AI, chuỗi tìm kiếm |
