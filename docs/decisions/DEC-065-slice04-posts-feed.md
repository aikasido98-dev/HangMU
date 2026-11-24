# DEC-065 — Áp dụng chương 12 ở slice 04: bài viết chữ, bảng tin, bình luận, Like, chia sẻ

| Trường | Nội dung |
| --- | --- |
| ID | DEC-065 |
| Trạng thái | Decided (22/11/2026, theo APR-003). Bản 3: sửa sau ba lượt phản biện độc lập. Lượt dữ liệu và đồng thời có 13 phát hiện. Lượt độ khớp spec và lượt quyền riêng tư, an toàn trẻ em có 23 phát hiện. Bản 4 (24/11/2026): sửa sau review code độc lập (9 phát hiện; các mục 3, 8, 9, 10, 11, 12, 16). |
| Câu hỏi | Slice 04 (31 §31.6) làm bài viết chữ, feed, bình luận, Like và chia sẻ. Điều kiện ra: Hành trình 3 không ảnh (30 §30.7: đăng bài, gửi lại cùng key). Chương 12 dựa vào hook kiểm duyệt của 18 (slice 05), pipeline ảnh (06), thời gian chơi (17) và thông báo (14). Cần một cách làm duy nhất cho các điểm chưa có hoặc để ngỏ. |
| Bối cảnh | (1) `PremodPolicy.evaluate` (18 §18.3.4) có 9 dòng luật. Danh sách từ khóa, strike, ảnh và hàng duyệt ADM-16 thuộc slice 05, 06. (2) R4 đếm bài theo ngày giờ Việt Nam, bình luận theo giờ. (3) Ẩn hồ sơ (DEC-064 mục 2) và hiển thị nội dung (R16) dùng tiêu chí khác nhau. (4) Tên miền chia sẻ chưa chọn (X-02, P-E E.1). (5) AC-COMM-01 đòi mọi request gửi lại song song nhận cùng bài, trong khi kho idempotency hiện tại trả 409 khi request đầu chưa xong (AC-API-11). (6) Nội dung công khai với mọi lứa tuổi (22.5), nên dấu vết kiểm duyệt trước của tác giả 13–15 tuổi không được thành kênh lộ tuổi (luật cứng "không bao giờ lộ tuổi của người khác"). |
| Phương án | Theo từng mục ở phần Quyết định; phương án bị loại ghi ở cuối mỗi mục |
| Khuyến nghị mặc định | Như phần Quyết định |
| BLOCKER / NON-BLOCKER | NON-BLOCKER |
| Chặn gì | HM-COMM-001, 101, 103, 105…116, 120…127. AC-COMM-01…04, 11…15, 23…33, 35…37, 39, với các phần dời đi: tìm kiếm của AC-COMM-02 sang slice 15; ảnh của AC-COMM-29 và upload của AC-COMM-32, 39 sang slice 06. AC-COMM-16…22, 34 và HM-COMM-117…119 (ảnh, upload) thuộc slice 06; AC-COMM-38 thuộc slice 17. |
| Owner | Tech Lead; Safety Lead xem các mục 2, 5, 6, 11, 12 và 16 |
| Hạn | Slice 04 |
| Quyết định · Ngày · Người quyết định · APR | Như dưới, 22/11/2026, agent theo APR-003. |

## Quyết định

1. **Phạm vi.**
   - Slice 04 làm:
     - bài viết chữ; feed "Mới nhất" và "Theo dõi"; chi tiết bài;
     - bình luận hai cấp và luồng trả lời;
     - sửa trong thời hạn có lịch sử; xóa;
     - Like bài và bình luận, danh sách người Like;
     - mention và gợi ý mention;
     - `GET /users/{id}/posts`;
     - link chia sẻ, cảnh báo rời app, route trong app `/post/{id}`;
     - khối Home "Bài mới trong cộng đồng";
     - sự kiện outbox của 12.8.
   - Để sau:
     - ảnh, `POST /media/uploads` và CsamGate (06);
     - tìm kiếm (15);
     - danh sách từ khóa, strike, hàng duyệt ADM-16, `ACCOUNT_RESTRICTED` theo scope, `moderation_notice_id` của `GET /posts/{id}` (05);
     - thời gian chơi R45, `CommunityActivityReader` R47, `suspected_age_band` (17);
     - thông báo và mở link ngoài app bằng scheme, App Links (14);
     - analytics (16).
