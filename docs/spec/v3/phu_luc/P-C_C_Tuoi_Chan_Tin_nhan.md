# P-C · Phụ lục C — Chính sách tuổi toàn app, ma trận chặn, quy tắc nhắn tin

> Phụ lục chi tiết P-C của Hang MU Master Specification v3.1 (kế thừa gói v2.1). Đặc tả chính (chương 00–41) thắng khi có chỗ lệch. Mọi nhãn [CẦN PHÊ DUYỆT] và [ĐỀ XUẤT MẶC ĐỊNH] cũ đã được giải quyết ở chương 02 (APR-001): nội dung không nằm trong bảng "Ghi đè v3.1" dưới đây là ĐÃ CHỐT; phương án nào khác với quyết định ở 02 thì không dùng; giá trị tham số cuối cùng nằm ở 40_Phu_luc_Cau_hinh. Số mục là số riêng của phụ lục này.

## Ghi đè v3.1

| Mục | Bị thay thế | Quy định v3.0 | Chương |
| --- | --- | --- | --- |
| C.1–C.3 | Phương án 13+/16+/18+, gói bảo vệ 16–17 | Mọi lứa tuổi (APR-002); quy tắc ở chương 22 | 10 |
| HM-AUTH-502 | `age_band` chỉ gồm 16_17 và 18_plus | Bốn nhóm tuổi và job chuyển nhóm ở 22.2 | 10 |
| Cài đặt riêng cho 16–17 (mặc định "Chỉ mình tôi", ẩn khỏi tìm kiếm) | Chỉ áp cho 16–17 | Mọi người dưới 18 tuổi: mặc định `followers`, theo dõi và tìm kiếm theo 22.5 (APR-002) | 11 |
| C.3 HM-SEC-501 (dòng bài viết, bình luận, mention) | Định nghĩa tài khoản mới, CAPTCHA khi vượt lặp lại | Như dòng P-B trên; vượt trả 429, không CAPTCHA ở MVP | 12 |
| C.0, C.3 (dòng bài viết, bình luận, ảnh, tìm kiếm) | Cohort `minor_16_17` / `adult_18_plus`; gói bảo vệ chỉ cho 16–17 tuổi; hoặc "chỉ 18+" | Mọi lứa tuổi (APR-002); bốn nhóm tuổi ở 22 §22.2; ma trận 22 §22.5 thực thi ở R39–R44 | 12 |
| C.2.2 | Predicate hiển thị không có điều kiện tuổi | Predicate R16 gồm điều kiện `adults_only` của R42 (22 §22.7) | 12 |
| C.3 HM-SEC-501, B `sec.new_account.days` | "Tài khoản mới" = tuổi < `sec.new_account.days` hoặc chưa xác thực | Tuổi < `modr.premod.new_account_hours = 72` giờ; mọi tài khoản đã xác thực OTP | 13 |
| C.1.4 (HM-PRIV-501…508), C.1.5, C.4 AC-PROF-51 | Bảo vệ người 16–17 trong DM, nhóm, phòng, push | Thay bằng chương 22 (APR-002): ma trận 22 §22.5 cho cả ba nhóm `under_13`, `13_15`, `16_17`; ở chương này là QT-14 (DM, nhóm), QT-15 (phòng), push theo 13.8 và 17_NOTI | 13 |
| C.3 HM-CHAT-501 | Mặc định minor `following`; "PO bác được" | Người từ 18 tuổi: `chat.dm.default_allow_from = everyone`. Người dưới 18 tuổi: mặc định `mutual`, chỉ chọn `mutual` hoặc `nobody` (QT-14, 22 §22.5) | 13 |
| C.5 | Chính sách tin nhắn chưa có ràng buộc tuổi | QT-14 theo 22 §22.5; không có lời mời nhắn tin liên quan tới người dưới 18 tuổi; không lộ tuổi (HM-CHAT-522) | 13 |
| C.3 HM-CHAT-504 | Chỉ lời mời từ người không theo dõi mới vào Lời mời | Mọi lời mời nhóm cần chấp nhận, hiện ở CHAT-07; người mời phải thỏa `dm_allow_from` (QT-05) | 13 |
| C.3 HM-CHAT-505 | Áp cho DM | Áp DM và nhóm; Match Room cấm mọi link | 13 |
| C.2.2 dòng Match Room | "A: tin của B ẩn hẳn" | Thu gọn với A (DEC-019) | 13 |
| C.2.2 dòng Nhóm chung | B "không mention, trích dẫn, react tin A" | Chat MVP không có mention, trích dẫn, reaction; hai bên không mời nhau vào nhóm | 13 |
| Ma trận chặn dòng Leaderboard | "Cả hai vẫn hiện; không mở được hồ sơ" | Thêm: che tên thành "Người dùng đã chặn" với người xem có quan hệ chặn (DEC-019) | 15 |
| §C.1.4 HM-PRIV-507 | Push cho người 16–17: ẩn nội dung, giờ yên lặng bật sẵn | Payload push vốn không có nội dung (HM-NOTI-204); người dưới 18 tuổi không nhận push trong 22:00–07:00 (HM-NOTI-211) | 17 |
| §C.2.2 dòng "Thông báo" | "thông báo cũ ẩn khi tải" | Ẩn bằng consumer `block.changed` (`hidden_at`), lọc lại khi đọc, hủy push đang chờ (HM-NOTI-213) | 17 |
| C.0 | minor = `minor_16_17`, người lớn = `adult_18_plus` | Mọi lứa tuổi (APR-002); bốn nhóm tuổi theo 22.2; phần kiểm duyệt theo tuổi ở 18.3.4 và 18.3.15, hạn chế theo nhóm tuổi ở 22.5 | 18 |
| C.2.1 HM-MODR-501 | [CẦN PHÊ DUYỆT] phương án khuyến nghị | Đã chốt (DEC-019); `user_blocks` có cột `removed_at` lưu lịch sử bỏ chặn | 18 |
| C.2.1 | Mute người dùng toàn app nếu CR-013 được duyệt | Ngoài MVP | 18 |
| C.2.2 dòng Hồ sơ | S: người khác thấy "Tài khoản không khả dụng" | Suspend có hạn: hồ sơ và bài cũ vẫn hiện, ẩn khỏi tìm kiếm, mention; ban: hồ sơ 404, nội dung `hidden` (18.3.3) | 18 |
| C.2.2 dòng Match Room | "A: tin của B ẩn hẳn" | Tin của B thu gọn với A (`collapsed`) (DEC-019) | 18 |
| C.2.2 dòng Leaderboard | Cả hai vẫn hiện, không mở hồ sơ | Che tên "Người dùng đã chặn", avatar mặc định, hai chiều (DEC-019, 15_PRED) | 18 |
| C.2.2 dòng RDM | Áp chặn trong pool, roulette | [V2], không thiết kế | 18 |
| C.2.3 | `modr.block.reblock_cooldown_hours`, `modr.block.max_per_user` không nhãn chốt | `= 48` giờ, `= 2000` | 18 |
| C.4 AC-PROF-51 | Kiểm minor × người lớn | Kiểm theo ma trận 22.5 (TC-MINR-001); ma trận chặn 18.3.3 áp như nhau cho mọi nhóm tuổi (APR-002) | 18 |
| C.2, C.3 phần vận hành admin | Age band 16_17/18_plus; gói bảo vệ chỉ cho 16–17 tuổi | Bốn nhóm tuổi (22 §22.2); hỗ trợ phụ huynh R6–R8; khối gộp thời gian chơi P1–P3 | 19 |
| C.1 | Ba phương án tuổi tối thiểu | Mọi lứa tuổi (APR-002); nhóm tuổi ở 22.2 | 22 |
| C.2 | Age band 16_17/18_plus; xác minh Mức 2 | Bốn nhóm ở 22.2; không ảnh giấy tờ; nghi khai sai tuổi theo 22.9 | 22 |
| C.3 | Gói bảo vệ chỉ cho 16–17 tuổi | Ma trận 22.5 cho cả ba nhóm dưới 18 tuổi; dưới 16 tuổi có luồng phụ huynh 22.3 | 22 |
| C.5 | Chính sách tin nhắn chưa có ràng buộc tuổi | Theo 22.5 | 22 |

