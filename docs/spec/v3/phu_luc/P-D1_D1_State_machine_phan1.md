# P-D1 · Phụ lục D (phần 1) — State machine: quy tắc chung, tài khoản, phiên, bài viết, bình luận, media, tin nhắn

> Phụ lục chi tiết P-D1 của Hang MU Master Specification v3.1 (kế thừa gói v2.1). Đặc tả chính (chương 00–41) thắng khi có chỗ lệch. Mọi nhãn [CẦN PHÊ DUYỆT] và [ĐỀ XUẤT MẶC ĐỊNH] cũ đã được giải quyết ở chương 02 (APR-001): nội dung không nằm trong bảng "Ghi đè v3.1" dưới đây là ĐÃ CHỐT; phương án nào khác với quyết định ở 02 thì không dùng; giá trị tham số cuối cùng nằm ở 40_Phu_luc_Cau_hinh. Số mục là số riêng của phụ lục này.

## Ghi đè v3.1

| Mục | Bị thay thế | Quy định v3.0 | Chương |
| --- | --- | --- | --- |
| D.1 | "xác minh OTP hoặc social login"; giải phóng email/phone | Chỉ OTP số di động; không có email | 10 |
| D.2 | Trigger "reset mật khẩu" | Không có mật khẩu; thêm lý do `phone_changed`, `owner_rejected`, `session_limit` | 10 |
| D.3 | Không có `published → pending_moderation`; `rejected` chỉ đi tới `published` | Thêm `published → pending_moderation` khi sửa và hook `hold` (R12); thêm `rejected → deleted` (tác giả); hook `reject` không tạo bài (422 `COMM_CONTENT_BLOCKED`) | 12 |
| D.3 HM-COMM-201 | Sửa không giới hạn thời gian | Sửa trong `comm.edit.window_minutes = 60` từ `created_at`, quá hạn 409 `COMM_EDIT_WINDOW_CLOSED` | 12 |
| D.4 | Bình luận pending "khi chế độ DEC-020 áp dụng"; không có sửa | Bình luận chỉ bị giữ khi khớp từ khóa "giữ"; sửa trong cùng thời hạn như bài, có `content_revisions` | 12 |
| D.5 | Không có trạng thái chờ người duyệt; bước xử lý chung chung | Thêm `pending_review` (NSFW ≥ 0.60); thứ tự pipeline R23–R27; `rejected_reason` theo 12.4; bằng chứng CSAM không bị job dọn xóa | 12 |
| D.5 HM-COMM-205 | Chỉ media `ready` được gắn | Gắn được `ready` hoặc `pending_review`; bài có ảnh `pending_review` vào `pending_moderation` (R11, R29) | 12 |
| D.6 | `deleted_by_sender` (CR-012); thiếu trạng thái khi người gửi xóa tài khoản | Không có `deleted_by_sender`; thêm `erased` ("Tin nhắn đã bị xóa", body NULL); khôi phục từ `removed_by_moderator` phát lại `message.created` | 13 |
| §D.1 `suspended` | "dừng push trừ nhóm Safety/Security" | Suspended không nhận push (phiên bị thu hồi, `limited.suspended` không đăng ký token); trung tâm chỉ safety, security; đang chờ xóa chỉ nhận `security.*` | 17 |

---


Phụ lục này định nghĩa máy trạng thái (state machine) cho các thực thể chính để backend, DB, client và QA dùng chung một bộ trạng thái, chuyển tiếp hợp lệ và tác dụng phụ; mọi trạng thái hoặc chuyển tiếp không có nguyên văn trong spec v2.0 là [ĐÃ CHỐT] trừ khi ghi khác. Yêu cầu bổ sung của phụ lục dùng dải ID HM-<MOD>-2NN để không trùng với ID mà Requirement Register gán cho nội dung gốc.

#### D.0 Quy tắc chung cho mọi state machine

