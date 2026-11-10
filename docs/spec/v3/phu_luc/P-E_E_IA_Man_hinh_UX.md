# P-E · Phụ lục E — IA, điều hướng và danh mục màn hình MVP

> Phụ lục chi tiết P-E của Hang MU Master Specification v3.1 (kế thừa gói v2.1). Đặc tả chính (chương 00–41) thắng khi có chỗ lệch. Mọi nhãn [CẦN PHÊ DUYỆT] và [ĐỀ XUẤT MẶC ĐỊNH] cũ đã được giải quyết ở chương 02 (APR-001): nội dung không nằm trong bảng "Ghi đè v3.1" dưới đây là ĐÃ CHỐT; phương án nào khác với quyết định ở 02 thì không dùng; giá trị tham số cuối cùng nằm ở 40_Phu_luc_Cau_hinh. Số mục là số riêng của phụ lục này.

## Ghi đè v3.1

| Mục | Bị thay thế | Quy định v3.0 | Chương |
| --- | --- | --- | --- |
| AUTH-02, AUTH-04, AUTH-06, AUTH-07 | Đăng ký bằng email hoặc số, mật khẩu, quên mật khẩu | AUTH-02 là bước nhập số chung cho đăng ký và đăng nhập; bỏ AUTH-04/06/07 | 10 |
| AUTH-01 | Nút Apple/Google | Bỏ ở MVP | 10 |
| HM-PROF-101 | Ba mức Công khai (cả người chưa đăng nhập) / Cộng đồng / Chỉ mình tôi | Ba mức `public` (người đã đăng nhập) / `followers` / `private` (DEC-005) | 11 |
| E.1.1 | Filter "Đang thảo luận" và khối Home "Đang thảo luận" ở MVP | Chỉ "Mới nhất", "Theo dõi"; Home dùng "Bài mới trong cộng đồng"; "Đang thảo luận" [V1] | 12 |
| E.3.1 NAV-02 | `GET /feed?filter=trending` | `GET /feed?filter=latest&limit={home.highlights.count}` | 12 |
| E.3.4 COMM-02 | `POST /uploads/presign*`; media gồm video theo DEC-017 | `POST /media/uploads` → `POST /media/{id}/complete`; chỉ ảnh tĩnh, nút ảnh ẩn khi gate đóng | 12 |
| E.3.4 COMM-01 | Card có nhãn pinned | Không có ghim | 12 |
| E.4 H7 | "Đang thảo luận" toàn cộng đồng cho người mới | Khối "Bài mới trong cộng đồng" | 12 |
| E.7 `comm.feed.empty.following` | CTA "Xem bài đang thảo luận" | CTA "Xem bài mới nhất" (chuyển chip sang "Mới nhất") | 12 |
| E.9.1 HM-COMM-101 | DEC-051 [CẦN PHÊ DUYỆT] | Đã chốt: share sheet hệ điều hành, link không chứa nội dung, landing tải app | 12 |
| E.9.1 HM-COMM-102 | Community Manager ghim tối đa `comm.feed.max_pinned` bài | Không thuộc MVP (CR-220) | 12 |
| E.9.1 HM-COMM-104 | Rule "Đang thảo luận" | [V1] | 12 |
| E.9.1 HM-COMM-109 | Banner "Sửa lại"/"Vẫn đăng" | Không có "Vẫn đăng": hook `reject` chặn đăng kèm lý do; `hold` đăng ở trạng thái chờ duyệt (R10) | 12 |
| E.10 CR-006 | "Danh sách người đã thích" là CR | Danh sách người Like thuộc MVP (HM-COMM-121); "lưu bài" vẫn là CR | 12 |
| E.8, SRCH-01, SRCH-02 | Tìm người không có ràng buộc tuổi | R43: `under_13` không xuất hiện; `13_15` chỉ với viewer dưới 18 tuổi | 12 |
| E.3.4 COMM-01, COMM-02, COMM-03 | Composer giống nhau với mọi người dùng | Trạng thái theo nhóm tuổi ở 12.5 (R39–R42) | 12 |
| E.2 Tin nhắn | Badge "số hội thoại chưa đọc" | Số tin chưa đọc, không mute, "99+" (DEC-016) | 13 |
| E.2 Home, Match | "Lối vào Match Room nếu ROOM thuộc V1" | MVP: MATCH-02, widget H2 khi phòng `active`/`locked` | 13 |
| E.3.5 CHAT-01, CHAT-07 | Lời mời "nếu DM policy có" | Luôn có; CHAT-01 có sheet đồng ý QT-08 | 13 |
| E.3.5 CHAT-04 | `chat.mute.options` không giá trị | `1h, 8h, 24h, 7d, until_unmuted` | 13 |
| E.3.5 CHAT-06 | Ảnh nhóm "theo Phụ lục C/J" | Upload chỉ khi `feature.comm.media_image.enabled = true`, không thì ảnh có sẵn | 13 |
| E.3.5 ROOM-01 | "MVP hay V1 chờ Phụ lục A"; tab Diễn biến | MVP sau flag; tab Chat, Dự đoán (chỉ khi `feature.pred.enabled = true`); không có tab Diễn biến (DEC-024, APR-002); header có nhãn "có thể trễ"; người dưới 16 tuổi chỉ đọc; không poll; trạng thái 13.5 | 13 |
| E.3.5 CHAT-01, CHAT-02 | Không có trạng thái theo tuổi | Trạng thái `chat.minor.not_available`, `chat.minor.disabled_by_guardian`, MINR-03 (13.5) | 13 |
| E.9.2 HM-CHAT-104 | Chấp nhận "nếu DM policy yêu cầu" | Luôn cần chấp nhận | 13 |
| §E.3.6 MATCH-02 | Tab Thống kê; "chuông theo dõi"; analytics chỉ `prediction_viewed` | Tab MVP: Bảng xếp hạng; Diễn biến, Đội hình [V1]; nhãn "Tỷ số có thể trễ", chip "Chờ xác nhận kết quả", dòng ghi nguồn; chuông [V1]; thêm `fixture_detail_viewed` | 14 |
| §E.9.3 HM-MATCH-101 | Thứ tự tab có "Thống kê" | Bảng xếp hạng; quyền theo `match.rights.display` ⊆ {fixtures, live, standings} | 14 |
| §E.9.3 HM-MATCH-103; §E.6 status chip | Bộ chip 6 trạng thái | Chip theo 14.4.1 | 14 |
| §E.9.3 HM-MATCH-105 | Chuông theo dõi trận thuộc MVP | [V1] (DEC-054) | 14 |
| §E.3.1 NAV-02 | API `GET /fixtures` cho widget | `GET /fixtures/featured` | 14 |
| E.3.6 PRED-04, PRED-05, PRED-03 | PRED-04 "Dis: scoring chưa bật"; PRED-05 tên "Luật chơi và tính điểm", API `GET /prediction/rules*` | PRED-04 có trạng thái "Đang chấm điểm" và "Chưa có mùa xếp hạng"; PRED-05 tên "Luật dự đoán và tính điểm", API `GET /prediction-rules/current`, nội dung theo 15.3 mục 39 | 15 |
| E.9.4 HM-PRED-106, HM-PRED-107 | Reveal một lần cho mỗi người dùng; "chỉ khi DEC-002 quy định void" | Một lần cho mỗi bản cài đặt (ASM-253); void theo DEC-026 đã chốt, hiển thị lý do | 15 |
| E.3.9 ADM-12 | "Super Admin + người duyệt"; chỉ rule và trạng thái chấm | Quyền và chức năng theo 15.5 và yêu cầu tới 19_ADM | 15 |
| E.3.7 AI-02 | "Tạo lại (nếu cho phép)" | Không có Tạo lại | 16 |
| E.3.7 AI-04 | "link mở trình duyệt trong app" cho mọi nguồn | Link chỉ khi tài liệu có `reference_url`, mở trình duyệt kèm cảnh báo rời app; nguồn tool hiện provider và giờ cập nhật | 16 |
| E.3.7 | Không có màn đồng ý AI | Thêm AI-06 (16.5) với ba bản theo `age_band`; người dưới 16 tuổi do phụ huynh đồng ý `ai_third_party_minor` ở MINR-01 (22 §22.8) | 16 |
| E.9.5 HM-AI-101, HM-AI-102 | "nếu Phụ lục I/F chọn streaming"; "Có citation ở MVP hay không theo Phụ lục H/I" | SSE theo đoạn là MVP; citation là MVP | 16 |
| §E.2 HM-NAV-011 | Nội dung tin trên push theo tùy chọn NOTI-02, mặc định bật, đổi theo nhóm tuổi | Push không bao giờ có nội dung tin; không tùy chọn xem trước; không mặc định theo tuổi | 17 |
| §E.3.8 NOTI-01 | Nhóm "Mới"/"Trước đó" | "Hôm nay"/"Trước đó" theo ngày giờ Việt Nam; sắp `(updated_at, id)`; chip theo 17.3.8 | 17 |
| §E.3.8 NOTI-02 | "theo dõi trận; giờ yên lặng; hiện nội dung tin trong push" | Chỉ 4 công tắc push (17.3.6), dòng safety và security luôn bật, trạng thái quyền OS | 17 |
| §E.3.8 NOTI-03 | API `POST /me/devices` | `PUT /me/push-tokens/{installation_id}` | 17 |
| §E.5 HM-UX-008 | Trigger: sau dự đoán đầu tiên, sau tin đầu tiên gửi hoặc nhận, khi bật theo dõi trận | Trigger theo 01 §1.6.3: gửi dự đoán, gửi tin nhắn, vào Match Room; cooldown 7 ngày, tối đa 3 lần | 17 |
| §E.9.7 HM-NOTI-102 | Giờ yên lặng ở MVP | [V1] | 17 |
| §E.9.3 HM-MATCH-105 | Chuông "Theo dõi trận" trong phạm vi DEC-054 | [V1]; MATCH-02 không có chuông ở MVP | 17 |
| E.3.4 MODR-01 | "8 lý do §6.3" | Hai bước, 16 nhóm ở 18.3.1 (gồm `child_safety`, APR-002); bước chọn tin và đồng ý cho DM; người dưới 18 tuổi thấy `child_safety` đầu tiên | 18 |
| E.3.4 MODR-02 | `GET /moderation/notices/{id}` | `GET /me/moderation-notices/{id}` | 18 |
| E.3.4 MODR-04 | API `GET /me` | `GET /me/moderation-status`; thêm biến thể `age_review_lock` theo 22.9 (có lối vào luồng phụ huynh khi nhóm nghi ngờ dưới 16 tuổi) | 18 |
| E.3.4 MODR-05 | Hiệu ứng "theo Phụ lục C/J" | Danh sách hiệu ứng ở 18.5, gồm cooldown 48 giờ | 18 |
| E.3.9 ADM-03…05 | Đặc tả rút gọn | Hành vi và API ở 18.3.5, 18.6; màn ở 19_ADM; thêm ADM-15, ADM-16, ADM-17 | 18 |
| E.3.9 ADM-06 | Không có khung phụ huynh | Khung "Phụ huynh và bảo vệ trẻ em" (19.5), lối đổi và hủy liên kết phụ huynh, kết luận xem xét tuổi | 19 |
| E.3.9 ADM-11 | Màn vận hành provider có hợp đồng (Sportmonks), đội hình, diễn biến; kết quả tự chốt khi hai provider khớp | Nguồn miễn phí football-data.org và API-Football, nhập tay; hàng chờ xác nhận kết quả là đường duy nhất để chốt; không đội hình, diễn biến (19.3.7) | 19 |
| E.3.9 ADM-02 | Không có khối trẻ em | Khối "Trẻ em và thời gian chơi" chỉ số gộp (P1–P3); khối Vận hành có hàng chờ xác nhận kết quả | 19 |
| E.3.9 ADM-01…ADM-14 | Danh mục màn và cột vai trò theo §16.1 cũ; ADM-14 Thanh toán; ADM-02 "ẩn khối payment" | Danh mục ADM-01…13, 15, 16, 17 ở 19.5 với quyền theo 19.3.2; ADM-14 bỏ; ADM-02 không có khối thanh toán, thêm khối ngưỡng pháp lý; ADM-09 không chỉ SA | 19 |
| E.3.9 ADM-07 | "Xem tin nhắn riêng phải nhập lý do" | Không xem tin nhắn riêng ngoài snapshot báo cáo (D4) | 19 |
| E.3.9 ADM-08 | "Super Admin + người duyệt" cho mọi cấu hình | Lớp `single`/`dual` và nhóm key theo C2–C3 | 19 |

