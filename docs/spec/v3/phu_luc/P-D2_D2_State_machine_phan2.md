# P-D2 · Phụ lục D (phần 2) — State machine: hội thoại, kiểm duyệt, dự đoán, thông báo, AI, phác thảo V1/V2

> Phụ lục chi tiết P-D2 của Hang MU Master Specification v3.1 (kế thừa gói v2.1). Đặc tả chính (chương 00–41) thắng khi có chỗ lệch. Mọi nhãn [CẦN PHÊ DUYỆT] và [ĐỀ XUẤT MẶC ĐỊNH] cũ đã được giải quyết ở chương 02 (APR-001): nội dung không nằm trong bảng "Ghi đè v3.1" dưới đây là ĐÃ CHỐT; phương án nào khác với quyết định ở 02 thì không dùng; giá trị tham số cuối cùng nằm ở 40_Phu_luc_Cau_hinh. Số mục là số riêng của phụ lục này.

## Ghi đè v3.1

| Mục | Bị thay thế | Quy định v3.0 | Chương |
| --- | --- | --- | --- |
| D.7 bảng thành viên | `chat.group.invite_ttl_hours = 168`; thông báo `chat.group_invite` | `chat.group.invite_expiry_days = 7`; thông báo `chat.request` | 13 |
| D.7 HM-CHAT-202 | `chat.group.invite_requires_acceptance = true` "cho tới khi DM policy quyết khác" | Luôn cần chấp nhận; không có key | 13 |
| D.7 HM-ROOM-201 | Quyền đọc/gửi = `active`, không `room_mute`, phòng `active` | Đọc: `active`/`restricted`, phòng `active`/`locked`, flag bật; gửi thêm: không restrict `room_message`, không `room_mute`, phòng `active`, nhóm tuổi `16_17` hoặc `18_plus` với slow mode hiệu lực theo QT-15 (APR-002) | 13 |
| D.7 bảng hội thoại và đoạn giờ Match Room [CẦN PHÊ DUYỆT] | Giờ "khuyến nghị"; thiếu điều kiện mở, lý do khóa | Chốt 60/60/30; state machine 13.4.5 (HM-ROOM-203, `lock_reason`, `safety_timeout`, `locked → scheduled` khi hoãn rồi xếp lịch, `locked → archived`) | 13 |
| D.11 | Key `pred.deadline_buffer_minutes`, `pred.rescore_window_hours`; `rescored` chỉ là trạng thái logic; "mở lại là bản ghi mới nếu DEC cho phép"; "hiển thị dự đoán của người khác sau khóa theo DEC-005"; trigger "kết quả final (G.2)"; void do "staff có duyệt" | Key `pred.deadline.buffer_minutes`, `pred.result.final_after_hours`; `rescored` là giá trị lưu trong `predictions.status`; thêm máy trạng thái lượt (15.4.1); void một chiều, lượt mới có `round_no + 1`; chỉ có thống kê tổng hợp; trigger theo 15.3 D; void thủ công cần hai người | 15 |
| D.11 HM-PRED-202 | "fixture chỉ nhận dự đoán khi đã gắn rule version" | Luật được ghim vào lượt dự đoán; khóa idempotency gồm `result_revision` (15.3 mục 14) | 15 |
| D.13 | Không có trạng thái hủy; "Client ngắt kết nối không hủy"; CR-011 chưa duyệt; HM-AI-201 regenerate theo flag | Thêm `cancelled` (16.4.1); nút "Dừng" thuộc MVP; HM-AI-201 ngoài MVP (CR-260) | 16 |
| §D.12 | Lý do `quiet_hours`, `duplicate`; không có trạng thái ẩn, không có state machine token | Bỏ `quiet_hours`; `duplicate` xử lý trước khi tạo delivery; thêm `actor_ineligible`, `feature_disabled`, `kill_switch`, `no_device`, `aggregated`, `already_read`; thêm trạng thái hidden và state machine push token (17.4) | 17 |
| D.8 đầu vào tiền kiểm | `modr.premod.account_age_days = 7` hoặc "từng vi phạm" | `modr.premod.new_account_hours = 72`; strike còn hiệu lực ≥ `modr.premod.min_active_strikes = 1`; khớp `hold`; ảnh vùng giữ NSFW (DEC-020); mọi bài và bình luận của nhóm `13_15` (APR-002, HM-MODR-528) | 18 |
| D.8 kết quả hook | `allow`/`mask`/`hold`/`reject` | Thêm `audience_restriction` ∈ {`all`, `adults_only`} và tham số `minor_context` (18.3.4, 22.7) | 18 |
| D.8 bảng case | Reporter nhận `safety.report_update` | `report.resolved` → `safety.report_resolved` với `outcome` `removed`/`actioned`/`no_violation` | 18 |
| D.9 HM-MODR-203 | 7 loại action | 14 loại ở 18.3.8 (thêm `ban`, `reject_content`, `close_comments`, `age_review_lock`, `revoke_sessions`, `pred_leaderboard_exclusion`, `set_audience_restriction`); `ban` có `pending_approval` | 18 |
| D.10 HM-AUTH-204 | [CẦN PHÊ DUYỆT, DEC-048] | Đã chốt: token `limited.suspended` | 18 |
| D.10 | Thời hạn kháng nghị ghi kèm `= 14` kể từ notice | `modr.appeal.window_days = 14` tính từ `delivered_at`; notice hoãn thì tính từ lúc giao | 18 |

