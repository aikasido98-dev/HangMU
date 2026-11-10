# 13. Tin nhắn và Match Room (CHAT, ROOM)

## 13.1. Mục tiêu, phạm vi MVP, quyết định liên quan

Chương này quy định hội thoại 1:1 và nhóm, chính sách nhắn tin, lời mời, vòng đời tin nhắn và Match Room. Giao thức WebSocket chung (xác thực, envelope, heartbeat, kênh, replay, backpressure, mã đóng) thuộc 03; ở đây chỉ định nghĩa lệnh và sự kiện của CHAT, ROOM.

| Hạng mục | MVP |
| --- | --- |
| Hội thoại | 1:1 (`direct`), nhóm (`group`, tối đa `chat.group.max_members = 100`, vai trò owner/admin/member) |
| Nội dung | Chỉ chữ và emoji (DEC-009); tin hệ thống trong nhóm |
| Chính sách | "Ai có thể nhắn cho bạn", lời mời nhắn tin, lời mời nhóm luôn cần chấp nhận |
| An toàn | Đồng ý khi dùng tin nhắn lần đầu và báo cáo kèm tin do người báo cáo chọn (DEC-047); lọc từ khóa "chặn" và link bằng máy, không kiểm duyệt trước (DEC-020); chặn (DEC-019) |
| Kỹ thuật | `seq` theo hội thoại, resume sau reconnect, idempotency bằng `client_message_id`; REST là contract chuẩn, WS là đường nhanh |
| Match Room | Mỗi trận chính thức của MU một phòng, sau `feature.room.enabled`, chỉ mở khi admin bật cho trận và có moderator trực (DEC-015, DEC-021) |
| Lối vào | Segment "Bảng tin \| Tin nhắn" tab Community, badge tin chưa đọc trên tab, nút "Nhắn tin" ở PROF-02 (DEC-016) |
| Người dưới 18 tuổi (APR-002) | Tin nhắn 1:1, nhóm chat và Match Room theo ma trận 22 §22.5 (QT-14, QT-15); công tắc của phụ huynh `minor_settings.dm_enabled`, `minor_settings.group_chat_enabled`; che từ khóa "người lớn" trong phòng (22 §22.7); hết giờ chơi thì chặn REST và đóng kênh WS (22 §22.6) |
| Dữ liệu trận trong phòng (APR-002) | Header chỉ gồm đội, trạng thái, tỷ số trực tiếp nếu nguồn có (nhãn "có thể trễ"), "Cập nhật lúc"; không có tab Diễn biến, không đội hình (DEC-024) |

Quyết định áp dụng: DEC-009, 012, 013, 015, 016, 017, 018, 019, 020, 021, 022, 023, 024, 043, 047, 048, 050, 053, 054; chương 22 (MINR) cho mọi quy tắc người dưới 18 tuổi.

Ngoài MVP (không thiết kế, không code, không flag): [V1] ảnh trong tin, typing, read receipt, presence; [V1] poll trong phòng; [V1] chia phòng (DEC-010). Không có ở MVP theo DEC-024 (APR-002): tab Diễn biến của phòng, sự kiện trận (bàn thắng theo phút, thẻ, thay người, VAR) và frame chuyển tiếp sự kiện trận vào phòng. Cần CR: thu hồi tin (CR-002/CR-012), ghim hội thoại, link mời nhóm (CR-014), mute người dùng toàn app (CR-010/CR-013), link preview (CR-008), mention trong chat.

## 13.2. Yêu cầu

| ID | Yêu cầu | Nguồn |
| --- | --- | --- |
| HM-CHAT-001 | Gửi lại luôn dùng `client_message_id` cũ; server không tạo tin trùng | v2.0 §7.1, §7.4; P-A1 |
| HM-CHAT-101 | Ai được nhắn cho ai theo QT-03; người lạ vào Lời mời (CHAT-07) | P-E E.9.2 |
| HM-CHAT-102 | Nhấn giữ tin: Sao chép; Báo cáo (tin người khác); Gửi lại hoặc Xóa cục bộ (tin `failed` của mình). Không thu hồi tin đã gửi | P-E E.9.2 |
| HM-CHAT-103 | Tin `failed` hiện "Chưa gửi được · Chạm để gửi lại", dùng lại `client_message_id`; hàng đợi offline tự gửi trong `chat.offline_queue.max_age_seconds = 300` rồi chuyển `failed` | P-E E.9.2, E.9.8 |
| HM-CHAT-104 | Nhóm luôn riêng tư, không tìm kiếm được, chỉ vào qua lời mời đã chấp nhận; tên ≤ `chat.group.name_max_chars = 50` | v2.0 §7.2 |
| HM-CHAT-105 | Owner rời phải chọn người kế nhiệm; owner bị xóa tài khoản → admin tham gia lâu nhất, không có thì member tham gia lâu nhất | P-E E.9.2; P-G G.5 |
| HM-CHAT-106 | Tin hệ thống: tạo nhóm, thêm, tham gia, rời, gỡ, đổi tên, chuyển owner, phòng chỉ đọc, đổi slow mode; căn giữa; không báo cáo được | P-E E.9.2 |
| HM-CHAT-107 | URL http/https trong DM, nhóm là chữ chạm được, mở qua cảnh báo "Bạn sắp rời Hang MU tới {domain}"; không preview (DEC-050) | P-E E.9.2 |
| HM-CHAT-201 | "Đã giao", "đã đọc" không là trạng thái tin; `last_read_seq` chỉ để tính unread của chính người đó | P-D1 D.6 |
| HM-CHAT-202 | Rời hoặc bị gỡ khỏi nhóm thì mất quyền đọc toàn bộ lịch sử; replay và REST dừng ngay | P-D2 D.7 |
| HM-CHAT-203 | Mỗi nhóm luôn đúng một owner `active`; thành viên cuối rời → `archived` | P-D2 D.7 |
| HM-CHAT-204 | Một hội thoại 1:1 cho mỗi cặp (`direct_key`); "Xóa hội thoại" chỉ đặt `hidden_at` phía mình, hiện lại khi có tin mới | P-D2 D.7 |
| HM-CHAT-205 | `seq` tăng liên tục theo hội thoại, cấp trong transaction sau khi khóa dòng `conversations`; đồng bộ bằng `after_seq` | P-F F.2 |
| HM-CHAT-206 | Khóa dòng hội thoại là điểm tuần tự hóa; chỉ ghi theo lô khi load test chứng minh nghẽn | P-F F.2 |
| HM-CHAT-207 | `POST /messages` là contract chuẩn; WS `message.send` dùng cùng domain service, validation, rate limit, idempotency | P-F F.6 |
| HM-CHAT-208 | Read marker lưu `max(cũ, mới)` ≤ `last_seq`; gửi tin tự nâng marker người gửi; unread = tin `visible` của người khác có `seq > last_read_seq` | P-F F.6 |
| HM-CHAT-209 | Typing, read receipt, presence là [V1]: không flag, không frame, không cột dữ liệu | DEC-009, DEC-013 |
| HM-CHAT-501 | `dm_allow_from` ∈ {everyone, following, mutual, nobody}, mặc định `chat.dm.default_allow_from = everyone` cho người từ 18 tuổi; người dưới 18 tuổi theo QT-14 (mặc định `mutual`, chỉ chọn `mutual` hoặc `nobody`) | P-C C.3; APR-002, 22 §22.5 |
| HM-CHAT-502 | Định tuyến tin đầu tiên theo QT-03 | P-C C.3 |
| HM-CHAT-503 | Lời mời nhắn tin theo QT-04 | P-C C.3 |
| HM-CHAT-504 | Lời mời nhóm theo QT-05 | P-C C.3 |
| HM-CHAT-505 | Tài khoản mới không gửi link trong DM, nhóm; domain chặn bị từ chối khi gửi | P-C C.3 |
| HM-CHAT-506 | Tin 1–`chat.message.max_chars = 2000` ký tự sau chuẩn hóa QT-01 | DEC-009 |
| HM-CHAT-507 | Đồng ý QT-08 là điều kiện để dùng tin nhắn | DEC-047 |
| HM-CHAT-508 | Lọc khi gửi chỉ gồm từ khóa "chặn" và domain chặn; khớp thì từ chối, không lưu, không người đọc; không kiểm duyệt trước | DEC-020, DEC-047 |
| HM-CHAT-509 | Báo cáo từ chat theo QT-09 | DEC-047 |
| HM-CHAT-510 | Hiệu lực chặn theo QT-10 ở REST, WS, push | DEC-019; v2.0 AC 25 |
| HM-CHAT-511 | Mute hội thoại theo QT-12 | v2.0 §7.1 |
| HM-CHAT-512 | Quyền nhóm theo QT-06; vai trò nhóm không có quyền ngoài nhóm | v2.0 §7.2 |
| HM-CHAT-513 | Xóa tài khoản: tin của người đó hiện "Tin nhắn đã bị xóa"; gỡ membership; chuyển owner (HM-CHAT-105) | DEC-012 |
| HM-CHAT-514 | Giới hạn chống spam QT-11, chung bucket REST và WS | v2.0 AC 24 |
| HM-CHAT-515 | Badge tab Community = tổng tin chưa đọc trong hội thoại đã chấp nhận, không mute; tối đa `chat.unread.display_cap = 99`, vượt hiện "99+" | DEC-016 |
| HM-CHAT-516 | Tin DM, nhóm không tự xóa (`chat.message.retention_days = 0`); tin phòng theo HM-ROOM-209 | DEC-012 |
| HM-CHAT-517 | `restricted` scope `message` không gửi tin, scope `group_invite` không mời; `suspended` không vào chat, không WS | DEC-048 |
| HM-CHAT-518 | Tên, mô tả, quy tắc nhóm qua lọc từ khóa "chặn"; tên nhóm qua danh sách tên dành riêng và từ dễ nhầm là báo chí | DEC-053 |
| HM-CHAT-519 | Ảnh nhóm chỉ upload khi `feature.comm.media_image.enabled = true`; khi tắt chọn từ bộ ảnh có sẵn | DEC-017 |
| HM-CHAT-520 | Tin nhắn 1:1 có người dưới 18 tuổi theo QT-14: `under_13` không có; `13_15` chỉ khi phụ huynh bật `minor_settings.dm_enabled` và chỉ với người dưới 18 tuổi đã theo dõi lẫn nhau; `16_17` chỉ với người đã theo dõi lẫn nhau; không có lời mời nhắn tin tới hoặc từ người dưới 18 tuổi | APR-002; 22 §22.5 |
| HM-CHAT-521 | Nhóm chat có người dưới 18 tuổi theo QT-14: `under_13` không có; `13_15` chỉ khi phụ huynh bật `minor_settings.group_chat_enabled` và chỉ trong nhóm mà mọi thành viên `active`, `invited` dưới 18 tuổi; `16_17` chỉ khi người mời là người đã theo dõi lẫn nhau | APR-002; 22 §22.5 |
| HM-CHAT-522 | Không lộ tuổi của người khác: bị chặn vì tuổi hoặc cài đặt phụ huynh của người kia thì trả đúng lỗi và thông điệp chung như các lý do khác (`CHAT_SEND_NOT_ALLOWED`, `not_allowed`, `NOT_FOUND`, `message_mode = none`). `MINR_AGE_RESTRICTED`, `MINR_GUARDIAN_DISABLED` chỉ trả khi lý do là nhóm tuổi hoặc cài đặt phụ huynh của chính người gọi | APR-002; 22 §22.5 |
| HM-CHAT-523 | Hết giờ chơi (người dưới 18 tuổi, `minr.playtime.scope = whole_app`): mọi endpoint CHAT, ROOM trả 403 `MINR_PLAYTIME_EXCEEDED`; kênh `conv:`, `room:` đóng mã `4403`, lý do `playtime_exceeded` (QT-16) | APR-002; 22 HM-MINR-305, HM-MINR-307 |
| HM-CHAT-524 | Khu vực phụ huynh chỉ nhận siêu dữ liệu hội thoại của trẻ (nickname người kia hoặc tên nhóm, số tin, lần cuối), không bao giờ nhận nội dung tin (QT-17) | APR-002; 22 §22.4 |
| HM-CHAT-525 | Consent `chat_messaging` của người dưới 16 tuổi do phụ huynh cấp khi bật tin nhắn hoặc nhóm chat; người từ 16 tuổi tự cấp (QT-08) | APR-002; 22 §22.3; Luật 91 Đ24 |
| HM-ROOM-201 | Phòng không tạo `conversation_members` cho người xem; vào/ra = subscribe/unsubscribe `room:{id}` | P-D2 D.7 |
| HM-ROOM-202 | Mỗi trận chính thức của đội 1 nam MU đúng một phòng do hệ thống tạo; giao hữu không có phòng | DEC-015, DEC-024 |
| HM-ROOM-203 | Phòng chỉ mở khi đủ: `feature.room.enabled = true`, admin bật phòng cho trận, ≥ `room.min_moderators_on_duty = 1` moderator được phân công trực | DEC-015, DEC-021 |
| HM-ROOM-204 | Lịch mở, chỉ đọc, xóa theo trạng thái trận (13.4.5) | DEC-015 |
| HM-ROOM-205 | Tin phòng chỉ chữ, emoji, ≤ `room.message.max_chars = 280`; không link, ảnh, mention | DEC-015 |
| HM-ROOM-206 | Slow mode mỗi người, mặc định `room.slow_mode.default_seconds = 10`, moderator chỉnh 0–`room.slow_mode.max_seconds = 120` | DEC-015 |
| HM-ROOM-207 | Trần `room.rate.max_messages_per_second = 20` tin chấp nhận/giây/phòng; vượt → 429 `ROOM_BUSY`, thông báo thân thiện | DEC-015 |
| HM-ROOM-208 | Moderator: xóa tin, mute người trong phòng (10 phút tới hết phòng), slow mode khẩn, đóng phòng | DEC-015 |
| HM-ROOM-209 | Tin phòng bị xóa cứng sau `room.message_retention_days = 30` ngày kể từ khi phòng `locked` | DEC-015 |
| HM-ROOM-210 | Header lấy dữ liệu qua kênh `fixture:{id}` (14_MATCH): hai đội, trạng thái, tỷ số trực tiếp nếu nguồn có kèm nhãn "có thể trễ", "Cập nhật lúc". Không có tab Diễn biến, không đội hình, không sự kiện trận, không video. Phòng không lưu bản sao dữ liệu trận | v2.0 §7.3; DEC-024 (APR-002); HM-GOV-005 |
| HM-ROOM-211 | Tin của người bị chặn hiển thị thu gọn với người chặn | DEC-019 |
| HM-ROOM-212 | Chỉ hiện số người đang xem, không danh sách | P-F F.8 |
| HM-ROOM-213 | Báo cáo tin phòng được ưu tiên "Match Room đang live" (18_MODR) | P-J HM-MODR-507 |
| HM-ROOM-214 | Người `under_13`, `13_15` chỉ đọc phòng: gửi → 403 `MINR_AGE_RESTRICTED`, ROOM-01 ẩn composer (QT-15) | APR-002; DEC-015; 22 §22.5 |
| HM-ROOM-215 | Người `16_17` gửi được tin phòng với slow mode hiệu lực = max(`slow_mode_seconds` của phòng, `minr.room.slow_mode_seconds = 30`) và lọc từ khóa mức chặt nhất (QT-15) | APR-002; DEC-015; 22 §22.5 |
| HM-ROOM-216 | Tin phòng khớp từ khóa "người lớn" hoặc bị moderator gắn `adults_only`: người xem dưới 18 tuổi thấy bản che hoặc "Nội dung đã ẩn", người lớn thấy nhãn "Nội dung không phù hợp với trẻ em" (QT-15) | APR-002; 22 HM-MINR-401…403 |
| HM-ROOM-217 | Tab Dự đoán của ROOM-01 chỉ hiện khi `feature.pred.enabled = true` (Dự đoán là trò chơi G2, chờ X-03) | DEC-022 (APR-002) |