---


Phụ lục E bổ sung lớp UX mà bản v2.0 còn thiếu để AI thiết kế, lập trình và kiểm thử mọi màn hình MVP mà không phải tự suy diễn: kiến trúc điều hướng, route/deep link, danh mục 82 màn hình (68 mobile + 14 admin web), trạng thái Home, onboarding, design system, copy deck và khoảng trống UX theo module.

#### E.0. Quy ước và phụ thuộc

- **Nhãn:** mọi quy tắc, giá trị và bảng trong phụ lục này là **[ĐÃ CHỐT]** trừ khi ghi **[ĐÃ CHỐT theo 02]** (kèm DEC-0xx ở Phần II) hoặc **[SỬA LỖI TÀI LIỆU]**. Không mục nào là ĐÃ CHỐT.
- **Mã màn:** giữ AUTH-01..03, COMM-01..03; mã mới `<MOD>-NN`; Home là NAV-02 (danh mục module không có HOME). MVP không có màn RDM, BADGE, ECON, CLUB, QUIZ.
- **Trạng thái** (chi tiết hóa §4.2): **L** skeleton · **E** trống + CTA · **Er** lỗi + retry an toàn · **Off** offline (E.9.8) · **PD** không có quyền/không tồn tại (một thông điệp chung) · **MP** chờ duyệt/bị từ chối · **Dis** disabled kèm lý do · **ST** dữ liệu cũ · **Q** quota/rate limit/slow mode · **FF** tính năng tắt.
- **API:** `*` = chưa có trong §18.3 (hơn 40 thao tác; Phụ lục F bổ sung inventory). **Event:** `+` = sự kiện mới (Phụ lục C/J hợp nhất từ điển); mọi màn phát `screen_viewed{screen_id}`+. **Quyền:** mọi màn yêu cầu đăng nhập trừ khi ghi "công khai" hoặc quyền riêng.
- **Phụ thuộc:** DEC-001, DEC-002, DEC-003, DEC-005, DEC-009, DEC-011, DEC-012; DEC-014..08; chính sách tuổi toàn app, DM policy, ma trận chặn (Phụ lục C/J); phạm vi Match Room (Phụ lục A); định nghĩa AI MVP (Phụ lục H/I).

#### E.1. Kiến trúc thông tin và điều hướng

##### E.1.1. Nội dung tab ở MVP [SỬA LỖI TÀI LIỆU]

Bảng §3 đưa vào tab MVP các mục thuộc V1 hoặc không có mô hình dữ liệu ("chủ đề" không có trong §17). Năm tab và thứ tự giữ nguyên (§3.1).

| Tab | Có ở MVP | Ẩn ở MVP bằng feature flag |
|---|---|---|
| Home | Match widget (E.4), "Đang thảo luận" (`home.highlights.count` bài), lối tắt Dự đoán và AI | Lối vào Match Room nếu ROOM thuộc V1 |
| Community | Segment **Bảng tin \| Tin nhắn** (DEC-016); filter Mới nhất / Đang thảo luận / Theo dõi | "chủ đề" (CR-007); "nhóm" kiểu Fan Squad (V1) |
| Match | Segment **Lịch & kết quả \| Xếp hạng dự đoán**; chi tiết trận; dự đoán | Match Room nếu Phụ lục A xếp V1 |
| AI | AI home, hội thoại, lịch sử | Premium |
| Profile | Hồ sơ, người theo dõi, dự đoán của tôi, cài đặt | Thành tích/badge, subscription (V1), My Old Trafford |

Không hiện lối vào, nhãn "Sắp ra mắt" hay placeholder cho tính năng chưa bật (Phụ lục K xác minh rủi ro App Review). "Xếp hạng dự đoán" (leaderboard §9.2) và "Bảng xếp hạng giải" (standings §8.1) là hai thuật ngữ riêng, không dùng chung từ.

##### E.1.2. Lối vào toàn cục — phương án khuyến nghị của DEC-016 [ĐÃ CHỐT theo 02]

| Thành phần | Vị trí | Badge |
|---|---|---|
| Tin nhắn (CHAT-01) | Segment thứ hai của tab Community (cùng trụ cột "Community & Chat", §1.2); nút "Nhắn tin" ở PROF-02 | Số hội thoại chưa đọc trên icon tab Community |
| Thông báo (NOTI-01) | Chuông bên phải app bar ở root Home, Community, Match | Số chưa đọc; ẩn khi bằng 0; vượt `ui.badge.max_display` hiện "99+" |
| Tìm kiếm (SRCH-01) | App bar Home và Community | — |
| Tạo bài (COMM-02) | Composer card + nút header COMM-01; ở segment Tin nhắn nút đổi thành "Tin nhắn mới" | — |
| Cài đặt (PROF-05) | Bánh răng ở PROF-01 | — |

##### E.1.3. Quy tắc điều hướng

| ID | Quy tắc |
|---|---|
| HM-NAV-001 | Tab bar hiện ở 5 root và danh sách cấp 1; ẩn ở CHAT-02, COMM-02, AI-02 khi bàn phím mở, COMM-05, onboarding, NAV-03/04. |
| HM-NAV-002 | Mỗi tab giữ stack riêng; chạm lại tab đang chọn: cuộn lên đầu, chạm lần nữa: về root. |
| HM-NAV-003 | Android back: pop stack; root tab khác → Home; ở Home → thoát. Rời màn soạn có dữ liệu chưa lưu phải hỏi "Bỏ bản nháp?". |
| HM-NAV-004 | Bottom sheet cho tác vụ ngắn (báo cáo, chặn, dự đoán, nguồn AI, xác nhận), đóng được bằng vuốt xuống, nút Đóng, back; màn đầy đủ cho soạn bài và hội thoại. |
| HM-NAV-005 | Nếu có web người dùng (DEC-014): < 600 dp bottom nav; 600–1023 dp navigation rail; ≥ 1024 dp sidebar, nội dung tối đa `ui.content.max_width_dp`. Admin web luôn dùng sidebar. |

#### E.2. Route và deep link

Scheme `hangmu://` và Universal Links/App Links trên `https://{APP_DOMAIN}` (tên miền chưa chọn; Phụ lục K rà soát tên). Mọi route yêu cầu đăng nhập trừ `/legal/*`, `/auth/*` (ASM-007).

