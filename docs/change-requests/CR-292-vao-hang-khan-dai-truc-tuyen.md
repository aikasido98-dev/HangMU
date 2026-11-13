# CR-292 — "Vào Hang": khán đài trực tuyến của từng trận

| Trường | Nội dung |
| --- | --- |
| CR-ID | CR-292 |
| Người/agent đề xuất | PO đề xuất ý tưởng; agent claude-code (phiên 1d7cbf58) nghiên cứu và soạn |
| Ngày | 13/11/2026 (bản 2, sau phản biện ba góc nhìn) |
| Loại | thêm tính năng |
| Mô tả và lý do | PO yêu cầu (nguyên văn): "bạn có thể tham khảo thêm hot trend hiện nay đang là mạng xã hội hay là game "Đi chùa online" ấy, tôi cũng cần làm ý tưởng tương tự như thế nhưng đây là về HANG MU chuyên cho fan MU vào và bàn tán về chuyện thể thao". Tóm tắt nghiên cứu và nguồn ở `docs/research/2026-11-12-di-chua-online.md`. Giữ cơ chế tạo sức hút của trend (vào bằng một chạm, nghi thức một chạm có đếm, thấy đám đông mà không bị ép nói, khoảnh khắc chung theo giờ), bỏ phần gây tranh cãi (tôn giáo, công đức, tiền), và đặt vào nhịp trận đấu để fan có chuyện mà bàn. 01 §1.1 đã định vị Hang MU "giống một khán đài trực tuyến" |
| HM / § bị ảnh hưởng | Mới: chương STAND (đề xuất `23_STAND_Vao_Hang`), mã module `STAND` (00 §0.7, §0.8, P-A1 §A.1). Sửa: 02 DEC-013 (thêm vào danh sách MVP), §2.6 (thêm X-18), DEC-051 (thêm liên kết mời vào Hang); 01 §1.5 dòng 40, §1.6.4 (H1, H2; ngoại lệ optimistic UI), §1.6.7; P-A1 §A.5 dòng 41 (ranh giới với Watch Party, Match Day Club); 03 §3.1 (module), §3.2.3 (lớp `cheer`), §3.7 (flag, kill switch); 12 (SRCH-02 nhận `q` từ STAND-01); 13 §13.5 (dải Hang ở ROOM-01); 14 §14.5 (lối vào ở MATCH-01); 19 (ADM-17 chế độ trầm, quyền, nhóm cấu hình); 20 §20.3.2, §20.3.4, §20.3.5, §20.3.3 (thông báo quyền riêng tư, lưu giữ, xuất, xóa) và DPIA; 21 (sự kiện, chỉ số); 22 §22.5 (dòng ma trận) và tùy X-18 thì §22.6, §22.13; 31 §31.6 (slice 17b); 40; 41 §41.1 (thuật ngữ); P-E (route `/match/{fixture_id}/stand`), P-F, P-G |
| Tác động | **UX:** màn STAND-01, dải Hang trong ROOM-01, lối vào ở MATCH-01, Home H1/H2; không thêm tab (DEC-016). **Tiền:** không có. **Pháp lý:** X-18 (có phải trò chơi điện tử, G1 hay G2); X-11 thêm tên "Vào Hang"; DPIA (X-06); thông báo quyền riêng tư ba bản. **An toàn:** không bề mặt chữ mới; chế độ trầm theo trận và kill switch. **Kiến trúc:** module `stand`, REST + polling, DB là nguồn sự thật, Redis chỉ cache. **Chi phí:** nhỏ. **Lịch:** khoảng 2–3 tuần cho slice 17b |
| Phương án và khuyến nghị | **A. Bản sao "đi chùa online"** (chùa, công đức, mõ, xin xăm): loại. Rủi ro xúc phạm tôn giáo, mê tín, gần cá cược; công đức là điểm (DEC-055, DEC-056 đều V1+). **B. Chỉ đổi cách diễn đạt** trên Match Room, bài viết, Dự đoán: không cần thêm phạm vi nhưng không có nghi thức một chạm và khoảnh khắc chung. **C. "Vào Hang"** (khuyến nghị): khán đài một chạm do hệ thống tạo cho trận chính thức, ba động tác cổ vũ, hai khoảnh khắc theo trạng thái trận, lối thẳng vào thảo luận. Phản biện: phiên bản 1 không giữ được cách lan truyền của trend (cần đăng nhập, không chia sẻ); bản 2 thêm liên kết mời, trạng thái hẹn giữa các trận, dải Hang trong Match Room và tìm "fan nói gì về trận này" |
| Trạng thái | Đang xem xét |
| Người duyệt, APR | PO duyệt hướng ý tưởng (APR-004, 13/11/2026). Chờ bốn điều kiện ở mục 0 |
| Phiên bản nhận thay đổi | Spec v4.0 (đổi phạm vi là MAJOR, P-A1 §A.7.5) |

