# 22. Người chưa thành niên, phụ huynh và thời gian chơi (MINR)

Chương này sở hữu mọi quy tắc dành cho người dưới 18 tuổi (APR-002, DEC-018). Chương khác chỉ tham chiếu tới đây. Câu "chỉ 18+" hoặc "bỏ quy tắc 16–17" còn sót ở chỗ khác đều bị chương này thay thế.

## 22.1. Mục tiêu, phạm vi, căn cứ

Mục tiêu: mở app cho mọi lứa tuổi mà vẫn làm đủ các nghĩa vụ sau.

| Căn cứ | Nghĩa vụ |
| --- | --- |
| NĐ 147/2024 Đ27 k3a (mạng xã hội) | Trẻ dưới 16 tuổi: cha, mẹ hoặc người giám hộ đăng ký bằng thông tin của mình và giám sát nội dung trẻ truy cập, đăng tải, chia sẻ |
| NĐ 147 Đ28 k2g, Đ35 k13 | Phân loại và cảnh báo nội dung không phù hợp với trẻ em; áp dụng biện pháp bảo vệ trẻ em |
| NĐ 147 Đ48 k1 (trò chơi G2) | Người chơi dưới 18 tuổi: tối đa 60 phút mỗi trò chơi và 180 phút mỗi ngày cho mọi trò chơi (00:00–24:00); nhắc "chơi quá 180 phút một ngày sẽ ảnh hưởng xấu đến sức khỏe" mỗi 30 phút. Người chơi dưới 16 tuổi đăng ký bằng thông tin cha mẹ, cha mẹ giám sát thời gian và nội dung chơi. Tài khoản xác thực bằng số di động Việt Nam |
| NĐ 147 Đ38 | Hiển thị phân loại độ tuổi của trò chơi |
| Luật 91/2025 Đ24, Đ29 k1 | Xử lý dữ liệu của trẻ em cần sự đồng ý của người đại diện. Công khai đời sống riêng tư của trẻ từ đủ 7 tuổi cần cả trẻ và người đại diện đồng ý. Không yêu cầu ảnh giấy tờ để xác thực |
| Apple, Google Play | Khai phân loại tuổi đúng; Google Play áp dụng chính sách Families khi đối tượng mục tiêu có trẻ dưới 13 tuổi (X-15) |

Ngoài MVP: tính năng kết nối fan [V2] vẫn chỉ dành cho người 18+ (DEC-004). Dự thảo sửa NĐ 147 (07/2026) có thể hạ giới hạn chơi của người dưới 16 tuổi xuống 60 phút mỗi ngày. Mọi giới hạn là tham số, đổi được không cần phát hành.

## 22.2. Nhóm tuổi

| `age_band` | Điều kiện (tính theo giờ Việt Nam) | Người đăng ký | Người đồng ý xử lý dữ liệu |
| --- | --- | --- | --- |
| `under_13` | Dưới 13 tuổi | Cha mẹ hoặc người giám hộ | Cha mẹ; với nội dung công khai đời tư, trẻ từ 7 tuổi cũng xác nhận |
| `13_15` | Từ 13 tới dưới 16 tuổi | Cha mẹ hoặc người giám hộ | Cha mẹ, kèm xác nhận của trẻ |
| `16_17` | Từ 16 tới dưới 18 tuổi | Chính người dùng | Chính người dùng |
| `18_plus` | Từ 18 tuổi | Chính người dùng | Chính người dùng |

- **HM-MINR-001.** Ngày sinh bắt buộc ở AUTH-08 (10_AUTH), trước mọi bước khác. Server tính `age_band`. Người sinh ngày 29/02 có sinh nhật vào 01/03 ở năm không nhuận. Ngưỡng tuổi là `minr.age.teen_min_years = 13`, `minr.age.self_registration_min_years = 16`, `minr.age.adult_years = 18`.
- **HM-MINR-002.** Job `minr.age_band_rollover` chạy hằng ngày lúc 00:05 để chuyển nhóm vào ngày sinh nhật.
  - Chuyển nhóm không tự nới cài đặt bảo vệ. Người dùng nhận thông báo và tự chọn có nới hay không.
  - Tròn 16 tuổi: người dùng tự quản lý đồng ý của mình. Đồng ý của phụ huynh cho AI (`ai_third_party_minor`) hết hiệu lực; người dùng tự đồng ý ở AI-06. Cha mẹ vẫn xem được Khu vực phụ huynh tới khi người dùng hủy liên kết.
  - Tròn 18 tuổi: giới hạn thời gian chơi và ma trận hạn chế (22.5) không còn áp dụng.