| Path | Màn | Server kiểm tra khi mở | Fallback |
|---|---|---|---|
| `/` · `/community` | NAV-02 · COMM-01 | Phiên hợp lệ | AUTH-01, lưu route chờ |
| `/post/{post_id}` | COMM-03 | Bài published hoặc người xem là tác giả; không quan hệ chặn | NAV-06 |
| `/post/{post_id}/c/{comment_id}` | COMM-04, cuộn tới bình luận | Như trên + bình luận còn hiển thị | COMM-03 |
| `/u/{user_id}` | PROF-02 (chính mình → PROF-01) | Không chặn; tài khoản active | NAV-06 |
| `/messages` · `/messages/{conversation_id}` | CHAT-01 · CHAT-02 | Là thành viên | NAV-06 |
| `/matches` · `/match/{fixture_id}` | MATCH-01 · MATCH-02 | Fixture tồn tại | NAV-06 |
| `/match/{fixture_id}/predict` | MATCH-02 + mở PRED-01 | Còn mở, rule đã công bố | MATCH-02 trạng thái khóa/Dis |
| `/match/{fixture_id}/room` | ROOM-01 | Flag ROOM bật | MATCH-02 |
| `/leaderboard/{scope}` · `/predictions/me` | PRED-04 · PRED-03 | Scope đang bật | Scope mặc định |
| `/ai` · `/ai/{conversation_id}` | AI-01 · AI-02 | Chủ hội thoại | AI-01 |
| `/notifications` · `/search?q=` | NOTI-01 · SRCH-02 | q được làm sạch | SRCH-01 |
| `/settings[/notifications\|/privacy\|/sessions]` | PROF-05 · NOTI-02 · PRIV-01 · AUTH-11 | — | PROF-05 |
| `/moderation/{notice_id}` | MODR-02 | Là người bị xử lý | NAV-06 |
| `/legal/{terms\|privacy\|guidelines}` | LEGAL-01 | Công khai | — |
| `/auth/reset?token=` | AUTH-07 | Chỉ khi DEC-001 dùng link đặt lại | AUTH-06 |

| ID | Quy tắc |
|---|---|
| HM-NAV-006 | Mở link luôn gọi API xác thực lại quyền (§15); không hiển thị dữ liệu lấy từ payload notification. |
| HM-NAV-007 | Chưa đăng nhập → AUTH-01; đăng nhập xong mở lại route chờ nếu chưa quá `deeplink.pending_route_ttl_minutes`. |
| HM-NAV-008 [SỬA LỖI TÀI LIỆU] | §3.1 đòi "hiển thị lý do" khi không có quyền, §4.2 cấm "lộ dữ liệu". Thống nhất: không tồn tại, bị chặn, riêng tư, đã gỡ dùng chung thông điệp NAV-06; chỉ nêu lý do khi lý do thuộc về chính người xem (chưa đăng nhập, app cũ, tài khoản bị hạn chế, tính năng tắt). |
| HM-NAV-009 | Deep link không tự thực hiện hành động ghi (theo dõi, vào nhóm, gửi dự đoán, chấp nhận lời mời); luôn mở màn có nút xác nhận. |
| HM-NAV-010 | Validate tham số (UUID, enum); path lạ → NAV-02. |
| HM-NAV-011 | Push payload chỉ chứa route, ID, loại; nội dung tin nhắn trên push theo tùy chọn ở NOTI-02 (mặc định bật; Phụ lục C/J có thể đổi mặc định theo nhóm tuổi). |

#### E.3. Danh mục màn hình MVP

##### E.3.0. Quy tắc chung

| ID | Quy tắc |
|---|---|
| HM-UX-001 | Mọi màn có L, Er, Off (§4.2); cột "Trạng thái" chỉ ghi trạng thái đặc thù. |
| HM-UX-002 | Skeleton quá `ui.loading.slow_notice_seconds` thì thêm "Mạng chậm, vẫn đang tải…" và "Thử lại"; không spinner vô hạn. |
| HM-UX-003 | Optimistic UI chỉ cho Thích, theo dõi, gửi tin nhắn (có trạng thái sending); không cho dự đoán, báo cáo, chặn, xóa, quyền riêng tư (§4.2). |
| HM-UX-004 | "Thử lại" chỉ có ở thao tác đọc hoặc ghi có Idempotency-Key (§4.2, §18.2). |
| HM-UX-005 | Hành động phá hủy (xóa bài, rời nhóm, chặn, xóa lịch sử AI, xóa tài khoản) dùng sheet xác nhận nêu hậu quả. |

##### E.3.1. Khởi động, Home, hệ thống (NAV)

| ID | Màn — mục tiêu | Vào → Ra | Vùng, component, hành động | API | Trạng thái | Event |
|---|---|---|---|---|---|---|
| NAV-01 | Khởi động (công khai) | Mở app → NAV-02/03/04, AUTH-01, LEGAL-03 | Wordmark; quá `app.bootstrap.timeout_seconds` → Er | GET /app/config* (min version, flags, giới hạn upload); POST /auth/refresh | Off: có phiên + cache → NAV-02 offline | app_opened+ |
| NAV-02 | Home | Tab → MATCH-02, PRED-01, COMM-03, AI-02, NOTI-01, SRCH-01 | App bar (wordmark, Tìm kiếm, Chuông); Match widget; Đang thảo luận; thẻ AI 3 câu gợi ý | GET /fixtures; GET /feed?filter=trending; GET /fixtures/{id}/prediction | E.4; Er từng khối; ST | home_cta_tapped+ |
| NAV-03 | Cập nhật bắt buộc (công khai) | NAV-01 khi bản cài < `app.min_supported_version` | "Cập nhật" mở store; không đóng được | /app/config* | — | force_update_shown+ |
| NAV-04 | Bảo trì (công khai) | API trả mã bảo trì (Phụ lục F) | Giờ dự kiến nếu có; "Thử lại" | /app/config* | — | maintenance_shown+ |
| NAV-05 | Banner offline toàn cục | Mất mạng | Dưới app bar, tự ẩn khi có mạng | — | Off | — |
| NAV-06 | Không mở được nội dung | Deep link, push | Thông điệp chung (HM-NAV-008), biến thể "Tính năng chưa khả dụng"; "Về trang chủ"; LEGAL-02 | — | PD, FF | deeplink_failed+ |

##### E.3.2. Xác thực và tài khoản (AUTH)

| ID | Màn — mục tiêu | Vào → Ra | Vùng, component, hành động | API | Trạng thái | Event |
|---|---|---|---|---|---|---|
| AUTH-01 | Welcome §5.2 (công khai) | → AUTH-02, AUTH-04 | Bổ sung: không chế độ khách (ASM-007) | — | — | signup_started |
| AUTH-02 | Đăng ký §5.2, theo DEC-001 (công khai) | AUTH-01 → AUTH-05 | Quy tắc mật khẩu hiện trước khi nhập; "Tiếp tục" Dis kèm lý do | POST /auth/register | Q (CAPTCHA §5.3) | signup_started |
| AUTH-03 | Thiết lập hồ sơ §5.2 | AUTH-09 → NAV-02 | Kiểm tra nickname khi rời ô (DEC-053); trường tùy chọn có "Bỏ qua" | PATCH /me; POST /uploads/presign* | MP (avatar, theo Phụ lục C/J) | profile_completed |
| AUTH-04 | Đăng nhập (công khai) | AUTH-01 → NAV-02, AUTH-05/06 | Theo DEC-001; social nếu bật; "Quên mật khẩu?"; một thông báo lỗi chung cho sai định danh/mật khẩu (§5.2) | POST /auth/login | Q | login_completed+ |
| AUTH-05 | Nhập OTP (công khai) | AUTH-02/04/06 → bước tiếp | Autofill one-time code (iOS), SMS Retriever/User Consent (Android) nếu dùng SMS; đếm ngược gửi lại; "Đổi email/SĐT" | POST /auth/otp/verify*, /auth/otp/resend* | Er: sai, hết hạn, quá số lần; Q | otp_requested+, otp_verified+ |
| AUTH-06 | Quên mật khẩu (công khai; chỉ khi có mật khẩu) | AUTH-04 → AUTH-05/07 | Luôn cùng một thông báo dù tài khoản có tồn tại hay không | POST /auth/password/forgot* | Q | password_reset_requested+ |
| AUTH-07 | Đặt mật khẩu mới (token đặt lại) | AUTH-05, link → AUTH-04 | Thành công → thu hồi mọi phiên khác (§5.3) | POST /auth/password/reset* | Er: token hết hạn | password_reset_completed+ |
| AUTH-08 | Ngày sinh (chỉ khi chính sách tuổi toàn app của Phụ lục C/J yêu cầu) | AUTH-05 → AUTH-09 | Bộ chọn ngày trung tính, không gợi ý ngưỡng tuổi; một dòng lý do thu thập; không sửa tự do sau khi lưu | PATCH /me (§17 thiếu trường DOB) | Không đủ điều kiện: thông điệp trung tính (Phụ lục C/J) | age_gate_completed+ |
| AUTH-09 | Đồng ý Điều khoản & Quy tắc cộng đồng | AUTH-05/08 → AUTH-03 | Tóm tắt 3–5 quy tắc; link LEGAL-01; checkbox không tick sẵn; ghi user_consents | POST /me/consents* | — | signup_completed, terms_accepted+ |
| AUTH-10 | Tài khoản | PROF-05 → AUTH-07/11/12 | Email/SĐT che một phần; đổi mật khẩu; tài khoản liên kết | GET /me | — | — |
| AUTH-11 | Phiên và thiết bị | AUTH-10 | Thiết bị, OS, lần hoạt động cuối (không vị trí); đăng xuất một/tất cả thiết bị khác (AC 13) | GET /me/sessions*; DELETE /me/sessions/{id}* | — | session_revoked+ |
| AUTH-12 | Xóa tài khoản (xác thực lại) | AUTH-10 → AUTH-01 | Hậu quả và thời hạn (Phụ lục C/J/K, DEC-012); nút phá hủy | DELETE /me* | — | account_delete_requested+ |

##### E.3.3. Hồ sơ, quyền riêng tư, pháp lý (PROF, PRIV, LEGAL)

