# DEC-064 — Áp dụng chương 11 ở slice 02: mức hiển thị, ai mở được hồ sơ, theo dõi

| Trường | Nội dung |
| --- | --- |
| ID | DEC-064 |
| Trạng thái | Decided (20/11/2026, theo APR-003) |
| Câu hỏi | Chương 11 để ngỏ hoặc mâu thuẫn với chương khác ở các điểm dưới đây; slice 02 cần một cách làm duy nhất cho từng điểm. |
| Bối cảnh | (1) DEC-005 chỉ ghi mặc định của bio, cầu thủ yêu thích, thống kê dự đoán; HM-PROF-110 cho người dưới 18 tuổi "mọi trường tùy chọn" ở `followers`; DEC-005 ghi "Hồ sơ ở mức `followers`". (2) HM-PROF-205 và TC-PROF-008 ẩn hồ sơ người bị suspend; 18 §18.3.3 và ASM-288 (chờ PO) để hồ sơ suspend có hạn vẫn hiện. (3) 22.5 cấm người lớn mở hồ sơ trẻ dưới 16 tuổi ở leaderboard, cấm theo dõi trẻ dưới 16 tuổi, và cấm lộ tuổi. (4) Chặn (18_MODR) và bộ lọc từ khóa thuộc slice 05, pipeline media thuộc slice 06, nhưng 11 cần chúng. (5) Client không được hard-code giới hạn của registry. |
| Phương án | Theo từng mục ở phần Quyết định; phương án bị loại ghi ở cuối mỗi mục. |
| Khuyến nghị mặc định | Như phần Quyết định |
| BLOCKER / NON-BLOCKER | NON-BLOCKER |
| Chặn gì | HM-PROF-101…110, 201…205; AC-AUTH-05, AC-PROF-11…16; TC-PROF-001…008 |
| Owner | Tech Lead; PO xem mục 2 và 3 |
| Hạn | Slice 02 |
| Quyết định · Ngày · Người quyết định · APR | Như dưới, 20/11/2026, agent theo APR-003. |

## Quyết định

1. **Khóa mức hiển thị và mặc định.**
   - Bảy khóa: `bio`, `favorite_player_text`, `favorite_era_text`, `favorite_topics_text`, `fan_since_year`, `follow_lists`, `prediction_stats`.
   - Mức: `public` (mọi người đã đăng nhập), `followers`, `private`.
   - Lưu trữ:
     - năm khóa đầu nằm trong `user_profiles.field_visibility` (`{"v": 1, ...}`);
     - `follow_lists` là cột `follow_lists_visibility`;
     - `prediction_stats` là cột `pred_stats_visibility` (11 §11.7).
   - API dùng một đối tượng `field_visibility` gồm đủ bảy khóa.
   - Mặc định:
     - người từ 18 tuổi: cả bảy khóa ở `public` (DEC-005, HM-PROF-203; ba trường DEC-005 không nêu theo cùng mặc định);
     - người dưới 18 tuổi: cả bảy khóa ở `followers` (DEC-005 "Hồ sơ ở mức `followers`", HM-PROF-110, 22.5).
   - Mặc định được ghi khi tạo hồ sơ và không tự đổi sau đó: chuyển nhóm tuổi không nới cài đặt (HM-MINR-002).
   - *Loại:* tính mặc định lúc đọc theo nhóm tuổi hiện tại (tự nới khi tròn 18 tuổi); để danh sách theo dõi và thống kê của trẻ ở `public` (lộ đồ thị quan hệ của trẻ cho người lớn).
