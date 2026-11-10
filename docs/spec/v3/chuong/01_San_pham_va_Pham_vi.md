# 1. Sản phẩm, phạm vi và trải nghiệm

## 1.1. Định vị

Hang MU là cộng đồng số kiêm trò chơi dự đoán của người hâm mộ Manchester United tại Việt Nam, giống một khán đài trực tuyến. Về pháp lý, app vừa là mạng xã hội (có tính năng cộng đồng), vừa là trò chơi điện tử G2 (Dự đoán) (APR-002). Fan vào đây để trò chuyện, tranh luận, theo dõi trận, dự đoán tỷ số và hỏi trợ lý AI về MU và bóng đá. Đây là ứng dụng của cộng đồng người hâm mộ, không phải ứng dụng chính thức của câu lạc bộ, và không được tạo cảm giác là app chính thức.

## 1.2. Ba trụ cột và chỉ số

| Trụ cột | Giá trị cho người dùng | Chỉ số chính (định nghĩa ở 21_ANL) |
| --- | --- | --- |
| Community & Chat | Có người cùng xem, cùng tranh luận, chia sẻ cảm xúc trước, trong và sau trận | DAU/WAU; số bài, bình luận và tin nhắn trên mỗi người dùng hoạt động; retention D1/D7/D30 |
| Prediction | So tài dự đoán dựa trên kỹ năng, có bảng xếp hạng; không cá cược | Tỷ lệ người dùng hoạt động có dự đoán; tỷ lệ dự đoán lặp lại theo vòng; cờ gian lận |
| AI Manucian | Hỏi đáp nhanh về MU và bóng đá, trả lời có nguồn | Người dùng AI hoạt động; tỷ lệ trả lời thành công; độ phủ trích dẫn; chi phí trên mỗi câu trả lời |

## 1.3. Persona

| Persona | Nhu cầu | Ưu tiên thiết kế |
| --- | --- | --- |
| Fan bình thường | Xem lịch và kết quả, đọc thảo luận, dự đoán nhanh | Onboarding ngắn, feed dễ hiểu, thông báo có kiểm soát |
| Fan cuồng | Thảo luận sâu, Match Room, thành tích, bản sắc fan | Match Room, leaderboard, hồ sơ cá nhân hóa |
| Người tạo nội dung | Đăng bài, kéo thảo luận | Composer tốt, có ảnh, bản nháp cục bộ |
| Người dùng AI | Hỏi lịch sử, chiến thuật, luật bóng đá, lịch thi đấu | Trả lời có nguồn, nói rõ khi không chắc |
| Moderator, admin | Giữ cộng đồng an toàn, xử lý vi phạm và yêu cầu pháp lý | Hàng đợi theo mức độ, audit, phân quyền theo vai trò |

Persona thuộc mọi lứa tuổi (APR-002). Người dưới 18 tuổi dùng app theo chương 22: trẻ dưới 16 tuổi do cha mẹ đăng ký và giám sát qua Khu vực phụ huynh.

## 1.4. Nguyên tắc trải nghiệm

1. Thiết kế cho mobile trước. Thao tác chính làm được bằng một tay, hành động thường dùng không quá 3 bước.
2. Home không nhồi tính năng. Ưu tiên trận đang diễn ra hoặc sắp diễn ra, nội dung cộng đồng mới, lối tắt tới Dự đoán và AI.
3. Trận đấu là thời điểm cao trào. Tăng tham gia (Match Room, dự đoán) nhưng không spam thông báo.
4. Gợi không khí bóng đá, nhưng không dùng tài sản của câu lạc bộ (HM-GOV-008).
5. Hiệu ứng chỉ để phản hồi hành động. Hiệu ứng không làm chậm app, không cản trợ năng.
6. Empty state chỉ ra bước tiếp theo. Error state giải thích chuyện gì xảy ra và cho thử lại khi an toàn.
7. Không có chế độ khách. Mọi màn đều cần đăng nhập, trừ xác thực, văn bản pháp lý, khởi động, cập nhật bắt buộc và bảo trì.

## 1.5. Ma trận phạm vi cuối (DEC-013)

Mỗi tính năng có đúng một dòng. Tính năng không thuộc MVP thì không thiết kế chi tiết, không viết code, không có đường code bật được trong bản phát hành.

