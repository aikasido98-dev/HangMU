# 12. Cộng đồng, media và tìm kiếm (COMM, SRCH)

## 12.1. Mục tiêu, phạm vi MVP, quyết định liên quan

Chương này quy định bảng tin, bài viết, bình luận, Like, mention, chia sẻ link, pipeline xử lý ảnh dùng chung cho mọi module, và tìm kiếm bài viết, người dùng. Chương sở hữu các bảng, endpoint, sự kiện và tham số liệt kê ở 12.6, 12.7, 12.8, 12.9. Ma trận chặn, luật kiểm duyệt trước, mức độ vi phạm, xử phạt và quy trình S0 thuộc 18_MODR; chương này chỉ gọi hook và áp kết quả. Ứng dụng mở cho mọi lứa tuổi (APR-002, DEC-018). Mọi quy tắc cho người dưới 18 tuổi thuộc 22_MINR; chương này chỉ thực thi phần của module COMM, SRCH theo ma trận 22 §22.5 và 22 §22.7 (12.3 R38–R48).

| Hạng mục | MVP | Ghi chú |
| --- | --- | --- |
| Feed "Mới nhất", "Theo dõi" | Có | Sắp theo thời gian, cursor ổn định, lọc chặn và quyền riêng tư (DEC-013, DEC-019) |
| Bài viết | Có | Chữ ≤ `comm.post.max_chars`, tối đa `comm.post.max_images = 4` ảnh khi gate ảnh mở; một audience "cộng đồng" (DEC-005) |
| Sửa bài và bình luận | Có | Trong `comm.edit.window_minutes`, lưu lịch sử, nhãn "Đã chỉnh sửa" (DEC-013) |
| Xóa | Có | Tác giả xóa bất cứ lúc nào |
| Bình luận 2 cấp, Like, mention | Có | Chỉ Like (DEC-013) |
| Chia sẻ | Có | Share sheet của hệ điều hành với link bài (DEC-051) |
| Link trong bài | Có | Chữ bấm được, cảnh báo rời app, không preview (DEC-050) |
| Trạng thái kiểm duyệt trước hiển thị cho tác giả | Có | Hook DEC-020, luật ở 18_MODR |
| Pipeline ảnh (bài viết, avatar, ảnh nhóm chat) | Có, sau gate `feature.comm.media_image.enabled` | DEC-017, DEC-023 |
| Tìm kiếm bài viết và người dùng | Có, sau release toggle `feature.srch.enabled` | DEC-054, DEC-029 |
| Ràng buộc theo nhóm tuổi | Có | Đăng bài, bình luận, ảnh, avatar theo nhóm tuổi; nhãn `adults_only`; tìm người theo nhóm tuổi (22 §22.5, §22.7; R38–R48) |

Quyết định áp dụng: DEC-005, DEC-012, DEC-013, DEC-016, DEC-017, DEC-018, DEC-019, DEC-020 (hook), DEC-022, DEC-023, DEC-029, DEC-043, DEC-048, DEC-049, DEC-050, DEC-051, DEC-053, DEC-054; APR-002 và chương 22 (MINR).

## 12.2. Yêu cầu

| ID | Yêu cầu | Nguồn |
| --- | --- | --- |
| HM-COMM-001 | `POST /posts` bắt buộc `Idempotency-Key`; gửi lại cùng key và cùng nội dung trả đúng bài đã tạo; cùng key khác nội dung trả 422 `IDEMPOTENCY_KEY_REUSED` | v2.0 §18.2, §6.4 #16; P-A1 A.3 |
| HM-COMM-101 | "Chia sẻ" mở share sheet của hệ điều hành với link `https://{APP_DOMAIN}/post/{post_id}`. Link không chứa nội dung bài. Người không có app mở link thì tới landing tải app (DEC-051) | P-E E.9.1 |
| HM-COMM-103 | Tác giả sửa chữ của bài hoặc bình luận trong `comm.edit.window_minutes`; mỗi lần sửa lưu bản cũ vào `content_revisions` và hiện nhãn "Đã chỉnh sửa". Ảnh không sửa được (xóa bài và đăng lại) | P-E E.9.1; DEC-013 |
| HM-COMM-105 | Bình luận bị xóa hoặc bị gỡ: không còn trả lời hiển thị thì biến mất; còn trả lời thì hiện tombstone không tác giả, không nội dung | P-E E.9.1; v2.0 §6.4 #18 |
| HM-COMM-106 | Bình luận tối đa `comm.comment.max_depth = 2` cấp. Trả lời một trả lời thì gắn vào bình luận cấp 1 kèm mention tác giả được trả lời. Trả lời thu gọn mặc định ("Xem {n} câu trả lời") | P-E E.9.1 |
| HM-COMM-107 | Gõ "@" mở gợi ý người dùng; chỉ gợi ý người xem được nội dung và không có quan hệ chặn với tác giả bài hoặc người viết; lưu `user_id`; tối đa `comm.mention.max_per_item` | P-E E.9.1 |
| HM-COMM-108 | Nhãn "Đang chờ duyệt", "Chưa được đăng", "Đã bị ẩn", "Đã bị gỡ" chỉ hiện với tác giả và staff | P-E E.9.1 |
| HM-COMM-109 | Không có bước preview riêng; composer hiển thị đúng nội dung sẽ đăng. Một bản nháp cục bộ tự lưu; mở lại composer hỏi "Tiếp tục bản nháp?". Không có nháp trên server | P-E E.9.1 |
| HM-COMM-110 | Feed "Mới nhất": mọi bài `published` của tài khoản còn hiển thị, sắp giảm dần theo `(published_at, id)`. Feed "Theo dõi": cùng điều kiện, chỉ bài của người viewer đang theo dõi và của chính viewer | v2.0 §6.1; DEC-013 |
| HM-COMM-111 | Feed phân trang bằng cursor keyset; không offset; không trả trùng khi có bài mới đăng trong lúc cuộn | v2.0 §6.1, §6.4 #20; P-F HM-API-210 |
| HM-COMM-112 | Mọi đường đọc nội dung (feed, chi tiết, bình luận, danh sách Like, hồ sơ, tìm kiếm, gợi ý mention) dùng chung một predicate hiển thị phía server: trạng thái nội dung, trạng thái tác giả, quan hệ chặn hai chiều (DEC-019) | v2.0 §6.2; P-C C.2.2 |
| HM-COMM-113 | Like là upsert: mỗi người một Like hiện hành cho mỗi bài hoặc bình luận; lặp lại không đổi counter | v2.0 §6.2 |
| HM-COMM-114 | Server kiểm tra bài còn mở bình luận (`published`, `comments_locked = false`) và người viết không bị hạn chế trước khi nhận bình luận | v2.0 §6.2; P-D1 HM-COMM-204 |
| HM-COMM-115 | Mọi bài và bình luận mới, mọi bản sửa đi qua hook kiểm duyệt trước của 18_MODR; kết quả `allow`, `mask`, `hold`, `reject` quyết định trạng thái (12.3 R10) | DEC-020 |
| HM-COMM-116 | Link http/https trong bài và bình luận hiển thị dạng chữ bấm được, mở màn "Bạn sắp rời Hang MU tới {domain}"; không preview, server không fetch URL | DEC-050 |
| HM-COMM-117 | Ảnh của người dùng chỉ hiển thị sau khi qua đủ pipeline 12.3 R20–R27. Pipeline và dữ liệu ảnh nằm tại Việt Nam; CDN chỉ phục vụ ảnh đã qua | DEC-017, DEC-023 |
| HM-COMM-118 | Khi gate ảnh đóng: không có nút ảnh trong composer, bài chỉ có chữ, avatar chọn từ bộ dựng sẵn, nhóm chat dùng ảnh mặc định; server từ chối mọi yêu cầu upload | DEC-017 |
| HM-COMM-119 | Ảnh khớp hash CSAM: chặn, chuyển bản gốc vào kho bằng chứng, mở case S0 tại 18_MODR; người dùng chỉ thấy thông điệp chung "Không thể dùng ảnh này" | DEC-017 |
| HM-COMM-120 | Xóa bài: ẩn ngay ở mọi bề mặt; bình luận con ẩn theo; ảnh chuyển `deleted` và purge CDN trong `media.removal.cdn_purge_sla_minutes` | P-D1 D.3, D.5 |
| HM-COMM-121 | Danh sách người đã Like (`GET /targets/{type}/{id}/reactions`) lọc quan hệ chặn; số đếm không đổi theo người xem | P-F F.7; P-C C.2.2 |
| HM-COMM-122 | Danh sách bài của một người (`GET /users/{id}/posts`): người khác thấy bài `published`; chủ thấy thêm bài của mình ở `pending_moderation`, `rejected`, `hidden`, `removed` kèm nhãn | P-D1 D.3 |
| HM-COMM-123 | Ghi UGC (bài, bình luận, Like, upload) yêu cầu tài khoản `active` và đã đồng ý điều khoản hiện hành (20_PRIV). Tài khoản `restricted` bị chặn theo scope của 18_MODR; token `limited.suspended` không gọi được endpoint của chương này (DEC-048) | P-K K-VN-04, K-PF-13 |
| HM-COMM-201…205 | Giữ ID từ P-D1: 201 sửa và lịch sử sửa = HM-COMM-103, R5; 202 `hidden` là ẩn tạm, `removed` là kết luận vi phạm, chỉ staff hoặc kháng nghị đảo ngược = 12.4; 203 tombstone = HM-COMM-105; 204 bình luận theo hiển thị của bài cha, đóng bình luận = HM-COMM-114; 205 điều kiện gắn ảnh = R29 | P-D1 D.3–D.5 |
| HM-COMM-124 | Quyền ghi theo nhóm tuổi của người gọi (22 §22.5): `under_13` không đăng bài, không bình luận; `13_15` đăng bài và bình luận nhưng mọi bài, bình luận và bản sửa đều qua kiểm duyệt trước, không ảnh trong bài, chỉ avatar có sẵn; `16_17` như người lớn. Kiểm ở server, chặn trả 403 `MINR_AGE_RESTRICTED` (R38–R40) | 22 §22.5; DEC-018, DEC-020 |
| HM-COMM-125 | Bài và bình luận có nhãn `audience_restriction` ∈ `all`, `adults_only`. Người dưới 18 tuổi không thấy nội dung `adults_only` ở feed, chi tiết, danh sách bài, tìm kiếm và thông báo; trong luồng bình luận thấy "Nội dung đã ẩn". Người lớn thấy kèm nhãn "Nội dung không phù hợp với trẻ em" (R41, R42) | 22 §22.7; NĐ 147 Đ28 k2g |
| HM-COMM-126 | Mention và gợi ý mention tuân theo điều kiện hiện trong tìm kiếm người dùng của 22 §22.5 (R44) | 22 §22.5 |
| HM-COMM-127 | Tài khoản `age_review_lock` (22 §22.9) chỉ đọc; người dưới 18 tuổi hết giờ chơi bị chặn theo HM-MINR-305 (R45, R46) | 22 §22.6, §22.9 |
| HM-COMM-128 | COMM cung cấp hàm đọc nội bộ danh sách bài, bình luận của một trẻ cho Khu vực phụ huynh (R47) | 22 §22.4 |
| HM-SRCH-001 | Tìm kiếm có hai loại: `posts` và `users`. Nhóm chat và Match Room không bao giờ xuất hiện trong kết quả (DEC-054) | v2.0 §3; DEC-054 |
| HM-SRCH-002 | Không phân biệt hoa thường và dấu: "thu mon" khớp "thủ môn", "d" khớp "đ" | P-E E.8; P-M AC-SRCH-02 |
| HM-SRCH-003 | Lọc lúc truy vấn: không trả nội dung khác `published`, tác giả bị xóa hoặc đang chờ xóa, người có quan hệ chặn hai chiều, người dùng `suspended`, tài khoản synthetic, nội dung `adults_only` khi viewer dưới 18 tuổi (R42) | P-M AC-SRCH-01; DEC-019; 22 §22.7 |
| HM-SRCH-004 | Bài vừa `published` tìm được trong `search.index.max_lag_seconds` | P-M AC-SRCH-03 |
| HM-SRCH-005 | Server không lưu chuỗi tìm kiếm vào log, analytics hay DB; log chỉ ghi độ dài và loại. Lịch sử tìm gần đây chỉ lưu trên thiết bị, tối đa `search.recent.max_items`, xóa được | P-N2 ANL.3; P-E SRCH-01 |
| HM-SRCH-007 | Tìm người theo nhóm tuổi của người được tìm (22 §22.5): `under_13` không bao giờ xuất hiện; `13_15` chỉ xuất hiện với viewer dưới 18 tuổi; người lớn không bao giờ tìm thấy tài khoản dưới 16 tuổi; tài khoản `age_review_lock` không xuất hiện (R43) | 22 §22.5, §22.9 |
| HM-SRCH-006 | Công nghệ: PostgreSQL FTS cấu hình `simple` trên văn bản đã `unaccent` + `lower`; người dùng tìm bằng `pg_trgm` trên nickname chuẩn hóa. Không thêm search engine riêng (HM-GOV-009) | DEC-029; P-L L.3 |

## 12.3. Quy tắc nghiệp vụ

### Bài viết, bình luận, Like

