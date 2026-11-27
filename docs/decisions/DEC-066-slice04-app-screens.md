# DEC-066 — Màn hình cộng đồng của app ở slice 04: các điểm spec để ngỏ

| Trường | Nội dung |
| --- | --- |
| ID | DEC-066 |
| Trạng thái | Decided (27/11/2026, theo APR-003). Bản 2 (27/11/2026): đã làm HM-UX-002 và "Sao chép mã hỗ trợ" ở mục 11 |
| Câu hỏi | App làm COMM-02, COMM-03, COMM-04, khối Home và danh sách bài ở PROF-01, PROF-02. Bốn lượt đọc spec độc lập (12.5, 12.10, P-E E.3–E.9, P-F F.2, DEC-065) tìm ra các điểm spec không nói hoặc nói chưa đủ để làm. |
| Bối cảnh | (1) DEC-065 mục 15 nói khi nào dùng lại và khi nào thay Idempotency-Key. Mục này không nói trường hợp chữ đổi sau một câu trả lời chưa phải câu cuối (hết giờ, 5xx). (2) HM-NAV-003 đòi hỏi "Bỏ bản nháp?" khi rời màn soạn có dữ liệu chưa lưu, trong khi HM-COMM-109 tự lưu nháp. (3) `common.error.rate_limited` tính bằng giây, nhưng giới hạn bài theo ngày (R4) có thể chờ tới 00:00. (4) Nhiều chữ hiển thị không có trong copy deck. |
| Phương án | Theo từng mục ở phần Quyết định |
| Khuyến nghị mặc định | Như phần Quyết định |
| BLOCKER / NON-BLOCKER | NON-BLOCKER |
| Chặn gì | Phần app của HM-COMM-101, 103, 105…109, 113, 116, 120…127; AC-COMM-01, 13, 23, 26, 28, 30, 31, 33, 35 |
| Owner | Tech Lead; Content Lead duyệt câu chữ ở mục 10 |
| Hạn | Slice 04 |
| Quyết định · Ngày · Người quyết định · APR | Như dưới, 27/11/2026, agent theo APR-003 |

## Quyết định

1. **Khóa idempotency giữ tới câu trả lời cuối.** Đây là phần làm rõ DEC-065 mục 15.
   - Một bản nháp đã gửi giữ khóa của lần gửi đầu, kể cả khi chữ đổi sau đó, cho tới khi server trả lời cuối.
   - Câu trả lời cuối là 2xx, hoặc 400, 404, 422 (P-F F.2 "Lưu kết quả"). Sau 2xx, bản nháp bị xóa. Sau 400, 404, 422, chữ ở lại và lần gửi sau dùng khóa mới.
   - Hết giờ, mất mạng, 5xx, 409, 429 giữ nguyên khóa.
   - Nếu lần đầu đã tới server, lần gửi chữ khác với cùng khóa nhận 422 `IDEMPOTENCY_KEY_REUSED`, không thành bài thứ hai. App báo "Nội dung trước của bạn có thể đã được gửi. Hãy kiểm tra lại trước khi gửi tiếp." và lần sau dùng khóa mới.
   - Loại: đổi khóa mỗi khi chữ đổi. Cách này tạo bài trùng khi lần đầu đã lưu mà app không nhận được trả lời.
2. **Rời COMM-02 khi có chữ.**
   - App hỏi "Bỏ bản nháp?" (HM-NAV-003), có hai lựa chọn:
     - "Giữ bản nháp": rời màn, giữ nháp; lần mở sau hỏi "Tiếp tục bản nháp?" (HM-COMM-109).
     - "Bỏ": xóa nháp.
   - Đóng hộp thoại thì ở lại màn.
   - Composer bình luận ở COMM-03, COMM-04 tự lưu nháp theo từng nơi trả lời và không hỏi khi rời màn. Đây là ô nhập trong màn đọc, không phải màn soạn.
3. **Chờ rate limit lâu.**
   - Dưới 60 giây dùng `common.error.rate_limited`.
   - Dưới 1 giờ: "Bạn thao tác hơi nhanh. Thử lại sau {minutes} phút nhé."
   - Từ 1 giờ: "Bạn đã dùng hết lượt cho lúc này. Thử lại lúc {time} nhé.", theo giờ trên máy.
   - Cả ba kèm `haptic.warning` (P-E E.8).
4. **Bộ đếm ký tự.**
   - Composer bình luận dùng cùng ngưỡng với COMM-02: hiện khi còn tối đa 10% giới hạn, ở đây là `comm.comment.max_chars`.
   - App đếm như server: số code point của chữ đã bỏ khoảng trắng hai đầu.
   - Chữ chỉ có khoảng trắng hoặc ký tự vô hình coi là trống: không bật được nút gửi.
5. **Composer trả lời ở COMM-04 có sẵn mention** (12.5).
   - Ô nhập bắt đầu bằng "@nickname " của người được trả lời. Áp cho cả bình luận cấp 1, không áp khi người đó là chính mình.
   - Mention này gửi trong `mention_user_ids`. Server kiểm lại như mọi mention: không hợp lệ thì thành chữ thường.
   - Ô nhập chỉ thành bản nháp khi người dùng gõ thêm.
   - Bình luận cấp 1 chưa `published` (kể cả của chính mình), tombstone và placeholder không nhận trả lời: COMM-04 không có ô trả lời.
   - Sửa bình luận của chính mình vẫn mở ô nhập ở chế độ sửa.
