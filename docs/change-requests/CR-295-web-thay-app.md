# CR-295 — Bỏ app iOS và Android: một bản web responsive, cài được như app (PWA)

| Trường | Nội dung |
| --- | --- |
| CR-ID | CR-295 |
| Người/agent đề xuất | PO (01/12/2026). Agent soạn bảng ánh xạ |
| Ngày | 01/12/2026 |
| Loại | đổi yêu cầu (nền tảng) |
| Mô tả và lý do | Để đẩy nhanh tiến độ, MVP không làm app Flutter cho iOS và Android. Người dùng dùng một bản web chạy tốt trên máy tính, laptop và trình duyệt điện thoại, và cài được ra màn hình chính điện thoại để dùng như app. Đảo DEC-014 ở hai điểm: "Ứng dụng iOS và Android từ một codebase Flutter" và "Không có web cho người dùng ở MVP" |
| HM / § bị ảnh hưởng | Mục 3–6 dưới đây. Nhiều nhất ở 01 §1.6.2, 10, 12, 13, 17, 21, 22, P-E, P-J, P-K, P-L, P-M, P-N1, 30, 31 |
| Tác động | Xem mục 7 |
| Phương án và khuyến nghị | Theo ADR-013: dự án `fan-web/` (Next.js), BFF giữ token trong cookie HttpOnly, PWA tối thiểu, ba bố cục responsive |
| Trạng thái | Đã duyệt |
| Người duyệt, APR | PO, APR-004 (01/12/2026) |
| Phiên bản nhận thay đổi | MVP, spec v3.1 kèm CR-295 |

## 1. Nguyên tắc áp dụng

Spec v3.1 giữ nguyên như PO giao. Khi đọc spec, áp các quy tắc dưới đây. Bảng ở mục 3–6 là các chỗ cụ thể.

1. **Mọi quy tắc ở server giữ nguyên.** Gồm tuổi, quyền, kiểm duyệt, giới hạn, quyền riêng tư, audit. Chỉ phần client đổi.
2. **"App", "ứng dụng"** là bản web Hang MU, mở trong trình duyệt hay đã cài ra màn hình chính.
3. **"Thiết bị", "bản cài", `installation_id`** là một hồ sơ trình duyệt. Id ngẫu nhiên nằm trong cookie HttpOnly `__Host-hm_iid` do BFF đặt (ADR-013 mục 2). Trên iOS, bản đã cài ra màn hình chính có kho lưu riêng nên là một installation riêng.
4. **"Phiên bản app"** là phiên bản build của bản web: `X-Platform: web`, `X-App-Version`.
5. **Deep link** (`hangmu://`, Universal Links, App Links) là đường dẫn cùng tên miền, ví dụ `/post/{id}`. Client chỉ nhận đường dẫn bắt đầu bằng đúng một `/`, để tránh chuyển hướng ra ngoài.
6. **Quy ước giao diện native** đổi sang quy ước web responsive (ADR-013 mục 4):
   - thanh tab đáy chỉ dùng trên điện thoại;
   - nút Back của Android là nút Back của trình duyệt;
   - bottom sheet trên điện thoại là hộp thoại trên máy tính;
   - vuốt có phương án dùng chuột và bàn phím.
7. **Push** là Web Push (VAPID) ở slice 14. Lưu ý iOS ở mục 6.
8. **Dữ liệu trên máy** (nháp, tìm kiếm gần đây, hàng đợi offline) nằm ở IndexedDB theo user. Đăng xuất, phiên bị thu hồi hay đổi tài khoản thì xóa. Không lưu token hay dữ liệu cá nhân ở localStorage.

## 2. Bỏ khỏi MVP (Deprecated theo CR-295)