| ID | Màn — mục tiêu | Vào → Ra | Vùng, component, hành động | API | Trạng thái | Event |
|---|---|---|---|---|---|---|
| PROF-01 | Hồ sơ của tôi (tab Profile) | Tab → PROF-03/04/05, PRED-03 | Header (avatar, nickname, bio, fan since, sở thích); số bài, followers, following, thống kê dự đoán; bài của tôi (nhãn MP chỉ mình thấy) | GET /me; GET /users/{id}/posts* | E + CTA đăng bài | profile_viewed+ |
| PROF-02 | Hồ sơ người khác | Avatar, mention, tìm kiếm, link → CHAT-02, MODR-01/05 | Trường theo DEC-005; Theo dõi; Nhắn tin (DM policy Phụ lục C/J); menu Báo cáo, Chặn | GET /users/{id}; POST/DELETE /users/{id}/follow* | PD → NAV-06 | profile_viewed+, follow_created+ |
| PROF-03 | Sửa hồ sơ | PROF-01 | Trường AUTH-03 + mức hiển thị cạnh từng trường | PATCH /me | MP (avatar) | profile_updated+ |
| PROF-04 | Followers / Following | PROF-01/02 → PROF-02 | Hai tab; hàng có nút theo dõi | GET /users/{id}/followers*, /following* | E; PD | — |
| PROF-05 | Cài đặt | PROF-01 | Tài khoản, Quyền riêng tư, Thông báo, Giao diện & ngôn ngữ, Pháp lý, Trợ giúp & liên hệ (≤ 2 chạm từ PROF-01, §20), Đăng xuất, phiên bản | — | — | — |
| PROF-06 | Giao diện & ngôn ngữ | PROF-05 | Theme (nếu DEC-052 chọn hai theme); ngôn ngữ chỉ hiện "Tiếng Việt" (ASM-006) | Cục bộ | — | theme_changed+ |
| PRIV-01 | Quyền riêng tư | PROF-05 → PRIV-02/03/04 | Mức hiển thị từng trường (E.9.6); ai được nhắn (Phụ lục C/J); ẩn thống kê dự đoán | PATCH /me | — | privacy_updated+ |
| PRIV-02 | Đã chặn | PRIV-01 | "Bỏ chặn" có xác nhận | GET /me/blocks*; POST /users/{id}/unblock | E | block_removed+ |
| PRIV-03 | Quản lý đồng ý | PRIV-01 | Loại, phiên bản, ngày; rút lại nếu loại cho phép (DEC-012) | GET/DELETE /me/consents* | — | consent_withdrawn+ |
| PRIV-04 | Yêu cầu bản sao dữ liệu §19 (xác thực lại) | PRIV-01 | Nội dung bản sao, thời hạn (Phụ lục K), trạng thái | POST /me/data-export* | Đang xử lý | data_export_requested+ |
| LEGAL-01 | Văn bản pháp lý (công khai) | AUTH-01/09, PROF-05 | Điều khoản, Quyền riêng tư, Quy tắc cộng đồng; phiên bản, ngày hiệu lực | GET /legal/{doc}* | Off: bản cache | — |
| LEGAL-02 | Trợ giúp & liên hệ (công khai) | PROF-05, NAV-06, màn lỗi | Kênh liên hệ (§20); "Sao chép mã hỗ trợ" (request_id) | — | — | support_contact_opened+ |
| LEGAL-03 | Đồng ý điều khoản mới (modal) | NAV-01 khi có version mới | Tóm tắt thay đổi, "Đồng ý"; có chặn dùng app hay không theo Phụ lục K | POST /me/consents* | — | terms_accepted+ |

##### E.3.4. Cộng đồng và kiểm duyệt phía người dùng (COMM, MODR)

| ID | Màn — mục tiêu | Vào → Ra | Vùng, component, hành động | API | Trạng thái | Event |
|---|---|---|---|---|---|---|
| COMM-01 | Feed §6.1 | Segment Bảng tin → COMM-02/03, PROF-02, SRCH-01 | Bổ sung: segment, chuông; card theo E.9.1 | GET /feed?filter= | E riêng từng filter | feed_viewed |
| COMM-02 | Tạo/sửa bài §6.1 | COMM-01 → COMM-03 | Bộ đếm khi gần `comm.post.max_chars`; media (DEC-017) có tiến độ từng tệp; HM-COMM-109 | POST /posts; PATCH /posts/{id}*; POST /uploads/presign* | uploading; MP; Off: giữ draft | post_created, post_edited+ |
| COMM-03 | Chi tiết bài §6.1 | Card, link → COMM-04, PROF-02, MODR-01/05 | Bình luận cấp 1 theo cursor; composer dính đáy | GET /posts/{id}; GET/POST /posts/{id}/comments; PUT/DELETE reaction | E; PD; MP (tác giả) | comment_created, reaction_added |
| COMM-04 | Luồng trả lời | "Xem {n} câu trả lời" | Bình luận gốc + trả lời (HM-COMM-106) | GET /comments/{id}/replies* | PD | — |
| COMM-05 | Xem ảnh toàn màn hình | Chạm ảnh | Vuốt, pinch zoom, vuốt xuống để đóng | CDN | Er | — |
| MODR-01 | Báo cáo (sheet) | Menu bài, bình luận, hồ sơ, tin nhắn, nhóm | 8 lý do §6.3 → mô tả tùy chọn → xác nhận + gợi ý chặn | POST /reports | Trùng: "Bạn đã báo cáo nội dung này" | report_submitted |
| MODR-02 | Thông báo xử lý vi phạm (người bị xử lý) | NOTI-01, link → MODR-03 | Trích đoạn, hành động, lý do (reason code → copy), thời hạn, "Khiếu nại" | GET /moderation/notices/{id}* | PD | moderation_notice_viewed+ |
| MODR-03 | Khiếu nại (người bị xử lý) | MODR-02/04 | Giải thích bắt buộc; một lần mỗi quyết định; trạng thái đã gửi/đang xem xét/giữ nguyên/đã khôi phục | POST /appeals*; GET /appeals/{id}* | Dis: hết hạn (Phụ lục C/J) | appeal_submitted+ |
| MODR-04 | Tài khoản bị hạn chế/tạm khóa §5.3 | API trả restricted/suspended | Restricted: banner, nút ghi Dis kèm lý do. Suspended: chặn toàn app, lý do, thời hạn, Khiếu nại, Đăng xuất, LEGAL-02 | GET /me | — | account_status_viewed+ |
| MODR-05 | Chặn (sheet) | Menu PROF-02, COMM-03, CHAT-02 | Liệt kê hiệu ứng theo ma trận chặn (Phụ lục C/J); "Chặn"/"Hủy" | POST /users/{id}/block | — | block_created |

##### E.3.5. Chat và Match Room (CHAT, ROOM)

| ID | Màn — mục tiêu | Vào → Ra | Vùng, component, hành động | API | Trạng thái | Event |
|---|---|---|---|---|---|---|
| CHAT-01 | Danh sách hội thoại §7.1 | Segment Tin nhắn → CHAT-02/03/07 | Bổ sung: mục "Lời mời" nếu DM policy có | GET /conversations | E | — |
| CHAT-02 | Hội thoại 1:1/nhóm §7.1 (thành viên) | CHAT-01, PROF-02, push → CHAT-04 | Tin nhóm theo ngày; dải "Tin nhắn mới"; bubble sending/sent/failed; bộ đếm ký tự; nút "{n} tin mới" | GET /conversations/{id}/messages; POST /messages; WS message.* | Off: queue (E.9.8); Q; Dis: bị chặn/mất quyền → composer thay bằng thông điệp | message_sent |
| CHAT-03 | Tạo hội thoại | CHAT-01 → CHAT-02 | Chọn người được phép nhắn; 1 người → mở 1:1 sẵn có hoặc tạo; ≥ 2 → đặt tên nhóm | GET /users?q=*; POST /conversations | E | conversation_started, group_created+ |
| CHAT-04 | Thông tin nhóm §7.2 | CHAT-02 → CHAT-05/06, MODR-01 | Mô tả, quy tắc, số thành viên; Tắt thông báo (`chat.mute.options`); Rời nhóm; Báo cáo nhóm | GET /conversations/{id}* | PD | — |
| CHAT-05 | Thành viên, mời | CHAT-04 | Theo vai trò; owner/admin: Mời, Gỡ, cấp/thu admin | GET/POST/DELETE /conversations/{id}/members* | Dis: đạt `chat.group.max_members` | member_invited+, member_removed+ |
| CHAT-06 | Cài đặt nhóm (owner/admin) | CHAT-04 | Sửa tên, ảnh, mô tả, quy tắc | PATCH /conversations/{id}* | MP (ảnh, theo Phụ lục C/J) | group_updated+ |
| CHAT-07 | Lời mời/yêu cầu tin nhắn (chỉ khi DM policy có) | CHAT-01 | Chấp nhận, Từ chối, Chặn, Báo cáo; người gửi không biết bị từ chối | Theo Phụ lục C/J* | E | message_request_actioned+ |
| ROOM-01 | Match Room §7.3 — MVP hay V1 chờ Phụ lục A | MATCH-02, NAV-02 (H2) | Header trận; tab Chat, Dự đoán, Diễn biến; thời gian chờ slow mode; "Poll" chưa có đặc tả (không bảng, không API) → chỉ dựng lối tắt Dự đoán | WS room.event, message.* | Q; ST; FF | room_joined |

##### E.3.6. Trận đấu và dự đoán (MATCH, PRED)

