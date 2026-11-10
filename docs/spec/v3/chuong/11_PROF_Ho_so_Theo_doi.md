# 11. Hồ sơ, mức hiển thị và theo dõi (PROF)

## 11.1. Mục tiêu, phạm vi MVP, quyết định liên quan

Mỗi người dùng có một hồ sơ fan: nickname, avatar, bio, sở thích và thống kê dự đoán. Người dùng tự chọn ai được xem từng trường, và có thể theo dõi người khác để có feed "Theo dõi".

- **Quyết định áp dụng:** DEC-005, DEC-011, DEC-018 (APR-002, chương 22), DEC-019 (tác động của chặn tới theo dõi), DEC-049, DEC-053.
- **Ngoài MVP:** huy hiệu, showcase, Hall of Fame [V1]; bạn bè trên leaderboard [V1]; "fan since" có xác minh (không làm).

## 11.2. Yêu cầu

| ID | Yêu cầu | Nguồn |
| --- | --- | --- |
| HM-PROF-001 | Hồ sơ gồm:<br>- bắt buộc: nickname, avatar;<br>- tùy chọn: bio (≤ `prof.bio.max_chars = 160`), cầu thủ yêu thích, thời kỳ yêu thích và chủ đề yêu thích (mỗi trường là văn bản ngắn ≤ `prof.favorite_text.max_chars = 50`), năm bắt đầu làm fan (`fan_since_year` từ `prof.fan_since.min_year = 1900` tới năm hiện tại) | §5.2 AUTH-03, §12.1, HM-PROF-104 |
| HM-PROF-002 | Không thu vị trí. Không hiển thị và không suy đoán tuổi, vị trí hay thông tin nhạy cảm | §5.2, §12.1 |
| HM-PROF-003 | Các trường tùy chọn bỏ qua được. Onboarding chỉ bắt buộc nickname; avatar mặc định lấy từ bộ có sẵn | §5.2 |
| HM-PROF-101 | Ba mức hiển thị cho từng trường tùy chọn:<br>- `public`: mọi người dùng đã đăng nhập;<br>- `followers`: người đang theo dõi mình;<br>- `private`: chỉ mình tôi.<br>Không có bề mặt web công khai, nên `public` không bao giờ lộ ra ngoài người dùng đã đăng nhập | DEC-005, DEC-014 |
| HM-PROF-102 | Nickname và avatar luôn hiển thị với người đã đăng nhập (cần cho báo cáo và chặn), trừ quan hệ chặn (18_MODR) | P-E |
| HM-PROF-103 | Thống kê dự đoán gồm số trận đã dự đoán và tổng điểm mùa hiện tại. Có công tắc hiển thị riêng, mặc định `public` | DEC-005 |
| HM-PROF-104 | Họ tên, ngày sinh, số điện thoại không bao giờ hiển thị và không bao giờ có trong response cho người khác | DEC-005, 10_AUTH |
| HM-PROF-105 | Nickname:<br>- dài `prof.nickname.min_chars = 3` – `prof.nickname.max_chars = 30` ký tự;<br>- chỉ gồm chữ cái (kể cả tiếng Việt có dấu), số, dấu chấm, gạch dưới;<br>- duy nhất sau khi chuẩn hóa: NFKC, chữ thường, bỏ dấu, bỏ ký tự bidi và zero-width, so confusable theo Unicode TR39 | DEC-053, HM-SEC-507 |
| HM-PROF-106 | Nickname không được trùng danh sách tên dành riêng `prof.nickname.reserved`: tên câu lạc bộ, cầu thủ và HLV hiện tại theo danh sách admin quản lý, "admin", "moderator", "hangmu", tên nhân sự, tên cơ quan báo chí. Không được chứa từ dễ nhầm là báo chí ("báo", "tạp chí", "thời báo", "news", "tin tức chính thức") | DEC-053, NĐ 147 Đ26 k1 |
| HM-PROF-107 | Đổi nickname tối đa `prof.nickname.change_per_days = 30` ngày một lần (mới). Nickname cũ được giữ trong `prof.nickname.release_days = 30` ngày (mới) trước khi người khác dùng được | Chống mạo danh |
| HM-PROF-108 | Nội dung chữ trong hồ sơ (bio, sở thích, nickname) đi qua bộ lọc từ khóa của 18_MODR. Khớp "chặn" thì từ chối; khớp "giữ" thì lưu nhưng chỉ chủ hồ sơ thấy cho tới khi được duyệt | P-E, 18_MODR |
| HM-PROF-109 | Avatar tải lên đi qua pipeline media (12_COMM). Khi `feature.comm.media_image.enabled = false`, người dùng chỉ chọn avatar từ bộ có sẵn (`prof.avatar.presets`, 24 hình minh họa tự vẽ) | DEC-017 |
| HM-PROF-110 | Người dưới 18 tuổi (APR-002): mọi trường tùy chọn mặc định ở mức `followers`; avatar chỉ chọn từ bộ có sẵn khi dưới 16 tuổi; ai được theo dõi và ai tìm thấy hồ sơ theo ma trận 22.5. Tuổi và nhóm tuổi không bao giờ hiển thị. Khi sửa ngày sinh làm người dùng xuống dưới 16 tuổi, avatar đã tải lên bị gỡ và thay bằng avatar có sẵn mặc định | 22 |
| HM-PROF-201 | Theo dõi và bỏ theo dõi idempotent: `PUT`/`DELETE /users/{id}/follow`. Không cần người kia đồng ý | §6.2 |
| HM-PROF-202 | Không theo dõi được người đã chặn mình hoặc bị mình chặn. Người lớn không theo dõi được tài khoản dưới 16 tuổi; trẻ dưới 13 tuổi chỉ theo dõi người dưới 18 tuổi (22.5). Khi chặn, follow giữa hai bên bị gỡ cả hai chiều; bỏ chặn không khôi phục | DEC-019 |
| HM-PROF-203 | Danh sách người theo dõi và đang theo dõi tuân theo mức hiển thị `follow_lists_visibility` (mặc định `public`), loại người có quan hệ chặn với người xem | P-F |
| HM-PROF-204 | Tối đa `prof.follow.max_following = 5000` người đang theo dõi (mới); tốc độ theo/bỏ theo giới hạn theo nhóm `soc` của 03 | Chống lạm dụng |
| HM-PROF-205 | Hồ sơ của người bị suspend hoặc đang trong ân hạn xóa không hiện với người khác (thông điệp chung `common.denied.generic`) | 10_AUTH |

