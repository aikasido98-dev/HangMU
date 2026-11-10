# 17. Thông báo (NOTI)

## 17.1. Mục tiêu, phạm vi MVP, quyết định liên quan

NOTI báo cho người dùng những thay đổi liên quan trực tiếp tới họ qua trung tâm thông báo trong app (NOTI-01) và push. Không spam, không marketing (01 §1.4 nguyên tắc 3). Chương này sở hữu: catalog loại thông báo (chương khác chỉ phát sự kiện miền), pipeline gửi (dedupe, gom, kiểm điều kiện lúc gửi, trần tần suất, retry), push token, tùy chọn, trung tâm thông báo, bộ đếm chưa đọc, màn NOTI-01…04.

| MVP | Ngoài MVP |
| --- | --- |
| Trung tâm thông báo giữ 90 ngày; push FCM cho Android và iOS (APNs qua FCM); catalog 21 loại, 5 nhóm (social, chat, prediction, safety, security); gom, dedupe, trần 10 push/giờ trừ security; tùy chọn push theo nhóm, safety và security không tắt được | [V1] thông báo sự kiện trận và chuông "Theo dõi trận"; [V1] giờ yên lặng; [V1] thông báo quiz, huy hiệu, Fan Squad, AI premium. Không bao giờ: marketing, khuyến mãi, gợi ý nội dung, thông báo do AI gửi |

Quyết định: DEC-054 (catalog MVP, không sự kiện trận, không giờ yên lặng), DEC-016 (chuông trên app bar, push mở thẳng màn), DEC-018 (APR-002: mọi lứa tuổi, người dưới 18 tuổi theo chương 22), DEC-019 (chặn có hiệu lực ở push và thông báo), DEC-023 (payload chỉ route, ID, loại), DEC-047 (không lộ tin nhắn), DEC-048 (suspended chỉ xem thông báo), DEC-012, DEC-013, DEC-020, DEC-026, DEC-032, DEC-045.

## 17.2. Yêu cầu

| ID | Yêu cầu | Nguồn |
| --- | --- | --- |
| HM-NOTI-101 | NOTI-01 gom theo đối tượng ("{a} và {n} người khác…"); tin nhắn chat không vào trung tâm; chạm mục thì đánh dấu đã đọc và mở route | v2.0 §3, §15; P-E §E.9.7 |
| HM-NOTI-102 | Giờ yên lặng tùy chọn cho người lớn: **[V1]** | P-E §E.9.7; DEC-054 |
| HM-NOTI-211 | Người dưới 18 tuổi (APR-002): server không gửi push trong khung `minr.push.quiet_start = 22:00` – `minr.push.quiet_end = 07:00` giờ Việt Nam, trừ nhóm security; thông báo vẫn vào trung tâm; push bị bỏ, không gửi bù. Nhóm tuổi đọc lúc gửi | 22.5 |
| HM-NOTI-212 | Thông báo cho phụ huynh (22.3 HM-MINR-106) đi qua SMS giao dịch của 10_AUTH, không qua push, không vào trung tâm của trẻ: `guardian.child_created`, `guardian.consent_changed`, `guardian.child_restricted`, `guardian.child_deletion`, `guardian.child_safety_case` (không kèm chi tiết vụ việc), `guardian.link_changed` (đổi hoặc hủy liên kết phụ huynh, 19_ADM) | 22 |
| HM-NOTI-201 | Điều kiện nhận (quyền xem, chặn, membership, trạng thái tài khoản) kiểm lại lúc gửi và lúc mở, không chỉ lúc tạo | v2.0 §15; P-D2 §D.12 |
| HM-NOTI-202 | Chỉ có các loại ở 17.3.1; mỗi loại có nhóm, kênh, mặc định, dedupe key, cách gom, mẫu, chương sở hữu trigger. Thêm loại qua CR | DEC-054; P-N3 §N.6 |
| HM-NOTI-203 | Một sự kiện nguồn sinh tối đa 1 mục trung tâm và 1 push mỗi thiết bị cho mỗi người nhận, kể cả khi giao lại hoặc worker chạy lại | v2.0 §15; AC-NOTI-01 |
| HM-NOTI-204 | Payload push chỉ có route, ID, loại, khóa chuỗi hiển thị; không nickname, nội dung, tên đội, tỷ số, số liệu cá nhân | DEC-023, DEC-047 |
| HM-NOTI-205 | Push qua FCM HTTP v1 cho Android và iOS; iOS qua APNs bằng APNs auth key nạp vào dự án Firebase | P-N3 §N.6; P-L §L.2 ADR-008 |
| HM-NOTI-206 | Push token theo `installation_id`: đăng ký sau đăng nhập và có quyền OS; cập nhật khi đổi; vô hiệu khi đăng xuất, phiên bị thu hồi, provider báo hỏng, quá cũ, xóa tài khoản | P-N3 §N.6 |
| HM-NOTI-207 | Mục trung tâm hết hạn sau `noti.inapp.retention_days = 90` ngày | P-N3 §N.6 |
| HM-NOTI-208 | Tùy chọn push theo nhóm; safety và security luôn bật; trung tâm luôn nhận mọi loại có kênh trung tâm | v2.0 §15 |
| HM-NOTI-209 | Tối đa `noti.push.max_per_hour = 10` push/60 phút trượt/người nhận, trừ security; vượt thì không push, mục vẫn vào trung tâm | P-N3 §N.6 |
| HM-NOTI-210 | Retry có backoff, tối đa `noti.push.max_attempts = 3`; mỗi loại có TTL, quá TTL không gửi | v2.0 §15; P-D2 §D.12 |
| HM-NOTI-211 | Mở thông báo luôn qua router deep link và API kiểm lại quyền; không dùng dữ liệu từ payload (HM-NAV-006, HM-NAV-008) | v2.0 §15; AC-NOTI-03 |
| HM-NOTI-212 | Xin quyền push theo 01 §1.6.3 qua NOTI-03 trước hộp thoại OS; app dùng đầy đủ khi không bật push | 01 §1.6.3; P-K K-PF-10 |
| HM-NOTI-213 | Khi có quan hệ chặn, thông báo do bên kia gây ra bị ẩn khỏi trung tâm và bộ đếm; push đang chờ bị hủy | DEC-019; P-C §C.2.2 |
| HM-NOTI-214 | Trạng thái tài khoản quyết định loại được nhận (17.3.2 bước E1) | P-D1 §D.1; DEC-048; DEC-012 |
| HM-NOTI-215 | Kill switch `ops.noti.push.enabled` dừng mọi push trong ≤ 60 giây; trung tâm vẫn chạy | P-L §L.6 |
| HM-NOTI-216 | Không gửi cho chính actor; không có thông báo marketing hay gợi ý | v2.0 §15 |
| HM-NOTI-217 | Bộ đếm chưa đọc bằng đúng số mục chưa đọc NOTI-01 hiển thị; đánh dấu đã đọc idempotent, chỉ chủ sở hữu | AC-NOTI-04 |
| HM-NOTI-218 | App ở foreground không hiện banner hệ thống; đăng xuất xóa thông báo trên khay hệ thống | Mới (ASM-276) |
| HM-NOTI-219 | Không có thông báo do AI gửi; quota AI hiện trong màn AI (16_AI) | P-N3 §N.6 |

## 17.3. Quy tắc nghiệp vụ

### 17.3.1. Catalog MVP

Người nhận không bao giờ là actor. Ngày `yyyymmdd` theo giờ Việt Nam. "Bắt buộc" = không có công tắc. Dedupe key duy nhất theo người nhận. Kênh: P = push, T = trung tâm.