| ID | Màn — mục tiêu | Vào → Ra | Vùng, component, hành động | API | Trạng thái | Event |
|---|---|---|---|---|---|---|
| MATCH-01 | Lịch & kết quả §8.1 | Tab Match → MATCH-02 | Một danh sách theo ngày, tự cuộn tới "Hôm nay"; hàng: đội, giờ, giải, chip trạng thái | GET /fixtures | E "Chưa có lịch thi đấu từ nguồn dữ liệu"; ST | fixture_list_viewed+ |
| MATCH-02 | Chi tiết trận §8.1 | MATCH-01, NAV-02, push → PRED-01, ROOM-01 | Header: tỷ số, trạng thái, phút (nếu nguồn có), "Cập nhật lúc"; thẻ dự đoán; tab theo HM-MATCH-101; chuông theo dõi | GET /fixtures/{id}; GET /fixtures/{id}/prediction | ST; "Chưa có dữ liệu" theo tab | prediction_viewed |
| PRED-01 | Nhập/sửa dự đoán (sheet) | Thẻ dự đoán → PRED-02 | 2 stepper; mốc khóa + đếm ngược; link PRED-05; `pred.disclaimer`; "Xác nhận" | PUT /fixtures/{id}/prediction (Idempotency-Key) | Dis: rule chưa công bố, đã khóa, hoãn/hủy; Off | prediction_submitted, prediction_edited+ |
| PRED-02 | Đã lưu (trạng thái của sheet) | PRED-01 → MATCH-02 | Tỷ số đã lưu; "Đã lưu lúc {HH:mm:ss}" giờ server; "Sửa" tới mốc khóa | — | — | — |
| PRED-03 | Dự đoán của tôi | PROF-01, PRED-04 → MATCH-02 | Đang mở, Đã khóa, Đã chấm (điểm + rule_version), Bị hủy | GET /me/predictions* | E + CTA trận sắp tới | — |
| PRED-04 | Xếp hạng dự đoán §9.2 | Tab Match, NAV-02 (H3) → PRED-03, PROF-02 | Segment theo scope được bật; hạng, nickname, điểm; dòng "Bạn" ghim đáy; tie-break | GET /leaderboards?scope= | Dis: scoring chưa bật | leaderboard_viewed+ |
| PRED-05 | Luật chơi và tính điểm | PRED-01/04 | rule_version hiện hành, tie-break, hoãn/hủy, tuyên bố không cá cược | GET /prediction/rules* | E "Luật tính điểm chưa được công bố" | — |
| PRED-06 | Reveal kết quả (overlay) | Lần đầu mở trận đã chấm, push kết quả | Tỷ số thật cạnh dự đoán, điểm, CTA PRED-04 | GET /fixtures/{id}/prediction | Reduced motion: hiện ngay | result_viewed+ |

##### E.3.7. AI Manucian (AI)

| ID | Màn — mục tiêu | Vào → Ra | Vùng, component, hành động | API | Trạng thái | Event |
|---|---|---|---|---|---|---|
| AI-01 | AI home §10.2 | Tab AI → AI-02/03 | `ai.disclaimer`; `ai.suggested_prompts.count` câu gợi ý do admin cấu hình (ADM-08); "Tiếp tục cuộc trò chuyện gần nhất"; quota meter; ô nhập | GET /ai/usage | Q; FF | — |
| AI-02 | Hội thoại AI (chủ hội thoại) | AI-01/03 → AI-04/05 | Đang tìm nguồn → đang trả lời → xong; "Dừng"; nguồn, nhãn cập nhật, Sao chép, Tạo lại (nếu cho phép), Hữu ích/Không, Báo cáo; bộ đếm gần `ai.input.max_chars` | POST /ai/conversations/{id}/messages | Q; không có nguồn; từ chối an toàn; Er giữ câu hỏi | ai_question_sent, ai_answer_completed |
| AI-03 | Lịch sử | AI-01 → AI-02 | Câu hỏi đầu + ngày; xóa từng hoặc toàn bộ (§10.3 bước 42) | GET /ai/conversations*; DELETE /ai/conversations/{id}* | E | ai_history_deleted+ |
| AI-04 | Nguồn (sheet) | Chip nguồn | Tiêu đề, nhà xuất bản, ngày đăng, link mở trình duyệt trong app | Trong response | — | citation_opened |
| AI-05 | Báo cáo câu trả lời (sheet) | Menu câu trả lời | Sai sự thật, thiếu/sai nguồn, không phù hợp, khác + mô tả | POST /ai/messages/{id}/feedback* | — | answer_reported |

##### E.3.8. Thông báo và tìm kiếm (NOTI, SRCH)

| ID | Màn — mục tiêu | Vào → Ra | Vùng, component, hành động | API | Trạng thái | Event |
|---|---|---|---|---|---|---|
| NOTI-01 | Trung tâm thông báo | Chuông → route của thông báo | "Mới"/"Trước đó"; chip lọc loại có ở MVP (DEC-054); gom (HM-NOTI-101); "Đánh dấu tất cả đã đọc" | GET /notifications; PATCH /notifications/{id}/read; POST /notifications/read-all* | E "Chưa có thông báo" | notification_opened+ |
| NOTI-02 | Cài đặt thông báo | PROF-05, NOTI-04 | Công tắc nhóm §15; theo dõi trận; giờ yên lặng; hiện nội dung tin trong push; trạng thái quyền OS | GET/PUT /me/notification-preferences* | — | noti_pref_changed+ |
| NOTI-03 | Priming push (sheet) | Trigger HM-UX-008 | Lợi ích theo ngữ cảnh; "Bật thông báo" mới gọi hộp thoại OS; "Để sau" | POST /me/devices* | — | push_prompt_shown+, push_permission_result+ |
| NOTI-04 | Banner quyền OS bị tắt | NOTI-01/02 | "Mở Cài đặt hệ thống"; không gọi lại hộp thoại OS | — | — | — |
| SRCH-01 | Tìm kiếm | NAV-02, COMM-01 → SRCH-02 | Ô nhập tự focus; tối thiểu `search.query.min_chars`; tìm gần đây cục bộ (≤ `search.recent.max_items`, xóa được) | — | E | — |
| SRCH-02 | Kết quả | SRCH-01 → COMM-03, PROF-02 | Tab theo DEC-054; không phân biệt dấu; loại nội dung chưa duyệt, đã gỡ, người có quan hệ chặn | GET /search?q=&type=* | E "Không tìm thấy kết quả cho “{q}”" | search_submitted+ |

##### E.3.9. Admin web (ADM)

Mọi màn admin: kiểm tra quyền server-side và ghi audit (actor, target, reason, thời gian, correlation ID — §16, Prompt 13).

| ID | Màn | Nội dung, hành động | Vai trò (§16.1) |
|---|---|---|---|
| ADM-01 | Đăng nhập + MFA (§20) | Tài khoản nhân sự tách khỏi tài khoản app | Mọi nhân sự |
| ADM-02 | Dashboard §16.2 | Backlog theo severity, tuổi case cũ nhất, active users (aggregate), health, failed jobs; ẩn khối payment tới khi có monetization | Theo vai trò |
| ADM-03 | Report queue | Lọc severity/type/age/trạng thái; sắp theo priority; nhận case | Content Moderator, Community Manager |
| ADM-04 | Case detail | Ngữ cảnh, lịch sử vi phạm, action + reason code bắt buộc, ghi chú nội bộ; khóa case đang có người xử lý | Content Moderator |
| ADM-05 | Kháng nghị | Người xử lý khác người ra quyết định gốc | Moderator được chỉ định |
| ADM-06 | User detail §16.2 | Trạng thái, hành động an toàn, số report, revoke session | Support (chỉ đọc), Moderator |
| ADM-07 | Content detail §16.2 | Xem tin nhắn riêng phải nhập lý do và được audit | Content Moderator |
| ADM-08 | Cấu hình §16.2 | Flags, scoring, quota, rate limit, câu gợi ý AI, danh sách từ khóa (Phụ lục C/J); đề xuất → duyệt → áp dụng | Super Admin + người duyệt |
| ADM-09 | Audit log | Lọc actor/target/action/thời gian; chỉ đọc | Super Admin |
| ADM-10 | Nhân sự, vai trò | Mời, gán, thu hồi; không tự cấp quyền cho chính mình (§0.2 luật 7) | Super Admin |
| ADM-11 | Dữ liệu trận, job | Trạng thái đồng bộ provider theo fixture, lần đồng bộ cuối, DLQ, chạy lại job | Super Admin, vận hành |
| ADM-12 | Vận hành Prediction | Rule version nháp/đã công bố; trạng thái chấm điểm; không sửa điểm tay | Super Admin + người duyệt |
| ADM-13 | Phản hồi AI | answer_reported + conversation/message reference (§10.5 AC 46) | Vai trò được chỉ định |
| ADM-14 | Thanh toán §16.2 — ngoài MVP | Chỉ dựng khi monetization được duyệt | Finance Operator |

#### E.4. Trạng thái Home (NAV-02)

Ưu tiên của Match widget: đang diễn ra → kết thúc trong `home.post_match_window_hours` → trận kế tiếp có lịch → không có trận. Widget chỉ dùng dữ liệu provider, không render đội, giờ, số liệu không đến từ API (§0.2 luật 3, §8.1).

| Mã | Điều kiện | Match widget | Khối khác / CTA |
|---|---|---|---|
| H1 Trước trận | Có trận kế tiếp | Đội, giải, giờ; trong `ui.countdown.threshold_hours` thì đếm ngược. Chưa dự đoán → "Dự đoán ngay"; đã dự đoán → "Bạn dự đoán {h}–{a} · Sửa"; rule chưa công bố → Dis (HM-PRED-101) | Đang thảo luận; thẻ AI |
| H2 Trong trận | live/halftime | Tỷ số; chip "TRỰC TIẾP"/"NGHỈ GIỮA HIỆP"; sự kiện mới nhất nếu provider có; dự đoán ở trạng thái khóa | "Xem diễn biến"; "Vào phòng trận" chỉ khi ROOM bật |
| H3 Sau trận | finished trong cửa sổ | Tỷ số cuối; "Đang chấm điểm" hoặc kết quả + điểm (PRED-06) | "Xem xếp hạng dự đoán" |
| H4 Không có trận | Provider không có trận tương lai | Kết quả gần nhất (nếu có) + "Chưa có lịch trận tiếp theo từ nguồn dữ liệu" | Thẻ AI; xếp hạng mùa |
| H5 Hoãn/hủy | postponed/cancelled | Chip "Hoãn"/"Hủy"; không đếm ngược; không hiện giờ cũ như giờ thi đấu (AC 27) | Trạng thái dự đoán theo HM-PRED-107 |
| H6 Dữ liệu cũ | Đồng bộ thành công cuối vượt ngưỡng `match.stale.*` | Giữ giá trị cuối + "Cập nhật lúc {HH:mm} · có thể chậm"; không tự suy trạng thái theo đồng hồ | — |
| H7 Người mới | Chưa theo dõi ai, hồ sơ thiếu | Như H1–H6 | "Đang thảo luận" toàn cộng đồng; thẻ "Hoàn thiện hồ sơ" (đóng được, không hiện lại); cộng đồng chưa có bài → E "Hãy mở màn cuộc thảo luận đầu tiên" + CTA COMM-02 |
| H8 Offline | Không có mạng | Cache + nhãn thời điểm | CTA ghi Dis kèm lý do |