| Mã | Nội dung | Lý do |
| --- | --- | --- |
| HM-AUTH-507, AC-AUTH-15, DEC-046 | Tài khoản review của Apple và Google: số của doanh nghiệp, OTP tĩnh, cảnh báo mỗi lần đăng nhập | Không còn store duyệt bản. Đường đăng nhập bằng mã tĩnh gỡ khỏi backend ở slice W1, vì không dùng thì chỉ còn là rủi ro |
| HM-ADM-512, phần "xoay mã tài khoản review store" | Thao tác admin cho tài khoản review | Như trên. Các phần khác của HM-ADM-512 giữ |
| 01 §1.6.2, DEC-014: `apple-app-site-association`, `assetlinks.json`, scheme `hangmu://` | Cơ chế deep link của app native | Web dùng URL thường |
| 17 §17.3.4, kênh thông báo Android (`channel_id`) | Kênh của API thông báo native | Web Notifications không có kênh |
| P-K, 30: các mục chỉ dành cho store | Hồ sơ store, TestFlight, nộp bản, xếp hạng tuổi của store | Không lên store. Các bảo vệ nền (kiểm duyệt UGC, báo cáo, chặn, xóa tài khoản) vẫn nằm ở chương sở hữu |
| HM-SEC-512 (b): App Attest, Play Integrity, phát hiện jailbreak và root, certificate pinning | Gia cố app native | Không có trên web. Phần (a) đổi theo mục 3 |
| HM-AUTH-006, phần App Attest và Play Integrity | Tín hiệu rủi ro khi gửi OTP | Không có trên web. Các chặn khác của HM-AUTH-006 giữ: chỉ số +84, giới hạn theo thiết bị, cảnh báo lưu lượng SMS (DEC-063) |

## 3. Đổi cách làm trên web: tài khoản, bảo mật, quyền riêng tư, pháp lý

| Mã | Trên web |
| --- | --- |
| HM-API-207, DEC-062, NAV-03 | Chính sách phiên bản áp cho bản web: `X-Platform: web`, key `app.min_supported_version.web`, `app.latest_version.web` (thêm vào registry theo CR này). Gặp 426 thì trang tải lại bản mới: service worker nhận bản mới rồi reload. Không mở store |
| NAV-01 | Khởi động đọc `/config` và `/app/version-policy` như app. Hết `app.bootstrap.timeout_seconds` thì hiện trạng thái lỗi |
| HM-AUTH-005, 016, TC-AUTH-010, HM-MODR-526, TC-MODR-026 | Giới hạn, nhận diện số tái cấp và chống lách ban theo `installation_id` của trình duyệt (mục 1.3). Xóa cookie thì thành installation mới. Các giới hạn theo số điện thoại và theo IP vẫn chặn |
| AUTH-05 | Ô nhập OTP dùng `autocomplete="one-time-code"`: Safari iOS tự điền từ SMS, Chrome Android gợi ý mã. Không dùng SMS Retriever |
| HM-AUTH-012, AUTH-10, AUTH-11, AC-AUTH-03, 06, 07, TC-QA-002 | Mỗi trình duyệt là một phiên. AUTH-11 hiện trình duyệt và hệ điều hành đọc từ User-Agent (ví dụ "Chrome · Windows"), thêm "Đã cài" nếu chạy standalone, và "Thiết bị này" |
| HM-SEC-505, 506 | Access và refresh token nằm trong cookie niêm phong của BFF, không bao giờ tới JavaScript. Cookie `__Host-`, HttpOnly, Secure, SameSite=Lax; CSRF token và kiểm `Origin` với lệnh ghi. HM-SEC-506 đã viết như vậy |
| HM-SEC-512 (a) | Không có secret trong bản build. CSP có nonce, không `unsafe-inline` ở production. Không token trong localStorage. Chỉ HTTPS (HSTS) |
| AC-SEC-53 | Hiển thị trơ trên web cho fan và admin |
| HM-PRIV-512 | Bản ghi đồng ý lưu `app_version` là phiên bản build web và bề mặt UI `web` |
| HM-LEGAL-007 | Xóa tài khoản ngay trong bản web (AUTH-12). Trang yêu cầu xóa bằng OTP cho người đã mất phiên vẫn giữ |
| HM-LEGAL-009, AC-PRIV-19 | Header của khung web ở mọi khổ màn hiện tên Hang MU và dòng "Mạng xã hội" cỡ 2/3 |
| HM-LEGAL-013 | Bản deploy web không chứa code bật được tính năng [V1]/[V2] |
| HM-LEGAL-015 | Đoạn mã xác nhận (badge) của cơ quan cấp phép đặt ở chân trang web công khai. Không còn mô tả trên kho ứng dụng |
| HM-LEGAL-016, HM-ANL-507 | "Lượt mở app" là lượt truy cập web theo định nghĩa của 21 §21.4. Cách đếm cho ngưỡng pháp lý là câu hỏi Q3 |
| HM-GOV-006, DEC-014 (trang công khai) | Bản web mở cho mọi lứa tuổi như app. Trang công khai chung tên miền với bản web: văn bản pháp lý, giới thiệu, yêu cầu xóa tài khoản, trang chào. Trang chào mời đăng nhập và hướng dẫn cài, không còn "tải app" |