## 0. Điều kiện trước khi làm (Definition of Ready của slice 17b)

1. **PO quyết định phạm vi:** Hang giao một phần với Watch Party và Match Day Club, cả hai là [V2] (01 §1.5 dòng 40, P-A1 §A.5 dòng 41). PO cần APR mới sửa DEC-013, 01 §1.5 và P-A1 §A.5: "khán đài một chạm do hệ thống tạo theo trận chính thức thuộc MVP sau `feature.stand.enabled`; chat, voice, poll, challenge, recap do người dùng tổ chức vẫn [V2]". Nếu PO không đồng ý, phương án lui: bỏ số tổng trực tiếp, Nhiệt và khoảnh khắc đồng thời, chỉ công bố số tổng trên thẻ tổng kết sau khi Hang đóng.
2. **Ý kiến bằng văn bản** của Safety Lead và luật sư cho mục 11, 12, 13 và X-18 (P-A1 §A.7.6). Agent không quyết các mục này (APR-003 loại trừ kết luận pháp lý).
3. **Đánh giá kỹ thuật** của Tech Lead (31 §31.8).
4. **PR của PO** đưa CR vào spec (chương STAND và các chương ở dòng "HM / § bị ảnh hưởng") cùng PR với APR (31 §31.8); Register cấp ID thật (P-A1 §A.1). Code, test, commit chỉ dùng ID thật.

## 1. Ý tưởng và vòng lặp

"Hang" trong tên app là cái hang của fan. Fan Việt nói "vào hang" khi đội thua, "đi bão" khi đội thắng. Mỗi trận chính thức (14 §14.3.1; giao hữu không có, như HM-ROOM-202) có một Hang. Hang là thực thể có máy trạng thái riêng, khóa theo (`fixture_id`, `play_attempt`):

1. **Hẹn (gathering):** khi Hang trước đóng, Hang của trận chính thức kế tiếp nhận "Vào Hang" như lời hẹn: "N fan đã hẹn vào Hang", nút "Viết lời nhắn trước trận", "Xem fan nói gì về trận này".
2. **Mở:** từ `kickoff_at − stand.open_before_kickoff_hours` có cổ vũ một chạm (Gõ trống, Vỗ tay, Giương khăn) và Nhiệt khán đài. Số "N fan đang ở Hang" là số tài khoản khác nhau đã mở Hang hoặc cổ vũ trong cửa sổ gần nhất (đếm gộp, không có danh sách). Không mở khi `time_tbd`.
3. **Bóng lăn:** đếm ngược trong [`kickoff_at − stand.moment.kickoff_lead_seconds`, `kickoff_at + stand.moment.kickoff_seconds`): mỗi tài khoản Giương khăn một lần, cả Hang thấy "N fan giương khăn lúc bóng lăn". Chỉ khi `kickoff_confirmed` và trạng thái không phải `delayed`, `time_tbd`, `postponed`; dời giờ thì cửa sổ tính lại.
4. **Hết trận:** mở khi trạng thái hiển thị vào `finished`, `finished_aet`, `finished_pen` (không gồm `awarded`). Kết quả tính một lần lúc mở theo tỷ số hiển thị của nguồn đang dùng: thắng hay thua theo đội thắng chung cuộc, gồm hiệp phụ và luân lưu; hòa chỉ khi `finished` và hòa sau 90 phút. Kết quả khóa vào `stands.fulltime_outcome`, không đổi khi Match Center sửa sau đó. Thắng: "Đi bão"; hòa: "Giữ lửa"; thua: "Ở lại Hang"; mỗi tài khoản một lần. Không có kết quả (`awarded`, `abandoned`, `score_issue`, `result_status = disputed`) hoặc đang chế độ trầm: một chạm trung tính "Cảm ơn đội bóng". STAND-01 có cùng đầu trận như ROOM-01 (tỷ số, chip trạng thái, "Cập nhật lúc", "Tỷ số có thể trễ", "Chờ xác nhận kết quả", dòng ghi nguồn).
5. **Đóng:** tại `final_status_at + stand.close_after_fulltime_hours` (mặc định 12 giờ để fan xem trận 02:00–03:00 thức dậy vẫn kịp vào); hoãn hoặc hủy đã xác nhận thì đóng ngay; `abandoned` đóng sau cùng cửa sổ; an toàn tại `kickoff_at + stand.max_open_hours_after_kickoff`. `play_attempt` tăng thì Hang cũ đóng với `close_reason = postponed` hoặc `replayed`, thẻ tổng kết của nó bị ẩn.
6. **Bàn tán** (mục tiêu của PO), trên các bề mặt đã kiểm duyệt:
   - "Xem fan nói gì về trận này" mở SRCH-02 với `q` là tên ngắn của đối thủ: người dùng tự tìm, kết quả theo thời gian (12 R35), không phải chủ đề nên không chạm K-VN-09;
   - "Viết lời nhắn trước trận", "Viết cảm nghĩ sau trận" mở COMM-02 với dòng đầu gợi ý sửa được (bảng chuỗi); bài vào feed như mọi bài. Nút sau trận chỉ hiện khi Match Room của trận đang mở và có moderator trực, hoặc trong ca ngày `modr.coverage.day_shift`;
   - **dải Hang trong ROOM-01** khi phòng `active` và Hang mở: ba nút cổ vũ, Nhiệt, số fan đang ở Hang. Fan cổ vũ ngay trong cuộc trò chuyện; người dưới 16 tuổi chỉ đọc phòng nhưng vẫn cổ vũ được;
   - lối vào Dự đoán khi `feature.pred.enabled`; sau khóa, phân bố dự đoán cộng đồng (DEC-033) là chuyện để bàn.