2. **Ai mở được hồ sơ (`GET /users/{id}`).**
   - Trả `404 NOT_FOUND` với cùng một thông điệp (`common.denied.generic`) khi:
     - không có người dùng, hoặc người đó đang `pending_verification`, `suspended` (gồm ban) hay `deleted`;
     - `deletion_scheduled_for` khác NULL;
     - có quan hệ chặn đang hiệu lực theo bất kỳ chiều nào;
     - người xem từ 18 tuổi và chủ hồ sơ ở nhóm `under_13` hoặc `13_15`.
   - `restricted` và `age_review_lock` vẫn hiện bình thường.
   - Hồ sơ suspend bị ẩn theo HM-PROF-205 và TC-PROF-008 của chương sở hữu hồ sơ. Lý do không theo 18:
     - ASM-288 ở 18 là giả định chờ PO;
     - đổi kết quả mong đợi của TC phải qua CR (AGENTS.md).
   - Người lớn không mở được hồ sơ trẻ dưới 16 tuổi, mở rộng dòng leaderboard của 22.5 ra mọi lối vào. Lý do: người lớn không theo dõi, không tìm thấy và không nhắn tin được cho các em. Phản hồi là 404 vì 22.5 cấm lộ tuổi.
   - Thẻ tối thiểu "Bạn đã chặn {nickname}" dành cho người chặn (18 §18.3.3) làm cùng giao diện chặn ở slice 05. Tới lúc đó người chặn cũng nhận 404.
   - *Loại:* hiện hồ sơ suspend (đổi TC-PROF-008 khi chưa có CR); trả 403 `MINR_AGE_RESTRICTED` (lộ nhóm tuổi).
3. **Bộ đếm và danh sách theo dõi.**
   - Số người theo dõi và số đang theo dõi hiện với mọi người mở được hồ sơ.
   - `follow_lists` chỉ quyết định ai xem được danh sách: không được xem thì `404`, và response hồ sơ có `follow_lists_visible = false`.
   - Danh sách bỏ những người mà người xem không mở được hồ sơ (mục 2), kể cả trẻ dưới 16 tuổi khi người xem là người lớn.
   - Mới nhất trước, phân trang cursor theo P-F HM-API-205. Mỗi dòng có `following` (người xem có đang theo dõi người đó không) để PROF-04 vẽ nút Theo dõi; đây là trường thêm vào 11.6.
   - *Loại:* ẩn bộ đếm cùng danh sách. Con số không cho biết là ai, nên không cần ẩn.
4. **Theo dõi (`PUT`/`DELETE /users/{id}/follow`).**
   - `PUT` trả 204 và tự nhiên idempotent.
   - Trả 404 khi:
     - người theo dõi không mở được hồ sơ theo mục 2;
     - quan hệ vi phạm 22.5: người `under_13` chỉ theo dõi người dưới 18 tuổi; người dưới 16 tuổi chỉ được người dưới 18 tuổi theo dõi.
   - Tự theo dõi mình trả `422 VALIDATION_FAILED`. Đủ `prof.follow.max_following` trả `409 PROF_FOLLOW_LIMIT` kèm `details.max`.
   - `DELETE` luôn trả 204 để không thành phép thử người dùng có tồn tại hay không.
   - `PUT` và `DELETE` cùng cập nhật bộ đếm trong cùng transaction; hai dòng `profile_counters` được khóa theo thứ tự `user_id` để tránh deadlock.
   - Sự kiện:
     - `follow.created`, khóa dedupe `follow.created:{followee}:{follower}:{yyyymmdd}` theo P-G G.6 và 17;
     - `follow.deleted`, khóa theo đúng lần theo dõi bị gỡ.
5. **Chặn.**
   - Bảng `user_blocks` (DDL 18 §18.7) tạo ở slice 02 để hồ sơ, theo dõi và danh sách kiểm chặn hai chiều bằng một `EXISTS`.
   - Slice 05 làm phần còn lại: API chặn và bỏ chặn, PRIV-02, cache `blocks:{id}`, gỡ follow hai chiều khi chặn.