## 4. Đổi cách làm trên web: giao diện, nội dung, trò chơi

| Mã | Trên web |
| --- | --- |
| HM-NAV-001 | Dưới 768 px: thanh 5 tab ở đáy, ẩn ở các màn spec nêu và khi bàn phím mở. Từ 768 px: điều hướng dọc bên trái, luôn hiện |
| HM-NAV-002 | Chạm tab đang chọn thì cuộn lên đầu, chạm lần nữa thì về gốc của tab. Lịch sử theo trình duyệt, không giữ ngăn xếp riêng từng tab |
| HM-NAV-003 | Nút Back của trình duyệt hay của Android đi lùi theo lịch sử. Rời màn soạn có dữ liệu chưa gửi thì hỏi "Bỏ bản nháp?" (cả khi đóng tab, qua `beforeunload`) |
| HM-NAV-004 | Bottom sheet trên điện thoại, hộp thoại giữa màn trên máy tính. Đóng bằng vuốt xuống, nút Đóng, Back hoặc phím Esc |
| HM-NAV-007, 009, NAV-06, TC-QA-012 | Link là URL. Chưa đăng nhập thì sang AUTH-01, đăng nhập xong mở lại URL chờ trong `deeplink.pending_route_ttl_minutes`. URL không tự thực hiện lệnh ghi |
| NAV-05, AC-UX-07, 08, TC-QA-015 | Mất mạng thì hiện banner dưới thanh trên cùng. Dữ liệu đã tải trong lần mở hiện tại vẫn xem được, có nhãn ngoại tuyến. Mở trang mới khi mất mạng thì service worker hiện trang ngoại tuyến. Lệnh ghi: bài và bình luận giữ nháp; tin nhắn vào hàng đợi (HM-CHAT-103); có mạng lại thì gửi với cùng khóa. Nội dung xem trước đó không được lưu sang lần mở sau (quyền riêng tư) |
| HM-CHAT-103, TC-CHAT-023 | Hàng đợi offline nằm ở IndexedDB và chỉ gửi khi trang đang mở, không có background sync. Quá `chat.offline_queue.max_age_seconds` thì `failed` |
| AC-UX-03 | Kiểm a11y bằng axe trên mọi trang ở mọi trạng thái. Vùng chạm tối thiểu 44 px. Dùng được bằng bàn phím trên máy tính |
| HM-UX-006 | Đóng tab giữa onboarding thì lần mở sau về bước bắt buộc đầu tiên chưa xong, theo trạng thái server |
| HM-COMM-101, AC-COMM-28, TC-COMM-023 | "Chia sẻ" dùng Web Share API (`navigator.share`) nếu trình duyệt có, nếu không thì "Sao chép link". Link `https://{APP_DOMAIN}/post/{id}` mở thẳng bài trên web, chưa đăng nhập thì qua AUTH-01 rồi quay lại |
| AC-COMM-31, TC-COMM-024 | Nháp ở IndexedDB, giữ qua đóng tab và mở lại. Nháp giữ cả người được nhắc tên (bài học từ review app Flutter) |
| COMM-05 | Xem ảnh: vuốt và chụm để phóng to trên màn cảm ứng; trên máy tính dùng phím ←, →, Esc |
| HM-SRCH-005 | Tìm kiếm gần đây lưu trên trình duyệt theo user, xóa khi đăng xuất |
| HM-MATCH-103, 711, AC-MATCH-03, 23, MATCH-02 | "Giờ theo thiết bị" là múi giờ của trình duyệt (`Intl.DateTimeFormat().resolvedOptions().timeZone`) |
| HM-PRED-106 | PRED-06 phát một lần cho mỗi cặp (installation của trình duyệt, lượt dự đoán) |
| AC-PRED-27, TC-PRED-052 | Mất mạng (`navigator.onLine = false`) thì nút Xác nhận tắt kèm lý do, không xếp hàng |
| HM-MINR-301, 303, AC-MINR-05, TC-CHAT-028 | "App ở foreground" là trang đang hiện (`document.visibilityState = visible`). Heartbeat gửi từ tab đang hiện. Nhiều tab hay nhiều thiết bị cộng chung ở server như cũ |
| HM-MINR-304, 305, MINR-02, MINR-03 | Banner nhắc giờ và màn hết giờ hiện trong trang. Server vẫn chặn API như cũ |
| MINR-04 | Phân loại độ tuổi trò chơi hiện ở màn đầu của Dự đoán và ở trang "Thông tin Hang MU" |
| HM-UX-008 | Thời điểm xin quyền push giữ. Cách xin theo Web Push (mục 5) |