- AC-NAV-01: Given fixture status = postponed, When mở NAV-02, Then widget không đếm ngược và hiện chip "Hoãn".
- AC-NAV-02: Given provider không trả trận tương lai, When mở NAV-02, Then widget ở H4 và không có tên đội hay giờ nào không đến từ API.
- AC-NAV-03: Given lần đồng bộ cuối vượt ngưỡng ST, When mở NAV-02 hoặc MATCH-02, Then hiện thời điểm cập nhật và status hiển thị không đổi so với dữ liệu cuối.

#### E.5. Onboarding

| Bước | Màn | Bắt buộc | Ghi chú |
|---|---|---|---|
| 1 | AUTH-01 | — | Không xin quyền OS |
| 2 | AUTH-02 hoặc social | Có | DEC-001; social bỏ qua bước 2–3 |
| 3 | AUTH-05 | Nếu dùng OTP | — |
| 4 | AUTH-08 | Có điều kiện | Có hay không và ngưỡng do chính sách tuổi toàn app (Phụ lục C/J); nếu có thì đứng trước mọi bước thu thập dữ liệu hồ sơ |
| 5 | AUTH-09 | Có | Consent có version (§20) |
| 6 | AUTH-03 | Chỉ nickname | Trường khác có "Bỏ qua" (§5.2) |
| 7 | NAV-02 | — | Trạng thái H7 |

| ID | Quy tắc |
|---|---|
| HM-UX-006 | App bị tắt giữa chừng thì lần mở sau về bước bắt buộc đầu tiên chưa xong, xác định từ trạng thái server (status, consent, nickname), không từ cờ cục bộ. |
| HM-UX-007 | Không xin quyền thông báo, ảnh, vị trí trong onboarding; quyền ảnh chỉ xin khi chọn avatar hoặc ảnh bài viết; không xin quyền danh bạ. |
| HM-UX-008 | Xin push qua NOTI-03 ở một trong ba thời điểm: sau dự đoán đầu tiên, sau tin nhắn đầu tiên gửi hoặc nhận, khi bật theo dõi trận. "Để sau" → không hỏi lại trong `noti.push.prime_cooldown_days`; tối đa `noti.push.prime_max_attempts` lần. Android dưới 13 không có hộp thoại OS, vẫn dùng NOTI-02. |

- AC-UX-01: Luồng email/SĐT từ AUTH-01 tới NAV-02 có tối đa 5 màn bắt buộc khi AUTH-08 không áp dụng (đo bằng E2E).
- AC-UX-02: Given chưa tick đồng ý ở AUTH-09, When nhấn tiếp tục, Then không qua được bước và tài khoản không chuyển sang active.

#### E.6. Design system

| Hạng mục | Đề xuất | Kiểm tra trước khi chốt |
|---|---|---|
| Theme | DEC-052 [ĐÃ CHỐT theo 02]; token semantic từ đầu để thêm theme không sửa component | — |
| Màu | `color.bg.base/raised`, `color.surface.card`, `color.text.primary/secondary/disabled/inverse`, `color.brand.primary/on_primary`, `color.status.live/success/warning/error/info`, `color.border.subtle/strong`, `color.focus`. Đỏ đậm (§4.1) làm nền nút với chữ trắng; chữ/icon đỏ trên nền tối dùng token sáng hơn. Không sao chép bảng màu, sọc, họa tiết áo đấu chính thức (DEC-011) | Ghi tỷ lệ tương phản trong file token: chữ ≥ 4.5:1; chữ lớn, icon, viền điều khiển ≥ 3:1 (WCAG 1.4.3, 1.4.11) |
| Font | (a) Be Vietnam Pro, (b) Inter, (c) font hệ thống SF Pro/Roboto; mặc định đề xuất (a) | Đủ glyph dấu chồng (chuỗi test "Ẳ Ẵ Ặ Ỗ ỗ Ữ ữ Ỹ Đ đ"); có OpenType `tnum` cho tỷ số (§4.1); giấy phép cho nhúng app (kiểm tra trên trang phân phối). Thiếu `tnum` thì dùng (b) cho số liệu |
| Typography | `font.size` 12/14/16/20/24/32, `font.size.score` 40; body 16; line-height ≥ 1.4 để không cắt dấu; vùng chữ không đặt chiều cao cố định | Golden test ở text scale 1.0/1.5/`ui.text_scale.max_supported` |
| Spacing, radius | `space.1`…`space.12` bội số 4 pt (§4.1); `radius.sm/md/lg` = 8/12/16, `radius.full` | — |
| Icon | Một bộ duy nhất: Material Symbols, Lucide hoặc Phosphor; icon bóng đá vẽ mới cùng độ dày nét | Xác minh giấy phép khi chọn, lưu vào thư mục licenses |
| Minh họa | Nguyên bản, phẳng hai tông: bóng, khán đài, khăn, cờ cổ động; không crest, hình quỷ/đinh ba, cầu thủ thật, sân nhận diện được, áo đấu chính thức | Legal/IP review (DEC-011, §25.6) |
| Motion | `motion.duration.fast/base/slow` = 120/200/250 ms (khoảng §4.1); reveal ≤ `pred.reveal.duration_ms`; reduced motion → crossfade ≤ `motion.reduced.crossfade_ms` hoặc hiện ngay; không nhấp nháy quá 3 lần/giây (WCAG 2.3.1) | Bật Reduce Motion (iOS), Remove animations (Android) |
| Haptics | `haptic.selection` khi đổi số stepper; `haptic.success` khi lưu dự đoán, đăng bài; `haptic.warning` khi bị từ chối do khóa/rate limit; không rung khi nhận tin trong app; theo cài đặt hệ thống | — |
| Component bổ sung §4.1 | Score stepper, countdown chip, status chip (Sắp diễn ra/TRỰC TIẾP/Nghỉ giữa hiệp/Kết thúc/Hoãn/Hủy), stale banner, offline banner, quota meter, citation chip, moderation banner, system message, message bubble 3 trạng thái, segmented control, app bar/tab bar có badge, consent row, toggle row, confirmation sheet | — |
| Trạng thái component | default, pressed, focused, hovered (web), selected, disabled kèm lý do, loading, error, skeleton | Catalog component có đủ trạng thái |
| Tap target | iOS ≥ 44×44 pt (§4.1); Android ≥ 48×48 dp | — |

#### E.7. Copy deck và microcopy

Copy deck là một nguồn duy nhất sinh file chuỗi cho mobile và web; key `<module>.<màn|component>.<phần tử>.<trạng thái>`; định dạng ICU MessageFormat, placeholder có tên. Mỗi key có ngữ cảnh/ID màn, độ dài tối đa, placeholder, cờ "cần legal duyệt" (điều khoản, dự đoán, AI, xóa tài khoản, an toàn).

Quy tắc giọng văn:
1. App gọi người dùng là "bạn"; AI Manucian xưng "mình". Không teencode hay tiếng lóng trong thông điệp hệ thống, lỗi, an toàn, pháp lý.
2. Lỗi = chuyện gì xảy ra + làm gì tiếp; không đổ lỗi; không hiện mã lỗi (§4.2), chỉ có "Sao chép mã hỗ trợ".
3. Không hiển thị trường `message` của error envelope (§18.2); client ánh xạ `code` → key copy.
4. Chỉ chip trạng thái viết hoa toàn bộ.
5. Màn dự đoán cấm từ vựng cá cược: "cược", "kèo", "nhà cái", "tỷ lệ cược", "đặt cửa", "ăn tiền", "thưởng tiền" (§0.2 luật 4, §9.1).
6. Không gọi Hang MU hay nội dung trong app là "chính thức"; không nói thay CLB (§5.2, §10.4).
7. Ngày, giờ, số qua placeholder định dạng theo locale (E.8); không ghép chuỗi.