| # | Tính năng | Giai đoạn | Chương | DEC |
| --- | --- | --- | --- | --- |
| 1 | Đăng ký/đăng nhập bằng số di động VN + OTP SMS, phiên, thiết bị | MVP | 10 | DEC-001 |
| 2 | Khai ngày sinh, nhóm tuổi; cha mẹ đăng ký cho trẻ dưới 16 tuổi; Khu vực phụ huynh; giới hạn thời gian chơi cho người dưới 18 tuổi; ma trận hạn chế theo nhóm tuổi | MVP | 22, 10 | DEC-018 |
| 3 | Đổi số điện thoại; xử lý số bị nhà mạng tái cấp | MVP | 10 | DEC-001 |
| 4 | Hồ sơ: nickname, avatar, bio, cầu thủ yêu thích, mức hiển thị theo trường | MVP | 11 | DEC-005, DEC-053 |
| 5 | Theo dõi, danh sách người theo dõi | MVP | 11 | — |
| 6 | Feed "Mới nhất" và "Theo dõi" sắp theo thời gian | MVP | 12 | DEC-013 |
| 7 | Bài viết chữ, sửa trong thời hạn có lưu lịch sử, xóa | MVP | 12 | — |
| 8 | Ảnh trong bài (tối đa 4), avatar, ảnh nhóm | MVP; upload ảnh của người dùng chỉ bật sau gate CSAM | 12 | DEC-017 |
| 9 | Bình luận 2 cấp, Like, mention | MVP | 12 | — |
| 10 | Chia sẻ link bài qua share sheet | MVP | 12 | DEC-051 |
| 11 | Tìm kiếm bài viết và người dùng | MVP | 12 | DEC-054 |
| 12 | Báo cáo, chặn, kháng nghị một cấp, thông báo xử lý vi phạm | MVP | 18 | DEC-019 |
| 13 | Kiểm duyệt trước theo rủi ro, lọc từ khóa | MVP | 18 | DEC-020 |
| 14 | Chat 1:1 và nhóm (chữ, emoji), lời mời nhắn tin, mute | MVP | 13 | DEC-009, DEC-016 |
| 15 | Match Room (chữ, slow mode) | MVP, sau `feature.room.enabled` | 13 | DEC-015 |
| 16 | Match Center: lịch, giờ, trạng thái, tỷ số trực tiếp (nếu nguồn miễn phí có), kết quả, bảng xếp hạng. Dữ liệu từ API miễn phí hoặc nhập tay; admin xác nhận kết quả | MVP | 14 | DEC-003, DEC-024 |
| 17 | Dự đoán tỷ số (trò chơi G2), chấm điểm, ledger, hiển thị phân loại độ tuổi trò chơi | MVP, sau `feature.pred.enabled` | 15 | DEC-002, DEC-022, DEC-025, DEC-026 |
| 18 | Leaderboard theo trận và theo mùa | MVP | 15 | DEC-034 |
| 19 | AI Manucian: hỏi đáp có nguồn, tool Match Center, lịch sử, báo cáo câu trả lời | MVP | 16 | DEC-027, DEC-028 |
| 20 | Quota AI miễn phí | MVP | 16 | DEC-036 |
| 21 | Thông báo trong app và push (catalog MVP) | MVP | 17 | DEC-054 |
| 22 | Admin console: kiểm duyệt, người dùng, yêu cầu pháp lý, KB, dữ liệu trận, cấu hình, audit, dashboard | MVP | 19 | DEC-030 |
| 23 | Đồng ý theo mục đích, xuất dữ liệu, xóa tài khoản, lịch lưu giữ | MVP | 20 | DEC-012 |
| 24 | Nghĩa vụ NĐ 147: dòng "Mạng xã hội", thông tin giấy phép, đồng ý điều khoản, gỡ trong 24 giờ | MVP | 20, 18 | DEC-022 |
| 25 | Analytics first-party (chỉ ghi khi người dùng đồng ý) | MVP | 21 | DEC-043 |
| 26 | Trang web tĩnh: pháp lý, liên hệ, yêu cầu xóa, landing tải app, file deep link | MVP | 20 | DEC-014 |
| 27 | Bộ lọc "Đang thảo luận" | V1 (phải công bố rule phân phối) | — | DEC-013 |
| 28 | Video, GIF, ảnh trong tin nhắn | V1 | — | DEC-017 |
| 29 | Typing, read receipt, presence | V1 (opt-in) | — | DEC-009 |
| 30 | Thông báo sự kiện trận, giờ yên lặng | V1 | — | DEC-054 |
| 31 | Leaderboard bạn bè | V1 | — | DEC-035 |
| 32 | Quiz, Fan Challenge, poll | V1 | — | — |
| 33 | Huy hiệu, Hall of Fame, showcase, Fan Point | V1 | — | DEC-055, DEC-056 |
| 34 | Fan Squad (nhóm cộng đồng) | V1 | — | — |
| 35 | Gói trả phí, quota AI premium | V1, chỉ sau Giấy phép | — | DEC-006, DEC-022 |
| 36 | Đăng nhập phụ Apple/Google (liên kết) | V1 | — | DEC-001 |
| 37 | OTP qua Zalo ZNS; phân loại văn bản tự động | V1 | — | DEC-001, DEC-017 |
| 38 | Kết nối fan (Red Devils Match) | V2 | — | DEC-004 |
| 39 | Tiền ảo, cosmetic, Battle Pass, virtual gifts | V2 (virtual gifts: ngoài phạm vi) | — | DEC-007 |
| 40 | Fan Shop, Fan Club tiers, Watch Party, Match Day Club | V2 | — | DEC-008 |
| 41 | Quảng cáo, gói ad-free, livestream, web người dùng, giao diện tiếng Anh, creator analytics | Ngoài phạm vi (cần CR) | — | DEC-057 |