7. **Rủ bạn vào Hang:** nút chia sẻ của hệ điều hành với liên kết `/match/{fixture_id}/stand` và câu mời `stand.share.invite` ("Tối nay {HH:mm} vào Hang cổ vũ trận {đội} – {đối thủ} cùng mình"), không có số liệu, không ảnh. Người chưa có app vào trang tải app như DEC-051 (cần sửa câu chữ DEC-051), không có Hang trên web.
8. **Tổng kết:** sau khi đóng chỉ còn số tổng cộng đồng. Không API hay giao diện nào gộp dữ liệu theo người qua nhiều trận (số trận đã vào, chuỗi, tổng lượt); khi Hang đóng, phần `me` của response là `null`.

**Phân biệt với Watch Party, Match Day Club [V2]:** Hang không có chat, voice, poll, challenge; không do người dùng hay Fan Squad tổ chức; không có recap do người dùng soạn. Đây là khán đài một chạm do hệ thống tạo. Dòng thuật ngữ đề xuất cho 41 §41.1: "Hang của trận | Khán đài một chạm do hệ thống tạo cho trận chính thức: hẹn, vào Hang, 3 động tác đếm chung, 2 khoảnh khắc theo trạng thái trận | Match Room, Watch Party [V2], Match Day Club [V2]".

**Không làm:** hình ảnh, từ ngữ tôn giáo, tâm linh; tiền, quyên góp, lễ vật, quà; điểm, cấp độ, huy hiệu, chuỗi, xếp hạng, thứ tự vào; danh sách hay hình đại diện người đang ở Hang (presence là [V1], HM-CHAT-209); chat riêng; poll; khoảnh khắc theo bàn thắng (V1, CR-241); thông báo đẩy mới; AI chúc phúc; dấu hiệu CLB, sân, cầu thủ; thẻ chia sẻ có số liệu.

## 2. Yêu cầu dự kiến

ID tạm `HM-STAND-NEW-n` (P-A1 §A.1); AC, TC tạm dùng cùng kiểu, Register thay bằng ID thật khi duyệt.

