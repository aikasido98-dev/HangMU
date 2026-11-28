# Tiến độ phát triển Hang MU

File này cho PO theo dõi sản phẩm đã làm tới đâu. Agent cập nhật file sau mỗi đợt việc, trước khi báo cáo.

**Cập nhật lần cuối:** 28/11/2026
**Nhánh đang làm:** `feat/s03-admin`
**`main` đang ở:** `2752e0b`. Mọi commit trên `main` đã qua `just check` trong bản export sạch.

## 1. Tóm tắt

- **Tổng tiến độ MVP: khoảng 17%** (27/11: 15%). Cách tính ở mục 6.
- **Slice 04 đã vào `main` toàn bộ:** backend, đủ bốn màn app COMM-01…04, khối Home, bài ở hồ sơ.
  - Đợt review độc lập phần app (27–28/11) tìm ra 7 lỗi ở tầng dữ liệu. Lỗi nặng nhất: mất mạng đúng lúc làm mới phiên thì app đăng xuất và xóa bản nháp.
  - Các lỗi đang được kiểm chứng lại, sẽ sửa trước khi bàn giao slice.
- **Slice 03 (admin nền) đang làm, khoảng 25%.**
  - Phần backend danh tính đã vào `main`: bảng nhân sự, phiên, đăng nhập bằng khóa bảo mật, xác thực lại, lời mời và kích hoạt, lệnh khởi tạo.
  - Web admin đã có BFF giữ phiên trong cookie mã hóa, chống CSRF, CSP và thanh nhân sự. 6 commit mới (5 web, 1 backend) đang được kiểm.
- **Review độc lập phần admin:** 30 phát hiện về backend admin và DEC-067, đang kiểm chứng. Đáng chú ý:
  - khóa đăng nhập sau 5 lần sai có thể mở sớm;
  - mọi lượt đăng nhập dùng chung một hạn mức theo địa chỉ của BFF;
  - passkey đồng bộ qua điện thoại vẫn đăng ký được;
  - lệnh khởi tạo in cả link lẫn mã ra một chỗ.
  Agent sửa hết trước khi làm tiếp 03b.
- **Chờ PO quyết định:** CR-292, CR-293, CR-294 (mục 7). Không có việc nào bị chặn vì đang chờ.

## 2. Trạng thái từng slice

Theo kế hoạch ở spec 31 §31.6.

| Slice | Nội dung | Trạng thái |
| --- | --- | --- |
| 00 | Repo, CI, cấu hình và flag, idempotency, audit, outbox, Register | Xong |
| 01 | Đăng ký, đăng nhập bằng OTP, phiên, kiểm tuổi, mã mời beta | Xong: Hành trình 1, 2 pass |
| 02 | Hồ sơ, nickname, mức hiển thị, theo dõi | Xong: ma trận mức hiển thị pass |
| 03 | Admin nền: staff, MFA, phân quyền, xem audit, cấu hình duyệt hai người | **Đang làm, khoảng 25%** (mục 4) |
| 04 | Bài viết chữ, bảng tin, bình luận, Like, chia sẻ | **Đã vào `main`, khoảng 95%**: còn sửa lỗi review và bàn giao (mục 3) |
| 05 | Báo cáo, chặn, lọc từ khóa, hàng duyệt, xử phạt, kháng nghị | Chưa làm |
| 06 | Ảnh và pipeline media (sau flag) | Chưa làm |
| 07 | Đồng ý, văn bản pháp lý, xóa tài khoản, xuất dữ liệu | Chưa làm |
| 08 | Dữ liệu bóng đá, Match Center | Chưa làm |
| 09 | Dự đoán | Chưa làm |
| 10 | Chấm điểm, bảng xếp hạng | Chưa làm |
| 11 | Chat 1:1 và nhóm | Chưa làm |
| 12 | Match Room | Chưa làm |
| 13 | Trợ lý AI | Chưa làm |
| 14 | Thông báo, push, deep link | Chưa làm |
| 15 | Tìm kiếm | Chưa làm |
| 16 | Analytics | Chưa làm |
| 17 | Trẻ em và phụ huynh, giới hạn thời gian chơi | Chưa làm |
| 18 | Hardening, load test, hồ sơ store | Chưa làm |

## 3. Slice 04 chi tiết

Điều kiện ra của slice: Hành trình 3 pass (đăng bài, gửi lại cùng khóa), không có ảnh.

Đã xong và đã vào `main`:

- [x] DEC-065: cách áp dụng chương 12, qua ba lượt phản biện độc lập (36 phát hiện). CR-294 đã trình PO.
- [x] Backend: bài, bình luận và trả lời, Like, bảng tin "Mới nhất" và "Theo dõi", bài của một người, gợi ý mention.
- [x] Khóa idempotency giữ trong transaction; kiểm duyệt trước cho người 13–15 tuổi; giới hạn chống spam.
- [x] Test Hành trình 3 (điều kiện ra của slice) và các test ma trận của spec.
- [x] Review code độc lập phần backend: 9 phát hiện, đã sửa hết.
- [x] DEC-066: các điểm spec để ngỏ của phần app.
- [x] App: bản nháp trên máy gắn với khóa gửi lần đầu, tầng dữ liệu, thẻ bài viết.
- [x] App: COMM-01 bảng tin; COMM-02 soạn và sửa bài; COMM-03 chi tiết bài và bình luận; COMM-04 luồng trả lời.
- [x] App: khối "Bài mới trong cộng đồng" ở Home; bài và số bài ở PROF-01, PROF-02.
- [x] App: "Mạng chậm, vẫn đang tải…" khi tải lâu; màn lỗi có "Sao chép mã hỗ trợ".
- [x] 84 test app, kiểm trong bản export sạch.

Còn lại:

- [ ] Sửa các lỗi của đợt review phần app sau khi kiểm chứng. Đã biết:
  - mất mạng lúc làm mới phiên thì bị đăng xuất, mất bản nháp;
  - bản nháp không giữ người được nhắc tên, nên gửi lại sau khi mở lại app có thể ra bài thứ hai;
  - số bài ở hồ sơ và khối Home không cập nhật ngay sau khi sửa hay xóa;
  - bình luận gốc trên COMM-04 không cập nhật sau khi sửa;
  - chữ gõ trong lúc đang gửi bình luận bị xóa;
  - phiên bị thu hồi khi app đang tắt vẫn để lại bản nháp;
  - bộ đếm ký tự đếm khác server với chữ Việt dạng tổ hợp.
- [ ] Nhóm review màn hình app đang chạy lại (lượt trước dừng vì hết hạn mức agent phụ).
- [ ] Bàn giao slice (`docs/sessions/2026-11-22-s04.md`).

## 4. Slice 03 chi tiết

Điều kiện ra của slice: từng vai trò pass ma trận quyền (AC-ADM-01). Chia ba phần theo DEC-067: 03a danh tính, 03b nhân sự và duyệt hai người, 03c cấu hình và audit.

Đã xong và đã vào `main`:

- [x] DEC-067: cách áp dụng chương 19.
- [x] Khung web admin (Next.js) và client TypeScript sinh từ contract; bước kiểm web trong `just check`.
- [x] Bảng dữ liệu nhân sự, phiên, khóa bảo mật, lời mời, approval, lịch sử cấu hình. Ma trận quyền 19.3.2 seed đủ.
- [x] Phiên nhân sự:
  - hết hạn khi không dùng và khi quá thời gian tối đa;
  - cổng admin trả 404 với IP ngoài danh sách cho phép;
  - quyền kiểm ở server với mọi request.
- [x] Đăng nhập bằng khóa bảo mật FIDO2. Không có mật khẩu, SMS hay TOTP. Có xác thực lại trước lệnh nhạy cảm và khóa tạm sau nhiều lần sai.
- [x] Lệnh `hangmu-admin bootstrap`:
  - tạo hai super admin đầu tiên và tài khoản break-glass niêm phong;
  - lời mời dùng một lần, kèm mã 8 ký tự;
  - sai mã 5 lần thì lời mời bị hủy.

Đã commit, đang kiểm trong bản export sạch:

- [x] Mọi lệnh gọi API của web đi qua một hàm chung: gửi CSRF token, gặp lệnh nhạy cảm thì mở hộp chạm khóa, phiên hết thì về trang đăng nhập.
- [x] BFF: phiên nằm trong cookie mã hóa mà trình duyệt không đọc được; lệnh ghi phải đến từ đúng trang admin và có CSRF token.
- [x] CSP với nonce mới cho từng trang; chưa đăng nhập thì vào thẳng trang đăng nhập.
- [x] Thanh nhân sự trên mọi màn: tên, vai trò, đồng hồ phiên còn lại, nút đăng xuất.

Còn lại của 03a:

- [ ] Sửa các phát hiện của đợt review phần admin.
- [ ] Màn ADM-01:
  - đăng nhập bằng khóa;
  - trang kích hoạt `/activate/{token}`;
  - hộp chạm khóa để xác thực lại.