| ID | Quy tắc | Nhãn |
|---|---|---|
| HM-DATA-201 | Trạng thái lưu ở cột `status` kiểu `text` + `CHECK` (Phụ lục G.1). Chỉ domain service phía server được đổi trạng thái; client gửi lệnh (command), không gửi trạng thái đích. | [ĐÃ CHỐT] |
| HM-DATA-202 | Chuyển tiếp không có trong bảng → HTTP 409 `STATE_TRANSITION_INVALID` (Phụ lục F.3), không thay đổi dữ liệu. | [ĐÃ CHỐT] |
| HM-DATA-203 | Mỗi chuyển tiếp ghi mốc thời gian (`*_at`) và, khi cột "Tác dụng phụ" nêu, ghi audit (G.7) và outbox event (G.6) **trong cùng transaction**. | [ĐÃ CHỐT] |
| HM-DATA-204 | Chuyển tiếp theo thời gian (hết hạn) do job idempotent thực hiện; nhưng mọi kiểm tra quyền tính theo thời điểm request (`expires_at <= now()` coi là đã hết hạn dù job chưa chạy). | [ĐÃ CHỐT] |
| HM-DATA-205 | Trạng thái UI phía client (đang gửi, đang upload...) không lưu vào DB và không xuất hiện trong enum của API. | [ĐÃ CHỐT] |

#### D.1 Tài khoản người dùng (`users.status`, §5.3)

Giữ nguyên 5 giá trị của §5.3 (`pending_verification, active, restricted, suspended, deleted`). Trạng thái "đang chờ xóa" mô hình hóa bằng cột phủ `deletion_scheduled_for` (khác NULL = đang trong thời gian ân hạn) để không nhân đôi tổ hợp với restricted/suspended. [ĐÃ CHỐT]

| Trạng thái | Ý nghĩa | Chuyển tiếp hợp lệ | Trigger / actor | Tác dụng phụ |
|---|---|---|---|---|
| pending_verification | Đã tạo, chưa xác minh kênh đăng ký | active; bị dọn sau `auth.unverified_purge_hours` | User xác minh OTP hoặc social login hợp lệ; job dọn | audit `auth.verified`; event `user.registered` |
| active | Dùng đầy đủ | restricted, suspended | Moderation action có hiệu lực | — |
| restricted | Bị hạn chế quyền ghi | active, suspended | Action `restrict` bắt đầu/hết hạn/bị thu hồi | Mặc định kỹ thuật: chặn lệnh ghi UGC (post, comment, message, reaction); vẫn đọc, prediction, AI, kháng nghị, xóa tài khoản. Phạm vi cuối do phụ lục moderation quyết định [ĐÃ CHỐT theo 02] |
| suspended | Tạm khóa | active | Action `suspend` bắt đầu/hết hạn/bị thu hồi | Thu hồi mọi session; đóng WebSocket mã 4403; dừng push trừ nhóm Safety/Security; ẩn hồ sơ khỏi tìm kiếm |
| deleted | Đã xóa và ẩn danh hóa | (kết thúc) | Job khi `deletion_scheduled_for <= now()` | Xử lý dữ liệu theo Phụ lục G.5 và DEC-012; giải phóng email/phone |

Quy tắc bổ sung:

- HM-AUTH-201 [ĐÃ CHỐT]: `restricted/suspended` là **giá trị suy ra** từ moderation action đang hiệu lực (suspend > restrict > không có); cột `status` chỉ là bản lưu của phép suy ra, được cập nhật trong cùng transaction tạo/thu hồi/hết hạn action. Không có API nào sửa trực tiếp `status`.
- HM-AUTH-202 [ĐÃ CHỐT theo 02, xem DEC-012]: yêu cầu xóa đặt `deletion_scheduled_for = now() + account.deletion.grace_days`; trong ân hạn: thu hồi các session khác, ẩn hồ sơ, rút khỏi mọi pool/tìm kiếm, chỉ nhận thông báo Security; user hủy được bằng lệnh hủy rõ ràng (không tự hủy chỉ vì đăng nhập). User đang bị suspended vẫn được yêu cầu xóa; dữ liệu cần cho vụ việc moderation đang mở được giữ theo DEC-012 (cần luật sư xác nhận).

#### D.2 Phiên đăng nhập và refresh token (§5.3, AC-13, AC-14)