| ID tạm | Yêu cầu | Nguồn |
| --- | --- | --- |
| HM-STAND-NEW-1 | Bảng `stands` (`fixture_id`, `play_attempt`, `state` IN ('gathering','open','closed'), `opens_at`, `closes_at`, `kickoff_window_start`, `fulltime_open_at`, `fulltime_outcome`, `calm`, `close_reason`, `version`) với chuyển trạng thái ở mục 1 bước 1–5; chỉ trận chính thức; mốc thời gian chỉ từ Match Center (`kickoff_at`, `kickoff_confirmed`, `final_status_at`, `play_attempt`) | 13 §13.4.5, 14 §14.3.1, §14.7 |
| HM-STAND-NEW-2 | `PUT …/visit` idempotent tự nhiên; Hang chỉ hiện số tổng (`seated`, `gathered`, `active_now`), không bao giờ danh sách, hình đại diện hay thứ tự | HM-CHAT-209 |
| HM-STAND-NEW-3 | `POST …/cheers` theo lô (`gesture`, `count` 1…`stand.cheer.max_batch`), header Idempotency-Key (P-F F.4): cùng key cùng nội dung trả lại kết quả cũ kèm `Idempotent-Replayed`, khác nội dung trả `IDEMPOTENCY_KEY_REUSED`; lớp rate limit `cheer` tính mỗi request (`ratelimit.cheer.per_minute`) | 03 §3.2.2–3.2.3 |
| HM-STAND-NEW-4 | DB là nguồn sự thật cho số theo người và số tổng (tổng hợp `stand_cheers`, `stand_visits`); Redis chỉ cache snapshot `stand.poll_seconds` giây, mất cache thì tính lại; `active_now` đếm gộp ở Redis (HyperLogLog), mất thì trả `null` | P-N1 §N.2 |
| HM-STAND-NEW-5 | Nhiệt = C × 100 ÷ max(A, `stand.heat.min_active`), C là số tài khoản có lô được nhận trong `stand.heat.window_seconds`, A là số tài khoản đã mở Hang hoặc cổ vũ trong cùng cửa sổ; `heat_level` = số ngưỡng của `stand.heat.thresholds` (phần trăm) mà Nhiệt đạt; `null` khi trầm | — |
| HM-STAND-NEW-6 | Khoảnh khắc bóng lăn theo mục 1 bước 3, một lần mỗi tài khoản (`POST …/moments {moment: kickoff}`), theo giờ server (Clock) | 30 §30.3 |
| HM-STAND-NEW-7 | Khoảnh khắc hết trận theo mục 1 bước 4, một lần mỗi tài khoản trong `stand.moment.fulltime_minutes` sau khi mở; cử chỉ phải khớp `fulltime_outcome` (khác thì 422) | 14 §14.3.7 |
| HM-STAND-NEW-8 | Hang không có bề mặt chữ riêng; lời nhắn, cảm nghĩ là bài viết thường qua PremodPolicy, mức tuổi, chặn | 12, 18 |
| HM-STAND-NEW-9 | Theo dòng STAND của 22.5; không số liệu nào chia theo tuổi; `me.can_post` do server tính theo 22.5; người dưới 18 tuổi thấy thời gian chơi còn lại ở đầu STAND-01 | 22 |
| HM-STAND-NEW-10 | `feature.stand.enabled` (gate): tắt thì mọi API STAND trả 403 `FEATURE_DISABLED`; production `false` tới khi có X-18, X-11, X-06 | 03 §3.7 |
| HM-STAND-NEW-11 | Chế độ trầm theo từng Hang, tính khi mở theo ngày bóng lăn (giờ Việt Nam và giờ địa phương của trận) trong `stand.remembrance_dates`, hoặc do moderator trực, Safety Lead, on-call bật ở ADM-17; kill switch `ops.stand.effects.enabled`. Băng rôn không nêu tên cầu thủ, không ảnh, hình sân, đồng hồ hay bia tưởng niệm; chuỗi do Safety Lead và luật sư SHTT duyệt | 18 (hate.tragedy), đề xuất mới |
| HM-STAND-NEW-12 | Dữ liệu theo người là C4 (hành vi, HM-PRIV-509), truy cập theo 20.10 có audit; xóa sau `stand.data.retention_days` ngày kể từ khi Hang đóng; có trong xuất dữ liệu; xóa tài khoản thì xóa ngay và giảm số tổng; thông báo quyền riêng tư (bản người lớn, phụ huynh, trẻ em) cập nhật trước khi bật | 20 §20.3.2–20.3.5 |
| HM-STAND-NEW-13 | Liên kết mời theo mục 1 bước 7, không chứa số liệu hay dữ liệu cá nhân | DEC-051 (sửa) |
| HM-STAND-NEW-14 | Cổ vũ là ngoại lệ optimistic UI: +1 hiện ngay; sau mỗi phản hồi client đặt lại bộ đếm theo `me.cheers` của server; lô bị 409 bỏ; lô bị 429 gửi lại sau `Retry-After` với cùng key; offline thì nút tắt (H8); polling có jitter ±20% | 01 §1.6.4 |

## 3. Acceptance criteria dự kiến