## 13.3. Quy tắc nghiệp vụ

**QT-01. Chuẩn hóa nội dung.** NFC; bỏ khoảng trắng đầu cuối, ký tự điều khiển, zero-width, bidi override. Rỗng → 422 `VALIDATION_FAILED`. Đếm độ dài theo grapheme. Trường ngoài `conversation_id`, `client_message_id`, `body` → 422. Hiển thị như văn bản thuần.

**QT-02. Đường gửi.** Trong một transaction: (1) giờ chơi QT-16, quyền QT-07, nhóm tuổi và cài đặt phụ huynh QT-14 (DM, nhóm) hoặc QT-15 (phòng), đồng ý QT-08, chặn QT-10, restrict, trạng thái hội thoại; (2) rate limit QT-11, với phòng thêm QT-13 (slow mode hiệu lực theo QT-15); (3) lọc HM-CHAT-508, HM-CHAT-505, HM-ROOM-205, với tin phòng thêm từ khóa "người lớn" theo QT-15; (4) `SELECT … FOR UPDATE` dòng `conversations`; nếu (`sender_id`, `client_message_id`) đã có: cùng `request_hash` trả bản cũ (`replayed = true`), khác hội thoại hoặc nội dung → 422 `IDEMPOTENCY_KEY_REUSED`; (5) tăng `last_seq`, ghi tin (tin phòng kèm `audience_restriction` theo QT-15), ghi outbox `message.created`; commit rồi publish. Lỗi ở bước 1–3 không tiêu `seq`, không lưu kết quả idempotency.

**QT-03. Tin đầu tiên của hội thoại 1:1** (chưa có hội thoại, hoặc lời mời chưa chấp nhận). X gửi cho Y, xét theo thứ tự. Khi X hoặc Y dưới 18 tuổi, QT-14 chạy trước bảng này; không đạt QT-14 thì từ chối, đạt thì bảng này chỉ còn dòng chặn, trạng thái và `nobody`, mọi trường hợp còn lại vào hộp chính (không bao giờ tạo lời mời):

| Điều kiện | Kết quả |
| --- | --- |
| Chặn bất kỳ chiều; Y không `active`/`restricted`; `dm_allow_from` của Y = `nobody` | Từ chối |
| `mutual` | Hộp chính nếu theo dõi lẫn nhau, không thì từ chối |
| `following` | Hộp chính nếu Y theo dõi X, không thì từ chối |
| `everyone` | Hộp chính nếu Y theo dõi X, không thì Lời mời (QT-04) |

Mọi từ chối: 403 `CHAT_SEND_NOT_ALLOWED`, thông điệp `chat.composer.unavailable`, giống hệt nhau. Hội thoại đã chấp nhận không bị ảnh hưởng khi Y đổi cài đặt; chỉ chặn làm dừng. Ngoại lệ: hội thoại có người dưới 18 tuổi kiểm lại QT-14 ở mỗi lần gửi và mỗi lần đọc. `POST /conversations {type: direct}` chỉ kiểm bảng này và trả `mode = direct | request`; lời mời chỉ sinh khi X gửi tin đầu.

**QT-04. Lời mời nhắn tin.**
- Khi lời mời `pending`, X gửi tối đa `chat.dm.request.max_messages_before_accept = 1` tin; tin tiếp → 409 `CHAT_REQUEST_PENDING`.
- Y thấy lời mời ở CHAT-07, link hiện chữ không bấm được. Hành động: Chấp nhận (hội thoại thường), Từ chối (ẩn với Y, không báo X), Chặn (lời mời `cancelled`), Báo cáo. Đọc lời mời không báo X.
- Hết hạn sau `chat.dm.request.expiry_days = 30` ngày. Với X, lời mời bị từ chối hiện "Đang chờ chấp nhận" tới `expires_at`, sau đó "Lời mời đã hết hạn", giống hệt lời mời hết hạn thật.
- X không tạo lời mời mới tới Y trong `chat.dm.request.resend_cooldown_days = 30` ngày kể từ `expires_at` lời mời trước (như nhau cho từ chối và hết hạn).
- Lời mời mới mỗi ngày: `chat.dm.request.max_new_per_day = 5` (tài khoản mới) / `30`. Một push `chat.request` mỗi lời mời.

**QT-05. Lời mời nhóm.**
- Chỉ owner, admin mời. Người được mời phải thỏa `dm_allow_from` của họ đối với người mời (luật như QT-03; `everyone` cho phép mọi người), không có chặn, và thỏa QT-14 khi người được mời hoặc một thành viên của nhóm dưới 18 tuổi; không thỏa → `not_allowed` chung.
- Mọi lời mời cần chấp nhận, hiện ở CHAT-07 (tên, ảnh, người mời, số thành viên, quy tắc); trước khi chấp nhận không thấy tin. Hết hạn sau `chat.group.invite_expiry_days = 7` ngày; owner, admin hủy được. Không báo lý do từ chối.
- `active` + `invited` ≤ `chat.group.max_members = 100`; vượt → 409 `CONV_MEMBER_LIMIT`. Lời mời nhóm mỗi ngày: `chat.group.invites_per_day = 5` / `30`. Không có link mời, không nhóm công khai.

**QT-06. Quyền trong nhóm.**

| Hành động | owner | admin | member |
| --- | --- | --- | --- |
| Gửi, đọc, mute, rời, báo cáo nhóm hoặc thành viên | Có | Có | Có |
| Mời, hủy lời mời, gỡ member, sửa tên/ảnh/mô tả/quy tắc | Có | Có | Không |
| Gỡ admin, cấp/thu admin, chuyển owner | Có | Không | Không |
| Xóa tin người khác, khóa hoặc gỡ nhóm | Chỉ staff qua 18_MODR | | |

Tạo nhóm: người tạo là owner, mời ≥ 2 người. Owner rời phải truyền `successor_user_id` là thành viên `active`; thiếu → 409 `CHAT_OWNER_MUST_TRANSFER`; owner là thành viên `active` duy nhất thì rời được và nhóm `archived`. Vai trò nhóm gọi API ngoài nhóm → 403.

**QT-07. Quyền truy cập.** Chỉ thành viên `active` đọc, subscribe, gửi. Người khác (kể cả `invited`, `left`, `removed`) dùng ID thật nhận 404 `NOT_FOUND` ở REST và bị từ chối subscribe. Kiểm ở mỗi request và mỗi lần subscribe; mất quyền thì `subscription.revoked` và ngừng giao ngay (03).

**QT-08. Đồng ý khi dùng tin nhắn lần đầu (DEC-047).** Consent `chat_messaging` có version (20_PRIV). Chưa có version hiện hành → mọi endpoint CHAT trừ `/me/chat-settings` và subscribe `conv:` trả 403 `CHAT_CONSENT_REQUIRED`. Match Room không cần consent này. Sheet (key `chat.consent.*`) nêu đủ:
1. Tin nhắn chỉ gồm chữ và emoji.
2. Trước khi gửi, máy tự động kiểm tra để chặn từ ngữ bị cấm và link độc hại; không có người đọc.
3. Hang MU không đọc toàn bộ cuộc trò chuyện, không dùng người xem tin nhắn riêng.
4. Khi báo cáo, bạn tự chọn tin gửi kèm và đội kiểm duyệt chỉ xem các tin đó; khi bạn bị báo cáo, đội kiểm duyệt có thể xem các tin người báo cáo đã gửi kèm.
5. Tin nhắn chỉ được cung cấp cho cơ quan nhà nước có thẩm quyền khi có yêu cầu hợp lệ theo pháp luật.
6. Bạn chọn ai được nhắn cho bạn, có thể chặn và báo cáo bất cứ lúc nào; link Điều khoản và Chính sách quyền riêng tư.

Nút "Đồng ý và tiếp tục" (không tick sẵn) và "Để sau" (về Bảng tin).

Người dưới 18 tuổi (APR-002, HM-CHAT-525):
- `16_17`: tự đồng ý như người lớn.
- `13_15`: consent `chat_messaging` do phụ huynh cấp ở AUTH-16 hoặc MINR-01 khi bật `minor_settings.dm_enabled` hoặc `minor_settings.group_chat_enabled`; màn của phụ huynh hiện đủ 6 ý trên, lưu ở `guardian_consents` (22 §22.13). Trẻ chỉ thấy sheet đọc với nút "Mình đã hiểu", không tự cấp consent. Phụ huynh rút consent thì như tắt cả hai công tắc (QT-14).
- `under_13`: không có tin nhắn, không hiện sheet.

**QT-09. Báo cáo từ chat (DEC-047).** Bề mặt: nhấn giữ tin, CHAT-04 (nhóm), CHAT-05 (thành viên), CHAT-07 (lời mời); gửi qua `POST /reports` (18_MODR).
- DM, nhóm: tin bị báo cáo luôn được chọn; người báo cáo chọn thêm tối đa `chat.report.max_attached_messages = 20` tin cùng hội thoại họ đang xem được; bắt buộc tick "Tôi đồng ý gửi {n} tin nhắn đã chọn cho đội kiểm duyệt Hang MU" (thiếu → 422). Server kiểm từng tin cùng hội thoại, người báo cáo `active`, tin `visible` với họ (sai → 422) rồi lưu snapshot vào bằng chứng report.
- Moderator chỉ xem snapshot. Không có API hay màn admin đọc hội thoại DM, nhóm.
- Match Room công khai: báo cáo không cần chọn tin; moderator xem dòng thời gian phòng ở ADM-17.
- Báo cáo có người dưới 18 tuổi là người báo cáo, người bị báo cáo hoặc thành viên của hội thoại: 18_MODR xếp tối thiểu S1 (DEC-021, APR-002). Người lớn tìm cách tiếp cận trẻ em qua tin nhắn xử lý theo 22 HM-MINR-603 (S0).

**QT-10. Chặn trong chat (DEC-019).** A chặn B:

| Bề mặt | Hiệu lực |
| --- | --- |
| 1:1 | Không bên nào gửi được (REST, WS); lịch sử giữ để báo cáo. A thấy `chat.composer.blocked_by_me`, B thấy `chat.composer.unavailable` |
| Hội thoại, lời mời mới | Không tạo được; lời mời `pending` giữa hai người → `cancelled` |
| Nhóm chung | Cả hai ở lại. Tin của B thu gọn với A ("Tin nhắn từ người bạn đã chặn · Hiện"); banner một lần "Nhóm có người bạn đã chặn"; không mời nhau; A không nhận push do tin của B |
| Match Room | Tin của B thu gọn với A |

Cờ `collapsed` do server tính theo người xem: REST trả trong từng tin; node WS gắn vào `message.created` theo danh sách chặn của người giữ kết nối. Hiệu lực từ request đầu tiên sau commit.

**QT-11. Chống spam.** "Tài khoản mới" = tuổi < `modr.premod.new_account_hours = 72` giờ (18_MODR).

| Giới hạn | Mới | Thường |
| --- | --- | --- |
| Tin/phút, mọi hội thoại và phòng: `chat.message.rate_per_minute` | 10 | 30 |
| Burst: `ratelimit.chat_send.per_10_seconds` (03) | 10 | 10 |
| Lời mời nhắn tin/ngày; lời mời nhóm/ngày | 5; 5 | 30; 30 |
| Link trong DM, nhóm: `chat.dm.links.new_account_allowed = false` | Không | Có |

Vượt → 429 `RATE_LIMITED` kèm `Retry-After`; UI hiện `common.error.rate_limited` với số giây, không hiện mã. Vi phạm lặp lại xử lý theo 03, không tự restrict.

**QT-12. Mute hội thoại.** `chat.mute.options = 1h, 8h, 24h, 7d, until_unmuted` (vô thời hạn lưu `muted_until = 9999-12-31T00:00:00Z`). Đang mute: không push `chat.message`, unread vẫn tăng, không cộng vào badge tab.