| # | Loại | Nhóm | Trigger (chương) | Người nhận | Kênh | Push mặc định | Dedupe key | Gom (`aggregation_key`) | Route |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `social.comment` | social | `comment.created` cấp 1 (12_COMM) | Tác giả bài | P+T | Bật | `comment:{comment_id}` | `social.comment:{post_id}`, cửa sổ `noti.aggregate.window_minutes = 15` | `/post/{post_id}/c/{comment_id}` |
| 2 | `social.reply` | social | `comment.created` trả lời (12_COMM) | Tác giả bình luận cha | P+T | Bật | `comment:{comment_id}` | `social.reply:{parent_comment_id}`, 15 phút | `/post/{post_id}/c/{comment_id}` |
| 3 | `social.mention` | social | `comment.created`, `post.published`, `post.updated` có mention mới (12_COMM) | Người được nhắc | P+T | Bật | `mention:{content_type}:{content_id}:{user_id}` | Không | Bài hoặc bình luận |
| 4 | `social.reaction` | social | `reaction.created` Like bài/bình luận (12_COMM) | Tác giả | T | — | `reaction:{target_type}:{target_id}:{actor_id}:{yyyymmdd}` | `social.reaction:{target_type}:{target_id}:{yyyymmdd}` | Nội dung |
| 5 | `social.follow` | social | `follow.created` (11_PROF) | Người được theo dõi | T | — | `follow:{followee_id}:{actor_id}:{yyyymmdd}` | `social.follow:{yyyymmdd}` | 1 actor: `/u/{actor_id}`; nhiều: `/u/{recipient_id}/followers` |
| 6 | `chat.message` | chat | `message.created`, `type = text` (13_CHAT) | Thành viên `active` khác người gửi | P | Bật | `message:{message_id}` | Theo hội thoại, `noti.chat.aggregate_window_seconds = 60` (17.3.3) | `/messages/{conversation_id}` |
| 7 | `chat.request` | chat | `conversation.member_changed` sang trạng thái được mời: lời mời 1:1 hoặc mời vào nhóm (13_CHAT) | Người được mời | P+T | Bật | `chat.request:{conversation_id}:{user_id}` | Không | `/messages/{conversation_id}` (CHAT-07) |
| 8 | `prediction.reminder` | prediction_reminder | Job lúc deadline − `noti.pred.reminder_before_minutes = 60` phút (deadline từ 15_PRED) | Người bật nhắc, chưa có dự đoán active, trận đang mở | P | Tắt (opt-in) | `pred.reminder:{fixture_id}:{user_id}` | Không | `/match/{fixture_id}/predict` |
| 9 | `prediction.result` | prediction | `prediction.scored` (15_PRED) | Người có dự đoán được chấm | P+T | Bật | `pred.result:{prediction_id}:{result_revision}` | Không | `/match/{fixture_id}` |
| 10 | `prediction.voided` | prediction | `prediction.voided` (15_PRED) | Người có dự đoán bị void | P+T | Bật | `pred.voided:{prediction_id}` | Không | `/match/{fixture_id}` |
| 11 | `prediction.kickoff_changed` | prediction | `prediction.kickoff_changed`, chỉ phát khi lệch ≥ `pred.kickoff_change.notify_threshold_minutes = 15` (15_PRED) | Người có dự đoán active | P+T | Bật | `pred.kickoff:{fixture_id}:{kickoff_change_id}` | `prediction.kickoff_changed:{fixture_id}` (mục chưa đọc được thay bằng lần mới nhất) | `/match/{fixture_id}` |
| 12 | `safety.moderation_notice` | safety | `moderation.action_applied` có notice (18_MODR) | Người bị xử lý | P+T | Bắt buộc | `modr.notice:{notice_id}` | Không | `/moderation/{notice_id}` |
| 13 | `safety.appeal_decided` | safety | `appeal.decided` (18_MODR) | Người kháng nghị | P+T | Bắt buộc | `appeal:{appeal_id}:{status}` | Không | `/moderation/{notice_id}` |
| 14 | `safety.report_resolved` | safety | `report.resolved` (18_MODR) | Người báo cáo | T | — | `report:{report_id}:{outcome}` | Không | Không route |
| 15 | `safety.premod_overdue` | safety | `premod.overdue`: bài chờ duyệt quá `modr.premod.max_pending_hours = 24` (18_MODR, DEC-020) | Tác giả | P+T | Bắt buộc | `premod.overdue:{post_id}` | Không | `/post/{post_id}` |
| 16 | `security.new_device_login` | security | `session.created`, `new_installation = true` (10_AUTH) | Chủ tài khoản; push tới các thiết bị khác thiết bị mới | P+T | Bắt buộc | `sec:new_device:{session_id}` | Không | `/settings/sessions` |
| 17 | `security.sessions_revoked` | security | `session.revoked` không do chính người dùng khởi tạo: staff, refresh reuse, số bị tái cấp (10_AUTH) | Chủ tài khoản | P+T | Bắt buộc | `sec:revoked:{revocation_id}` | Không | `/settings/sessions` |
| 18 | `security.phone_changed` | security | `user.phone_changed` (10_AUTH) | Chủ tài khoản | P+T | Bắt buộc | `sec:phone:{change_id}` | Không | `/settings` |
| 19 | `security.deletion_requested` | security | `user.deletion_requested` (20_PRIV) | Chủ tài khoản | P+T | Bắt buộc | `sec:del:{request_id}:requested` | Không | `/settings` |
| 20 | `security.deletion_cancelled` | security | `user.deletion_cancelled` (20_PRIV) | Chủ tài khoản | P+T | Bắt buộc | `sec:del:{request_id}:cancelled` | Không | `/settings` |
| 21 | `security.data_export_ready` | security | `data_export.ready` (20_PRIV) | Người yêu cầu | P+T | Bắt buộc | `export:{export_id}` | Không | `/settings/privacy` |

Ưu tiên và TTL push: `chat.message`, `security.*` dùng FCM `HIGH` / APNs 10; còn lại `NORMAL` / 5. TTL: `chat.message` = `noti.push.ttl_chat_seconds = 3600` (mới); `prediction.reminder` tới deadline; `prediction.kickoff_changed` tới giờ bóng lăn mới; còn lại `noti.push.ttl_default_seconds = 86400` (mới).

Quy tắc riêng:
1. Một bình luận sinh tối đa một thông báo cho mỗi người nhận, ưu tiên `social.mention` > `social.reply` > `social.comment`.
2. `social.mention` chỉ tính mention mới thêm khi tạo hoặc sửa; mention giữa hai người có quan hệ chặn không sinh thông báo.
3. `social.reaction`, `social.follow` chỉ vào trung tâm; bỏ Like, bỏ theo dõi không xóa mục đã tạo.
4. `chat.message` không gửi khi: người nhận mute hội thoại (`muted_until > now()`, 13_CHAT); hội thoại còn là lời mời (chỉ có `chat.request`); tin hệ thống. Push không bao giờ có nội dung tin.
5. `prediction.reminder` chỉ gửi khi `feature.pred.enabled = true`, trận còn mở và người nhận chưa dự đoán; deadline đổi thì lên lịch lại (`prediction.deadline_changed`); tối đa một lần mỗi trận.
6. `prediction.result`: lần chấm đầu luôn gửi; chấm lại (`result_revision` mới, DEC-032) chỉ gửi khi điểm thay đổi, dùng mẫu "đã cập nhật".
7. `prediction.voided` gửi cho mọi lý do void của DEC-026 (`params.reason`: `postponed`, `abandoned`, `awarded`, `cancelled`).
8. `safety.report_resolved` chỉ nêu "đã gỡ" hoặc "không vi phạm"; không nêu hình phạt, danh tính hay nội dung người bị báo cáo (P-J HM-MODR-515).
9. `safety.moderation_notice` không nêu người báo cáo, ghi chú nội bộ, cách phát hiện; chi tiết ở MODR-02. Notice bị hoãn theo yêu cầu cơ quan có thẩm quyền thì 18_MODR chưa phát sự kiện.
10. `security.*` push chỉ tới token `active` lúc gửi; khi mọi phiên đã bị thu hồi, chỉ vào trung tâm (ASM-274).

### 17.3.2. Pipeline gửi và điều kiện nhận

Tạo (consumer outbox, 03): (1) actor = người nhận thì dừng; (2) chèn `(recipient_id, dedupe_key)` vào `notification_dedupe_keys`, trùng thì dừng; (3) kiểm E1–E5, trượt thì dừng; (4) loại có kênh T: tạo hoặc gom mục `notifications` (17.3.3), sau commit phát WS `notification.created`, `counters.updated`; (5) loại có kênh P: xếp job dispatch.

Dispatch (mỗi lần chạy, kể cả retry và job hẹn giờ) kiểm lại E1–E10 theo thứ tự; điều kiện đầu tiên trượt cho ra `suppress_reason`:

| Bước | Điều kiện đạt | `suppress_reason` |
| --- | --- | --- |
| E1 | Người nhận `active`/`restricted`: mọi loại. `suspended`: không push; trung tâm chỉ safety, security. Đang chờ xóa (`deletion_scheduled_for` khác NULL): chỉ `security.*`. `pending_verification`, `deleted`: không gì | `recipient_ineligible` |
| E2 | Không có quan hệ chặn giữa actor và người nhận (đọc cache `blocks:{user_id}`, xóa sau commit block) | `blocked` |
| E3 | Người nhận vẫn xem được target (bài/bình luận hiển thị, còn là thành viên, trận tồn tại, notice còn hiệu lực; reminder: trận còn mở và chưa dự đoán) | `target_gone` |
| E4 | Actor (nếu có) `active` hoặc `restricted` | `actor_ineligible` |
| E5 | Flag module nguồn bật (ví dụ `feature.pred.enabled` cho `prediction.*`) | `feature_disabled` |
| E6 | Nhóm push bật (17.3.6); `chat.message`: hội thoại không mute | `preference_off`, `muted` |
| E7 | `ops.noti.push.enabled = true` | `kill_switch` |
| E8 | Có ≥ 1 token `active` với `os_permission = granted` | `no_device` |
| E9 | Dưới trần tần suất (không áp cho `security.*`) | `frequency_cap` |
| E10 | Là sự kiện mở nhóm gom (17.3.3) | `aggregated`, `already_read` |

- Trần đếm theo người nhận, mỗi thông báo một lần dù nhiều thiết bị; sorted set Redis `noti:cap:{user_id}` 60 phút trượt, kiểm và ghi nguyên tử bằng Lua; Redis lỗi thì đếm từ `notification_deliveries`.
- Gửi hàng loạt (`prediction.result`, `prediction.voided`, `prediction.kickoff_changed`) chia lô `noti.fanout.batch_size = 500` (mới); mỗi người nhận vẫn qua E1–E10.
- Trigger → bàn giao FCM p95 ≤ `nfr.noti.dispatch.p95_seconds = 30` (03).

### 17.3.3. Gom và dedupe

1. Nhóm gom là một hàng `notifications` có `group_open = true`, duy nhất theo `(recipient_id, aggregation_key)`. Trong transaction `SELECT … FOR UPDATE`: nếu nhóm mở, chưa đọc, chưa ẩn và (với `social.comment`, `social.reply`) `group_started_at > now() − noti.aggregate.window_minutes` thì thêm `notification_actors`, đặt `actor_count` = số actor khác nhau còn hiển thị, cập nhật `latest_actor_id`, `target_id`, `route`, `updated_at`, không push (`aggregated`). Ngược lại: đóng nhóm cũ (`group_open = false`), tạo hàng mới, push nếu loại có push. Nhóm theo ngày tự đóng khi sang ngày vì ngày nằm trong khóa.
2. Đánh dấu đã đọc đặt `group_open = false`; sự kiện sau mở nhóm mới.
3. `prediction.kickoff_changed`: mục chưa đọc của trận được cập nhật theo lần đổi mới nhất; mỗi lần đổi vẫn push.
4. `chat.message` (không có mục trung tâm): khóa Redis `noti:chat:{recipient_id}:{conversation_id}` TTL `noti.chat.aggregate_window_seconds`. Tin đầu khi chưa có khóa: push ngay, tạo khóa. Tin tiếp trong cửa sổ: tăng đếm, lên lịch đúng một job tổng hợp lúc khóa hết hạn; job chỉ push khi `last_read_seq` của người nhận < `seq` mới nhất, nếu không thì `already_read`. Hai push cùng collapse id `conv:{conversation_id}`.
5. Dedupe hai lớp: `notification_dedupe_keys` (sự kiện trùng, lặp theo ngày như Like–bỏ Like–Like) giữ `noti.dedupe.retention_days = 30` (mới) ngày; `notification_deliveries` có `UNIQUE (dispatch_key, installation_id)` nên retry không tạo push thứ hai cho cùng thiết bị.