## 11.3. Quy tắc nghiệp vụ

1. `GET /users/{id}` trả dữ liệu đã áp mức hiển thị theo quan hệ giữa người xem và chủ hồ sơ (`self`, `follower`, `other`). Trường người xem không được thấy bị bỏ hẳn khỏi response, không trả `null`.
2. Có quan hệ chặn giữa hai bên thì trả `404 NOT_FOUND` với thông điệp chung. Không trả 403, để không lộ việc bị chặn.
3. Cache hồ sơ công khai có khóa `user:pub:{id}:v{version}`, TTL `cache.profile.ttl_seconds = 600`. Mọi thay đổi hồ sơ tăng `version`. Bản dành cho follower và cho chính mình không cache chung.
4. Kiểm tra nickname trực tiếp (`GET /nicknames/availability?nickname=`) giới hạn `prof.nickname_check.rate_per_minute = 10` lần/phút. Kết quả chỉ là `available` hoặc `unavailable`; không nói lý do là trùng hay bị cấm.
5. Số người theo dõi và đang theo dõi là bộ đếm cập nhật cùng transaction với `follows`. Job đối soát chạy hằng đêm.
6. Theo dõi tạo thông báo `social.follow` (chỉ vào trung tâm, không push) theo 17_NOTI.

## 11.4. Trạng thái