| # | Quy tắc |
| --- | --- |
| R1 | Bài gồm chữ (chuẩn hóa NFC, cắt khoảng trắng đầu cuối) dài ≤ `comm.post.max_chars = 5000` ký tự và 0–`comm.post.max_images = 4` ảnh. Phải có chữ hoặc ít nhất một ảnh, nếu không trả 422 `VALIDATION_FAILED` |
| R2 | Bình luận chỉ có chữ, 1–`comm.comment.max_chars = 2000` ký tự. Không ảnh trong bình luận |
| R3 | `parent_comment_id` rỗng là bình luận cấp 1. Khi trả lời một trả lời, server đặt `parent_comment_id` bằng bình luận cấp 1 của nó và thêm tác giả được trả lời vào mention (nếu mention hợp lệ theo R7) |
| R4 | Giới hạn chống spam. "Tài khoản mới" là tài khoản tạo chưa đủ `modr.premod.new_account_hours = 72` giờ (18_MODR): bài `comm.post.max_per_day.new_account = 10` / `comm.post.max_per_day.default = 50` mỗi ngày (giờ Việt Nam); bình luận `comm.comment.max_per_hour.new_account = 30` / `comm.comment.max_per_hour.default = 120`; cộng lớp `ratelimit.ugc_write.per_minute = 10` cho tạo và sửa. Vượt: 429 `RATE_LIMITED` kèm `Retry-After` |
| R5 | Sửa: chỉ tác giả; chỉ khi trạng thái là `pending_moderation` hoặc `published`; chỉ trong `comm.edit.window_minutes = 60` phút tính từ `created_at`. Quá hạn: 409 `COMM_EDIT_WINDOW_CLOSED`. PATCH bắt buộc `If-Match` (thiếu 428, lệch 412). Mỗi lần sửa: lưu bản cũ vào `content_revisions`, tăng `version`, đặt `edited_at`. Danh sách ảnh của bài không sửa được |
| R6 | Xóa: tác giả xóa bài hoặc bình luận ở mọi trạng thái trừ `deleted`, có sheet xác nhận. Bài → `deleted`; bình luận của bài đó không còn hiển thị; ảnh → `deleted`. Thời gian giữ nội dung đã xóa theo lịch lưu giữ ở 20_PRIV |
| R7 | Mention hợp lệ khi người được nhắc đang `active`, không có quan hệ chặn với người viết và với tác giả bài, và thỏa điều kiện nhóm tuổi R44. Mention không hợp lệ hiển thị như chữ thường và không sinh thông báo; API không báo lỗi để không lộ quan hệ chặn. Tối đa `comm.mention.max_per_item.new_account = 3` / `comm.mention.max_per_item.default = 10` mỗi bài hoặc bình luận; vượt trả 422 `VALIDATION_FAILED`. Khi sửa, chỉ mention mới thêm mới sinh thông báo |
| R8 | Like: `PUT` tạo, `DELETE` gỡ, cả hai idempotent tự nhiên, lớp `ratelimit.social_toggle.per_minute = 60`. Chỉ Like nội dung `published`. Không Like nội dung của người có quan hệ chặn (404). Counter cập nhật trong cùng transaction (HM-DATA-210) |
| R9 | Counter `comment_count`, `reaction_count` là số toàn cục, không giảm theo góc nhìn người xem bị chặn |

### Kiểm duyệt trước (hook DEC-020)

| # | Quy tắc |
| --- | --- |
| R10 | Khi tạo hoặc sửa bài, bình luận, service COMM gọi `PremodPolicy.evaluate` của 18_MODR với: loại nội dung, tác giả, văn bản đã chuẩn hóa, có link hay không, số ảnh, trạng thái ảnh. Kết quả: `allow` → `published`; `mask` → `published` với từ bị che theo 18_MODR; `hold` → `pending_moderation`; `reject` → không lưu nội dung, trả 422 `COMM_CONTENT_BLOCKED` kèm `details.reason_code` để hiện lý do. Luật điều kiện (tài khoản < 72 giờ có ảnh hoặc link, từ khóa "giữ", strike còn hiệu lực, ảnh ở vùng NSFW "giữ", tác giả nhóm `13_15`) do 18_MODR sở hữu. Kết quả hook kèm `audience_restriction` (R41); tác giả `13_15` áp thêm R40 |
| R11 | Bài gắn ảnh đang `pending_review` luôn vào `pending_moderation`. Quyết định của moderator ở ADM-16 áp đồng thời cho bài và mọi ảnh `pending_review` của bài: duyệt → bài `published`, ảnh `attached`; từ chối → bài `rejected`, ảnh `rejected` |
| R12 | Sửa một bài `published` mà hook trả `hold` thì bài về `pending_moderation` và biến khỏi feed, tìm kiếm của người khác tới khi được duyệt. Hook trả `reject` thì bản sửa bị từ chối, bài giữ nguyên bản cũ |
| R13 | Bình luận chỉ bị giữ khi khớp từ khóa "giữ" (DEC-020), trừ bình luận của tác giả `13_15` luôn bị giữ (R40). Bài chờ duyệt quá `modr.premod.max_pending_hours = 24` giờ vẫn ẩn; việc báo tác giả và đẩy lên đầu hàng duyệt do 18_MODR làm |
| R14 | Tác giả thấy trạng thái trên thẻ bài và COMM-03: `comm.post.status.pending` "Bài viết đang chờ kiểm duyệt. Hiện chỉ bạn nhìn thấy bài này."; `comm.post.status.rejected` "Bài viết chưa được đăng vì vi phạm Quy tắc cộng đồng: {reason}. Bạn có thể gửi khiếu nại." kèm lối vào MODR-03; `hidden`, `removed` hiện banner kiểm duyệt dẫn tới MODR-02 |
| R15 | Báo cáo một bài hoặc bình luận lưu snapshot nội dung lúc báo cáo (18_MODR), nên sửa hoặc xóa không xóa bằng chứng |

### Feed

| # | Quy tắc |
| --- | --- |
| R16 | Predicate hiển thị `visible_to(viewer)` cho bài: `status = 'published'`; tác giả không ở trạng thái `deleted` và không đang chờ xóa (20_PRIV); không có hàng `user_blocks` theo bất kỳ chiều nào giữa viewer và tác giả. Bài của tác giả `suspended` hoặc `restricted` vẫn hiện (18_MODR). Bình luận: bài cha thỏa predicate, bình luận `published`, không có quan hệ chặn giữa viewer và người viết bình luận. Predicate gồm cả điều kiện nhóm tuổi của R42 |
| R17 | Keyset feed `(published_at DESC, id DESC)`. Cursor theo P-F HM-API-209 (HMAC, gắn user và bộ lọc, hết hạn `api.cursor.ttl_hours = 24`). Bài publish sau khi trang 1 được tải không chen vào các trang sau; người dùng kéo để làm mới thì thấy. Bài bị ẩn hoặc xóa giữa hai trang bị bỏ qua, không làm lệch trang |
| R18 | Bài chờ duyệt được duyệt sau đó có `published_at` = thời điểm duyệt. Feed không chứa bài khác `published`, kể cả của chính viewer; tác giả xem bài chưa đăng ở PROF-01 và COMM-03 |
| R19 | Feed "Mới nhất" cache danh sách ID `feed:latest:ids` trong `cache.feed.latest_ttl_seconds = 10` giây; lọc chặn và trạng thái theo viewer sau khi đọc cache. Không có ghim bài, không có xếp hạng ở MVP. Bộ lọc mặc định là "Mới nhất"; app nhớ bộ lọc cuối trên thiết bị |

### Pipeline ảnh (mọi module)

| # | Bước | Quy tắc |
| --- | --- | --- |
| R20 | Gate | Upload chỉ nhận khi `CsamGate.is_open()` đúng: `feature.comm.media_image.enabled = true` và kill switch `ops.media.upload.enabled = true` và HMA có ít nhất một nguồn hash CSAM đã xác thực, đồng bộ trong `media.csam.hash_sync_max_age_hours = 48` giờ. Không đạt thì `POST /media/uploads` trả 403 `FEATURE_DISABLED` cho mọi `purpose`; ảnh đang xử lý dừng ở `processing` và thử lại theo R27. Bật flag ở production cần duyệt hai người qua ADM-08 (19_ADM) và chỉ sau X-08. Kiểm tra nhóm tuổi R39 chạy trước gate; gate và các bước R21–R31 không đổi theo tuổi |
| R21 | Client | Chuyển HEIC sang JPEG trên thiết bị; thu cạnh dài về ≤ 4096 px; kiểm kích thước theo `upload.limits.<purpose>.max_bytes` lấy từ `GET /config` trước khi xin URL |
| R22 | Xin URL | `POST /media/uploads {purpose, mime_type, size_bytes}`; `purpose` ∈ `post_image`, `avatar`, `group_avatar`; `mime_type` ∈ `image/jpeg`, `image/png`, `image/webp`. Tạo `media_objects` ở `pending_upload`; presigned PUT ký kèm `Content-Type` và `Content-Length`, hạn `upload.presign_ttl_seconds = 900`, key `quarantine/{media_id}` trong bucket cách ly (private, tại Việt Nam, không phải origin CDN) |
| R23 | Xác nhận | `POST /media/{id}/complete`: HEAD object, so kích thước khai báo, đọc magic bytes. Sai loại thật (kể cả SVG, GIF, HEIC, ảnh động) → `rejected` (`type_mismatch`); vượt cỡ → `rejected` (`too_large`); đạt → `uploaded` rồi xếp hàng xử lý (`processing`) |
| R24 | Quét | Worker chạy trong sandbox không có mạng ra ngoài trừ allowlist nội bộ: (1) kiểm số pixel ≤ `media.image.max_pixels = 40000000` (`too_many_pixels`); (2) ClamAV quét bản gốc (`malware`) |
| R25 | Re-encode | libvips giải mã và mã hóa lại sang WebP chất lượng `media.image.output_quality = 82`; biến thể `full` cạnh dài ≤ `media.image.output_max_edge_px = 2048` (avatar, ảnh nhóm ≤ `media.avatar.output_max_edge_px = 512`) và `thumb` ≤ `media.image.thumb_edge_px = 640`; xóa toàn bộ EXIF, GPS, XMP, IPTC; chuyển màu về sRGB. Lỗi giải mã → `rejected` (`decode_failed`) |
| R26 | Hash CSAM | Tính SHA-256 và PDQ của bản gốc, PDQ của bản `full`; đối chiếu qua Meta Hasher-Matcher-Actioner tự host tại Việt Nam với danh sách nội bộ và danh sách đã xác thực. Khớp khi SHA-256 trùng hoặc khoảng cách Hamming PDQ ≤ `media.hash.pdq_match_distance = 31`. Khớp → `rejected` (`policy`), bản gốc chuyển vào kho bằng chứng mã hóa (18_MODR), không xóa bởi job dọn, mở case S0 và khóa tài khoản theo 18_MODR. Không gửi ảnh tới LLM hay vendor nào ngoài dịch vụ hash |
| R27 | NSFW | Hai mô hình tự host trên CPU `Marqo/nsfw-image-detection-384` và `Falconsai/nsfw_image_detection`; điểm = max của hai. Điểm ≥ `media.nsfw.block_threshold = 0.90` → `rejected` (`policy`); ≥ `media.nsfw.hold_threshold = 0.60` → `pending_review`; còn lại → `ready`. Vùng giữa hai ngưỡng không tự từ chối. Mỗi bước có timeout `media.scan.timeout_seconds = 120`, tối đa `media.scan.max_attempts = 3` lần; hết lượt → `rejected` (`processing_failed`). Mục tiêu p95 từ `complete` tới kết quả ≤ `media.processing.p95_seconds = 10` |
| R28 | Phát hành | Ảnh `ready` hoặc `attached` được sao sang bucket công khai (tại Việt Nam) dưới key ngẫu nhiên không chứa user hay nickname, phục vụ qua CDN trên domain media riêng, không cookie, `X-Content-Type-Options: nosniff`. Kết quả đẩy `media.updated` tới kênh WebSocket `user:{owner_id}` |
| R29 | Gắn | Chỉ ảnh của chính người gọi, đúng `purpose`, chưa gắn nơi khác, ở `ready` hoặc `pending_review` mới gắn được; ảnh `processing` → 409 `COMM_MEDIA_NOT_READY`; ảnh không thuộc người gọi → 404. Avatar `pending_review` không hiển thị; hồ sơ giữ avatar cũ tới khi duyệt. Avatar mới `attached` thì avatar cũ → `deleted`. Người gọi `under_13`, `13_15` không gắn được ảnh tải lên (403 `MINR_AGE_RESTRICTED`, R39) |
| R30 | Dọn | Job mỗi giờ: `pending_upload` quá hạn presign và `ready` chưa gắn quá `upload.orphan_ttl_hours = 24` → `expired`, xóa object. `rejected` (trừ khớp CSAM) xóa object ngay, giữ metadata. Nội dung bị gỡ hoặc xóa → ảnh `deleted`, purge CDN trong `media.removal.cdn_purge_sla_minutes = 15` |
| R31 | Quét lại | Khi danh sách hash có mục mới, job đối chiếu hash đã lưu của mọi ảnh `attached`. Khớp → ẩn nội dung chứa ảnh (hide khẩn cấp), mở case S0 (18_MODR) |
| R32 | Gate đóng | Composer không có nút ảnh; chọn avatar từ bộ dựng sẵn `media.avatar.preset_ids` (minh họa nguyên bản, DEC-052) lưu dạng `avatar_preset_id` ở 11_PROF; nhóm chat dùng ảnh mặc định (13_CHAT). Ảnh đã đăng trước khi gate đóng vẫn hiển thị |

### Chia sẻ, link, tìm kiếm

| # | Quy tắc |
| --- | --- |
| R33 | Nút "Chia sẻ" và "Sao chép link" chỉ có ở bài `published`. Trang landing của link chỉ có nội dung chung tải app, không hiện nội dung, tác giả hay thẻ OG của bài (DEC-051, DEC-014). Mở link trong app luôn gọi `GET /posts/{id}` để kiểm tra quyền; không xem được thì NAV-06 (HM-NAV-008) |
| R34 | Truy vấn tìm kiếm: chuẩn hóa NFC, bỏ ký tự điều khiển, gộp khoảng trắng; độ dài `search.query.min_chars = 2` tới `search.query.max_chars = 100` ký tự (ngoài khoảng → 422). `type=users` bỏ "@" ở đầu |
| R35 | Tìm bài: khớp mọi âm tiết trong câu truy vấn trên `search_tsv`, âm tiết cuối khớp tiền tố; kết quả sắp `(published_at DESC, id DESC)` để cursor ổn định và không cần công bố rule xếp hạng (K-VN-09) |
| R36 | Tìm người: so `nickname_search` (lower + unaccent) bằng bằng nhau, tiền tố, hoặc `similarity ≥ search.user.trgm_min_similarity = 0.3`; thứ tự: khớp đúng → khớp tiền tố → similarity giảm dần → `id`. Kết quả chỉ gồm nickname, avatar, trạng thái "Đang theo dõi" của viewer. Tập ứng viên lọc theo R43 trước khi xếp thứ tự |
| R37 | Rate limit `ratelimit.search.per_minute = 30` mỗi người. Gợi ý mention dùng chung lớp này |