- **HM-MINR-003.** Người dùng không tự sửa ngày sinh. Sửa qua hỗ trợ (19_ADM):
  - sửa thành ít tuổi hơn: hiệu lực ngay. Nếu vì thế dưới 16 tuổi thì tài khoản bị khóa tới khi cha mẹ hoàn tất luồng 22.3;
  - sửa thành nhiều tuổi hơn: tối đa `auth.dob.age_up_corrections_max = 1` lần.
- **HM-MINR-004.** Không xác minh tuổi bằng ảnh giấy tờ. Nghi khai sai tuổi thì xử lý theo 22.9.

## 22.3. Cha mẹ đăng ký cho trẻ dưới 16 tuổi

Luồng đăng ký (màn AUTH-15, AUTH-16):
1. Ở AUTH-08, nếu ngày sinh cho kết quả dưới 16 tuổi, app hiện "Cần cha, mẹ hoặc người giám hộ đăng ký cùng bạn".
2. Cha mẹ nhập họ tên, ngày sinh và số di động Việt Nam của mình. Ngày sinh phải cho kết quả từ 18 tuổi, nếu không thì dừng.
3. OTP gửi tới số của cha mẹ. Cha mẹ nhập OTP. Bước này dùng chung luồng và giới hạn OTP của 10_AUTH.
4. Cha mẹ đọc rồi đồng ý thay cho con:
   - bắt buộc: Điều khoản, Tiêu chuẩn cộng đồng, Chính sách quyền riêng tư (bản dành cho phụ huynh);
   - tùy chọn: bật tin nhắn (chỉ cho nhóm `13_15`), bật AI.
5. Trẻ đặt nickname và chọn avatar có sẵn. Trẻ từ 7 tuổi xác nhận một câu đơn giản: "Mình hiểu nickname và bài viết của mình sẽ hiện với người khác trong app".
6. Tài khoản của trẻ được tạo và liên kết với hồ sơ phụ huynh (`guardians`). Cha mẹ nhận SMS xác nhận.

| ID | Quy tắc |
| --- | --- |
| HM-MINR-101 | Tài khoản dưới 16 tuổi không có số điện thoại riêng: `users.phone_e164 = NULL`, `login_guardian_id` trỏ tới hồ sơ phụ huynh. Đăng nhập bằng số của cha mẹ (OTP tới cha mẹ), sau đó chọn hồ sơ ở AUTH-17 nếu số đó gắn với nhiều hồ sơ (tài khoản riêng của cha mẹ và các con) |
| HM-MINR-102 | Mỗi hồ sơ phụ huynh liên kết tối đa `minr.guardian.max_children = 5` tài khoản trẻ. Một trẻ có đúng một phụ huynh chính. Đổi phụ huynh phải qua hỗ trợ (19_ADM) |
| HM-MINR-103 | Phụ huynh có thể không có tài khoản Hang MU riêng. Nếu có, hai bản ghi tách biệt: `users` của phụ huynh và `guardians`, liên kết bằng cùng số điện thoại đã xác thực |
| HM-MINR-104 | Lưu theo NĐ 147 Đ27 k3a và Đ48 k1: họ tên, ngày sinh và số điện thoại của phụ huynh (mã hóa cấp trường), ngày sinh của trẻ. Không thu ảnh giấy tờ |
| HM-MINR-105 | Mọi đồng ý thay cho trẻ được lưu ở `guardian_consents`, có version, có thể rút. Rút đồng ý bắt buộc thì tài khoản trẻ bị khóa và app hướng dẫn xóa tài khoản |
| HM-MINR-106 | SMS giao dịch tới phụ huynh qua `SmsSender` (10_AUTH), loại ở 17_NOTI HM-NOTI-212, khi: tài khoản trẻ được tạo; đổi đồng ý; tài khoản trẻ bị hạn chế, khóa hoặc có yêu cầu xóa (sự kiện `moderation.action_applied` có `guardian_linked = true`); moderator xác nhận trẻ là nạn nhân trong vụ việc S0/S1 (sự kiện `modr.minor_victim_confirmed`, không kèm chi tiết) |

[XNBN, X-14] Luật sư xác nhận luồng này đáp ứng NĐ 147 Đ27, Đ48 và Luật 91 Đ24.