**QT-13. Slow mode, trần phòng.** Kiểm theo thứ tự: rate limit cá nhân → slow mode → trần phòng.
- Slow mode: khóa Redis `room:{id}:last:{user_id}` TTL = `slow_mode_seconds`; gửi sớm → 429 `SLOW_MODE_ACTIVE` kèm `retry_after_ms`. 0 = tắt.
- Trần: token bucket `room:{id}:rate`, dung lượng và tốc độ nạp 20/giây. Hết → 429 `ROOM_BUSY`, `retry_after_ms = 1000`, chuỗi `room.error.busy` "Phòng đang rất sôi động. Bạn thử gửi lại sau vài giây nhé." Tin bị từ chối không lưu, không tính slow mode.

**QT-14. Tin nhắn 1:1 và nhóm chat của người dưới 18 tuổi (APR-002, 22 §22.5).** Server kiểm ở mọi REST, mọi lệnh WS và mỗi lần subscribe `conv:`, dùng `age_band` hiện hành của mọi bên tại thời điểm request (22 §22.2) và `minor_settings` của trẻ (22 §22.13). "Theo dõi lẫn nhau" lấy từ 11_PROF tại thời điểm request.

| Bối cảnh | `under_13` | `13_15` | `16_17` |
| --- | --- | --- | --- |
| Hội thoại 1:1: tạo, gửi | Không có | Cần `minor_settings.dm_enabled = true`; người kia dưới 18 tuổi và hai bên theo dõi lẫn nhau | Hai bên theo dõi lẫn nhau |
| Lời mời nhắn tin (QT-04) | Không có | Không có | Không có |
| Nhóm: tạo, được mời, chấp nhận lời mời, gửi, đọc | Không có | Cần `minor_settings.group_chat_enabled = true`; mọi thành viên `active`, `invited` của nhóm dưới 18 tuổi | Được mời khi người mời theo dõi lẫn nhau với mình; tạo nhóm được |
| `dm_allow_from` | Không áp dụng | Mặc định `mutual`; chỉ nhận `mutual`, `nobody` | Mặc định `mutual`; chỉ nhận `mutual`, `nobody` |

Quy tắc:
1. **Mã lỗi (HM-CHAT-522).** Bị chặn vì nhóm tuổi của chính người gọi → 403 `MINR_AGE_RESTRICTED`; vì phụ huynh của chính người gọi tắt công tắc hoặc rút consent → 403 `MINR_GUARDIAN_DISABLED`. Bị chặn vì tuổi, quan hệ theo dõi hoặc cài đặt phụ huynh của người kia → đúng phản hồi chung của lý do khác: tin đầu và gửi tin → 403 `CHAT_SEND_NOT_ALLOWED` kèm `chat.composer.unavailable`; mời nhóm → `invite_results[].not_allowed`; chấp nhận lời mời nhóm không còn đạt điều kiện → 404 `NOT_FOUND`; `message_mode = none` (11_PROF). Không trường, không mã lỗi, không độ trễ nào phân biệt được lý do tuổi.
2. **Tin đầu tiên.** Hội thoại 1:1 có người dưới 18 tuổi chỉ đi thẳng vào hộp chính khi đạt bảng trên; không đạt thì từ chối. Không bao giờ tạo `message_requests` khi một bên dưới 18 tuổi.
3. **`dm_allow_from`.** Người dưới 18 tuổi không có dòng `chat_user_settings` thì coi là `mutual`. `PUT /me/chat-settings` với `everyone` hoặc `following` từ người dưới 18 tuổi → 422 `VALIDATION_FAILED`. Tròn 18 tuổi giữ nguyên giá trị đang có; người dùng tự nới (22 HM-MINR-002).
4. **Hội thoại 1:1 đang có mà điều kiện không còn** (hủy theo dõi, người kia tròn 18 tuổi, sửa ngày sinh): cả hai bên không gửi được (phản hồi theo quy tắc 1); lịch sử vẫn đọc được.
5. **Nhóm có thành viên `13_15` mà điều kiện không còn** (một thành viên tròn 18 tuổi hoặc sửa ngày sinh): thành viên `13_15` bị coi như không `active` theo QT-07 (404, không subscribe, ẩn khỏi CHAT-01) tới khi điều kiện đúng lại. Membership giữ nguyên, không có tin hệ thống, người khác trong nhóm không được báo lý do.
6. **Mời vào nhóm.** Người được mời từ 18 tuổi vào nhóm có thành viên `13_15` ở `active` hoặc `invited` → `not_allowed`. Người dưới 18 tuổi được mời → kiểm bảng trên với người mời và nhóm.
7. **Phụ huynh tắt công tắc hoặc rút consent `chat_messaging`.** Hiệu lực từ request đầu tiên sau commit:
   - `dm_enabled = false`: mọi endpoint của hội thoại 1:1 với trẻ → 403 `MINR_GUARDIAN_DISABLED`; kênh `conv:` 1:1 của trẻ nhận `subscription.revoked` lý do `guardian_disabled`;
   - `group_chat_enabled = false`: như trên với nhóm; lời mời nhóm đang `invited` của trẻ không chấp nhận được và hết hạn theo QT-05;
   - dữ liệu, membership giữ nguyên; người kia nhận phản hồi chung theo quy tắc 1; bật lại thì trẻ đọc lại được lịch sử;
   - CHAT-01 của trẻ hiện `chat.minor.disabled_by_guardian` "Tin nhắn đang tắt. Phụ huynh của bạn có thể bật trong Khu vực phụ huynh"; badge tab Community không đếm hội thoại bị tắt.
8. **`under_13`.** Segment Tin nhắn hiện `chat.minor.not_available` "Tin nhắn chưa dành cho độ tuổi của bạn", không sheet consent, không badge. Mọi endpoint của hội thoại 1:1 và nhóm (gồm `GET /conversations`, `POST /conversations`, `POST /messages` vào hội thoại 1:1 hoặc nhóm) → 403 `MINR_AGE_RESTRICTED`; `GET /me/chat-settings` và các endpoint đọc Match Room vẫn dùng được (QT-15).
9. **Tìm người ở CHAT-03.** Dùng tìm kiếm người dùng của 11_PROF (đã lọc theo 22 §22.5). Người không nhắn được hiện "Không thể nhắn tin cho người này", giống mọi lý do khác.

**QT-15. Match Room cho người dưới 18 tuổi (APR-002, DEC-015, 22 §22.5, §22.7).**
- **Đọc:** mọi nhóm tuổi đọc phòng như người lớn (subscribe `room:`, `GET …/messages`), không cần consent `chat_messaging`.
- **`under_13`, `13_15`:** chỉ đọc. Gửi → 403 `MINR_AGE_RESTRICTED`. ROOM-01 ẩn composer, hiện `room.minor.read_only` "Bạn đang xem phòng. Gửi tin trong phòng dành cho người từ 16 tuổi".
- **`16_17`:** gửi được.
  - Slow mode hiệu lực = max(`conversations.slow_mode_seconds`, `minr.room.slow_mode_seconds = 30`), kể cả khi moderator đặt 0. Khóa Redis `room:{id}:last:{user_id}` dùng TTL hiệu lực này. `GET /fixtures/{id}/room` và `room.state` trả `slow_mode_seconds` hiệu lực theo người nhận.
  - Lọc mức chặt nhất: ngoài từ khóa "chặn", tin khớp danh sách từ khóa "người lớn" (18_MODR) → 422 `CHAT_MESSAGE_REJECTED`, không lưu.
- **Nhãn `adults_only` cho tin phòng** (22 HM-MINR-401…403):
  - Khi lưu tin phòng của người lớn, khớp danh sách từ khóa "người lớn" → `audience_restriction = adults_only` và lưu `body_masked` (mỗi grapheme của đoạn khớp thay bằng `*`).
  - Moderator gắn `adults_only` cho cả tin (18_MODR) → `audience_restriction = adults_only`, `body_masked = NULL`; outbox `message.audience_changed`.
  - Người xem dưới 18 tuổi: REST, replay và `room.messages` trả `body = body_masked`, `masked = true`; nếu `body_masked = NULL` thì `body = null` và client hiện "Nội dung đã ẩn". Bản gốc không bao giờ được gửi tới kết nối hay request của người dưới 18 tuổi.
  - Người xem từ 18 tuổi: nhận bản gốc, client hiện nhãn "Nội dung không phù hợp với trẻ em".
  - Node WS tính bản hiển thị theo `age_band` của người giữ kết nối, cùng chỗ tính `collapsed` (QT-10).
- Tin nhắn 1:1 và nhóm không gắn `adults_only` ở MVP (`audience_restriction = all`).

**QT-16. Hết giờ chơi (APR-002, 22 §22.6).** Áp cho người dưới 18 tuổi đã dùng hết giới hạn trong ngày khi `minr.playtime.scope = whole_app` (mặc định, X-13). Khi `minr.playtime.scope = game_screens`, CHAT và ROOM không thuộc phạm vi tính giờ và QT-16 không áp.
- **REST:** mọi endpoint người dùng ở 13.6 → 403 `MINR_PLAYTIME_EXCEEDED`, trừ `GET, PUT /me/chat-settings` (Cài đặt). Báo cáo an toàn qua `POST /reports` (18_MODR) vẫn gửi được, kể cả báo cáo kèm tin đã có trên thiết bị (QT-09).
- **WebSocket (HM-MINR-307):** server gửi cho từng kênh `conv:`, `room:` đang subscribe frame `subscription.revoked {channel, code: 4403, reason: playtime_exceeded}` và ngừng giao; subscribe mới vào hai loại kênh này bị từ chối cùng mã và lý do. Kênh `user:` chỉ còn sự kiện an toàn và hệ thống của 03; không giao `conversation.updated`, `room.restriction`.
- **Client:** hiện MINR-03; không gửi hàng đợi offline (tin `queued` chuyển `failed` theo HM-CHAT-103). Sau 00:00 giờ Việt Nam client subscribe lại với `last_seq` và nhận replay như khi reconnect.

**QT-17. Dữ liệu cho Khu vực phụ huynh (APR-002, 22 §22.4).** CHAT cung cấp cho MINR, qua service nội bộ, danh sách hội thoại 1:1 và nhóm mà trẻ là thành viên: `conversation_id`, `type`, nickname người kia (1:1) hoặc tên nhóm, số tin của hội thoại, `last_message_at`. Không trả `body`, `last_message_preview`, `system_payload`, danh sách thành viên nhóm hay tin Match Room. Không có API nào cho phụ huynh hoặc admin đọc nội dung DM, nhóm (QT-09 giữ nguyên). Audit `minr.guardian_action` do 22 ghi.

## 13.4. Trạng thái

Áp D.0 (P-D1): client gửi lệnh, không gửi trạng thái đích; chuyển tiếp không hợp lệ → 409 `STATE_TRANSITION_INVALID`; mốc thời gian, audit, outbox cùng transaction; quyền tính theo thời điểm request (`expires_at <= now()` coi như hết hạn).

**13.4.1. Tin nhắn (`messages.status`).** Client (không lưu DB): `composing → queued → sending → sent | failed`, tự thử lại tối đa `chat.client.auto_retry_max = 3` lần.

| Trạng thái | Chuyển tới | Trigger | Tác dụng phụ |
| --- | --- | --- | --- |
| visible | removed_by_moderator, erased | `remove_content` (18_MODR); xóa tài khoản người gửi tại T0 | Outbox `message.removed`; WS `message.deleted` |
| removed_by_moderator | visible | Action bị thu hồi, kháng nghị chấp nhận | Tombstone "Tin nhắn đã bị gỡ"; nội dung giữ làm bằng chứng, không trả qua API người dùng; khôi phục phát lại `message.created` cùng `seq` |
| erased | (kết thúc) | — | Tombstone "Tin nhắn đã bị xóa"; `body = NULL` |

Tin phòng hết hạn lưu giữ bị xóa cứng, không qua trạng thái.

**13.4.2. Lời mời nhắn tin (`message_requests.status`).** `pending` → `accepted` (Y chấp nhận), `declined` (Y từ chối; `hidden_at` phía Y), `cancelled` (chặn bất kỳ chiều hoặc một bên bị xóa tài khoản), `expired` (job sau `expires_at`). Trạng thái kết thúc không chuyển tiếp.

**13.4.3. Thành viên nhóm (`conversation_members.state`).**

| Trạng thái | Chuyển tới | Trigger | Tác dụng phụ |
| --- | --- | --- | --- |
| invited | active, declined, expired, revoked | Người được mời; job sau 7 ngày; owner/admin hủy | `chat.request`; outbox `conversation.member_changed` |
| active | left, removed | Tự rời; owner/admin gỡ; xóa tài khoản | Tin hệ thống; `member_count` cùng transaction; `subscription.revoked` |
| left, removed, declined, expired, revoked | invited | Lời mời mới (QT-05) | Không báo lý do cho người mời |

Thành viên 1:1 luôn `active`; chặn không đổi membership.

**13.4.4. Hội thoại 1:1, nhóm (`conversations.status`).** `active` → `locked` (staff `lock_group`), `archived` (thành viên cuối rời), `removed` (staff gỡ). `locked` → `active` (action hết hạn hoặc thu hồi), `removed`. Gửi khi `locked` → 409 `CONV_READ_ONLY`. `archived`, `removed` ẩn khỏi CHAT-01. Outbox `conversation.state_changed`.

**13.4.5. Match Room.** Đầu vào 14_MATCH: `kickoff_at`, `status_group`, `finished_at`. `open_at = kickoff_at − room.open_before_kickoff_minutes (60)`; `readonly_at = finished_at + room.readonly_after_fulltime_minutes (60)`.