## 1.6. Trải nghiệm chung

### 1.6.1. Năm tab ở MVP (DEC-016)

| Tab | Nội dung MVP |
| --- | --- |
| Home | Match widget, khối "Bài mới trong cộng đồng", lối tắt Dự đoán và AI |
| Community | Segment "Bảng tin \| Tin nhắn". Bảng tin có bộ lọc Mới nhất và Theo dõi |
| Match | Segment "Lịch & kết quả \| Xếp hạng dự đoán"; chi tiết trận; dự đoán; lối vào Match Room khi phòng mở |
| AI | AI home, hội thoại, lịch sử |
| Profile | Hồ sơ của tôi, người theo dõi, dự đoán của tôi, cài đặt |

Lối vào toàn cục:
- Chuông thông báo nằm bên phải app bar ở Home, Community và Match. Badge hiện số chưa đọc, vượt 99 thì hiện "99+".
- Kính lúp nằm trên app bar ở Home và Community.
- Nút "Nhắn tin" nằm ở hồ sơ người khác.
- Biểu tượng bánh răng ở Hồ sơ của tôi mở Cài đặt.

### 1.6.2. Điều hướng và deep link

- Scheme `hangmu://`, Universal Links và App Links trên tên miền `.vn` chính (DEC-014).
- Bảng route đầy đủ ở phụ lục E. Route phủ bài viết, bình luận, hồ sơ, hội thoại, trận, dự đoán, xếp hạng, AI, thông báo, cài đặt, thông báo xử lý vi phạm và văn bản pháp lý.
- Mở link luôn gọi API kiểm tra lại quyền. Không hiển thị dữ liệu lấy từ payload push (HM-NAV-006).
- Nội dung không tồn tại, bị chặn, riêng tư hay đã gỡ đều dùng chung một thông điệp. Chỉ nêu lý do khi lý do thuộc về chính người xem (HM-NAV-008).
- Deep link không tự thực hiện hành động ghi. Link luôn mở một màn có nút xác nhận (HM-NAV-009).

### 1.6.3. Onboarding

Thứ tự các bước:
1. Welcome.
2. Nhập số điện thoại.
3. OTP.
4. Nếu là người dùng mới:
   1. Họ tên và ngày sinh (dưới 18 tuổi thì dừng, xem 10_AUTH).
   2. Đồng ý điều khoản: checkbox không tick sẵn, consent có version, đồng ý analytics là lựa chọn riêng và mặc định tắt.
   3. Nickname.
5. Home.

Quy tắc:
- Không xin quyền thông báo, ảnh hay vị trí trong onboarding. Không xin quyền danh bạ.
- Quyền push xin ở lần đầu một trong ba hành động: gửi dự đoán, gửi tin nhắn, vào Match Room. Người dùng chọn "Để sau" thì không hỏi lại trong 7 ngày.
- App tắt giữa chừng thì lần sau quay về bước bắt buộc đầu tiên chưa xong. Trạng thái các bước lấy từ server.

### 1.6.4. Trạng thái màn hình chung