## 22.4. Khu vực phụ huynh (MINR-01)

**Cách vào:**
- từ app của trẻ: nút "Phụ huynh" trong Cài đặt, xác thực bằng OTP tới số của phụ huynh;
- từ tài khoản riêng của phụ huynh: chuyển hồ sơ.

Phiên phụ huynh hết hạn sau `minr.guardian.session_minutes = 15` phút.

| Chức năng | Chi tiết |
| --- | --- |
| Thời gian chơi | Hôm nay và 7 ngày gần nhất, theo trò chơi (22.6) |
| Hoạt động | Danh sách bài viết và bình luận của trẻ (nội dung đầy đủ, nguồn: `CommunityActivityReader.list_by_author` của 12_COMM); danh sách hội thoại (nickname người kia, số tin, lần cuối) nhưng không có nội dung tin nhắn; số câu hỏi AI theo ngày, không có nội dung hội thoại AI. Cách này giám sát nội dung đăng tải mà vẫn giữ quyền riêng tư tin nhắn (Luật 91 Đ29 k4) [XNBN X-14] |
| Cài đặt | Bật/tắt tin nhắn 1:1 và nhóm (nhóm `13_15`); bật/tắt AI; giảm giới hạn thời gian chơi (không tăng quá mức luật cho phép) |
| Đồng ý | Xem và rút từng đồng ý |
| Dữ liệu | Yêu cầu xuất dữ liệu của trẻ; yêu cầu xóa tài khoản trẻ (20_PRIV) |
| Báo cáo | Báo cáo một người dùng hoặc nội dung liên quan tới trẻ (`POST /guardian/children/{id}/reports`, vào 18_MODR, mức tối thiểu S1); xem trạng thái các báo cáo đã gửi |
| Đổi phụ huynh | Gửi yêu cầu hỗ trợ có `child_user_id` tới 19_ADM; hỗ trợ chạy lại luồng 22.3 ở chế độ "đổi phụ huynh" (OTP tới số phụ huynh mới) |

Quy tắc:
- Phụ huynh không đăng bài, không nhắn tin thay cho trẻ.
- Mọi thao tác của phụ huynh đều có audit `minr.guardian_action`.

## 22.5. Ma trận hạn chế theo nhóm tuổi

Mọi kiểm tra chạy ở server (REST, WebSocket, push, tìm kiếm). Người dùng từ 18 tuổi không bị ma trận này hạn chế.

| Bề mặt | `under_13` | `13_15` | `16_17` |
| --- | --- | --- | --- |
| Đọc feed, bài, bình luận | Có; ẩn nội dung `adults_only` (22.7) | Có; ẩn `adults_only` | Có; ẩn `adults_only` |
| Đăng bài, bình luận | Không | Có; mọi bài và bình luận qua kiểm duyệt trước (DEC-020) | Có; quy tắc như người lớn mới |
| Ảnh trong bài | Không | Không | Có (pipeline 12_COMM) |
| Avatar | Chỉ avatar có sẵn | Chỉ avatar có sẵn | Có sẵn hoặc tải ảnh |
| Like | Có | Có | Có |
| Theo dõi người khác | Chỉ theo dõi người dưới 18 tuổi | Có | Có |
| Người khác theo dõi mình | Chỉ người dưới 18 tuổi | Chỉ người dưới 18 tuổi | Có; mặc định hồ sơ mức `followers` |
| Hiện trong tìm kiếm người dùng | Không | Chỉ với người dưới 18 tuổi | Có |
| Tin nhắn 1:1 | Không | Mặc định tắt. Phụ huynh bật thì chỉ nhắn với người dưới 18 tuổi đã theo dõi lẫn nhau | Chỉ với người đã theo dõi lẫn nhau. Không có lời mời nhắn tin nào liên quan tới người dưới 18 tuổi (13_CHAT ASM-237) |
| Nhóm chat | Không | Mặc định tắt. Phụ huynh bật thì chỉ nhóm có mọi thành viên dưới 18 tuổi | Chỉ khi được người đã theo dõi lẫn nhau mời |
| Match Room | Chỉ đọc | Chỉ đọc | Đọc và gửi; slow mode `minr.room.slow_mode_seconds = 30`; lọc từ khóa ở mức chặt nhất |
| Dự đoán, leaderboard | Có (tính giờ chơi, 22.6) | Có | Có |
| AI Manucian | Phụ huynh đồng ý; chế độ trẻ em (22.8) | Phụ huynh đồng ý; chế độ trẻ em | Tự đồng ý; chế độ trẻ em |
| Push | Không gửi trong 22:00–07:00 (`minr.push.quiet_start = 22:00`, `minr.push.quiet_end = 07:00`); thông báo vẫn vào trung tâm | Như cột trái | Như cột trái |
| Analytics T1 (21_ANL) | Không ghi | Không ghi | Ghi khi chính người dùng đồng ý |
| Hiển thị trên leaderboard | Nickname và avatar có sẵn; người lớn không mở được hồ sơ | Như cột trái | Như người lớn |