### Nhóm tuổi và nội dung không phù hợp với trẻ em (chương 22)

Chương 22 sở hữu nhóm tuổi, ma trận hạn chế và mã lỗi `MINR_*`. Bảng dưới chỉ quy định phần COMM, SRCH thực thi. "Người dưới 18 tuổi" là `age_band` ∈ `under_13`, `13_15`, `16_17`.

| # | Quy tắc |
| --- | --- |
| R38 | Server dùng `age_band` hiện hành của người gọi (10_AUTH, 22 §22.2) cho mọi kiểm tra ở chương này; không nhận tuổi từ client. Kiểm tra chạy ở mọi endpoint REST của chương này và ở hàm đọc nội bộ R47. Không tiết lộ tuổi của người khác: khi kết quả phụ thuộc tuổi của người khác, API trả như khi không có dữ liệu (404, danh sách rỗng, mention thành chữ thường) |
| R39 | Ghi theo nhóm tuổi (22 §22.5). `under_13`: `POST /posts`, `POST /posts/{id}/comments`, `PATCH /posts/{id}`, `PATCH /comments/{id}`, `POST /media/uploads`, `GET /users/mention-candidates` trả 403 `MINR_AGE_RESTRICTED`; Like và bỏ Like được phép. `13_15`: tạo, sửa, xóa bài và bình luận được phép theo R40; `POST /posts` có `media_ids` không rỗng và `POST /media/uploads` với mọi `purpose` (`post_image`, `avatar`, `group_avatar`) trả 403 `MINR_AGE_RESTRICTED`; avatar chỉ chọn từ `media.avatar.preset_ids`. `16_17`, `18_plus`: theo R1–R37. Kiểm tra nhóm tuổi chạy trước gate ảnh R20 và trước hook R10 |
| R40 | Kiểm duyệt trước cho `13_15` (DEC-020, 22 §22.5, HM-MODR-528): mọi bài, bình luận và bản sửa của tác giả `13_15` vào `pending_moderation`. COMM giữ bất biến này kể cả khi hook trả `allow` hoặc `mask`: nội dung vẫn ghi `pending_moderation` (với `mask` thì lưu bản che theo 18_MODR); hook trả `reject` thì xử lý như R10. Bản sửa của bài hoặc bình luận đang `published` đưa nội dung về `pending_moderation` (như R12). Duyệt và từ chối ở ADM-16 như R11 |
| R41 | Nhãn `audience_restriction` ∈ `all`, `adults_only`, mặc định `all`, có ở `posts` và `comments` (22 §22.13). Nhãn `adults_only` được gắn: (a) khi hook R10 trả `audience_restriction = adults_only` vì khớp nhóm từ khóa "Nội dung người lớn" (18_MODR HM-MODR-529); (b) khi moderator dùng action `set_audience_restriction` của 18_MODR (ADM-16, ADM-07), ghi `moderation_actions`. Bản sửa của tác giả chỉ nâng nhãn từ `all` lên `adults_only`, không bao giờ hạ; chỉ moderator hạ nhãn. Đổi nhãn có hiệu lực từ request kế tiếp sau commit, vì R42 lọc lúc đọc |
| R42 | Điều kiện nhóm tuổi trong predicate `visible_to(viewer)` (R16): viewer dưới 18 tuổi, nội dung `adults_only`, viewer không phải tác giả → không hiển thị. Bài: không có trong feed, Home, danh sách bài của người dùng, tìm kiếm; `GET /posts/{id}` trả 404 (NAV-06); bình luận của bài đó không trả về. Bình luận `adults_only` trong luồng: trả placeholder không tác giả, không nội dung, chuỗi `comm.comment.hidden_for_minor` "Nội dung đã ẩn"; các trả lời của nó áp predicate riêng. Người lớn thấy nội dung kèm nhãn `comm.content.label.adults_only` "Nội dung không phù hợp với trẻ em". Response `post`, `post_card`, `comment` có trường `audience_restriction`. Counter (R9) không đổi theo người xem |
| R43 | Tìm người theo nhóm tuổi của người được tìm (22 §22.5): `under_13` không bao giờ xuất hiện; `13_15` chỉ xuất hiện khi viewer dưới 18 tuổi; `16_17`, `18_plus` xuất hiện theo R36. Loại thêm tài khoản `age_review_lock = true` (22 §22.9) và `age_band = unknown`. Kết quả bị lọc vì tuổi không khác gì truy vấn không khớp |
| R44 | Mention theo nhóm tuổi: `GET /users/mention-candidates` lọc theo R43 với viewer là người viết. Khi lưu bài, bình luận, người được nhắc không thỏa R43 với người viết thì mention không hợp lệ theo R7: hiển thị chữ thường, không có hàng `content_mentions`, không sinh thông báo, không báo lỗi. Áp cả cho mention tự thêm khi trả lời một trả lời (R3) |
| R45 | Thời gian chơi (22 §22.6): khi `minr.playtime.scope = whole_app`, mọi endpoint của chương này trả 403 `MINR_PLAYTIME_EXCEEDED` cho người dưới 18 tuổi đã hết giới hạn trong ngày (HM-MINR-305). Khi `minr.playtime.scope = game_screens`, các màn COMM, SRCH không thuộc phạm vi tính |
| R46 | Tài khoản `age_review_lock = true` (22 §22.9) chỉ đọc: mọi lệnh ghi của chương này (bài, bình luận, sửa, Like, upload, gắn ảnh) trả 403 `MINR_AGE_RESTRICTED`; xóa nội dung của chính mình vẫn được phép |
| R47 | Khu vực phụ huynh (22 §22.4): COMM cung cấp hàm nội bộ `CommunityActivityReader.list_by_author(child_user_id, cursor)` trả bài và bình luận của trẻ ở mọi trạng thái trừ `deleted`, nội dung đầy đủ, kèm `status`, `audience_restriction`, `created_at`, keyset `(created_at DESC, id DESC)`. Hàm chỉ được gọi từ `GET /guardian/children/{id}/activity` (22 §22.12) sau khi 22 đã kiểm tra liên kết phụ huynh; không có endpoint REST riêng ở chương này |
| R48 | Đổi nhóm tuổi (HM-MINR-002, HM-MINR-003): R39–R46 tính theo `age_band` ở từng request; job chuyển nhóm không sửa dữ liệu nội dung. Nội dung `pending_moderation` của người vừa chuyển nhóm vẫn chờ duyệt; avatar ảnh đã gắn trước khi chuyển xuống nhóm dưới 16 tuổi xử lý theo 11_PROF |

## 12.4. Trạng thái

Quy ước chung theo P-D1 D.0: trạng thái lưu ở `status text + CHECK`; client gửi lệnh, không gửi trạng thái đích; chuyển tiếp không có trong bảng trả 409 `STATE_TRANSITION_INVALID`; mốc thời gian, outbox event ghi trong cùng transaction. Trạng thái của composer (`editing`, `uploading_media`, `submitting`, `failed_*`) chỉ ở client.

### Bài viết (`posts.status`)

| Trạng thái | Ai thấy | Chuyển tiếp hợp lệ → (trigger, actor) | Tác dụng phụ |
| --- | --- | --- | --- |
| (mới) | — | `published` (hook `allow`/`mask`); `pending_moderation` (hook `hold`, R11) | `post.published` hoặc `content.status_changed`; mention, analytics `post_created` |
| `pending_moderation` | Tác giả, staff | `published` (moderator duyệt); `rejected` (moderator); `deleted` (tác giả) | Duyệt: đặt `published_at`, `post.published`. Từ chối: thông báo xử lý (18_MODR) |
| `published` | Theo R16 | `hidden` (moderator, rule khẩn cấp); `removed` (moderator); `deleted` (tác giả); `pending_moderation` (tác giả sửa, hook `hold`, R12) | `content.status_changed`; xóa khỏi `feed:latest:ids`; purge CDN khi `removed`/`deleted` |
| `hidden` | Tác giả (banner), staff | `published` (thu hồi action, kháng nghị); `removed`; `deleted` | Không nhận bình luận, Like mới |
| `removed` | Tác giả (banner), staff | `published` (kháng nghị được chấp nhận) | Ảnh `deleted`; nội dung giữ làm bằng chứng theo 18_MODR, 20_PRIV |
| `rejected` | Tác giả, staff | `published` (kháng nghị được chấp nhận); `deleted` (tác giả) | — |
| `deleted` | Không ai qua API người dùng (404 cả với tác giả) | (kết thúc) | Ảnh `deleted`, purge CDN; bình luận ẩn |

### Bình luận (`comments.status`)

| Trạng thái | Chuyển tiếp hợp lệ | Hiển thị |
| --- | --- | --- |
| `pending_moderation` | `published`, `rejected` (moderator); `deleted` (tác giả) | Chỉ tác giả và staff |
| `published` | `hidden`, `removed` (moderator); `deleted` (tác giả); `pending_moderation` (sửa, hook `hold`) | Theo R16 |
| `hidden`, `removed` | `published` (thu hồi, kháng nghị); `deleted` (tác giả, chỉ từ `hidden`) | Tombstone `comm.comment.tombstone.removed` "Nội dung đã bị gỡ do vi phạm Quy tắc cộng đồng" nếu còn trả lời hiển thị; nếu không thì loại khỏi danh sách |
| `rejected`, `deleted` | (kết thúc) | Tombstone `comm.comment.tombstone.deleted` "Bình luận đã bị xóa" nếu còn trả lời hiển thị |

Bình luận không có trạng thái riêng theo bài cha: bài cha không hiển thị thì mọi bình luận của bài không hiển thị (P-D1 HM-COMM-204).

### Ảnh (`media_objects.status`)

| Trạng thái | Chuyển tiếp hợp lệ | Trigger | Tác dụng phụ |
| --- | --- | --- | --- |
| `pending_upload` | `uploaded`, `rejected`, `expired` | `complete`; hết presign | — |
| `uploaded` | `processing` | Xếp hàng worker | `media.uploaded` |
| `processing` | `ready`, `pending_review`, `rejected` | Worker R24–R27 | `media.scanned`; WS `media.updated` |
| `pending_review` | `attached` (moderator duyệt nội dung chứa ảnh), `rejected` (moderator), `expired` (không gắn sau `upload.orphan_ttl_hours`) | ADM-16 | — |
| `ready` | `attached`, `expired` | Gắn vào bài, hồ sơ, nhóm; job dọn | — |
| `attached` | `deleted` | Nội dung bị xóa, gỡ; đổi avatar; xóa tài khoản | Xóa object, purge CDN |
| `rejected`, `expired`, `deleted` | (kết thúc) | — | Object bị xóa trừ bằng chứng CSAM (R26) |

`rejected_reason` ∈ `type_mismatch`, `too_large`, `too_many_pixels`, `malware`, `decode_failed`, `policy`, `processing_failed`. API người dùng trả nguyên lý do trừ `policy`, hiển thị chung "Không thể dùng ảnh này vì không phù hợp với Quy tắc cộng đồng" cho cả khớp hash và NSFW.

## 12.5. Màn hình

Trạng thái chung L, Er, Off theo 01 mục 1.6.4; ký hiệu PD (không có quyền/không tồn tại), MP (chờ duyệt/bị từ chối), FF (tính năng tắt). Đặc tả thành phần đầy đủ: P-E §E.3.4, §E.3.8.

