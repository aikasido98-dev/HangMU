# Tiến độ phát triển Hang MU

File này cho PO theo dõi sản phẩm đã làm tới đâu. Agent cập nhật file sau mỗi đợt việc, trước khi báo cáo.

**Cập nhật lần cuối:** 03/12/2026
**Nhánh đang làm:** `feat/s03-admin` (admin và nền web cho fan)
**`main` đang ở:** `2074320`. Mọi commit trên `main` đã qua `just check` trong bản export sạch.

## 1. Tóm tắt

- **Đổi phạm vi ngày 01/12/2026 theo yêu cầu của PO (APR-004, CR-295).**
  - Không làm app iOS và Android nữa.
  - Fan dùng một bản web chạy tốt trên máy tính, laptop và trình duyệt điện thoại, và cài được ra màn hình chính điện thoại để dùng như app (PWA).
  - App Flutter đã làm được lưu lại nguyên vẹn (tag `archive/flutter-mobile`) và rời khỏi code đang phát triển.
- **Tổng tiến độ MVP: khoảng 15%** (sáng 02/12: 12%). Trước khi đổi phạm vi là 17%, tính theo app.
  - Mức giảm là vì 18 màn app của slice 01, 02 và 4 màn của slice 04 phải làm lại trên web.
  - Backend của các slice đó giữ nguyên và vẫn được tính.
  - Cách tính ở mục 7.
- **Tiến độ sẽ lên nhanh lại.** Backend của slice 01, 02, 04 đã xong và đã kiểm. Các màn web chỉ cần làm một lần cho mọi thiết bị. Mỗi lần kiểm cũng nhanh hơn vì không còn bước build Flutter.
- **Đã xong trong đợt này:**
  - **W0, nền web cho fan: xong.** Bộ test E2E chạy trình duyệt thật trên ba khổ: laptop (Chrome), điện thoại Android (Chrome), iPhone (WebKit, qua HTTPS như thật). Lệnh `just e2e` tự dựng database tạm, SMS giả lập, API và web, chạy xong thì dọn sạch.
  - **Ba hành trình E2E xanh trên cả ba khổ:**
    - người mới đăng ký bằng mã mời và mã SMS, đăng bài, thấy bài trong "Mới nhất" và trên hồ sơ, đăng xuất không để lại gì;
    - xem "Phiên và thiết bị", đổi số điện thoại bằng hai mã (số mới và số cũ);
    - sửa hồ sơ, mở danh sách theo dõi, chọn ai được xem phần giới thiệu.
  - **W2, hồ sơ và tài khoản trên web: gần xong.** Thêm Tài khoản (số điện thoại và ngày sinh đã che), Phiên và thiết bị (đăng xuất từng thiết bị hoặc mọi thiết bị khác), Đổi số điện thoại, Sửa hồ sơ (chọn ai xem từng mục), Quyền riêng tư, danh sách Người theo dõi và Đang theo dõi.
  - **Văn bản pháp lý** (Điều khoản, Chính sách quyền riêng tư, Tiêu chuẩn cộng đồng) xem được không cần đăng nhập. Trước đây link ở trang chào báo không tìm thấy.
  - **E2E tìm ra và đã sửa 4 lỗi mà test đơn vị không thấy:**
    - lần đầu vào web, trang tự tải lại một lần và làm mất cú chạm đầu tiên của người dùng;
    - app đã cài ra màn hình chính mở vào trang giới thiệu thay vì Trang chủ;
    - trang chào trỏ tới văn bản pháp lý chưa có;
    - màn Cài đặt có hai link cùng tên "Quyền riêng tư".
  - **Gỡ cửa đăng nhập bằng mã tĩnh** dành cho tài khoản review của App Store, Google Play. Tính năng này đã bỏ theo CR-295 nhưng code vẫn còn. Giờ mọi lần đăng nhập đều cần mã SMS.
  - 68 test web xanh; 3 hành trình E2E × 3 khổ màn xanh.
- **Đang làm:**
  - Kiểm các commit mới trong bản export sạch rồi đưa vào `main`.
  - Đợt review độc lập toàn bộ web fan: 5 nhóm review, mỗi phát hiện được một nhóm khác phản biện.
  - W4 còn: danh sách người đã thích, sửa bình luận.
  - **Slice 03, admin nền.** Còn màn đăng nhập ADM-01 và E2E bằng khóa ảo.