Khi thao tác bị chặn vì nhóm tuổi, server trả `403 MINR_AGE_RESTRICTED`. Thao tác bị chặn vì phụ huynh tắt thì trả `403 MINR_GUARDIAN_DISABLED`. Không tiết lộ tuổi của người khác: khi bị chặn vì tuổi của người nhận, người gửi chỉ thấy `NOT_FOUND` hoặc thông điệp chung.

## 22.6. Giới hạn thời gian chơi (dưới 18 tuổi)

| ID | Quy tắc |
| --- | --- |
| HM-MINR-301 | Phạm vi tính mặc định `minr.playtime.scope = whole_app`: toàn bộ thời gian app ở foreground được tính là thời gian chơi trò chơi "Hang MU". Khi luật sư xác nhận chỉ cần tính màn trò chơi (X-13) thì đổi thành `game_screens`. Khi đó chỉ tính các màn Dự đoán (PRED-01…06), Xếp hạng và quiz ở V1 |
| HM-MINR-302 | Giới hạn mỗi ngày (00:00–24:00 giờ Việt Nam): `minr.playtime.per_game_minutes = 60` cho mỗi trò chơi; `minr.playtime.daily_total_minutes = 180` cho mọi trò chơi. Với `whole_app`, app là một trò chơi, nên giới hạn thực tế là 60 phút/ngày |
| HM-MINR-303 | Client gửi `POST /me/playtime/heartbeat` mỗi `minr.playtime.heartbeat_seconds = 60` giây khi app ở foreground (màn được tính). Server cộng dồn theo tài khoản, không theo thiết bị: nhiều thiết bị cùng lúc được cộng chung. Một heartbeat tính tối đa 60 giây; heartbeat trùng trong cùng phút bị bỏ |
| HM-MINR-304 | Mỗi `minr.playtime.reminder_interval_minutes = 30` phút thời gian chơi, app hiện banner MINR-02 với câu "Chơi quá 180 phút một ngày sẽ ảnh hưởng xấu đến sức khỏe" và thời gian còn lại |
| HM-MINR-305 | Hết giới hạn: server trả `403 MINR_PLAYTIME_EXCEEDED` cho mọi API của phạm vi đang tính, trừ danh sách được phép: đăng xuất, Cài đặt, Văn bản pháp lý, Khu vực phụ huynh, báo cáo an toàn, yêu cầu xóa tài khoản và xuất dữ liệu. App hiện MINR-03 "Hôm nay bạn đã chơi đủ thời gian, hẹn gặp lại lúc 00:00" |
| HM-MINR-306 | Phụ huynh chỉ được giảm giới hạn, không được tăng vượt mức ở HM-MINR-302 |
| HM-MINR-307 | WebSocket của tài khoản hết giờ chỉ nhận sự kiện an toàn và hệ thống; server gửi `subscription.revoked {code: 4403, reason: playtime_exceeded}` cho các kênh `conv:` và `room:` (03 §3.4) |
| HM-MINR-308 | Dữ liệu `playtime_daily` giữ `minr.playtime.retention_days = 90` ngày |

[XNBN, X-13] Luật sư xác nhận phạm vi tính thời gian chơi.

## 22.7. Nội dung không phù hợp với trẻ em

- **HM-MINR-401.** Bài, bình luận và tin Match Room có thể mang nhãn `audience_restriction = adults_only`. Nhãn được gắn:
  - bởi moderator;
  - tự động khi khớp danh sách từ khóa "người lớn" (18_MODR).
- **HM-MINR-402.** Người dưới 18 tuổi không thấy nội dung `adults_only`: feed, tìm kiếm và thông báo đều lọc bỏ; luồng bình luận hiện "Nội dung đã ẩn". Người lớn thấy kèm nhãn "Nội dung không phù hợp với trẻ em" (NĐ 147 Đ28 k2g).
- **HM-MINR-403.** Trong Match Room, tin khớp từ khóa "người lớn" bị che ký tự với người dưới 18 tuổi.