2. **Hook kiểm duyệt trước.**
   - Interface `PremodPolicy.evaluate` đúng 18 §18.3.4, đặt ở module MODR (`app/modules/moderation`). Hook trả `decision`, `reason_code`, `show_support`, `audience_restriction` và, khi `decision = mask`, bản che để hiển thị.
   - COMM lưu bản gốc ở `body` và bản che ở cột thêm `body_masked` của `posts`, `comments`, như `body_masked` ở 13.7:
     - người đọc thấy bản che;
     - lịch sử sửa, snapshot báo cáo (R15) và ADM-07 dùng bản gốc.
     Đây là cách 18 §18.3.4 dòng 7 ("lưu bản gốc, hiển thị bản che") khớp với câu "lưu bản che" của R40. Chương 18 sở hữu hook nên thắng.
   - Slice 04 làm các dòng không cần dữ liệu của slice 05, 06:
     - dòng 2: tác giả `13_15` thì `hold` (`minor_premod`);
     - dòng 3: bài có link hoặc ảnh thì `hold` (`new_account_media_link`) khi tài khoản là "tài khoản mới" theo mục 4;
     - dòng 9: còn lại `allow`.
   - Các dòng 1, 1a, 4, 5, 6, 7, 8 vào cùng danh sách từ khóa, strike, ảnh. Test dùng stub trả đủ bốn kết quả (TC-COMM-007, TC-COMM-027).
   - Nội dung `hold` nằm ở `pending_moderation` cho tới khi slice 05 có hàng duyệt. Yêu cầu tới slice 05:
     - tạo case `premod` cho các nội dung đang chờ khi hàng duyệt ra đời;
     - duyệt lại một bài đã từng đăng thì giữ `published_at` đầu tiên (mục 16).
   - COMM tự giữ bất biến R40 (tác giả `13_15` luôn `pending_moderation`) dù hook trả gì, trừ `reject`.
3. **Kiểm tra trước khi ghi.** Theo thứ tự, dừng ở lỗi đầu tiên:
   1. token phải có scope `user` (`limited.*` nhận 403 `SCOPE_INSUFFICIENT`, DEC-048);
   2. `age_review_lock` trả 403 `MINR_AGE_RESTRICTED` cho mọi lệnh ghi trừ xóa nội dung của mình (R46);
   3. `under_13` trả 403 `MINR_AGE_RESTRICTED` cho tạo, sửa bài và bình luận, và cho gợi ý mention; Like và bỏ Like được phép (R39);
   4. có `media_ids`:
      - dưới 16 tuổi: 403 `MINR_AGE_RESTRICTED` (R39 chạy trước gate);
      - còn lại: 403 `FEATURE_DISABLED`, vì CsamGate của R20 (flag, kill switch và nguồn hash đã xác thực) luôn đóng trước slice 06. Slice 06 thêm phần còn lại theo thứ tự: số ảnh ≤ `comm.post.max_images` (422), rồi kiểm R29;
   5. chưa đồng ý điều khoản hiện hành trả 403 `CONSENT_REQUIRED` (HM-COMM-123);
   6. kiểm dữ liệu (R1, R2, số mention của R7). Chữ không có ký tự nào nhìn thấy được (chỉ khoảng trắng, ký tự vô hình như zero-width) coi là trống, như trường hồ sơ ở DEC-064 mục 6;
   7. giới hạn R4;
   8. hook.

   Lệnh sửa (`PATCH`) đọc `If-Match` trong handler, không qua dependency. Sau các bước 1–5, thứ tự là:
   1. không phải tác giả hoặc không còn thấy: 404;
   2. thiếu `If-Match`: 428;
   3. lệch version: 412 kèm `current_version`;
   4. quá thời hạn: 409 `COMM_EDIT_WINDOW_CLOSED`;
   5. trạng thái không sửa được: 409 `STATE_TRANSITION_INVALID`.

   Nhờ vậy người không phải tác giả luôn nhận 404 (TC-COMM-006).

   `POST /posts/{id}/comments`, sau các bước 1–5:
   1. bài không hiện với người viết theo mục 5: 404;
   2. bài khác `published` hoặc `comments_locked`: 409 `COMM_COMMENTS_CLOSED`. Chỉ tác giả của bài chưa đăng, hoặc người xem bài đã khóa, gặp mã này (AC-COMM-24);
   3. có `parent_comment_id`: bình luận đó phải thuộc bài và hiện đầy đủ với người viết, tức là `published`, tác giả hiện, không có quan hệ chặn, không phải placeholder `hidden_for_minor`. Nếu là trả lời, bình luận cấp 1 của nó cũng phải hiện đầy đủ. Sai một điều kiện thì trả 404 như bình luận không tồn tại. Không nhận trả lời dưới tombstone. Mention tự thêm của R3 chỉ lấy từ bình luận đã qua kiểm tra này;
   4. sau đó như các bước 6–8.

   `COMM_COMMENTS_CLOSED` có ở 12.6 và AC-COMM-24 nhưng không nằm trong danh sách mã mới của 12.6 lẫn P-F F.3. Mã này đăng ký là mã của COMM.