| Thực thể | Trạng thái | Chuyển tiếp | Trigger | Tác dụng phụ |
|---|---|---|---|---|
| Session | active | revoked, expired | Logout, logout-all, admin revoke, reset mật khẩu, suspend, yêu cầu xóa tài khoản, phát hiện reuse | audit `auth.session_revoked` (kèm `revoke_reason`); event `session.revoked` → đóng WebSocket của session |
| Session | revoked / expired | (kết thúc) | — | Access token còn hạn của session bị từ chối nhờ kiểm tra `sid` (HM-AUTH-203) |
| Refresh token | issued | rotated | Dùng một lần để lấy cặp token mới | Bản ghi mới `replaced_by` |
| Refresh token | rotated | (kết thúc) | Trình lại token đã rotated = reuse | Thu hồi toàn bộ session; audit `auth.refresh_reuse_detected`; thông báo Security |

- HM-AUTH-203 [ĐÃ CHỐT]: access token mang claim `sid`; middleware kiểm tra session còn active qua cache có invalidation chủ động (G.8), để AC-14 "token bị revoke" có hiệu lực trước khi access token hết hạn. Cửa sổ ân hạn cho hai request refresh đồng thời (nếu có) do phụ lục bảo mật quy định.

#### D.3 Bài viết (§6.1 COMM-02, §6.3)

[SỬA LỖI TÀI LIỆU] §6.1 liệt kê "draft, uploading, pending_moderation, published, rejected, deleted" chung một danh sách. `draft` và `uploading` là trạng thái client (trừ khi PO duyệt draft phía server theo COMM-02 "draft local/server tùy thiết kế được duyệt"); §6.3 có hành động "hide content, remove content" nhưng danh sách trạng thái thiếu `hidden` và `removed`.

Trạng thái client của composer (không lưu server): `editing → uploading_media → ready → submitting → success | failed_retryable | failed_rejected`. Retry dùng lại cùng `Idempotency-Key` (AC-16).

| Trạng thái server | Ý nghĩa | Chuyển tiếp hợp lệ | Trigger / actor | Ai thấy / tác dụng phụ |
|---|---|---|---|---|
| pending_moderation | Chờ duyệt (khi chế độ theo DEC-020 yêu cầu, hoặc auto-screen gắn cờ) | published, rejected, deleted | Moderator, auto-screen, tác giả xóa | Chỉ tác giả (nhãn "Đang chờ duyệt") và staff |
| published | Hiển thị theo `visibility` | hidden, removed, deleted | Moderator, tác giả | Event `post.published`: feed, search index, thông báo mention |
| hidden | Moderator tạm ẩn, đảo ngược được | published, removed, deleted | Action `hide_content`; thu hồi action | Ẩn với mọi người trừ tác giả (thấy nhãn, lý do, nút kháng nghị) và staff; khóa comment/reaction mới |
| removed | Gỡ vì vi phạm | published (chỉ khi kháng nghị được chấp nhận) | Action `remove_content` | Như hidden; media bị gỡ khỏi CDN trong `media.removal.cdn_purge_sla_minutes`; nội dung giữ cho bằng chứng theo DEC-012 |
| rejected | Không qua pre-moderation | published (kháng nghị được chấp nhận) | Moderator, auto-screen | Tác giả thấy lý do và đường kháng nghị |
| deleted | Tác giả xóa | (kết thúc) | Tác giả | Ẩn mọi nơi; comment con ẩn theo; dữ liệu xử lý theo DEC-012 |

- HM-COMM-201 [ĐÃ CHỐT]: sửa bài (COMM-03 "edit/delete nếu là chủ bài") chỉ hợp lệ khi `pending_moderation` hoặc `published`; mỗi lần sửa tăng `version`, lưu bản cũ vào `content_revisions`, gắn nhãn "đã chỉnh sửa" (`edited_at`). Báo cáo (report) luôn lưu snapshot nội dung tại thời điểm báo cáo để việc sửa bài không xóa bằng chứng.
- HM-COMM-202 [ĐÃ CHỐT]: `hidden` dùng cho ẩn tạm trong lúc xem xét hoặc theo rule an toàn khẩn cấp đã duyệt (§6.3); `removed` là kết luận vi phạm. Cả hai chỉ đảo ngược bởi staff có quyền hoặc kháng nghị được chấp nhận.

#### D.4 Bình luận (§6.2, AC-18)