## 22.8. AI cho người dưới 18 tuổi

- **HM-MINR-501.** Dưới 16 tuổi: cần đồng ý `ai_third_party_minor` của phụ huynh ở MINR-01 (gửi câu hỏi tới Anthropic tại Hoa Kỳ). Từ 16 tới 17 tuổi: tự đồng ý ở AI-06.
- **HM-MINR-502.** Chế độ trẻ em cho mọi người dưới 18 tuổi:
  - dùng cùng model `claude-opus-5-5`, thêm phần hướng dẫn hệ thống cho trẻ em: giọng phù hợp lứa tuổi; từ chối chủ đề người lớn; không hỏi thông tin cá nhân; với chủ đề nhạy cảm (tự hại, bắt nạt) thì khuyên tìm người lớn tin cậy và hiện tài nguyên `safety.support_resources` (18_MODR);
  - bộ lọc đầu ra ở mức chặt nhất;
  - lịch sử AI giữ `minr.ai.history_retention_days = 30` ngày; bản chụp báo cáo câu trả lời (`ai_feedback`) của người dưới 18 tuổi cũng giữ 30 ngày.
- **HM-MINR-503.** Tới khi có X-17 (điều kiện của Anthropic cho người dùng dưới 18 tuổi), `minr.ai.enabled_for_minors = false`. Trong thời gian này API AI trả `403 MINR_AGE_RESTRICTED` với `details.reason = ai_minor_mode_pending`, app hiện chuỗi `ai.minor.waiting`: "AI Manucian đang chuẩn bị chế độ dành cho bạn".

## 22.9. Nghi khai sai tuổi

- **HM-MINR-601.** Báo cáo lý do `suspected_age_misrepresentation` (18_MODR) tạo case mức S1. Moderator xem xét dựa trên nội dung hồ sơ và hành vi, không đòi ảnh giấy tờ.
- **HM-MINR-602.** Moderator kết luận người dùng có vẻ nhỏ hơn tuổi khai, nên đang thuộc nhóm nhỏ hơn:
  - tài khoản được đặt `age_review_lock`: chỉ đọc, ẩn khỏi tìm kiếm;
  - người dùng có `auth.age_review.deadline_days = 14` ngày để xác nhận lại qua hỗ trợ;
  - nếu thuộc nhóm dưới 16 tuổi thì phải có cha mẹ hoàn tất luồng 22.3;
  - quá hạn mà chưa xác nhận thì tài khoản chuyển `suspended` (lý do `age_unverified`).
- **HM-MINR-603.** Người lớn có hành vi tìm cách tiếp cận trẻ em (grooming): xử lý theo 18_MODR mức S0, khóa ngay, giữ bằng chứng.

## 22.10. Kho ứng dụng

- **App Store:** khai phân loại tuổi theo bảng câu hỏi của Apple (có nội dung người dùng tạo, chat, AI). Giới hạn trong app áp dụng theo ngày sinh khai, không theo phân loại của store.
- **Google Play:** đối tượng mục tiêu gồm trẻ dưới 13 tuổi, nên app tuân thủ chính sách Families:
  - không SDK quảng cáo, không SDK analytics bên thứ ba;
  - không thu vị trí chính xác;
  - có chính sách quyền riêng tư cho trẻ em;
  - nội dung người dùng tạo có kiểm duyệt, có báo cáo và chặn.

  Trang Tiêu chuẩn an toàn trẻ em (20_PRIV) có đầu mối liên hệ.
- Notes for Review mô tả luồng phụ huynh, giới hạn thời gian và ma trận 22.5.

[XNBN, X-15] Kết quả phân loại thật do store quyết.

## 22.11. Màn hình

| ID | Mục đích | Thành phần chính |
| --- | --- | --- |
| AUTH-15 | Phụ huynh đăng ký | Họ tên, ngày sinh, số điện thoại của phụ huynh; giải thích vì sao cần |
| AUTH-16 | Phụ huynh đồng ý | Các đồng ý ở 22.3 bước 4, checkbox không tick sẵn; công tắc tin nhắn, AI |
| AUTH-17 | Chọn hồ sơ | Sau OTP của một số có nhiều hồ sơ: hồ sơ của phụ huynh và từng con |
| MINR-01 | Khu vực phụ huynh | 22.4 |
| MINR-02 | Nhắc thời gian chơi | Banner mỗi 30 phút, câu bắt buộc ở 22.6, thời gian còn lại |
| MINR-03 | Hết giờ chơi hôm nay | Thông điệp, giờ mở lại 00:00, lối vào Cài đặt, Khu vực phụ huynh, báo cáo an toàn |
| MINR-04 | Phân loại độ tuổi trò chơi | Hiển thị "00+" (hoặc kết quả cuối X-16) ở màn đầu của Dự đoán và trong Thông tin ứng dụng |