### 17.3.4. Payload push và mẫu chữ

Payload FCM HTTP v1 chỉ được có các trường sau (CI kiểm bằng push sink, TC-NOTI-012):

| Phần | Trường |
| --- | --- |
| `data` | `v = "1"`, `type`, `route` (`hangmu://…`), `nid` (`notification_id`, chỉ với loại có kênh T) |
| `android` | `priority`, `ttl`, `collapse_key`, `notification.title_loc_key`, `notification.body_loc_key`, `notification.channel_id` (= tên nhóm), `notification.tag` (= `collapse_key`) |
| `apns` | `apns-priority`, `apns-expiration`, `apns-collapse-id`, `aps.alert.title-loc-key`, `aps.alert.loc-key`, `aps.thread-id`, `aps.sound = "default"`. Collapse id, thread id chỉ ghép từ loại và UUID, ≤ 64 byte |

- Chữ push là chuỗi chung theo loại, nằm sẵn trong app (`strings.xml`, `Localizable.strings` sinh từ bảng chuỗi chung 01 §1.6.6, key `noti.push.<type>.title|body`, dấu chấm đổi thành gạch dưới). Không `loc-args`, không `badge`, không ảnh (ASM-270, ASM-273).
- Mẫu trung tâm do client dựng bằng ICU từ `template_key` + `params` API trả về. API đọc dữ liệu hiện hành lúc trả (nickname đã lọc chặn, tên đội từ 14_MATCH, điểm từ 15_PRED). `params` trong DB chỉ chứa ID, enum, số.

| Loại | Mẫu trung tâm (`noti.item.<type>`) | Push tiêu đề / nội dung |
| --- | --- | --- |
| `social.comment` | "{actor} đã bình luận bài viết của bạn"; nhiều: "{actor} và {n} người khác đã bình luận bài viết của bạn" | "Bình luận mới" / "Có người vừa bình luận bài viết của bạn" |
| `social.reply` | "{actor} đã trả lời bình luận của bạn"; nhiều: "{actor} và {n} người khác đã trả lời…" | "Trả lời mới" / "Có người vừa trả lời bình luận của bạn" |
| `social.mention` | "{actor} đã nhắc đến bạn trong một {kind, select, post {bài viết} other {bình luận}}" | "Bạn được nhắc tên" / "Có người vừa nhắc đến bạn" |
| `social.reaction` | "{actor} đã thích {kind…} của bạn"; nhiều: "{actor} và {n} người khác đã thích…" | — |
| `social.follow` | "{actor} đã theo dõi bạn"; nhiều: "{actor} và {n} người khác đã theo dõi bạn" | — |
| `chat.message` | — | "Tin nhắn mới" / "Bạn có tin nhắn mới" |
| `chat.request` | "{actor} muốn nhắn tin với bạn"; nhóm: "{actor} mời bạn vào nhóm {group_name}" | "Lời mời mới" / "Bạn có lời mời nhắn tin mới" |
| `prediction.reminder` | — | "Sắp khóa dự đoán" / "Dự đoán cho trận sắp tới sắp khóa. Vào dự đoán ngay!" |
| `prediction.result` | "Đã có điểm dự đoán trận {home}–{away}: +{points} điểm"; chấm lại: "Điểm dự đoán trận {home}–{away} đã được cập nhật: {points} điểm" | "Đã có điểm dự đoán" / "Xem bạn được bao nhiêu điểm" |
| `prediction.voided` | "Dự đoán trận {home}–{away} đã bị hủy vì trận {reason, select, postponed {bị hoãn} abandoned {bị bỏ dở} awarded {được xử thắng} other {bị hủy}}. Không ai bị trừ điểm" | "Dự đoán bị hủy" / "Một dự đoán của bạn đã bị hủy" |
| `prediction.kickoff_changed` | "Trận {home}–{away} đổi giờ sang {kickoff_at}. Dự đoán của bạn vẫn được giữ, hạn mới {deadline_at}" | "Trận đổi giờ" / "Trận bạn đã dự đoán vừa đổi giờ thi đấu" |
| `safety.moderation_notice` | "Nội dung hoặc tài khoản của bạn vừa bị xử lý theo Tiêu chuẩn cộng đồng. Chạm để xem chi tiết và kháng nghị" | "Thông báo vi phạm" / "Chạm để xem chi tiết" |
| `safety.appeal_decided` | "Kháng nghị của bạn đã có kết quả" | "Kết quả kháng nghị" / "Kháng nghị của bạn đã có kết quả" |
| `safety.report_resolved` | "Báo cáo của bạn đã được xử lý: {outcome, select, removed {nội dung đã bị gỡ} other {không vi phạm Tiêu chuẩn cộng đồng}}" | — |
| `safety.premod_overdue` | "Bài viết của bạn đang chờ duyệt lâu hơn dự kiến và vẫn ẩn cho tới khi được duyệt" | "Bài đang chờ duyệt" / "Bài viết của bạn vẫn đang chờ duyệt" |
| `security.new_device_login` | "Tài khoản của bạn vừa đăng nhập trên thiết bị mới ({platform}). Nếu không phải bạn, hãy đăng xuất thiết bị đó" | "Đăng nhập mới" / "Tài khoản vừa đăng nhập trên thiết bị mới" |
| `security.sessions_revoked` | "Một số phiên đăng nhập của bạn đã bị đăng xuất vì lý do bảo mật" | "Bảo mật tài khoản" / "Một số phiên đăng nhập đã bị đăng xuất" |
| `security.phone_changed` | "Số điện thoại của tài khoản đã được đổi" | "Bảo mật tài khoản" / "Số điện thoại của tài khoản đã được đổi" |
| `security.deletion_requested` | "Đã tiếp nhận yêu cầu xóa tài khoản. Tài khoản bị xóa sau {grace_days} ngày; đăng nhập lại trước {deadline} để hủy" | "Yêu cầu xóa tài khoản" / "Đã tiếp nhận yêu cầu xóa tài khoản" |
| `security.deletion_cancelled` | "Yêu cầu xóa tài khoản đã được hủy" | "Tài khoản" / "Yêu cầu xóa tài khoản đã được hủy" |
| `security.data_export_ready` | "Bản sao dữ liệu của bạn đã sẵn sàng, tải về trước {expires_at}" | "Dữ liệu sẵn sàng" / "Bản sao dữ liệu của bạn đã sẵn sàng" |

Client: tạo một Android notification channel mỗi nhóm khi khởi động. Foreground: iOS presentation options không alert, Android không hiển thị (HM-NOTI-218); app cập nhật qua WS. Chạm push: mở `route` qua go_router (API kiểm quyền, không có thì NAV-06); có `nid` thì `PATCH /notifications/{nid}/read`; chưa đăng nhập thì giữ route chờ (HM-NAV-007). Đăng xuất: `DELETE /me/push-tokens/{installation_id}` → `FirebaseMessaging.deleteToken()` → xóa khay thông báo.

### 17.3.5. Vòng đời push token

1. `installation_id`: UUID app sinh lần chạy đầu, gắn với phiên (10_AUTH). Mỗi installation tối đa một hàng `push_tokens`.
2. Tắt auto-init Firebase Messaging; chỉ lấy token sau đăng nhập và quyền OS `granted` (Android < 13: sau đăng nhập). Không dùng Firebase Analytics hay SDK Firebase khác.
3. Đăng ký `PUT /me/push-tokens/{installation_id}`: server kiểm installation trùng với phiên đang gọi, gắn `user_id`, `session_id`; token đang thuộc hàng khác thì hàng đó bị vô hiệu (`token_reassigned`). Đăng nhập tài khoản B trên máy đang gắn với A thì hàng được ghi đè, A không còn nhận push trên máy đó.
4. Gọi lại PUT khi: `onTokenRefresh`; quyền OS đổi; đổi `app_version`; lần đồng bộ cuối cũ hơn `noti.push.token_resync_days = 30` (mới) ngày.
5. Vô hiệu (`status = disabled`, `disabled_reason`): `logout` (DELETE); `session_revoked` (consumer `session.revoked`, có hiệu lực ≤ 60 giây kể cả khi máy offline, DEC-045); `provider_invalid` (FCM `UNREGISTERED`, `INVALID_ARGUMENT` về token, `SENDER_ID_MISMATCH`); `stale` (job hằng ngày, `last_registered_at` cũ hơn `noti.push.token_stale_days = 60` (mới) ngày); `token_reassigned`. Xóa tài khoản: xóa hàng.
6. `os_permission = denied`: giữ hàng, không gửi (E8), app hiện NOTI-04.
7. Hàng `disabled` bị xóa sau `noti.push.disabled_token_retention_days = 30` (mới) ngày.

### 17.3.6. Tùy chọn

| `pref_group` | Điều khiển push của | Mặc định |
| --- | --- | --- |
| `social` | `social.comment`, `social.reply`, `social.mention` | Bật |
| `chat` | `chat.message`, `chat.request` (mute từng hội thoại ở CHAT-04, 13_CHAT) | Bật |
| `prediction` | `prediction.result`, `prediction.voided`, `prediction.kickoff_changed` | Bật |
| `prediction_reminder` | `prediction.reminder` | Tắt |
| (safety, security) | `safety.*`, `security.*` | Luôn bật, không có công tắc |