---


Phụ lục này hoàn tất Phụ lục D bằng các state machine còn thiếu cho hội thoại, kiểm duyệt, dự đoán, thông báo, AI và bản phác V1/V2; quy tắc D.0 (HM-DATA-201..205) áp dụng nguyên vẹn, mọi trạng thái và chuyển tiếp dưới đây là [ĐÃ CHỐT] trừ ô ghi khác.

#### D.7 Hội thoại và thành viên (§7.2, §7.3)

| Trạng thái thành viên | Ý nghĩa | Chuyển tiếp hợp lệ | Trigger / actor | Tác dụng phụ |
|---|---|---|---|---|
| invited | Được mời vào nhóm, chưa chấp nhận | active, declined, expired, revoked | Người được mời; hết `chat.group.invite_ttl_hours` = 168; owner/admin hủy | Thông báo `chat.group_invite`; chỉ thấy tên, avatar nhóm, người mời, số thành viên |
| active | Thành viên | left, removed | Tự rời; owner/admin xóa (§7.2); staff | Tin hệ thống (HM-CHAT-106); `member_count` cập nhật cùng transaction; event `conversation.member_changed` |
| left, removed | Mất quyền | invited (removed chỉ do owner/admin mời lại) | — | Thu hồi subscription `conv:` ngay (F.8); REST và WS trả 404 |
| declined, expired, revoked | Lời mời kết thúc | invited (lời mời mới) | — | Không báo lý do cho người mời |

- HM-CHAT-202: `chat.group.invite_requires_acceptance` = true cho tới khi DM policy (Phụ lục C/J) quyết khác. Rời hoặc bị xóa thì mất quyền đọc lịch sử nhóm; replay dừng tại thời điểm mất quyền (M.13.5).
- HM-CHAT-203: mỗi nhóm luôn có đúng một owner `active` (G.3); owner rời thì chuyển quyền theo HM-CHAT-105 trong cùng transaction; thành viên cuối rời thì hội thoại chuyển `archived`.
- HM-CHAT-204: hội thoại 1:1 duy nhất cho mỗi cặp (`direct_key`); hai bên luôn `active`; "xóa hội thoại" chỉ đặt `hidden_at` phía người đó, hiện lại khi có tin mới; chặn không đổi membership mà làm mất quyền gửi (AC-COMM-02, AC-CHAT-05; phần hiển thị theo ma trận chặn của Phụ lục C/J).
- HM-ROOM-201: Match Room không tạo `conversation_members` cho người xem để tránh ghi khuếch đại lúc cao điểm; quyền đọc/gửi = tài khoản `active`, không có `room_mute` hiệu lực, phòng `active`; vào/ra phòng là subscribe/unsubscribe WebSocket.