## 22.12. API

| Method, path | Quyền | Mục đích | Lỗi riêng | Idem |
| --- | --- | --- | --- | --- |
| POST /guardian/registrations | pend (token của trẻ sau AUTH-08) | Bắt đầu luồng phụ huynh: `guardian_full_name`, `guardian_birth_date`, `guardian_phone` → gửi OTP | `MINR_GUARDIAN_UNDERAGE`, `AUTH_PHONE_INVALID`, `RATE_LIMITED` | IK |
| POST /guardian/registrations/{id}/verify | pend | OTP của phụ huynh, các đồng ý → kích hoạt tài khoản trẻ | `AUTH_OTP_INVALID`, `AUTH_OTP_LOCKED` | IK |
| POST /guardian/sessions | user (trẻ) hoặc phụ huynh | Mở phiên phụ huynh bằng OTP | `AUTH_OTP_INVALID` | IK |
| GET /guardian/children; GET /guardian/children/{id}/activity | guardian | Danh sách con; thời gian chơi, bài, bình luận, danh sách hội thoại (không nội dung tin) | `NOT_FOUND` | — |
| GET, PUT /guardian/children/{id}/settings | guardian | Tin nhắn, nhóm, AI, giới hạn thời gian (chỉ giảm) | `VALIDATION_FAILED` | nat |
| GET, PUT /guardian/children/{id}/consents/{type} | guardian | Xem, cấp, rút đồng ý | — | nat |
| POST /guardian/children/{id}/deletion-request; POST /guardian/children/{id}/data-exports | guardian | Xóa, xuất dữ liệu của trẻ (20_PRIV) | — | IK |
| POST /guardian/children/{id}/reports | guardian | Báo cáo người dùng hoặc nội dung liên quan tới trẻ (18_MODR, tối thiểu S1) | — | IK |
| POST /me/playtime/heartbeat | user (dưới 18 tuổi) | Cộng thời gian chơi; trả `remaining_seconds`, `next_reminder_at` | `MINR_PLAYTIME_EXCEEDED` | nat (theo phút) |
| GET /me/playtime | user | Thời gian đã chơi hôm nay, còn lại | — | — |

Token phiên phụ huynh có scope `guardian`, chỉ gọi được nhóm `/guardian/*`. Mã lỗi `MINR_*` thuộc chương này.

## 22.13. Dữ liệu

| Bảng | Cột chính |
| --- | --- |
| `users` (10_AUTH) | thêm `age_band` CHECK IN ('unknown','under_13','13_15','16_17','18_plus'); `login_guardian_id` (FK `guardians`, NULL với người tự đăng ký); `guardian_pending_lock` boolean (10_AUTH HM-AUTH-505); `phone_e164` có thể NULL khi `login_guardian_id` khác NULL |
| `guardians` | `id`, `phone_e164` (unique), `full_name_enc`, `birth_date_enc`, `verified_at`, `user_id` (NULL nếu phụ huynh không có tài khoản riêng) |
| `user_guardians` | `child_user_id` (unique), `guardian_id`, `relationship` (`parent`, `guardian`), `linked_at`, `unlinked_at` |
| `guardian_consents` | `id`, `guardian_id`, `child_user_id`, `consent_type`, `action`, `document_version`, `occurred_at` (chỉ thêm) |
| `minor_settings` | `user_id`, `dm_enabled`, `group_chat_enabled`, `ai_enabled`, `playtime_limit_minutes` (≤ giới hạn luật), `updated_by_guardian_at` |
| `playtime_daily` | `user_id`, `day` (date, giờ Việt Nam), `game_code` (`hangmu_app` hoặc `prediction`), `seconds`, PK (`user_id`, `day`, `game_code`) |
| `posts`, `comments`, `messages` (12, 13) | thêm `audience_restriction` CHECK IN ('all','adults_only'), mặc định `all` |

Kho pháp lý (20_PRIV) giữ thông tin phụ huynh và thời điểm đồng ý trong `data.retention.legal_hold_days = 730` ngày sau khi tài khoản trẻ bị xóa.

