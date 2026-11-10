# P-N3 · Phụ lục N (phần 3) — Catalog thông báo MVP

> Phụ lục chi tiết P-N3 của Hang MU Master Specification v3.1 (kế thừa gói v2.1). Đặc tả chính (chương 00–41) thắng khi có chỗ lệch. Mọi nhãn [CẦN PHÊ DUYỆT] và [ĐỀ XUẤT MẶC ĐỊNH] cũ đã được giải quyết ở chương 02 (APR-001): nội dung không nằm trong bảng "Ghi đè v3.1" dưới đây là ĐÃ CHỐT; phương án nào khác với quyết định ở 02 thì không dùng; giá trị tham số cuối cùng nằm ở 40_Phu_luc_Cau_hinh. Số mục là số riêng của phụ lục này.

## Ghi đè v3.1

| Mục | Bị thay thế | Quy định v3.0 | Chương |
| --- | --- | --- | --- |
| N.6 `chat.message`, `chat.request` | Xem trước nội dung; "luôn ẩn với người 16–17" | Payload không nội dung cho mọi người (DEC-023); người dưới 18 tuổi không nhận push 22:00–07:00 (22 §22.5, 17_NOTI); điều kiện 13.8 | 13 |
| §N.6 dòng `match.*` | — (giữ [V1]) | Không đổi; MVP không gửi thông báo sự kiện trận | 14 |
| N.6 dòng `prediction.result, prediction.voided, prediction.kickoff_changed`, `prediction.reminder` | "trận bị huỷ/hoãn"; dedupe theo `fixture_id`; nhắc "trận bạn đã bật nhắc" | Void gồm mọi lý do ở 15.3 mục 17; dedupe theo 15.12 (17_NOTI); nhắc theo nhóm opt-in, chỉ cho người chưa dự đoán | 15 |
| §N.6 toàn bảng | Nhãn "ĐỀ XUẤT MẶC ĐỊNH"; catalog 10 dòng gộp | Catalog 21 loại ở 17.3.1, đã chốt; không loại nào ngoài bảng | 17 |
| §N.6 `social.reply` | Một loại cho cả trả lời bình luận và bình luận vào bài | Tách `social.comment` (gom theo bài) và `social.reply` (gom theo bình luận cha); ưu tiên mention > reply > comment | 17 |
| §N.6 `chat.message` | "xem trước nội dung theo cài đặt, luôn ẩn với người 16–17"; mẫu "{n} tin nhắn mới từ {a}" | Không xem trước, không tùy chọn xem trước, không quy tắc tuổi; push chữ chung "Bạn có tin nhắn mới"; tối đa 2 push/60 giây/hội thoại | 17 |
| §N.6 `prediction.reminder` | "trận bạn đã bật nhắc"; mẫu "Còn 1 giờ để dự đoán trận {h}–{a}" | Một công tắc chung `prediction_reminder` (mặc định tắt), cho trận đang mở mà người dùng chưa dự đoán; push chữ chung, không tên đội | 17 |
| §N.6 `prediction.*` | Dedupe `pred.{loại}:{prediction_id hoặc fixture_id}:{revision}` | Dedupe riêng từng loại (17.3.1); chấm lại chỉ gửi khi điểm đổi | 17 |
| §N.6 `safety.*` | Ba loại, `safety.moderation` | Bốn loại `safety.moderation_notice`, `safety.appeal_decided`, `safety.report_resolved` (chỉ trung tâm), `safety.premod_overdue`; cả nhóm bắt buộc | 17 |
| §N.6 `security.*` | "đổi mật khẩu"; "bỏ qua giờ yên lặng"; dedupe `sec:{event}:{session_id}` | Không mật khẩu (DEC-001), không giờ yên lặng; 6 loại ở 17.3.1 với dedupe riêng; ngoài trần tần suất | 17 |
| §N.6 `match.*` | Dòng trong catalog | [V1]; không enum, công tắc, code ở MVP | 17 |
| §N.6 quy tắc gửi: giờ yên lặng | Người lớn mặc định tắt, người 16–17 bật sẵn, push bị hoãn | Giờ yên lặng [V1] với người lớn; người dưới 18 tuổi không nhận push trong 22:00–07:00 (22.5); bỏ quy tắc riêng 16–17 (DEC-018) | 17 |
| §N.6 quy tắc gửi: trần, provider, token | "đề xuất" | Chốt `noti.push.max_per_hour = 10` trừ security; FCM cho cả hai nền tảng; vòng đời token theo 17.3.5 (thêm `session_revoked`, `stale`, `token_reassigned`) | 17 |
| §N.6 mẫu | Mẫu push có `{a}`, `{h}–{a}`, `{points}` | Push không tham số (17.3.4); mẫu có tham số chỉ trong trung tâm, client dựng từ `template_key` + `params` | 17 |
| Dòng safety | `safety.moderation`, `safety.appeal`, `safety.report_update` | `safety.moderation_notice`, `safety.appeal_decided`, `safety.report_resolved`, `safety.premod_overdue` (17_NOTI) | 18 |
| N.6 | Giờ yên lặng bật sẵn cho 16–17 tuổi | Chặn push 22:00–07:00 cho mọi người dưới 18 tuổi (22.5) | 22 |