6. **Feed "Theo dõi" trống khi đã theo dõi người khác.**
   - Câu "Bạn chưa theo dõi ai…" của AC-COMM-30 chỉ đúng khi chưa theo dõi ai.
   - Khi đã theo dõi mà feed trống, app hiện "Những người bạn theo dõi chưa có bài nào. Xem các bài mới nhất trong cộng đồng nhé.", cùng CTA "Xem bài mới nhất".
7. **Thao tác trên thẻ bài.**
   - Mọi thẻ bài (COMM-01, Home, PROF-01, PROF-02) có menu của tác giả theo 12.5 COMM-01:
     - "Sửa" trong `comm.edit.window_minutes`, khi bài chờ duyệt hoặc đã đăng, không có với người dưới 13 tuổi. Sửa xong thì mở COMM-03.
     - "Xóa" qua sheet nêu hậu quả (HM-UX-005), không có với bài bị gỡ hoặc bị từ chối.
   - Thẻ bài chờ duyệt của tác giả có dòng R14 `comm.post.status.pending` (AC-COMM-13, cả ở PROF-01).
   - Số Like trên bài và bình luận ở COMM-03, COMM-04 bấm được để mở danh sách người đã thích (HM-COMM-121). Nút tim chỉ để Like.
8. **Nội dung không hiện.**
   - COMM-03 nhận 404 thì hiện NAV-06: một thông điệp chung (HM-NAV-008) và "Về trang chủ". Lối vào LEGAL-02 có ở slice 07.
   - COMM-04 nhận 404 thì về COMM-03 theo bảng route của P-E; COMM-03 tự kiểm lại bài.
9. **Khối Home** "Bài mới trong cộng đồng" không có link "Xem tất cả": lối ra của NAV-02 (P-E) không có COMM-01, và tab bar đã có tab Cộng đồng. Bấm bài thì mở COMM-03. Khối trống hiện "Hãy mở màn cuộc thảo luận đầu tiên" và nút "Đăng bài" (P-E H7), không có nút với người dưới 13 tuổi.
10. **Câu chữ spec chưa có.** Agent viết, ở trạng thái nháp chờ Content Lead duyệt. Tất cả nằm trong `mobile/lib/l10n/app_vi.arb`.
    - Tiêu đề màn: "Bài viết", "Tạo bài viết", "Sửa bài viết", "Trả lời".
    - Nút và chữ gợi ý: "Đăng", "Lưu", "Gửi", "Viết bình luận…", "Viết trả lời…", "Trả lời {name}", "Đang sửa bình luận", "Giữ bản nháp", "Đóng", "Sửa lại".
    - Sheet xóa nêu hậu quả: "Xóa bài viết này?", "Xóa bình luận này?" và hai câu hậu quả.
    - Chữ khác: "Người đã thích", "Đã xóa bài viết", "Chưa có bình luận.", "Chưa có bài viết.", "Xem thêm bài", "Bài viết".
    - Bình luận chờ duyệt: "Bình luận đang chờ kiểm duyệt. Hiện chỉ bạn nhìn thấy bình luận này.", cùng giọng với `comm.post.status.pending`.
    - Lỗi theo mã, spec chưa có chữ:
      - `COMM_CONTENT_BLOCKED`: hook chưa có lý do theo `modr.reason.<code>`, slice 05 thay bằng lý do cụ thể.
      - `COMM_EDIT_WINDOW_CLOSED`, `PRECONDITION_FAILED`, `ACCOUNT_RESTRICTED`, `MINR_AGE_RESTRICTED`.
      - `COMM_COMMENTS_CLOSED`: dùng "Bình luận đã bị khóa".
11. **Để sau, ngoài phần app của slice 04.** Các mục này ghi trong `TIEN-DO.md`.
    - Dùng chung cho mọi màn:
      - HM-UX-002: thêm "Mạng chậm, vẫn đang tải…" và "Thử lại" khi tải quá `ui.loading.slow_notice_seconds`. Khóa này đánh dấu `client: true`. Đã làm ở bản 2, cho mọi màn của slice 01–04.
      - "Sao chép mã hỗ trợ" trên màn lỗi: app giữ `request_id` của lỗi. Đã làm ở bản 2.
      - NAV-05 và dữ liệu ngoại tuyến (Home H8, COMM-01 Off): cần nguồn trạng thái mạng và cache theo người dùng. Làm một lượt riêng.
    - Mention hợp lệ hiển thị khác chữ thường: API chưa trả vị trí mention.
    - Mở từ thông báo tới đúng một trả lời: slice 14.
12. **"Số bài" ở hồ sơ.**
    - Cách đếm: số bài `published` của người đó, giống nhau với mọi người xem (như R9). Bài chờ duyệt không tính, để con số không cho biết bài nào đang chờ duyệt, tức không lộ tuổi tác giả 13–15 tuổi.
    - Dữ liệu: `profile_counters.posts_count` (11 §11.6) cập nhật trong cùng transaction khi bài vào hoặc ra khỏi trạng thái `published`.
    - Hiển thị: header PROF-01 (11 §11.5).
    - Làm ở lượt tiếp theo của slice 04, cùng contract `ProfileCounts.posts`.
