# DEC-064 — Áp dụng chương 11 ở slice 02: mức hiển thị, ai mở được hồ sơ, theo dõi

| Trường | Nội dung |
| --- | --- |
| ID | DEC-064 |
| Trạng thái | Decided (20/11/2026, theo APR-003). Bản 2: sửa sau phản biện độc lập ba góc nhìn (bám spec; quyền riêng tư và an toàn trẻ em; dữ liệu và đồng thời) |
| Câu hỏi | Chương 11 để ngỏ hoặc mâu thuẫn với chương khác ở các điểm dưới đây; slice 02 cần một cách làm duy nhất cho từng điểm. |
| Bối cảnh | (1) DEC-005 chỉ ghi mặc định của bio, cầu thủ yêu thích, thống kê dự đoán; HM-PROF-110 cho người dưới 18 tuổi "mọi trường tùy chọn" ở `followers`, nhưng cũng cấm hiển thị tuổi. (2) HM-PROF-205 và TC-PROF-008 ẩn hồ sơ người bị suspend; 18 §18.3.3 và ASM-288 (chờ PO) để hồ sơ suspend có hạn vẫn hiện. (3) 22.5 cấm người lớn mở hồ sơ trẻ dưới 16 tuổi ở leaderboard, cấm theo dõi trẻ dưới 16 tuổi, và cấm lộ tuổi. HM-PROF-102 lại cho nickname và avatar luôn hiện. (4) Chặn (18_MODR) và bộ lọc từ khóa thuộc slice 05, pipeline media thuộc slice 06, đổi nhóm tuổi thuộc slice 03/17, nhưng 11 cần chúng. (5) Client không được hard-code giới hạn của registry. |
| Phương án | Theo từng mục ở phần Quyết định; phương án bị loại ghi ở cuối mỗi mục. |
| Khuyến nghị mặc định | Như phần Quyết định |
| BLOCKER / NON-BLOCKER | NON-BLOCKER |
| Chặn gì | HM-PROF-101…110, 201…205; AC-AUTH-05, AC-PROF-11…16; TC-PROF-001…008 |
| Owner | Tech Lead; PO xem mục 1, 2 và CR-293 |
| Hạn | Slice 02 |
| Quyết định · Ngày · Người quyết định · APR | Như dưới, 20/11/2026, agent theo APR-003. |

## Quyết định

1. **Khóa mức hiển thị và mặc định.**
   - Bảy khóa: `bio`, `favorite_player_text`, `favorite_era_text`, `favorite_topics_text`, `fan_since_year`, `follow_lists`, `prediction_stats`. Mức: `public` (mọi người đã đăng nhập), `followers`, `private`.
   - Lưu trữ:
     - năm khóa đầu nằm trong `user_profiles.field_visibility` (`{"v": 1, ...}`);
     - `follow_lists` là cột `follow_lists_visibility`;
     - `prediction_stats` là cột `pred_stats_visibility` (11 §11.7).
   - API dùng một đối tượng `field_visibility` gồm đủ bảy khóa, chỉ có ở `GET /me`.
   - Mặc định của năm trường tùy chọn: người từ 18 tuổi ở `public` (DEC-005; ba trường DEC-005 không nêu theo cùng mặc định), người dưới 18 tuổi hoặc chưa rõ nhóm tuổi ở `followers` (HM-PROF-110, 22.5).
   - `follow_lists` và `prediction_stats` mặc định `public` cho mọi nhóm tuổi (HM-PROF-203, HM-PROF-103). Lý do:
     - danh sách luôn tồn tại và thống kê luôn có số, nên một mặc định khác theo tuổi sẽ lộ ra qua việc mở được danh sách hay không. Điều đó trái HM-PROF-110 ("tuổi và nhóm tuổi không bao giờ hiển thị") và 22.5;
     - với năm trường tùy chọn, trường trống và trường bị ẩn trông như nhau (mục 3), nên mặc định khác nhau không lộ tuổi.
   - Đề xuất cho trẻ một mặc định chặt hơn mà không lộ tuổi (cùng `followers` cho mọi người) nằm ở CR-293, chờ PO.
   - Mặc định được ghi khi tạo hồ sơ; sinh nhật không tự nới (HM-MINR-002). Khi nhóm tuổi đổi sang nhóm nhỏ hơn dưới 18 tuổi (sửa ngày sinh), trường nào đang `public` chuyển `followers` trong cùng transaction (mục 13).
   - DB: cột mới có mặc định hằng số an toàn (`followers` cho năm trường; `public` cho hai cột kia như mọi nhóm tuổi), giữ mặc định để code cũ vẫn ghi được trong lúc deploy cuốn chiếu (P-G G.9). Migration chuyển hồ sơ người từ 18 tuổi sang `public`. CHECK của JSON thêm `NOT VALID` rồi `VALIDATE`.
   - *Loại:* mặc định cả bảy khóa ở `followers` cho trẻ (lộ tuổi); tính mặc định lúc đọc (tự nới khi tròn 18 tuổi).