- [ ] Test E2E bằng khóa ảo của trình duyệt (TC-ADM-003).

Sau đó:

- [ ] 03b: duyệt hai người, quản lý nhân sự, rà soát quyền, break-glass, ADM-10.
- [ ] 03c: cấu hình có khoảng cho phép (ADM-08), kill switch, tra audit (ADM-09), niêm phong audit, ADM-02, test ma trận quyền TC-ADM-001.

## 5. Số liệu truy vết

Đếm theo Requirement Register, chỉ tính phạm vi MVP.

| Loại | Tổng MVP | Đã xong | Tỷ lệ đã xong | Đang làm ở slice 04 | Đang làm ở slice 03 |
| --- | --- | --- | --- | --- | --- |
| Yêu cầu (HM) | 484 | 57 | 11,8% | 23 | 10 |
| Tiêu chí chấp nhận (AC) | 381 | 25 | 6,6% | 24 | 23 |
| Test case (TC) | 400 | 23 | 5,8% | 19 | 26 |
| Màn hình | 95 | 18 | 18,9% | 4 | 5 |

"Đã xong" nghĩa là đủ ba điều kiện:

- có code và test tự động trên mọi lớp liên quan (server, app, web);
- đã kiểm trong bản export sạch;
- đã vào `main`.

Phần của slice chưa bàn giao chưa được tính vào cột "Đã xong".

## 6. Cách tính tổng tiến độ

1. Tính tỷ lệ cho bốn loại ở mục 5 (HM, AC, TC, màn hình), rồi lấy trung bình cộng.
2. Phần đang làm được tính theo mức hoàn thành của slice:
   - slice 04 tính 95%: đã vào `main`, còn sửa lỗi review và bàn giao;
   - slice 03 tính 25%: backend danh tính và nền web đã có; còn màn ADM-01, E2E, 03b và 03c.

Kết quả hôm nay: (16,8% + 14,1% + 11,9% + 24,3%) / 4 ≈ **17%**.

## 7. Việc chờ PO quyết định

Cả ba CR đều ở trạng thái "Đề xuất – chưa duyệt". Agent không tự áp dụng CR.

| Mã | Nội dung | Khuyến nghị của agent |
| --- | --- | --- |
| CR-292 | "Vào Hang": khán đài trực tuyến của từng trận. Thêm tính năng theo ý tưởng của PO | Xem phương án trong CR |
| CR-293 | Danh sách theo dõi và thống kê dự đoán mặc định chỉ người theo dõi xem được, cho mọi lứa tuổi | Phương án A |
| CR-294 | Bình luận chờ duyệt hiện ở vị trí lúc được duyệt, để không lộ tuổi tác giả 13–15 tuổi | Phương án A |

## 8. Rủi ro và ghi chú

- **Chưa có tên miền (X-02).** App chỉ hiện nút "Chia sẻ" khi bản build có tên miền.
- **Khóa bảo mật cho nhân sự.** Mỗi nhân sự admin cần khóa FIDO2 phần cứng do công ty cấp (spec 19 S2). Trước khi mở production cần chốt loại khóa, để server chỉ nhận đúng các khóa đó.
- **Danh sách IP được vào admin.** Cổng admin chỉ mở cho IP của VPN doanh nghiệp. Khi dựng staging và production, Tech Lead phải nhập dải IP. Danh sách trống thì cổng admin đóng.
- **Băng "Không có kết nối mạng" trên app chưa làm** (DEC-066 mục 11). Agent làm một đợt riêng sau slice 04.
- **Build app cần mạng.** Thư viện sqlite3 của DB cục bộ tải `sqlite3.dll` lúc build và lúc chạy test. Máy CI phải có mạng, hoặc phải cache sẵn tệp này.
- **Ghi chú vận hành từ slice 02.** Sau khi deploy cuốn chiếu migration 0012, phải chạy lại bước đặt mức `public` cho người lớn. Chưa có production nên chưa cần làm.
- **Phần để sau trong slice 04:** ảnh, upload và CsamGate (slice 06); tìm kiếm (slice 15); gửi thông báo (slice 14).
- **Hạn mức agent phụ.** Đợt review 27/11 dừng giữa chừng vì hết hạn mức 5 giờ; agent đã chạy tiếp phần còn lại sáng 28/11.

## 9. Nhật ký cập nhật

| Ngày | Nội dung |
| --- | --- |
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