## 22.14. Cấu hình

| Key | Giá trị |
| --- | --- |
| `minr.age.teen_min_years` | 13 |
| `minr.age.self_registration_min_years` | 16 |
| `minr.age.adult_years` | 18 |
| `minr.guardian.max_children` | 5 |
| `minr.guardian.session_minutes` | 15 |
| `minr.playtime.scope` | whole_app |
| `minr.playtime.per_game_minutes` | 60 |
| `minr.playtime.daily_total_minutes` | 180 |
| `minr.playtime.reminder_interval_minutes` | 30 |
| `minr.playtime.heartbeat_seconds` | 60 |
| `minr.playtime.retention_days` | 90 |
| `minr.room.slow_mode_seconds` | 30 |
| `minr.push.quiet_start` | 22:00 |
| `minr.push.quiet_end` | 07:00 |
| `minr.ai.enabled_for_minors` | false (tới X-17) |
| `minr.ai.history_retention_days` | 30 |
| `minr.game.age_rating` | 00+ |

Giới hạn thời gian là mức tối đa theo luật. Admin chỉ được đổi thấp hơn hoặc bằng mức này.

## 22.15. Acceptance criteria và test case

| AC | Given / When / Then |
| --- | --- |
| AC-MINR-01 | Given ngày sinh cho kết quả 12 tuổi, When hoàn tất AUTH-08, Then app chuyển sang AUTH-15; tài khoản chưa dùng được tính năng nào tới khi phụ huynh xác thực OTP và đồng ý |
| AC-MINR-02 | Given phụ huynh khai ngày sinh dưới 18 tuổi, Then bị từ chối `MINR_GUARDIAN_UNDERAGE` |
| AC-MINR-03 | Given số của phụ huynh gắn với tài khoản riêng và 2 con, When đăng nhập bằng số đó, Then thấy AUTH-17 với 3 hồ sơ; chọn hồ sơ con thì token mang `age_band` của con |
| AC-MINR-04 | Given người dùng 15 tuổi đã chơi 59 phút trong ngày, When qua phút thứ 60, Then mọi API trong phạm vi trả `MINR_PLAYTIME_EXCEEDED`, app hiện MINR-03; At 00:00 giờ Việt Nam thì dùng lại được |
| AC-MINR-05 | Given người dùng 17 tuổi dùng hai thiết bị cùng lúc, Then thời gian của hai thiết bị được cộng chung |
| AC-MINR-06 | Given đã chơi 30 phút, Then hiện MINR-02 với đúng câu bắt buộc; lặp lại ở phút 60 nếu giới hạn cho phép |
| AC-MINR-07 | Given người lớn A và trẻ B 14 tuổi không theo dõi lẫn nhau, When A gửi lời mời nhắn tin cho B, Then A nhận thông điệp chung, không tạo lời mời, không lộ tuổi của B |
| AC-MINR-08 | Given trẻ 12 tuổi, When gọi `POST /posts`, Then `403 MINR_AGE_RESTRICTED` |
| AC-MINR-09 | Given bài mang nhãn `adults_only`, When người 16 tuổi mở feed hoặc tìm kiếm, Then không thấy bài đó |
| AC-MINR-10 | Given người lớn tìm nickname của trẻ 14 tuổi, Then không có kết quả |
| AC-MINR-11 | Given `minr.ai.enabled_for_minors = false`, When người 17 tuổi gửi câu hỏi AI, Then bị từ chối với thông điệp chuẩn bị chế độ; không gọi vendor |
| AC-MINR-12 | Given trẻ 15 tuổi có sinh nhật hôm nay, When job 00:05 chạy, Then `age_band = 16_17`, cài đặt bảo vệ giữ nguyên, người dùng nhận thông báo |
| AC-MINR-13 | Given push cho người dưới 18 tuổi phát sinh lúc 23:00, Then không gửi push; thông báo vẫn có trong trung tâm |
| AC-MINR-14 | Given phụ huynh rút đồng ý `terms` cho con, Then tài khoản con bị khóa, app hướng dẫn xóa tài khoản, phụ huynh nhận SMS |