| AC tạm | Given / When / Then |
| --- | --- |
| AC-STAND-NEW-1 | Given trận chính thức có `kickoff_at` = T (mặc định 24 giờ), When gọi GET lúc T − 25 giờ và T − 23 giờ, Then `state` lần lượt là `gathering` và `open`; trận giao hữu trả 404 |
| AC-STAND-NEW-2 | Given 3 tài khoản vào Hang, một tài khoản vào 2 lần, Then `seated = 3` và response không có ID, nickname hay tuổi của ai |
| AC-STAND-NEW-3 | Given một lô gửi 3 lần với cùng Idempotency-Key, Then được đếm một lần, lần 2 và 3 có `Idempotent-Replayed: true`; cùng key khác `count` thì 422 `IDEMPOTENCY_KEY_REUSED` |
| AC-STAND-NEW-4 | Given Redis bị xóa sạch giữa trận, When GET, Then số tổng bằng tổng trong DB và `active_now = null` |
| AC-STAND-NEW-5 | Given `min_active = 20` và 1 fan cổ vũ liên tục, Then `heat_level` không vượt mức 1; Given 30 fan đang ở Hang và 15 người cổ vũ, Then Nhiệt = 50 và `heat_level` = 3 (ngưỡng 10, 25, 45, 70) |
| AC-STAND-NEW-6 | Given đồng hồ ở T − 61 giây, T − 59 giây, T + 119 giây, T + 121 giây (lead 60, kickoff 120), When Giương khăn lúc bóng lăn, Then chỉ lần 2 và 3 được nhận, mỗi tài khoản tính một lần |
| AC-STAND-NEW-7 | Given trận thắng sau loạt luân lưu (`finished_pen`), Then `fulltime_outcome = win` và nhận "Đi bão"; Given `awarded`, Then chỉ có cử chỉ trung tính |
| AC-STAND-NEW-8 | Given trận kết thúc lúc 04:50 giờ Việt Nam, When fan mở Hang lúc 07:30, Then Hang còn mở và khoảnh khắc hết trận đã đóng nhưng nút viết cảm nghĩ vẫn theo quy tắc moderator ở mục 1 bước 6 |
| AC-STAND-NEW-9 | Given trận bị hoãn sau khi Hang mở, Then Hang đóng với `close_reason = postponed`, ghi mới trả 409; khi `play_attempt` tăng, Hang mới bắt đầu từ 0 |
| AC-STAND-NEW-10 | Given `under_13`, Then `me.can_post = false`; Given `13_15`, Then `me.can_post = true` kèm thông báo kiểm duyệt trước; mọi nhóm đều cổ vũ được |
| AC-STAND-NEW-11 | Given `feature.stand.enabled = false`, Then mọi API STAND trả 403 `FEATURE_DISABLED` và MATCH-01, ROOM-01, Home không có lối vào |
| AC-STAND-NEW-12 | Given ngày bóng lăn nằm trong `stand.remembrance_dates`, Then `calm = true`, `heat_level = null`, khoảnh khắc hết trận là trung tính, trong suốt vòng đời Hang |
| AC-STAND-NEW-13 | Given Hang đóng quá `stand.data.retention_days` ngày, Then không còn bản ghi theo người, thẻ tổng kết còn; Given xóa tài khoản khi Hang đang mở, Then `seated` giảm |

## 4. Test case dự kiến

| TC tạm | Kiểm tra |
| --- | --- |
| TC-STAND-NEW-001 | Clock inject cho mọi ranh giới mở, đóng, khoảnh khắc; dời giờ; `time_tbd` |
| TC-STAND-NEW-002 | Hang × mọi kịch bản mock bắt buộc của 30 §30.3 (hoãn, đá sớm, bỏ dở, xử thắng, hiệp phụ, luân lưu, sửa kết quả, lệch nguồn, đổi ID) |
| TC-STAND-NEW-003 | Kiểm schema response: không ID người khác, nickname, tuổi; `me = null` khi đóng |
| TC-STAND-NEW-004 | k6 trong profile P-MATCH: 6.000 fan (2× DEC-010 mức 1.0) ở phòng trận và Hang, GET mỗi `stand.poll_seconds` ±20%, POST mỗi `stand.cheer.flush_seconds`, 15 phút quanh T; GET đạt c1, POST đạt c2, lỗi ≤ 1% |
| TC-STAND-NEW-005 | Ma trận 22.5: 3 nhóm tuổi dưới 18 × hẹn, vào, cổ vũ, khoảnh khắc, dải Hang, nút viết; vượt thời gian chơi → 403 `MINR_PLAYTIME_EXCEEDED` |
| TC-STAND-NEW-006 | Job lưu giữ; xuất dữ liệu có nhóm Hang; xóa tài khoản |
| TC-STAND-NEW-007 | Lint chuỗi `stand.*` với `contracts/strings/stand.denylist.yaml` (cụm từ, có dấu và không dấu: cầu nguyện, cầu an, cầu siêu, cầu may, cầu phúc, thắp hương, công đức, xin xăm, quẻ, chùa, mõ, từ cá cược của 01 §1.6.6, trò chơi, game, điểm, cấp độ, huy hiệu, chuỗi, xếp hạng, chính thức; danh sách cho phép: yêu cầu, cầu thủ, cầu môn) |
| TC-STAND-NEW-008 | Chế độ trầm: moderator bật ở ADM-17 có audit, hiệu lực ở lần poll kế; kill switch tắt hiệu ứng |