4. **Giới hạn chống spam (R4) và "tài khoản mới".**
   - "Tài khoản mới" là tài khoản tạo chưa đủ `modr.premod.new_account_hours`, hoặc có `age_band = 16_17`. Ô 16_17 của 22.5 ghi "quy tắc như người lớn mới"; chương 22 sở hữu luật dưới 18 tuổi (APR-002) và cách đọc chặt hơn thắng.
   - Định nghĩa này dùng chung cho:
     - giới hạn R4;
     - trần mention của R7;
     - dòng 3 của hook.
   - Bài: đếm bài tác giả tạo từ 00:00 giờ Việt Nam hôm nay. Bình luận: đếm trong 60 phút trượt. Cả hai đếm mọi trạng thái kể cả đã xóa, để xóa rồi gửi lại không lách được giới hạn (người `13_15`, vốn luôn chờ duyệt, cũng bị đếm).
   - Đếm trong DB, cùng transaction với lệnh ghi, sau khi khóa dòng `users` của tác giả `FOR NO KEY UPDATE`, nên hai request cùng lúc không vượt được giới hạn.
   - Vượt giới hạn: 429 `RATE_LIMITED`. `Retry-After` là:
     - với bài: số giây tới 00:00 hôm sau;
     - với bình luận: tới khi bình luận thứ (số đã gửi − giới hạn + 1), tính từ cũ nhất, ra khỏi cửa sổ.
   - Cộng thêm lớp `write` (`ratelimit.ugc_write.per_minute`) cho tạo và sửa.
5. **Một điều kiện hiển thị cho mọi đường đọc (R16, R42, HM-COMM-112).**
   - Bài hiện với người xem khi:
     - `status = published`;
     - tác giả không `deleted`, không đang chờ xóa và không bị `guardian_pending_lock`;
     - không có quan hệ chặn hai chiều;
     - bài là `audience_restriction = all`, hoặc người xem là người lớn, hoặc người xem là tác giả.
   - Bình luận áp cùng các điều kiện cho tác giả của nó, khi bài của nó hiện.
   - "Người lớn" ở đây (bảo vệ người xem) là `age_band = 18_plus` và không `age_review_lock`. `unknown` không phải người lớn. Tài khoản đang xét tuổi đọc theo nhóm nghi ngờ, luôn nhỏ hơn (18 §18.3.3); slice 05/17 nối `suspected_age_band`.
   - Ở các phép lọc bảo vệ người khác (mục 9, 11, 12), người gọi `unknown` hay đang xét tuổi được coi là người lớn, như DEC-064 mục 2.
   - Tác giả `suspended`, `restricted` vẫn hiện bài (R16), dù hồ sơ của họ ẩn với người khác (DEC-064 mục 2).
   - Bài của tác giả dưới 16 tuổi hiện với mọi người theo 22.5 (đọc không bị hạn chế), nhưng người lớn chạm vào tác giả thì nhận 404 của hồ sơ.
   - `guardian_pending_lock` thêm vào vì đó là tài khoản trẻ chưa có đồng ý của phụ huynh. Đây là cách đọc an toàn hơn R16.
   - Tác giả xem bài của mình ở mọi trạng thái trừ `deleted` qua `GET /posts/{id}`, PROF-01 và `GET /users/{me}/posts`, và thấy bình luận, trả lời đang chờ duyệt của chính mình trong luồng (có trạng thái, không tính vào bộ đếm).
   - Mọi bộ lọc nằm trong truy vấn keyset, trước `LIMIT n+1`, nên trang luôn đủ và cursor không mang ID của dòng bị ẩn.