| Trạng thái | Chuyển tiếp hợp lệ | Trigger | Hiển thị |
|---|---|---|---|
| published | hidden, removed, deleted | Moderator, tác giả | Bình thường |
| pending_moderation | published, rejected, deleted | Chỉ khi chế độ DEC-020 áp dụng cho comment | Chỉ tác giả và staff |
| hidden / removed | published (thu hồi action, kháng nghị) | Moderator | Xem quy tắc tombstone bên dưới |
| rejected / deleted | (kết thúc) | Moderator / tác giả | Xem quy tắc tombstone |

- HM-COMM-203 [ĐÃ CHỐT]: comment không còn hiển thị mà **còn reply hiển thị** được trả về dạng tombstone (không có tác giả, không có nội dung, `status` = `deleted` hoặc `removed`) với microcopy "Bình luận đã bị xóa" / "Bình luận đã bị gỡ do vi phạm quy tắc cộng đồng"; không còn reply thì bị loại khỏi danh sách. Đây là cách hiểu đề xuất cho AC-18 "không còn xuất hiện".
- HM-COMM-204 [ĐÃ CHỐT]: comment kế thừa khả năng hiển thị của post cha mà không đổi `status` riêng; tạo comment khi post khác `published` hoặc `comments_locked = true` → 409 `COMM_COMMENTS_CLOSED` (§6.2 "server xác thực post còn mở comment").

#### D.5 Đối tượng media (§6.1 upload presigned, §20 upload scanning)

| Trạng thái | Ý nghĩa | Chuyển tiếp hợp lệ | Trigger | Tác dụng phụ |
|---|---|---|---|---|
| pending_upload | Đã cấp presigned URL | uploaded, expired | Client gọi `complete`; hết `upload.presign_ttl_seconds` | — |
| uploaded | Object đã có trên storage | processing, rejected | Server kiểm tra kích thước, MIME theo magic bytes | Sai loại/kích thước → rejected |
| processing | Đang scan, re-encode, xóa EXIF/GPS | ready, rejected | Worker; quá `media.scan.timeout_seconds` thì retry tối đa `media.scan.max_attempts` | Event `media.scanned` |
| ready | Dùng được, chưa gắn | attached, expired | Gắn vào post; hết `upload.orphan_ttl_hours` | — |
| attached | Thuộc một nội dung | deleted | Nội dung bị xóa/gỡ, hoặc tài khoản bị xóa | Xóa object và purge CDN |
| rejected / expired / deleted | (kết thúc) | — | Job dọn object | Object vật lý bị xóa; giữ metadata tối thiểu cho audit |

- HM-COMM-205 [ĐÃ CHỐT]: chỉ media `ready`, do chính người gọi tạo, đúng `purpose`, chưa gắn nơi khác mới được gắn; vi phạm → 409 `COMM_MEDIA_NOT_READY` hoặc 404.

#### D.6 Tin nhắn (§7.1, §7.4, AC-21, AC-22)

Trạng thái client: `composing → queued (offline) → sending → sent (đã nhận ack có message_id và seq) | failed`. Retry luôn dùng lại `client_message_id` cũ (§7.1); client tự retry tối đa `chat.client.auto_retry_max` lần rồi để người dùng bấm "Gửi lại".

| Trạng thái server | Ý nghĩa | Chuyển tiếp hợp lệ | Trigger | Tác dụng phụ |
|---|---|---|---|---|
| visible | Đã persist, có `seq` | removed_by_moderator; deleted_by_sender (chỉ khi Change Request CR-012 được duyệt) | Moderator (§7.3 "moderator controls", §16.2) | Event `message.removed` → WebSocket `message.deleted` (tombstone, không còn nội dung) |
| removed_by_moderator | Tombstone "Tin nhắn đã bị gỡ" | visible (thu hồi action) | Moderator | Nội dung giữ cho bằng chứng theo DEC-012 |

- HM-CHAT-201 [ĐÃ CHỐT]: "delivered" và "read" **không** là trạng thái của tin nhắn. Mỗi thành viên có `last_read_seq` dùng cho unread count của chính họ; việc hiển thị trạng thái đã đọc cho người khác là read receipt, phụ thuộc DEC-009 (xem Phụ lục F.6).