---


## N.6. Catalog thông báo MVP \[ĐÃ CHỐT; phạm vi theo DEC-054\]

| Loại | Trigger | Kênh | Mặc định | Dedupe key | Gom | Mẫu |
| --- | --- | --- | --- | --- | --- | --- |
| social.reply | Trả lời bình luận hoặc bình luận vào bài của bạn | Push + trung tâm | Bật | comment:{comment\_id} | Theo bài, 15 phút | "{a} đã trả lời bình luận của bạn" |
| social.mention | Nhắc đến bạn | Push + trung tâm | Bật | mention:{content\_id}:{user\_id} | Không | "{a} đã nhắc đến bạn trong một bình luận" |
| social.reaction, social.follow | Like nội dung của bạn; người theo dõi mới | Trung tâm (push tắt) | Bật | {loại}:{target}:{ngày} | "{a} và {n} người khác…" | "{a} và {n} người khác đã thích bài của bạn" |
| chat.message | Tin nhắn mới trong hội thoại không bị mute | Chỉ push, không vào trung tâm | Bật | message:{message\_id} | Theo hội thoại, 60 giây | "{n} tin nhắn mới từ {a}"; xem trước nội dung theo cài đặt, luôn ẩn với người 16–17 |
| chat.request | Lời mời nhắn tin hoặc vào nhóm | Push + trung tâm | Bật | chat.request:{conversation\_id}:{user\_id} | Không | "{a} muốn nhắn tin với bạn" |
| prediction.reminder | Sắp hết hạn dự đoán trận bạn đã bật nhắc | Push | Tắt (opt-in, §15) | pred.reminder:{fixture\_id}:{user\_id} | Không | "Còn 1 giờ để dự đoán trận {h}–{a}" |
| prediction.result, prediction.voided, prediction.kickoff\_changed | Đã chấm; trận bị huỷ/hoãn; giờ thi đấu đổi từ 15 phút | Push + trung tâm, chỉ người đã dự đoán | Bật | pred.{loại}:{prediction\_id hoặc fixture\_id}:{revision} | Không | "Đã có điểm dự đoán trận {h}–{a}: +{points}" |
| safety.moderation, safety.appeal, safety.report\_update | Xử lý vi phạm; kết quả kháng nghị; báo cáo của bạn đã xử lý | Push + trung tâm (report\_update chỉ trung tâm) | Bắt buộc với hai loại đầu | modr.notice:{action\_id}; appeal:{id}:{status}; report:{case\_id} | Không | "Nội dung của bạn đã bị gỡ do vi phạm Tiêu chuẩn cộng đồng" |
| security.\* | Đăng nhập thiết bị mới, đổi mật khẩu, thu hồi phiên, phát hiện dùng lại refresh token, yêu cầu xóa tài khoản | Push + trung tâm | Bắt buộc, bỏ qua giờ yên lặng | sec:{event}:{session\_id} | Không | "Tài khoản của bạn vừa đăng nhập trên thiết bị mới" |
| match.\* (kickoff, bàn thắng, hết hiệp, hết trận) | Sự kiện trận | Push | V1 (notifications nâng cao), opt-in theo trận | match:{source\_event\_id} | Không | Bàn thắng bị VAR hủy thì gửi đúng một thông báo đính chính |

Quy tắc gửi:

- Điều kiện nhận (quyền xem, chặn, membership, trạng thái tài khoản) kiểm tra lại lúc gửi, không chỉ lúc tạo; payload push chỉ chứa route, ID, loại; mở deep link thì xác thực quyền lại.
- Giờ yên lặng: người lớn mặc định tắt, khi bật gợi ý 22:00–07:00; người 16–17 bật sẵn. Giờ yên lặng chỉ chặn push, thông báo vẫn vào trung tâm; push bị hoãn phát khi hết giờ yên lặng nếu còn giá trị.
- Trần tần suất đề xuất: tối đa 10 push mỗi giờ mỗi người (trừ security); vượt thì chuyển sang trung tâm. Thông báo trong trung tâm giữ 90 ngày.
- Provider đề xuất: FCM cho Android và iOS qua thư viện firebase\_messaging (ADR-008); đây là luồng dữ liệu xuyên biên giới cần vào sổ nhà cung cấp. Token theo installation\_id: đăng ký khi đăng nhập, cập nhật khi đổi, vô hiệu khi đăng xuất, khi provider báo token không còn hợp lệ, hoặc khi xóa tài khoản.
- AI không gửi thông báo ở MVP; quota hiển thị ngay trong màn AI. Mỗi loại có công tắt theo nhóm trong cài đặt thông báo; security không tắt được.