Tùy chọn chỉ điều khiển push; trung tâm luôn nhận (ASM-271). Không có hàng = mặc định. Đổi có hiệu lực từ lần dispatch kế tiếp, đồng bộ mọi thiết bị.

### 17.3.7. Xin quyền push (NOTI-03)

1. Hiện NOTI-03 ngay sau lần đầu một trong ba việc thành công: gửi dự đoán, gửi tin nhắn, vào Match Room (01 §1.6.3). Không xin trong onboarding.
2. Chỉ khi chọn "Bật thông báo" mới gọi hộp thoại OS. "Để sau": không hiện lại trong `noti.push.prime_cooldown_days = 7` ngày; tối đa `noti.push.prime_max_attempts = 3` lần mỗi installation. Trạng thái mời lưu cục bộ theo installation (ASM-275).
3. Không hiện khi quyền OS đã quyết định (`granted`/`denied`) hoặc Android < 13 (không có quyền runtime; token đăng ký ngay sau đăng nhập).
4. Quyền OS đã bị từ chối: không gọi lại hộp thoại; NOTI-01 và NOTI-02 hiện NOTI-04.

### 17.3.8. Trung tâm thông báo

- Sắp `(updated_at, id)` giảm dần; mục gom lên đầu khi có actor mới. Client chia "Hôm nay" / "Trước đó" theo ngày giờ Việt Nam.
- Chip: Tất cả · Bình luận và nhắc tên (`social`) · Tin nhắn (`chat`) · Dự đoán (`prediction`) · An toàn và tài khoản (`safety,security`).
- Ẩn mục (`hidden_at`) khi: có quan hệ chặn (mục gom bỏ actor bị chặn, tính lại `actor_count`, về 0 thì ẩn); target bị gỡ, ẩn, xóa (`content.status_changed`); actor bị xóa tài khoản (`user.erased`). API vẫn lọc chặn và E1 lúc đọc, phòng event tới trễ.
- `notifications_unread` = mục `read_at IS NULL`, `hidden_at IS NULL`, `expires_at > now()`, sau E1. Chuông hiện "99+" khi vượt `ui.badge.max_display = 99` (01 §1.6.1).
- Job hằng ngày xóa mục `expires_at <= now()`; API không trả mục đã hết hạn kể cả khi job chưa chạy (HM-DATA-204).

## 17.4. Trạng thái

Quy tắc chung D.0 (03): chỉ server đổi trạng thái; chuyển tiếp không hợp lệ trả 409 `STATE_TRANSITION_INVALID`.

**Mục trung tâm (`notifications`, suy ra từ cột):**

| Từ | Sang | Trigger | Tác dụng phụ |
| --- | --- | --- | --- |
| unread (`read_at IS NULL`) | read | Chủ: PATCH read, read-all, chạm mục | `group_open = false`; WS `counters.updated` |
| unread, read | hidden | Consumer `block.changed`, `content.status_changed`, `user.erased` | Bộ đếm giảm nếu chưa đọc |
| unread, read, hidden | (xóa) | Job retention | — |

PATCH read trên mục đã đọc: 200, giữ `read_at` cũ. Mục hidden, hết hạn hoặc của người khác: 404 `NOT_FOUND`.

**Push mỗi thiết bị (`notification_deliveries.state`):**

| Từ | Sang | Trigger | Tác dụng phụ |
| --- | --- | --- | --- |
| `queued` | `suppressed`, `sending` | Worker kiểm E1–E10 | Ghi `suppress_reason` |
| `sending` | `sent`, `retry_wait`, `failed`, `token_invalid` | Phản hồi FCM | `sent` = FCM đã nhận, không phải đã hiển thị |
| `retry_wait` | `sending`, `failed` | Backoff `noti.push.retry_base_seconds = 30` (mới) × 4^(lần−1) có jitter (30 giây, 120 giây), tôn trọng `Retry-After`; tối đa `noti.push.max_attempts = 3` | Quá TTL: `failed`, `last_error = expired` |
| `suppressed`, `sent`, `failed`, `token_invalid` | (kết thúc) | — | `token_invalid` → token `disabled` (`provider_invalid`) |

`suppress_reason` ∈ {`recipient_ineligible`, `blocked`, `target_gone`, `actor_ineligible`, `feature_disabled`, `preference_off`, `muted`, `kill_switch`, `no_device`, `frequency_cap`, `aggregated`, `already_read`}. Retry khi FCM trả `UNAVAILABLE`, `INTERNAL`, `QUOTA_EXCEEDED`; 4xx khác là `failed`. Bị chặn trước bước chọn thiết bị thì ghi một hàng `installation_id = NULL`, `suppressed`.

**Push token (`push_tokens.status`):** `active` → `disabled` theo 17.3.5 bước 5; `disabled` → `active` khi chính installation PUT hợp lệ với phiên còn hiệu lực.

## 17.5. Màn hình

Trạng thái loading, lỗi, offline chung theo 01 §1.6.4; vào/ra, component đầy đủ ở P-E §E.3.8 trừ chỗ ghi đè ở 17.13.

| ID | Thành phần | Trạng thái đặc thù | Hành động → API |
| --- | --- | --- | --- |
| NOTI-01 Trung tâm thông báo | Mở từ chuông app bar (Home, Community, Match) hoặc `/notifications`. Chip lọc (17.3.8), "Đánh dấu tất cả đã đọc", mục gồm avatar actor hoặc icon nhóm, chữ ICU, thời gian tương đối, chấm chưa đọc; trang 20 mục | Empty "Chưa có thông báo"; offline: cache kèm thời điểm, nút đánh dấu vô hiệu; suspended: chỉ safety, security, ẩn chip; NOTI-04 nếu quyền OS tắt | GET /notifications; chạm → PATCH /notifications/{id}/read rồi mở route (NAV-06 nếu mất quyền); POST /notifications/read-all |
| NOTI-02 Cài đặt thông báo | Từ PROF-05 hoặc `/settings/notifications`. Bốn công tắc 17.3.6; dòng "An toàn và tài khoản: luôn bật" không chỉnh được; ghi chú "Lượt thích và người theo dõi mới chỉ hiện trong Trung tâm thông báo"; trạng thái quyền OS | Công tắc không optimistic (loading, lỗi thì trả giá trị cũ); offline: vô hiệu; NOTI-04 nếu quyền OS tắt | GET, PUT /me/notification-preferences |
| NOTI-03 Mời bật push (sheet) | Lợi ích theo ngữ cảnh: dự đoán "Nhận điểm ngay khi trận được chấm"; tin nhắn "Biết ngay khi có tin nhắn mới"; Match Room "Không bỏ lỡ tin nhắn và phản hồi". Nút "Bật thông báo", "Để sau" | Theo 17.3.7 | Hộp thoại OS → lấy token FCM → PUT /me/push-tokens/{installation_id} |
| NOTI-04 Banner quyền push bị tắt | Banner trong NOTI-01, NOTI-02; nút "Mở Cài đặt hệ thống" | NOTI-01: đóng được, ẩn `noti.push.prime_cooldown_days` ngày; NOTI-02: luôn hiện | Mở cài đặt OS; quay lại foreground thì đọc quyền, PUT nếu đổi |

## 17.6. API và realtime

Prefix `/api/v1`; định dạng, lỗi, cursor, rate limit theo 03 (P-F §F.1–F.4). Không có endpoint admin NOTI ở MVP; tham số đổi qua ADM-08. Các endpoint chỉ đổi cài đặt, trạng thái của chính người dùng, không đổi quyền truy cập hay tiền, nên không ghi `audit_logs`. Thông báo của người khác luôn trả 404.

| Method, path | Scope | Request chính | Response chính | Lỗi | Idem | RL |
| --- | --- | --- | --- | --- | --- | --- |
| GET /notifications | `user`, `limited.suspended` (chỉ safety, security) | `category` (danh sách phân cách dấu phẩy), `cursor`, `limit` (20, tối đa 50) | `data[]`: `id`, `type`, `category`, `template_key`, `params`, `actor {user_id, nickname, avatar_url}` hoặc null, `actor_count`, `target {type, id}`, `route`, `read_at`, `created_at`, `updated_at`; `next_cursor`, `has_more` | 400 `CURSOR_INVALID`, 422 `VALIDATION_FAILED` | — | `read` |
| PATCH /notifications/{id}/read | Chủ: `user`, `limited.suspended` | — | `{id, read_at, notifications_unread}` | 404 `NOT_FOUND` | Tự nhiên | `soc` |
| POST /notifications/read-all | `user`, `limited.suspended` | `{up_to_updated_at}`: chỉ đánh dấu mục có `updated_at` ≤ mốc | `{updated_count, notifications_unread}` | 422 | Tự nhiên | `soc` |
| GET /me/counters | `user`, `limited.suspended` | — | `{notifications_unread, conversations_unread}` (phần hội thoại từ 13_CHAT; `limited.suspended` luôn 0) | — | — | `read` |
| GET /me/notification-preferences | `user` | — | `{groups: [{group, push_enabled, configurable}], version}`, gồm safety, security với `configurable = false` | — | — | `read` |
| PUT /me/notification-preferences | `user` | `{groups: [{group, push_enabled}]}`, chỉ `social`, `chat`, `prediction`, `prediction_reminder`; `If-Match` tùy chọn | Như GET | 422 (nhóm lạ hoặc không chỉnh được); 412 (`If-Match` lệch) | Tự nhiên | `soc` |
| PUT /me/push-tokens/{installation_id} | `user` | `{provider: "fcm", platform, token, os_permission, app_version, locale}` | `{installation_id, status, os_permission}` | 403 `FORBIDDEN` (installation khác của phiên); 422 | Tự nhiên | `soc` |
| DELETE /me/push-tokens/{installation_id} | `user`, `pending`, `limited.suspended` | — | 204 (cả khi đã vô hiệu) | 403 `FORBIDDEN` | Tự nhiên | `soc` |