| TC | Kiểm tra |
| --- | --- |
| TC-MINR-001 | Ma trận 22.5 đầy đủ: 3 nhóm tuổi × 13 bề mặt × REST và WebSocket |
| TC-MINR-002 | Clock inject: ranh giới 00:00 giờ Việt Nam khi đang ở 59 phút 30 giây |
| TC-MINR-003 | Heartbeat gửi dồn 10 lần trong 1 phút chỉ cộng tối đa 60 giây |
| TC-MINR-004 | Sinh ngày 29/02: chuyển nhóm đúng vào 01/03 ở năm không nhuận |
| TC-MINR-005 | Token phụ huynh gọi API ngoài `/guardian/*` → 403 |
| TC-MINR-006 | Khu vực phụ huynh không trả nội dung tin nhắn (kiểm tra schema response) |
| TC-MINR-007 | Không có sự kiện T1 nào cho người dưới 16 tuổi ở sink analytics |
| TC-MINR-008 | Hạ tuổi khi sửa ngày sinh tạo ra tình trạng dưới 16 tuổi không có phụ huynh → tài khoản khóa tới khi hoàn tất 22.3 |

## 22.16. Yêu cầu tới chương khác

| Chương | Yêu cầu |
| --- | --- |
| 10_AUTH | AUTH-08 chuyển sang AUTH-15 khi dưới 16 tuổi; đăng nhập bằng số phụ huynh và AUTH-17; bỏ quy tắc từ chối người dưới 18 tuổi; `age_band` theo 22.2 |
| 11_PROF | Mặc định hồ sơ người dưới 18 tuổi ở mức `followers`; quy tắc theo dõi và tìm kiếm ở 22.5 |
| 12_COMM | Đăng bài và ảnh theo nhóm tuổi; cột `audience_restriction`; lọc `adults_only` ở feed và tìm kiếm |
| 13_CHAT | Tin nhắn, nhóm chat, Match Room theo 22.5; slow mode cho 16–17 tuổi |
| 15_PRED | Hiển thị MINR-04; phạm vi `game_screens` khi đổi cấu hình |
| 16_AI | Chế độ trẻ em, đồng ý của phụ huynh, cờ `minr.ai.enabled_for_minors` |
| 17_NOTI | Chặn push 22:00–07:00 cho người dưới 18 tuổi; loại thông báo đổi nhóm tuổi |
| 18_MODR | Lý do báo cáo `suspected_age_misrepresentation`, `child_safety`; mức tối thiểu S1 cho vụ việc có người dưới 18 tuổi; danh sách từ khóa "người lớn"; grooming là S0 |
| 19_ADM | Hỗ trợ đổi phụ huynh, sửa ngày sinh, xem lịch sử đồng ý của phụ huynh; quyền xem dữ liệu trẻ em hạn chế hơn |
| 20_PRIV | Đồng ý của phụ huynh; phụ huynh thực hiện quyền của chủ thể dữ liệu thay con; DPIA có dữ liệu trẻ em |
| 21_ANL | Không ghi T1 cho người dưới 16 tuổi |
| 30_QA | Ma trận và kịch bản của 22.15 vào bộ an toàn |

## 22.17. Ghi đè phụ lục

| Phụ lục | Mục | Bị thay thế | Quy định v3.1 |
| --- | --- | --- | --- |
| P-C | C.1 | Ba phương án tuổi tối thiểu | Mọi lứa tuổi (APR-002); nhóm tuổi ở 22.2 |
| P-C | C.2 | Age band 16_17/18_plus; xác minh Mức 2 | Bốn nhóm ở 22.2; không ảnh giấy tờ; nghi khai sai tuổi theo 22.9 |
| P-C | C.3 | Gói bảo vệ chỉ cho 16–17 tuổi | Ma trận 22.5 cho cả ba nhóm dưới 18 tuổi; dưới 16 tuổi có luồng phụ huynh 22.3 |
| P-C | C.5 | Chính sách tin nhắn chưa có ràng buộc tuổi | Theo 22.5 |
| P-K | K-VN-05 | Cơ chế cho trẻ dưới 16 tuổi chưa thiết kế | Luồng 22.3 và Khu vực phụ huynh 22.4 |
| P-K | K-VN-13 | Câu hỏi Dự đoán có là trò chơi không | Dự đoán là trò chơi G2 (APR-002); nghĩa vụ ở 22.6 và DEC-022 |
| P-J | J.4, J.7 | Xác minh tuổi Mức 2 | Không dùng; 22.9 |
| P-N3 | N.6 | Giờ yên lặng bật sẵn cho 16–17 tuổi | Chặn push 22:00–07:00 cho mọi người dưới 18 tuổi (22.5) |