- Mọi màn có trạng thái loading, lỗi và offline. Skeleton quá 8 giây thì thêm thông báo mạng chậm và nút Thử lại.
- Optimistic UI chỉ áp dụng cho Like, theo dõi và gửi tin nhắn.
- "Thử lại" chỉ có ở thao tác đọc, hoặc thao tác ghi có Idempotency-Key.
- Hành động phá hủy luôn có sheet xác nhận nêu hậu quả.
- Có màn cập nhật bắt buộc (NAV-03), màn bảo trì (NAV-04) và banner offline (NAV-05).

Trạng thái Match widget trên Home, theo thứ tự ưu tiên: đang diễn ra → vừa kết thúc trong 12 giờ → trận kế tiếp → không có trận.

| Mã | Điều kiện | Hiển thị |
| --- | --- | --- |
| H1 | Có trận kế tiếp | Đội, giải, giờ; đếm ngược trong 24 giờ cuối; nút "Dự đoán ngay", hoặc "Bạn dự đoán h–a · Sửa" nếu đã dự đoán |
| H2 | Trận live hoặc nghỉ giữa hiệp | Tỷ số, chip "TRỰC TIẾP", sự kiện mới nhất; dự đoán đã khóa; nút vào Match Room nếu phòng mở |
| H3 | Trận đã kết thúc, trong vòng 12 giờ | Tỷ số cuối; "Đang chấm điểm" hoặc điểm của bạn |
| H4 | Provider không có trận tương lai | Kết quả gần nhất và dòng "Chưa có lịch trận tiếp theo từ nguồn dữ liệu" |
| H5 | Trận hoãn hoặc hủy | Chip "Hoãn" hoặc "Hủy"; không đếm ngược; không hiện giờ cũ như giờ thi đấu |
| H6 | Dữ liệu vượt ngưỡng cũ | Giữ giá trị cuối kèm dòng "Cập nhật lúc HH:mm · có thể chậm" |
| H7 | Người dùng mới | Thẻ "Hoàn thiện hồ sơ"; cộng đồng còn trống thì hiện CTA viết bài đầu tiên |
| H8 | Offline | Dữ liệu cache kèm thời điểm; nút ghi bị disabled và nêu lý do |

Widget chỉ dùng dữ liệu đến từ API, không tự render đội, giờ hay số liệu.

### 1.6.5. Design system (DEC-052)

| Hạng mục | Quy định |
| --- | --- |
| Theme | Một theme tối mặc định. Token semantic ngay từ đầu, để thêm theme sáng không phải sửa component |
| Font | Be Vietnam Pro: đủ dấu tiếng Việt, có tabular numerals cho tỷ số, giấy phép OFL cho phép nhúng vào app |
| Màu | Đỏ đậm làm màu chính (chữ trắng trên nền đỏ), nền charcoal/đen. Không sao chép bảng màu, sọc hay họa tiết áo đấu chính thức |
| Icon, minh họa | Một bộ icon có giấy phép được ghi lại. Minh họa tự vẽ (bóng, khán đài, khăn, cờ). Không crest, không hình quỷ hay đinh ba, không cầu thủ thật |
| Motion | 120, 200 hoặc 250 ms. Hiệu ứng reveal dự đoán tối đa `pred.reveal.duration_ms = 1500`. Khi bật Reduce Motion thì crossfade hoặc hiện ngay |
| Tap target | iOS ≥ 44×44 pt, Android ≥ 48×48 dp |
| Trợ năng | Mục tiêu WCAG 2.2 AA: tương phản ≥ 4,5:1, hỗ trợ cỡ chữ động, có nhãn cho trình đọc màn hình |
| Component riêng | Score stepper, countdown chip, status chip, stale banner, offline banner, quota meter, citation chip, moderation banner, system message, message bubble 3 trạng thái, consent row, confirmation sheet, nhãn "AI" |

### 1.6.6. Copy

- Mobile và web dùng chung một nguồn chuỗi. Key có dạng `module.màn.phần_tử.trạng_thái`, định dạng ICU MessageFormat.
- Gọi người dùng là "bạn"; AI xưng "mình".
- Thông báo lỗi nói chuyện gì xảy ra và nên làm gì tiếp; không hiện mã lỗi.
- Màn dự đoán cấm từ vựng cá cược: "cược", "kèo", "nhà cái", "tỷ lệ cược", "ăn tiền", "trò chơi", "game".
- Không gọi nội dung trong app là "chính thức".