## 5. Màn hình

| ID | Mục đích | Thành phần chính | Trạng thái |
| --- | --- | --- | --- |
| STAND-01 | Hang của trận | Đầu trận như ROOM-01; giờ mở hoặc đếm ngược; nút Vào Hang hoặc Hẹn; ba nút cổ vũ; Nhiệt; "N fan đang ở Hang"; khoảnh khắc; Xem fan nói gì; Viết lời nhắn hoặc cảm nghĩ; lối vào ROOM-01 và Dự đoán; Rủ bạn; thời gian chơi còn lại (dưới 18 tuổi); thẻ tổng kết | hẹn, mở, bóng lăn, đang đá, hết trận (thắng, hòa, thua, trung tính), đã đóng, hoãn, trầm, loading, lỗi, offline, quá thời gian chơi (MINR-03) |
| ROOM-01 (sửa) | Dải Hang | Ba nút cổ vũ, Nhiệt, số fan đang ở Hang khi `feature.stand.enabled`, phòng `active`, Hang mở | như trên, gọn |

Route `/match/{fixture_id}/stand` (P-E); deep link chỉ mở màn hình, không tự ghi (01 §1.6.2). Hiệu ứng ≤ 250 ms, theo Reduce Motion; tắt âm khi máy im lặng. Âm thanh, hình minh họa tự sản xuất hoặc có license ghi trong manifest (K-IP-06); khăn không dùng bảng màu, sọc, chữ của khăn chính thức.

## 6. API

| Method, path | Quyền | Request | Response | Lỗi | Idem | RL | NFR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GET /fixtures/{id}/stand | user | — | `{state, phase, opens_at, closes_at, close_reason, calm, fulltime_outcome, heat_level, seated, gathered, active_now, totals {drum, clap, scarf, kickoff, celebrate, hold, stay, thanks}, server_now, me {visited, cheers, kickoff_done, fulltime_gesture, can_post} \| null}`; ETag, 304 | `NOT_FOUND`, `FEATURE_DISABLED`, `MINR_PLAYTIME_EXCEEDED` | — | read | c1 |
| PUT /fixtures/{id}/stand/visit | user | — | 204 | `STATE_TRANSITION_INVALID`, `FEATURE_DISABLED`, `MINR_PLAYTIME_EXCEEDED`, `ACCOUNT_RESTRICTED` | nat | soc | c2 |
| POST /fixtures/{id}/stand/cheers | user | `{gesture, count}` | 202 `{counted, me_cheers}` | như trên + `VALIDATION_FAILED`, `IDEMPOTENCY_KEY_REUSED`, `RATE_LIMITED` | IK | cheer | c2 |
| POST /fixtures/{id}/stand/moments | user | `{moment: kickoff \| fulltime, gesture}` | 202 | như trên | nat (PK theo moment) | cheer | c2 |
| PUT /admin/fixtures/{id}/stand/calm | moderator được phân công trận, Safety Lead, on-call | `{calm, reason_code}` | 204; audit `stand.calm_changed` | `NOT_FOUND` | nat | adm | c4 |

`ACCOUNT_RESTRICTED`: `age_review_lock` (chỉ đọc) và restrict có phạm vi `reaction` áp cho cổ vũ và khoảnh khắc.

## 7. Dữ liệu