| Key | Tình huống | Copy |
|---|---|---|
| `prof.nickname.error.taken` | Validation | "Biệt danh này đã có người dùng. Thử thêm số hoặc đổi cách viết." |
| `auth.otp.error.invalid` | Sai OTP | "Mã chưa đúng. Bạn còn {remaining} lần thử." |
| `auth.otp.error.expired` | OTP hết hạn | "Mã đã hết hạn. Nhấn “Gửi lại mã” để nhận mã mới." |
| `common.error.rate_limited` | Rate limit | "Bạn thao tác hơi nhanh. Thử lại sau {seconds} giây nhé." |
| `common.offline.banner` | Offline | "Không có kết nối mạng. Bạn vẫn xem được nội dung đã tải." |
| `common.denied.generic` | Không có quyền/không tồn tại | "Nội dung này không tồn tại hoặc bạn không thể xem." |
| `comm.post.status.pending` | Chờ kiểm duyệt | "Bài viết đang chờ kiểm duyệt. Hiện chỉ bạn nhìn thấy bài này." |
| `comm.post.status.rejected` | Bị từ chối | "Bài viết chưa được đăng vì vi phạm Quy tắc cộng đồng: {reason}. Bạn có thể gửi khiếu nại." |
| `chat.composer.unavailable` | Bị chặn/mất quyền | "Không thể gửi tin nhắn trong cuộc trò chuyện này." (người chặn thấy `chat.composer.blocked_by_me`: "Bạn đã chặn {nickname}. Bỏ chặn để tiếp tục nhắn tin.") |
| `pred.entry.locked` | Đã khóa | "Dự đoán đã khóa lúc {time}. Hẹn bạn ở trận sau!" |
| `pred.entry.rules_unpublished` | Chưa công bố luật | "Luật tính điểm chưa được công bố nên chưa thể dự đoán trận này." |
| `pred.disclaimer` | Màn dự đoán | "Dự đoán để vui và so tài cùng cộng đồng. Không đặt cược, không có thưởng tiền." |
| `ai.quota.exhausted` | Hết quota | "Bạn đã dùng hết lượt hỏi hôm nay. Lượt hỏi sẽ làm mới lúc {reset_time}." |
| `ai.answer.no_source` | Không có nguồn | "Mình chưa tìm được nguồn đáng tin cậy cho câu hỏi này nên không thể trả lời chắc chắn." |
| `ai.disclaimer` | AI-01, dưới ô nhập | "AI có thể sai, hãy kiểm tra nguồn. AI Manucian không đại diện cho câu lạc bộ." |
| `match.data.stale` | Dữ liệu chậm | "Cập nhật lúc {time}. Dữ liệu có thể chậm hơn diễn biến thực tế." |
| `modr.report.submitted` | Đã báo cáo | "Cảm ơn bạn đã báo cáo. Đội kiểm duyệt sẽ xem xét và người bị báo cáo không biết ai đã báo cáo." |
| `auth.delete.confirm` | Xóa tài khoản (chỉ khi Phụ lục C/J/K chọn cơ chế thời gian chờ) | "Xóa tài khoản? Hồ sơ của bạn sẽ bị ẩn ngay. Sau {grace_days} ngày, tài khoản và dữ liệu sẽ bị xóa vĩnh viễn, trừ dữ liệu phải lưu theo quy định. Đăng nhập lại trước thời hạn này sẽ hủy yêu cầu." |
| `comm.feed.empty.following` | Feed "Theo dõi" trống | "Bạn chưa theo dõi ai. Xem các bài đang được thảo luận và theo dõi những fan bạn thấy hợp." · CTA "Xem bài đang thảo luận" |
| `chat.list.empty` | Chưa có hội thoại | "Chưa có cuộc trò chuyện nào. Hãy nhắn cho một fan từ trang cá nhân của họ." · CTA "Tin nhắn mới" |

#### E.8. Accessibility và localization (chi tiết hóa §4.1, §19)

| Chủ đề | Quy tắc | Kiểm thử |
|---|---|---|
| Phạm vi WCAG [SỬA LỖI TÀI LIỆU] | §19 ghi "WCAG 2.2 AA mục tiêu cho web; mobile accessibility labels" trong khi §4.1 áp dụng chung. Thống nhất: tiêu chí AA áp dụng được cho app (tương phản, đổi cỡ chữ, target, không chỉ dựa vào màu, focus) áp dụng cả mobile | Checklist AA theo màn |
| Score stepper | Label "Số bàn của {team}, hiện tại {n}"; nút tăng/giảm có label; giá trị mới được đọc; không phụ thuộc cử chỉ vuốt | VoiceOver, TalkBack |
| Cập nhật trực tiếp | Bàn thắng và kết thúc trận đọc ngay qua live region; sự kiện khác gộp, không đọc thường hơn `a11y.live_announce.min_interval_seconds`; chip trạng thái luôn có chữ | Screen reader thủ công |
| Cỡ chữ động | Hỗ trợ tới `ui.text_scale.max_supported` (WCAG 1.4.4); reflow, không cắt chữ; tab bar và tỷ số có thể giới hạn 1.5× nếu vỡ bố cục nhưng vẫn đọc được bằng screen reader | Golden test 1.0/1.5/2.0 |
| Focus, toast | Focus theo thứ tự đọc; modal giữ focus và trả focus khi đóng; toast có thao tác hiện `ui.toast.with_action_duration_ms` và thao tác có lối tương đương ở nơi khác | Bàn phím (web), switch access |
| Externalize chuỗi | Không chuỗi cứng trong code hoặc ảnh; lint CI chặn literal tiếng Việt ngoài file chuỗi | CI |
| Định dạng vi-VN | Giờ 24h `HH:mm`; ngày `dd/MM/yyyy`, cùng năm hiện "Thứ Bảy, 08/11"; số "1.234", thập phân "2,5"; số rút gọn theo CLDR locale vi của thư viện intl; thời gian tương đối "Vừa xong", "{n} phút", "{n} giờ", "Hôm qua", sau đó là ngày | Locale test suite (§19) |
| Múi giờ | Server trả UTC (§18.2); client đổi theo múi giờ thiết bị bằng thư viện, không cộng trừ tay (AC 28); MATCH-02 ghi "Giờ theo thiết bị (GMT{offset})" | Đổi múi giờ thiết bị khi test |
| Bộ gõ tiếng Việt | Không validate, định dạng lại hay chèn gợi ý khi chuỗi đang composing; gợi ý mention không làm mất ký tự Telex/VNI | Gboard, Laban Key, bàn phím iOS |
| Chuẩn hóa | Lưu Unicode NFC; tìm kiếm và kiểm tra trùng nickname không phân biệt hoa thường, dấu | Unit test |
| Tiếng Anh sau này | Layout chịu giãn ±40%; key không chứa ngôn ngữ; số nhiều qua ICU plural | Pseudo-locale test |

#### E.9. Khoảng trống UX theo module

Dải ID 1xx dành cho yêu cầu UX của phụ lục này để tránh trùng phụ lục khác (editor có thể đánh số lại).

##### E.9.1. Cộng đồng

| ID | Khoảng trống | Đề xuất |
|---|---|---|
| HM-COMM-101 | "share" chưa có nghĩa (§6.1) | DEC-051 [ĐÃ CHỐT theo 02]; mặc định: share sheet hệ điều hành với link `/post/{id}` |
| HM-COMM-102 | "pinned" không có quy tắc | Chỉ Community Manager ghim qua admin, tối đa `comm.feed.max_pinned` bài ở đầu "Mới nhất"; người dùng không ghim |
| HM-COMM-103 | Có "edited" và menu edit nhưng §18.3 không có endpoint sửa | Sửa văn bản trong `comm.edit.window_minutes`; nhãn "Đã chỉnh sửa"; lưu revision cho moderator; duyệt lại sau sửa theo Phụ lục C/J; media không sửa (xóa và đăng lại); Phụ lục F thêm PATCH /posts/{id}, PATCH /comments/{id} |
| HM-COMM-104 | "Đang thảo luận" chưa có rule (§6.1) | Bài published trong `comm.feed.trending.lookback_hours`, sắp giảm dần theo số bình luận trong `comm.feed.trending.activity_window_hours`, hòa thì bài mới hơn trước; không cá nhân hóa; khối Home dùng cùng rule |
| HM-COMM-105 | Bình luận bị xóa/gỡ khi có trả lời (AC 18) | Không có trả lời: biến mất. Có trả lời: placeholder "Bình luận đã bị xóa" hoặc "Nội dung đã bị gỡ do vi phạm Quy tắc cộng đồng", không tác giả, không nội dung (AC 18 vẫn thỏa vì bình luận không còn hiển thị) |
| HM-COMM-106 | Độ sâu thread không có số (§6.1) | `comm.comment.max_depth` cấp; trả lời một reply thì gắn vào cấp cuối với tiền tố @nickname; "Xem {n} câu trả lời" thu gọn mặc định |
| HM-COMM-107 | Mention | Gõ "@" mở gợi ý (chỉ người xem được nội dung, loại quan hệ chặn); lưu user_id; tối đa `comm.mention.max_per_item`; tạo thông báo Social |
| HM-COMM-108 | Trạng thái moderation trên card (§6.1) | Nhãn pending/rejected chỉ hiện với tác giả và moderator |
| HM-COMM-109 [SỬA LỖI TÀI LIỆU] | "Preview trước khi đăng" (COMM-02) mâu thuẫn "không quá 2–3 bước" (§1.4) nếu là bước riêng | Preview ngay trong composer; cảnh báo policy dạng banner "Sửa lại"/"Vẫn đăng" (chặn hay chuyển duyệt do Phụ lục C/J); một draft cục bộ tự lưu, mở lại hỏi "Tiếp tục bản nháp?"; không draft server ở MVP |

##### E.9.2. Chat

| ID | Khoảng trống | Đề xuất |
|---|---|---|
| HM-CHAT-101 | Ai được nhắn cho ai | DM policy (Phụ lục C/J); nếu có lời mời thì dùng CHAT-07 |
| HM-CHAT-102 | Nhấn giữ tin nhắn | Sao chép; Báo cáo (tin người khác); Gửi lại hoặc Xóa (tin failed của mình). Thu hồi tin đã gửi không có ở MVP (CR-002) để giữ bằng chứng kiểm duyệt |
| HM-CHAT-103 | Tin failed (§7.1) | Bubble màu error + "Chưa gửi được · Chạm để gửi lại", dùng lại client_message_id; queue offline tự thử trong `chat.offline_queue.max_age_seconds` rồi chuyển failed |
| HM-CHAT-104 | Nhóm, lời mời (§7.2) | Nhóm MVP riêng tư, không tìm kiếm được; người được mời phải chấp nhận nếu DM policy yêu cầu; tên ≤ `chat.group.name_max_chars` |
| HM-CHAT-105 | Owner rời nhóm | Bắt buộc chọn người kế nhiệm; nếu không còn admin thì chuyển cho thành viên tham gia lâu nhất |
| HM-CHAT-106 | Tin hệ thống | "{a} đã thêm {b}", "{a} đã rời nhóm", "{a} đã đổi tên nhóm"; căn giữa; không báo cáo được |
| HM-CHAT-107 | Link trong tin | URL dạng văn bản chạm được, mở trình duyệt kèm cảnh báo rời app; không link preview (CR-008) |

##### E.9.3. Trận đấu