Phân trang keyset `(updated_at, id)`, cursor ký HMAC gắn bộ lọc (P-F §F.2). `limited.suspended` không đăng ký push token (DEC-048).

WebSocket kênh `user:{id}` (giao thức ở 03; `limited.suspended` không có WS). Kênh `user:` không replay; reconnect thì gọi lại `GET /me/counters` và trang đầu `GET /notifications`.

| Sự kiện | Data | Khi nào |
| --- | --- | --- |
| `notification.created` | `{notification_id, type, category, updated_at}`, không chữ, không nickname | Sau commit tạo hoặc gom mục |
| `counters.updated` | `{notifications_unread}` | Mọi thay đổi bộ đếm thông báo. Bộ đếm hội thoại đi qua `conversation.updated` (13_CHAT) |

## 17.7. Dữ liệu

Quy ước DDL theo 03 và P-G §G.1. `users`, `sessions` thuộc 10_AUTH; `conversation_members` thuộc 13_CHAT; `user_blocks` thuộc 18_MODR.

```sql
CREATE TABLE notifications (
  id uuid PRIMARY KEY,
  recipient_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  type text NOT NULL CHECK (type IN ('social.comment','social.reply','social.mention','social.reaction',
    'social.follow','chat.request','prediction.result','prediction.voided','prediction.kickoff_changed',
    'safety.moderation_notice','safety.appeal_decided','safety.report_resolved','safety.premod_overdue',
    'security.new_device_login','security.sessions_revoked','security.phone_changed',
    'security.deletion_requested','security.deletion_cancelled','security.data_export_ready')),
  category text NOT NULL CHECK (category IN ('social','chat','prediction','safety','security')),
  dedupe_key text NOT NULL,                 -- của sự kiện mở mục
  aggregation_key text, group_open boolean NOT NULL DEFAULT false, group_started_at timestamptz NOT NULL,
  latest_actor_id uuid, actor_count integer NOT NULL DEFAULT 0 CHECK (actor_count >= 0),
  target_type text, target_id uuid,
  route text NOT NULL,                      -- hangmu://…, chỉ chứa ID
  params jsonb NOT NULL DEFAULT '{}',       -- chỉ ID, enum, số
  created_at timestamptz NOT NULL, updated_at timestamptz NOT NULL,
  read_at timestamptz, hidden_at timestamptz,
  expires_at timestamptz NOT NULL           -- created_at + noti.inapp.retention_days
);
CREATE UNIQUE INDEX uq_noti_dedupe ON notifications (recipient_id, dedupe_key);
CREATE UNIQUE INDEX uq_noti_open_group ON notifications (recipient_id, aggregation_key) WHERE group_open;
CREATE INDEX ix_noti_list ON notifications (recipient_id, updated_at DESC, id DESC) WHERE hidden_at IS NULL;
CREATE INDEX ix_noti_unread ON notifications (recipient_id) WHERE read_at IS NULL AND hidden_at IS NULL;
CREATE INDEX ix_noti_target ON notifications (target_type, target_id);
CREATE INDEX ix_noti_expires ON notifications (expires_at);

CREATE TABLE notification_actors (
  notification_id uuid NOT NULL REFERENCES notifications(id) ON DELETE CASCADE,
  actor_id uuid NOT NULL, source_dedupe_key text NOT NULL, created_at timestamptz NOT NULL,
  PRIMARY KEY (notification_id, actor_id, source_dedupe_key)
);
CREATE INDEX ix_noti_actor ON notification_actors (actor_id);

CREATE TABLE notification_dedupe_keys (
  recipient_id uuid NOT NULL, dedupe_key text NOT NULL, created_at timestamptz NOT NULL,
  PRIMARY KEY (recipient_id, dedupe_key)
);

CREATE TABLE notification_deliveries (
  id uuid PRIMARY KEY,
  dispatch_key text NOT NULL,               -- '{type}:{recipient_id}:{dedupe_key hoặc mã nhóm}'
  notification_id uuid REFERENCES notifications(id) ON DELETE SET NULL,  -- NULL với loại chỉ push
  recipient_id uuid NOT NULL, type text NOT NULL, installation_id uuid,
  state text NOT NULL CHECK (state IN ('queued','sending','retry_wait','sent','suppressed','failed','token_invalid')),
  suppress_reason text CHECK (suppress_reason IN ('recipient_ineligible','blocked','target_gone','actor_ineligible',
    'feature_disabled','preference_off','muted','kill_switch','no_device','frequency_cap','aggregated','already_read')),
  attempts smallint NOT NULL DEFAULT 0, next_attempt_at timestamptz, ttl_expires_at timestamptz NOT NULL,
  provider_message_id text, last_error text,   -- mã lỗi FCM, không chứa token
  created_at timestamptz NOT NULL, updated_at timestamptz NOT NULL
);
CREATE UNIQUE INDEX uq_delivery ON notification_deliveries
  (dispatch_key, coalesce(installation_id, '00000000-0000-0000-0000-000000000000'));
CREATE INDEX ix_delivery_cap ON notification_deliveries (recipient_id, created_at) WHERE state = 'sent';
CREATE INDEX ix_delivery_retry ON notification_deliveries (next_attempt_at) WHERE state = 'retry_wait';

CREATE TABLE push_tokens (
  installation_id uuid PRIMARY KEY,
  user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  session_id uuid NOT NULL REFERENCES sessions(id),
  platform text NOT NULL CHECK (platform IN ('ios','android')),
  provider text NOT NULL CHECK (provider = 'fcm'),
  token text NOT NULL,                      -- không log, không trả qua API
  os_permission text NOT NULL CHECK (os_permission IN ('granted','denied','not_determined')),
  app_version text NOT NULL, locale text,
  status text NOT NULL CHECK (status IN ('active','disabled')),
  disabled_reason text CHECK (disabled_reason IN ('logout','session_revoked','provider_invalid','stale','token_reassigned')),
  registered_at timestamptz NOT NULL, last_registered_at timestamptz NOT NULL, disabled_at timestamptz
);
CREATE UNIQUE INDEX uq_push_token_active ON push_tokens (token) WHERE status = 'active';
CREATE INDEX ix_push_tokens_user ON push_tokens (user_id) WHERE status = 'active';

CREATE TABLE notification_preferences (
  user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  pref_group text NOT NULL CHECK (pref_group IN ('social','chat','prediction','prediction_reminder')),
  push_enabled boolean NOT NULL, updated_at timestamptz NOT NULL,
  PRIMARY KEY (user_id, pref_group)         -- không hàng = mặc định 17.3.6
);
```

| Dữ liệu | Lưu giữ | Khi xóa tài khoản (sau ân hạn) |
| --- | --- | --- |
| `notifications`, `notification_actors` | `noti.inapp.retention_days = 90` ngày | Xóa mục của người đó; xóa dòng actor của người đó, tính lại mục gom của người khác |
| `notification_deliveries` | `noti.delivery.retention_days = 30` (mới) ngày | Xóa |
| `notification_dedupe_keys` | `noti.dedupe.retention_days = 30` ngày | Xóa |
| `push_tokens` | Khi còn dùng; `disabled` xóa sau 30 ngày | Xóa |
| `notification_preferences` | Khi tài khoản còn | Xóa |
| Redis `noti:cap:*`, `noti:chat:*` | ≤ 60 phút | Tự hết hạn |

Xuất dữ liệu (PRIV-04) gồm tùy chọn thông báo và danh sách thiết bị có push (platform, app_version, thời điểm), không gồm token.

## 17.8. Sự kiện miền, thông báo, analytics

NOTI tiêu thụ (payload ở chương sở hữu, outbox ở 03); không phát outbox event nghiệp vụ, chỉ phát WS ở 17.6.

| Sự kiện | Chương | Dùng cho |
| --- | --- | --- |
| `comment.created`, `post.published`, `post.updated`, `reaction.created`, `content.status_changed` | 12_COMM (và 18_MODR) | Loại 1–4; ẩn mục khi target bị gỡ |
| `follow.created` | 11_PROF | Loại 5 |
| `message.created`, `conversation.member_changed` | 13_CHAT | Loại 6, 7 |
| `prediction.scored`, `prediction.voided`, `prediction.kickoff_changed`, `prediction.deadline_changed` | 15_PRED | Loại 8–11 |
| `moderation.action_applied`, `appeal.decided`, `report.resolved`, `premod.overdue`, `block.changed` | 18_MODR | Loại 12–15; ẩn mục khi chặn |
| `session.created`, `session.revoked`, `user.phone_changed`, `user.status_changed` | 10_AUTH, 18_MODR | Loại 16–18; vô hiệu token |
| `user.deletion_requested`, `user.deletion_cancelled`, `user.erased`, `data_export.ready` | 20_PRIV | Loại 19–21; dọn dữ liệu |
| `config.changed` | 19_ADM | Đọc lại `ops.noti.push.enabled`, `noti.*` |

Analytics client (định nghĩa ở 21_ANL, chỉ ghi khi có đồng ý, DEC-043): `notification_opened {type, category, entry: push|center}`, `noti_pref_changed {group, enabled}`, `push_prompt_shown {trigger: prediction|chat|room, attempt}`, `push_permission_result {granted, trigger}`.

Metric vận hành (03, không PII): `noti_created_total{type}`, `noti_push_total{type,state}`, `noti_push_suppressed_total{type,reason}`, `noti_dispatch_latency_seconds{type}`, `noti_push_tokens_active{platform}`.

## 17.9. Cấu hình

Registry ở 40_Phu_luc_Cau_hinh; đổi qua ADM-08 có audit.