6. **Nội dung chữ của hồ sơ.**
   - Chuẩn hóa:
     - đưa về NFC, bỏ khoảng trắng đầu và cuối;
     - bỏ ký tự điều khiển và ký tự bidi (bio giữ xuống dòng, nhiều dòng trống liên tiếp gộp thành một);
     - chuỗi rỗng là xóa (`null`).
   - Độ dài đếm theo code point, so với khóa registry.
   - CHECK ở DB chỉ là trần (bio ≤ 1000, sở thích ≤ 200), để đổi giá trị qua ADM-08 không cần migration.
   - Bộ lọc từ khóa (HM-PROF-108, TC-PROF-004) và cột `review_state` đi cùng bộ lọc ở slice 05 (DEC-061 mục 6).
7. **Avatar tải lên.**
   - Contract nhận `avatar_media_id` ngay từ bây giờ.
   - Trả lỗi theo thứ tự:
     - flag `feature.comm.media_image.enabled` tắt: `403 MEDIA_DISABLED` (TC-PROF-005);
     - người dưới 16 tuổi: `403 MINR_AGE_RESTRICTED` (22.5; lỗi do tuổi của chính người gọi);
     - flag bật: `409 MEDIA_NOT_READY`, vì chưa có media nào sẵn sàng trước pipeline của slice 06.
   - Cột `avatar_media_id` thêm ở slice 06.
8. **Cache hồ sơ công khai.**
   - Khóa `user:pub:{id}:v{version}`, TTL `cache.profile.ttl_seconds`.
   - Chỉ chứa phần dành cho quan hệ `other`. Bản cho follower và cho chính mình không cache (11 §11.3 mục 3, P-G G.8).
   - Redis lỗi thì đọc DB.
9. **Rate limit xem hồ sơ.**
   - `GET /users/{id}` thuộc lớp `profile_view` (ASM-391), đếm theo người gọi:
     - `ratelimit.read.per_minute` trong một phút;
     - `sec.abuse.profile_views_per_hour` trong một giờ.
10. **Cấu hình cho client.**
    - `GET /config` thêm `values` gồm các khóa đánh dấu `client: true` trong `registry.meta.yaml` (P-F F.7: "remote config … upload limits").
    - Slice 02 đánh dấu: `prof.nickname.min_chars`, `prof.nickname.max_chars`, `prof.bio.max_chars`, `prof.favorite_text.max_chars`, `prof.fan_since.min_year`, `prof.follow.max_following`, `media.avatar.preset_ids`.
11. **Đối soát bộ đếm.**
    - Scheduler chạy job mỗi giờ, nhưng job chỉ làm việc trong giờ 02 theo giờ Việt Nam (11 §11.3 mục 5 "hằng đêm").
    - Job tính lại bộ đếm từ `follows`, sửa chỗ lệch và ghi số dòng đã sửa vào log.
12. **Audit.**
    - Đổi mức hiển thị ghi audit `profile.visibility_changed` (P-G G.7) kèm khóa và mức mới.
    - Nội dung chữ không vào audit hay outbox.
    - Mỗi lần ghi hồ sơ phát `profile.updated` (`user_id`, `version`).
13. **Mobile.**
    - Thanh tab chỉ gồm các tab đã có màn (Trang chủ, Hồ sơ), dùng `StatefulShellRoute`. Các tab khác thêm khi slice 04, 08, 13 xong. Không có tab giữ chỗ, vì P-E §E.1 cấm "Sắp ra mắt".
    - Một theme tối duy nhất (DEC-052) thay theme sáng của slice 01.
    - PROF-05 chỉ hiện các dòng đã có màn: Tài khoản, Quyền riêng tư, Giao diện, Đăng xuất, kèm dòng phiên bản. PROF-06 chỉ đọc.
    - PRIV-01 ở slice 02 có mức hiển thị của hồ sơ và danh sách theo dõi. Dòng thống kê ẩn khi `feature.pred.enabled` tắt; dòng tin nhắn làm ở slice 11.
    - Avatar dựng sẵn dùng hình tạm sinh từ `preset_id` cho tới khi có design assets (ASM-210, DEC-061 mục 5).