| Key | Chuỗi |
| --- | --- |
| `pred.disclaimer` | "Dự đoán để vui và so tài cùng cộng đồng. Không đặt cược, không có thưởng tiền." |
| `pred.entry.locked` | "Dự đoán đã khóa lúc {time}. Hẹn bạn ở trận sau!" |
| `ai.banner.is_ai` | "Bạn đang trò chuyện với AI" |
| `ai.answer.no_source` | "Mình chưa tìm được nguồn đáng tin cậy cho câu hỏi này nên không thể trả lời chắc chắn." |
| `ai.disclaimer` | "AI có thể sai, hãy kiểm tra nguồn. AI Manucian không đại diện cho câu lạc bộ." |
| `common.denied.generic` | "Nội dung này không tồn tại hoặc bạn không thể xem." |
| `modr.report.submitted` | "Cảm ơn bạn đã báo cáo. Đội kiểm duyệt sẽ xem xét, và người bị báo cáo không biết ai đã báo cáo." |
| `app.header.service_type` | "Mạng xã hội" (hiển thị ngay dưới tên app, DEC-022) |

### 1.6.7. Danh mục màn hình MVP

Đặc tả từng màn nằm ở chương module tương ứng. Phụ lục E có bảng đầy đủ (vào/ra, component, API, analytics).

| Nhóm | Màn hình | Chương |
| --- | --- | --- |
| NAV | NAV-01 Khởi động · NAV-02 Home · NAV-03 Cập nhật bắt buộc · NAV-04 Bảo trì · NAV-05 Banner offline · NAV-06 Không mở được nội dung | 01 |
| AUTH | AUTH-01 Welcome · AUTH-02 Nhập số điện thoại · AUTH-05 Nhập OTP · AUTH-08 Họ tên và ngày sinh · AUTH-09 Đồng ý điều khoản · AUTH-03 Chọn nickname · AUTH-10 Tài khoản · AUTH-11 Phiên và thiết bị · AUTH-12 Xóa tài khoản · AUTH-13 Xác nhận chủ tài khoản (số tái cấp) · AUTH-14 Đổi số điện thoại | 10 |
| PROF, PRIV, LEGAL | PROF-01 Hồ sơ của tôi · PROF-02 Hồ sơ người khác · PROF-03 Sửa hồ sơ · PROF-04 Người theo dõi/Đang theo dõi · PROF-05 Cài đặt · PROF-06 Giao diện · PRIV-01 Quyền riêng tư · PRIV-02 Đã chặn · PRIV-03 Quản lý đồng ý · PRIV-04 Yêu cầu bản sao dữ liệu · LEGAL-01 Văn bản pháp lý · LEGAL-02 Trợ giúp và liên hệ (gồm thông tin giấy phép) · LEGAL-03 Đồng ý điều khoản mới | 11, 20 |
| COMM, SRCH | COMM-01 Feed · COMM-02 Tạo/sửa bài · COMM-03 Chi tiết bài · COMM-04 Luồng trả lời · COMM-05 Xem ảnh · SRCH-01 Tìm kiếm · SRCH-02 Kết quả | 12 |
| MODR | MODR-01 Báo cáo · MODR-02 Thông báo xử lý vi phạm · MODR-03 Kháng nghị · MODR-04 Tài khoản bị hạn chế · MODR-05 Chặn | 18 |
| CHAT, ROOM | CHAT-01 Danh sách hội thoại · CHAT-02 Hội thoại · CHAT-03 Tạo hội thoại · CHAT-04 Thông tin nhóm · CHAT-05 Thành viên, mời · CHAT-06 Cài đặt nhóm · CHAT-07 Lời mời nhắn tin · ROOM-01 Match Room | 13 |
| MATCH, PRED | MATCH-01 Lịch và kết quả · MATCH-02 Chi tiết trận · PRED-01 Nhập/sửa dự đoán · PRED-02 Biên nhận · PRED-03 Dự đoán của tôi · PRED-04 Xếp hạng · PRED-05 Luật tính điểm · PRED-06 Reveal kết quả | 14, 15 |
| AI | AI-01 AI home · AI-02 Hội thoại · AI-03 Lịch sử · AI-04 Nguồn · AI-05 Báo cáo câu trả lời · AI-06 Đồng ý trước câu hỏi đầu tiên | 16 |
| NOTI | NOTI-01 Trung tâm thông báo · NOTI-02 Cài đặt thông báo · NOTI-03 Mời bật push · NOTI-04 Banner quyền push bị tắt | 17 |
| ADM (admin web) | ADM-01 Đăng nhập + MFA · ADM-02 Dashboard · ADM-03 Hàng đợi báo cáo · ADM-04 Chi tiết case · ADM-05 Kháng nghị · ADM-06 Chi tiết người dùng · ADM-07 Chi tiết nội dung · ADM-08 Cấu hình và flag · ADM-09 Audit log · ADM-10 Nhân sự, vai trò · ADM-11 Dữ liệu trận, job · ADM-12 Vận hành dự đoán · ADM-13 Phản hồi AI và KB · ADM-15 Yêu cầu pháp lý · ADM-16 Kiểm duyệt trước · ADM-17 Match Room trực tiếp | 19 |