Hồ sơ không có state machine riêng. Hồ sơ hiện hay ẩn suy ra từ `users.status` và `deletion_scheduled_for` (10_AUTH). Riêng nội dung chữ bị giữ chờ duyệt (HM-PROF-108) có trạng thái `pending_review` → `approved` hoặc `rejected`. Khi bị từ chối, trường đó quay về giá trị trước và người dùng nhận thông báo `safety.moderation`.

## 11.5. Màn hình

| ID | Mục đích | Thành phần chính | API |
| --- | --- | --- | --- |
| PROF-01 | Hồ sơ của tôi (tab Profile) | Header: avatar, nickname, bio, fan since, sở thích. Số bài, người theo dõi, đang theo dõi, thống kê dự đoán. Danh sách bài của tôi (bài chờ duyệt có nhãn chỉ mình thấy). Lối vào PRED-03, PROF-05 | `GET /me`, `GET /users/{id}/posts` |
| PROF-02 | Hồ sơ người khác | Các trường theo mức hiển thị; nút Theo dõi; nút Nhắn tin (theo chính sách tin nhắn ở 13_CHAT); menu Báo cáo, Chặn | `GET /users/{id}`, `PUT/DELETE /users/{id}/follow` |
| PROF-03 | Sửa hồ sơ | Các trường của HM-PROF-001; chọn mức hiển thị ngay cạnh từng trường; avatar | `PATCH /me` |
| PROF-04 | Người theo dõi, đang theo dõi | Hai tab, phân trang cursor | `GET /users/{id}/followers`, `/following` |
| PROF-05 | Cài đặt | Tài khoản (AUTH-10), Quyền riêng tư (PRIV-01), Thông báo (NOTI-02), Giao diện (PROF-06), Đã chặn (PRIV-02), Văn bản pháp lý (LEGAL-01), Trợ giúp và liên hệ (LEGAL-02), Đăng xuất | — |
| PROF-06 | Giao diện | MVP chỉ có theme tối; cỡ chữ theo hệ thống; ngôn ngữ chỉ hiện "Tiếng Việt" | Cục bộ |

Bảng đầy đủ ở P-E (PROF-01…06).

## 11.6. API

| Method, path | Quyền | Request, response chính | Lỗi riêng | Idem | RL |
| --- | --- | --- | --- | --- | --- |
| GET /me | user, lim | Hồ sơ đầy đủ của chính mình kèm `field_visibility` | — | — | read |
| PATCH /me | user | `nickname?`, `avatar_media_id?`, `avatar_preset?`, `bio?`, `favorite_player_text?`, `favorite_era_text?`, `favorite_topics_text?`, `fan_since_year?`, `field_visibility?`. Optimistic concurrency bằng `If-Match: version` | `NICKNAME_UNAVAILABLE`, `NICKNAME_CHANGE_TOO_SOON`, `CONTENT_BLOCKED`, `PRECONDITION_FAILED`, `MEDIA_NOT_READY` | nat | soc |
| GET /users/{id} | user | Hồ sơ đã áp mức hiển thị, `relationship {following, followed_by}` | `NOT_FOUND` (kể cả khi có quan hệ chặn) | — | read |
| GET /users/{id}/posts | user | Bài của người đó, lọc theo trạng thái và quyền | — | — | read |
| PUT, DELETE /users/{id}/follow | user | 204 | `NOT_FOUND`, `PROF_FOLLOW_LIMIT` | nat | soc |
| GET /users/{id}/followers; /following | user | Danh sách rút gọn (id, nickname, avatar), cursor | `NOT_FOUND` | — | read |
| GET /nicknames/availability | pend, user | `available: true/false` | — | — | 10/phút |

## 11.7. Dữ liệu