| Bảng | Cột chính | Ràng buộc | Lưu giữ, phân loại |
| --- | --- | --- | --- |
| `stands` | như HM-STAND-NEW-1 | PK (`fixture_id`, `play_attempt`) | Lâu dài; không có dữ liệu cá nhân |
| `stand_visits` | `fixture_id`, `play_attempt`, `user_id`, `kind` IN ('gathered','seated') | PK (`fixture_id`, `play_attempt`, `user_id`) | `stand.data.retention_days` sau khi đóng; C4 |
| `stand_cheers` | `fixture_id`, `play_attempt`, `user_id`, `gesture` IN ('drum','clap','scarf'), `count` | PK (…, `gesture`) | như trên |
| `stand_moments` | `fixture_id`, `play_attempt`, `user_id`, `moment` IN ('kickoff','fulltime'), `gesture` | PK (…, `moment`) | như trên |
| `stand_totals` | `fixture_id`, `play_attempt`, các số tổng, `closed_at` | PK (`fixture_id`, `play_attempt`) | Lâu dài; T0 |

Idempotency-Key của lô dùng `idempotency_keys` chung (24 giờ). Không lưu mốc thời gian theo người ngoài phạm vi cần cho cửa sổ (chỉ `kind` và số).

## 8. Sự kiện, thông báo, analytics, vận hành

- Outbox: `stand.opened`, `stand.closed {fixture_id, play_attempt, close_reason}`.
- Thông báo: không loại mới; lời nhắc trước trận vẫn là `prediction.reminder` (tự chọn).
- Analytics: T0 theo trận (`stand_gathered`, `stand_seated`, `stand_cheer_batches`, `stand_moments`, `stand_invites_shared`); T1 `stand_session_summary` mỗi phiên STAND-01 khi có đồng ý, không cho người dưới 16 tuổi. Chỉ số thành công (PO đặt số): tỷ lệ fan vào Hang rồi mở một bề mặt thảo luận; bài + bình luận + tin Match Room mỗi DAU ngày có trận, 4 trận sau so với 4 trận trước.
- Telemetry, runbook: `stand_batches_total{result}`, `stand_snapshot_age_seconds`, `stand_close_lag_seconds`, `stand_open_past_safety_total`; runbook "STAND: mất Redis, Hang không đóng".

## 9. Cấu hình (khóa mới; owner STAND trừ khi ghi khác)

| Key | Mặc định | Khoảng |
| --- | --- | --- |
| `feature.stand.enabled` (gate) | production `false` (tới X-18, X-11, X-06); staging `true` | — |
| `ops.stand.effects.enabled` (kill switch; Safety Lead dừng được) | true | — |
| `stand.open_before_kickoff_hours` | 24 | 1–72 |
| `stand.close_after_fulltime_hours` | 12 | 6–18 |
| `stand.max_open_hours_after_kickoff` | 16 | 8–24 |
| `stand.moment.kickoff_lead_seconds` | 60 | 30–180 |
| `stand.moment.kickoff_seconds` | 120 | 60–300 |
| `stand.moment.fulltime_minutes` | 30 | 10–60 |
| `stand.cheer.max_batch` | 30 | 10–60 |
| `stand.cheer.flush_seconds` | 5 | 3–10 |
| `ratelimit.cheer.per_minute` (owner 03) | 20 | 10–60 |
| `stand.heat.window_seconds` | 300 | 60–900 |
| `stand.heat.min_active` | 20 | 5–100 |
| `stand.heat.thresholds` | 10, 25, 45, 70 | 4 giá trị tăng dần, 1–100 |
| `stand.poll_seconds` | 10 | 5–30 |
| `stand.data.retention_days` | 30 | 7–90 |
| `stand.history.matches` | 5 | 1–10 |
| `stand.remembrance_dates` (nhóm safety, duyệt hai người, 19 §19.3.4) | 02-06 | MM-DD |

ADM-08 kiểm thêm (409 `STAND_CONFIG_INVALID`): `fulltime_minutes` × 60 ≤ `close_after_fulltime_hours` × 3600; ngưỡng tăng dần; ngày đúng MM-DD.

## 10. Người chưa thành niên (dòng 22.5 đề xuất, chờ Safety Lead và luật sư)

| Hành vi | under_13 | 13_15 | 16_17 | 18_plus |
| --- | --- | --- | --- | --- |
| Hẹn, vào Hang, cổ vũ, khoảnh khắc, dải Hang | Có | Có | Có | Có |
| Nút viết lời nhắn, cảm nghĩ | Không | Có, kèm thông báo kiểm duyệt trước (có thể sau giờ bóng lăn) | Có | Có |
| ROOM-01 | Chỉ đọc | Chỉ đọc | Gửi, slow mode ≥ 30 s | Có |
| Thời gian chơi | Theo `minr.playtime.scope`: `whole_app` → tính vào `hangmu_app`; `game_screens` và X-18 nói không phải trò chơi → không tính; X-18 nói là trò chơi → `game_code` riêng (sửa 22.6, 22.13, 22.11 MINR-04, 20.3.2) | | | — |