- **Chờ PO, Compliance:**
  - CR-292, CR-293, CR-294;
  - ba câu hỏi pháp lý mới do chuyển sang website (mục 8).

  Không việc nào bị chặn vì đang chờ.

## 2. Phạm vi mới (CR-295)

- **Một bản web cho mọi thiết bị**, trong thư mục `fan-web/`:
  - điện thoại dưới 768 px có thanh 5 tab ở đáy như app;
  - máy tính bảng và laptop có thanh điều hướng bên trái;
  - máy tính có thêm cột phụ.
- **Cài như app.**
  - Android và máy tính: nút "Cài Hang MU".
  - iPhone: Safari → Chia sẻ → "Thêm vào MH chính".
  - Mất mạng thì hiện trang ngoại tuyến; bản nháp vẫn giữ trên máy.
- **Bảo mật.** Trình duyệt không cầm token đăng nhập: token nằm trong cookie mã hóa do server web giữ.
- **Bỏ:** tài khoản review của Apple và Google, các mục chỉ dành cho store, deep link kiểu app.
- **Đổi cách làm (44 yêu cầu), quy tắc ở server không đổi:**
  - "thiết bị" thành trình duyệt;
  - link mở thẳng trang web;
  - thông báo đẩy dùng Web Push. Trên iPhone chỉ nhận được khi đã cài ra màn hình chính, từ iOS 16.4.
- **Thêm 7 yêu cầu nhỏ cho web:**
  - file cài app (manifest);
  - service worker;
  - ba bố cục theo khổ màn;
  - danh sách trình duyệt hỗ trợ;
  - ngân sách tốc độ tải trang;
  - hai mục cho Web Push.
- Bảng đầy đủ: `docs/change-requests/CR-295-web-thay-app.md`. Cách làm kỹ thuật: `docs/adr/ADR-013-fan-web-pwa.md`.

## 3. Trạng thái từng slice

Theo kế hoạch ở spec 31 §31.6, thêm W0 theo CR-295.

| Slice | Nội dung | Trạng thái |
| --- | --- | --- |
| 00 | Repo, CI, cấu hình và flag, idempotency, audit, outbox, Register | Xong |
| W0 | Nền web cho fan: khung, PWA, phiên qua BFF, bố cục theo khổ màn, E2E | Xong (mục 4) |
| 01 | Đăng ký, đăng nhập bằng OTP, phiên, kiểm tuổi, mã mời beta | Backend xong. Màn web xong: đăng nhập, onboarding, Tài khoản, Phiên và thiết bị, Đổi số; có E2E |
| 02 | Hồ sơ, nickname, mức hiển thị, theo dõi | Backend xong. Màn web xong: hồ sơ, sửa hồ sơ, theo dõi và danh sách theo dõi, quyền riêng tư, cài đặt; có E2E. Còn màn Giao diện (PROF-06) |
| 03 | Admin nền: staff, MFA, phân quyền, xem audit, cấu hình duyệt hai người | **Đang làm, khoảng 30%** (mục 5) |
| 04 | Bài viết chữ, bảng tin, bình luận, Like, chia sẻ | Backend xong, đã review. Màn web xong (W4), có E2E đăng bài; còn danh sách người đã thích, sửa bình luận |
| 05–18 | Theo kế hoạch cũ; phần client làm trên web | Chưa làm |

## 4. W0 chi tiết

Đã xong:

- [x] APR-004, CR-295 (bảng ánh xạ requirement), ADR-013 (cách làm web cho fan).
- [x] Lưu trữ app Flutter; `just check` bỏ bước Flutter.
- [x] Khung `fan-web/` (Next.js, cùng bộ công cụ với admin), trang chào cho khách chưa đăng nhập.
- [x] Cài ra màn hình chính: manifest, icon (thiết kế hư cấu, không logo CLB), trang hướng dẫn cài.
- [x] Service worker: trang ngoại tuyến; không bao giờ lưu dữ liệu cá nhân vào cache; có bản mới thì hiện "Tải lại".
- [x] Phiên đăng nhập qua BFF: token trong cookie mã hóa, tự làm mới, CSRF, mã trình duyệt. Mất mạng lúc làm mới thì giữ phiên.
- [x] Backend nhận `X-Platform: web`; chính sách phiên bản của bản web; độ dài mã OTP lấy từ cấu hình.
- [x] Chưa đăng nhập mà mở trang cần đăng nhập thì sang trang chào, đăng nhập xong quay lại đúng trang đó.
- [x] W1: màn chào, số điện thoại, mã OTP, họ tên và ngày sinh, điều khoản, nickname, xác nhận chủ tài khoản (37 test web).