| ID | Mục đích | Thành phần chính | Trạng thái đặc thù | Hành động → API |
| --- | --- | --- | --- | --- |
| COMM-01 Feed | Segment "Bảng tin" của tab Community | App bar: tiêu đề, kính lúp, chuông; segment "Bảng tin \| Tin nhắn"; chip lọc "Mới nhất", "Theo dõi"; composer card "Bạn đang nghĩ gì về United?"; thẻ bài: avatar, nickname, thời gian tương đối, nhãn "Đã chỉnh sửa", chữ thu gọn sau `ui.feed.card.collapsed_lines = 8` dòng ("Xem thêm"), lưới ảnh `thumb`, Like, số bình luận, Chia sẻ, menu (Báo cáo, Chặn, Sao chép link; Sửa, Xóa nếu là tác giả) | E "Mới nhất": "Cộng đồng chưa có bài nào. Hãy mở màn cuộc thảo luận đầu tiên" + CTA COMM-02. E "Theo dõi": `comm.feed.empty.following` + CTA "Xem bài mới nhất". Off: cache kèm thời điểm, nút ghi disabled | Kéo làm mới, cuộn → `GET /feed`; Like → `PUT/DELETE /targets/post/{id}/reaction` (optimistic) |
| COMM-02 Tạo/sửa bài | Soạn, đăng, sửa | Ô chữ, bộ đếm hiện khi còn ≤ 10% `comm.post.max_chars`; nút ảnh (ẩn khi gate đóng), tiến độ từng ảnh, xóa từng ảnh; gợi ý mention; nút "Đăng" chỉ bật khi hợp lệ và mọi ảnh đã `ready`/`pending_review`; nháp cục bộ tự lưu | Uploading; ảnh `rejected` hiện lý do trên ô ảnh; 422 `COMM_CONTENT_BLOCKED` hiện banner lý do và giữ nội dung; Off: không gửi, giữ nháp; FF ảnh | `POST /media/uploads` → PUT storage → `POST /media/{id}/complete` → chờ `media.updated`; `POST /posts`; `PATCH /posts/{id}`. Thành công → COMM-03 (bài chờ duyệt hiện banner R14) |
| COMM-03 Chi tiết bài | Đọc bài, bình luận | Bài đầy đủ, ảnh `full`; danh sách bình luận cấp 1 theo cursor, mỗi bình luận hiện "Xem {n} câu trả lời"; composer dính đáy; menu theo quyền; số Like mở sheet danh sách người Like | PD → NAV-06; MP (tác giả): banner R14; bài `comments_locked`: composer disabled "Bình luận đã bị khóa" | `GET /posts/{id}`; `GET/POST /posts/{id}/comments`; `PATCH/DELETE /comments/{id}`; `GET /targets/{type}/{id}/reactions`; `DELETE /posts/{id}` |
| COMM-04 Luồng trả lời | Bình luận cấp 1 và trả lời | Bình luận gốc, trả lời theo cursor, composer trả lời có sẵn mention | PD; tombstone (12.4) | `GET /comments/{id}/replies`; `POST /posts/{id}/comments` |
| COMM-05 Xem ảnh | Toàn màn hình | Vuốt giữa ảnh, pinch zoom, vuốt xuống để đóng. Không tải ảnh về máy | Er: "Không tải được ảnh" + Thử lại | CDN |
| SRCH-01 Tìm kiếm | Nhập truy vấn | Ô nhập tự focus; tìm gần đây cục bộ (≤ `search.recent.max_items = 10`, xóa từng mục hoặc tất cả) | Chưa đủ `search.query.min_chars`: nút tìm disabled | Gửi → SRCH-02 |
| SRCH-02 Kết quả | Kết quả hai tab | Tab "Bài viết" (mặc định), "Người dùng"; thẻ bài như COMM-01; thẻ người: avatar, nickname, nút theo dõi | E: "Không tìm thấy kết quả cho “{q}”"; Q (429): `common.error.rate_limited`; FF khi `feature.srch.enabled = false` thì ẩn kính lúp | `GET /search?q=&type=`; chạm → COMM-03, PROF-02 |

Trạng thái theo nhóm tuổi (R39–R42):
- `under_13`: COMM-01 không có composer card; COMM-03, COMM-04 thay composer bằng dòng `comm.composer.age_restricted` "Bạn có thể đọc và thích bài viết. Đăng bài và bình luận chưa mở với tài khoản của bạn"; menu không có Sửa.
- `13_15`: COMM-02 không có nút ảnh; composer bài và bình luận hiện dòng `comm.composer.premod_notice` "Bài viết và bình luận của bạn sẽ được kiểm duyệt trước khi hiển thị"; sau khi gửi luôn hiện banner `comm.post.status.pending` (R14).
- Người dưới 18 tuổi: không thấy nội dung `adults_only` (R42); bình luận `adults_only` hiện placeholder "Nội dung đã ẩn".
- Người lớn: thẻ bài và bình luận `adults_only` có nhãn "Nội dung không phù hợp với trẻ em" phía trên nội dung.

Danh sách bài trên PROF-01, PROF-02 (11_PROF) gọi `GET /users/{id}/posts`. Home (01) khối "Bài mới trong cộng đồng" gọi `GET /feed?filter=latest&limit={home.highlights.count}`.

## 12.6. API và realtime

Quy ước (prefix `/api/v1`, envelope lỗi, cursor, Idempotency-Key, ETag, rate limit) theo 03 và P-F F.1–F.4. Mọi endpoint cần scope `user`; tài khoản `restricted` bị chặn ghi theo scope ở 18_MODR với 403 `ACCOUNT_RESTRICTED`. Lớp NFR: GET thuộc `c1_read`, ghi thuộc `c2_write` (03). Với người dưới 18 tuổi, mọi endpoint có thể trả 403 `MINR_PLAYTIME_EXCEEDED` (R45); mọi lệnh ghi có thể trả 403 `MINR_AGE_RESTRICTED` theo R39 và R46. Các mã `MINR_*` thuộc 22_MINR.

| Method, path | Quyền (server) | Request chính | Response chính | Lỗi | Idem | Rate limit |
| --- | --- | --- | --- | --- | --- | --- |
| GET /feed?filter=latest\|following&cursor=&limit= | user | — | `{data:[post_card], next_cursor, has_more}` | 400 `CURSOR_INVALID` | — | read |
| POST /posts | user active, đã đồng ý điều khoản | `{body, media_ids[], mention_user_ids[]}` | 201 `post` (có `status`, `audience_restriction`, `version`, ETag) | 400 thiếu key; 403 `MINR_AGE_RESTRICTED` (R39, R46), `FEATURE_DISABLED` (có ảnh khi gate đóng), `ACCOUNT_RESTRICTED`; 404 media; 409 `COMM_MEDIA_NOT_READY`; 422 `VALIDATION_FAILED`, `COMM_CONTENT_BLOCKED`, `IDEMPOTENCY_KEY_REUSED`; 429 | IK bắt buộc (HM-COMM-001) | ugc + R4 |
| GET /posts/{id} | R16; tác giả thấy mọi trạng thái trừ `deleted` | — | `post` + `moderation_notice_id` (chỉ tác giả) | 404 | — | read |
| PATCH /posts/{id} | tác giả | `If-Match`; `{body, mention_user_ids[]}` | 200 `post` | 403 `MINR_AGE_RESTRICTED`; 404; 409 `COMM_EDIT_WINDOW_CLOSED`, `STATE_TRANSITION_INVALID`; 412; 428; 422 | If-Match | ugc |
| DELETE /posts/{id} | tác giả | — | 204 | 404 | nat | ugc |
| GET /users/{id}/posts?cursor= | user; chủ thấy thêm trạng thái chưa đăng | — | `{data:[post_card]}` keyset `(created_at, id)` giảm dần | 404 (chặn, tài khoản ẩn) | — | read |
| GET /posts/{id}/comments?cursor= | R16 | — | bình luận cấp 1 keyset `(created_at, id)` tăng dần, kèm `reply_count`, tombstone | 404 | — | read |
| POST /posts/{id}/comments | user active | `{body, parent_comment_id?, mention_user_ids[]}` | 201 `comment` (có `status`, `audience_restriction`) | 403 `MINR_AGE_RESTRICTED`; 404; 409 `COMM_COMMENTS_CLOSED`; 422; 429 | IK bắt buộc | ugc + R4 |
| GET /comments/{id}/replies?cursor= | R16 | — | trả lời keyset `(created_at, id)` tăng dần | 404 | — | read |
| PATCH /comments/{id} | tác giả | `If-Match`; `{body, mention_user_ids[]}` | 200 `comment` | như PATCH bài | If-Match | ugc |
| DELETE /comments/{id} | tác giả | — | 204 | 404 | nat | ugc |
| PUT /targets/{type}/{id}/reaction | user; `type` ∈ `post`, `comment` | `{reaction_type:"like"}` | 200 `{liked:true, reaction_count}` | 403 `MINR_AGE_RESTRICTED` (R46); 404; 409 (nội dung của chính mình chưa `published`); 422 type lạ | nat | soc |
| DELETE /targets/{type}/{id}/reaction | user | — | 200 `{liked:false, reaction_count}` | 404 | nat | soc |
| GET /targets/{type}/{id}/reactions?cursor= | R16 | — | người đã Like (lọc chặn) | 404 | — | read |
| GET /users/mention-candidates?q=&post_id= | user | — | ≤ `api.page.default_limit` người thỏa R7, R44 | 403 `MINR_AGE_RESTRICTED` (`under_13`); 422 | — | srch |
| POST /media/uploads | user; R20 | `{purpose, mime_type, size_bytes}` | 201 `{media_id, upload_url, upload_headers, expires_at}` | 403 `MINR_AGE_RESTRICTED` (R39, kiểm trước gate), `FEATURE_DISABLED`; 413 `MEDIA_TOO_LARGE`; 415 `MEDIA_TYPE_NOT_ALLOWED`; 429 | Không cần; bản thừa tự `expired` (R30) | upl `ratelimit.upload.per_hour = 30` |
| POST /media/{id}/complete | chủ | — | 200 `{status}` | 404; 409 `STATE_TRANSITION_INVALID` | nat | upl |
| GET /media/{id} | chủ | — | `{status, rejected_reason, variants}` | 404 | — | read |
| GET /search?q=&type=posts\|users&cursor= | user; `feature.srch.enabled` | — | `{data:[post_card] \| [user_card], next_cursor, has_more}` | 403 `FEATURE_DISABLED`; 422 truy vấn ngoài khoảng; 429 | — | srch |

Mã lỗi mới do chương này sở hữu: 409 `COMM_EDIT_WINDOW_CLOSED`, 422 `COMM_CONTENT_BLOCKED`. Mã đã có ở P-F F.3 dùng nguyên. Mã `MINR_AGE_RESTRICTED`, `MINR_PLAYTIME_EXCEEDED` do 22 sở hữu, chương này dùng nguyên.

Audit: thao tác UGC thường (đăng, sửa, xóa, Like) truy vết bằng chính bản ghi và `content_revisions`, không ghi `audit_logs` (P-G G.7). Bật hoặc tắt `feature.comm.media_image.enabled`, `ops.media.upload.enabled` ghi audit `config.change_*` (19_ADM).

WebSocket: frame `media.updated {media_id, status, rejected_reason?, variants?}` trên kênh `user:{owner_id}` (giao thức ở 03). Client không có socket thì poll `GET /media/{id}` mỗi 2 giây, tối đa 60 giây.

## 12.7. Dữ liệu

Quy ước DDL theo P-G G.1 (UUIDv7, `timestamptz`, `text + CHECK`, `version`, giới hạn độ dài ở DB ≥ config). Extension `unaccent`, `pg_trgm` (03).

```sql
CREATE FUNCTION f_unaccent(text) RETURNS text LANGUAGE sql IMMUTABLE PARALLEL SAFE
  AS $$ SELECT public.unaccent('public.unaccent', $1) $$;

CREATE TABLE posts (
  id uuid PRIMARY KEY,
  author_id uuid NOT NULL REFERENCES users(id),
  body text NOT NULL DEFAULT '' CHECK (char_length(body) <= 10000),
  status text NOT NULL CHECK (status IN
    ('pending_moderation','published','hidden','removed','rejected','deleted')),
  has_link boolean NOT NULL DEFAULT false,
  audience_restriction text NOT NULL DEFAULT 'all' CHECK (audience_restriction IN ('all','adults_only')),  -- 22 §22.7, R41
  media_count smallint NOT NULL DEFAULT 0 CHECK (media_count BETWEEN 0 AND 4),
  comments_locked boolean NOT NULL DEFAULT false,
  comment_count integer NOT NULL DEFAULT 0 CHECK (comment_count >= 0),
  reaction_count integer NOT NULL DEFAULT 0 CHECK (reaction_count >= 0),
  version integer NOT NULL DEFAULT 1,
  created_at timestamptz NOT NULL DEFAULT now(),
  published_at timestamptz, edited_at timestamptz, deleted_at timestamptz,
  status_changed_at timestamptz NOT NULL DEFAULT now(),
  search_tsv tsvector GENERATED ALWAYS AS
    (to_tsvector('simple', f_unaccent(lower(body)))) STORED,
  CHECK (status <> 'published' OR published_at IS NOT NULL),
  CHECK (char_length(body) > 0 OR media_count > 0)
);
CREATE INDEX ix_posts_feed ON posts (published_at DESC, id DESC) WHERE status = 'published';
CREATE INDEX ix_posts_author_feed ON posts (author_id, published_at DESC, id DESC) WHERE status = 'published';
CREATE INDEX ix_posts_author_all ON posts (author_id, created_at DESC, id DESC);
CREATE INDEX ix_posts_search ON posts USING gin (search_tsv) WHERE status = 'published';

CREATE TABLE post_media (
  post_id uuid NOT NULL REFERENCES posts(id),
  media_id uuid NOT NULL UNIQUE REFERENCES media_objects(id),
  position smallint NOT NULL CHECK (position BETWEEN 0 AND 3),
  PRIMARY KEY (post_id, position)
);

CREATE TABLE comments (
  id uuid PRIMARY KEY,
  post_id uuid NOT NULL REFERENCES posts(id),
  author_id uuid NOT NULL REFERENCES users(id),
  parent_comment_id uuid REFERENCES comments(id),     -- NULL = cấp 1; cha luôn là cấp 1 (kiểm ở service + trigger)
  body text NOT NULL CHECK (char_length(body) BETWEEN 1 AND 4000),
  status text NOT NULL CHECK (status IN
    ('pending_moderation','published','hidden','removed','rejected','deleted')),
  audience_restriction text NOT NULL DEFAULT 'all' CHECK (audience_restriction IN ('all','adults_only')),  -- 22 §22.7, R41
  reply_count integer NOT NULL DEFAULT 0, reaction_count integer NOT NULL DEFAULT 0,
  version integer NOT NULL DEFAULT 1,
  created_at timestamptz NOT NULL DEFAULT now(), edited_at timestamptz, deleted_at timestamptz
);
CREATE INDEX ix_comments_top ON comments (post_id, created_at, id) WHERE parent_comment_id IS NULL;
CREATE INDEX ix_comments_reply ON comments (parent_comment_id, created_at, id) WHERE parent_comment_id IS NOT NULL;
CREATE INDEX ix_comments_author ON comments (author_id, created_at);

CREATE TABLE post_reactions (
  post_id uuid NOT NULL REFERENCES posts(id), user_id uuid NOT NULL REFERENCES users(id),
  reaction_type text NOT NULL DEFAULT 'like' CHECK (reaction_type IN ('like')),
  created_at timestamptz NOT NULL DEFAULT now(), PRIMARY KEY (post_id, user_id));
CREATE TABLE comment_reactions (
  comment_id uuid NOT NULL REFERENCES comments(id), user_id uuid NOT NULL REFERENCES users(id),
  reaction_type text NOT NULL DEFAULT 'like' CHECK (reaction_type IN ('like')),
  created_at timestamptz NOT NULL DEFAULT now(), PRIMARY KEY (comment_id, user_id));
CREATE INDEX ix_post_react_user ON post_reactions (user_id);
CREATE INDEX ix_comment_react_user ON comment_reactions (user_id);

CREATE TABLE content_revisions (
  content_type text NOT NULL CHECK (content_type IN ('post','comment')),
  content_id uuid NOT NULL, version integer NOT NULL,
  body text NOT NULL, edited_at timestamptz NOT NULL,
  PRIMARY KEY (content_type, content_id, version));

CREATE TABLE content_mentions (
  content_type text NOT NULL CHECK (content_type IN ('post','comment')),
  content_id uuid NOT NULL, mentioned_user_id uuid NOT NULL REFERENCES users(id),
  created_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (content_type, content_id, mentioned_user_id));
CREATE INDEX ix_mentions_user ON content_mentions (mentioned_user_id, created_at);

CREATE TABLE media_objects (
  id uuid PRIMARY KEY,
  owner_id uuid NOT NULL REFERENCES users(id),
  purpose text NOT NULL CHECK (purpose IN ('post_image','avatar','group_avatar')),
  status text NOT NULL CHECK (status IN ('pending_upload','uploaded','processing',
    'pending_review','ready','attached','rejected','expired','deleted')),
  declared_mime text NOT NULL, declared_size_bytes integer NOT NULL CHECK (declared_size_bytes > 0),
  detected_mime text, width integer, height integer,
  sha256 bytea, pdq_original bytea, pdq_output bytea,
  nsfw_score numeric(4,3) CHECK (nsfw_score BETWEEN 0 AND 1),
  scan_attempts smallint NOT NULL DEFAULT 0,
  rejected_reason text CHECK (rejected_reason IN ('type_mismatch','too_large','too_many_pixels',
    'malware','decode_failed','policy','processing_failed')),
  variants jsonb,                                   -- {full:{key,w,h}, thumb:{key,w,h}}; key ngẫu nhiên
  expires_at timestamptz,
  created_at timestamptz NOT NULL DEFAULT now(), processed_at timestamptz,
  attached_at timestamptz, deleted_at timestamptz,
  CHECK ((status = 'rejected') = (rejected_reason IS NOT NULL))
);
CREATE INDEX ix_media_owner ON media_objects (owner_id, created_at);
CREATE INDEX ix_media_cleanup ON media_objects (expires_at) WHERE status IN ('pending_upload','ready','pending_review');
CREATE INDEX ix_media_pdq ON media_objects (pdq_original) WHERE status = 'attached';
```