| Từ | Tới | Trigger | Tác dụng phụ |
| --- | --- | --- | --- |
| scheduled | active | `now() ≥ open_at` và HM-ROOM-203 đủ và `status_group` ∈ {upcoming, live, halftime, interrupted} | `room.state`; `opened_at` |
| scheduled | locked | Trận `postponed`, `cancelled` | `lock_reason` = `fixture_postponed` / `fixture_cancelled` |
| active | locked | (a) `finished` hoặc `abandoned` và `now() ≥ readonly_at`; (b) `postponed`, `cancelled` → ngay; (c) moderator đóng phòng; (d) `now() ≥ kickoff_at + room.max_open_hours_after_kickoff (6 giờ)` | `locked_at`, `lock_reason` ∈ {fulltime, fixture_postponed, fixture_cancelled, moderator_closed, safety_timeout}; tin hệ thống "Phòng đã chuyển sang chỉ đọc"; `room.state` |
| locked | scheduled | Chỉ khi `lock_reason = fixture_postponed` và trận có `kickoff_at` mới, `status_group = upcoming` | Lịch mở theo `open_at` mới |
| locked | archived | `now() ≥ locked_at + room.message_retention_days (30)` | Xóa cứng tin; giữ dòng hội thoại |

- `unknown` không gây chuyển; ghi metric, alert. Không có `locked → active`: đóng phòng là cuối cùng cho trận đó.
- Tới `open_at` mà thiếu điều kiện HM-ROOM-203: giữ `scheduled`, cảnh báo ADM-17; đủ điều kiện trước `readonly_at` thì mở ngay.
- Phòng `active` không gỡ được moderator trực cuối cùng (409 `STATE_TRANSITION_INVALID`).
- Tắt `feature.room.enabled` khi phòng `active`: gửi, subscribe → 403 `FEATURE_DISABLED`, kết nối nhận `subscription.revoked`; job vẫn chuyển `locked`, `archived`.

## 13.5. Màn hình

Ký hiệu trạng thái theo P-E E.0. Đặc tả đầy đủ: P-E §E.3.5.

| ID | Thành phần chính | Trạng thái đặc thù | API |
| --- | --- | --- | --- |
| CHAT-01 Danh sách hội thoại | Hàng: avatar/ảnh nhóm, tên, preview ≤ 80 ký tự, giờ, số chưa đọc, biểu tượng mute; mục "Lời mời ({n})"; nút "Tin nhắn mới"; sheet đồng ý QT-08 lần đầu vào segment | E `chat.list.empty`; Off cache; `under_13`: `chat.minor.not_available`; `13_15` bị phụ huynh tắt: `chat.minor.disabled_by_guardian`; `13_15` lần đầu vào segment sau khi phụ huynh bật: sheet đọc "Mình đã hiểu" (QT-08); hết giờ chơi: MINR-03 | `GET /conversations?folder=`; `PUT /me/consents/chat_messaging` (20_PRIV, chỉ người từ 16 tuổi) |
| CHAT-02 Hội thoại | Tin theo ngày; dải "Tin nhắn mới"; bubble sending/sent/failed; tin hệ thống; tombstone; tin thu gọn; đếm ký tự từ 1.800; nút "{n} tin mới"; menu Tắt thông báo, Chặn (1:1), Báo cáo, Xóa hội thoại (1:1) | Off hàng đợi; Q rate limit; Dis: chặn, mất quyền, `locked`, lời mời chờ ("Đang chờ {Y} chấp nhận"), không còn đạt QT-14 (`chat.composer.unavailable`, như mọi lý do khác) | `GET …/messages`; `POST /messages`; WS; `PUT …/read` |
| CHAT-03 Tạo hội thoại | Tìm người (lọc chặn); 1 người → mở hoặc tạo 1:1; ≥ 2 → tên nhóm | Người không nhắn được: "Không thể nhắn tin cho người này" | `POST /conversations` |
| CHAT-04 Thông tin nhóm | Ảnh, tên, mô tả, quy tắc, số thành viên; Tắt thông báo; Rời nhóm (owner chọn người kế nhiệm); Báo cáo nhóm | PD | `GET /conversations/{id}`; mute; rời |
| CHAT-05 Thành viên, mời | Theo vai trò; owner/admin: Mời, Hủy lời mời, Gỡ; owner: cấp/thu admin, chuyển owner; Báo cáo thành viên | Dis khi đủ 100 | members API |
| CHAT-06 Cài đặt nhóm | Tên, ảnh (HM-CHAT-519), mô tả ≤ `chat.group.description_max_chars = 500`, quy tắc ≤ `chat.group.rules_max_chars = 1000` | 412: tải lại | `PATCH /conversations/{id}` |
| CHAT-07 Lời mời | DM: người gửi, nội dung; Chấp nhận, Từ chối, Chặn, Báo cáo. Nhóm: tên, ảnh, người mời, số thành viên, quy tắc; Tham gia, Từ chối, Báo cáo | E "Không có lời mời nào" | request/membership accept, decline |
| ROOM-01 Match Room | Header trận (đội, tỷ số trực tiếp nếu nguồn có kèm nhãn "có thể trễ", trạng thái, "Cập nhật lúc"; HM-ROOM-210); tab Chat, Dự đoán (lối tắt PRED-01, chỉ khi `feature.pred.enabled = true`); số người xem; banner quy tắc; đồng hồ slow mode trên nút gửi (giá trị hiệu lực QT-15); đếm 280 ký tự; tin `adults_only`: bản che hoặc "Nội dung đã ẩn" với người dưới 18 tuổi, nhãn "Nội dung không phù hợp với trẻ em" với người lớn | FF ẩn lối vào; `scheduled` "Phòng mở lúc {HH:mm}"; `locked` "Phòng chỉ đọc", ẩn composer; `archived` "Phòng của trận này đã đóng"; Q `SLOW_MODE_ACTIVE`, `ROOM_BUSY`; Dis `ROOM_MUTED` "Bạn tạm thời không thể gửi tin trong phòng tới {HH:mm}"; `under_13`, `13_15`: ẩn composer, `room.minor.read_only`; hết giờ chơi: MINR-03 | `GET /fixtures/{id}/room`; WS `room:`, `fixture:`; `POST /messages`; `GET …/messages` |

Lối vào ROOM-01: MATCH-02 và widget H2 của Home khi phòng `active`/`locked`; route `/match/{fixture_id}/room`. ADM-17 (19_ADM): bật phòng cho trận, phân công moderator, dòng thời gian phòng, xóa tin, mute, slow mode, nút "Slow mode khẩn" đặt `room.slow_mode.emergency_seconds = 60`, đóng phòng (sheet xác nhận "không mở lại được").

## 13.6. API và realtime

Prefix `/api/v1`; quy ước lỗi, phân trang, idempotency, rate limit class theo 03; scope `user`, `restricted` bị chặn ghi theo HM-CHAT-517. Chi tiết request/response còn lại: P-F §F.6, §F.7 (trừ 13.13).

Người dưới 18 tuổi (APR-002): mọi endpoint người dùng dưới đây có thể trả 403 `MINR_PLAYTIME_EXCEEDED` (QT-16); endpoint của hội thoại 1:1, nhóm có thể trả 403 `MINR_AGE_RESTRICTED`, `MINR_GUARDIAN_DISABLED` theo QT-14 quy tắc 1; gửi tin phòng có thể trả 403 `MINR_AGE_RESTRICTED` (QT-15). Các mã `MINR_*` thuộc chương 22 và chỉ phản ánh tình trạng của chính người gọi.

| Method, path | Quyền | Request → Response | Lỗi đặc thù | Idem | RL |
| --- | --- | --- | --- | --- | --- |
| GET /conversations?folder=inbox\|requests | user | cursor `(last_message_at, id)` → `{id, type, name, avatar, last_message_preview, last_message_at, unread_count, muted_until, request}` | `CHAT_CONSENT_REQUIRED` | — | read |
| POST /conversations | user | `{type: direct, user_id}` \| `{type: group, name, member_ids[2..99]}` → 201/200 `{conversation, mode}`, nhóm có `invite_results[] {user_id, invited\|not_allowed}` | `CHAT_SEND_NOT_ALLOWED`, `CONV_MEMBER_LIMIT` | IK | soc |
| GET /conversations/{id} | member | → metadata, `my_role`, `member_count`, `last_seq`, `version` | 404 | — | read |
| PATCH /conversations/{id} | owner, admin | `{name, description, rules, avatar_media_id}` + If-Match | 412, 428, `CHAT_MESSAGE_REJECTED` | If-Match | ugc |
| DELETE /conversations/{id} | member 1:1 | → 204 (`hidden_at`) | 409 với nhóm | nat | soc |
| GET, POST /conversations/{id}/members | member; owner, admin | POST `{user_ids[1..20]}` → `invite_results[]` | `CONV_MEMBER_LIMIT`, 429 | —; IK | read; soc |
| PATCH /conversations/{id}/members/{user_id} | owner | `{role}` \| `{transfer_owner: true}` | `STATE_TRANSITION_INVALID` | nat | soc |
| DELETE /conversations/{id}/members/{user_id} | owner, admin; chính mình | `?successor_user_id=` khi owner rời | `CHAT_OWNER_MUST_TRANSFER`; 403 admin gỡ admin | nat | soc |
| POST /conversations/{id}/membership/accept, /decline | người được mời | → conversation / 204 | 404, `CONV_MEMBER_LIMIT` | nat | soc |
| POST /conversations/{id}/request/accept, /decline | người nhận lời mời | → conversation / 204 | 404 | nat | soc |
| PUT, DELETE /conversations/{id}/mute | member | `{option}` → `{muted_until}` | 422 | nat | soc |
| GET /conversations/{id}/messages?after_seq=&before_seq=&limit= | member; phòng: user | limit ≤ 100 → `{message_id, seq, type, sender, body, system_payload, status, collapsed, audience_restriction, masked, created_at}`, `has_more`; `body`, `masked` tính theo người xem (QT-15) | 404, `ROOM_NOT_OPEN` | — | read |
| POST /messages | member; phòng: user | `{conversation_id, client_message_id, body}` → 201/200 `{message_id, seq, created_at}` | 403 `CHAT_SEND_NOT_ALLOWED`, `CHAT_CONSENT_REQUIRED`, `ROOM_MUTED`, `ACCOUNT_RESTRICTED`, `FEATURE_DISABLED`, `MINR_AGE_RESTRICTED`, `MINR_GUARDIAN_DISABLED`, `MINR_PLAYTIME_EXCEEDED`; 409 `CONV_READ_ONLY`, `CHAT_REQUEST_PENDING`, `ROOM_NOT_OPEN`; 422 `VALIDATION_FAILED`, `CHAT_MESSAGE_REJECTED`, `IDEMPOTENCY_KEY_REUSED`; 429 `RATE_LIMITED`, `SLOW_MODE_ACTIVE`, `ROOM_BUSY` | `client_message_id` | chat |
| PUT /conversations/{id}/read | member | `{last_read_seq}` → `{last_read_seq, unread_count}` | 404 | nat | chat |
| GET, PUT /me/chat-settings | user | `{dm_allow_from}`; người dưới 18 tuổi chỉ `mutual`, `nobody` (QT-14) | 422 | nat | soc |
| GET /fixtures/{id}/room | user | → `{conversation_id, room_status, open_at, readonly_at, slow_mode_seconds, viewer_count, my_muted_until, my_can_send, lock_reason}`; `slow_mode_seconds` hiệu lực theo người gọi, `my_can_send = false` với `under_13`, `13_15` (QT-15) | 403 `FEATURE_DISABLED`, `MINR_PLAYTIME_EXCEEDED`; 404 không có hoặc chưa bật | — | read |

Admin (`/api/v1/admin`, MFA, Idempotency-Key, `reason_code`, audit; permission do 19_ADM cấp):

| Method, path | Permission | Mục đích |
| --- | --- | --- |
| PUT /admin/fixtures/{id}/room `{enabled}` | `room.manage` | Bật/tắt phòng cho trận; tắt khi `active` = đóng phòng |
| PUT /admin/rooms/{conversation_id}/moderators | `room.manage` | Danh sách staff trực |
| PUT /admin/rooms/{conversation_id}/slow-mode `{seconds: 0..120}` | `room.moderate` | Chỉnh slow mode, slow mode khẩn |
| POST /admin/rooms/{conversation_id}/close | `room.moderate` | Đóng phòng (`moderator_closed`) |
| GET /admin/rooms/{conversation_id}/messages | `room.moderate` | Dòng thời gian phòng, gồm tin đã gỡ |
| POST /admin/moderation-actions (18_MODR) | `modr.action.create` | `remove_content` (target `message`); `room_mute` (`scope.conversation_id`, `room.moderator_mute.durations`); gắn nhãn `adults_only` cho tin phòng (action do 18_MODR định nghĩa, QT-15) |

**WebSocket.** Kênh `conv:{id}` (thành viên `active`, có consent, đạt QT-14), `room:{id}` (user, phòng `active`/`locked`, flag bật), `user:{id}` (tự subscribe). Hết giờ chơi: kênh `conv:`, `room:` đóng theo QT-16. Lý do mới của `subscription.revoked` do CHAT phát (APR-002): `guardian_disabled` (QT-14), `playtime_exceeded` kèm `code = 4403` (QT-16).