6. **Bình luận, tombstone và placeholder.**
   - Cấp 1 sắp tăng dần theo (`created_at`, `id`); trả lời cũng vậy. Trả lời một trả lời thì gắn vào bình luận cấp 1 và tự thêm mention tác giả được trả lời nếu hợp lệ (R3, mục 3).
   - (a) **Tombstone**, chỉ khi bình luận cấp 1 không hiện mà còn ít nhất một trả lời hiện; không còn trả lời hiện thì bỏ hẳn (HM-COMM-105, 18 §18.3.3). Tombstone không có tác giả, không có nội dung. Loại xét theo thứ tự ưu tiên:
     1. `deleted`: bình luận `deleted` hoặc `rejected` (12.4), hoặc tài khoản tác giả đã xóa (20.3.4);
     2. `removed`: bình luận `hidden` hoặc `removed`;
     3. `unavailable`: bình luận đang chờ duyệt của người khác, quan hệ chặn, tác giả đang chờ xóa hoặc bị khóa chờ phụ huynh.
   - (b) **Placeholder `hidden_for_minor`** ("Nội dung đã ẩn"): bình luận `adults_only` mà người xem không phải người lớn (mục 5) và không phải tác giả thì luôn hiện placeholder, ở cả cấp 1 lẫn trả lời, có trả lời hay không (R42, AC-COMM-35). (a) đứng trước (b).
   - Placeholder và tombstone không nhận trả lời, không nhận Like (404). App ẩn nút Trả lời, Like trên chúng.
   - `GET /comments/{id}/replies` trả 404 trừ khi bài hiện với người xem và bình luận cấp 1 hiện, hoặc đang hiện dưới dạng tombstone hay placeholder với người đó. Bình luận cấp 1 trả kèm ở đúng dạng đó.
7. **Bộ đếm và thứ tự khóa.**
   - `posts.comment_count` đếm bình luận `published` của bài, mọi cấp. `comments.reply_count` đếm trả lời `published`. `reaction_count` đếm Like hiện hành. Đây là số toàn cục, không đổi theo người xem (R9).
   - Thứ tự khóa chung cho mọi lệnh ghi của COMM:
     1. `users` của người ghi (`FOR NO KEY UPDATE`);
     2. `posts`;
     3. bình luận cấp 1;
     4. trả lời.

     Muốn đổi một bình luận: đọc `post_id`, `parent_comment_id` bằng SELECT thường, khóa theo thứ tự trên, rồi đọc lại trạng thái, version, `comments_locked` và điều kiện hiển thị bằng câu lệnh mới.
   - Mọi chuyển trạng thái vào hoặc ra khỏi `published` cập nhật bộ đếm trong cùng transaction, theo trạng thái đọc sau khi khóa. Giảm bộ đếm dùng `GREATEST(n − 1, 0)` và ghi log khi đã lệch.
   - Lệnh ghi của slice sau (chặn, xử phạt, xóa tài khoản) giữ cùng thứ tự.