| Bảng | Ràng buộc nghiệp vụ dựa vào | Lưu giữ |
| --- | --- | --- |
| `posts`, `comments` | Trạng thái 12.4; counter cùng transaction; `search_tsv` sinh trong transaction nên độ trễ index bằng 0; `audience_restriction` theo R41, lọc lúc đọc theo R42 (không thêm index riêng ở MVP) | Nội dung `deleted`/`removed` theo lịch 20_PRIV; xóa tài khoản theo DEC-012 |
| `content_revisions` | Bản trước mỗi lần sửa; chỉ staff đọc (ADM-07) | Như nội dung gốc |
| `content_mentions` | Nguồn cho thông báo mention | Như nội dung gốc |
| `post_reactions`, `comment_reactions` | PK kép = upsert | Xóa khi xóa tài khoản |
| `media_objects` | Trạng thái 12.4; hash dùng cho quét lại R31 | Metadata của ảnh `rejected`/`expired`/`deleted` theo 20_PRIV; bằng chứng CSAM theo 18_MODR |

Tham chiếu, không định nghĩa lại: `users` (gồm `age_band`, `age_review_lock`; 10_AUTH, 22 §22.13), `user_profiles` (11_PROF; cần cột `nickname_search` và index trigram, xem 12.12), `follows` (11_PROF), `user_blocks` (18_MODR), `idempotency_keys`, `outbox_events` (03), `moderation_actions`, `reports` (18_MODR). Cache `feed:latest:ids` (R19) và `blocks:{user_id}` (18_MODR, TTL `cache.blocks.ttl_seconds = 600`).

## 12.8. Sự kiện miền, thông báo, analytics

| Outbox event | Phát khi | Consumer | Payload | `dedupe_key` |
| --- | --- | --- | --- | --- |
| `post.published` | Bài vào `published` | NOTI (mention), feed cache | post_id, version | `post:{post_id}:{version}` |
| `post.updated` | Sửa bài thành công | NOTI (mention mới), feed cache | post_id, version | `post:{post_id}:{version}` |
| `content.status_changed` | Mọi chuyển trạng thái bài, bình luận (COMM và MODR cùng phát) | feed cache, purge CDN, NOTI | content_type, content_id, from, to, version | `content:{type}:{id}:{to}:{version}` |
| `comment.created` | Bình luận vào `published` | NOTI (reply, mention), ANL | comment_id, post_id, parent_id | `comment.created:{comment_id}` |
| `reaction.created` | Like mới | NOTI (gom) | target_type, target_id, actor_id | `reaction.created:{target_id}:{actor_id}:{yyyymmdd}` |
| `media.uploaded`, `media.scanned` | Ảnh qua `complete`; worker xong một lượt | Worker, RT, COMM | media_id, status, attempt | `media:{media_id}:{status}:{attempt}` |

Payload chỉ chứa ID và enum, không nội dung (P-G G.6).

Thông báo (catalog và luật gửi ở 17_NOTI): `social.reply` (bình luận vào bài của bạn, trả lời bình luận của bạn), `social.mention`, `social.reaction`. Không gửi thông báo do người có quan hệ chặn gây ra; NOTI kiểm tra lại lúc gửi. Người nhận dưới 18 tuổi không nhận thông báo về nội dung `adults_only` (R42, 22 §22.7); NOTI kiểm tra lại `audience_restriction` lúc gửi. Mention không hợp lệ theo R44 không sinh thông báo.

Analytics (từ điển ở 21_ANL, chỉ ghi khi có đồng ý, DEC-043; không ghi sự kiện T1 của người `under_13`, `13_15`; người `16_17` ghi khi chính người dùng đồng ý, 22 §22.5): `feed_viewed {filter: latest|following}`, `post_created {has_media, media_count}`, `post_edited`, `comment_created {depth}`, `reaction_added {target_type}`, `search_submitted {type, result_count}` (không gửi chuỗi tìm), `screen_viewed` cho COMM-01…05, SRCH-01, SRCH-02. Đề nghị thêm `post_share_tapped` (12.12).

## 12.9. Cấu hình

Khóa (mới) là khóa chương này thêm; còn lại lấy từ P-B. Đăng ký đầy đủ ở 40_Phu_luc_Cau_hinh.

| Key | Giá trị | Đơn vị | Khoảng cho phép |
| --- | --- | --- | --- |
| `feature.comm.media_image.enabled` | false (production tới khi đạt X-08); true ở staging với danh sách hash thử nghiệm | boolean, gate | Bật cần hai người duyệt |
| `feature.srch.enabled` | false tới khi slice tìm kiếm đạt Definition of Done, sau đó true; true ở staging | boolean, release | — |
| `ops.media.upload.enabled` | true | boolean, kill switch | — |
| `comm.post.max_chars` | 5000 | ký tự | 500–10000 |
| `comm.post.max_images` | 4 | ảnh | 1–4 |
| `comm.comment.max_chars` | 2000 | ký tự | 200–4000 |
| `comm.comment.max_depth` | 2 | cấp | 2 |
| `comm.edit.window_minutes` | 60 | phút | 5–1440 |
| `comm.mention.max_per_item.new_account` / `.default` | 3 / 10 | mention | 1–20 |
| `comm.post.max_per_day.new_account` / `.default` | 10 / 50 | bài/ngày | 1–200 |
| `comm.comment.max_per_hour.new_account` / `.default` | 30 / 120 | bình luận/giờ | 5–500 |
| `ratelimit.ugc_write.per_minute` | 10 | lệnh/phút | 1–60 |
| `ratelimit.social_toggle.per_minute` | 60 | lệnh/phút | 10–300 |
| `ratelimit.upload.per_hour` | 30 | yêu cầu/giờ | 5–200 |
| `ratelimit.search.per_minute` | 30 | truy vấn/phút | 5–120 |
| `cache.feed.latest_ttl_seconds` | 10 | giây | 0–60 |
| `ui.feed.card.collapsed_lines` (mới) | 8 | dòng | 3–20 |
| `upload.presign_ttl_seconds` | 900 | giây | 60–3600 |
| `upload.orphan_ttl_hours` | 24 | giờ | 1–72 |
| `upload.limits.post_image.max_bytes` | 10485760 | byte | ≤ 10485760 (DEC-017) |
| `upload.limits.avatar.max_bytes` | 5242880 | byte | ≤ 10485760 |
| `upload.limits.group_avatar.max_bytes` (mới) | 5242880 | byte | ≤ 10485760 |
| `media.image.max_pixels` | 40000000 | pixel | 10000000–60000000 |
| `media.image.output_max_edge_px` | 2048 | px | 1024–4096 |
| `media.avatar.output_max_edge_px` (mới) | 512 | px | 256–1024 |
| `media.image.thumb_edge_px` (mới) | 640 | px | 320–1024 |
| `media.image.output_quality` (mới) | 82 | WebP quality | 60–95 |
| `media.scan.timeout_seconds` | 120 | giây | 30–600 |
| `media.scan.max_attempts` | 3 | lần | 1–10 |
| `media.nsfw.block_threshold` | 0.90 | điểm mô hình | 0.80–0.99, luôn > hold |
| `media.nsfw.hold_threshold` | 0.60 | điểm mô hình | 0.30–0.85 |
| `media.hash.pdq_match_distance` (mới) | 31 | Hamming/256 bit | 0–48 |
| `media.csam.hash_sync_max_age_hours` (mới) | 48 | giờ | 6–168 |
| `media.processing.p95_seconds` (mới) | 10 | giây | Mục tiêu đo, không chặn |
| `media.removal.cdn_purge_sla_minutes` | 15 | phút | 1–60 |
| `media.avatar.preset_ids` (mới) | Danh sách ID bộ avatar dựng sẵn trong design assets | danh sách | — |
| `search.query.min_chars` | 2 | ký tự | 1–5 |
| `search.query.max_chars` (mới) | 100 | ký tự | 20–200 |
| `search.recent.max_items` | 10 | mục | 0–30 |
| `search.index.max_lag_seconds` | 60 | giây | Mục tiêu đo |
| `search.user.trgm_min_similarity` (mới) | 0.3 | similarity | 0.1–0.9 |

Tham chiếu (chương khác sở hữu): `modr.premod.new_account_hours = 72`, `modr.premod.max_pending_hours = 24` (18_MODR); `api.cursor.ttl_hours = 24`, `api.page.default_limit = 20`, `api.page.max_size = 50`, `api.idempotency.ttl_hours = 24` (03); `home.highlights.count = 5` (01); `minr.playtime.scope = whole_app` (22, dùng ở R45).

## 12.10. Bảo mật, quyền riêng tư, chống lạm dụng

| Chủ đề | Quy định |
| --- | --- |
| Phân quyền theo đối tượng | Sửa, xóa chỉ tác giả (so `author_id` với `sub`); ID không đoán được không thay cho phân quyền (P-M M.13.2). Nội dung không hiển thị với người gọi trả 404, không 403, không 410 (HM-API-211) |
| Chặn | Lọc ở mọi đường đọc, gợi ý mention, danh sách Like, tìm kiếm, cả hai chiều; hiệu lực từ request đầu tiên sau khi commit chặn (DEC-019, 18_MODR) |
| Tài khoản bị xử lý | `restricted` bị chặn ghi theo scope (post, comment, reaction); `limited.suspended` không gọi được endpoint COMM, SRCH (DEC-048) |
| Upload | Bucket cách ly private; presigned PUT ngắn hạn ký cả `Content-Type` và `Content-Length`; magic bytes; cấm SVG, ảnh động; giới hạn pixel chống decompression bomb; giải mã trong sandbox; ClamAV; không phục vụ bản gốc; domain media không cookie, `nosniff` |
| Riêng tư ảnh | Xóa EXIF, GPS, XMP, IPTC; key object không chứa user; ảnh chỉ ra CDN sau kiểm duyệt (DEC-023) |
| CSAM | Hash tại chỗ, HMA tự host; không gửi ảnh cho LLM, dịch vụ phân loại nước ngoài hay ticket; bằng chứng hai người mới mở (18_MODR); thông điệp người dùng không lộ việc khớp hash |
| Link | Không fetch URL phía server (không SSRF); cảnh báo rời app; domain độc hại xử lý bằng danh sách của 18_MODR (`reject`) |
| Tìm kiếm | Không lưu chuỗi tìm; không tìm theo số điện thoại, họ tên hay trường riêng tư; người dùng chỉ tìm theo nickname; giới hạn 30 truy vấn/phút và `api.page.max_size = 50` để hạn chế scraping |
| Chống spam | R4, R7, R8, R37; vượt trả 429, không tự hạn chế tài khoản |
| Nháp cục bộ | Lưu trong DB cục bộ của app (drift), xóa khi đăng xuất hoặc đăng bài thành công |
| Người dưới 18 tuổi | Kiểm tra nhóm tuổi ở server cho REST và hàm đọc nội bộ (R38); không lộ tuổi của người khác qua mã lỗi, tìm kiếm, gợi ý mention hay danh sách (R38, R43, R44); `under_13`, `13_15` không upload ảnh ở mọi `purpose` (R39); nội dung `adults_only` lọc ở server, không chỉ ẩn trên giao diện (R42) |