| Key | Giá trị | Đơn vị | Khoảng cho phép |
| --- | --- | --- | --- |
| `noti.inapp.retention_days` | 90 | ngày | 30–180 |
| `noti.push.max_per_hour` | 10 | push/giờ/người | 3–30 |
| `noti.aggregate.window_minutes` | 15 | phút | 5–60 |
| `noti.chat.aggregate_window_seconds` | 60 | giây | 15–300 |
| `noti.pred.reminder_before_minutes` | 60 | phút | 15–180, phải > `pred.deadline.buffer_minutes` |
| `noti.push.max_attempts` | 3 | lần | 1–5 |
| `noti.push.retry_base_seconds` (mới) | 30 | giây | 10–120 |
| `noti.push.ttl_default_seconds` (mới) | 86400 | giây | 3600–259200 |
| `noti.push.ttl_chat_seconds` (mới) | 3600 | giây | 300–86400 |
| `noti.push.prime_cooldown_days` | 7 | ngày | 3–30 |
| `noti.push.prime_max_attempts` | 3 | lần | 1–5 |
| `noti.push.token_resync_days` (mới) | 30 | ngày | 7–60 |
| `noti.push.token_stale_days` (mới) | 60 | ngày | 30–270 |
| `noti.push.disabled_token_retention_days` (mới) | 30 | ngày | 7–90 |
| `noti.delivery.retention_days` (mới) | 30 | ngày | 7–90 |
| `noti.dedupe.retention_days` (mới) | 30 | ngày | 7–90 |
| `noti.fanout.batch_size` (mới) | 500 | người nhận/job | 100–2000 |
| `ops.noti.push.enabled` | true | kill switch | true/false, hiệu lực ≤ 60 giây |

Chỉ đọc, chương khác sở hữu: `pred.kickoff_change.notify_threshold_minutes = 15` (15_PRED), `modr.premod.max_pending_hours = 24` (18_MODR), `nfr.noti.dispatch.p95_seconds = 30`, `api.page.default_limit = 20`, `api.page.max_limit = 50`, `ratelimit.social_toggle.per_minute = 60`, `ratelimit.read.per_minute = 300` (03), `ui.badge.max_display = 99` (01).

## 17.10. Bảo mật, quyền riêng tư, chống lạm dụng

1. **Dữ liệu ra nước ngoài (DEC-023):** FCM/APNs chỉ nhận token và payload 17.3.4. FCM nằm trong sổ nhà cung cấp và hồ sơ chuyển dữ liệu (20_PRIV). [XNBN X-06, trước closed beta] Chưa nộp hồ sơ thì `ops.noti.push.enabled = false` ở môi trường có người dùng thật; trung tâm vẫn chạy.
2. **Secret:** service account Firebase (chỉ quyền gửi FCM) và APNs auth key nằm trong secret manager (03); agent không giữ secret staging/production (DEC-030). Egress chỉ mở tới `fcm.googleapis.com`, `oauth2.googleapis.com`.
3. **Token:** không ghi vào log, Sentry, analytics (log chỉ `installation_id`); API không trả token.
4. **Phân quyền server:** lọc `recipient_id = sub`; PUT/DELETE token kiểm installation của phiên; suspended chỉ thấy safety, security.
5. **Chặn (DEC-019):** áp lúc tạo, lúc dispatch và lúc đọc; người bị chặn không nhận tín hiệu gì khác thường.
6. **Chống spam:** trần push mỗi người, gom theo đối tượng, dedupe theo ngày cho Like và follow; rate limit hành động gốc thuộc chương nguồn.
7. **Push không chứa dữ liệu provider** (tên đội, tỷ số), nên không phụ thuộc điểm 2 của [XNBN X-07].
8. **Không theo dõi:** không Firebase Analytics, không dùng FID cho mục đích khác; đo mở thông báo chỉ qua `notification_opened` khi có đồng ý.

## 17.11. Acceptance criteria và test case

| ID | Given | When | Then |
| --- | --- | --- | --- |
| AC-NOTI-01 | `comment.created` của bình luận C trên bài của A được giao 2 lần | Worker xử lý | A có đúng 1 mục; mỗi thiết bị của A nhận đúng 1 push |
| AC-NOTI-02 | A tắt nhóm `social` hoặc mute hội thoại H | Có bình luận mới trên bài A; có tin mới trong H | Không push (`preference_off`, `muted`); mục bình luận vẫn vào trung tâm; `security.new_device_login` của A vẫn push |
| AC-NOTI-03 | Mục trỏ tới bài đã gỡ, hoặc A đã rời nhóm | A mở từ trung tâm hoặc push | API kiểm lại quyền; app hiện NAV-06 với "Về trang chủ"; không dùng dữ liệu payload |
| AC-NOTI-04 | Mục N của A chưa đọc, bộ đếm = 5 | A PATCH read 3 lần; B PATCH read N | A: luôn 200, bộ đếm = 4; B: 404 |
| AC-NOTI-11 | Push `social.comment` từ B tới A đang trong hàng chờ | A chặn B trước khi dispatch | Push `suppressed` (`blocked`); mục ẩn khỏi NOTI-01, bộ đếm giảm |
| AC-NOTI-12 | A đã nhận 10 push không phải security trong 60 phút | Có `social.reply` và `security.new_device_login` | `social.reply` không push (`frequency_cap`) nhưng có mục trung tâm; security vẫn push |
| AC-NOTI-13 | 3 người bình luận bài A trong 10 phút, A chưa đọc | — | 1 mục "X và 2 người khác…", `actor_count = 3`; chỉ bình luận đầu có push |
| AC-NOTI-14 | Mọi loại có push | Push gửi đi | Payload chỉ có trường ở 17.3.4; không nickname, nội dung, tên đội, `badge` |
| AC-NOTI-15 | Phiên của máy M bị thu hồi khi M offline | Có sự kiện cho A | ≤ 60 giây sau thu hồi, token M `disabled` (`session_revoked`); M không nhận push |
| AC-NOTI-16 | FCM trả `UNREGISTERED` cho token T | Dispatch | Delivery `token_invalid`, T `disabled` (`provider_invalid`), không retry |
| AC-NOTI-17 | A mới đăng ký, chưa dự đoán, nhắn tin hay vào Match Room | Qua onboarding, vào Home | Không có NOTI-03 hay hộp thoại OS; NOTI-03 hiện ngay sau dự đoán đầu tiên thành công |
| AC-NOTI-18 | A chọn "Để sau" lúc T | A gửi tin lúc T + 6 ngày và T + 7 ngày 1 phút | Lần 1 không hiện; lần 2 hiện; sau lần "Để sau" thứ 3 không hiện nữa |
| AC-NOTI-19 | A bị suspended, có mục social và safety chưa đọc | A đăng nhập scope `limited.suspended` | NOTI-01 chỉ hiện safety, security; PUT push token 403; A không nhận push |
| AC-NOTI-20 | A bật `prediction_reminder`, trận F mở, A chưa dự đoán | Tới deadline − 60 phút | A nhận đúng 1 push; nếu A đã dự đoán trước mốc đó thì không nhận (`target_gone`) |
| AC-NOTI-21 | Giờ trận F đổi 10 phút, sau đó đổi 20 phút | 15_PRED xử lý | Lần 10 phút: không thông báo; lần 20 phút: người đã dự đoán nhận `prediction.kickoff_changed` |
| AC-NOTI-22 | A tắt cả 4 công tắc | Có notice xử lý vi phạm cho A | Vẫn push và vào trung tâm; PUT nhóm `safety` trả 422 |
| AC-NOTI-23 | Mục tạo lúc T | T + 90 ngày + 1 giây, job chưa chạy | GET không trả mục; bộ đếm không tính |
| AC-NOTI-24 | 5 tin tới A trong một hội thoại trong 40 giây, A không mở | Hết cửa sổ 60 giây | Tối đa 2 push (tin đầu và tổng hợp, cùng collapse id); không có mục NOTI-01 |
| AC-NOTI-25 | `ops.noti.push.enabled` chuyển false | `social.reply` 60 giây sau | Không push (`kill_switch`); mục vẫn vào trung tâm |
| AC-NOTI-26 | Máy M đang gắn với A | B đăng nhập trên M, đăng ký token | Token gắn với B; sự kiện của A không tới M |
| AC-NOTI-27 | A yêu cầu xóa tài khoản | Có bình luận mới trên bài A trong ân hạn | Không tạo mục social; A nhận `security.deletion_requested` ở trung tâm và push nếu còn token active |