8. **Sửa (R5, R12, R40, R41).**
   - Chỉ tác giả, chỉ ở `pending_moderation` hoặc `published`, khi `now ≤ created_at + comm.edit.window_minutes` (tính cả mốc cuối, TC-COMM-005).
   - Mỗi lần sửa ghi `content_revisions` với version cũ, văn bản gốc cũ và `edited_at = COALESCE(edited_at, created_at)` cũ (lúc văn bản đó được viết). Sau đó tăng `version` và đặt `edited_at`. Dòng lịch sử chỉ ghi sau khi đã khóa và đã so `If-Match`.
   - Lệnh sửa không bao giờ đăng nội dung (12.4: chỉ moderator đưa `pending_moderation` sang `published`):
     - nội dung đang chờ duyệt vẫn chờ, dù hook trả gì, trừ `reject`;
     - nội dung đã đăng giữ `published` khi hook trả `allow` hoặc `mask`, và về `pending_moderation` khi hook trả `hold` hoặc tác giả 13–15 tuổi (R12, R40);
     - `reject` giữ bản cũ và trả 422.
   - Nhãn `audience_restriction` chỉ được nâng, không hạ (R41). Slice 05 thêm ngoại lệ: khi có action `set_audience_restriction` của moderator đang hiệu lực thì nhãn của action đó đứng (18 §18.3.4).
   - Người khác sửa hay xóa thì nhận 404 (AC-COMM-12).
   - Xóa bình luận của mình chỉ xét quyền tác giả và trạng thái, không xét bài còn hiện hay không. Người dùng luôn rút được nội dung của chính mình.
   - Trạng thái được xóa theo bảng 12.4: `pending_moderation`, `published`, `hidden`. Bài, bình luận đã `removed` hoặc `rejected` được giữ làm bằng chứng và để kháng nghị, nên trả 409 `STATE_TRANSITION_INVALID`. R6 ("mọi trạng thái trừ `deleted`") đọc cùng bảng này; cách đọc chặt hơn thắng.
9. **Like (R8, HM-COMM-113, HM-COMM-121).**
   - `PUT` tạo, `DELETE` gỡ, cả hai trả 200 `{liked, reaction_count}` và tự nhiên idempotent.
   - `PUT` lên đích không hiện đầy đủ với người gọi (kể cả placeholder, tombstone) trả 404. Chỉ nội dung chưa `published` của chính mình trả 409 `STATE_TRANSITION_INVALID`; nội dung đã đăng của chính mình mà không còn hiện với mình (ví dụ tác giả bài đã chặn mình) vẫn trả 404, để câu trả lời không cho biết thêm gì.
   - `DELETE` gỡ dòng của chính người gọi nếu dòng còn và đích chưa `deleted`, kể cả khi đích không còn hiện với họ. Ngoài ra thì trả như `PUT`.
   - `reaction.created` có khóa dedupe theo ngày giờ Việt Nam.
   - Danh sách người Like lọc từng dòng bằng predicate ẩn hồ sơ của DEC-064 mục 2 (`VISIBLE`), với `sees_under_16` là người xem thuộc nhóm dưới 18 tuổi. Như vậy danh sách bỏ người bị chặn, tài khoản đang chờ xóa, bị khóa, bị đình chỉ, và bỏ người dưới 16 tuổi khi người xem là người lớn. Số đếm giữ nguyên.
10. **Feed (R17, R19).**
    - Keyset (`published_at` giảm, `id` giảm). Cursor ký HMAC, gắn người xem và bộ lọc.
    - "Theo dõi" gồm bài của người đang theo dõi và của chính người xem.
    - Cache của "Mới nhất":
      - `feed:latest:ids` giữ ID của `api.page.max_size + 1` bài `published` mới nhất trong `cache.feed.latest_ttl_seconds`; thiếu thì dựng lại từ DB;
      - trang đầu đọc các bài đó từ DB, áp đủ điều kiện của mục 5 trên dữ liệu hiện tại, sắp lại theo (`published_at`, `id`) hiện tại;
      - nếu còn ít hơn `limit + 1` bài, đọc tiếp bằng keyset từ khóa cuối của cache, kể cả khi cache được dựng lúc `api.page.max_size` còn nhỏ hơn;
      - `next_cursor` và `has_more` dựng như đường DB;
      - Redis lỗi thì đọc DB.
    - `GET /users/{id}/posts` trả 404 khi hồ sơ ẩn với người xem (DEC-064 mục 2). Chủ hồ sơ thấy mọi trạng thái trừ `deleted`, keyset (`created_at`, `id`) giảm như 12.6. Người khác chỉ thấy bài hiện theo mục 5, keyset (`published_at`, `id`) giảm: thứ tự theo lúc tạo sẽ lộ bài nào từng chờ duyệt (mục 16).
