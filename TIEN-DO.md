# Tiến độ phát triển Hang MU

File này cho PO theo dõi sản phẩm đã làm tới đâu. Agent cập nhật file sau mỗi đợt việc, trước khi báo cáo.

**Cập nhật lần cuối:** 27/11/2026
**Nhánh đang làm:** `feat/s04-posts`
**`main` đang ở:** `36d01ba`. Mọi commit trên `main` đã qua `just check` trong bản export sạch.

## 1. Tóm tắt

- **Tổng tiến độ MVP: khoảng 15%** (26/11: 14%). Cách tính ở mục 5.
- **Slice 04 đã đủ màn hình trên app.** Bốn màn COMM-01…04, khối Home và danh sách bài ở hồ sơ đã có code và test xanh (81 test app). 13 commit mới đang được kiểm trong bản export sạch.
- **Đã xong, đã vào `main`:**
  - slice 00, 01, 02;
  - toàn bộ backend slice 04: bài viết, bình luận, Like, bảng tin, bài của một người, gợi ý mention, Hành trình 3;
  - app: bản nháp trên máy, tầng dữ liệu, thẻ bài viết, tab Cộng đồng với màn COMM-01.
- **Đang làm: slice 04, phần còn lại.**
  - Kiểm các commit mới trong bản export sạch, rồi đưa vào `main`.
  - Review code độc lập phần app. Đợt review chạy được sau 11:30 hôm nay, khi hạn mức của agent phụ được làm mới.
  - Bàn giao slice.
- **Chờ PO quyết định:** CR-292, CR-293, CR-294 (mục 6). Không có việc nào bị chặn vì đang chờ.

## 2. Trạng thái từng slice

Theo kế hoạch ở spec 31 §31.6.

| Slice | Nội dung | Trạng thái |
| --- | --- | --- |
| 00 | Repo, CI, cấu hình và flag, idempotency, audit, outbox, Register | Xong |
| 01 | Đăng ký, đăng nhập bằng OTP, phiên, kiểm tuổi, mã mời beta | Xong: Hành trình 1, 2 pass |
| 02 | Hồ sơ, nickname, mức hiển thị, theo dõi | Xong: ma trận mức hiển thị pass |
| 03 | Admin nền: staff, MFA, phân quyền, xem audit, cấu hình duyệt hai người | Chưa làm, sẽ làm sau slice 04 |
| 04 | Bài viết chữ, bảng tin, bình luận, Like, chia sẻ | **Đang làm, khoảng 90%** (mục 3) |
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

Đã xong:

- [x] DEC-065: cách áp dụng chương 12, qua ba lượt phản biện độc lập (36 phát hiện). CR-294 đã trình PO.
- [x] Bảng dữ liệu: bài, bình luận, Like, lịch sử sửa, mention.
- [x] Khóa idempotency giữ trong transaction: gửi lại song song vẫn nhận đúng bài đầu tiên.
- [x] Hook kiểm duyệt trước: bài và bình luận của người 13–15 tuổi luôn chờ duyệt.
- [x] Kiểm tra trước khi ghi, giới hạn chống spam, mention.
- [x] API đăng, đọc, sửa, xóa bài.
- [x] Bình luận và trả lời: tombstone, placeholder "Nội dung đã ẩn".
- [x] Like và danh sách người Like.
- [x] Bảng tin "Mới nhất" (có cache) và "Theo dõi".
- [x] Bài của một người; gợi ý mention.
- [x] Test Hành trình 3 (điều kiện ra của slice) và các test ma trận TC-COMM-003, 008, 011, 012, 013, 026, 028, 030.
- [x] Review code độc lập: 9 phát hiện, đã sửa hết. Cụ thể:
  - cờ thông báo trả lời đúng người nhận;
  - gợi ý mention không còn lộ tuổi hay quan hệ chặn;
  - sửa bài lúc chờ duyệt không để lại dấu;
  - nội dung bị gỡ không cho tác giả xóa;
  - chữ toàn ký tự vô hình coi là trống;
  - các lỗi nhỏ về mã lỗi và bộ đếm.