2. **Hồ sơ ẩn.**
   - Một điều kiện duy nhất "hồ sơ ẩn với người xem" dùng chung cho `GET /users/{id}`, hai danh sách theo dõi, theo dõi, và sau này `GET /users/{id}/posts` (12) và `GET /users/{id}/prediction-stats` (15). Điều kiện đúng khi:
     - không có hồ sơ, hoặc tài khoản không ở `active`/`restricted` (gồm `pending_verification`, `suspended`, ban, `deleted`);
     - `deletion_scheduled_for` khác NULL, hoặc `guardian_pending_lock = true` (HM-AUTH-505; khóa khi rút đồng ý HM-MINR-105 thêm ở slice 17);
     - có quan hệ chặn đang hiệu lực theo bất kỳ chiều nào;
     - người xem từ 18 tuổi (hoặc chưa rõ) và chủ hồ sơ ở `under_13` hoặc `13_15`.
   - Cả hai nhóm tuổi đọc từ bảng `users` ở mỗi request, không lấy từ token. Khi có `age_review_lock` (slice 05/17), phía người xem dùng `suspected_age_band`.
   - Phản hồi là `404 NOT_FOUND`, một thông điệp (`common.denied.generic`), cùng một đường code cho mọi lý do.
   - Mục này ghi đè:
     - HM-PROF-102 (nickname, avatar luôn hiện) ở trường hợp người lớn xem trẻ dưới 16 tuổi, để thực thi dòng leaderboard của 22.5 ở mọi lối vào;
     - ASM-288 của 18 (suspend vẫn hiện), vì HM-PROF-205 và TC-PROF-008 là của chương sở hữu hồ sơ và đổi kết quả mong đợi của TC phải qua CR.
   - `restricted` và `age_review_lock` vẫn hiện.
   - Thẻ "Bạn đã chặn {nickname}" cho người chặn (18 §18.3.3) làm ở slice 05; tới lúc đó người chặn cũng nhận 404.
   - *Loại:* 403 `MINR_AGE_RESTRICTED` (lộ nhóm tuổi); hiện hồ sơ suspend.
3. **Phần hồ sơ trả về và danh sách theo dõi.**
   - `GET /users/{id}` trả:
     - `id`, `nickname`, `avatar_preset`;
     - các trường tùy chọn người xem được thấy **và có giá trị**. Trường bị ẩn hoặc trống đều vắng mặt. Đây là chỗ lệch có chủ ý khỏi P-F HM-API-202 (phụ lục) để không ai suy ra mức hiển thị hay nhóm tuổi;
     - `follow_lists_visible`, `counts {followers, following}` và `relationship {following, followed_by}`.
   - Bộ đếm hiện với mọi người mở được hồ sơ, vì con số không cho biết là ai.
   - Danh sách `followers` và `following`, theo thứ tự:
     1. áp mục 2 cho chủ danh sách (404 giống hồ sơ);
     2. áp mức `follow_lists`: không được xem thì 404;
     3. lọc từng dòng bằng mục 2 ngay trong truy vấn keyset, trước `LIMIT n+1`.
   - Ngoại lệ ở bước 3: trong danh sách người theo dõi **của chính mình**, người lớn vẫn thấy dòng của trẻ dưới 16 tuổi đang theo dõi mình (nickname, avatar; mở hồ sơ thì 404 như leaderboard), để chặn hoặc báo cáo được (lý do của HM-PROF-102; 18.3.2 mục 3 coi dòng này là "hiển thị với người báo cáo" ở slice 05).
   - Sắp xếp và cursor:
     - `followers` theo (`created_at` giảm, `follower_id` giảm); `following` theo (`created_at` giảm, `followee_id` giảm);
     - cursor giữ `created_at` đủ micro giây và chỉ được tạo từ dòng cuối đã trả, nên không chứa id của dòng bị lọc;
     - bộ lọc của cursor là {chủ danh sách, loại danh sách}, chủ thể là người xem.
   - Mỗi dòng có `following` (người xem có đang theo dõi người đó không), là trường thêm vào 11.6 cho nút ở PROF-04.
   - *Loại:* lọc sau khi đọc (trang ngắn, lộ vị trí dòng ẩn); ẩn bộ đếm cùng danh sách.