## 5. Đổi cách làm trên web: thông báo và analytics (chương 17, 21; slice 14, 16)

| Mã | Trên web |
| --- | --- |
| HM-NOTI-205 | Gửi Web Push chuẩn: RFC 8030, VAPID theo RFC 8292, mã hóa aes128gcm theo RFC 8291. Gửi thẳng tới endpoint của từng subscription, không có dự án Firebase, khóa APNs hay SDK. Thư viện pywebpush và py-vapid dùng giấy phép MPL-2.0, nên phải có ADR trước khi dùng; nếu không thì tự làm RFC 8291 và 8292 bằng `cryptography` |
| HM-NOTI-204, AC-NOTI-14, TC-NOTI-012, 17 §17.3.4, ASM-270 | Header chỉ gồm `TTL`, `Urgency`, `Topic` (băm của collapse key), VAPID và `Content-Encoding`. Thân đã mã hóa chỉ có `{v, type, route, nid?}`. Service worker lấy tiêu đề và nội dung từ bảng chuỗi build sẵn. Không dùng `setAppBadge` |
| HM-NOTI-206, 17 §17.3.5, 17 §17.6 `PUT/DELETE /me/push-tokens/{installation_id}`, 17 §17.7 `push_tokens` | "Token" là PushSubscription `{endpoint, keys}`, chỉ đăng ký sau đăng nhập và khi quyền đã cấp. Đăng ký qua BFF: BFF lấy `installation_id` từ cookie. `provider = webpush`, `platform = web`. Endpoint phải thuộc danh sách push service được phép (chống SSRF, mục 6). 404 hoặc 410 từ push service nghĩa là subscription hết hiệu lực |
| HM-NOTI-210, AC-NOTI-16, 24, TC-NOTI-002, 014 | Trạng thái giao lấy từ mã HTTP của push service. Gộp push chat bằng `Topic` và `tag` của thông báo |
| HM-NOTI-211, AC-NOTI-03, TC-NOTI-005, 17 §17.3.1, 17 §17.7 `notifications.route` | Route là đường dẫn cùng tên miền. Chạm thông báo thì service worker mở hay focus cửa sổ tới URL. Trang đánh dấu đã đọc qua BFF và luôn tải lại dữ liệu qua API |
| HM-NOTI-212, AC-NOTI-17, 18, NOTI-02, 03, 04, ASM-275 | Xin quyền bằng hộp của trình duyệt, chỉ sau khi người dùng chạm nút ở NOTI-03. Trên iOS chưa cài ra màn hình chính thì hướng dẫn cài trước. Quyền bị chặn thì NOTI-04 hướng dẫn mở cài đặt của trình duyệt |
| HM-NOTI-218, ASM-276, TC-NOTI-030 | Không hiện push khi đang mở trang (Chromium, Firefox). Đăng xuất thì hủy subscription và đóng thông báo đang hiện |
| HM-ANL-502, 504, 505, 21 §21.3–21.6 | Sự kiện T1 gửi từ trang qua BFF, có `platform = web` và phiên bản build. Tắt analytics thì dừng ngay ở mọi tab. Không có script analytics của bên thứ ba |
| HM-ANL-508 | Tài khoản tổng hợp dùng cho đo đạc không phụ thuộc tài khoản review store |

## 6. Cần thêm cho web và PWA (tối thiểu)