| Bảng | Cột chính | Ràng buộc |
| --- | --- | --- |
| `user_profiles` | `user_id` (PK, FK `users`), `nickname`, `nickname_normalized`, `avatar_media_id`, `avatar_preset`, `bio`, `favorite_player_text`, `favorite_era_text`, `favorite_topics_text`, `fan_since_year`, `field_visibility jsonb` (schema có version), `follow_lists_visibility`, `pred_stats_visibility`, `version`, `nickname_changed_at`, `review_state` | Unique `nickname_normalized`; `field_visibility` validate theo JSON schema; CHECK độ dài |
| `nickname_reservations` | `nickname_normalized`, `reason` (`reserved_list`, `released_hold`), `held_until` | Tên đang bị giữ không dùng được |
| `follows` | `follower_id`, `followee_id`, `created_at` | PK (`follower_id`, `followee_id`); CHECK `follower_id <> followee_id`; index (`followee_id`, `created_at`) |
| `profile_counters` | `user_id`, `followers_count`, `following_count`, `posts_count` | Cập nhật cùng transaction |

DDL đầy đủ ở P-G. Cột `privacy_json` của §17 v2.0 được thay bằng `field_visibility`.

## 11.8. Sự kiện, thông báo, analytics

- **Sự kiện miền:** `profile.updated`, `follow.created`, `follow.deleted`.
- **Thông báo:** `social.follow` (17_NOTI).
- **Analytics:** `profile_viewed`, `profile_updated`, `follow_created`, `follow_deleted` (21_ANL).

## 11.9. Cấu hình

| Key | Giá trị |
| --- | --- |
| `prof.nickname.min_chars` | 3 |
| `prof.nickname.max_chars` | 30 |
| `prof.nickname.change_per_days` (mới) | 30 |
| `prof.nickname.release_days` (mới) | 30 |
| `prof.nickname.reserved` | Danh sách do admin quản lý (19_ADM) |
| `prof.nickname_check.rate_per_minute` | 10 |
| `prof.bio.max_chars` | 160 |
| `prof.favorite_text.max_chars` | 50 |
| `prof.fan_since.min_year` | 1900 |
| `prof.follow.max_following` (mới) | 5000 |
| `prof.avatar.presets` (mới) | 24 hình minh họa |
| `cache.profile.ttl_seconds` | 600 |

## 11.10. Bảo mật, quyền riêng tư, chống lạm dụng

- Trường bị ẩn không bao giờ rời khỏi server (lọc ở tầng service, không lọc ở client).
- Không có endpoint liệt kê toàn bộ người dùng. Xem hồ sơ bị giới hạn `sec.abuse.profile_views_per_hour` (03) để chống scraping.
- UGC trong hồ sơ hiển thị dạng văn bản thuần, không render HTML hay Markdown.
- Mạo danh: nickname có tên dành riêng bị từ chối. Báo cáo mạo danh xử lý theo 18_MODR.

## 11.11. Acceptance criteria và test case

| AC | Given / When / Then |
| --- | --- |
| AC-AUTH-05 | Given người dùng A và B, When A gọi `PATCH /me` hoặc các API sửa hồ sơ, Then chỉ hồ sơ của A thay đổi. When A gọi `GET /users/{B}`, Then chỉ nhận các trường B để `public` (hoặc `followers` nếu A đang theo dõi B) |
| AC-PROF-11 | Given B đặt bio là `followers`, When A (không theo dõi B) xem hồ sơ B, Then response không có trường `bio`. When A theo dõi B, Then thấy `bio` trong ≤ 1 giây (bản cache dành cho follower) |
| AC-PROF-12 | Given A chặn B, When B xem hồ sơ A, Then nhận `NOT_FOUND`. Follow hai chiều bị gỡ. B không theo dõi lại A được |
| AC-PROF-13 | Given nickname "Quy.Do" đã tồn tại, When người khác đặt "QUY.DO" hoặc "Quỷ.Đỏ", Then cả hai bị từ chối vì trùng sau chuẩn hóa (chữ thường, bỏ dấu). When đặt "quy_do", Then được nhận vì dấu chấm và gạch dưới là ký tự khác nhau |
| AC-PROF-14 | Given nickname có ký tự Cyrillic giống chữ Latin (confusable) của một tên dành riêng, When đặt nickname, Then bị từ chối |
| AC-PROF-15 | Given vừa đổi nickname hôm qua, When đổi tiếp, Then `NICKNAME_CHANGE_TOO_SOON` |
| AC-PROF-16 | Given `PUT /users/{id}/follow` gọi 3 lần liên tiếp, Then chỉ có một bản ghi follow, bộ đếm tăng đúng 1 |

