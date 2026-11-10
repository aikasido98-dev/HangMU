# 21. Analytics và chỉ số sản phẩm (ANL)

## 21.1. Mục tiêu, phạm vi MVP, quyết định liên quan

Đo ba trụ cột (01 §1.2) và sức khỏe an toàn mà không thu nội dung chat, câu hỏi AI hay chuỗi tìm kiếm. Analytics là first-party, lưu tại Việt Nam, và chỉ ghi sự kiện gắn với người dùng khi người đó đồng ý.

- **Quyết định áp dụng:** DEC-043, DEC-012, DEC-023.
- **Quy định pháp lý:** Luật 91/2025 Đ29 k3 (tùy chọn không theo dõi); NĐ 356 Đ4 k1 điểm l (dữ liệu hành vi là dữ liệu nhạy cảm).
- **Ngoài MVP:** sự kiện mua hàng (V1, sau Giấy phép), creator analytics (ngoài phạm vi), SDK analytics bên thứ ba (không dùng).

## 21.2. Yêu cầu

| ID | Yêu cầu | Nguồn |
| --- | --- | --- |
| HM-ANL-501 | Hai tầng dữ liệu:<br>- **T0:** bộ đếm gộp phía server, không có user ID hay device ID, không cần đồng ý;<br>- **T1:** sự kiện giả danh, chỉ ghi khi có đồng ý `analytics`.<br>Log bảo mật và audit không phải analytics | P-N2 ANL.1, HM-PRIV-516 |
| HM-ANL-502 | Envelope T1: `event_id` (UUID, dedupe), `event_name`, `schema_version`, `occurred_at` (thời điểm client, chỉ tham khảo), `received_at` (thời điểm server, chuẩn), `analytics_id`, `session_id`, `platform`, `app_version`, `os_major`, `screen_id`.<br>Cấm: user_id, số điện thoại, nickname, IP (chỉ dùng cho rate limit rồi bỏ), IDFA/AAID, fingerprint, văn bản tự do, ID của nội dung người dùng tạo (bài, bình luận, hội thoại, tin nhắn).<br>Server áp danh sách thuộc tính cho phép và bỏ thuộc tính lạ | P-N2 |
| HM-ANL-503 | `analytics_id`:<br>- là UUIDv4 ngẫu nhiên, lưu trong `analytics_identities` ở schema riêng; role Analyst không đọc được bảng này;<br>- tạo khi người dùng đồng ý; server gắn vào sự kiện theo phiên, client không gửi user_id;<br>- đồng ý lại sau khi đã rút thì nhận ID mới;<br>- rút đồng ý hoặc xóa tài khoản: xóa mapping và mọi sự kiện của ID đó trong 15 ngày | P-N2 ANL.2, 20_PRIV |
| HM-ANL-504 | Đồng ý `analytics` là opt-in, không tick sẵn. Công tắc ở PRIV-03 là tùy chọn "không theo dõi": client ngừng gửi ngay; server kiểm tra đồng ý lúc nhận, không tin client | P-N2 ANL.5, DEC-043 |
| HM-ANL-505 | Ingest: `POST /api/v1/analytics/events`, mỗi batch tối đa `anl.ingest.max_batch_events = 50` sự kiện. Lưu vào bảng PostgreSQL phân vùng theo tháng ở schema `analytics`. Dashboard dùng Metabase OSS tự host (chỉ đọc qua role `analyst`) | DEC-043 |
| HM-ANL-506 | Mỗi T1 giữ `anl.raw_events.retention_days = 400` ngày, sau đó chỉ còn bảng gộp. Bảng gộp không định danh, rà soát hằng năm | P-N2, 20_PRIV |
| HM-ANL-507 | T0 cung cấp số liệu cho báo cáo ngưỡng pháp lý (HM-LEGAL-016): người dùng hoạt động trong tháng và số phiên mở app trong tháng. Hai số này tính từ bảng `sessions` và log vận hành, không từ T1 | DEC-022 |
| HM-ANL-509 | Người dưới 16 tuổi (APR-002): không bao giờ ghi T1, kể cả khi phụ huynh đồng ý; server bỏ mọi batch của tài khoản `under_13` và `13_15`. Người 16–17 tuổi chỉ ghi khi chính họ đồng ý `analytics` | 22.5 |
| HM-ANL-508 | Loại tài khoản tổng hợp (seed, test, tài khoản review store) khỏi mọi chỉ số bằng cờ `users.is_synthetic` | P-M |

## 21.3. Từ điển sự kiện MVP