| Mã mới | Nội dung | Slice |
| --- | --- | --- |
| CR295-W1 | Web App Manifest, icon, cài app; hướng dẫn cài cho iOS (ADR-013 mục 3) | W0 |
| CR295-W2 | Service worker: trang ngoại tuyến, không cache `/bff`; có bản mới thì báo "Tải lại" | W0 |
| CR295-W3 | Ba bố cục responsive và dùng được bằng bàn phím (ADR-013 mục 4) | W0 |
| CR295-W4 | Trình duyệt hỗ trợ (ADR-013 mục 6). E2E chạy Chromium khổ máy tính và khổ điện thoại, cộng WebKit khổ điện thoại | W0 |
| CR295-W5 | Ngân sách hiệu năng web thay cho kích thước app, khởi động lạnh và crash-free của P-N1, đo ở p75 trên điện thoại tầm trung dùng 4G: LCP ≤ 2,5 giây, INP ≤ 200 ms, CLS ≤ 0,1; phiên không lỗi JavaScript ≥ 99,5% | W0, 18 |
| CR295-W6 | Endpoint Web Push chỉ nhận từ danh sách push service được phép (chống SSRF) | 14 |
| CR295-W7 | Phát hiện trình duyệt có nhận push được không: Notification API, PushManager, iOS đã cài | 14 |

## 7. Tác động

- **UX.** Một bản cho mọi màn hình. Điện thoại dùng như app khi cài ra màn hình chính.
  - Mất: tự điền OTP bằng SMS Retriever (thay bằng `one-time-code`), widget, rung.
  - Thông báo trên iOS chỉ đến khi đã cài, từ iOS 16.4.
- **Pháp lý.** Không còn quy định của store. Các nghĩa vụ của website và mạng xã hội theo luật Việt Nam do Compliance xác định (Q1, Q2, Q3). Agent không kết luận pháp lý.
- **An toàn.** Mọi chặn theo tuổi, kiểm duyệt và quyền vẫn ở server.
  - Mất tín hiệu App Attest và Play Integrity.
  - Thêm bảo vệ của web: BFF, CSP, CSRF.
- **Kiến trúc.**
  - Thêm `fan-web/` (ADR-013). Lưu trữ `mobile/` và `packages/api_client_dart/` (tag `archive/flutter-mobile`).
  - Backend thêm `X-Platform: web` và key phiên bản web.
  - Gỡ đường đăng nhập review account.
- **Chi phí.** Không có tài khoản developer Apple và Google, không ký app. Không thêm dịch vụ trả phí.
- **Lịch.**
  - Màn của slice 01, 02, 04 làm lại trên web (W1, W2, W4); backend của ba slice giữ nguyên.
  - `just check` không còn bước Flutter nên nhanh hơn. Từ đây mỗi màn chỉ làm một lần cho mọi thiết bị.

## 8. Câu hỏi cho PO và Compliance (không chặn việc đang làm)

| Mã | Câu hỏi | Người trả lời |
| --- | --- | --- |
| Q1 | Vận hành dưới dạng website (thay vì app trên store) đặt thêm nghĩa vụ gì: đăng ký hay cấp phép mạng xã hội, trang thông tin, nội dung bắt buộc ở chân trang? Ghép với X-01 | Compliance, luật sư |
| Q2 | Website có cần hỏi đồng ý cookie riêng không? Cookie của Hang MU chỉ gồm phiên, CSRF và installation; không có cookie quảng cáo hay analytics bên thứ ba. Đồng ý analytics giữ như P-N2 ANL.5 | Compliance |
| Q3 | Đếm "người sử dụng thường xuyên" và "lượt truy cập" cho ngưỡng pháp lý (HM-ANL-507, HM-LEGAL-016) khi người dùng vào qua web | Luật sư (X-01) |

## 9. Slice

- **W0 — nền web cho fan**, làm trước. Gồm:
  - khung `fan-web/`, PWA, bố cục responsive;
  - BFF và phiên;
  - `X-Platform: web` và key phiên bản;
  - E2E nền.
- **W1, W2, W4** làm lại màn của slice 01, 02, 04 trên web. Gỡ review account ở W1.
- Slice 03 (admin) tiếp tục như cũ.
- Các slice sau giữ thứ tự của 31 §31.6, phần client làm trên `fan-web/`.