Màn thêm theo APR-002 (chương 22): AUTH-15 Phụ huynh đăng ký · AUTH-16 Phụ huynh đồng ý · AUTH-17 Chọn hồ sơ · MINR-01 Khu vực phụ huynh · MINR-02 Nhắc thời gian chơi · MINR-03 Hết giờ chơi hôm nay · MINR-04 Phân loại độ tuổi trò chơi.

Màn bị bỏ so với v2.1: AUTH-04 (gộp vào AUTH-02), AUTH-06 và AUTH-07 (không có mật khẩu), ADM-14 Thanh toán (ngoài MVP).

## 1.7. Nền tảng (DEC-014, DEC-042)

| Thành phần | Quy định |
| --- | --- |
| App | Flutter, một codebase cho iOS 16+ và Android 8.0+ (API 26). Chỉ hướng dọc trên điện thoại; tablet dùng layout điện thoại với chiều rộng nội dung tối đa `ui.content.max_width_dp = 600` |
| Admin web | Next.js trên desktop, 2 bản mới nhất của Chrome và Edge |
| Web công khai | Trang tĩnh: điều khoản, quyền riêng tư, tiêu chuẩn cộng đồng, tiêu chuẩn an toàn trẻ em, thông tin doanh nghiệp và giấy phép, yêu cầu xóa tài khoản, landing tải app, file deep link. Không cookie theo dõi |
| Ngôn ngữ | Chỉ tiếng Việt. Chuỗi đã externalize sẵn để thêm ngôn ngữ sau |

## 1.8. Giai đoạn phát hành

| Mốc | Điều kiện vào | Điều kiện ra |
| --- | --- | --- |
| G0 | APR-001 và APR-002 (đã có) | Register sinh từ spec v3.1; repo scaffold (slice 00) được Tech Lead duyệt |
| Build MVP | Có Tech Lead (DEC-030); PoC cloud đạt (X-10) để dựng staging | Mọi slice MVP đạt Definition of Done (31_PROC) |
| Closed beta | Giấy xác nhận thông báo (X-02), DPIA và hồ sơ chuyển dữ liệu (X-06), brandname SMS (X-09), điều khoản API dữ liệu miễn phí (X-07), Giấy chứng nhận G2 nếu mở Dự đoán (X-03), luồng phụ huynh và thời gian chơi được luật sư xác nhận (X-13, X-14), đủ nhân sự trực (DEC-021), tiêu chí release beta (30_QA) | Tối đa 500 người dùng hoạt động/tháng, chỉ vào bằng mã mời, tối đa 3 tháng; số đo thật thay giả định tải |
| Bản 1.0 công khai | Giấy phép mạng xã hội (X-02); Giấy chứng nhận G2 và thông báo phát hành trò chơi Dự đoán (X-03); X-04, X-05, X-11, X-15, X-16 đã xử lý; tiêu chí release 1.0 | — |
| V1 | CR có APR cho từng tính năng | — |

## 1.9. Tên trung tính và tên hiển thị (DEC-011)

| Mã trong code | Tên hiển thị mặc định (bảng chuỗi) |
| --- | --- |
| `app` | Hang MU |
| `ai_assistant` | AI Manucian |
| `prediction` | Dự đoán |
| `match_room` | Match Room |
| `fan_match` [V2] | Kết nối fan |
| `premium_currency` [V2] | (chưa đặt) |
| `showcase` [V1] | Góc của tôi |

API path, enum, tên flag và tên sự kiện analytics chỉ dùng mã trong code. Đổi tên hiển thị không cần migration.