- [x] Khung điều hướng theo ba khổ màn.
- [x] Test E2E nền (`just e2e`): Chrome khổ laptop và khổ điện thoại, WebKit khổ iPhone qua HTTPS. Ba hành trình, 9 lượt chạy xanh.
- [x] Văn bản pháp lý công khai (LEGAL-01); thành viên mở `/` hoặc app đã cài thì vào thẳng Trang chủ.

## 5. Slice 03 chi tiết

Điều kiện ra của slice: từng vai trò pass ma trận quyền (AC-ADM-01). Chia ba phần theo DEC-067: 03a danh tính, 03b nhân sự và duyệt hai người, 03c cấu hình và audit.

Đã xong và đã vào `main`:

- [x] DEC-067; khung web admin; bảng dữ liệu nhân sự và ma trận quyền 19.3.2.
- [x] Phiên nhân sự, đăng nhập bằng khóa bảo mật FIDO2, xác thực lại, lời mời, kích hoạt, lệnh `hangmu-admin bootstrap`.
- [x] Hàm gọi API chung, BFF với cookie mã hóa, CSP, thanh nhân sự có đồng hồ phiên.

Đã commit, đang kiểm (sửa theo review độc lập, DEC-067 bản 2):

- [x] Khóa đăng nhập sau 5 lần sai kéo dài đủ thời gian; cảnh báo on-call khi bị khóa quá 3 lần trong ngày.
- [x] Cổng admin trả lời giống hệt một đường không tồn tại khi bị từ chối.
- [x] Giới hạn tần suất tính theo từng nhân sự và từng trình duyệt, không còn chung một bộ đếm.
- [x] Từ chối passkey đồng bộ qua đám mây, chỉ nhận khóa bảo mật thật.
- [x] Mã kích hoạt lưu dạng băm có khóa.
- [x] Sai mã 5 lần thì nhân sự chuyển "hết hạn".
- [x] Khởi tạo chỉ chạy được một lần, kể cả khi hai lệnh chạy cùng lúc.

Còn lại:

- [ ] Màn ADM-01 (đăng nhập, kích hoạt, xác thực lại) và E2E bằng khóa ảo.
- [ ] Kiểm chứng loại khóa của công ty (attestation, danh sách AAGUID), chậm nhất khi xong 03b.
- [ ] 03b, 03c.

## 6. Số liệu truy vết

Đếm theo Requirement Register, chỉ tính phạm vi MVP. Sau CR-295: 1 yêu cầu bị bỏ (HM-AUTH-507), 44 yêu cầu đổi cách làm phía client.

| Loại | Tổng MVP | Slice 00–02 | Slice 04 | Slice 03 |
| --- | --- | --- | --- | --- |
| Yêu cầu (HM) | 483 | 57 | 23 | 10 |
| Tiêu chí chấp nhận (AC) | 381 | 25 | 24 | 23 |
| Test case (TC) | 400 | 23 | 19 | 26 |
| Màn hình | 95 | 18 | 4 | 5 |

## 7. Cách tính tổng tiến độ

1. Với mỗi loại ở mục 6, cộng số mục của từng slice nhân với mức hoàn thành của slice, chia cho tổng MVP. Lấy trung bình cộng của bốn loại.
2. Mức hoàn thành hôm nay:
   - slice 00–02 tính 70%: backend và test đã xong, đã kiểm, đã vào `main`; màn web của 01, 02 chưa làm. Màn hình tính 0%;
   - slice 04 tính 60%: backend xong và đã review; màn web chưa làm. Màn hình tính 0%;
   - slice 03 tính 30%; màn hình admin tính 10%.