| Trạng thái hội thoại | Ý nghĩa | Chuyển tiếp hợp lệ | Trigger / actor | Tác dụng phụ |
|---|---|---|---|---|
| scheduled | Match Room đã tạo, chưa mở | active | Tới giờ mở | Chưa gửi được |
| active | Bình thường | locked, archived, removed | — | — |
| locked | Chỉ đọc | active, archived, removed | Staff `lock_group`; Match Room hết giờ mở hoặc trận postponed/cancelled | Gửi → 409 `CONV_READ_ONLY`; event `conversation.state_changed` |
| archived, removed | Kết thúc | (kết thúc) | Thành viên cuối rời, hết retention; staff gỡ nhóm | Ẩn khỏi danh sách; bằng chứng giữ theo DEC-012 |

Giờ mở/đóng Match Room [ĐÃ CHỐT theo 02, DEC-015]: khuyến nghị mở trước kickoff `room.open_before_kickoff_minutes` = 60, khóa sau fulltime `room.readonly_after_fulltime_minutes` = 60, lưu tin `room.message_retention_days` = 30.

#### D.8 Báo cáo và case kiểm duyệt (§6.3, §16.2, AC-MODR-01)

- HM-MODR-201: `reports` lưu từng báo cáo, mỗi (reporter, target) chỉ một report mở (gửi lại trả report cũ, khớp M.13.4); `moderation_cases` gom theo target, mỗi target một case mở; report luôn kèm snapshot nội dung (HM-COMM-201).
- Đầu vào tiền kiểm [ĐÃ CHỐT theo 02, DEC-020]: khuyến nghị theo rủi ro, bài có media/link của tài khoản tạo chưa quá `modr.premod.account_age_days` = 7 ngày hoặc từng vi phạm vào `pending_moderation` (D.3); còn lại hậu kiểm.

| Trạng thái case | Ý nghĩa (nhãn AC-MODR-01) | Chuyển tiếp hợp lệ | Trigger / actor | Tác dụng phụ |
|---|---|---|---|---|
| new | Mới | in_review, resolved | Moderator nhận; tự đóng khi target đã bị xóa hoặc trùng | Event `report.created`; ưu tiên theo phụ lục moderation |
| in_review | Đang xử lý | escalated, resolved, new (trả hàng đợi) | Moderator | audit `modr.case_assigned` |
| escalated | Đang xử lý | in_review, resolved | Cấp cao hơn, pháp lý | audit `modr.case_escalated` |
| resolved | Đã xử lý, có `outcome`: `action_taken`, `no_violation`, `duplicate`, `target_gone` | (kết thúc) | Moderator | Reporter nhận `safety.report_update` không nêu biện pháp cụ thể; không lộ reporter; audit `modr.case_resolved` |

- HM-MODR-202: report tới sau khi case `resolved` tạo case mới có `previous_case_id`, không mở lại case cũ. Gỡ tự động chỉ theo rule khẩn cấp đã duyệt (§6.3): action mang `rule_id` và case vẫn cần người xem lại.

#### D.9 Moderation action (§6.3)

| Trạng thái | Ý nghĩa | Chuyển tiếp hợp lệ | Trigger / actor | Tác dụng phụ |
|---|---|---|---|---|
| active | Đang hiệu lực | expired, revoked | Moderator hoặc rule đã duyệt | Tính lại trạng thái target (D.3, D.4, D.6, HM-AUTH-201) cùng transaction; tạo `moderation_notice` và thông báo; suspend đóng WebSocket 4403; event `moderation.action_applied`; audit `modr.action_created` |
| expired | Hết `expires_at` | (kết thúc) | Job; quyền tính theo thời điểm request (HM-DATA-204) | Tính lại target; event `moderation.action_ended`; audit actor `system` |
| revoked | Bị thu hồi | (kết thúc) | Staff có quyền, lý do bắt buộc; appeal `overturned` hoặc `modified` | Khôi phục `previous_target_status` nếu không còn action khác |

- HM-MODR-203: loại action = 5 loại của §6.3 + `room_mute` (§7.3 "mute") + `lock_group` (§7.2 report group). `warn` không hạn chế, không hết hạn; `hide_content`, `remove_content` không có `expires_at`. Trạng thái target = action đang hiệu lực nặng nhất (remove > hide; suspend > restrict).

#### D.10 Kháng nghị (§6.3 "Appeal flow")