| Frame | Hướng, kênh | Data |
| --- | --- | --- |
| `message.send` | client | `conversation_id, client_message_id, body` (như `POST /messages`) |
| `message.ack` | trả lời lệnh | `client_message_id, message_id, seq, created_at, replayed` (cùng `message_id` với REST) |
| `error` | trả lời lệnh | `code, message, retry_after_ms?, client_message_id` |
| `conversation.read` | client | `conversation_id, last_read_seq` |
| `message.created` | `conv:` | `message_id, conversation_id, seq, type (text\|system), sender {user_id, nickname, avatar_url} \| null, body, system_payload, created_at, collapsed` (sau commit; `collapsed` theo người nhận) |
| `room.messages` | `room:` | `conversation_id, items[]` — mỗi phần tử có cùng cấu trúc với `message.created`, thêm `audience_restriction, masked`; server gom tin đã commit thành một frame mỗi `rt.room.batch_interval_ms = 300` (03 §3.4); `collapsed`, `body`, `masked` tính theo người nhận (QT-10, QT-15) |
| `message.deleted` | `conv:`, `room:` | `message_id, conversation_id, seq, reason (removed_by_moderator\|erased)`, không nội dung |
| `message.restricted` (mới) | `room:` | `message_id, conversation_id, seq, audience_restriction`, không nội dung; phát khi moderator gắn `adults_only`; client người dưới 18 tuổi thay tin bằng "Nội dung đã ẩn" và xóa nội dung khỏi bộ nhớ, cache; client người lớn thêm nhãn |
| `conversation.updated` | `user:` | `conversation_id, folder, last_seq, last_message_preview, last_message_at, unread_count, muted_until, hidden` |
| `conversation.member_changed` | `conv:`; `user:` người bị ảnh hưởng | `conversation_id, user_id, role, to_state, actor_user_id` |
| `conversation.state_changed` | `conv:` | `conversation_id, status, reason` |
| `room.state` | `room:` | `conversation_id, fixture_id, room_status, fixture_status_group, slow_mode_seconds, open_at, readonly_at, lock_reason`; `slow_mode_seconds` hiệu lực theo người nhận (QT-15) |
| `room.presence` | `room:` | `viewer_count`, tối đa mỗi `rt.room.presence_interval_seconds = 10` (03) |
| `room.restriction` | `user:` | `conversation_id, muted_until` |

Không có frame `typing.*`, `presence.update`, read receipt; type lạ → `error BAD_REQUEST` (03). Replay khi subscribe theo `last_seq`, cùng bộ lọc như REST, tối đa `rt.replay.max_messages = 200`; kênh `room:` tràn hàng gửi thì bỏ frame cũ nhất và gửi `replay.truncated` (03).

## 13.7. Dữ liệu

Quy ước DDL theo 03 (P-G §G.1); DDL gốc P-G §G.3, thay đổi ghi ở 13.13.

| Bảng | Cột, ràng buộc mà luật nghiệp vụ dựa vào | Retention |
| --- | --- | --- |
| `conversations` | `type` ∈ {direct, group, match_room}; `status` ∈ {scheduled, active, locked, archived, removed}; `direct_key` UNIQUE, CHECK `(type='direct') = (direct_key IS NOT NULL)`; `fixture_id` + `uq_room_fixture` partial unique; `name` ≤ 100, `description` ≤ 1000, `rules` ≤ 2000; `avatar_media_id`; `member_count`; `last_seq bigint`; `slow_mode_seconds` CHECK 0–600; `version` | Giữ dòng |
| `conversation_members` | PK (`conversation_id`, `user_id`); `role` ∈ {owner, admin, member}; `state` ∈ {invited, active, left, removed, declined, expired, revoked}; `invited_by`, `invite_expires_at`; `last_read_seq`; `muted_until`; `hidden_at`; `uq_one_owner` partial unique; index `(user_id) WHERE state='active'` | Xóa khi xóa tài khoản |
| `messages` | UNIQUE (`conversation_id`, `seq`); UNIQUE (`sender_id`, `client_message_id`); `type` ∈ {text, system}; `body` ≤ 4000; `request_hash`; `status` ∈ {visible, removed_by_moderator, erased}; CHECK `type='system' OR (sender_id, client_message_id NOT NULL AND (body IS NOT NULL OR status='erased'))`; `audience_restriction` CHECK IN ('all','adults_only') mặc định `all` (22 §22.13); `body_masked` ≤ 4000, NULL trừ tin phòng khớp từ khóa "người lớn" (QT-15); `erased` đặt cả `body_masked = NULL` | DM, nhóm: không tự xóa; phòng: HM-ROOM-209 |
| `message_requests` (mới) | `conversation_id`; `sender_id`, `recipient_id`; `status` ∈ {pending, accepted, declined, cancelled, expired}; `messages_sent`; `created_at`, `expires_at`, `actioned_at`; partial unique (`conversation_id`) WHERE pending; index (`recipient_id`, `status`, `created_at`), (`sender_id`, `recipient_id`, `expires_at`) | Xóa sau `expires_at` + 30 ngày; xóa khi xóa tài khoản |
| `chat_user_settings` (mới) | PK `user_id`; `dm_allow_from` CHECK ∈ {everyone, following, mutual, nobody}; `updated_at`; không có dòng = mặc định | Xóa khi xóa tài khoản |
| `match_rooms` (mới) | PK `conversation_id`; `fixture_id` UNIQUE; `enabled` (mặc định false), `enabled_by`, `enabled_at`; `open_at`, `readonly_at`, `opened_at`, `locked_at`; `lock_reason` CHECK; `purge_after`; `version` | Giữ dòng |
| `match_room_moderators` (mới) | PK (`conversation_id`, `staff_id`); `assigned_by`, `assigned_at` | Theo `match_rooms` |

CHAT chỉ đọc, không ghi: `users.age_band` (10_AUTH, 22), `minor_settings.dm_enabled`, `minor_settings.group_chat_enabled`, `guardian_consents` (22), trạng thái giờ chơi (`playtime_daily`, 22). Không lưu ngày sinh hay `age_band` trong bảng của CHAT.

Tạo phòng: `INSERT … ON CONFLICT DO NOTHING` trên `uq_room_fixture`. Xóa tin phòng: job xóa theo lô rồi đặt `archived`. Redis không bền: `room:{id}:last:{user_id}`, `room:{id}:rate`, `room:{id}:count`; không có khóa presence người dùng.

## 13.8. Sự kiện miền, thông báo, analytics

| Outbox event | Phát khi | Tiêu thụ | Dedupe key |
| --- | --- | --- | --- |
| `message.created` | Commit tin | RT, NOTI, ANL | `message:{message_id}` |
| `message.removed` | Gỡ tin (18_MODR phát) hoặc `erased` | RT | `message.removed:{message_id}:{action_id\|erased}` |
| `conversation.member_changed` | Đổi `state`, `role` | RT, NOTI | `conv.member:{conversation_id}:{user_id}:{to_state}:{at}` |
| `conversation.state_changed` | Đổi `conversations.status` | RT | `conv.state:{conversation_id}:{status}:{at}` |
| `message_request.created` (mới) | Tin đầu tạo lời mời | NOTI, ANL | `msg_request:{id}` |
| `message_request.actioned` (mới) | Lời mời kết thúc | RT, ANL | `msg_request:{id}:{status}` |
| `room.state_changed` (mới) | Phòng đổi trạng thái hoặc slow mode | RT, ADM | `room:{conversation_id}:{status}:{slow_mode}:{at}` |
| `message.audience_changed` (mới) | Moderator gắn `adults_only` cho tin phòng | RT (`message.restricted`) | `message.audience:{message_id}:{action_id}` |

Tiêu thụ: `fixture.updated` (14_MATCH) để tính lịch phòng; `block.created`, `moderation.action_applied` (18_MODR) để hủy lời mời, thu hồi subscription, áp `room_mute`, gắn `adults_only`; `account.deletion_executed` (20_PRIV) để `erased`, gỡ membership, chuyển owner. Thay đổi `minor_settings`, consent của phụ huynh và trạng thái hết giờ chơi (22) dùng để thu hồi subscription theo QT-14, QT-16.

Thông báo (catalog 17_NOTI): `chat.message` chỉ push, không gửi khi mute, khi người gửi bị người nhận chặn, khi tin thuộc lời mời chưa chấp nhận, khi người nhận đang mở hội thoại đó, khi người nhận không còn quyền đọc hội thoại theo QT-14; `chat.request` cho lời mời nhắn tin và lời mời nhóm (người dưới 18 tuổi chỉ nhận lời mời nhóm đạt QT-14). Payload chỉ route, ID, loại (DEC-023). Người dưới 18 tuổi không nhận push trong khung 22:00–07:00; thông báo vẫn vào trung tâm (17_NOTI, 22 §22.5, DEC-054). Match Room không push ở MVP. Gửi tin lần đầu là một thời điểm mời bật push (NOTI-03).

Analytics (21_ANL; không nội dung, không người nhận): `conversation_started`, `message_sent` (`conversation_type` ∈ dm, group, request, room), `message_request_actioned`, `group_created`, `group_updated`, `member_invited`, `member_removed`, `room_joined`. Không ghi các sự kiện này cho người dưới 16 tuổi; người 16–17 tuổi ghi khi chính họ đồng ý (DEC-043, 22 §22.5).

## 13.9. Cấu hình

| Key = giá trị | Đơn vị | Khoảng |
| --- | --- | --- |
| `chat.message.max_chars = 2000` | ký tự | 500–2000 |
| `chat.client.auto_retry_max = 3` | lần | 0–5 |
| `chat.offline_queue.max_age_seconds = 300` | giây | 60–3600 |
| `chat.unread.display_cap = 99` | tin | 9–999 |
| `chat.group.max_members = 100` | người | 3–100 |
| `chat.group.name_max_chars = 50` | ký tự | 20–100 |
| `chat.group.description_max_chars = 500` (mới) | ký tự | 0–1000 |
| `chat.group.rules_max_chars = 1000` (mới) | ký tự | 0–2000 |
| `chat.group.invite_expiry_days = 7` | ngày | 1–30 |
| `chat.group.invites_per_day = 5 / 30` | lời mời/ngày (mới/thường) | 1–100 |
| `chat.dm.default_allow_from = everyone` (mới) | enum | 4 giá trị HM-CHAT-501 |
| `chat.dm.request.max_messages_before_accept = 1` | tin | 1–3 |
| `chat.dm.request.expiry_days = 30` | ngày | 7–90 |
| `chat.dm.request.resend_cooldown_days = 30` | ngày | 7–180 |
| `chat.dm.request.max_new_per_day = 5 / 30` | lời mời/ngày | 1–100 |
| `chat.dm.links.new_account_allowed = false` | boolean | — |
| `chat.message.rate_per_minute = 10 / 30` | tin/phút | 5–120 |
| `chat.message.retention_days = 0` | ngày (0 = không tự xóa) | 0 |
| `chat.mute.options = 1h, 8h, 24h, 7d, until_unmuted` | danh sách | — |
| `chat.report.max_attached_messages = 20` (mới) | tin | 1–50 |
| `feature.room.enabled` = production false, staging true | boolean | — |
| `room.open_before_kickoff_minutes = 60` | phút | 15–180 |
| `room.readonly_after_fulltime_minutes = 60` | phút | 15–180 |
| `room.max_open_hours_after_kickoff = 6` (mới) | giờ | 3–12 |
| `room.message_retention_days = 30` | ngày | 1–30 |
| `room.message.max_chars = 280` | ký tự | 50–500 |
| `room.slow_mode.default_seconds = 10` | giây | 0–120 |
| `room.slow_mode.max_seconds = 120` (mới) | giây | cố định |
| `room.slow_mode.emergency_seconds = 60` (mới) | giây | 10–120 |
| `room.rate.max_messages_per_second = 20` | tin/giây/phòng | 5–100 |
| `room.moderator_mute.durations = 10, 30, 60, until_readonly` | phút | — |
| `room.min_moderators_on_duty = 1` (mới) | người | 1–5 |

Tham chiếu: `modr.premod.new_account_hours = 72` (18_MODR); `ratelimit.chat_send.per_10_seconds = 10`, `rt.replay.max_messages = 200`, `rt.room.presence_interval_seconds = 10`, `rt.room.batch_interval_ms = 300` (03); `noti.chat.aggregate_window_seconds = 60` (17_NOTI); `feature.comm.media_image.enabled` (12_COMM); `feature.pred.enabled` (15_PRED); `minr.room.slow_mode_seconds = 30`, `minr.playtime.scope = whole_app`, `minr.push.quiet_start = 22:00`, `minr.push.quiet_end = 07:00` (22).

Chương này không thêm key nào theo APR-002. Quy tắc theo nhóm tuổi ở QT-14, QT-15 là cố định, không có tham số.

## 13.10. Bảo mật, quyền riêng tư, chống lạm dụng

| Chủ đề | Quy định |
| --- | --- |
| Phân quyền | Domain service kiểm mọi REST và subscribe; ID thật của hội thoại người khác → 404. Vai trò nhóm không là quyền hệ thống (HM-GOV-007) |
| Riêng tư DM (DEC-047) | Không quét DM bằng người; lọc máy không lưu kết quả cho người đọc; moderator chỉ xem tin được đính kèm; mọi lần xem bằng chứng có audit. Phụ huynh chỉ thấy siêu dữ liệu hội thoại của con, không thấy nội dung (QT-17) |
| Người dưới 18 tuổi (APR-002) | Ma trận 22 §22.5 kiểm ở server cho REST, WS, push (QT-14, QT-15); không lộ tuổi của người khác qua mã lỗi, thông điệp, `message_mode`, `invite_results` (HM-CHAT-522); người dưới 18 tuổi không nhận bản gốc của tin phòng `adults_only`; hết giờ chơi theo QT-16 |
| Log, analytics, push | Cấm nội dung tin trong log, trace, Sentry, analytics, payload push; log chỉ có `message_id`, `conversation_id`, độ dài |
| Hiển thị | Văn bản thuần ở mobile và admin; ký tự điều khiển, bidi bị bỏ (QT-01) |
| Lạm dụng | QT-11, QT-13; người lạ vào lời mời; link hạn chế cho tài khoản mới; tấn công phối hợp vào phòng xử lý bằng slow mode khẩn, `room_mute` hàng loạt, đóng phòng |
| Tài khoản bị xử lý | `restricted` (`message`, `room_message`, `group_invite`) và `room_mute` → 403; `suspended` → token giới hạn, không WS (DEC-048); `age_review_lock` (22 HM-MINR-602) → chỉ đọc như restrict cả ba scope, 403 `ACCOUNT_RESTRICTED` |
| Lưu giữ | HM-CHAT-516, HM-ROOM-209; bằng chứng report lưu ở 18_MODR, độc lập với retention của tin |

## 13.11. Acceptance criteria và test case