11. **Mention (R7, R43, R44, HM-COMM-107, HM-COMM-126).**
    - Giới hạn `comm.mention.max_per_item.*` áp lên danh sách ID client gửi, sau khi bỏ trùng và trước mọi kiểm tra hợp lệ (bước 6 của mục 3). Như vậy 201 hay 422 không bao giờ cho biết một người có hợp lệ hay không. Mention tự thêm của R3 không tính vào giới hạn.
    - Một người được nhắc hợp lệ khi:
      - tài khoản `active` hoặc `restricted` (18 §18.3.3: người khác thấy người bị hạn chế như thường), không đang chờ xóa, không bị khóa chờ phụ huynh;
      - không có quan hệ chặn với người viết và với tác giả bài;
      - thỏa R43 theo người viết: người viết thuộc nhóm dưới 18 tuổi mới thấy người `13_15`; người viết `unknown` hay đang xét tuổi coi là người lớn (mục 5);
      - thấy được nội dung như đã lưu sau hook: với nội dung `adults_only`, chỉ người lớn theo mục 5.

      Người không hợp lệ bị bỏ, không báo lỗi.
    - `GET /users/mention-candidates` chỉ lọc theo các điều kiện không phụ thuộc bài: tài khoản, chặn với người viết, R43 theo người viết. Các điều kiện phụ thuộc bài (chặn với tác giả bài, nội dung `adults_only`) chỉ áp lúc lưu mention, lặng lẽ. Một danh sách đổi theo bài sẽ cho biết ai 16–17 tuổi hay ai đang chặn tác giả bài (R38). Vì vậy câu "chỉ gợi ý người xem được nội dung" của HM-COMM-107 được đáp ứng ở chỗ mention tới những người đó không bao giờ có hiệu lực và không sinh thông báo. `post_id` vẫn phải là bài hiện với người gọi theo mục 5; nếu không thì trả 422 như ID không tồn tại.
    - Slice 04 tìm theo tiền tố của `nickname_normalized`; slice 15 thêm trigram.
    - Yêu cầu tới slice 05: người lớn bị CG-1 hạn chế với trẻ không là ứng viên, không là mention hợp lệ khi người viết dưới 18 tuổi.
12. **Sự kiện và version.**
    - Theo 12.8, với khóa dedupe có thêm tên sự kiện ở đầu, ví dụ `post.published:{id}:{version}`. Lý do: 12.8 dùng cùng khóa cho `post.published` và `post.updated`.
    - `version` tăng ở mỗi lần sửa và mỗi lần đổi trạng thái (kể cả xóa và hành động của moderator), nên các khóa `content.status_changed:{type}:{id}:{to}:{version}` không bao giờ trùng và ETag luôn đổi theo. Chỉ tác giả nhận `version` và ETag (mục 16).
    - Thêm `comment.updated` `{comment_id, post_id, version}` cho mỗi lần sửa bình luận. `post.updated` và `comment.updated` mang `added_mention_ids` để slice 14 báo đúng người mới được nhắc (R7).
    - Cờ thông báo tính trong transaction ghi, như `notify_followee` của DEC-064:
      - `comment.created` mang `notify_post_author` và `notify_parent_author`. `notify_parent_author` nói về tác giả của bình luận cấp 1 mà `parent_id` trỏ tới, người nhận `social.reply` theo 17 (dòng 2); tác giả của một trả lời được đáp nhận tin qua mention của R3. Cờ là false khi người nhận là người viết, có quan hệ chặn, hoặc người nhận ẩn với người viết theo `VISIBLE` (người viết lớn, người nhận dưới 16 tuổi: AC-COMM-37);
      - `reaction.created` mang `notify_author`, false khi danh sách người Like của mục 9 giấu người Like với tác giả.
    - Yêu cầu tới slice 14: cờ false thì không tạo thông báo; kiểm lại lúc gửi và lúc tải; không tính các người đó vào `{n}`.
    - Payload chỉ gồm ID, enum và cờ.