Tên sự kiện dùng `snake_case`. Chương sở hữu là nơi phát sinh trigger.

| Sự kiện | Tầng | Trigger (chương) | Thuộc tính ngoài envelope |
| --- | --- | --- | --- |
| `signup_started`, `otp_requested`, `otp_verified`, `age_gate_completed`, `consents_completed`, `signup_completed`, `profile_completed` | T0 | Server (10, 11) | `result` (enum); age gate chỉ có `passed`/`blocked`, không ngày sinh |
| `login_completed`, `session_revoked` | T0 | Server (10) | `reason` |
| `report_submitted`, `block_created`, `block_removed`, `appeal_submitted`, `moderation_notice_viewed` | T0 | Server (18) | `reason_code`, `target_type`, `action_type` |
| `moderation_action` | T0 | Tổng hợp từ `moderation_actions`, không phát sự kiện | `action`, `reason_code`, `severity`, `time_to_action_minutes` |
| `consent_changed`, `data_export_requested`, `account_delete_requested`, `ai_history_deleted` | T0 | Server (20, 16) | `consent_type`, `doc_version` |
| `deeplink_failed`, `force_update_shown`, `maintenance_shown` | T0 | Server (01) | `route_pattern`, `app_version` |
| `app_opened`, `screen_viewed` | T1 | Client | `screen_id`, `entry` (`organic`, `push`, `deeplink`) |
| `profile_viewed`, `profile_updated` | T1 | Client, server (11) | `is_self`, `fields_count` |
| `feed_viewed`, `post_created`, `post_edited`, `comment_created`, `reaction_added`, `follow_created`, `share_tapped` | T1 | Client và server (12, 11) | `filter`, `has_media`, `media_count`, `depth`, `target_type` |
| `search_submitted` | T1 | Client (12) | `type`, `result_count` (không gửi chuỗi tìm kiếm) |
| `conversation_started`, `message_sent`, `message_request_actioned`, `group_created`, `member_invited`, `member_removed` | T1 | Server (13) | `conversation_type` (`dm`, `group`, `request`), `action`; không nội dung, không người nhận |
| `room_joined`, `room_message_sent` | T1 | Server (13) | `fixture_id`, `match_status` |
| `fixture_list_viewed`, `fixture_viewed` | T1 | Client (14) | `fixture_id`, `status` |
| `prediction_viewed`, `prediction_submitted`, `prediction_edited`, `result_viewed`, `leaderboard_viewed`, `prediction_scored` | T1 | Client; `submitted` và `scored` từ server (15) | `fixture_id`, `is_edit`, `scope`, `rule_version`, `points`; không tỷ số dự đoán |
| `ai_question_sent`, `ai_answer_completed`, `citation_opened`, `answer_reported` | T1 | Server (16) | `mode`, `latency_ms`, `citation_count`, `outcome` (`answered`, `refused`, `no_source`, `error`), `reason`; không câu hỏi, không câu trả lời |
| `notification_opened`, `noti_pref_changed`, `push_prompt_shown`, `push_permission_result` | T1 | Client (17) | `category`, `enabled`, `granted` |

Thêm sự kiện mới cần sửa chương này và schema allowlist cùng một PR. Tech Lead duyệt PR đó.

## 21.4. Chỉ số

| Chỉ số | Định nghĩa | Nguồn |
| --- | --- | --- |
| MAU (pháp lý) | Số user khác nhau có ít nhất 1 phiên `last_seen_at` trong tháng dương lịch (giờ Việt Nam), loại tài khoản tổng hợp | T0 (`sessions`) |
| Lượt truy cập (pháp lý) | Số phiên mở app trong tháng; phiên mới khi không hoạt động quá `anl.session.idle_timeout_minutes = 30` | T0 |
| DAU/WAU | Như MAU theo ngày và tuần | T0 |
| Retention D1/D7/D30 | Tỷ lệ user mới của ngày D0 quay lại vào ngày D1/D7/D30 | T0 (cohort gộp) |
| Tham gia cộng đồng | Bài, bình luận, tin nhắn trên mỗi user hoạt động mỗi ngày | T0 (đếm server) |
| Tham gia dự đoán | Tỷ lệ user hoạt động trong tuần có trận MU mà có ít nhất 1 dự đoán; tỷ lệ dự đoán lặp lại ở trận tiếp theo | T0 |
| AI | User AI hoạt động; tỷ lệ `answered`; độ phủ trích dẫn (câu trả lời dữ kiện có ≥ 1 nguồn); chi phí trên mỗi câu trả lời (16_AI) | T0 và log gateway |
| An toàn | Số báo cáo trên 1.000 user hoạt động; thời gian tới hành động p50/p95 theo mức độ; tỷ lệ kháng nghị được chấp nhận | T0 |
| Funnel chi tiết | Theo màn, theo bước | T1 (chỉ user đồng ý) |