Kết quả hôm nay: (15,5% + 13,4% + 11,4% + 20,6%) / 4 ≈ **15%**.
- Slice 00–02 tính 90%, slice 04 tính 90%, slice 03 tính 30%.
- 22 màn web (đăng nhập, tài khoản, hồ sơ, cộng đồng, Home, văn bản pháp lý) tính trung bình 87%: màn có E2E tính 90%, màn chưa có E2E tính 80%. Chưa tính 100% vì các commit mới chưa vào `main`.

## 8. Việc chờ PO và Compliance

Không việc nào trong bảng chặn việc đang làm.

| Mã | Nội dung | Khuyến nghị của agent |
| --- | --- | --- |
| CR-292 | "Vào Hang": khán đài trực tuyến của từng trận. Thêm tính năng theo ý tưởng của PO | Xem phương án trong CR |
| CR-293 | Danh sách theo dõi và thống kê dự đoán mặc định chỉ người theo dõi xem được, cho mọi lứa tuổi | Phương án A |
| CR-294 | Bình luận chờ duyệt hiện ở vị trí lúc được duyệt, để không lộ tuổi tác giả 13–15 tuổi | Phương án A |
| CR-295 Q1 | Vận hành dưới dạng website đặt thêm nghĩa vụ pháp lý gì (giấy phép mạng xã hội, nội dung bắt buộc ở chân trang) | Compliance và luật sư trả lời |
| CR-295 Q2 | Website có cần hỏi đồng ý cookie riêng không? Hang MU chỉ dùng cookie đăng nhập và bảo mật | Compliance trả lời |
| CR-295 Q3 | Đếm người dùng thường xuyên và lượt truy cập cho ngưỡng pháp lý khi người dùng vào qua web | Luật sư trả lời |

## 9. Rủi ro và ghi chú

- **Thông báo đẩy trên iPhone** chỉ đến khi người dùng đã cài Hang MU ra màn hình chính, từ iOS 16.4. App sẽ hướng dẫn cài trước khi xin quyền.
- **Chưa có tên miền (X-02).** Cần tên miền để chạy bản web thật và để cài ra màn hình chính (bắt buộc HTTPS).
- **Khóa bảo mật cho nhân sự admin.** Mỗi nhân sự cần khóa FIDO2 phần cứng do công ty cấp (spec 19 S2). Cần chốt loại khóa trước khi nhân sự thật dùng.
- **Danh sách IP được vào admin.** Khi dựng staging và production, Tech Lead phải nhập dải IP của VPN; danh sách trống thì cổng admin đóng.
- **Ghi chú vận hành từ slice 02.** Sau khi deploy cuốn chiếu migration 0012, phải chạy lại bước đặt mức `public` cho người lớn. Chưa có production nên chưa cần làm.
- **Đối chiếu CR-295.** Đợt rà soát requirement cho CR-295 trước đây chỉ chạy xong nhóm chương 17, 21; các chương còn lại agent tự quét theo từ khóa. Hạn mức agent phụ đã mở lại; lượt đối chiếu đầy đủ chạy sau đợt review web.

## 10. Nhật ký cập nhật