| Trạng thái | Ý nghĩa | Chuyển tiếp hợp lệ | Trigger / actor | Tác dụng phụ |
|---|---|---|---|---|
| submitted | Đã gửi | in_review, withdrawn | Target của action, trong `modr.appeal.window_days` = 14 kể từ notice | audit `modr.appeal_submitted`; event `appeal.submitted` |
| in_review | Đang xem | upheld, overturned, modified | Staff khác người tạo action | — |
| upheld, overturned, modified, withdrawn | Giữ nguyên, chấp nhận, giảm mức, user rút | (kết thúc) | Staff; user | overturned: revoke action; modified: revoke và tạo action nhẹ hơn có `replaces_action_id` cùng transaction; thông báo `safety.appeal_decided` |

- HM-MODR-204: một appeal cho mỗi action (`UNIQUE(action_id)`, trùng → 409 `MODR_APPEAL_EXISTS`); quá hạn → 409 `MODR_APPEAL_WINDOW_CLOSED`; quyết định là cuối cùng trong app.
- HM-AUTH-204 [ĐÃ CHỐT theo 02, DEC-048]: AC-AUTH-04 chặn user suspended khỏi API private nhưng §6.3 đòi có cách khiếu nại. Khuyến nghị: đăng nhập khi suspended nhận token scope `limited.suspended` chỉ dùng cho notice, appeal, xuất dữ liệu, yêu cầu xóa và logout (F.5); WebSocket vẫn bị từ chối.

#### D.11 Dự đoán (`predictions.status`, §9.2, §9.3, §25.1)

Tỷ số dùng để chấm, xử lý trận hoãn/dời/bỏ dở, cửa sổ chấm lại và thời điểm gắn rule version thuộc DEC-025 [ĐÃ CHỐT theo 02, BLOCKER cho scoring]; bảng chỉ cố định cơ chế.

| Trạng thái | Ý nghĩa | Chuyển tiếp hợp lệ | Trigger / actor | Tác dụng phụ |
|---|---|---|---|---|
| active | Sửa được tới deadline | active (sửa), locked, void | User PUT trước deadline = `kickoff_at` hiện hành − `pred.deadline_buffer_minutes` [ĐÃ CHỐT theo 02, §9.2] | `version` chỉ tăng khi tỷ số đổi; ghi `prediction_revisions`; audit `pred.updated` |
| locked | Quá deadline | scored, void | Thời điểm request (job chỉ đồng bộ cột) | Hiển thị dự đoán của người khác sau khóa theo DEC-005 |
| scored | Đã chấm bằng (rule version, result revision) | rescored, void | Kết quả `final` (G.2) | `prediction_scores` và `score_ledger` có khóa idempotency (G.3); thông báo `prediction.result` |
| rescored | Đã chấm lại; dữ liệu là `scored` với `score_revision` ≥ 2 | rescored, void | Provider sửa kết quả trong `pred.rescore_window_hours` = 72 [ĐÃ CHỐT theo 02] hoặc sửa lỗi rule được PO duyệt | Bút toán đảo và bút toán mới, không sửa dòng cũ; thông báo; audit `pred.rescore_executed` |
| void | Không tính điểm | (kết thúc); mở lại là bản ghi mới nếu DEC cho phép | Trận cancelled/postponed/abandoned theo DEC; staff có duyệt | Đảo điểm nếu đã chấm; thông báo |

- HM-PRED-201: `locked` không bao giờ quay về `active`; đổi giờ kickoff trước khi khóa thì deadline đi theo, sau khi khóa thì giữ khóa.
- HM-PRED-202: fixture chỉ nhận dự đoán khi đã gắn rule version `published` (nếu không → 409 `PRED_RULE_NOT_PUBLISHED`); chạy lại với cùng (prediction, rule version, result revision) không tạo bản ghi mới (mở rộng khóa của M.13.4 thêm `result_revision`).

#### D.12 Gửi thông báo (§15)