## 11. Kiểm duyệt và chống lạm dụng

- Không bề mặt chữ mới; nút viết sau trận chỉ hiện khi có moderator trực (mục 1 bước 6). Bài trong feed được lọc từ khóa và kiểm duyệt sau đăng (người lớn), kiểm duyệt trước (13_15).
- Bơm số: lô có trần, rate limit theo request, mỗi tài khoản cần OTP; Nhiệt tính theo số người, không theo số chạm; một người không đẩy được Nhiệt.
- Chế độ trầm theo trận ở ADM-17 (HM-STAND-NEW-11), kill switch hiệu ứng.

## 12. Pháp lý và thương hiệu

- **[XNBN] X-18 (mới; §2.6 hiện dừng ở X-17):** Hang có phải trò chơi điện tử trên mạng (NĐ 147 Đ37)? Nếu có: G1 hay G2 (41 §41.1: G1 là nhiều người chơi tương tác đồng thời); phân loại độ tuổi (Đ38); thủ tục (giấy phép G1, hoặc thông báo phát hành Đ52 dưới Giấy chứng nhận G2 của DEC-022). Phương án lui: nếu G1 thì không phát hành và CR mới bỏ số tổng trực tiếp, Nhiệt, khoảnh khắc đồng thời; nếu G2 thì `game_code` riêng, MINR-04 ở STAND-01, văn bản Thông tin trò chơi (20.3.2).
- Tên "Vào Hang", "Hang của trận" và chuỗi `stand.*` vào tra cứu X-11. Không tôn giáo, tâm linh nên không cần câu hỏi về Luật Tín ngưỡng, tôn giáo.
- Không tiền, quà, giải thưởng, điểm (HM-GOV-004, DEC-055, DEC-056, HM-LEGAL-016).
- Hồ sơ store (slice 18): Notes for Review mô tả Hang, trạng thái tắt chờ X-18 và dòng STAND của 22.5; khai lại questionnaire tuổi Apple, Google Families (X-15); App Privacy, Data safety có dữ liệu Hang. Chưa có X-18 lúc nộp bản 1.0 thì loại STAND khỏi bản build bằng cờ build-time (K-PF-04).

## 13. Phụ thuộc và kế hoạch

**Slice 17b — Vào Hang** (sau 17, trước 18; số "19" của P-IV đã dùng cho hardening). Phụ thuộc: 01, 03 (ADM-08, ADM-17), 04, 05 (PremodPolicy), 07 (xuất, xóa), 08 (Match Center), 09 (Dự đoán), 12 (Match Room), 15 (tìm kiếm), 16 (analytics), 17 (tuổi, thời gian chơi). Điều kiện ra: AC-STAND-NEW-1…13 pass, TC-STAND-NEW-004 đạt 2× DEC-010, dòng STAND của TC-MINR-001 pass, runbook có.

## 14. Rủi ro

| Rủi ro | Cách giảm |
| --- | --- |
| Trend nguội nhanh | Gắn vào lịch trận lặp lại mỗi tuần, không gắn vào trend |
| Không lan truyền như Sansa (phải đăng nhập) | Liên kết mời, trạng thái hẹn, dải Hang trong Match Room; kỳ vọng chính là giữ chân người dùng |
| Đỉnh tải lúc bóng lăn | Lô ở client, snapshot cache, polling có jitter, TC-STAND-NEW-004 |
| Bị xếp là trò chơi G1 | X-18 trước khi bật; phương án lui ở mục 12 |
| Fan chọc nhau sau trận thua lúc đêm | Nút viết sau trận theo lịch moderator; chế độ trầm |
| Ngày tưởng niệm | Trầm theo ngày bóng lăn ở cả hai múi giờ; băng rôn do Safety Lead duyệt |
| Bản sao lừa đảo | Hang chỉ trong app có OTP, không web, không quyên góp |

## 15. Câu hỏi cho PO (mục 0 là quyết định cần trước)

1. Đưa phần khán đài một chạm (giao với Match Day Club, Watch Party [V2]) vào MVP theo mục 0.1, hay dùng phương án lui?
2. Giờ mở Hang (24 giờ trước trận) và giờ đóng (12 giờ sau trận) có hợp không?
3. Tên ba động tác và câu mời có cần đổi?
4. Thảo luận ngoài bóng đá của MU là thay đổi phạm vi riêng (Match Center chỉ có trận MU, AI từ chối chủ đề ngoài bóng đá, Cộng đồng không có chủ đề).