| TC | Kiểm tra | AC/HM |
| --- | --- | --- |
| TC-PROF-001 | Ma trận 3 mức × 3 quan hệ (self, follower, other) × mọi trường: response đúng bộ trường | HM-PROF-101 |
| TC-PROF-002 | Response hồ sơ người khác không chứa số điện thoại, ngày sinh, họ tên dù ở mức nào (kiểm tra schema OpenAPI và snapshot) | HM-PROF-104 |
| TC-PROF-003 | Nickname với ký tự zero-width hoặc bidi → bị loại khi chuẩn hóa | HM-PROF-105 |
| TC-PROF-004 | Bio chứa từ khóa "giữ" → chỉ chủ hồ sơ thấy, admin duyệt xong mới hiện | HM-PROF-108 |
| TC-PROF-005 | Upload avatar khi flag media tắt → `MEDIA_DISABLED`; chọn preset hoạt động bình thường | HM-PROF-109 |
| TC-PROF-006 | Hai request `PATCH /me` đồng thời cùng `If-Match` → một thành công, một nhận `PRECONDITION_FAILED` | 11.6 |
| TC-PROF-007 | Theo dõi người thứ 5.001 → `PROF_FOLLOW_LIMIT` | HM-PROF-204 |
| TC-PROF-008 | Người bị suspend: hồ sơ trả `NOT_FOUND` với người khác, vẫn xem được với chính họ bằng token giới hạn qua `GET /me` | HM-PROF-205 |

## 11.12. Giả định, ngoài MVP, yêu cầu tới chương khác

- ASM-210: 24 avatar có sẵn do designer vẽ, không dùng hình cầu thủ hay crest.
- **Ngoài MVP:** huy hiệu, showcase, Fan Point trên hồ sơ [V1].
- **Yêu cầu tới chương khác:**
  - 12_COMM: pipeline media cho mục đích `avatar`.
  - 18_MODR: bộ lọc từ khóa cho trường hồ sơ; báo cáo mạo danh.
  - 19_ADM: quản lý danh sách tên dành riêng và preset avatar.
  - 03: mã lỗi `NICKNAME_UNAVAILABLE`, `NICKNAME_CHANGE_TOO_SOON`, `PROF_FOLLOW_LIMIT`, `MEDIA_DISABLED`.

## 11.13. Ghi đè phụ lục

| Phụ lục | Mục | Bị thay thế | Quy định v3.0 |
| --- | --- | --- | --- |
| P-E | HM-PROF-101 | Ba mức Công khai (cả người chưa đăng nhập) / Cộng đồng / Chỉ mình tôi | Ba mức `public` (người đã đăng nhập) / `followers` / `private` (DEC-005) |
| P-G | Hồ sơ fan | `favorite_era` theo danh mục PO duyệt | Văn bản ngắn tự do `favorite_era_text`, qua bộ lọc từ khóa |
| P-C | Cài đặt riêng cho 16–17 (mặc định "Chỉ mình tôi", ẩn khỏi tìm kiếm) | Chỉ áp cho 16–17 | Mọi người dưới 18 tuổi: mặc định `followers`, theo dõi và tìm kiếm theo 22.5 (APR-002) |
| §17 (v2.0) | `user_profiles.privacy_json` | Thay bằng `field_visibility` có schema | — |