| ID | Khoảng trống | Đề xuất |
|---|---|---|
| HM-MATCH-101 | Tab chi tiết khi thiếu dữ liệu/quyền (§8.1) | Không có quyền hoặc coverage cho loại dữ liệu → ẩn tab; có coverage nhưng chưa có dữ liệu → hiện tab với "Chưa có dữ liệu". Thứ tự: Diễn biến, Đội hình, Thống kê, Bảng xếp hạng giải |
| HM-MATCH-102 | "khi cần" của data freshness (§8.1) | Khi live luôn hiện "Cập nhật lúc {HH:mm}"; banner ST khi vượt `match.stale.live_threshold_seconds` (live) hoặc `match.stale.non_live_threshold_minutes` |
| HM-MATCH-103 | Giờ, hoãn/hủy (AC 27, AC 28) | Giờ thiết bị, 24h, "Hôm nay"/"Ngày mai" cho hai ngày gần nhất; trận hoãn/hủy ở ngày gốc với chip màu trung tính, giờ cũ gạch ngang hoặc "Chưa có giờ mới" |
| HM-MATCH-104 | Cập nhật live | Qua WebSocket (Phụ lục F); mất kết nối thì dùng cơ chế dự phòng của Phụ lục F và hiện ST khi vượt ngưỡng; animation đổi tỷ số ≤ `motion.duration.slow` |
| HM-MATCH-105 | "Theo dõi" trận (§3) | Chuông ở MATCH-02 mở sheet chọn sự kiện nhận thông báo, trong phạm vi DEC-054 |

##### E.9.4. Dự đoán

| ID | Khoảng trống | Đề xuất |
|---|---|---|
| HM-PRED-101 | Chưa có rule công bố (§9.2 "công bố trước khi user tham gia"; §25.1 "scoring disabled") | PRED-01 Dis với `pred.entry.rules_unpublished`, không cho gửi; PRED-04 Dis "Xếp hạng sẽ có khi luật tính điểm được công bố" |
| HM-PRED-102 | Điều khiển nhập tỷ số | Hai stepper −/+ từ 0 tới `pred.input.max_goals`; ban đầu trống "–" (không mặc định 0–0); chạm số mở bàn phím số; "Xác nhận" chỉ bật khi đủ hai giá trị |
| HM-PRED-103 | Đếm ngược | Mốc khóa do server trả (đã trừ buffer §9.2); client tính theo offset giờ server (Phụ lục F cung cấp), không lấy giờ máy làm chuẩn; trong `ui.countdown.threshold_hours` hiện "Khóa sau {hh:mm:ss}", trước đó "Khóa lúc {HH:mm, thứ, ngày}" |
| HM-PRED-104 | Hết giờ khi sheet đang mở | Về 0 thì khóa UI ngay; server từ chối (AC 31) thì hiện `pred.entry.locked`; không giữ bản chờ gửi |
| HM-PRED-105 | Sửa (§9.3) | "Sửa" tới mốc khóa; màn xác nhận hiện cũ → mới; PRED-02 là biên nhận có giờ server |
| HM-PRED-106 | Reveal kết quả | PRED-06 phát một lần cho mỗi người dùng và fixture; điểm kèm rule_version |
| HM-PRED-107 | Hoãn/hủy | "Dự đoán bị hủy, không tính điểm" chỉ khi DEC-002 quy định void; trước đó hiện "Đang chờ xử lý theo luật" |

##### E.9.5. AI Manucian

| ID | Khoảng trống | Đề xuất |
|---|---|---|
| HM-AI-101 | Streaming | "Đang tìm nguồn…" → nội dung hiện dần (nếu Phụ lục I/F chọn streaming) → hoàn tất; "Dừng" giữ phần đã nhận, gắn nhãn "Đã dừng"; không streaming thì skeleton 3 dòng |
| HM-AI-102 | Citation UI (§10.2) | Chip số [1][2] trong câu và danh sách nguồn dưới câu trả lời; chạm mở AI-04; câu dùng dữ liệu mới có nhãn "Dữ liệu cập nhật lúc {time}". Có citation ở MVP hay không theo Phụ lục H/I (§2 xếp "AI RAG citations" vào V1) |
| HM-AI-103 | Không có nguồn | `ai.answer.no_source` + gợi ý hỏi lại; không hiện vùng nguồn rỗng |
| HM-AI-104 | Quota meter (§10.2) | "Còn {n}/{limit} lượt hôm nay" ở AI-01/02; màu warning khi phần còn lại ≤ `ai.quota.warn_threshold_ratio`; hết thì ô nhập Dis + `ai.quota.exhausted` kèm giờ làm mới |
| HM-AI-105 | Lỗi hệ thống, từ chối an toàn | Lỗi: giữ câu hỏi trong ô nhập; lượt lỗi do hệ thống không trừ quota (Phụ lục H/I xác nhận). Từ chối: bubble trung tính, lý do ngắn, không lặp lại nội dung bị từ chối |

##### E.9.6. Hồ sơ và quyền riêng tư

| ID | Khoảng trống | Đề xuất |
|---|---|---|
| HM-PROF-101 | Nghĩa của public/community-only/private (§12.1) | "Công khai" = cả người chưa đăng nhập (chỉ có nghĩa khi có bề mặt web/link công khai, DEC-014/03); "Cộng đồng" = người đã đăng nhập; "Chỉ mình tôi". Không có bề mặt công khai thì UI chỉ hiện hai mức |
| HM-PROF-102 | Trường luôn hiển thị | Nickname và avatar luôn hiển thị với người đã đăng nhập (cần cho báo cáo/chặn); trường khác theo DEC-005 |
| HM-PROF-103 | "stats được phép công khai" (§12.1) | Thống kê dự đoán = số trận đã dự đoán và tổng điểm mùa; có công tắc ẩn; mặc định theo DEC-005 |
| HM-PROF-104 [SỬA LỖI TÀI LIỆU] | AUTH-03 có "favorite player/era/topic", §12.1 chỉ có "favorite topics" | Ba trường văn bản ngắn tùy chọn ≤ `prof.favorite_text.max_chars` qua bộ lọc từ khóa; không ảnh cầu thủ; không chọn từ dữ liệu provider khi chưa rõ quyền (DEC-011). Bio ≤ `prof.bio.max_chars`; fan since là năm tự khai, có nhãn "tự khai" |

##### E.9.7. Thông báo

| ID | Khoảng trống | Đề xuất |
|---|---|---|
| HM-NOTI-101 | Trung tâm thông báo (§3) | Gom theo đối tượng ("{a} và {n} người khác thích bài của bạn"); tin nhắn chat không vào trung tâm (ASM-009); chạm thì đánh dấu đã đọc và mở route |
| HM-NOTI-102 | Giờ yên lặng (§15) | Mặc định tắt; khi bật gợi ý `noti.quiet_hours.default_window`; chỉ chặn push, không chặn in-app; thông báo bảo mật không bị chặn |

##### E.9.8. Chính sách ghi khi offline (chi tiết hóa §4.2 "queue hoặc báo không thể thực hiện")

| Hành động | Khi offline | Lý do |
|---|---|---|
| Gửi tin nhắn | Queue với client_message_id, tự gửi khi có mạng trong `chat.offline_queue.max_age_seconds`, quá hạn chuyển failed | Idempotent (§7.4, AC 22) |
| Thích, theo dõi | Không queue; nút Dis + toast | Tránh lệch trạng thái |
| Đăng/sửa bài, bình luận | Không gửi; giữ draft cục bộ | Tránh nội dung đăng muộn lệch ngữ cảnh |
| Dự đoán | Không bao giờ queue; Dis "Cần kết nối mạng để lưu dự đoán" | Deadline do server quyết (§9.2) |
| Câu hỏi AI | Không queue | Quota, chi phí |
| Báo cáo, chặn, quyền riêng tư | Không queue; báo cần kết nối | Người dùng phải biết chắc hành động đã có hiệu lực |

#### E.10. Giả định và Change Request

Trạng thái mọi giả định: chờ duyệt.

| Mã | Nội dung | Lý do | Tác động nếu sai | Người duyệt |
|---|---|---|---|---|
| ASM-005 | Mobile MVP chỉ hướng dọc trên điện thoại; tablet dùng layout điện thoại giới hạn `ui.content.max_width_dp` | Giảm phạm vi thiết kế, test | Thêm layout tablet/ngang | PO, Lead Designer |
| ASM-006 | MVP chỉ tiếng Việt; chuỗi đã externalize | §19 "Vietnamese-first" | Thêm bản dịch, QA | PO |
| ASM-007 | Mọi màn yêu cầu đăng nhập trừ AUTH, LEGAL, NAV-01/03/04/06; không chế độ khách | Spec không có guest mode | Thiết kế quyền cho khách; Phụ lục K kiểm tra chính sách nền tảng về bắt buộc đăng nhập | PO, Phụ lục K |
| ASM-008 | Match widget và tab Match hiển thị trận của Manchester United theo phạm vi giải do DEC-003/Phụ lục H/I chốt | Định vị §1.1 | Đổi bố cục MATCH-01, NAV-02 | PO, Phụ lục H/I |
| ASM-009 | Tin nhắn chat không xuất hiện trong NOTI-01 | Tránh trùng unread ở CHAT-01 | Thêm loại vào NOTI-01 | PO |
| ASM-010 | Không hiển thị read receipt, typing, online ở MVP | DEC-009 chưa chốt (§7.1) | Thêm UI trạng thái | PO |

**Change Request (chưa duyệt) — không thuộc scope, không được dựng:** CR-001 chế độ khách; CR-002 thu hồi tin nhắn; CR-003 repost/quote trong app và chia sẻ bài vào tin nhắn; CR-004 gợi ý người nên theo dõi; CR-005 tour hướng dẫn lần đầu; CR-006 lưu bài và danh sách người đã thích; CR-007 "chủ đề" cho Community (cần mô hình dữ liệu mới); CR-008 link preview (cần đánh giá SSRF/privacy); CR-009 tải ảnh về máy từ COMM-05.