| Ngày | Nội dung |
| --- | --- |
| 02–03/12/2026 | W0 xong: bộ E2E `just e2e` chạy ba hành trình trên Chrome khổ laptop và điện thoại, WebKit khổ iPhone qua HTTPS. W2: Tài khoản, Phiên và thiết bị, Đổi số, Sửa hồ sơ, Quyền riêng tư, danh sách theo dõi. Văn bản pháp lý công khai. E2E tìm ra 4 lỗi, đã sửa. Gỡ đăng nhập bằng mã tĩnh của tài khoản review store (bỏ theo CR-295). Sửa lịch sử: commit khung fan-web chưa có test nên `vitest` báo lỗi; test Redis chập chờn khi máy bận. `main` lên `2074320`. 68 test web, 9 lượt E2E xanh. |
| 02/12/2026 (rạng sáng) | W4 trên web: khung điều hướng theo khổ màn, Home, bảng tin, chi tiết bài, bình luận và trả lời, soạn và sửa bài có bản nháp. W2: hồ sơ của tôi, hồ sơ người khác, theo dõi, cài đặt, đăng xuất. Áp các bài học của đợt review app cũ: giữ người được nhắc tên trong nháp, khóa ô khi đang gửi, đếm ký tự như server, làm mới số bài sau khi ghi, không tự thử lại lỗi 4xx. 52 test web. |
| 01/12/2026 (tối) | Nền web: phiên qua BFF, backend nhận bản web, chuyển về đúng trang sau đăng nhập. W1: 7 màn đăng nhập và onboarding trên web, 37 test web xanh. `main` lên `7406321` (2 commit admin đã kiểm). 16 commit của đợt đổi phạm vi đang được kiểm. |
| 01/12/2026 | **Đổi phạm vi theo PO:** bỏ app iOS và Android, làm một bản web responsive cài được như app (APR-004, CR-295, ADR-013). Lưu trữ app Flutter; `just check` bỏ bước Flutter. Dựng khung `fan-web/` cùng phần cài ra màn hình chính, trang ngoại tuyến và báo bản mới. 6 commit admin vào `main` (lên `08ef8ef`). Sửa xong các lỗi review của admin 03a (DEC-067 bản 2). Tính lại tiến độ theo phạm vi mới: khoảng 8%. |
| 28/11/2026 | 14 commit đã kiểm vào `main`: 2 commit sửa app slice 04 và 12 commit admin 03a. Ba commit admin trượt test vì thiếu biến môi trường mới trong `.env.example`; agent sửa lại ba commit đó trên nhánh trước khi vào `main`. 6 commit mới (5 web, 1 backend): hàm gọi API chung, BFF, CSP, `/admin/me` trả thời gian chờ của phiên, chuỗi lỗi và đồng hồ phiên, thanh nhân sự. Đợt review độc lập: 37 phát hiện từ 3 nhóm, đang kiểm chứng. |
| 27/11/2026 (chiều) | 15 commit app slice 04 qua kiểm, `main` lên `213d042`. Bắt đầu slice 03: DEC-067, khung web, bảng dữ liệu nhân sự, phiên, đăng nhập bằng khóa bảo mật, lời mời và kích hoạt. |
| 27/11/2026 | App: COMM-02, COMM-03, COMM-04, khối Home, danh sách bài ở PROF-01, PROF-02 và số bài ở PROF-01. Gồm 11 commit app, 1 commit backend cho số bài và DEC-066. Trước khi làm, bốn lượt đọc spec độc lập tìm ra các chỗ phải sửa: cách hiện giờ tương đối, câu chữ theo đúng copy deck, dòng chờ duyệt R14 trên thẻ bài, menu tác giả trên mọi thẻ bài. 5 commit app của ngày 26/11 đã vào `main`. |
| 26/11/2026 | Backend slice 04 vào `main` (16 commit, đều đã kiểm). Sửa contract: bỏ giá trị mặc định của `reaction_type` vì bộ sinh client Dart không dịch được; dựng lại 6 commit. App: 5 commit gồm bản nháp trên máy, tầng dữ liệu, thẻ bài viết, tab Cộng đồng và COMM-01; 55 test app xanh. Sửa thêm: phiên bị thu hồi giờ đăng xuất hẳn và xóa dữ liệu trên máy. |
| 24/11/2026 (tối) | Review code độc lập phần backend slice 04: 9 phát hiện, đã sửa hết và ghi vào DEC-065 bản 4. Đã commit toàn bộ backend slice 04: 4 commit sửa lỗi, 10 commit tính năng và test. 15 commit đang được kiểm. Thêm test ma trận theo đúng các TC của spec. |
| 24/11/2026 | Lập file này. Phần bài viết của slice 04 vào `main` (11 commit, đều đã kiểm). Slice 02 vào `main` hoàn toàn, gồm 5 lỗi review đã sửa. Bình luận, Like, bảng tin, bài của một người, gợi ý mention và Hành trình 3 có code và test xanh (457 test backend qua). |
| 22/11/2026 | DEC-065 bản 3 sau phản biện về quyền riêng tư và độ khớp spec; CR-294. |
| 21/11/2026 | Slice 02 xong (hồ sơ, theo dõi, mức hiển thị, app di động PROF-01…06, PRIV-01). |
| 18/11/2026 | Slice 01 xong (đăng ký, đăng nhập OTP, phiên, kiểm tuổi). |
| 12/11/2026 | Slice 00 xong; Register được duyệt (gate G1) theo ủy quyền APR-003. |