Mọi mục trên đã vào `main`.

App di động, đã vào `main`:

- [x] Bản nháp trên máy, gắn với khóa gửi lần đầu: gửi lại cùng nội dung không tạo bài thứ hai.
- [x] Dữ liệu trên máy xóa khi đăng xuất, khi phiên bị thu hồi, khi tài khoản khác đăng nhập.
- [x] Tầng dữ liệu: đọc bảng tin, bài, bình luận, trả lời; ghi bài, bình luận, Like.
- [x] Thẻ bài viết: Like đổi ngay (sai thì trả lại kèm một thông báo), link mở qua hộp cảnh báo rời app, chia sẻ khi bản build có tên miền.
- [x] Tab Cộng đồng, màn COMM-01: "Mới nhất", "Theo dõi", tải thêm khi cuộn, màn trống; người dưới 13 tuổi không có ô soạn bài.

App di động. Code và test xanh (81 test app), đã commit, đang kiểm trong bản export sạch:

- [x] DEC-066: các điểm spec để ngỏ của phần app, rút từ bốn lượt đọc spec độc lập.
- [x] COMM-02: soạn và sửa bài, bộ đếm ký tự, gợi ý "@", hỏi "Tiếp tục bản nháp?", hỏi "Bỏ bản nháp?" khi rời màn.
- [x] COMM-03: chi tiết bài, bình luận ở ba dạng (bình thường, đã xóa, "Nội dung đã ẩn"), người đã thích, xóa có xác nhận.
- [x] COMM-04: luồng trả lời; ô trả lời có sẵn "@tên" của người được trả lời.
- [x] Khối "Bài mới trong cộng đồng" ở Home; danh sách bài ở PROF-01, PROF-02.
- [x] Số bài ở đầu PROF-01, chỉ đếm bài đã đăng.
- [x] Gửi lại sau khi mất mạng không tạo bài thứ hai, kể cả khi người dùng đã sửa chữ.

Còn lại:

- [ ] Kiểm 13 commit mới trong bản export sạch, rồi đưa vào `main`.
- [ ] Review code độc lập phần app; sửa các phát hiện.
- [ ] Bàn giao slice (`docs/sessions/2026-11-22-s04.md`).

## 4. Số liệu truy vết

Đếm theo Requirement Register, chỉ tính phạm vi MVP.

| Loại | Tổng MVP | Đã xong | Tỷ lệ đã xong | Đang làm ở slice 04 |
| --- | --- | --- | --- | --- |
| Yêu cầu (HM) | 484 | 57 | 11,8% | 23 |
| Tiêu chí chấp nhận (AC) | 381 | 25 | 6,6% | 24 |
| Test case (TC) | 400 | 23 | 5,8% | 19 |
| Màn hình | 95 | 18 | 18,9% | 4 |

"Đã xong" nghĩa là đủ ba điều kiện:

- có code và test tự động trên mọi lớp liên quan (server, app);
- đã kiểm trong bản export sạch;
- đã vào `main`.

Phần đang làm chưa được tính vào cột này.

## 5. Cách tính tổng tiến độ

1. Tính tỷ lệ cho bốn loại ở mục 4 (HM, AC, TC, màn hình), rồi lấy trung bình cộng.
2. Phần đang làm được tính theo mức hoàn thành của slice. Slice 04 hiện tính 90% cho cả bốn loại: backend và đủ bốn màn đã có code và test; còn kiểm, review và bàn giao.

Kết quả hôm nay: (16,1% + 12,2% + 10,0% + 22,7%) / 4 ≈ **15%**.

## 6. Việc chờ PO quyết định

Cả ba CR đều ở trạng thái "Đề xuất – chưa duyệt". Agent không tự áp dụng CR.