4. **Theo dõi (`PUT`/`DELETE /users/{id}/follow`).** Giao thức chung, mọi đường ghi `follows` đều theo (gồm chặn ở slice 05, xóa tài khoản ở slice 07, đổi nhóm tuổi ở slice 03/17, đối soát ở mục 11):
   1. kiểm tra chỉ đọc;
   2. bảo đảm hai dòng `profile_counters` tồn tại (`INSERT … ON CONFLICT DO NOTHING`);
   3. khóa hai dòng đó `FOR UPDATE` theo thứ tự `user_id`. Chặn cũng lấy khóa này dù không có follow nào;
   4. sau khi có khóa, chạy lại kiểm tra bằng câu lệnh mới: chặn, 22.5, tồn tại, giới hạn;
   5. ghi `follows`, bộ đếm, outbox.

   Khóa dòng `users` trên các đường này dùng `FOR NO KEY UPDATE` hoặc `FOR SHARE`, không dùng `FOR UPDATE` (cản khóa của FK khi ghi `follows`).
   - Thứ tự của `PUT`:
     1. tự theo dõi mình: `422 VALIDATION_FAILED`;
     2. mục 2 hoặc 22.5 không cho: `404`. Theo 22.5, người `under_13` chỉ theo dõi người dưới 18 tuổi, và người dưới 16 tuổi chỉ được người dưới 18 tuổi theo dõi;
     3. đã theo dõi: `204`, không đổi gì, không có sự kiện;
     4. `following_count` đã khóa ≥ `prof.follow.max_following`: `409 PROF_FOLLOW_LIMIT` kèm `details.max`;
     5. ghi.
   - `DELETE` luôn trả 204, không qua kiểm tra của mục 2 (gỡ được cả follow tới hồ sơ đã ẩn), và không là phép thử người dùng có tồn tại hay không. Giảm bộ đếm dùng `GREATEST(n − 1, 0)` và ghi log nếu lệch.
   - Sự kiện:
     - `follow.created` có khóa dedupe `follow.created:{followee}:{follower}:{yyyymmdd theo giờ Việt Nam}` (17: một thông báo mỗi ngày). Payload có `notify_followee`, là `false` khi người được theo dõi không mở được hồ sơ người theo dõi theo mục 2 (ví dụ trẻ 13_15 theo dõi người lớn);
     - `follow.deleted` có khóa `follow.deleted:{followee}:{follower}:{created_at µs}` của đúng lần theo dõi bị gỡ.
     - Sự kiện chỉ dùng cho thông báo; analytics (slice 16) ghi `follow_created` từ request.
5. **Chặn.**
   - Bảng `user_blocks` (DDL 18 §18.7) tạo ở slice 02 để hồ sơ, theo dõi và danh sách kiểm chặn hai chiều.
   - Slice 05 làm: API chặn và bỏ chặn theo giao thức mục 4, PRIV-02, cache `blocks:{id}`, gỡ follow hai chiều.
6. **Nội dung chữ của hồ sơ.**
   - Chuẩn hóa:
     - đưa về NFC, bỏ khoảng trắng đầu và cuối;
     - bỏ ký tự điều khiển và ký tự bidi (bio giữ xuống dòng, nhiều dòng trống liên tiếp gộp thành một);
     - chuỗi rỗng là xóa (`null`).
   - Độ dài đếm theo code point, so với khóa registry.
   - CHECK ở DB chỉ là trần (bio ≤ 1000, sở thích ≤ 200; năm > 0), để đổi giá trị qua ADM-08 không cần migration. ADM-08 (slice 03) không cho đặt giá trị vượt trần.
   - Chỉ vi phạm unique của `uq_user_profiles_nickname` mới thành `NICKNAME_UNAVAILABLE`; vi phạm khác là lỗi 500.
   - Bộ lọc từ khóa (HM-PROF-108, TC-PROF-004) và cột `review_state` làm ở slice 05 (DEC-061 mục 6).
7. **Avatar tải lên.**
   - Contract nhận `avatar_media_id`. Kiểm tra theo thứ tự (12 R39: tuổi trước gate):
     1. người gọi dưới 16 tuổi: `403 MINR_AGE_RESTRICTED`;
     2. flag `feature.comm.media_image.enabled` tắt: `403 MEDIA_DISABLED` (TC-PROF-005, gắn với `PATCH /me`; AC-COMM-16 gắn với `POST /media/uploads`, nên cả hai giữ nguyên);
     3. flag bật: `404 NOT_FOUND`, vì chưa có media nào thuộc người gọi trước slice 06 (12 R29).
   - Slice 06 thêm cột `avatar_media_id` và các mã của 12 R29. Mã "chưa sẵn sàng" dùng `COMM_MEDIA_NOT_READY` của registry P-F, không dùng `MEDIA_NOT_READY` của 11.6.
   - Gỡ avatar đã tải lên khi người dùng xuống dưới 16 tuổi (HM-PROF-110, 12 R48) làm cùng cột đó, trong transaction đổi nhóm tuổi (mục 13).