## 12.11. Acceptance criteria và test case

### Acceptance criteria

| ID | Given | When | Then |
| --- | --- | --- | --- |
| AC-COMM-01 (v2.0 #16) | Người dùng gửi `POST /posts` với Idempotency-Key K, nội dung P | Gửi lại K + P 3 lần, tuần tự và song song, trong 24 giờ | Đúng 1 bài; mọi response cùng `post_id` và status gốc; replay có `Idempotent-Replayed: true`; `post.published` phát 1 lần |
| AC-COMM-02 (v2.0 #17) | A chặn B (định nghĩa và chủ sở hữu: 18_MODR) | A hoặc B tải feed, chi tiết, bình luận, danh sách Like, gợi ý mention, tìm kiếm | Đúng ma trận chặn của 18_MODR trên các bề mặt này, từ request đầu tiên sau commit (TC-COMM-012) |
| AC-COMM-03 (v2.0 #18) | Bình luận C bị xóa bởi tác giả hoặc bị moderator gỡ | Người dùng không có quyền kiểm duyệt tải COMM-03, COMM-04 | C không xuất hiện; nếu C còn trả lời hiển thị thì chỉ có tombstone không tác giả, không nội dung; staff vẫn đọc được C và `content_revisions` ở ADM-07 trong thời hạn lưu giữ |
| AC-COMM-04 (v2.0 #20) | Viewer đã tải trang 1 (20 bài) của feed "Mới nhất" hoặc "Theo dõi" | 5 bài mới được publish, rồi tải trang 2 bằng `next_cursor` | 0 `post_id` trùng giữa hai trang; mọi bài `published` cũ hơn bài cuối trang 1 và tồn tại lúc tải trang 1 đều có mặt ở trang 2 trở đi |
| AC-COMM-06 | Gate ảnh mở | Upload tệp 11 MB, hoặc tệp đuôi .jpg nhưng nội dung PNG khai là JPEG, hoặc SVG | Lần lượt 413 `MEDIA_TOO_LARGE` khi xin URL; `rejected` (`type_mismatch`) sau `complete`; 415 khi xin URL. Bài không thể gắn ảnh đó |
| AC-COMM-07 | URL presigned đã cấp | Dùng sau 900 giây, hoặc PUT vào object key khác, hoặc khác `Content-Length` | Storage từ chối |
| AC-COMM-08 | Gate ảnh mở | Upload tệp EICAR có header JPEG hợp lệ | Ảnh `rejected` (`malware`); bài chứa ảnh không được tạo |
| AC-COMM-11 | Bài đăng lúc T | Tác giả PATCH lúc T+59 phút, rồi lúc T+61 phút | Lần 1: 200, `version` +1, nhãn "Đã chỉnh sửa", bản cũ có trong `content_revisions`; lần 2: 409 `COMM_EDIT_WINDOW_CLOSED`, dữ liệu không đổi |
| AC-COMM-12 | Bài `published` | Người khác PATCH hoặc DELETE bài | 404; dữ liệu không đổi |
| AC-COMM-13 | Hook trả `hold` | Tác giả tạo bài | Bài `pending_moderation`; tác giả thấy banner `comm.post.status.pending` ở COMM-03 và PROF-01; người khác: không có trong feed, tìm kiếm, `GET /posts/{id}` trả 404 |
| AC-COMM-14 | Hook trả `reject` | Tác giả tạo bài | 422 `COMM_CONTENT_BLOCKED` kèm `reason_code`; không có hàng `posts`; composer giữ nguyên nội dung |
| AC-COMM-15 | Bài `published`, hook trả `hold` cho bản sửa | Tác giả sửa trong thời hạn | Bài về `pending_moderation`; biến khỏi feed của người khác ở request kế tiếp |
| AC-COMM-16 | `feature.comm.media_image.enabled = false` | App mở COMM-02; client gọi `POST /media/uploads` với từng `purpose` | Không có nút ảnh; API trả 403 `FEATURE_DISABLED` cho cả 3 `purpose`; PROF-03 chỉ cho chọn avatar dựng sẵn |
| AC-COMM-17 | Flag bật nhưng nguồn hash đồng bộ lần cuối cách 49 giờ | Gọi `POST /media/uploads` | 403 `FEATURE_DISABLED` |
| AC-COMM-18 | HMA có ảnh thử nghiệm X trong danh sách nội bộ (ảnh vô hại dùng cho test, không bao giờ dùng CSAM thật) | Upload X, và một bản X đã crop nhẹ (PDQ khác ≤ 31) | Cả hai `rejected` với lý do hiển thị chung; bản gốc nằm trong kho bằng chứng, không bị job dọn xóa; case S0 được tạo ở 18_MODR |
| AC-COMM-19 | Mô hình NSFW giả lập trả 0.95, 0.75, 0.40 cho ba ảnh | Xử lý xong | Lần lượt `rejected`, `pending_review`, `ready`; bài gắn ảnh `pending_review` vào `pending_moderation` |
| AC-COMM-20 | Ảnh JPEG có EXIF GPS và tên thiết bị | Ảnh `ready` | Biến thể `full`, `thumb` không còn metadata EXIF, GPS, XMP, IPTC; cạnh dài ≤ 2048 và ≤ 640 |
| AC-COMM-21 | Bài có 5 ảnh `ready` | `POST /posts` | 422 `VALIDATION_FAILED`; không tạo bài |
| AC-COMM-22 | Ảnh ở `processing`; ảnh `ready` của người khác | Gắn vào bài | 409 `COMM_MEDIA_NOT_READY`; 404 |
| AC-COMM-23 | Bình luận cấp 1 C1, trả lời C2 của C1 | Người dùng trả lời C2 | Bình luận mới có `parent_comment_id = C1` và mention tác giả C2; không có cấp 3 |
| AC-COMM-24 | Bài có `comments_locked = true` hoặc khác `published` | `POST /posts/{id}/comments` | 409 `COMM_COMMENTS_CLOSED` (hoặc 404 với người không phải tác giả khi bài không hiển thị) |
| AC-COMM-25 | A Like bài P | A gọi `PUT` 3 lần rồi `DELETE` 2 lần | `reaction_count` +1 rồi về giá trị ban đầu; không lỗi; 1 thông báo `social.reaction` tối đa |
| AC-COMM-26 | B chặn A | A tạo bình luận có mention B trên bài của C | Bình luận được tạo; "@B" hiển thị dạng chữ thường; B không nhận thông báo; không có hàng `content_mentions` cho B |
| AC-COMM-27 | Tài khoản tạo 10 giờ trước đã đăng 10 bài trong ngày | Đăng bài thứ 11 | 429 `RATE_LIMITED` kèm `Retry-After` |
| AC-COMM-28 | Bài `published` | Mở menu, chọn Chia sẻ | Share sheet hệ điều hành với đúng `https://{APP_DOMAIN}/post/{id}`; bài `pending_moderation` không có nút Chia sẻ |
| AC-COMM-29 | Tác giả xóa bài có 2 ảnh và 3 bình luận | Sau khi xóa | Bài 404 với mọi người kể cả tác giả; bình luận không trả về; 2 ảnh `deleted`; URL CDN trả lỗi trong ≤ 15 phút |
| AC-COMM-30 | A theo dõi B, không theo dõi C | A mở feed "Theo dõi" | Chỉ có bài của B và của A; khi A chưa theo dõi ai và chưa có bài thì hiện E với CTA "Xem bài mới nhất" |
| AC-COMM-31 | Composer có chữ, app bị tắt | Mở lại COMM-02 | Hỏi "Tiếp tục bản nháp?"; chọn tiếp tục thì khôi phục chữ; đăng thành công thì nháp bị xóa |
| AC-COMM-32 | Người dùng `under_13` | Gọi `POST /posts`, `POST /posts/{id}/comments`, `POST /media/uploads`; gọi `PUT /targets/post/{id}/reaction` | Ba lệnh đầu 403 `MINR_AGE_RESTRICTED`, không tạo dữ liệu; Like 200 |
| AC-COMM-33 | Người dùng `13_15`, stub hook trả `allow` | Tạo bài chữ, bình luận; sửa một bài đã `published` | Cả ba ở `pending_moderation`; người khác không thấy; tác giả thấy banner `comm.post.status.pending` |
| AC-COMM-34 | Gate ảnh mở; người dùng `13_15` | `POST /media/uploads` với `post_image`, `avatar`, `group_avatar`; `POST /posts` có `media_ids` | 403 `MINR_AGE_RESTRICTED` cho cả bốn; COMM-02 không có nút ảnh; người dùng `16_17` cùng thao tác thì đi theo pipeline R20–R31 |
| AC-COMM-35 | Bài P và bình luận C (trên bài khác) mang `adults_only` | Người `16_17` tải feed, Home, tìm kiếm, `GET /posts/{P}`, luồng bình luận chứa C; người lớn làm cùng thao tác | Người `16_17`: P vắng ở feed, Home, tìm kiếm, `GET` trả 404; C hiện placeholder "Nội dung đã ẩn" không tác giả. Người lớn: thấy P, C kèm nhãn "Nội dung không phù hợp với trẻ em". Tác giả P (dưới 18 tuổi) vẫn thấy bài của mình |
| AC-COMM-36 | Moderator gắn `adults_only` cho bài của A | A sửa bài trong thời hạn | Nhãn giữ `adults_only` sau bản sửa |
| AC-COMM-37 | Người lớn A, người `13_15` B | A gõ "@" với nickname của B; A đăng bình luận có mention B; A trả lời bình luận của B | B không có trong gợi ý; "@B" là chữ thường; không có hàng `content_mentions` cho B; B không nhận thông báo; API không báo lỗi |
| AC-COMM-38 | Người `13_15` đã hết giới hạn thời gian chơi trong ngày, `minr.playtime.scope = whole_app` | Gọi `GET /feed`, `POST /posts` | 403 `MINR_PLAYTIME_EXCEEDED` |
| AC-COMM-39 | Tài khoản có `age_review_lock = true` | Tạo bài, Like, upload; tải feed; xóa bài của mình | Lệnh ghi 403 `MINR_AGE_RESTRICTED`; feed 200; xóa 204 |
| AC-SRCH-01 | Có bài `pending_moderation`, `deleted`, bài của người viewer đã chặn, bài của người đã chặn viewer, người dùng `suspended`, tất cả chứa từ "phòng ngự" | Viewer tìm "phong ngu" ở cả hai tab | Không kết quả nào trong số đó; lọc lúc truy vấn |
| AC-SRCH-02 | Bài chứa "thủ môn Đặng" | Tìm "thu mon dang", "THỦ MÔN", "thu mo" | Cả ba có bài này |
| AC-SRCH-03 | Bài vừa `published` | Tìm sau ≤ 60 giây | Có kết quả |
| AC-SRCH-11 | Có nickname "QuyDoHaNoi", "quydo", "hanoired" | Tìm người "quy do" và "@quydo" | Kết quả có "quydo" (khớp đúng) trước "QuyDoHaNoi" (tiền tố) |
| AC-SRCH-12 | Truy vấn 1 ký tự hoặc 101 ký tự | `GET /search` | 422; không truy vấn DB |
| AC-SRCH-13 | Viewer gửi 31 truy vấn trong 1 phút | Truy vấn thứ 31 | 429 kèm `Retry-After` |
| AC-SRCH-14 | Viewer tìm "abc123xyz" | Kiểm tra log ứng dụng, analytics, DB | Không chỗ nào chứa chuỗi "abc123xyz" |
| AC-SRCH-15 | Có người dùng U12 (`under_13`), U14 (`13_15`), U17 (`16_17`), A (`18_plus`) | Người lớn, người `16_17`, người `13_15` lần lượt tìm đúng nickname của từng người | Người lớn: chỉ thấy U17, A. Người `16_17` và `13_15`: thấy U14, U17, A. Không ai thấy U12. Không có kết quả thì giống truy vấn không khớp |
| AC-SRCH-16 | Bài `adults_only` chứa "phòng ngự" | Người `16_17` và người lớn tìm "phong ngu" | Người `16_17`: không có bài; người lớn: có bài kèm nhãn |

### Test case

Mỗi TC chạy ở tầng API (pytest) trừ khi ghi UI; clock giả cho mọi biên thời gian (P-M M.4).

| ID | Kịch bản (đầu vào → kỳ vọng) | AC/HM |
| --- | --- | --- |
| TC-COMM-001 | Cùng key, cùng body hai lần → một bài, cùng response | AC-COMM-01 |
| TC-COMM-002 | Cùng key, khác body → 422 `IDEMPOTENCY_KEY_REUSED`; thiếu key → 400 | AC-COMM-01, HM-COMM-001 |
| TC-COMM-003 | 10 request song song cùng key → 1 hàng `posts`, counter tăng 1 lần | AC-COMM-01 |
| TC-COMM-004 | Body rỗng không ảnh; 5001 ký tự; 5 ảnh → 422 | R1, AC-COMM-21 |
| TC-COMM-005 | Sửa ở phút 59, 60, 61 → 200, 200, 409; thiếu If-Match 428; If-Match cũ 412 | AC-COMM-11, R5 |
| TC-COMM-006 | User khác PATCH/DELETE bài, bình luận → 404; sửa bài `removed`/`rejected` → 409 | AC-COMM-12, 12.4 |
| TC-COMM-007 | Stub hook 18_MODR trả `allow`/`mask`/`hold`/`reject` khi tạo và khi sửa; bài `pending_moderation` vắng ở feed, tìm kiếm, chi tiết của người khác, có ở PROF-01 của tác giả | AC-COMM-13, 14, 15, HM-COMM-122 |
| TC-COMM-008 | Feed 45 bài, 3 trang, publish 5 bài và ẩn 1 bài giữa trang 1 và 2 → 0 trùng, 0 sót; cursor của user khác, filter khác, quá 24 giờ → 400 | AC-COMM-04, R17 |
| TC-COMM-009 | Xóa bình luận có và không có trả lời → tombstone và biến mất; staff đọc được bản cũ | AC-COMM-03 |
| TC-COMM-010 | Trả lời một trả lời → gắn cấp 1 kèm mention; bình luận vào bài locked, hidden, deleted → 409/404 | AC-COMM-23, 24 |
| TC-COMM-011 | PUT/DELETE Like lặp lại và 20 request song song → counter đúng; Like bài chưa đăng của mình 409, của người khác 404 | AC-COMM-25, R8 |
| TC-COMM-012 | A chặn B (và ngược lại): feed, chi tiết, bình luận, danh sách Like, gợi ý mention, tìm kiếm ở request kế tiếp sau commit; counter giữ nguyên | AC-COMM-02, AC-COMM-26, HM-COMM-121 |
| TC-COMM-013 | Vượt 10/50 bài/ngày, 30/120 bình luận/giờ, 10 lệnh ugc/phút, 3/10 mention → 429 hoặc 422 | AC-COMM-27, R4, R7 |
| TC-COMM-014 | `restricted` scope post → 403 `ACCOUNT_RESTRICTED`; token `limited.suspended` → 403 mọi endpoint COMM, SRCH | HM-COMM-123 |
| TC-COMM-015 | Gate đóng, nguồn hash quá 48 giờ, kill switch tắt → 403 cho 3 `purpose`; UI không có nút ảnh, PROF-03 chỉ có avatar dựng sẵn (UI) | AC-COMM-16, 17, R20 |
| TC-COMM-016 | Magic bytes sai, SVG, GIF, WebP động, HEIC, 11 MB, 50 MP, EICAR → đúng `rejected_reason` hoặc 413/415 | AC-COMM-06, 08, R23, R24 |
| TC-COMM-017 | Presign hết hạn, đổi key, đổi Content-Length → storage từ chối | AC-COMM-07 |
| TC-COMM-018 | Ảnh thử nghiệm trong danh sách nội bộ, bản crop (PDQ ≤ 31), ảnh khác xa (PDQ > 31); thêm hash mới → ảnh `attached` khớp bị ẩn, case S0 | AC-COMM-18, R31 |
| TC-COMM-019 | NSFW 0.90, 0.8999, 0.60, 0.5999 → rejected, pending_review, pending_review, ready; duyệt/từ chối ở ADM-16 đổi bài và ảnh cùng lúc | AC-COMM-19, R11 |
| TC-COMM-020 | Worker timeout 3 lần → `processing_failed`; EXIF/GPS bị xóa, cạnh dài đầu ra đúng | R27, AC-COMM-20 |
| TC-COMM-021 | Gắn ảnh `processing`, của người khác, đã gắn bài khác, sai `purpose` → 409/404 | AC-COMM-22, R29 |
| TC-COMM-022 | Job dọn: `ready` 25 giờ → `expired`; ảnh khớp CSAM không bị xóa; xóa bài → ảnh `deleted`, CDN lỗi trong ≤ 15 phút | R30, AC-COMM-29 |
| TC-COMM-023 | Share sheet đúng link; bài chưa đăng không có nút; mở link bài bị chặn, đã xóa, không tồn tại → NAV-06 cùng thông điệp (UI) | AC-COMM-28, R33 |
| TC-COMM-024 | Feed "Theo dõi" chỉ bài người được theo dõi và của mình; E state; nháp cục bộ qua tắt app, đăng xuất, đăng thành công; offline Like disabled (UI) | AC-COMM-30, 31 |
| TC-COMM-025 | Tác giả có yêu cầu xóa tài khoản → bài vắng ở feed, tìm kiếm | R16 |
| TC-COMM-026 | Ma trận ghi theo nhóm tuổi: 4 nhóm × (tạo bài, tạo bài có ảnh, bình luận, sửa, xóa, Like, upload 3 `purpose`, gợi ý mention) → đúng 22 §22.5 và R39; kiểm tuổi trước gate ảnh khi gate đóng | AC-COMM-32, 34, R39 |
| TC-COMM-027 | Tác giả `13_15`, stub hook trả lần lượt `allow`, `mask`, `hold`, `reject` khi tạo và khi sửa → `pending_moderation` cho ba kết quả đầu (bản che với `mask`), 422 cho `reject` | AC-COMM-33, R40 |
| TC-COMM-028 | Nội dung `adults_only` × viewer 4 nhóm tuổi × (feed, Home, chi tiết, `GET /users/{id}/posts`, bình luận, trả lời, tìm kiếm); tác giả dưới 18 tuổi xem nội dung của mình; response có trường `audience_restriction` | AC-COMM-35, AC-SRCH-16, R42 |
| TC-COMM-029 | Hook trả `adults_only` khi tạo; bản sửa không khớp từ khóa không hạ nhãn; moderator hạ nhãn → hiển thị lại cho người dưới 18 tuổi ở request kế tiếp | AC-COMM-36, R41 |
| TC-COMM-030 | Mention và gợi ý mention: người viết 4 nhóm × người được nhắc 4 nhóm theo R43; mention tự thêm khi trả lời (R3) | AC-COMM-37, R44 |
| TC-COMM-031 | Hết giờ chơi với `whole_app` → 403 mọi endpoint COMM, SRCH; với `game_screens` → không bị chặn; `age_review_lock` chỉ đọc, xóa được | AC-COMM-38, 39, R45, R46 |
| TC-COMM-032 | `CommunityActivityReader.list_by_author` trả bài, bình luận mọi trạng thái trừ `deleted`, đúng thứ tự keyset; không có đường REST nào của chương này trả dữ liệu đó cho token `user` của người khác | R47 |
| TC-COMM-033 | Job chuyển nhóm (clock inject): người `13_15` tròn 16 tuổi → request kế tiếp upload được ảnh, bài mới không còn bị giữ vì tuổi; bài đang chờ duyệt vẫn chờ | R48, AC-MINR-12 |
| TC-SRCH-006 | Ma trận tìm người: viewer 4 nhóm × người được tìm 4 nhóm, thêm `age_review_lock`, `unknown` → đúng R43; response không khác giữa bị lọc vì tuổi và không khớp | AC-SRCH-15, HM-SRCH-007 |
| TC-SRCH-001 | Ma trận lọc pending, deleted, chặn hai chiều, suspended, synthetic, tên nhóm chat → 0 kết quả | AC-SRCH-01, HM-SRCH-001 |
| TC-SRCH-002 | Không dấu, hoa thường, "đ"/"d", tiền tố âm tiết cuối; tìm ngay sau publish | AC-SRCH-02, 03 |
| TC-SRCH-003 | Thứ tự người dùng: đúng → tiền tố → similarity; tìm theo số điện thoại hoặc họ tên → 0 | AC-SRCH-11, HM-SRCH-003 |
| TC-SRCH-004 | 1 ký tự, 101 ký tự, chỉ ký tự điều khiển → 422; 31 truy vấn/phút → 429; flag tắt → 403 | AC-SRCH-12, 13 |
| TC-SRCH-005 | Quét log, analytics, DB sau khi tìm chuỗi đánh dấu → không có; cursor 3 trang không trùng | AC-SRCH-14, R35 |

## 12.12. Giả định, ngoài MVP, yêu cầu tới chương khác

### Giả định

| ID | Nội dung | Lý do | Tác động nếu sai | Người duyệt |
| --- | --- | --- | --- | --- |
| ASM-220 | Hash CSAM tính trên bản gốc (SHA-256, PDQ) và PDQ trên bản re-encode | Danh sách hash khớp chính xác cần tệp gốc; PDQ bản đầu ra bắt biến thể | Bỏ sót ảnh khớp danh sách SHA/MD5 | Tech Lead, Safety Lead |
| ASM-221 | Dịch vụ hash từ xa (PhotoDNA Cloud, Google Content Safety API) chỉ nhận bản re-encode và chỉ sau khi nộp hồ sơ chuyển dữ liệu (X-06); HMA tại Việt Nam là đường chính | DEC-017 cho phép các nguồn này; DEC-023 hạn chế dữ liệu ra nước ngoài | Phải thêm DPIA, đổi adapter | Compliance Officer |
| ASM-222 | MVP không có ghim bài | DEC-013 chỉ có feed sắp theo thời gian; giảm nhánh | Thêm cột, quyền Community Manager (CR-220) | PO |
| ASM-223 | "Tài khoản mới" cho giới hạn chống spam dùng chung định nghĩa 72 giờ của DEC-020 | Một định nghĩa duy nhất | Đổi khóa ở R4 | Safety Lead |
| ASM-224 | Kết quả tìm bài sắp theo thời gian, không xếp theo độ liên quan | Cursor ổn định; không phải công bố rule xếp hạng (K-VN-09) | Thêm xếp hạng cần công bố rule | PO |
| ASM-225 | Bài chưa `published` của tác giả không nằm trong feed; tác giả xem ở PROF-01, COMM-03 | Keyset theo `published_at` | Thêm khối "Bài của bạn đang chờ duyệt" ở COMM-01 | PO |
| ASM-226 | Bài của tác giả đang chờ xóa tài khoản bị ẩn khỏi feed, tìm kiếm | DEC-012 "ẩn tài khoản ngay" | Bài hiện lại trong ân hạn | Compliance Officer |
| ASM-227 | Sửa bài `published` mà hook trả `hold` thì bài về `pending_moderation` | DEC-020 áp cho nội dung, không chỉ lúc tạo | Nội dung vi phạm lọt qua đường sửa | Safety Lead |
| ASM-228 | Feed "Theo dõi" gồm cả bài của chính viewer | Người dùng thấy bài mình vừa đăng | Đổi điều kiện truy vấn | PO |
| ASM-229 | Quyết định của moderator với bài có ảnh `pending_review` áp cho cả bài và ảnh | Một thao tác, không trạng thái lệch | Thêm thao tác duyệt từng ảnh ở ADM-16 | Safety Lead |
| ASM-230 | Người `under_13`, `13_15` không upload ảnh ở mọi `purpose`, kể cả `group_avatar` | 22 §22.5 cấm ảnh trong bài và chỉ cho avatar có sẵn; một quy tắc cho mọi ảnh tải lên | Mở `group_avatar` cho `13_15` cần CR | Safety Lead |
| ASM-231 | Mention và gợi ý mention dùng cùng điều kiện với tìm kiếm người dùng ở 22 §22.5 | Mention sinh thông báo, là một cách người lớn liên hệ trẻ em | Người lớn trả lời bình luận của người `13_15` không gửi được thông báo tới trẻ | Safety Lead |
| ASM-232 | Bài `adults_only` trả 404 với người dưới 18 tuổi ở `GET /posts/{id}`; bình luận `adults_only` hiện placeholder | 22 §22.7 chỉ nêu feed, tìm kiếm, thông báo và luồng bình luận; link chia sẻ dùng cùng predicate | Hiện thêm placeholder cho bài | Safety Lead |

### Ngoài MVP

- [V1] Bộ lọc "Đang thảo luận" (phải công bố rule phân phối), video và GIF trong bài, ảnh trong tin nhắn (DEC-013, DEC-017).
- Cần CR: ghim bài (CR-220), link preview (DEC-050), lưu bài, repost hoặc chia sẻ vào tin nhắn, reaction khác Like, chủ đề, tải ảnh về máy, tìm nhóm hoặc phòng, xếp hạng tìm kiếm theo độ liên quan, nháp trên server.

### Yêu cầu tới chương khác

| Chương | Yêu cầu |
| --- | --- |
| 18_MODR | Cung cấp `PremodPolicy.evaluate` trả `allow`/`mask`/`hold`/`reject` + `reason_code` (R10), kèm `audience_restriction` khi khớp nhóm từ khóa "Nội dung người lớn" (R41, HM-MODR-529); điều kiện tác giả `13_15` → `hold` cho bài, bình luận và bản sửa (R40, HM-MODR-528); action `set_audience_restriction` cho bài, bình luận, ghi `moderation_actions` (R41); định nghĩa "tài khoản mới" dùng chung (ASM-223); hàng ADM-16 gồm bài có ảnh `pending_review` và avatar, ảnh nhóm `pending_review`; quy trình S0 và kho bằng chứng cho R26, R31; thêm hash vào danh sách nội bộ khi moderator xác nhận CSAM; sở hữu AC-COMM-02 |
| 17_NOTI | Sinh `social.reply`, `social.mention`, `social.reaction` từ `comment.created`, `post.published`, `post.updated`, `reaction.created`; đọc `content_mentions`; kiểm tra chặn và quyền xem lúc gửi, gồm điều kiện `adults_only` với người nhận dưới 18 tuổi (R42) |
| 11_PROF | Cột `avatar_preset_id`, `avatar_media_id` (purpose `avatar`); cột `nickname_search` = lower(unaccent(nickname)) với index `gin (nickname_search gin_trgm_ops)`; PROF-01/02 dùng `GET /users/{id}/posts`; bảng `follows` cho feed "Theo dõi"; PROF-03 chỉ hiện avatar có sẵn với `under_13`, `13_15` (R39); xử lý avatar ảnh đã gắn khi người dùng chuyển xuống nhóm dưới 16 tuổi (R48) |
| 13_CHAT | Ảnh nhóm dùng `purpose = group_avatar` và ảnh mặc định khi gate đóng hoặc người đổi ảnh nhóm thuộc `under_13`, `13_15` (R39) |
| 03_Kien_truc_va_Ha_tang | Bucket cách ly và bucket công khai tại Việt Nam, domain CDN media không cookie; worker ảnh sandbox với ClamAV, HMA, hai mô hình NSFW tự host; frame WS `media.updated` trên kênh `user:{id}`; extension `unaccent`, `pg_trgm` và hàm `f_unaccent`; tham chiếu khóa `upload.*`, `media.*` của chương này thay vì định nghĩa lại |
| 19_ADM | ADM-07 hiển thị `content_revisions` và ảnh làm mờ; bật `feature.comm.media_image.enabled` cần hai người duyệt và hiển thị trạng thái nguồn hash |
| 20_PRIV | Thời gian giữ bài, bình luận, revision, metadata ảnh đã xóa; mã lỗi khi chưa đồng ý điều khoản hiện hành trước UGC; công bố "bài sắp theo thời gian" trong Tiêu chuẩn cộng đồng (K-VN-09); ẩn nội dung khi có yêu cầu xóa (ASM-226) |
| 21_ANL | Thêm `post_share_tapped`; enum `filter` của `feed_viewed` chỉ còn `latest`, `following`; không ghi T1 của người dưới 16 tuổi (22 §22.5) |
| 22_MINR | `GET /guardian/children/{id}/activity` gọi `CommunityActivityReader.list_by_author` (R47); ma trận 22 §22.5 dòng đăng bài, ảnh, avatar, tìm kiếm người dùng được thực thi ở R39–R44 |
| 30_QA | Đưa AC-COMM-32…39, AC-SRCH-15, AC-SRCH-16 và TC-COMM-026…033, TC-SRCH-006 vào bộ an toàn trẻ em (TC-MINR-001) |
| 01_San_pham_va_Pham_vi | Khối Home dùng `GET /feed?filter=latest&limit={home.highlights.count}` |
| 40_Phu_luc_Cau_hinh | Đăng ký các khóa ở 12.9, gồm khóa (mới); chuỗi `comm.comment.hidden_for_minor`, `comm.content.label.adults_only`, `comm.composer.age_restricted`, `comm.composer.premod_notice` vào bảng chuỗi |

## 12.13. Ghi đè phụ lục

| Phụ lục | Mục | Nội dung bị thay | Quy định v3.1 |
| --- | --- | --- | --- |
| P-A1 | A.5 dòng 8 | "MVP ảnh, video V1 [CẦN PHÊ DUYỆT]" | Ảnh tĩnh MVP sau gate `feature.comm.media_image.enabled` (X-08); video V1 (DEC-017) |
| P-A1 | A.5 dòng 13 | Search "nhóm và phòng khi tính năng bật" | Chỉ `posts`, `users`; nhóm chat và Match Room không bao giờ tìm được (HM-SRCH-001) |
| P-A1 | A.3, A.4 | AC 17 gắn chương COMM | AC-COMM-02 giữ ID, do 18_MODR sở hữu; 12 chỉ có TC bề mặt feed, bình luận, tìm kiếm |
| P-B | B.1 `feature.comm.media_image.enabled` | "false ở production; true ở staging", loại release | Gate: false tới khi đạt X-08 và kiểm tra runtime R20; bật cần hai người duyệt |
| P-B | B.1 `feature.srch.enabled` | Không gắn điều kiện | Release toggle của tính năng MVP (DEC-054): bật khi slice tìm kiếm đạt DoD |
| P-B | B.1 `feed.hot.snapshot_ttl_minutes` | Snapshot feed xếp hạng | [V1], không đăng ký ở MVP |
| P-B | B.2 `comm.feed.trending.lookback_hours`, `comm.feed.trending.activity_window_hours` | Rule "Đang thảo luận" [CẦN PHÊ DUYỆT] | [V1], không đăng ký ở MVP |
| P-B | B.2 `home.highlights.count` | Khối "Đang thảo luận" trên Home | Khối "Bài mới trong cộng đồng", 5 bài mới nhất từ feed "Mới nhất" |
| P-B | B.2 `comm.feed.max_pinned` | Ghim tối đa 3 bài | Bỏ: MVP không ghim (ASM-222, CR-220) |
| P-B | B.2 `comm.link_preview.*` | Tham số link preview | Bỏ: không có link preview (DEC-050) |
| P-B | B.2 `media.nsfw.review_threshold` = 0.60 [CẦN PHÊ DUYỆT] | Tên và nhãn | Đổi tên `media.nsfw.hold_threshold = 0.60`; `media.nsfw.block_threshold = 0.90` đã chốt (DEC-017) |
| P-B | B.2 `media.image.max_bytes` | Khóa riêng cho kích thước ảnh | Bỏ; dùng `upload.limits.<purpose>.max_bytes` (post_image 10485760, avatar 5242880, group_avatar 5242880) |
| P-B | B.2 `comm.post.max_per_day`, `comm.comment.max_per_hour`, `comm.mention.max_per_item` | Một khóa hai giá trị, "tài khoản mới" theo `sec.new_account.days` | Tách `.new_account` / `.default` (10/50, 30/120, 3/10); tài khoản mới = < `modr.premod.new_account_hours = 72` giờ |
| P-C | C.3 HM-SEC-501 (dòng bài viết, bình luận, mention) | Định nghĩa tài khoản mới, CAPTCHA khi vượt lặp lại | Như dòng P-B trên; vượt trả 429, không CAPTCHA ở MVP |
| P-D1 | D.3 | Không có `published → pending_moderation`; `rejected` chỉ đi tới `published` | Thêm `published → pending_moderation` khi sửa và hook `hold` (R12); thêm `rejected → deleted` (tác giả); hook `reject` không tạo bài (422 `COMM_CONTENT_BLOCKED`) |
| P-D1 | D.3 HM-COMM-201 | Sửa không giới hạn thời gian | Sửa trong `comm.edit.window_minutes = 60` từ `created_at`, quá hạn 409 `COMM_EDIT_WINDOW_CLOSED` |
| P-D1 | D.4 | Bình luận pending "khi chế độ DEC-020 áp dụng"; không có sửa | Bình luận chỉ bị giữ khi khớp từ khóa "giữ"; sửa trong cùng thời hạn như bài, có `content_revisions` |
| P-D1 | D.5 | Không có trạng thái chờ người duyệt; bước xử lý chung chung | Thêm `pending_review` (NSFW ≥ 0.60); thứ tự pipeline R23–R27; `rejected_reason` theo 12.4; bằng chứng CSAM không bị job dọn xóa |
| P-D1 | D.5 HM-COMM-205 | Chỉ media `ready` được gắn | Gắn được `ready` hoặc `pending_review`; bài có ảnh `pending_review` vào `pending_moderation` (R11, R29) |
| P-E | E.1.1 | Filter "Đang thảo luận" và khối Home "Đang thảo luận" ở MVP | Chỉ "Mới nhất", "Theo dõi"; Home dùng "Bài mới trong cộng đồng"; "Đang thảo luận" [V1] |
| P-E | E.3.1 NAV-02 | `GET /feed?filter=trending` | `GET /feed?filter=latest&limit={home.highlights.count}` |
| P-E | E.3.4 COMM-02 | `POST /uploads/presign*`; media gồm video theo DEC-017 | `POST /media/uploads` → `POST /media/{id}/complete`; chỉ ảnh tĩnh, nút ảnh ẩn khi gate đóng |
| P-E | E.3.4 COMM-01 | Card có nhãn pinned | Không có ghim |
| P-E | E.4 H7 | "Đang thảo luận" toàn cộng đồng cho người mới | Khối "Bài mới trong cộng đồng" |
| P-E | E.7 `comm.feed.empty.following` | CTA "Xem bài đang thảo luận" | CTA "Xem bài mới nhất" (chuyển chip sang "Mới nhất") |
| P-E | E.9.1 HM-COMM-101 | DEC-051 [CẦN PHÊ DUYỆT] | Đã chốt: share sheet hệ điều hành, link không chứa nội dung, landing tải app |
| P-E | E.9.1 HM-COMM-102 | Community Manager ghim tối đa `comm.feed.max_pinned` bài | Không thuộc MVP (CR-220) |
| P-E | E.9.1 HM-COMM-104 | Rule "Đang thảo luận" | [V1] |
| P-E | E.9.1 HM-COMM-109 | Banner "Sửa lại"/"Vẫn đăng" | Không có "Vẫn đăng": hook `reject` chặn đăng kèm lý do; `hold` đăng ở trạng thái chờ duyệt (R10) |
| P-E | E.10 CR-006 | "Danh sách người đã thích" là CR | Danh sách người Like thuộc MVP (HM-COMM-121); "lưu bài" vẫn là CR |
| P-F | F.2 HM-API-210 | Feed xếp hạng phân trang trên snapshot `feed.hot` | MVP chỉ keyset `(published_at, id)`; snapshot [V1] |
| P-F | F.3 | Thiếu mã lỗi sửa quá hạn, nội dung bị chặn | Thêm 409 `COMM_EDIT_WINDOW_CLOSED`, 422 `COMM_CONTENT_BLOCKED` |
| P-F | F.5 HM-API-215 | Server nhận jpeg, png, webp, heic; video theo DEC-017; "scan theo Phụ lục C/J" | Server chỉ nhận `image/jpeg`, `image/png`, `image/webp` tĩnh; HEIC chuyển trên thiết bị; không video; pipeline R20–R31; thêm `purpose = group_avatar`; gate R20 |
| P-F | F.7 | `PATCH /comments/{id}` "chờ Phụ lục E xác nhận"; `GET /search` loại "theo DEC-054" | `PATCH /comments/{id}` thuộc MVP; `type` ∈ `posts`, `users`; thêm `GET /users/{id}/posts`, `GET /comments/{id}/replies`, `GET /users/mention-candidates` |
| P-G | G.2 dòng Bài viết | Cột `visibility` | Không có cột `visibility` (một audience "cộng đồng", DEC-005); thêm `has_link`, `media_count`, `search_tsv`, `status_changed_at`, `deleted_at`; thêm `audience_restriction` ∈ `all`, `adults_only` (APR-002, 22 §22.13, R41) |
| P-G | G.2 dòng Bình luận | Không có nhãn đối tượng | Thêm `audience_restriction` ∈ `all`, `adults_only` (22 §22.13, R41) |
| P-G | G.2 dòng Media | `post_media.moderation_status` | Bỏ; trạng thái nằm ở `media_objects` (12.7), có `pending_review`, `pdq_original`, `pdq_output`, `nsfw_score` |
| P-G | G.6 | Producer `media.uploaded`, `media.scanned` là "MEDIA" | Producer là module COMM (chương 12) |
| P-G | G.8 | Khóa `feed:hot:{snapshot_id}` | [V1], không dùng ở MVP |
| P-J | J.8 HM-SEC-509 | `media.nsfw.review_threshold`; `media.image.max_bytes`; ngưỡng "hiệu chỉnh theo model" | `media.nsfw.hold_threshold = 0.60`, `media.nsfw.block_threshold = 0.90` (max của hai mô hình DEC-017); `upload.limits.<purpose>.max_bytes`; cấm thêm ảnh động, HEIC phía server |
| P-K | K-VN-09 | Công bố rule "Đang thảo luận" | MVP không có xếp hạng; công bố "bài sắp theo thời gian" trong Tiêu chuẩn cộng đồng (20_PRIV) |
| P-L | L.6 `feature.comm.media_image.enabled` | Loại release, điều kiện "quét upload pass" | Loại gate; điều kiện X-08 (nguồn hash đã xác thực + luật sư duyệt S0) và kiểm tra runtime R20 |
| P-M | M.3 factory post; M.13.2 dòng "Post draft/pending/rejected/deleted" | Trạng thái `draft` … `deleted` theo COMM-02 v2.0 | Factory và ma trận IDOR dùng 6 trạng thái server ở 12.4; `draft` chỉ là nháp cục bộ trên thiết bị, không có trên server |
| P-M | M.12 TC-QA-003, TC-QA-005 | AC-COMM-01, 05, 06; AC-COMM-02, 03 | TC-QA-003 → AC-COMM-01, 04, 06; TC-QA-005 → AC-COMM-02, AC-CHAT-05 |
| P-M | M.14 Community | AC-COMM-03 = chặn DM; AC-COMM-04 = #18; AC-COMM-05 = #20 | Theo P-A1 A.3: AC-COMM-03 = #18, AC-COMM-04 = #20; điều kiện chặn DM thuộc AC-CHAT-05 (13_CHAT); AC-COMM-05 bỏ, không tái sử dụng |
| P-C | C.0, C.3 (dòng bài viết, bình luận, ảnh, tìm kiếm) | Cohort `minor_16_17` / `adult_18_plus`; gói bảo vệ chỉ cho 16–17 tuổi; hoặc "chỉ 18+" | Mọi lứa tuổi (APR-002); bốn nhóm tuổi ở 22 §22.2; ma trận 22 §22.5 thực thi ở R39–R44 |
| P-C | C.2.2 | Predicate hiển thị không có điều kiện tuổi | Predicate R16 gồm điều kiện `adults_only` của R42 (22 §22.7) |
| P-E | E.8, SRCH-01, SRCH-02 | Tìm người không có ràng buộc tuổi | R43: `under_13` không xuất hiện; `13_15` chỉ với viewer dưới 18 tuổi |
| P-E | E.3.4 COMM-01, COMM-02, COMM-03 | Composer giống nhau với mọi người dùng | Trạng thái theo nhóm tuổi ở 12.5 (R39–R42) |
| P-F | F.7 schema `post`, `comment`; F.3 | Không có `audience_restriction`; không có lỗi theo tuổi | Thêm trường `audience_restriction`; dùng `MINR_AGE_RESTRICTED`, `MINR_PLAYTIME_EXCEEDED` của 22 |
| P-N2 | Analytics sự kiện COMM, SRCH | Ghi khi người dùng đồng ý, không phân biệt tuổi | Không ghi T1 của `under_13`, `13_15`; `16_17` tự đồng ý (DEC-043, 22 §22.5) |
| P-M | M.15 AC-SRCH-01, AC-SRCH-03 | [CẦN PHÊ DUYỆT] search có thuộc MVP; khóa `srch.index.max_lag_seconds` | Search thuộc MVP (DEC-054); khóa `search.index.max_lag_seconds = 60` |