| ID | Given | When | Then |
| --- | --- | --- | --- |
| AC-CHAT-01 | Client đã nhận tới `seq = k` | Mất kết nối khi server lưu `k+1…k+50`; subscribe lại với `last_seq = k` | Nhận đủ 50 tin đúng thứ tự, không trùng; khoảng trống > 200 nhận `replay.truncated` và tải tiếp qua REST `after_seq` |
| AC-CHAT-02 | Đã gửi tin `client_message_id = X` | Gửi lại X qua WS hoặc REST, kể cả sau khi mở lại app | 1 bản ghi; cùng `message_id`, `seq`; REST 200, `replayed = true` |
| AC-CHAT-03 | U không phải thành viên `active` của C | U GET messages, POST, subscribe `conv:C` bằng ID thật | REST 404 như ID không tồn tại; subscribe bị từ chối; không nhận event của C |
| AC-CHAT-04 | Tài khoản thường đã gửi 30 tin trong 60 giây | Gửi tin 31 qua REST hoặc WS | 429 `RATE_LIMITED` kèm `Retry-After`; không lưu; UI có số giây, không mã lỗi |
| AC-CHAT-05 | A chặn B; hoặc moderator gỡ tin M của B; hoặc B bị suspend | B gửi qua WS; client tải lại qua REST | REST và WS cùng từ chối B; M thành tombstone trên cả hai kênh ≤ 2 giây; B suspended bị đóng WS 4403 |
| AC-CHAT-06 | Nhóm 98 `active` + 2 `invited` | Owner mời thêm 1 | 409 `CONV_MEMBER_LIMIT` |
| AC-CHAT-07 | Admin gỡ M lúc T | M đọc, subscribe, gửi | 404 cả lịch sử trước T; không nhận tin sau T |
| AC-CHAT-08 | Owner trong nhóm 5 người | Rời không có người kế nhiệm; rồi rời có `successor_user_id` | 409 `CHAT_OWNER_MUST_TRANSFER`; lần hai thành công, luôn đúng 1 owner |
| AC-CHAT-09 | U là admin nhóm G | U gọi API admin hệ thống hoặc gỡ thành viên nhóm khác | 403/404, không đổi dữ liệu |
| AC-CHAT-51 | 4 giá trị `dm_allow_from` × quan hệ (Y theo dõi X, lẫn nhau, không, chặn mỗi chiều) | X gửi tin đầu | Đúng bảng QT-03; mọi từ chối cùng 403 `CHAT_SEND_NOT_ALLOWED` và thông điệp |
| AC-CHAT-11 | `everyone`, Y không theo dõi X | X gửi tin 1, rồi tin 2 trước khi Y chấp nhận | Tin 1 tạo lời mời, 1 push `chat.request`; tin 2 → 409 `CHAT_REQUEST_PENDING`; sau chấp nhận gửi bình thường |
| AC-CHAT-12 | Y từ chối lời mời L1 của X; lời mời L2 của X tới Z hết hạn | X xem hai hội thoại trước và sau `expires_at`; X mời lại Y ngày 29 và 31 sau `expires_at` | Hai hội thoại hiển thị giống hệt; ngày 29 từ chối chung; ngày 31 thành công |
| AC-CHAT-13 | U chưa có consent `chat_messaging` hiện hành | GET conversations, POST messages, subscribe `conv:` | 403 `CHAT_CONSENT_REQUIRED`; sau khi đồng ý thì thành công |
| AC-CHAT-14 | Từ khóa "chặn" K | Gửi K có dấu, không dấu, teencode, chèn dấu chấm | 422 `CHAT_MESSAGE_REJECTED`; không lưu, không tiêu `seq`, không tạo bản ghi chờ duyệt |
| AC-CHAT-15 | R báo cáo tin M trong DM, chọn thêm 2 tin | Gửi không tick và có tick đồng ý; moderator mở case | Không tick → 422; có tick → moderator thấy đúng 3 tin; tin khác của hội thoại qua mọi API admin → 404 |
| AC-CHAT-16 | — | Body 2000 ký tự; 2001; chỉ khoảng trắng; kèm `media_id` | 201; 422; 422; 422 |
| AC-CHAT-17 | U tuổi tài khoản 71 giờ, V 73 giờ, D domain chặn | U gửi link; V gửi link; V gửi link tới D | 422; 201 và link chạm được qua cảnh báo; 422 `CHAT_MESSAGE_REJECTED` |
| AC-CHAT-18 | 3 hội thoại chưa đọc 50, 60, 5 tin; hội thoại 5 tin bị mute | Mở app; đọc hết hội thoại 60 tin | Badge "99+"; sau đó "50" |
| AC-CHAT-19 | C mute 8 giờ | 3 tin mới; qua 8 giờ có tin mới | Không push; `unread_count = 3`; sau 8 giờ có push |
| AC-CHAT-20 | S là owner nhóm G, có DM với R; tới T0 xóa tài khoản S | Job T0 chạy | Tin của S hiện "Tin nhắn đã bị xóa"; owner chuyển cho admin lâu nhất; S rời danh sách thành viên |
| AC-CHAT-21 | Bản build MVP | Gửi frame `typing.start`; tra registry `feature.chat.*` | `error BAD_REQUEST`; không có flag typing, read receipt, presence |
| AC-CHAT-22 | B bị restrict scope `message` | B gửi qua REST và WS; B đọc | 403 `ACCOUNT_RESTRICTED` cả hai kênh; đọc thành công |
| AC-CHAT-23 | Người lớn A (`dm_allow_from` của mọi bên = `everyone`) và trẻ B 14 tuổi không theo dõi lẫn nhau; người lớn C và trẻ D 17 tuổi không theo dõi lẫn nhau | A gửi tin đầu cho B; C gửi tin đầu cho D; A xem PROF-02 của B | 403 `CHAT_SEND_NOT_ALLOWED`, `chat.composer.unavailable` giống hệt từ chối do `nobody`; không tạo `message_requests`; `message_mode = none`; không trường nào lộ tuổi (22 AC-MINR-07) |
| AC-CHAT-24 | Trẻ B 14 tuổi, `dm_enabled = true`, theo dõi lẫn nhau với E 15 tuổi và với người lớn F | B gửi cho E; B gửi cho F | Tin tới E vào hộp chính; tới F → 403 `CHAT_SEND_NOT_ALLOWED` |
| AC-CHAT-25 | Trẻ B 14 tuổi có hội thoại 1:1 với E và nhóm G | Phụ huynh tắt `dm_enabled`; B mở hội thoại với E; E gửi cho B; B mở G | B nhận 403 `MINR_GUARDIAN_DISABLED`, kênh `conv:` 1:1 nhận `subscription.revoked` lý do `guardian_disabled`; E nhận `CHAT_SEND_NOT_ALLOWED` chung; B vẫn dùng G vì `group_chat_enabled` chưa đổi |
| AC-CHAT-26 | Nhóm G có trẻ B 14 tuổi (`active`) và H 17 tuổi; owner mời người lớn K | Owner gửi lời mời; sau đó H tròn 18 tuổi | K → `not_allowed`; sau khi H tròn 18 tuổi, B nhận 404 ở G, không subscribe được, G ẩn khỏi CHAT-01 của B; không có tin hệ thống |
| AC-CHAT-27 | Trẻ 12 tuổi | Mở segment Tin nhắn; gọi `POST /conversations` | Hiện `chat.minor.not_available`; 403 `MINR_AGE_RESTRICTED` |
| AC-CHAT-28 | Người 16 tuổi đã dùng hết giờ chơi hôm nay, đang subscribe `conv:C` và `room:R`, `minr.playtime.scope = whole_app` | Server ghi nhận hết giờ; client gọi `POST /messages`, `GET /me/chat-settings`, `POST /reports` | Hai kênh nhận `subscription.revoked` `code = 4403`, `reason = playtime_exceeded`; `POST /messages` → 403 `MINR_PLAYTIME_EXCEEDED`; `GET /me/chat-settings` và `POST /reports` thành công; sau 00:00 subscribe lại được và nhận replay đủ |
| AC-CHAT-29 | Phụ huynh mở Khu vực phụ huynh của trẻ 14 tuổi có 2 hội thoại | Gọi `GET /guardian/children/{id}/activity` | Mỗi hội thoại chỉ có nickname hoặc tên nhóm, số tin, lần cuối; response không có trường nội dung hay preview |
| AC-CHAT-30 | Người 17 tuổi | `PUT /me/chat-settings {dm_allow_from: everyone}` | 422 `VALIDATION_FAILED`; giá trị vẫn `mutual` |
| AC-ROOM-01 | Fixture F chính thức của MU | 5 job/request tạo phòng song song | Đúng 1 phòng; trận giao hữu không có phòng |
| AC-ROOM-02 | Phòng `active`, slow mode 10 giây | Gửi tin 2 sau 9 giây; tin 3 sau 10 giây | Tin 2 → 429 `SLOW_MODE_ACTIVE`, `retry_after_ms ≤ 1000`; tin 3 thành công |
| AC-ROOM-03 | Đã bỏ (APR-002, DEC-024): MVP không có diễn biến trận trong phòng. Thay bằng: phòng `active`, nguồn có tỷ số trực tiếp | ROOM-01 hiển thị header; kiểm tra registry tab và frame | Header có tỷ số kèm nhãn "có thể trễ" và "Cập nhật lúc"; không có tab Diễn biến, không có frame `room.event` |
| AC-ROOM-04 | Phòng đủ điều kiện, kickoff 20:00, kết thúc 21:52 | Đồng hồ server 18:59:59, 19:00, 22:51:59, 22:52 | `scheduled`, `active`, `active`, `locked`; client nhận `room.state` p95 ≤ 2.000 ms |
| AC-ROOM-11 | Thiếu một trong: flag, admin bật, moderator | Tới `open_at`; rồi bổ sung trước `readonly_at` | Giữ `scheduled`, ADM-17 cảnh báo; bổ sung xong thì mở ngay |
| AC-ROOM-12 | Phòng `active` | Gửi 280 ký tự; 281; có `www.abc.vn`; có `@nick` | 201; 422; 422; 201, `@nick` là chữ thường, không thông báo |
| AC-ROOM-13 | Trần 20 tin/giây | 30 người gửi hợp lệ trong một giây | 20 tin được lưu; 10 tin 429 `ROOM_BUSY` kèm `room.error.busy`, không lưu, không tính slow mode |
| AC-ROOM-14 | U bị mute 10 phút | Gửi ở phút 9 và phút 11 | 403 `ROOM_MUTED` kèm thời điểm hết; rồi thành công; U vẫn đọc trong lúc bị mute |
| AC-ROOM-15 | Phòng `locked` lúc T | Job tại T + 30 ngày | Tin bị xóa cứng; phòng `archived`; GET messages rỗng; bằng chứng report còn |
| AC-ROOM-16 | 3 client đang xem | Moderator gỡ tin M | Cả 3 nhận `message.deleted` ≤ 2 giây; REST trả tombstone |
| AC-ROOM-17 | Phòng `active` | Moderator đóng phòng; người dùng gửi | `locked`, `moderator_closed`; gửi → 409 `CONV_READ_ONLY`; không có lệnh mở lại |
| AC-ROOM-18 | A chặn B, cùng phòng | B gửi tin | A nhận `collapsed = true`; người khác `collapsed = false` |
| AC-ROOM-19 | Phòng `active`, nguồn dữ liệu trận không báo kết thúc | Tới `kickoff_at + 6 giờ` | `locked`, `safety_timeout`; alert vận hành |
| AC-ROOM-20 | Phòng `active`, trận chuyển `postponed`; sau đó có kickoff mới | `fixture.updated` | `locked` (`fixture_postponed`) ngay; khi có kickoff mới về `scheduled`, mở theo `open_at` mới |
| AC-ROOM-21 | Phòng `active`; người 12 tuổi và người 15 tuổi | Mở ROOM-01; gửi tin qua REST và WS | Đọc được tin và nhận `room.messages`; composer ẩn, `my_can_send = false`; gửi → 403 `MINR_AGE_RESTRICTED` cả hai kênh |
| AC-ROOM-22 | Phòng `active`, slow mode của phòng 10 giây; người 16 tuổi | Gửi tin 1; tin 2 sau tin 1 20 giây; tin 3 sau tin 1 30 giây; moderator đặt slow mode 0 | Tin 2 → 429 `SLOW_MODE_ACTIVE`; tin 3 thành công; slow mode của người 16 tuổi vẫn 30 giây; `room.state` gửi tới người này có `slow_mode_seconds = 30` |
| AC-ROOM-23 | Từ khóa "người lớn" W | Người 16 tuổi gửi tin chứa W; người lớn gửi tin chứa W | Người 16 tuổi → 422 `CHAT_MESSAGE_REJECTED`, không lưu; tin của người lớn lưu với `adults_only`: người xem 15 tuổi nhận bản che `masked = true`, người xem từ 18 tuổi nhận bản gốc kèm nhãn |
| AC-ROOM-24 | Tin M của người lớn không khớp từ khóa, đã giao cho người xem 14 tuổi và người lớn | Moderator gắn `adults_only` cho M; người 14 tuổi tải lại qua REST | Cả hai nhận `message.restricted` ≤ 2 giây; người 14 tuổi thấy "Nội dung đã ẩn", REST trả `body = null`; người lớn thấy nhãn "Nội dung không phù hợp với trẻ em" |
| AC-ROOM-25 | `feature.pred.enabled = false` | Mở ROOM-01 | Không có tab Dự đoán |