8. **Cache hồ sơ công khai.**
   - Mỗi request đánh giá mục 2 trên `users`, `user_blocks` trước rồi mới đọc cache.
   - Khóa `user:pub:{id}:v{version}`, TTL `cache.profile.ttl_seconds`. Giá trị chỉ có nickname, avatar, các trường `public` có giá trị và `follow_lists_visible` của quan hệ `other`.
   - Bộ đếm và `relationship` đọc mỗi request, không bao giờ cache. Theo dõi không tăng `version`.
   - Bản cho follower và cho chính mình không cache (11 §11.3 mục 3, P-G G.8). Redis lỗi thì đọc DB.
9. **Rate limit chống thu thập.**
   - `GET /users/{id}` và hai danh sách theo dõi cùng thuộc lớp `profile_view` (ASM-391). Mỗi lần gọi (mỗi trang) đếm vào `ratelimit.read.per_minute` và `sec.abuse.profile_views_per_hour` (11 §11.10).
   - Khi mất Redis, P-G G.8 đòi giới hạn cục bộ theo node thay vì cho qua. Việc này sửa ở bộ đếm chung (ASM-391 c), ghi ở phần chưa làm của phiên.
10. **Cấu hình cho client.**
    - `GET /config` thêm `values` gồm các khóa đánh dấu `client: true` trong `registry.meta.yaml` (P-F F.7).
    - Slice 02 đánh dấu: `prof.nickname.min_chars`, `prof.nickname.max_chars`, `prof.bio.max_chars`, `prof.favorite_text.max_chars`, `prof.fan_since.min_year`, `prof.follow.max_following`, `media.avatar.preset_ids`.
11. **Đối soát bộ đếm (11 §11.3 mục 5).**
    - Mỗi ngày (giờ Việt Nam) chạy một lần thành công, từ 02:00. Lần chạy được đánh dấu theo ngày; lần lỗi chạy lại ở giờ sau.
    - Tìm dòng lệch bằng một truy vấn không khóa, gồm cả người chưa có dòng `profile_counters`.
    - Mỗi người lệch xử lý trong một transaction ngắn: khóa dòng, đếm lại, sửa.
12. **Audit và sự kiện hồ sơ.**
    - Đổi mức hiển thị ghi audit `profile.visibility_changed` (P-G G.7) kèm khóa và mức mới.
    - Mỗi lần ghi hồ sơ phát `profile.updated` (`user_id`, `version`).
    - Nội dung chữ không vào audit hay outbox.
13. **Yêu cầu tới slice khác** (đổi nhóm tuổi, slice 03 R3 và slice 17 HM-MINR-002, R9). Transaction đổi nhóm tuổi theo giao thức mục 4 phải:
    - xóa mọi follow mà nhóm mới cấm theo 22.5, theo cả hai chiều, phát `follow.deleted` không kèm thông báo;
    - khi xuống nhóm nhỏ hơn dưới 18 tuổi: chuyển các trường `public` sang `followers`, audit với actor hệ thống, và gỡ avatar đã tải lên khi xuống dưới 16 tuổi.

    Slice 14 không tạo `social.follow` khi `notify_followee = false`, áp lại mục 2 lúc tải trung tâm thông báo, và không tính người bị ẩn vào `{n}`.
14. **Mobile.**
    - Thanh tab chỉ gồm các tab đã có màn (Trang chủ, Hồ sơ), dùng `StatefulShellRoute`. Các tab khác thêm khi slice 04, 08, 13 xong. Không có tab giữ chỗ (P-E §E.1 cấm "Sắp ra mắt").
    - Một theme tối duy nhất (DEC-052) thay theme sáng của slice 01.
    - PROF-05 chỉ hiện các dòng đã có màn (Tài khoản, Quyền riêng tư, Giao diện, Đăng xuất) và dòng phiên bản. PROF-06 chỉ đọc.
    - PRIV-01 ở slice 02 có mức hiển thị của hồ sơ và danh sách theo dõi. Dòng thống kê ẩn khi `feature.pred.enabled` tắt; dòng tin nhắn làm ở slice 11.
    - Avatar dựng sẵn dùng hình tạm sinh từ `preset_id` cho tới khi có design assets (ASM-210, DEC-061 mục 5).