Dashboard trong Metabase gồm 4 trang: Tổng quan và ngưỡng pháp lý; Cộng đồng và Match Room; Dự đoán; AI và chi phí; An toàn. Dashboard chỉ đọc bảng gộp và T1.

## 21.5. API và dữ liệu

| Method, path | Quyền | Mục đích |
| --- | --- | --- |
| POST /analytics/events | user (có đồng ý `analytics`) | Nhận batch T1. Server bỏ toàn bộ batch, không báo lỗi cho client, nếu user không còn đồng ý. Trả `202` |

| Bảng (schema `analytics`) | Cột chính |
| --- | --- |
| `analytics_identities` | `user_id`, `analytics_id`, `created_at` (role Analyst không đọc được) |
| `events_raw_YYYYMM` | envelope ở HM-ANL-502 kèm `props jsonb` (đã lọc theo allowlist) |
| `agg_daily_*` | Bảng gộp theo ngày cho từng chỉ số ở 21.4 |
| `event_schemas` | `event_name`, `schema_version`, `allowed_props jsonb` |

## 21.6. Cấu hình

| Key | Giá trị |
| --- | --- |
| `anl.ingest.max_batch_events` | 50 |
| `anl.raw_events.retention_days` | 400 |
| `anl.session.idle_timeout_minutes` | 30 |
| `anl.client.flush_interval_seconds` (mới) | 30 |
| `anl.client.max_queue_events` (mới) | 500 (quá thì bỏ sự kiện cũ nhất) |

## 21.7. Acceptance criteria và test case

| AC | Given / When / Then |
| --- | --- |
| AC-ANL-01 | Given user đã đồng ý, When đi hành trình chuẩn (đăng ký → đăng bài → dự đoán → hỏi AI), Then mỗi bước có đúng một sự kiện T1 với `event_id` duy nhất; gửi lại batch không tạo bản ghi trùng |
| AC-ANL-51 | Given user chưa đồng ý, When đi cùng hành trình, Then không có sự kiện T1 nào ở sink; bộ đếm T0 vẫn tăng đúng |
| AC-ANL-52 | Given payload có thuộc tính ngoài allowlist, chuỗi tự do hoặc số điện thoại, Then thuộc tính đó bị bỏ; metric "bị loại" tăng |
| AC-ANL-53 | Given user rút đồng ý hoặc xóa tài khoản, Then mapping và mọi sự kiện của `analytics_id` bị xóa trong 15 ngày |
| AC-ANL-54 | Quét schema và mẫu dữ liệu ở sink: không có IP, user_id, nội dung chat/AI, chuỗi tìm kiếm |
| AC-ANL-55 | MAU pháp lý và lượt truy cập trên dashboard khớp với truy vấn đối soát trực tiếp trên `sessions` (sai số 0) |

| TC | Kiểm tra |
| --- | --- |
| TC-ANL-001 | Client gửi sự kiện khi đồng ý đã bị rút ở server (client chưa đồng bộ) → server bỏ batch, trả 202 |
| TC-ANL-002 | Tài khoản `is_synthetic` không xuất hiện trong mọi bảng gộp |
| TC-ANL-003 | Role `analyst` không SELECT được `analytics_identities`, schema `public`, schema `legal` |
| TC-ANL-004 | Batch 51 sự kiện → `413 PAYLOAD_TOO_LARGE` |

## 21.8. Ghi đè phụ lục

| Phụ lục | Mục | Bị thay thế | Quy định v3.0 |
| --- | --- | --- | --- |
| P-N2 | ANL.3 | Thuộc tính `method` (`email`, `apple`, `google`); `password_reset_*`; `theme_changed` | Chỉ có `phone`; bỏ sự kiện mật khẩu và đổi theme |
| P-N2 | ANL.4 | Bảng phương án công cụ | Chốt phương án (a): first-party + Metabase |
| P-N2 | ANL.5 | Câu về minor và 16–17 | Không ghi T1 cho người dưới 16 tuổi; 16–17 tuổi tự đồng ý (APR-002, 22.5) |
| P-N2 | ANL.3 | `paywall_viewed`, `purchase_*`, `refund` | [V1], không có trong MVP |
| §21 (v2.0) | Monetization funnel | — | [V1] |