| TC | Nội dung | AC/HM |
| --- | --- | --- |
| TC-CHAT-001 | Gửi lại qua WS cùng `client_message_id`: 1 bản ghi, cùng `message_id` | AC-CHAT-02 |
| TC-CHAT-002 | WS timeout rồi gửi REST cùng `client_message_id`: 1 bản ghi | AC-CHAT-02 |
| TC-CHAT-003 | Cùng `client_message_id`, khác body hoặc hội thoại → 422 | HM-CHAT-207 |
| TC-CHAT-004 | 20 request song song: `seq` 1…20 liên tục, không trùng | HM-CHAT-205 |
| TC-CHAT-005 | Reconnect với khoảng trống 50 và 250 tin | AC-CHAT-01 |
| TC-CHAT-006 | 5 actor (không token, thành viên, người ngoài, bị chặn, suspended) × GET, POST, subscribe, PATCH nhóm | AC-CHAT-03, 09 |
| TC-CHAT-007 | Rate limit phút và burst 10 giây, REST và WS chung bucket | AC-CHAT-04 |
| TC-CHAT-008 | Chặn ở 1:1, nhóm, lời mời chờ; push xếp hàng bị hủy; bỏ chặn | AC-CHAT-05 |
| TC-CHAT-009 | Mời khi đầy; hai lời mời được chấp nhận song song khi còn 1 chỗ: tối đa 1 thành công | AC-CHAT-06 |
| TC-CHAT-010 | Gỡ thành viên khi offline; replay không giao tin sau T | AC-CHAT-07 |
| TC-CHAT-011 | Owner rời, owner bị xóa tài khoản, thành viên cuối rời → `archived` | AC-CHAT-08, 20 |
| TC-CHAT-012 | Ma trận DM policy 4 × 5 | AC-CHAT-51 |
| TC-CHAT-013 | Lời mời: giới hạn tin, chấp nhận, từ chối, hết hạn, cooldown ngày 29/31 (đồng hồ giả) | AC-CHAT-11, 12 |
| TC-CHAT-014 | Consent chưa có, đã có, version mới | AC-CHAT-13 |
| TC-CHAT-015 | Biến thể từ khóa "chặn"; từ khóa "giữ" không làm giữ tin | AC-CHAT-14 |
| TC-CHAT-016 | Đính kèm tin hội thoại khác, tin đã gỡ, 21 tin, thiếu đồng ý; truy cập ngoài phạm vi | AC-CHAT-15 |
| TC-CHAT-017 | Biên 1/2000/2001; emoji nhiều code point; `<script>`, bidi hiển thị trơ | AC-CHAT-16 |
| TC-CHAT-018 | Link với tài khoản 71/73 giờ; domain chặn; link trong lời mời không bấm được | AC-CHAT-17 |
| TC-CHAT-019 | Badge 99+, mute; read marker gửi lùi không làm giảm | AC-CHAT-18 |
| TC-CHAT-020 | Các lựa chọn mute, hết hạn mute | AC-CHAT-19 |
| TC-CHAT-021 | Frame V1 bị từ chối; registry không có flag V1 | AC-CHAT-21 |
| TC-CHAT-022 | Restrict `message`, `group_invite` qua REST và WS | AC-CHAT-22 |
| TC-CHAT-023 | Hàng đợi offline: gửi trong 300 giây; quá hạn `failed`, gửi lại dùng key cũ | HM-CHAT-103 |
| TC-CHAT-024 | Tên nhóm có từ dễ nhầm là báo chí hoặc tên dành riêng → 422 | HM-CHAT-518 |
| TC-CHAT-025 | Ma trận QT-14: 4 nhóm tuổi người gửi × 4 nhóm tuổi người nhận × (theo dõi lẫn nhau, không) × (`dm_enabled` bật, tắt) × REST và WS; so sánh status, mã lỗi, thông điệp và tập trường của response bị từ chối vì tuổi với response bị từ chối vì `nobody` (bỏ qua request id) | AC-CHAT-23, 24, 27; HM-CHAT-522 |
| TC-CHAT-026 | Nhóm: 13_15 tạo nhóm với người lớn; mời người lớn vào nhóm có 13_15 `invited`; 16_17 được mời bởi người không theo dõi lẫn nhau; thành viên tròn 18 tuổi (đồng hồ giả, job 00:05) | AC-CHAT-26 |
| TC-CHAT-027 | Phụ huynh tắt, bật lại `dm_enabled`, `group_chat_enabled`; rút consent `chat_messaging`; badge, CHAT-01, subscription | AC-CHAT-25 |
| TC-CHAT-028 | Hết giờ chơi giữa lúc đang gửi; nhiều thiết bị; danh sách endpoint được phép; `minr.playtime.scope = game_screens` không chặn CHAT | AC-CHAT-28; HM-CHAT-523 |
| TC-CHAT-029 | Schema response của dữ liệu cho Khu vực phụ huynh không có `body`, `last_message_preview`, `system_payload` | AC-CHAT-29; 22 TC-MINR-006 |
| TC-CHAT-030 | `dm_allow_from` của người dưới 18 tuổi: mặc định, giá trị bị từ chối, giữ nguyên sau khi tròn 18 tuổi | AC-CHAT-30 |
| TC-ROOM-001 | Tạo phòng đồng thời; giao hữu | AC-ROOM-01 |
| TC-ROOM-002 | Slow mode biên 9,9/10 giây; đổi slow mode giữa chừng | AC-ROOM-02 |
| TC-ROOM-003 | Đã bỏ phần event trùng `source_event_id` (APR-002). Thay bằng: header có nhãn "có thể trễ"; không tab Diễn biến; frame `room.event` bị từ chối hoặc không tồn tại trong contract | AC-ROOM-03 |
| TC-ROOM-004 | Lịch phòng với đồng hồ giả: hiệp phụ, `unknown` | AC-ROOM-04 |
| TC-ROOM-005 | Thiếu từng điều kiện mở; gỡ moderator cuối khi `active` → 409 | AC-ROOM-11 |
| TC-ROOM-006 | 280/281 ký tự; link dạng URL và dạng domain; mention | AC-ROOM-12 |
| TC-ROOM-007 | 30 người gửi trong một giây; thứ tự rate limit → slow mode → trần | AC-ROOM-13 |
| TC-ROOM-008 | `room_mute` 10, 30, 60 phút, tới hết phòng; thu hồi mute | AC-ROOM-14 |
| TC-ROOM-009 | Job xóa ngày 30; report giữ bằng chứng | AC-ROOM-15 |
| TC-ROOM-010 | Gỡ tin, đóng phòng, slow mode khẩn từ ADM-17 có audit | AC-ROOM-16, 17 |
| TC-ROOM-011 | `collapsed` theo người nhận ở REST và WS | AC-ROOM-18 |
| TC-ROOM-012 | Quá 6 giờ; hoãn rồi xếp lịch lại; hủy | AC-ROOM-19, 20 |
| TC-ROOM-013 | Tắt flag khi `active`: `FEATURE_DISABLED`, `subscription.revoked` | HM-ROOM-203 |
| TC-ROOM-014 | Tải P-MATCH, P-RECONNECT (03): phòng 2 × 3.000 người xem, 0 tin đã lưu bị mất | AC-CHAT-01, HM-ROOM-207 |
| TC-ROOM-015 | 3 nhóm tuổi dưới 18 × gửi, đọc phòng qua REST và WS; `my_can_send` | AC-ROOM-21 |
| TC-ROOM-016 | Slow mode hiệu lực 16_17 với slow mode phòng 0, 10, 60 (khẩn), 120 | AC-ROOM-22 |
| TC-ROOM-017 | Che từ khóa "người lớn": REST, replay, `room.messages`; người xem dưới 18 tuổi không bao giờ nhận bản gốc (kiểm payload WS) | AC-ROOM-23 |
| TC-ROOM-018 | Moderator gắn `adults_only` sau khi giao; client người dưới 18 tuổi xóa nội dung khỏi cache | AC-ROOM-24 |
| TC-ROOM-019 | Tab Dự đoán theo `feature.pred.enabled` | AC-ROOM-25 |

## 13.12. Giả định, ngoài MVP, yêu cầu tới chương khác

| ID | Giả định | Tác động nếu sai | Người duyệt |
| --- | --- | --- | --- |
| ASM-230 | Chỉ owner, admin mời vào nhóm (v2.0 §7.2 ghi member cũng mời); chọn mức hạn chế, khớp P-E CHAT-05 | Cho member mời qua CR | Tech Lead |
| ASM-231 | `chat.dm.request.max_messages_before_accept = 1` (mức hạn chế nhất cho người lạ) | Tăng tới 3 bằng tham số | Tech Lead |
| ASM-232 | Chat không có mention; `@` là chữ thường (v2.0 không đặc tả; phòng cấm mention) | Mention trong nhóm cần CR | Tech Lead |
| ASM-233 | Đóng phòng là cuối cùng cho trận đó | Lệnh mở lại cần CR | Tech Lead |
| ASM-234 | Phòng tự chỉ đọc sau `kickoff_at + 6 giờ` khi không có trạng thái kết thúc, để không giữ phòng mở ngoài khung trực | Chỉnh tham số | Tech Lead |
| ASM-235 | Badge tab đếm tin chưa đọc, không đếm lời mời; lời mời hiện số ở CHAT-01 | Cộng lời mời vào badge | Tech Lead |
| ASM-236 | Staff không gửi tin trong phòng; thông báo của moderator là tin hệ thống sinh từ hành động | Tin của moderator cần CR | Tech Lead |
| ASM-237 | Cột `16_17` của 22 §22.5 "chỉ với người đã theo dõi lẫn nhau" áp cho mọi người kia (cả người dưới 18 tuổi), theo cả hai chiều, nên không có lời mời nhắn tin nào liên quan tới người dưới 18 tuổi (mức hạn chế hơn) | Cho người dưới 18 tuổi chưa theo dõi lẫn nhau gửi lời mời cho `16_17` qua CR | Safety Lead, Tech Lead |
| ASM-238 | Nhóm có thành viên `13_15` mất điều kiện "mọi thành viên dưới 18 tuổi" thì chặn quyền của thành viên `13_15`, không tự gỡ ai và không tin hệ thống (không lộ tuổi) | Tự gỡ thành viên cần CR | Safety Lead |
| ASM-239 | Consent `chat_messaging` của trẻ `13_15` do phụ huynh cấp khi bật công tắc tin nhắn hoặc nhóm (Luật 91 Đ24), trẻ chỉ đọc sheet | Nếu luật sư cho trẻ tự xác nhận kèm phụ huynh thì thêm bước xác nhận của trẻ (X-14) | Compliance Officer |

Ngoài MVP: xem 13.1.

| Chương | Yêu cầu |
| --- | --- |
| 01 | Sheet đồng ý QT-08 là trạng thái của CHAT-01, không cần ID màn mới |
| 03 | Mã lỗi `CHAT_CONSENT_REQUIRED` 403, `CHAT_MESSAGE_REJECTED` 422, `CHAT_REQUEST_PENDING` 409, `CHAT_OWNER_MUST_TRANSFER` 409, `ROOM_NOT_OPEN` 409, `ROOM_BUSY` 429; bỏ frame typing, presence, read receipt; hook kiểm quyền kênh `conv:`, `room:` gọi CHAT; node WS gắn `collapsed`, bản che `adults_only` và slow mode hiệu lực theo người giữ kết nối; `subscription.revoked` mang `code`, `reason` (`guardian_disabled`, `playtime_exceeded` với `4403`) để đóng từng kênh theo 22 HM-MINR-307; frame `message.restricted`; không có frame `room.event` |
| 10_AUTH | `age_band` hiện hành đọc được theo người dùng cho CHAT; đổi `age_band` xuống (sửa ngày sinh, 22 HM-MINR-003) phải thu hồi phiên để token và kết nối WS mang `age_band` mới |
| 11_PROF | PRIV-01 dòng "Ai có thể nhắn cho bạn" gọi `/me/chat-settings` (người dưới 18 tuổi chỉ hiện `mutual`, `nobody`); `GET /users/{id}` trả `message_mode ∈ {direct, request, none}` do CHAT tính cho nút "Nhắn tin", gồm QT-14 và không lộ tuổi; quan hệ "theo dõi lẫn nhau" đọc được tại thời điểm request; tìm kiếm người dùng đã lọc theo 22 §22.5; danh sách tên dành riêng, từ dễ nhầm là báo chí dùng cho tên nhóm |
| 12_COMM | Media purpose `group_avatar` và bộ ảnh nhóm có sẵn; tìm kiếm không trả nhóm |
| 14_MATCH | Mỗi fixture: cờ trận chính thức đội 1 nam MU, `kickoff_at`, `status_group`, `finished_at` (lúc vào `finished` hoặc `abandoned`); outbox `fixture.updated` mang các trường này cùng tỷ số trực tiếp nếu có và nhãn "có thể trễ" (DEC-024); kênh `fixture:{id}`. MVP không có `fixture.event`, nên CHAT không chuyển tiếp sự kiện trận vào phòng |
| 15_PRED | Lối tắt PRED-01 từ ROOM-01 chỉ khi `feature.pred.enabled = true` |
| 17_NOTI | `chat.message`, `chat.request` theo 13.8; payload không nội dung; người dưới 18 tuổi không nhận push 22:00–07:00 (22 §22.5); không push `chat.*` tới người không còn quyền đọc theo QT-14 hoặc đang hết giờ chơi khi `minr.playtime.scope = whole_app`; `GET /me/counters` có `chat_unread` theo HM-CHAT-515 (không đếm hội thoại bị phụ huynh tắt) |
| 18_MODR | `POST /reports` nhận `attached_message_ids[]`, `attachment_consent`, lưu snapshot; admin chỉ xem snapshot; `room_mute` với `scope.conversation_id`; restrict scopes `message`, `room_message`, `group_invite`; từ khóa "chặn" và domain chặn cho bề mặt `chat`, `room`; danh sách từ khóa "người lớn" cho bề mặt `room_message` (từ chối với người gửi 16–17 tuổi, gắn `adults_only` kèm bản che với người gửi từ 18 tuổi, QT-15); action gắn `adults_only` cho tin phòng; báo cáo từ chat có người dưới 18 tuổi tối thiểu S1; outbox `block.created`; ưu tiên case phòng đang live |
| 19_ADM | ADM-17 theo 13.5, 13.6; permission `room.manage`, `room.moderate`; phân công trực theo ca DEC-021; dòng thời gian phòng hiện nhãn `adults_only` |
| 20_PRIV | Consent `chat_messaging` theo QT-08 (người dưới 16 tuổi do phụ huynh cấp); lưu giữ DM, nhóm không tự xóa, phòng 30 ngày sau `locked`; outbox `account.deletion_executed`; xuất dữ liệu gồm tin trong hội thoại tham gia (người khác chỉ hiện nickname), phụ huynh yêu cầu thay cho con dưới 16 tuổi |
| 21_ANL | Giá trị `room` cho `conversation_type` của `message_sent`; không ghi sự kiện CHAT cho người dưới 16 tuổi |
| 22_MINR | Đọc `minor_settings`, consent `chat_messaging` trong `guardian_consents` và trạng thái hết giờ chơi; phát thay đổi để CHAT thu hồi subscription (QT-14, QT-16); bật công tắc tin nhắn hoặc nhóm ở AUTH-16, MINR-01 hiện đủ 6 ý QT-08; `GET /guardian/children/{id}/activity` dùng dữ liệu QT-17; MINR-03 là màn hết giờ của CHAT-01, ROOM-01 |
| 40 | Đăng ký key 13.9; bỏ key liệt kê ở 13.13 dòng P-B |