| TC | Kiểm | Trỏ tới | Loại |
| --- | --- | --- | --- |
| TC-NOTI-001 | Giao lại event 2 lần, 2 worker song song | AC-NOTI-01 | Idempotency, đồng thời |
| TC-NOTI-002 | Retry sau `UNAVAILABLE` không tạo delivery thứ hai cùng thiết bị | HM-NOTI-203, HM-NOTI-210 | Idempotency |
| TC-NOTI-003 | Ma trận tùy chọn × 21 loại | AC-NOTI-02, AC-NOTI-22 | Chức năng |
| TC-NOTI-004 | Mute tới T: tin lúc T − 1 giây không push, T + 1 giây có push | AC-NOTI-02 | Biên thời gian |
| TC-NOTI-005 | Deep link tới bài đã gỡ, nhóm đã rời, notice người khác | AC-NOTI-03 | Phân quyền |
| TC-NOTI-006 | PATCH read mục người khác, mục hidden, mục hết hạn → 404 | AC-NOTI-04, AC-NOTI-23 | Phân quyền, âm |
| TC-NOTI-007 | Chặn giữa lúc tạo và dispatch; chặn sau khi mục gom có 3 actor | AC-NOTI-11 | Đồng thời |
| TC-NOTI-008 | Mention + reply trên cùng bình luận → 1 `social.mention` | 17.3.1 quy tắc 1 | Chức năng |
| TC-NOTI-009 | Push thứ 10, 11 trong 60 phút; thứ 11 lúc 60 phút + 1 giây sau push đầu thì gửi được | AC-NOTI-12 | Biên thời gian |
| TC-NOTI-010 | Redis lỗi: trần đếm từ DB, không vượt 10 | HM-NOTI-209 | Lỗi hạ tầng |
| TC-NOTI-011 | Bình luận thứ 2 lúc 14:59 gom; lúc 15:01 mở nhóm mới có push; đọc rồi bình luận mới mở nhóm mới | AC-NOTI-13 | Biên thời gian |
| TC-NOTI-012 | Push sink so payload với whitelist 17.3.4 cho 21 loại, Android và APNs | AC-NOTI-14 | Bảo mật |
| TC-NOTI-013 | Thu hồi phiên khi máy offline, token vô hiệu ≤ 60 giây | AC-NOTI-15 | Bảo mật |
| TC-NOTI-014 | FCM `UNREGISTERED`, `INVALID_ARGUMENT`, `QUOTA_EXCEEDED` + `Retry-After`, 500 | AC-NOTI-16 | Lỗi provider |
| TC-NOTI-015 | Hết TTL trong `retry_wait` → `failed`; reminder sau deadline không gửi | HM-NOTI-210 | Biên thời gian |
| TC-NOTI-016 | E2E onboarding không xin quyền; 3 trigger NOTI-03; cooldown bằng `Clock`; tối đa 3 lần; Android 12 không có NOTI-03 | AC-NOTI-17, AC-NOTI-18 | UI, thời gian |
| TC-NOTI-017 | `limited.suspended`: GET chỉ safety, security; PUT token 403; WS bị từ chối | AC-NOTI-19 | Phân quyền |
| TC-NOTI-018 | Reminder: deadline đổi thì lên lịch lại; đã dự đoán không gửi; `feature.pred.enabled = false` không gửi | AC-NOTI-20 | Chức năng |
| TC-NOTI-019 | Đổi giờ 14, 15, 16 phút | AC-NOTI-21 | Biên |
| TC-NOTI-020 | Chấm lại cùng điểm không gửi; khác điểm gửi mẫu "đã cập nhật"; cùng `result_revision` không gửi lại | 17.3.1 quy tắc 6 | Idempotency |
| TC-NOTI-021 | PUT preferences với `safety`, `security`, nhóm lạ → 422 | AC-NOTI-22 | Âm |
| TC-NOTI-022 | 5 tin trong 40 giây; đọc trước khi hết cửa sổ → `already_read`; mute giữa cửa sổ | AC-NOTI-24 | Thời gian |
| TC-NOTI-023 | Bật/tắt kill switch qua `config.changed` có hiệu lực ≤ 60 giây | AC-NOTI-25 | Vận hành |
| TC-NOTI-024 | Đổi tài khoản trên một installation; cùng token từ installation khác → `token_reassigned`; PUT installation khác của phiên → 403 | AC-NOTI-26 | Bảo mật |
| TC-NOTI-025 | Tài khoản chờ xóa chỉ nhận security; sau xóa, mọi hàng NOTI của người đó bị xóa, mục gom của người khác tính lại | AC-NOTI-27 | Quyền riêng tư |
| TC-NOTI-026 | `GET /me/counters` khớp số mục chưa đọc NOTI-01 sau chặn, gỡ nội dung, hết hạn | HM-NOTI-217 | Nhất quán |
| TC-NOTI-027 | Read-all với `up_to_updated_at`: mục đến sau mốc vẫn chưa đọc | HM-NOTI-217 | Đồng thời |
| TC-NOTI-028 | `safety.report_resolved` không có nickname người bị báo cáo hay hình phạt | 17.3.1 quy tắc 8 | Quyền riêng tư |
| TC-NOTI-029 | 15.000 người nhận `prediction.result`, p95 bàn giao ≤ 30 giây với FCM mock | 17.3.2 | Hiệu năng |
| TC-NOTI-030 | Foreground không banner; đăng xuất xóa khay | HM-NOTI-218 | Mobile |

TC-QA-012 (30_QA) bao trùm AC-NOTI-01…04; push sink và `Clock` giả lập theo 30_QA.

## 17.12. Giả định, ngoài MVP, yêu cầu tới chương khác

| ID | Giả định | Lý do | Tác động nếu sai |
| --- | --- | --- | --- |
| ASM-270 | Push chỉ có chữ chung theo loại (loc-key trong app), không nickname, không trích đoạn | Cách hiểu chặt DEC-023, DEC-047 | Trải nghiệm kém hơn; nâng cấp qua CR-270 |
| ASM-271 | Tùy chọn chỉ điều khiển push; trung tâm luôn nhận | Ít nhánh; trung tâm là kênh kéo | Thêm công tắc trung tâm qua CR |
| ASM-272 | Nhắc dự đoán là một công tắc chung cho mọi trận đang mở mà người dùng chưa dự đoán | "Theo dõi trận" là V1 | Opt-in theo trận chờ V1 |
| ASM-273 | Không có badge số trên icon app | Payload tối thiểu | Thêm qua CR-271 |
| ASM-274 | `security.*` push chỉ tới token còn active; mọi phiên bị thu hồi thì chỉ vào trung tâm | Không gửi tới thiết bị có thể đã bị chiếm | Người dùng biết ở lần đăng nhập sau |
| ASM-275 | Trạng thái mời bật push lưu cục bộ theo installation | Ít trạng thái server | Cài lại app có thể hỏi thêm tối đa 3 lần |
| ASM-276 | Foreground không hiện banner; đăng xuất xóa khay thông báo | Tránh trùng UI và lộ thông báo tài khoản trước | — |
| ASM-277 | Tách `social.comment` và `social.reply`, ưu tiên mention > reply > comment | Mẫu và nhóm gom khác nhau | — |
| ASM-278 | Push token ở `push_tokens` (NOTI), tách khỏi thiết bị và phiên của 10_AUTH | Mỗi bảng một chủ (00 §0.7) | 10_AUTH bỏ cột push khỏi bảng thiết bị |

Người duyệt mọi ASM trên: Tech Lead.

Change request mở: **CR-270** push có xem trước nội dung, tải từ server trong nước qua Notification Service Extension (iOS) hoặc data message (Android), nội dung không đi qua FCM; **CR-271** badge số chưa đọc trên icon app.

Ngoài MVP (không enum, không công tắc, không code, DEC-013): [V1] `match.*` (kickoff, bàn thắng, hết hiệp, hết trận, đính chính VAR HM-MATCH-709) và chuông "Theo dõi trận" (HM-MATCH-105); [V1] giờ yên lặng (HM-NOTI-102); [V1] thông báo quiz, Fan Challenge, huy hiệu, Fan Squad, AI premium; [V2] kết nối fan, Watch Party.

| Chương | Yêu cầu |
| --- | --- |
| 01 | Thêm route `/u/{user_id}/followers` → PROF-04; sửa HM-NAV-011: push không có nội dung tin, không có tùy chọn xem trước |
| 03 | Kênh `user:` mang `notification.created`, `counters.updated`; consumer outbox cho event 17.8; secret Firebase, APNs; egress allowlist FCM; đăng ký kill switch `ops.noti.push.enabled` |
| 10_AUTH | `installation_id` trên `sessions`; phát `session.created` (`new_installation`), `session.revoked` (`revocation_id`, người khởi tạo), `user.phone_changed` (`change_id`); không đặt cột push token ở bảng thiết bị (ASM-278); `limited.suspended` không gồm PUT push token |
| 11_PROF | Phát `follow.created`; tóm tắt hồ sơ công khai đã lọc chặn cho API thông báo; PROF-05 có lối vào NOTI-02; AC-PROF-04 bỏ giờ yên lặng |
| 12_COMM | `comment.created` mang `post_id`, `parent_id`, `author_id`, `mentioned_user_ids`; `post.published`, `post.updated` mang mention mới thêm; `reaction.created` mang target, actor; hàm "X xem được target Y" cho E3 |
| 13_CHAT | `message.created` mang `sender_id`, `seq`, `type`; `conversation.member_changed` có trạng thái được mời; hàm đọc `muted_until`, `last_read_seq`, tổng hội thoại chưa đọc cho `GET /me/counters`; gọi NOTI-03 sau tin đầu tiên gửi thành công và lần đầu vào Match Room |
| 15_PRED | Phát `prediction.scored` (theo prediction, `result_revision`, cờ đổi điểm), `prediction.voided` (`reason`), `prediction.kickoff_changed` (đã áp ngưỡng, `kickoff_change_id`), `prediction.deadline_changed`; truy vấn người đã/chưa dự đoán một trận; gọi NOTI-03 sau dự đoán đầu tiên |
| 18_MODR | Phát `report.resolved` (`report_id`, người báo cáo, `outcome` = `removed`/`no_violation`), `premod.overdue` (`post_id`); `moderation.action_applied` mang `notice_id`, người nhận; `block.changed` sau commit |
| 19_ADM | ADM-08 quản lý `noti.*`, `ops.noti.push.enabled`; ADM-06 hiện số thiết bị có push active và quyền OS, không hiện token |
| 20_PRIV | FCM vào sổ nhà cung cấp, DPIA, hồ sơ chuyển dữ liệu (X-06); lịch lưu giữ 17.7; xuất dữ liệu gồm tùy chọn và danh sách thiết bị; phát `data_export.ready`, `user.deletion_requested`, `user.deletion_cancelled`, `user.erased` |
| 21_ANL | Định nghĩa 4 event ở 17.8 |
| 30_QA | Push sink kiểm whitelist payload (TC-NOTI-012), bỏ kiểm giờ yên lặng; FCM mock trả mọi mã lỗi ở TC-NOTI-014 |
| 40 | Đăng ký key 17.9 (kể cả key mới); bỏ `noti.quiet_hours.*` khỏi registry MVP |