| Trạng thái | Ý nghĩa | Chuyển tiếp hợp lệ | Trigger / actor | Tác dụng phụ |
|---|---|---|---|---|
| in-app: unread | Chưa đọc | read, expired | Mở, PATCH read, read-all; hết `noti.inapp.retention_days` | Khi còn unread có thể được gom (tăng `actor_count`) |
| push: queued | Chờ gửi tới một thiết bị | suppressed, sending | Worker đọc outbox | `suppressed` ghi lý do: `preference_off`, `muted`, `quiet_hours`, `frequency_cap`, `blocked`, `recipient_ineligible`, `target_gone`, `duplicate` |
| push: sending | Đang gọi provider | sent, retry_wait, failed, token_invalid | Phản hồi FCM/APNs | `sent` = provider đã nhận, không phải đã hiển thị (PROMPT 08) |
| push: retry_wait | Chờ thử lại | sending, failed | Backoff, tối đa `noti.push.max_attempts` | Quá TTL push của loại → failed |
| push: suppressed, sent, failed, token_invalid | Kết thúc | (kết thúc) | — | `token_invalid` vô hiệu token (Phụ lục N (catalog thông báo) N.4) |

- HM-NOTI-201: điều kiện nhận (quyền xem, chặn, membership, trạng thái tài khoản) được kiểm tra lại lúc gửi, không chỉ lúc tạo.

#### D.13 Tin nhắn AI (`ai_messages.status`, §10.2, §10.3)

| Trạng thái | Ý nghĩa | Chuyển tiếp hợp lệ | Trigger / actor | Tác dụng phụ |
|---|---|---|---|---|
| pending | Đã nhận câu hỏi | streaming, blocked, failed | Server sau khi xác thực, quota, safety đầu vào (HM-AI-001) | Giữ chỗ quota nguyên tử (G.2) |
| streaming | Đang phát token qua SSE | completed, failed, blocked | Token đầu tiên | Client ngắt kết nối không hủy; lấy lại bằng `GET /ai/messages/{id}` |
| completed | Hoàn tất, có citation theo §10.3 | (kết thúc) | Hậu kiểm đạt | Chốt quota và `token_usage`; feedback/report gắn bản ghi (AC-AI-04) |
| failed | Lỗi provider hoặc quá `ai.request.timeout_seconds` = 60, `ai.stream.idle_timeout_seconds` = 20 | (kết thúc) | Hệ thống | Hoàn quota; phần dở không hiển thị như câu trả lời |
| blocked | Bị safety đầu vào hoặc hậu kiểm chặn (PII, injection, policy) | (kết thúc) | Hệ thống | Thông điệp từ chối chuẩn; tính quota nếu do câu hỏi, hoàn nếu do hậu kiểm câu trả lời |

- HM-AI-201: regenerate (khi flag bật) tạo assistant message mới có `regenerated_from` và tính quota như câu hỏi mới.
- Change Request (chưa duyệt) CR-011: nút "Dừng tạo câu trả lời".

#### D.14 V1/V2 (bản phác, flag OFF)

| Thực thể | Trạng thái và chuyển tiếp | Quy tắc |
|---|---|---|
| RDM profile (V2) | draft → active (consent và age gate theo DEC-004) ↔ paused → withdrawn → deleted; active/paused → suspended | `withdrawn` rời pool trong `rdm.consent_withdrawal_sla_seconds` = 60 [ĐÃ CHỐT theo 02, AC-RDM-04]. HM-RDM-201: đổi age cohort thì profile tự `paused`, cần consent mới, không mang ứng viên hay match sang cohort khác |
| RDM match (V2) | proposed → liked_one → mutual; proposed/liked_one → passed, expired (`rdm.match.response_ttl_hours` = 72); mutual → unmatched; mọi trạng thái → blocked | Chỉ `mutual` mở conversation (AC-RDM-02); bên kia chỉ thấy "không còn khả dụng" (HM-RDM-007); unmatched/blocked khóa conversation |
| Order (V1) | created → pending_payment → paid → fulfilled; pending_payment → failed, cancelled, expired (`econ.order.pending_ttl_minutes` = 30); paid/fulfilled → refunded; fulfilled → charged_back | HM-ECON-201: chỉ receipt/webhook đã xác minh chữ ký mới chuyển `paid`; idempotent theo `provider_transaction_id`; fulfilled cấp entitlement hoặc ghi `wallet_ledger` cùng transaction; hoàn/chargeback là bút toán đảo và thu hồi; số dư âm theo DEC-007 [ĐÃ CHỐT theo 02] |
| Subscription (V1) | pending → active ↔ grace_period → expired; active → cancel_scheduled → expired hoặc active; active/grace_period → revoked | Trạng thái chỉ lấy từ thông báo server-to-server và receipt store đã xác minh (§13.3); entitlement tính tại request từ `current_period_end` |