## 13.13. Ghi đè phụ lục

| Phụ lục | Mục | Nội dung bị thay | Quy tắc v3.1 |
| --- | --- | --- | --- |
| P-A1 | A.5 dòng 19 | Match Room "V1" / "MVP cơ bản sau feature flag [CẦN PHÊ DUYỆT]" | MVP sau `feature.room.enabled`, mở khi admin bật cho trận và có moderator trực (HM-ROOM-203) |
| P-A1 | A.5 dòng 18 | Read receipt, typing, presence "không bật ở MVP" | [V1]: không code, flag, frame, cột dữ liệu (DEC-013) |
| P-B | `chat.*`, `room.*` | Nhãn ĐỀ XUẤT / CẦN PHÊ DUYỆT; thiếu giá trị | Giá trị chốt và key (mới) theo 13.9 |
| P-B | `chat.group.invite_ttl_hours = 168` | Key trùng nghĩa | Chỉ dùng `chat.group.invite_expiry_days = 7` |
| P-B | `room.message.retention_days` | Alias | Chỉ `room.message_retention_days = 30`, tính từ `locked_at` |
| P-B | `chat.message.retention_days` | CẦN PHÊ DUYỆT | `= 0` |
| P-B | `feature.chat.read_receipts.enabled`, `feature.chat.typing.enabled`, `feature.chat.presence.enabled`, `presence.ttl_seconds` | Flag, cache cho V1 | Bỏ |
| P-B | `modr.context.messages_window = 20`, `modr.dm_context.messages` | 20 tin quanh tin bị báo cáo | Bỏ; chỉ tin người báo cáo đính kèm, tối đa 1 + `chat.report.max_attached_messages = 20` (DEC-047) |
| P-C | C.3 HM-SEC-501, B `sec.new_account.days` | "Tài khoản mới" = tuổi < `sec.new_account.days` hoặc chưa xác thực | Tuổi < `modr.premod.new_account_hours = 72` giờ; mọi tài khoản đã xác thực OTP |
| P-C | C.1.4 (HM-PRIV-501…508), C.1.5, C.4 AC-PROF-51 | Bảo vệ người 16–17 trong DM, nhóm, phòng, push | Thay bằng chương 22 (APR-002): ma trận 22 §22.5 cho cả ba nhóm `under_13`, `13_15`, `16_17`; ở chương này là QT-14 (DM, nhóm), QT-15 (phòng), push theo 13.8 và 17_NOTI |
| P-C | C.3 HM-CHAT-501 | Mặc định minor `following`; "PO bác được" | Người từ 18 tuổi: `chat.dm.default_allow_from = everyone`. Người dưới 18 tuổi: mặc định `mutual`, chỉ chọn `mutual` hoặc `nobody` (QT-14, 22 §22.5) |
| P-C | C.5 | Chính sách tin nhắn chưa có ràng buộc tuổi | QT-14 theo 22 §22.5; không có lời mời nhắn tin liên quan tới người dưới 18 tuổi; không lộ tuổi (HM-CHAT-522) || P-C | C.3 HM-CHAT-503 | `max_messages_before_accept` không giá trị; hiển thị khi bị từ chối chưa định nghĩa | `= 1`; hiển thị và cooldown từ `expires_at` như nhau cho từ chối, hết hạn (QT-04) |
| P-C | C.3 HM-CHAT-504 | Chỉ lời mời từ người không theo dõi mới vào Lời mời | Mọi lời mời nhóm cần chấp nhận, hiện ở CHAT-07; người mời phải thỏa `dm_allow_from` (QT-05) |
| P-C | C.3 HM-CHAT-505 | Áp cho DM | Áp DM và nhóm; Match Room cấm mọi link |
| P-C | C.2.2 dòng Match Room | "A: tin của B ẩn hẳn" | Thu gọn với A (DEC-019) |
| P-C | C.2.2 dòng Nhóm chung | B "không mention, trích dẫn, react tin A" | Chat MVP không có mention, trích dẫn, reaction; hai bên không mời nhau vào nhóm |
| P-D1 | D.6 | `deleted_by_sender` (CR-012); thiếu trạng thái khi người gửi xóa tài khoản | Không có `deleted_by_sender`; thêm `erased` ("Tin nhắn đã bị xóa", body NULL); khôi phục từ `removed_by_moderator` phát lại `message.created` |
| P-D2 | D.7 bảng thành viên | `chat.group.invite_ttl_hours = 168`; thông báo `chat.group_invite` | `chat.group.invite_expiry_days = 7`; thông báo `chat.request` |
| P-D2 | D.7 HM-CHAT-202 | `chat.group.invite_requires_acceptance = true` "cho tới khi DM policy quyết khác" | Luôn cần chấp nhận; không có key |
| P-D2 | D.7 HM-ROOM-201 | Quyền đọc/gửi = `active`, không `room_mute`, phòng `active` | Đọc: `active`/`restricted`, phòng `active`/`locked`, flag bật; gửi thêm: không restrict `room_message`, không `room_mute`, phòng `active`, nhóm tuổi `16_17` hoặc `18_plus` với slow mode hiệu lực theo QT-15 (APR-002) |
| P-D2 | D.7 bảng hội thoại và đoạn giờ Match Room [CẦN PHÊ DUYỆT] | Giờ "khuyến nghị"; thiếu điều kiện mở, lý do khóa | Chốt 60/60/30; state machine 13.4.5 (HM-ROOM-203, `lock_reason`, `safety_timeout`, `locked → scheduled` khi hoãn rồi xếp lịch, `locked → archived`) |
| P-E | E.2 Tin nhắn | Badge "số hội thoại chưa đọc" | Số tin chưa đọc, không mute, "99+" (DEC-016) |
| P-E | E.2 Home, Match | "Lối vào Match Room nếu ROOM thuộc V1" | MVP: MATCH-02, widget H2 khi phòng `active`/`locked` |
| P-E | E.3.5 CHAT-01, CHAT-07 | Lời mời "nếu DM policy có" | Luôn có; CHAT-01 có sheet đồng ý QT-08 |
| P-E | E.3.5 CHAT-04 | `chat.mute.options` không giá trị | `1h, 8h, 24h, 7d, until_unmuted` |
| P-E | E.3.5 CHAT-06 | Ảnh nhóm "theo Phụ lục C/J" | Upload chỉ khi `feature.comm.media_image.enabled = true`, không thì ảnh có sẵn |
| P-E | E.3.5 ROOM-01 | "MVP hay V1 chờ Phụ lục A"; tab Diễn biến | MVP sau flag; tab Chat, Dự đoán (chỉ khi `feature.pred.enabled = true`); không có tab Diễn biến (DEC-024, APR-002); header có nhãn "có thể trễ"; người dưới 16 tuổi chỉ đọc; không poll; trạng thái 13.5 |
| P-E | E.3.5 CHAT-01, CHAT-02 | Không có trạng thái theo tuổi | Trạng thái `chat.minor.not_available`, `chat.minor.disabled_by_guardian`, MINR-03 (13.5) |
| P-E | E.9.2 HM-CHAT-104 | Chấp nhận "nếu DM policy yêu cầu" | Luôn cần chấp nhận |
| P-F | F.3 | Thiếu mã lỗi CHAT, ROOM | Thêm `CHAT_CONSENT_REQUIRED`, `CHAT_MESSAGE_REJECTED`, `CHAT_REQUEST_PENDING`, `CHAT_OWNER_MUST_TRANSFER`, `ROOM_NOT_OPEN`, `ROOM_BUSY` |
| P-F | F.6 HM-CHAT-209 | Read receipt, typing, presence sau flag OFF | [V1], không flag, không code |
| P-F | F.8 bảng sự kiện, lệnh client | `typing.update`, `presence.update`, `conversation.read` của người khác; `typing.start`, `typing.stop` | Bỏ khỏi MVP; thêm `room.restriction`; `message.created` thêm `sender`, `collapsed` |
| P-F | F.7 `DELETE /messages/{id}` | Thu hồi tin | Không xây ở MVP |
| P-F | F.7 `GET /fixtures/{id}/room` | "Theo DEC-015", chưa có response | MVP, response 13.6; thêm endpoint lời mời, `/me/chat-settings`, admin phòng (13.6) |
| P-F | F.7 admin `GET /admin/content/{type}/{id}` | Tin riêng trong `modr.context.messages_window = 20` tin quanh tin bị báo cáo | Chỉ snapshot tin được đính kèm có đồng ý; không API đọc hội thoại DM, nhóm |
| P-G | G.3 `messages` | `status` ∈ {visible, removed_by_moderator}; `body` luôn bắt buộc | Thêm `erased`; `body` NULL khi `erased` |
| P-G | G.3 | Thiếu bảng lời mời, cài đặt nhắn tin, vận hành phòng | Thêm `message_requests`, `chat_user_settings`, `match_rooms`, `match_room_moderators`; `conversation_members.invite_expires_at` |
| P-G | G.5 dòng Tin nhắn | "Tin nhắn không còn khả dụng" | "Tin nhắn đã bị xóa" (DEC-012) |
| P-G | G.8 Presence | `presence:{user_id}` | Không có ở MVP; giữ `room:{id}:count` |
| P-J | J.4 bảng action `room_mute` | `room.moderator_mute.durations` không giá trị | `10, 30, 60, until_readonly` phút |
| P-J | J.5 dòng Grooming | "cắt hội thoại với minor" | Người lớn tìm cách tiếp cận trẻ em: S0, khóa ngay, giữ bằng chứng (22 HM-MINR-603, 18_MODR); QT-14 đã chặn mọi tin nhắn giữa người lớn và người dưới 16 tuổi, và giữa người lớn với `16_17` khi chưa theo dõi lẫn nhau |
| P-J | J.7 chú thích (6) | Xem tin được báo cáo ± `modr.dm_context.messages` tin | Chỉ tin người báo cáo đính kèm (QT-09) |
| P-J | J.9 dòng Tin nhắn 1:1, nhóm và Tin Match Room | Cách xóa [CẦN PHÊ DUYỆT] | DM, nhóm không tự xóa; xóa tài khoản → `erased`; phòng xóa cứng 30 ngày sau `locked_at` |
| P-L | Bảng flag `feature.chat.{read_receipts,typing,presence,media}.enabled` | Flag V1 | Bỏ |
| P-M | M.12 TC-QA-101 | Match Room "V1" | MVP |
| P-M | M.13.1 dòng Group chat/Match Room; dòng Presence, typing | [CẦN PHÊ DUYỆT]; presence, typing | Thu gọn với người chặn, không mời nhau; không presence, typing |
| P-M | M.13.5 | Thứ tự (`created_at`, `id`) | Theo `seq` |
| P-M | M.15 AC-CHAT-07 | "[CẦN PHÊ DUYỆT] M còn xem lịch sử cũ" | Mất quyền toàn bộ lịch sử (HM-CHAT-202) |
| P-M | M.15 AC-ROOM-01…04 | Nhãn V1; "moderator được miễn" slow mode; giờ [CẦN PHÊ DUYỆT] | MVP; staff không gửi tin nên không miễn trừ; viết lại ở 13.11 |
| P-N1 | N.3 ghi chú sau bảng biến | Slow mode, kích thước, chia phòng "phải được quyết" | Slow mode 10 giây, trần 20 tin/giây/phòng; không chia phòng ở MVP (DEC-010) |
| P-N3 | N.6 `chat.message`, `chat.request` | Xem trước nội dung; "luôn ẩn với người 16–17" | Payload không nội dung cho mọi người (DEC-023); người dưới 18 tuổi không nhận push 22:00–07:00 (22 §22.5, 17_NOTI); điều kiện 13.8 || P-F | F.8 kênh `room:` | Chuyển tiếp `fixture.event` thành `room.event` (14_MATCH) | Không có ở MVP (DEC-024, APR-002); thêm `message.restricted`; `subscription.revoked` có lý do `guardian_disabled`, `playtime_exceeded` (`4403`) |
| P-F | F.3 | Thiếu mã lỗi theo tuổi ở CHAT, ROOM | Dùng `MINR_AGE_RESTRICTED`, `MINR_GUARDIAN_DISABLED`, `MINR_PLAYTIME_EXCEEDED` của chương 22, chỉ về tình trạng của chính người gọi (HM-CHAT-522) |
| P-G | G.3 `messages` | Không có cột theo đối tượng | Thêm `audience_restriction`, `body_masked` (13.7, 22 §22.13) |
| P-M | M.15 AC-ROOM-03 | Diễn biến trùng `source_event_id` | Đã bỏ; AC-ROOM-03 kiểm header "có thể trễ" và không có tab Diễn biến (13.11) |
| P-IV | AIP.6 dòng 12 | "DEC-009 (giữ OFF)" | Không flag V1; slice chat theo 13.2 |