---


Phụ lục này biến ba khoảng trống an toàn toàn app của v2.0 thành quy tắc server-side kiểm thử được: tuổi tối thiểu và bảo vệ người dưới 18 (§5.2 chỉ thu ngày sinh "chỉ khi cần age gate"; luật tuổi chỉ có ở §11), ma trận chặn/ẩn/hạn chế (§6.4 #17 "theo rule đã định" nhưng không có rule) và chính sách tin nhắn riêng.

#### C.0. Quy ước

- Không mục nào là ĐÃ CHỐT; dòng không ghi nhãn mang nhãn của tiêu đề chứa nó.
- ID dải 5xx (HM-<MOD>-5NN, AC-<MOD>-5N) để không trùng phụ lục khác; Register cấp lại khi hợp nhất (A.1).
- minor = `age_band=minor_16_17`, người lớn = `adult_18_plus`; mọi kiểm tra tuổi, quan hệ, quyền chạy ở server (Prompt 06).

#### C.1. Chính sách tuổi toàn app

##### C.1.1. Tuổi tối thiểu — DEC-018 [ĐÃ CHỐT theo 02, BLOCKER]

| Phương án | Nội dung | Trade-off |
|---|---|---|
| A. 13+ | 13–15 do cha mẹ/người giám hộ đăng ký, giám sát (K-VN-05) | Rộng nhất; phải dựng luồng người giám hộ (chưa có trong spec); rủi ro trẻ em cao nhất |
| B. 16+ (khuyến nghị) | Từ chối dưới 16; 16–17 là minor với gói C.1.4 | Không cần luồng người giám hộ; khớp ngưỡng 16 của K-VN-05 và §11.2; phải duy trì hai chế độ |
| C. 18+ | Chỉ người lớn | Đơn giản nhất, khớp "Cân nhắc MVP 18+" (§11.2); mất fan 16–17 (chưa có số liệu quy mô) |

Chọn B khi luật sư xác nhận LQ-10 (được từ chối người dưới 16 thay vì cho cha mẹ đăng ký); chưa xác nhận trước closed beta thì chạy C; A chỉ qua CR.

##### C.1.2. Ngày sinh và age band [ĐÃ CHỐT; khớp HM-LEGAL-003, AUTH-08]

| ID | Quy tắc |
|---|---|
| HM-AUTH-501 [SỬA LỖI TÀI LIỆU] | Thay "ngày sinh chỉ khi cần age gate" (§5.2): ngày sinh bắt buộc ở AUTH-08, trước mọi bước thu dữ liệu hồ sơ, kể cả Apple/Google sign-in. Neutral age screen: không giá trị mặc định, không nêu ngưỡng tuổi |
| HM-AUTH-502 | Server tính `age_band` theo `auth.min_age_years`, `auth.adult_age_years`, múi giờ Asia/Ho_Chi_Minh; sinh 29/02 tính sinh nhật 01/03 năm không nhuận (cách hạn chế hơn). Tròn 18: job chuyển band, không tự nới cài đặt, chỉ mở khóa lựa chọn và báo user |
| HM-AUTH-503 | Dưới tuổi tối thiểu: không tạo user, không lưu ngày sinh đã nhập; thông điệp trung tính "Hiện bạn chưa thể tạo tài khoản Hang MU"; cờ cục bộ chặn nhập lại trong `auth.age_gate.retry_lock_hours` |
| HM-AUTH-504 | Ngày sinh không hiển thị, không trả cho người khác; mã hóa cấp trường; admin theo J.7 (Support chỉ thấy `age_band`) |
| HM-AUTH-505 | User không tự sửa ngày sinh. Sửa trẻ hơn: hiệu lực ngay. Sửa lớn hơn: tối đa `auth.dob.age_up_corrections_max` lần, qua Mức 2 |

##### C.1.3. Age assurance [ĐÃ CHỐT; phương thức Mức 2 theo DEC-047]

| Mức | Áp dụng | Phương thức |
|---|---|---|
| 1 | Đăng ký (MVP) | Tự khai qua neutral age screen, chống nhập lại; tín hiệu xem xét: report `underage_user`, tự nhận tuổi trong bio/nội dung, moderator gắn cờ |
| 2 | Sửa tăng tuổi; nghi dưới tuổi; RDM Date mode (V2, K-PF-14) | Phương thức DEC-047 duyệt (ví dụ định danh điện tử nếu pháp lý, kỹ thuật cho phép); không yêu cầu ảnh giấy tờ tùy thân (K-VN-17) |

HM-AUTH-506: tài khoản nghi dưới tuổi nhận `age_review_lock` (J.4): chỉ đọc, ẩn khỏi tìm kiếm; hoàn tất Mức 2 trong `auth.age_review.deadline_days` hoặc kháng nghị; quá hạn thì xóa không qua ân hạn, chỉ giữ bộ pháp lý tối thiểu (HM-LEGAL-006) — cần luật sư xác nhận.

##### C.1.4. Gói bảo vệ minor — DEC-018 [ĐÃ CHỐT theo 02; chỉ khi DEC-018 cho phép 16–17]

Bảng là phương án khuyến nghị; phương án khác: tách hẳn (người lớn không DM, mention, tìm thấy minor) hoặc như người lớn (không khuyến nghị).

| ID | Bề mặt | Quy tắc cho minor |
|---|---|---|
| HM-PRIV-501 | DM từ người lớn | Chỉ khi minor đang theo dõi người đó; tin đầu luôn vào Lời mời (CHAT-07) kèm cảnh báo an toàn; minor chỉ đổi được sang chặt hơn |
| HM-PRIV-502 | Mời vào nhóm | Từ người lớn chỉ hợp lệ khi minor theo dõi người mời; luôn cần minor chấp nhận |
| HM-PRIV-503 | Riêng tư (DEC-005) | Bio, fan since, sở thích, thống kê dự đoán mặc định "Chỉ mình tôi"; followers/following luôn ẩn với người lớn |
| HM-PRIV-504 | Tìm kiếm | Không hiện trong tìm người của người lớn, trừ người minor theo dõi; bài công khai vẫn tìm được |
| HM-PRIV-505 | Mention | Chỉ người minor theo dõi tạo được mention có liên kết, thông báo; còn lại là chữ thường |
| HM-PRIV-506 | Match Room, nhóm | Tham gia bình thường; thẻ hồ sơ chỉ nickname, avatar, không nút "Nhắn tin" với người lớn; report liên quan minor được ưu tiên (J.1) |
| HM-PRIV-507 | Push | Ẩn nội dung tin (thay mặc định HM-NAV-011); giờ yên lặng bật sẵn `noti.quiet_hours.minor_default_window`; đổi được |
| HM-PRIV-508 | RDM | Theo §11.4, §25.2, không ngoại lệ |

Minor 16–17 tự đồng ý analytics, AI được không: cần luật sư xác nhận (LQ-10, LQ-11).

##### C.1.5. Xếp hạng tuổi trên store

Tuổi tối thiểu tài khoản tách khỏi xếp hạng store (DEC-004) nhưng không được thấp hơn: build chứa Date mode buộc 18+ (K-PF-02), trái phương án B — giữ Date mode ngoài build (HM-LEGAL-013) tới khi có quyết định.

#### C.2. Ma trận chặn, ẩn, hạn chế

##### C.2.1. Nguyên tắc

- HM-MODR-501 [ĐÃ CHỐT theo 02 — DEC-019, phương án khuyến nghị]: block lưu một chiều ở `user_blocks` (tách khỏi follows theo G.4), hiệu lực hai chiều; thực thi ở REST, WebSocket (§7.5 #25), search (lọc lúc truy vấn), notification worker (kiểm lại lúc gửi), cache; không áp cho tài khoản nhân sự (ADM-01).
- HM-MODR-502 [ĐÃ CHỐT]: không báo cho B; mọi truy cập của B tới A trả như đối tượng không tồn tại (cùng 404, error code, schema); gửi tin bị từ chối dùng chung thông điệp với DM policy để B không phân biệt bị chặn hay bị cài đặt từ chối.
- HM-MODR-503: hiệu lực từ request đầu tiên sau commit (như M.13.1).
- Mute người dùng toàn app không có trong v2.0 (§7.1 chỉ mute cuộc trò chuyện; "mute" ở §7.2, §7.3 là công cụ nhóm/moderator) → CR-013; nếu duyệt: bài của B rời feed của A, bình luận của B thu gọn, không thông báo do B gây ra; một chiều, im lặng. MVP chỉ có mute cuộc trò chuyện (tắt push, vẫn nhận tin).
- Restrict, suspend luôn được báo (MODR-02, MODR-04); không shadow ban.

##### C.2.2. Ma trận theo bề mặt (HM-MODR-504; thay M.13.1 khi duyệt)

| Bề mặt | A chặn B (hai chiều, trừ phần ghi "A:"/"B:") | Moderator: restrict (R) / suspend (S) B |
|---|---|---|
| Hồ sơ | A: "Bạn đã chặn {B}" + Bỏ chặn, không thấy bài. B: 404 như không tồn tại | R: bình thường. S: người khác thấy "Tài khoản không khả dụng"; B thấy MODR-04 |
| Feed | Không thấy bài của nhau | Bài cũ còn; R: không đăng mới; ban: ẩn (J.4) |
| Bình luận trên bài của A | Bình luận cũ của B ẩn với A, người khác vẫn thấy; B không thấy bài A, comment/reply → 404 | Cũ còn; không gửi mới |
| Bình luận ở bài người thứ ba | Ẩn bình luận của nhau; nếu có reply của người khác thì hiện "Bình luận không khả dụng" để giữ luồng | Như trên |
| Mention | Không gợi ý, không mention nhau; gõ tay thành chữ thường, không thông báo | Không gửi |
| Reaction | Không react nội dung của nhau; số đếm giữ; danh sách người react ẩn bên kia | R: vẫn react |
| DM 1:1 | Không tạo mới; lịch sử giữ. A: composer "Bạn đã chặn {B}". B: "Không thể gửi tin nhắn cho người này" | R: không gửi; S: không truy cập |
| Nhóm chung | Ở lại; không mời nhau. A: tin của B thu gọn, banner một lần "Nhóm có người bạn đã chặn", không thông báo từ B. B: thấy tin của A, không mention, trích dẫn, react tin A | R: chỉ đọc |
| Match Room | A: tin của B ẩn hẳn (phòng đông). B: không mention, trích dẫn A | R: chỉ đọc; room_mute (J.4) |
| Tìm kiếm | Không thấy nhau (người, bài) | S: không xuất hiện |
| Thông báo | Không có thông báo do bên kia gây ra; thông báo cũ ẩn khi tải | S: B chỉ nhận Safety, Security |
| Leaderboard | Cả hai vẫn hiện (giữ thứ hạng); không mở được hồ sơ bên kia | Theo AC-PRED-06 |
| Followers, following | Follow hai chiều bị xóa, không follow lại; ẩn nhau trong danh sách người thứ ba | S: ẩn khỏi danh sách người khác |
| RDM (V2) | Không gặp nhau ở pool, roulette; match, hội thoại RDM đóng (§11.5 #58) | Rút khỏi pool khi action còn hiệu lực |

##### C.2.3. Nội dung cũ, bỏ chặn, giới hạn [ĐÃ CHỐT]

- Block không xóa gì; lịch sử DM giữ để A vẫn báo cáo được (từ hội thoại hoặc PRIV-02).
- Bỏ chặn: hiển thị khôi phục từ request kế tiếp; không khôi phục follow, match RDM; không báo B.
- Chặn lại sau khi bỏ chặn phải chờ `modr.block.reblock_cooldown_hours` (chặn chiêu "bỏ chặn, nhắn, chặn lại" để B không trả lời được); danh sách chặn tối đa `modr.block.max_per_user`.
- Block không tự remove khỏi nhóm; owner/admin dùng "remove member" (§7.2).
- HM-MODR-505 (chi tiết hóa D.1): restrict mang `scopes[]` ⊂ {post, comment, message, room_message, group_invite, profile_edit, reaction}; preset `all_ugc` = mọi scope trừ reaction (Like ít rủi ro); vẫn đọc, dự đoán, hỏi AI, báo cáo, kháng nghị, xóa tài khoản.

#### C.3. Chính sách tin nhắn riêng [ĐÃ CHỐT; phần người lớn–minor theo DEC-018]

Lời mời tin nhắn và đồng ý vào nhóm là cơ chế thực thi "policy" mà §6.4 #17 và §7.2 ("invite rules") nhắc tới, không phải tính năng nội dung mới; PO bác được bằng cách đặt mặc định `following` cho mọi người.

| ID | Quy tắc |
|---|---|
| HM-CHAT-501 | "Ai có thể nhắn cho bạn" (`privacy_json.dm_allow_from`, PRIV-01): `everyone` (người lạ vào Lời mời), `following` (người bạn theo dõi), `mutual` (theo dõi lẫn nhau), `nobody` (chỉ hội thoại đã có). Không có giá trị "người theo dõi tôi" vì ai cũng tự follow được. Mặc định: người lớn `everyone`, minor `following` |
| HM-CHAT-502 | Tin đầu tiên: block bất kỳ chiều → từ chối; thỏa giá trị của người nhận → hộp chính; `everyone` mà người nhận không theo dõi người gửi → Lời mời; còn lại → từ chối bằng thông điệp chung (HM-MODR-502). Hội thoại đã chấp nhận vẫn tiếp tục khi đổi cài đặt |
| HM-CHAT-503 | Lời mời (CHAT-07): tối đa `chat.dm.request.max_messages_before_accept` tin trước khi được chấp nhận; link hiện dạng chữ; người nhận: Chấp nhận, Xóa, Chặn, Báo cáo; người gửi không biết bị xóa, không gửi lại tới cùng người trong `chat.dm.request.resend_cooldown_days`; hết hạn sau `chat.dm.request.expiry_days` |
| HM-CHAT-504 | Mời vào nhóm luôn cần người được mời chấp nhận; từ người họ không theo dõi thì vào Lời mời; hiện tên nhóm, người mời, số thành viên, quy tắc; hết hạn sau `chat.group.invite_expiry_days`; không có link mời (CR-014) |
| HM-CHAT-505 | Chỉ tự nhận link http/https, mở qua màn "Bạn sắp rời Hang MU tới {domain}"; không preview (DEC-050); domain bị chặn (lừa đảo, cá cược, xem lậu — J.6) bị từ chối khi gửi; tài khoản mới không gửi link trong DM (`chat.dm.links.new_account_allowed=false`) |

HM-SEC-501 — giới hạn chống spam [ĐÃ CHỐT; giá trị khởi điểm, chỉnh theo số đo beta]: "tài khoản mới" = tuổi tài khoản < `sec.new_account.days` hoặc chưa xác thực (HM-LEGAL-002). Mức "thường" đặt cao hơn nhiều mức dùng bình thường dự kiến (chưa có số đo).

| Hành động | Mới | Thường | Key (`.new_account` / `.default`) |
|---|---|---|---|
| Lời mời DM mới/ngày | 5 | 30 | `chat.dm.request.max_new_per_day` |
| Tin nhắn/phút | 10 | 30 | `chat.message.rate_per_minute` |
| Lời mời nhóm/ngày | 5 | 30 | `chat.group.invites_per_day` |
| Bài viết/ngày | 10 | 50 | `comm.post.max_per_day` |
| Bình luận/giờ | 30 | 120 | `comm.comment.max_per_hour` |
| Mention mỗi bài/bình luận | 3 | 10 | `comm.mention.max_per_item` |

Vượt ngưỡng: 429 kèm `retry_after` và lời giải thích (§7.5 #24); vượt lặp lại → CAPTCHA/risk challenge (§5.3), không tự restrict.

#### C.4. Acceptance criteria [ĐÃ CHỐT]

| ID | Given / When | Then |
|---|---|---|
| AC-AUTH-51 | Ngày sinh dưới `auth.min_age_years` / gửi AUTH-08 | DB không có user hay ngày sinh; nhập lại trên thiết bị bị chặn tới hết `auth.age_gate.retry_lock_hours` |
| AC-AUTH-52 | Client gửi `age_band` hoặc ngày sinh qua PATCH /me | 422; `age_band` chỉ suy từ ngày sinh lưu ở server |
| AC-PROF-51 | Minor mới / người lớn xem hồ sơ, tìm, mention, DM, mời nhóm | Đúng HM-PRIV-501…505 trên REST, WS, search |
| AC-CHAT-51 | 4 giá trị `dm_allow_from` × quan hệ (theo dõi, lẫn nhau, không, chặn mỗi chiều) / gửi tin đầu | Đúng HM-CHAT-502; mọi từ chối cùng status, code, thông điệp |
| AC-MODR-51 | A chặn B / B gọi hồ sơ, bài của A, tạo hội thoại | Response giống hệt với ID không tồn tại |
| AC-MODR-52 | A vừa bỏ chặn B / chặn lại trước `modr.block.reblock_cooldown_hours` | Từ chối kèm thời điểm được chặn lại; sau mốc thì thành công |
| AC-MODR-53 | B bị restrict scope `message` / gửi qua REST và WS | Cả hai bị từ chối; B vẫn đọc, báo cáo, kháng nghị |

#### C.5. Giả định và Change Request

- ASM-017 (chờ duyệt, PO): MVP có follow (§6.2) và tìm người (§3); nếu sai, bỏ dòng tương ứng ở C.1.4, C.2.2.
- ASM-018 (chờ duyệt, Architect): `dm_allow_from` lưu trong `field_visibility`/cài đặt hồ sơ (G.2 thay `privacy_json`); nếu cần lọc nhanh thì tách thành cột.
- Change Request (chưa duyệt), không thuộc scope: CR-013 ẩn (mute) người dùng toàn app; CR-014 link mời vào nhóm; CR-017 chủ bài giới hạn ai được bình luận (hữu ích cho minor).