13. **Idempotency (AC-COMM-01, HM-COMM-001, P-F F.4).**
    - `POST /posts` và `POST /posts/{id}/comments` chỉ ghi DB, nên khóa idempotency được ghi trong chính transaction nghiệp vụ. Request trùng gửi song song chờ trên khóa duy nhất, rồi phát lại phản hồi đã lưu: cùng `post_id`, cùng mã trạng thái, có `Idempotent-Replayed`. Sự kiện chỉ phát một lần.
    - Chế độ trả 409 `IDEMPOTENCY_IN_PROGRESS` (AC-API-11) giữ cho lệnh gọi dịch vụ ngoài, như F.4 tách.
    - Phản hồi 201 và mọi lần phát lại đều có `ETag: "v{version}"`.
    - Phản hồi lưu được mã hóa JSON như FastAPI (thời gian dạng `Z`), nên bản phát lại và `GET` giống nhau.
14. **Chia sẻ, link.**
    - Link `https://{APP_DOMAIN}/post/{id}`, với `APP_DOMAIN` đưa vào app lúc build (`--dart-define`) cho tới khi có tên miền (X-02). Bản build không có `APP_DOMAIN` thì ẩn "Chia sẻ" và "Sao chép link", không dùng tên miền giả (P-E E.1).
    - App có route `/post/{id}`: luôn gọi `GET /posts/{id}`; không xem được thì NAV-06 (R33). Mở link từ ngoài app (scheme, App Links) và trang landing làm cùng slice 14 và web tĩnh của chương 20.
    - Link trong bài là chữ bấm được, mở hộp "Bạn sắp rời Hang MU tới {domain}", không preview. Server không bao giờ gọi URL (DEC-050).
    - Server chỉ nhận biết link (`http://`, `https://`) để đặt `has_link`.
15. **Mobile.**
    - Thêm tab Cộng đồng: COMM-01 chỉ có "Bảng tin" (Tin nhắn ở slice 11), COMM-02, COMM-03, COMM-04.
    - Bản nháp lưu trong DB cục bộ drift (12 §12.10, ADR-008) cùng Idempotency-Key của lần "Đăng" đầu tiên:
      - mọi lần gửi lại cùng nội dung dùng lại khóa đó (mở lại app, hết giờ, 5xx, 409, 429);
      - nội dung đổi sau một câu trả lời cuối (2xx hoặc 4xx được lưu) thì sinh khóa mới;
      - đăng thành công thì xóa bản nháp cùng khóa;
      - bình luận áp cùng quy tắc.
    - Mọi dữ liệu cục bộ (bản nháp, cache feed, bài, bình luận, người Like) gắn với ID người dùng. App không bao giờ hiện dữ liệu của tài khoản khác và xóa hết khi đăng xuất, khi phiên bị thu hồi hoặc khi đổi tài khoản.
    - Like lưu kiểu lạc quan; xóa có sheet xác nhận.
    - Danh sách bài ở PROF-01, PROF-02; khối Home "Bài mới trong cộng đồng".
16. **Không để dấu vết kiểm duyệt trước lộ tuổi.** Mọi bài, bình luận của tác giả 13–15 tuổi đều chờ duyệt (R40), nên dấu vết chờ duyệt gần như là dấu hiệu của nhóm tuổi.
    - Người khác nhận bài không có `version`, `created_at` và ETag; thời gian hiển thị là `published_at`.
    - Người khác chỉ thấy `edited_at` khi bài được sửa sau lúc đăng. Một bản sửa lúc bài còn chờ duyệt không để lại dấu (nhãn "Đã chỉnh sửa" và giờ sửa sớm hơn giờ đăng).
    - ID bài là UUID ngẫu nhiên (v4) thay cho UUIDv7 của P-G G.1, vì UUIDv7 mang lúc gửi.
    - Duyệt lại một bài đã từng đăng thì giữ `published_at` đầu tiên (slice 05).
    - Bình luận giữ `created_at` của 12.6 vì luồng sắp theo trường này. Một bình luận chờ duyệt, khi được duyệt, hiện ở vị trí lúc gửi. Rủi ro còn lại này ghi ở CR-294 để PO quyết.