## 17.13. Ghi đè phụ lục

| Phụ lục | Mục | Bị thay | Quy tắc v3.1 |
| --- | --- | --- | --- |
| P-N3 | §N.6 toàn bảng | Nhãn "ĐỀ XUẤT MẶC ĐỊNH"; catalog 10 dòng gộp | Catalog 21 loại ở 17.3.1, đã chốt; không loại nào ngoài bảng |
| P-N3 | §N.6 `social.reply` | Một loại cho cả trả lời bình luận và bình luận vào bài | Tách `social.comment` (gom theo bài) và `social.reply` (gom theo bình luận cha); ưu tiên mention > reply > comment |
| P-N3 | §N.6 `chat.message` | "xem trước nội dung theo cài đặt, luôn ẩn với người 16–17"; mẫu "{n} tin nhắn mới từ {a}" | Không xem trước, không tùy chọn xem trước, không quy tắc tuổi; push chữ chung "Bạn có tin nhắn mới"; tối đa 2 push/60 giây/hội thoại |
| P-N3 | §N.6 `prediction.reminder` | "trận bạn đã bật nhắc"; mẫu "Còn 1 giờ để dự đoán trận {h}–{a}" | Một công tắc chung `prediction_reminder` (mặc định tắt), cho trận đang mở mà người dùng chưa dự đoán; push chữ chung, không tên đội |
| P-N3 | §N.6 `prediction.*` | Dedupe `pred.{loại}:{prediction_id hoặc fixture_id}:{revision}` | Dedupe riêng từng loại (17.3.1); chấm lại chỉ gửi khi điểm đổi |
| P-N3 | §N.6 `safety.*` | Ba loại, `safety.moderation` | Bốn loại `safety.moderation_notice`, `safety.appeal_decided`, `safety.report_resolved` (chỉ trung tâm), `safety.premod_overdue`; cả nhóm bắt buộc |
| P-N3 | §N.6 `security.*` | "đổi mật khẩu"; "bỏ qua giờ yên lặng"; dedupe `sec:{event}:{session_id}` | Không mật khẩu (DEC-001), không giờ yên lặng; 6 loại ở 17.3.1 với dedupe riêng; ngoài trần tần suất |
| P-N3 | §N.6 `match.*` | Dòng trong catalog | [V1]; không enum, công tắc, code ở MVP |
| P-N3 | §N.6 quy tắc gửi: giờ yên lặng | Người lớn mặc định tắt, người 16–17 bật sẵn, push bị hoãn | Giờ yên lặng [V1] với người lớn; người dưới 18 tuổi không nhận push trong 22:00–07:00 (22.5); bỏ quy tắc riêng 16–17 (DEC-018) |
| P-N3 | §N.6 quy tắc gửi: trần, provider, token | "đề xuất" | Chốt `noti.push.max_per_hour = 10` trừ security; FCM cho cả hai nền tảng; vòng đời token theo 17.3.5 (thêm `session_revoked`, `stale`, `token_reassigned`) |
| P-N3 | §N.6 mẫu | Mẫu push có `{a}`, `{h}–{a}`, `{points}` | Push không tham số (17.3.4); mẫu có tham số chỉ trong trung tâm, client dựng từ `template_key` + `params` |
| P-B | §B.2 `noti.quiet_hours.default_window` | 22:00–07:00 ở MVP | [V1], không có trong registry MVP |
| P-B | §B.2 `noti.quiet_hours.minor_default_window` | Mặc định cho 16–17 | Thay bằng `minr.push.quiet_start = 22:00`, `minr.push.quiet_end = 07:00` cho mọi người dưới 18 tuổi (22.14) |
| P-B | §B.2 các key `noti.*` | "ĐỀ XUẤT MẶC ĐỊNH"; thiếu key retry, TTL, token, retention | Chốt theo 17.9; thêm 9 key mới đánh dấu (mới) ở 17.9 |
| P-D2 | §D.12 | Lý do `quiet_hours`, `duplicate`; không có trạng thái ẩn, không có state machine token | Bỏ `quiet_hours`; `duplicate` xử lý trước khi tạo delivery; thêm `actor_ineligible`, `feature_disabled`, `kill_switch`, `no_device`, `aggregated`, `already_read`; thêm trạng thái hidden và state machine push token (17.4) |
| P-D1 | §D.1 `suspended` | "dừng push trừ nhóm Safety/Security" | Suspended không nhận push (phiên bị thu hồi, `limited.suspended` không đăng ký token); trung tâm chỉ safety, security; đang chờ xóa chỉ nhận `security.*` |
| P-G | §G.2 dòng "Thông báo" | `user_devices`, `user_notification_settings` (giờ yên lặng, xem trước push) | Bỏ `user_notification_settings`; token ở `push_tokens` (NOTI); thêm `notification_actors`, `notification_dedupe_keys`, `notification_deliveries` (17.7) |
| P-G | §G.3 `user_devices` | Cột `push_provider`, `push_token`, `push_enabled_os`, `token_updated_at`; `platform` có `web`; `timezone` "dùng cho quiet hours" | Cột push chuyển sang `push_tokens` (`ios`, `android`; `provider = 'fcm'`); phần thiết bị còn lại thuộc 10_AUTH; không dùng `timezone` cho thông báo |
| P-G | §G.3 `notification_preferences` | `category` gồm `match`, `ai`, `safety`; cột `channel` (`push`, `in_app`) | `pref_group` ∈ {`social`, `chat`, `prediction`, `prediction_reminder`}, chỉ điều khiển push; không hàng cho safety, security |
| P-G | §G.6 | `fixture.event_ingested` → "NOTI (match)"; `consent.changed` → NOTI | NOTI không tiêu thụ hai event này ở MVP; thêm consumer `report.resolved`, `premod.overdue`, `session.created`, `user.phone_changed`, `prediction.kickoff_changed`, `prediction.deadline_changed` (17.8) |
| P-F | §F.7 | `PUT, DELETE /me/devices/{installation_id}`; tham chiếu "Phụ lục N N.2, N.4" | `PUT, DELETE /me/push-tokens/{installation_id}`; schema preferences, read-all (`up_to_updated_at`), counters theo 17.6 |
| P-E | §E.2 HM-NAV-011 | Nội dung tin trên push theo tùy chọn NOTI-02, mặc định bật, đổi theo nhóm tuổi | Push không bao giờ có nội dung tin; không tùy chọn xem trước; không mặc định theo tuổi |
| P-E | §E.3.8 NOTI-01 | Nhóm "Mới"/"Trước đó" | "Hôm nay"/"Trước đó" theo ngày giờ Việt Nam; sắp `(updated_at, id)`; chip theo 17.3.8 |
| P-E | §E.3.8 NOTI-02 | "theo dõi trận; giờ yên lặng; hiện nội dung tin trong push" | Chỉ 4 công tắc push (17.3.6), dòng safety và security luôn bật, trạng thái quyền OS |
| P-E | §E.3.8 NOTI-03 | API `POST /me/devices` | `PUT /me/push-tokens/{installation_id}` |
| P-E | §E.5 HM-UX-008 | Trigger: sau dự đoán đầu tiên, sau tin đầu tiên gửi hoặc nhận, khi bật theo dõi trận | Trigger theo 01 §1.6.3: gửi dự đoán, gửi tin nhắn, vào Match Room; cooldown 7 ngày, tối đa 3 lần |
| P-E | §E.9.7 HM-NOTI-102 | Giờ yên lặng ở MVP | [V1] |
| P-E | §E.9.3 HM-MATCH-105 | Chuông "Theo dõi trận" trong phạm vi DEC-054 | [V1]; MATCH-02 không có chuông ở MVP |
| P-C | §C.1.4 HM-PRIV-507 | Push cho người 16–17: ẩn nội dung, giờ yên lặng bật sẵn | Payload push vốn không có nội dung (HM-NOTI-204); người dưới 18 tuổi không nhận push trong 22:00–07:00 (HM-NOTI-211) |
| P-C | §C.2.2 dòng "Thông báo" | "thông báo cũ ẩn khi tải" | Ẩn bằng consumer `block.changed` (`hidden_at`), lọc lại khi đọc, hủy push đang chờ (HM-NOTI-213) |
| P-M | §M.15 AC-NOTI-02 | Có "quiet hours" | Bỏ giờ yên lặng; AC viết lại ở 17.11 |
| P-M | §M.15 AC-PROF-04 | "nhóm notification, quiet hours" | Bỏ giờ yên lặng; hiệu lực tùy chọn thông báo theo AC-NOTI-02, AC-NOTI-22 |
| P-M | §M.4 Push sink | "assert dedupe_key, deep link, quiet hours" | Assert dedupe, deep link, whitelist payload 17.3.4; không assert giờ yên lặng |
| P-A1 | §A.5 dòng 42, 43 | MVP "push cho chat, reply/mention, prediction, an toàn và bảo mật"; V1 gồm "gom thông báo" | MVP theo catalog 17.3.1, có gom cơ bản (17.3.3); V1 chỉ gồm sự kiện trận và giờ yên lặng (DEC-054) |
| P-H | §H.3 SCN-18; §H.5 HM-MATCH-709 | Push bàn thắng và đính chính VAR | [V1]; MVP chỉ có `room.event` trong Match Room |
| P-N1 | §N.3 `push_goal` | Push cho người theo dõi trận | [V1]; tải push MVP lớn nhất là gửi hàng loạt `prediction.result` (TC-NOTI-029) |
| P-J | §J.9 dòng "Hồ sơ, push token…" | "Suốt thời gian dùng" | Token theo 17.3.5 (`stale` sau 60 ngày, hàng `disabled` xóa sau 30 ngày); thông báo 90 ngày, delivery 30 ngày (17.7) |