| Mã | Nội dung | Khuyến nghị của agent |
| --- | --- | --- |
| CR-292 | "Vào Hang": khán đài trực tuyến của từng trận. Thêm tính năng theo ý tưởng của PO | Xem phương án trong CR |
| CR-293 | Danh sách theo dõi và thống kê dự đoán mặc định chỉ người theo dõi xem được, cho mọi lứa tuổi | Phương án A |
| CR-294 | Bình luận chờ duyệt hiện ở vị trí lúc được duyệt, để không lộ tuổi tác giả 13–15 tuổi | Phương án A |

## 7. Rủi ro và ghi chú

- **Chưa có tên miền (X-02).** App chỉ hiện nút "Chia sẻ" khi bản build có tên miền.
- **Việc chung cho mọi màn, chưa làm** (DEC-066 mục 11). Spec có, nhưng chưa màn nào làm. Agent sẽ làm một đợt riêng sau slice 04:
  - dòng "Mạng chậm, vẫn đang tải…" khi tải quá 8 giây;
  - băng "Không có kết nối mạng" và dữ liệu xem được khi mất mạng;
  - nút "Sao chép mã hỗ trợ" trên màn lỗi.
- **Build app cần mạng.** Thư viện sqlite3 của DB cục bộ tải `sqlite3.dll` lúc build và lúc chạy test. Máy CI phải có mạng, hoặc phải cache sẵn tệp này.
- **Ghi chú vận hành từ slice 02.** Sau khi deploy cuốn chiếu migration 0012, phải chạy lại bước đặt mức `public` cho người lớn. Chưa có production nên chưa cần làm.
- **Phần để sau trong slice 04:** ảnh, upload và CsamGate (slice 06); tìm kiếm (slice 15); gửi thông báo (slice 14). Bản ghi sự kiện đã có sẵn cờ cho phép báo hay không.

## 8. Nhật ký cập nhật

| Ngày | Nội dung |
| --- | --- |
| 27/11/2026 | App: COMM-02, COMM-03, COMM-04, khối Home, danh sách bài ở PROF-01, PROF-02 và số bài ở PROF-01. Gồm 11 commit app, 1 commit backend cho số bài và DEC-066. Trước khi làm, bốn lượt đọc spec độc lập tìm ra các chỗ phải sửa: cách hiện giờ tương đối, câu chữ theo đúng copy deck, dòng chờ duyệt R14 trên thẻ bài, menu tác giả trên mọi thẻ bài. 5 commit app của ngày 26/11 đã vào `main`. |
| 26/11/2026 | Backend slice 04 vào `main` (16 commit, đều đã kiểm). Sửa contract: bỏ giá trị mặc định của `reaction_type` vì bộ sinh client Dart không dịch được; dựng lại 6 commit. App: 5 commit gồm bản nháp trên máy, tầng dữ liệu, thẻ bài viết, tab Cộng đồng và COMM-01; 55 test app xanh. Sửa thêm: phiên bị thu hồi giờ đăng xuất hẳn và xóa dữ liệu trên máy. |
| 24/11/2026 (tối) | Review code độc lập phần backend slice 04: 9 phát hiện, đã sửa hết và ghi vào DEC-065 bản 4. Đã commit toàn bộ backend slice 04: 4 commit sửa lỗi, 10 commit tính năng và test. 15 commit đang được kiểm. Thêm test ma trận theo đúng các TC của spec. |
| 24/11/2026 | Lập file này. Phần bài viết của slice 04 vào `main` (11 commit, đều đã kiểm). Slice 02 vào `main` hoàn toàn, gồm 5 lỗi review đã sửa. Bình luận, Like, bảng tin, bài của một người, gợi ý mention và Hành trình 3 có code và test xanh (457 test backend qua). |
| 22/11/2026 | DEC-065 bản 3 sau phản biện về quyền riêng tư và độ khớp spec; CR-294. |
| 21/11/2026 | Slice 02 xong (hồ sơ, theo dõi, mức hiển thị, app di động PROF-01…06, PRIV-01). |
| 18/11/2026 | Slice 01 xong (đăng ký, đăng nhập OTP, phiên, kiểm tuổi). |
| 12/11/2026 | Slice 00 xong; Register được duyệt (gate G1) theo ủy quyền APR-003. |
