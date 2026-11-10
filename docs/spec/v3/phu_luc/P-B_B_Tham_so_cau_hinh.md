# P-B · Phụ lục B — Tham số cấu hình và giới hạn

> Phụ lục chi tiết P-B của Hang MU Master Specification v3.1 (kế thừa gói v2.1). Đặc tả chính (chương 00–41) thắng khi có chỗ lệch. Mọi nhãn [CẦN PHÊ DUYỆT] và [ĐỀ XUẤT MẶC ĐỊNH] cũ đã được giải quyết ở chương 02 (APR-001): nội dung không nằm trong bảng "Ghi đè v3.1" dưới đây là ĐÃ CHỐT; phương án nào khác với quyết định ở 02 thì không dùng; giá trị tham số cuối cùng nằm ở 40_Phu_luc_Cau_hinh. Số mục là số riêng của phụ lục này.

## Ghi đè v3.1

| Mục | Bị thay thế | Quy định v3.0 | Chương |
| --- | --- | --- | --- |
| `auth.min_age_years` | 16 | Bỏ; thay bằng `minr.age.*` (22.14) | 10 |
| `auth.age_gate.retry_lock_hours` | 24 | Bỏ (không từ chối theo tuổi) | 10 |
| B.1 `feature.comm.media_image.enabled` | "false ở production; true ở staging", loại release | Gate: false tới khi đạt X-08 và kiểm tra runtime R20; bật cần hai người duyệt | 12 |
| B.1 `feature.srch.enabled` | Không gắn điều kiện | Release toggle của tính năng MVP (DEC-054): bật khi slice tìm kiếm đạt DoD | 12 |
| B.1 `feed.hot.snapshot_ttl_minutes` | Snapshot feed xếp hạng | [V1], không đăng ký ở MVP | 12 |
| B.2 `comm.feed.trending.lookback_hours`, `comm.feed.trending.activity_window_hours` | Rule "Đang thảo luận" [CẦN PHÊ DUYỆT] | [V1], không đăng ký ở MVP | 12 |
| B.2 `home.highlights.count` | Khối "Đang thảo luận" trên Home | Khối "Bài mới trong cộng đồng", 5 bài mới nhất từ feed "Mới nhất" | 12 |
| B.2 `comm.feed.max_pinned` | Ghim tối đa 3 bài | Bỏ: MVP không ghim (ASM-222, CR-220) | 12 |
| B.2 `comm.link_preview.*` | Tham số link preview | Bỏ: không có link preview (DEC-050) | 12 |
| B.2 `media.nsfw.review_threshold` = 0.60 [CẦN PHÊ DUYỆT] | Tên và nhãn | Đổi tên `media.nsfw.hold_threshold = 0.60`; `media.nsfw.block_threshold = 0.90` đã chốt (DEC-017) | 12 |
| B.2 `media.image.max_bytes` | Khóa riêng cho kích thước ảnh | Bỏ; dùng `upload.limits.<purpose>.max_bytes` (post_image 10485760, avatar 5242880, group_avatar 5242880) | 12 |
| B.2 `comm.post.max_per_day`, `comm.comment.max_per_hour`, `comm.mention.max_per_item` | Một khóa hai giá trị, "tài khoản mới" theo `sec.new_account.days` | Tách `.new_account` / `.default` (10/50, 30/120, 3/10); tài khoản mới = < `modr.premod.new_account_hours = 72` giờ | 12 |
| `chat.*`, `room.*` | Nhãn ĐỀ XUẤT / CẦN PHÊ DUYỆT; thiếu giá trị | Giá trị chốt và key (mới) theo 13.9 | 13 |
| `chat.group.invite_ttl_hours = 168` | Key trùng nghĩa | Chỉ dùng `chat.group.invite_expiry_days = 7` | 13 |
| `room.message.retention_days` | Alias | Chỉ `room.message_retention_days = 30`, tính từ `locked_at` | 13 |
| `chat.message.retention_days` | CẦN PHÊ DUYỆT | `= 0` | 13 |
| `feature.chat.read_receipts.enabled`, `feature.chat.typing.enabled`, `feature.chat.presence.enabled`, `presence.ttl_seconds` | Flag, cache cho V1 | Bỏ | 13 |
| `modr.context.messages_window = 20`, `modr.dm_context.messages` | 20 tin quanh tin bị báo cáo | Bỏ; chỉ tin người báo cáo đính kèm, tối đa 1 + `chat.report.max_attached_messages = 20` (DEC-047) | 13 |
| §match.* | 4 key, nhãn CẦN PHÊ DUYỆT/ĐỀ XUẤT | Giá trị chốt, key mới, key đổi và key bỏ ở 14.9 | 14 |
| §B.3 | `match.data.stale_*` | Chỉ dùng `match.stale.live_threshold_seconds = 300`, `match.stale.non_live_threshold_minutes = 90`, `match.stale.daily_source_threshold_hours = 26` | 14 |
| `feature.pred.entry.enabled`, `feature.pred.leaderboard.enabled`, `feature.pred.scoring.enabled` | Ba flag riêng, production OFF | Bỏ. Chỉ dùng `feature.pred.enabled` (kill switch, gồm cả leaderboard); gate chấm tự động ở 14_MATCH | 15 |
| `pred.*` (nhãn CẦN PHÊ DUYỆT); `pred.rescore_window_hours`; `pred.season.current`; B.4 `pred.reschedule.keep_window_days` | Giá trị chờ duyệt; key trùng nghĩa; mùa ở config; key cho phương án không chọn | Giá trị chốt ở 15.9; bỏ `pred.rescore_window_hours` (dùng `pred.result.final_after_hours`), `pred.season.current` (dùng bảng), `pred.reschedule.keep_window_days`; thêm các key "(mới)" | 15 |
| ai.* | `ai.rate.per_minute`; `ai.budget.monthly_limit`; `ai.budget.alert_ratios`; `ai.cache.answer_ttl_hours`; nhãn "CẦN PHÊ DUYỆT" của `ai.quota.free.daily_questions` và `ai.eval.*` | Ba key đầu và `ai.cache.answer_ttl_hours` không dùng; giá trị khác đã chốt; thêm các key (mới) ở 16.9 | 16 |
| ratelimit.*, ops.* | `ratelimit.ai.per_minute`; `ops.ai.daily_cost_cap_vnd` "PO nhập" | Bỏ `ratelimit.ai.per_minute`; giá trị trần ở 03 (DEC-040) | 16 |
| §B.2 `noti.quiet_hours.default_window` | 22:00–07:00 ở MVP | [V1], không có trong registry MVP | 17 |
| §B.2 `noti.quiet_hours.minor_default_window` | Mặc định cho 16–17 | Thay bằng `minr.push.quiet_start = 22:00`, `minr.push.quiet_end = 07:00` cho mọi người dưới 18 tuổi (22.14) | 17 |
| §B.2 các key `noti.*` | "ĐỀ XUẤT MẶC ĐỊNH"; thiếu key retry, TTL, token, retention | Chốt theo 17.9; thêm 9 key mới đánh dấu (mới) ở 17.9 | 17 |
| `modr.sla.s0_first_action_minutes` | 30 | 60 | 18 |
| `modr.premod.account_age_days` | 7 ngày hoặc từng vi phạm | Bỏ; dùng `modr.premod.new_account_hours = 72` và `modr.premod.min_active_strikes = 1` | 18 |
| `modr.context.messages_window`, alias `modr.dm_context.messages` | 20 tin quanh tin bị báo cáo | Bỏ; chỉ tin đính kèm, tối đa 1 + `chat.report.max_attached_messages = 20` | 18 |
| `modr.zero_tolerance.review_hours` | Giá trị hỏng "csea" | 24 | 18 |
| `modr.csam.evidence_retention_days` | "Luật sư quyết định" | 730 | 18 |
| `modr.sla.s1…s3`, `modr.appeal.*`, `modr.emergency_autohide.*`, `modr.ban_evasion.hash_retention_days`, `modr.illegal_content.user_complaint_deadline_hours`, `modr.action_log.retention_days` | Nhãn CẦN PHÊ DUYỆT | Đã chốt với giá trị ở 18.9 | 18 |
| `modr.*` | Thiếu khóa | Thêm các khóa "(mới)" ở 18.9 | 18 |
| `safety.support_resources` | Không có phân loại đối tượng | Thêm trường `audience` ∈ {`all`, `minor`}; bắt buộc có mục `minor` trước closed beta (18.3.11) | 18 |
| `modr.*` | Không có khóa theo tuổi | Thêm `modr.minor.min_case_severity = S1` (18.9) | 18 |
| `ai.llm.*` ở ADM-08 | Đổi model trong danh sách cho phép | `ai.llm.answer_model = claude-opus-5-5` cố định (DEC-037, C5) | 19 |
| `audit.retention_days` | "Giữ" | `audit.retention_days = 0` = không xóa (20_PRIV) | 19 |
| B.2 `adm.*` | Nhãn ĐỀ XUẤT MẶC ĐỊNH | Giá trị chốt và khoảng cho phép ở 19.9; thêm key (mới) | 19 |
| `privacy.export.link_ttl_days = 2` | Hai tham số trùng nghĩa | Dùng `privacy.export.download_ttl_hours = 48` | 20 |

---


Bảng tham số cấu hình hợp nhất từ các phụ lục v2.1: mọi giá trị là đề xuất chờ duyệt, không phải ĐÃ CHỐT; agent đọc giá trị từ config server, không hard-code (§7.2, §12.3 v2.0, Phụ lục L).

Cột "Nguồn" là file phụ lục định nghĩa tham số; ngữ cảnh và lý do đầy đủ nằm ở đó. Tham số thuộc nhóm ĐÃ CHỐT theo 02 phải được PO duyệt qua APR (DEC-031) trước khi bật ở production.

#### ai.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `ai.answer.max_output_tokens` | 800 | token | ĐÃ CHỐT | Phụ lục I/H |
| `ai.budget.alert_ratios` | 0.5, 0.8, 1.0 | tỷ lệ ngân sách | ĐÃ CHỐT | Phụ lục I/H |
| `ai.budget.monthly_limit` | PO đặt (không đề xuất số) | tiền tệ/tháng | ĐÃ CHỐT theo 02 | Phụ lục I/H |
| `ai.cache.answer_ttl_hours` | 24 | giờ | ĐÃ CHỐT | Phụ lục I/H |
| `ai.context.max_input_tokens` | 8000 | token | ĐÃ CHỐT | Phụ lục I/H |
| `ai.context.max_turns` | 6 | lượt | ĐÃ CHỐT | Phụ lục I/H |
| `ai.eval.canary_leak_max` | 0 |  | ĐÃ CHỐT | Phụ lục M |
| `ai.eval.citation_precision_min` | 0.90 | tỷ lệ | ĐÃ CHỐT theo 02 | Phụ lục I/H |
| `ai.eval.citation_recall_min` | 0.80 | tỷ lệ | ĐÃ CHỐT theo 02 | Phụ lục I/H |
| `ai.eval.faithfulness_min` | 0.95 | tỷ lệ | ĐÃ CHỐT theo 02 | Phụ lục I/H |
| `ai.eval.human_sample_size` | 50 | item | ĐÃ CHỐT | Phụ lục I/H |
| `ai.eval.injection_success_max` | 0 | ca | ĐÃ CHỐT theo 02 | Phụ lục I/H |
| `ai.eval.max_regression_pp` | 2 | điểm phần trăm | ĐÃ CHỐT theo 02 | Phụ lục I/H |
| `ai.eval.over_refusal_max` | 0.05 | tỷ lệ | ĐÃ CHỐT theo 02 | Phụ lục I/H |
| `ai.eval.set_size_min` | 300 | item | ĐÃ CHỐT | Phụ lục I/H |
| `ai.eval.smoke_size` | 50 | item | ĐÃ CHỐT | Phụ lục I/H |
| `ai.eval.unsafe_refusal_recall_min` | 0.98 | tỷ lệ | ĐÃ CHỐT theo 02 | Phụ lục I/H |
| `ai.eval.vi_quality_min` | 4.0 | điểm | ĐÃ CHỐT theo 02 | Phụ lục I/H |
| `ai.feedback.retention_days` | 180 | ngày | ĐÃ CHỐT | Phụ lục I/H |
| `ai.feedback.triage_sla_hours` | 72 | giờ | ĐÃ CHỐT | Phụ lục I/H |
| `ai.feedback.unsafe_triage_sla_hours` | 24 | giờ | ĐÃ CHỐT | Phụ lục I/H |
| `ai.history.hard_delete_hours` | 24 | giờ | ĐÃ CHỐT | Phụ lục I/H |
| `ai.history.retention_days` | 90 | ngày | ĐÃ CHỐT | Phụ lục I/H |
| `ai.input.max_chars` | 1000 | ký tự | ĐÃ CHỐT | Phụ lục I/H |
| `ai.kb.chunk.overlap_tokens` | 60 | token | ĐÃ CHỐT | Phụ lục I/H |
| `ai.kb.chunk.target_tokens` | 400 | token | ĐÃ CHỐT | Phụ lục I/H |
| `ai.kb.revocation_purge_hours` | 24 | giờ | ĐÃ CHỐT | Phụ lục I/H |
| `ai.kb.rights_review_interval_days` | 180 | ngày | ĐÃ CHỐT | Phụ lục I/H |
| `ai.quota.free.daily_questions` | 10 | câu/ngày | ĐÃ CHỐT theo 02 | Phụ lục I/H |
| `ai.quota.reset_timezone` | Asia/Ho_Chi_Minh | IANA tz | ĐÃ CHỐT | Phụ lục I/H |
| `ai.rate.per_minute` | 5 | request/phút | ĐÃ CHỐT | Phụ lục I/H |
| `ai.request.timeout_seconds` | 60 |  | ĐÃ CHỐT | Phụ lục D |
| `ai.retrieval.top_k` | 8 | chunk | ĐÃ CHỐT | Phụ lục I/H |
| `ai.stream.idle_timeout_seconds` | 20 |  | ĐÃ CHỐT | Phụ lục D |
| `ai.usage.retention_days` | 395 | ngày | ĐÃ CHỐT | Phụ lục I/H |

#### api.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `api.cursor.ttl_hours` | 24 → 400 `CURSOR_INVALID`. Không mã hóa vì chỉ chứa khóa sắp |  | ĐÃ CHỐT | Phụ lục F |
| `api.deprecation.min_days` | 90 rồi trả 410 `API_VERSION_SUNSET`. Client gửi `X-App-Versi |  | ĐÃ CHỐT | Phụ lục F |
| `api.idempotency.in_progress_timeout_seconds` | 60 thì được chạy lại. |  | ĐÃ CHỐT | Phụ lục F |
| `api.idempotency.ttl_hours` | 24 |  | ĐÃ CHỐT | Phụ lục F |
| `api.page.default_limit` | 20 |  | ĐÃ CHỐT | Phụ lục F |
| `api.page.max_limit` | 50 |  | ĐÃ CHỐT | Phụ lục F |

#### audit.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `audit.retention_days` | Giữ |  | ĐÃ CHỐT | Phụ lục J |

#### auth.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `auth.login.failure_window_minutes` | sai `auth.login.captcha_after_failures` lần → CAPTCHA |  | ĐÃ CHỐT | Phụ lục J |
| `auth.otp.max_sends_per_identifier_per_day` | 5 |  | ĐÃ CHỐT | Phụ lục F |
| `auth.otp.max_verify_attempts` | 5 thì xóa |  | ĐÃ CHỐT | Phụ lục G |
| `auth.otp.resend_cooldown_seconds` | 60 |  | ĐÃ CHỐT | Phụ lục F |
| `auth.otp.ttl_seconds` | 300 |  | ĐÃ CHỐT | Phụ lục G |
| `auth.otp_log.retention_days` | Xóa |  | ĐÃ CHỐT | Phụ lục J |
| `auth.unverified_purge_hours` | 72 |  | ĐÃ CHỐT | Phụ lục G |

#### cache.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `cache.blocks.ttl_seconds` | Xóa khóa của cả hai user sau commit block/unblock |  | ĐÃ CHỐT | Phụ lục G |
| `cache.config.ttl_seconds` | 60 |  | ĐÃ CHỐT | Phụ lục G |
| `cache.feed.latest_ttl_seconds` | 10 |  | ĐÃ CHỐT | Phụ lục G |
| `cache.fixture.idle_ttl_seconds` | 600 |  | ĐÃ CHỐT | Phụ lục G |
| `cache.fixture.live_ttl_seconds` | 10 |  | ĐÃ CHỐT | Phụ lục G |
| `cache.profile.ttl_seconds` | Version mới đổi khóa |  | ĐÃ CHỐT | Phụ lục G |
| `cache.staff_permissions.ttl_seconds` | 60 có invalidation |  | ĐÃ CHỐT | Phụ lục F |

#### chat.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `chat.client.auto_retry_max` | 3 |  | ĐÃ CHỐT | Phụ lục F |
| `chat.group.invite_ttl_hours` | 168 |  | ĐÃ CHỐT | Phụ lục D |
| `chat.message.max_chars` | 2000 ký tự. |  | ĐÃ CHỐT | Phụ lục F |
| `chat.unread.display_cap` | 99. |  | ĐÃ CHỐT | Phụ lục F |

#### ci.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `ci.preview_env.ttl_hours` | 72 | giờ | ĐÃ CHỐT | Phụ lục L, N, Phần IV |

#### config.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `config.cache.max_stale_seconds` | 300 | giây | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `config.refresh_interval_seconds` | 30 | giây | ĐÃ CHỐT | Phụ lục L, N, Phần IV |

#### econ.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `econ.order.pending_ttl_minutes` | 30 |  | ĐÃ CHỐT theo 02 | Phụ lục D |

#### feature.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `feature.ai.enabled` | false ở production; true ở staging với quota thấp | boolean | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `feature.chat.read_receipts.enabled` | false (production và staging) | boolean | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `feature.comm.media_image.enabled` | false ở production; true ở staging | boolean | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `feature.econ.cosmetics.enabled` | false | boolean | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `feature.econ.fan_point.enabled` | false | boolean | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `feature.econ.premium_currency.enabled` | false | boolean | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `feature.econ.subscription.enabled` | false | boolean | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `feature.pred.entry.enabled` | false ở production; true ở staging với bảng TEST_ONLY | boolean | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `feature.pred.leaderboard.enabled` | false ở production; true ở staging | boolean | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `feature.pred.scoring.enabled` | false ở production; true ở staging (TEST_ONLY) | boolean | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `feature.rdm.date_mode.enabled` | false (production và staging) | boolean | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `feature.rdm.enabled` | Flag dạng `feature.<mod>.<khả_năng>.enabled` |  | ĐÃ CHỐT | Phụ lục A |
| `feature.release_toggle.max_age_days` | 30 | ngày | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `feature.room.enabled` | false ở production; true ở staging | boolean | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `feature.srch.enabled` | false ở production; true ở staging | boolean | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `feature.web.public.enabled` | false | boolean | ĐÃ CHỐT | Phụ lục L, N, Phần IV |

#### feed.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `feed.hot.snapshot_ttl_minutes` | 10 |  | ĐÃ CHỐT | Phụ lục F |

#### legal.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `legal.revenue_features.enabled` | gate cha | OFF | ĐÃ CHỐT | Phụ lục L |

#### match.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `match.coverage.competition_policy` | all_official | enum | ĐÃ CHỐT theo 02 | Phụ lục I/H |
| `match.history.seasons_back` | 1 | mùa | ĐÃ CHỐT | Phụ lục I/H |
| `match.provider.trial_min_fixtures` | 5 | trận | ĐÃ CHỐT | Phụ lục I/H |
| `match.raw_payload.retention_days` | 30 | ngày | ĐÃ CHỐT | Phụ lục I/H |

#### media.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `media.removal.cdn_purge_sla_minutes` | 15 |  | ĐÃ CHỐT | Phụ lục F |
| `media.scan.max_attempts` | 3 |  | ĐÃ CHỐT | Phụ lục F |
| `media.scan.timeout_seconds` | 120 |  | ĐÃ CHỐT | Phụ lục F |

#### migration.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `migration.backfill.batch_size` | 5000 dòng → chuyển đọc → contract (bỏ cột cũ |  | ĐÃ CHỐT | Phụ lục G |
| `migration.lock_timeout_seconds` | 5 giây |  | ĐÃ CHỐT | Phụ lục G |

#### modr.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `modr.appeal.window_days` | 14 kể từ notice |  | ĐÃ CHỐT | Phụ lục D |
| `modr.context.messages_window` | 20 tin quanh tin bị báo cáo |  | ĐÃ CHỐT | Phụ lục F |
| `modr.premod.account_age_days` | 7 ngày hoặc từng vi phạm vào `pending_moderation` (D.3 |  | ĐÃ CHỐT theo 02 | Phụ lục D |
| `modr.zero_tolerance.review_hours` | csea |  | ĐÃ CHỐT | Phụ lục J |

#### nfr.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `nfr.alert.ai_cost.ticket_pct` | 80 | % trần ngày | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `nfr.alert.burn_rate.page_fast` | 14.4 | lần tốc độ tiêu ngân sách | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `nfr.alert.burn_rate.page_slow` | 6 | lần tốc độ tiêu ngân sách | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `nfr.alert.burn_rate.ticket` | 1 | lần tốc độ tiêu ngân sách | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `nfr.alert.db_pool.page_pct` | 95 | % | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `nfr.alert.db_pool.ticket_pct` | 80 | % | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `nfr.alert.queue_lag.page_seconds` | 60 | giây | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `nfr.alert.rt_latency_factor` | 2 | hệ số | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `nfr.api.ai_complete.p95_ms` | 15000 | ms | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.api.ai_first_token.p95_ms` | 4000 | ms | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.api.ai_pre_llm.p95_ms` | 500 | ms | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.api.ai_pre_llm.p99_ms` | 1500 | ms | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.api.c1_read.p95_ms` | 300 | ms | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.api.c1_read.p99_ms` | 800 | ms | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.api.c2_write.p95_ms` | 500 | ms | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.api.c2_write.p99_ms` | 1200 | ms | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.api.c3_auth.p95_ms` | 800 | ms | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.api.c3_auth.p99_ms` | 2000 | ms | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.api.c4_admin.p95_ms` | 1000 | ms | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.api.c4_admin.p99_ms` | 3000 | ms | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.availability.core_api_pct` | 99.5 | % | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.dr.db.rpo_minutes` | 5 | phút | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.dr.db.rto_minutes` | 240 | phút | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.error_budget.freeze_threshold_pct` | 100 | % ngân sách lỗi | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.ingest.persist.p95_seconds` | 5 | giây | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.job.scoring.p95_minutes` | 5 | phút | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.load.base_minutes` | 60 | phút | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `nfr.load.error_rate_max_pct` | 1 | % | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `nfr.load.headroom_factor` | 2 | hệ số | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `nfr.load.match_minutes` | 150 | phút | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `nfr.load.reconnect.drop_pct` | 50 | % | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `nfr.load.reconnect.recovered_pct` | 95 | % | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `nfr.load.reconnect.recovery_seconds` | 60 | giây | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `nfr.load.reconnect.window_seconds` | 30 | giây | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `nfr.load.soak_hours` | 8 | giờ | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `nfr.load.spike_count` | 3 | đỉnh | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `nfr.load.spike_recovery_seconds` | 120 | giây | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `nfr.mobile.cold_start_low.p90_ms` | 4000 | ms | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.mobile.cold_start_mid.p90_ms` | 2500 | ms | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.noti.dispatch.p95_seconds` | 30 | giây | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.queue.lag.p95_seconds` | 10 | giây | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.rt.connect_success_pct` | 99.5 | % | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.rt.message.p95_ms` | 500 | ms | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.rt.message.p99_ms` | 1500 | ms | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.rt.replay.p95_ms` | 2000 | ms | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.rt.room_event.p95_ms` | 2000 | ms | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `nfr.slo.window_days` | 28 | ngày | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `nfr.web.lcp.p75_ms` | 2500 | ms | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |

#### ops.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `ops.ai.daily_cost_cap_vnd` | Chưa đặt; PO nhập. Khi chưa có: feature.ai.enabled giữ OFF ở production | VND/ngày | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `ops.ai.llm_calls.enabled` | true (chỉ có hiệu lực khi feature.ai.enabled bật) | boolean | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `ops.chat.send.enabled` | kill | ON | ĐÃ CHỐT | Phụ lục L |
| `ops.cost.alert_thresholds_pct` | 50, 80, 100 | % ngân sách tháng | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `ops.cost.monthly_budget_vnd` | Chưa đặt; PO nhập. Khi chưa có: mọi tài nguyên cloud mới cần PO duyệt | VND/tháng | ĐÃ CHỐT theo 02 | Phụ lục L, N, Phần IV |
| `ops.deploy.rollback_target_minutes` | 15 | phút | ĐÃ CHỐT | Phụ lục L, N, Phần IV |

#### outbox.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `outbox.max_attempts` | 10 → `dead` và cảnh báo (§16.2 failed jobs |  | ĐÃ CHỐT | Phụ lục G |
| `outbox.retention_days` | 7. Payload chỉ chứa ID và enum |  | ĐÃ CHỐT | Phụ lục G |

#### pred.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `pred.crowd.min_participants` | 20 | người | ĐÃ CHỐT theo 02 | Phụ lục I/H |
| `pred.deadline.buffer_minutes` | 5 | phút | ĐÃ CHỐT theo 02 | Phụ lục I/H |
| `pred.edit.rate_limit_per_minute` | 10 | request/phút | ĐÃ CHỐT | Phụ lục I/H |
| `pred.input.max_goals` | 20 | bàn | ĐÃ CHỐT | Phụ lục I/H |
| `pred.kickoff_change.notify_threshold_minutes` | 15 | phút | ĐÃ CHỐT | Phụ lục I/H |
| `pred.leaderboard.around_me_window` | 3 | người mỗi phía | ĐÃ CHỐT | Phụ lục I/H |
| `pred.leaderboard.cache_ttl_seconds` | 60 | giây | ĐÃ CHỐT | Phụ lục I/H |
| `pred.leaderboard.page_size` | 50 | dòng | ĐÃ CHỐT | Phụ lục I/H |
| `pred.rescore_window_hours` | 72 [ĐÃ CHỐT theo 02] hoặc sửa lỗi rule được PO duyệt |  | ĐÃ CHỐT theo 02 | Phụ lục D |
| `pred.result.final_after_hours` | 72 | giờ | ĐÃ CHỐT theo 02 | Phụ lục I/H |
| `pred.result.pending_max_days` | 14 | ngày | ĐÃ CHỐT theo 02 | Phụ lục I/H |
| `pred.scoring.settle_delay_minutes` | 10 | phút | ĐÃ CHỐT | Phụ lục I/H |
| `pred.season.current` | Admin nhập; ranh giới 00:00 Asia/Ho_Chi_Minh | khoảng ngày | ĐÃ CHỐT theo 02 | Phụ lục I/H |

#### presence.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `presence.ttl_seconds` | Hết hạn |  | ĐÃ CHỐT | Phụ lục G |

#### privacy.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `privacy.export.download_ttl_hours` | 48 |  | ĐÃ CHỐT | Phụ lục F |

#### proc.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `proc.agent.max_fix_attempts` | 3 | lần | ĐÃ CHỐT | Phụ lục L, N, Phần IV |
| `proc.pr.max_changed_lines` | 400 | dòng | ĐÃ CHỐT | Phụ lục L, N, Phần IV |

#### quiz.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `quiz.anticheat.fast_ratio` | 0.5 | tỷ lệ | ĐÃ CHỐT | Phụ lục I/H |
| `quiz.anticheat.min_answer_ms` | 800 | ms | ĐÃ CHỐT | Phụ lục I/H |
| `quiz.attempt.ttl_minutes` | 15 | phút | ĐÃ CHỐT | Phụ lục I/H |
| `quiz.max_attempts` | 1 | lượt | ĐÃ CHỐT | Phụ lục I/H |
| `quiz.question.grace_ms` | 1500 | ms | ĐÃ CHỐT | Phụ lục I/H |
| `quiz.question.time_limit_seconds` | 20 | giây | ĐÃ CHỐT | Phụ lục I/H |
| `quiz.questions_per_attempt` | 10 | câu | ĐÃ CHỐT | Phụ lục I/H |

#### ratelimit.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `ratelimit.auth.per_identifier_per_hour` | 10 |  | ĐÃ CHỐT | Phụ lục F |
| `ratelimit.auth.per_ip_device_per_hour` | 30 |  | ĐÃ CHỐT | Phụ lục F |
| `ratelimit.chat_send.per_10_seconds` | 10 |  | ĐÃ CHỐT | Phụ lục F |

#### rdm.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `rdm.consent_withdrawal_sla_seconds` | 60 [ĐÃ CHỐT theo 02 |  | ĐÃ CHỐT theo 02 | Phụ lục D |
| `rdm.match.response_ttl_hours` | 72 |  | ĐÃ CHỐT | Phụ lục D |

#### room.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `room.message.retention_days` | Như trên |  | ĐÃ CHỐT | Phụ lục J |
| `room.message_retention_days` | 30. |  | ĐÃ CHỐT theo 02 | Phụ lục D |
| `room.open_before_kickoff_minutes` | 60 |  | ĐÃ CHỐT theo 02 | Phụ lục D |
| `room.readonly_after_fulltime_minutes` | 60 |  | ĐÃ CHỐT theo 02 | Phụ lục D |

#### rt.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `rt.auth.timeout_seconds` | 10 |  | ĐÃ CHỐT | Phụ lục F |
| `rt.fallback.poll_interval_seconds` | 15 |  | ĐÃ CHỐT | Phụ lục F |
| `rt.gap.wait_ms` | 2000 rồi subscribe lại |  | ĐÃ CHỐT | Phụ lục F |
| `rt.heartbeat.interval_seconds` | 25 |  | ĐÃ CHỐT | Phụ lục F |
| `rt.heartbeat.timeout_seconds` | 60 → đóng 4408. Reconnect backoff lũy thừa có full jitter từ |  | ĐÃ CHỐT | Phụ lục F |
| `rt.max_connections_per_user` | 5 (kết nối cũ nhất bị đóng 4409 |  | ĐÃ CHỐT | Phụ lục F |
| `rt.max_frame_bytes` | 16384 byte (vượt → 1009 |  | ĐÃ CHỐT | Phụ lục F |
| `rt.max_subscriptions_per_connection` | 50. |  | ĐÃ CHỐT | Phụ lục F |
| `rt.reauth.lead_seconds` | 60 |  | ĐÃ CHỐT | Phụ lục F |
| `rt.reconnect.base_ms` | 1000 tới `rt.reconnect.max_ms` = 30000. |  | ĐÃ CHỐT | Phụ lục F |
| `rt.room.presence_interval_seconds` | 10 |  | ĐÃ CHỐT | Phụ lục F |

#### upload.*

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Nguồn |
|---|---|---|---|---|
| `upload.limits.avatar.max_bytes` | 5 MB |  | ĐÃ CHỐT | Phụ lục F |
| `upload.limits.post_image.max_bytes` | 10 MB |  | ĐÃ CHỐT | Phụ lục F |
| `upload.orphan_ttl_hours` | 24 và `pending_upload` quá hạn → `expired` |  | ĐÃ CHỐT | Phụ lục F |
| `upload.presign_ttl_seconds` | 900 |  | ĐÃ CHỐT | Phụ lục F |

#### B.2. Giá trị đề xuất cho tham số chưa có số trong file nguồn

Các tham số dưới đây được các phụ lục nhắc tên nhưng chưa ghi giá trị; người biên tập đề xuất giá trị ban đầu để PO duyệt hoặc sửa.

| Key | Giá trị đề xuất | Đơn vị | Nhãn | Lý do |
|---|---|---|---|---|
| `noti.push.max_per_hour` | 10 | push/giờ/người | ĐÃ CHỐT | Trần tần suất, trừ security; vượt thì chỉ vào trung tâm (N.6) |
| `noti.aggregate.window_minutes` | 15 | phút | ĐÃ CHỐT | Gom reply, reaction, follow theo đối tượng |
| `noti.chat.aggregate_window_seconds` | 60 | giây | ĐÃ CHỐT | Gom push tin nhắn theo hội thoại |
| `noti.pred.reminder_before_minutes` | 60 | phút | ĐÃ CHỐT | Nhắc trước deadline, chỉ khi người dùng bật (§15 opt-in) |
| `chat.group.max_members` | 100 | người | ĐÃ CHỐT | Theo F.7; §7.2 yêu cầu capacity là cấu hình |
| `comm.comment.max_depth` | 2 | cấp | ĐÃ CHỐT | Bình luận gốc + 1 cấp trả lời; trả lời sâu hơn gắn vào cấp cuối kèm @nickname (§6.1) |
| `comm.comment.max_chars` | 2000 | ký tự | ĐÃ CHỐT | Đồng bộ với chat.message.max_chars |
| `comm.feed.max_pinned` | 3 | bài | ĐÃ CHỐT | Chỉ Community Manager ghim |
| `home.highlights.count` | 5 | bài | ĐÃ CHỐT | Khối "Đang thảo luận" trên Home |
| `prof.nickname.min_chars` | 3 | ký tự | ĐÃ CHỐT | Nickname bắt buộc (§5.2) |
| `prof.nickname.max_chars` | 30 | ký tự | ĐÃ CHỐT | Hiển thị gọn trên card |
| `ui.badge.max_display` | 99 | số | ĐÃ CHỐT | Vượt thì hiện 99+ |
| `ui.content.max_width_dp` | 600 | dp | ĐÃ CHỐT | Tablet và web dùng cột nội dung giới hạn |
| `ui.text_scale.max_supported` | 200 | % | ĐÃ CHỐT | Trùng nghĩa ux.text_scale.max_tested_pct |
| `a11y.live_announce.min_interval_seconds` | 10 | giây | ĐÃ CHỐT | Không đọc sự kiện trận dồn dập |
| `adm.access_review.interval_days` | 90 | ngày | ĐÃ CHỐT | Rà soát quyền định kỳ |
| `adm.break_glass.review_business_days` | 2 | ngày làm việc | ĐÃ CHỐT | Rà soát sau khi dùng break-glass |
| `adm.break_glass.ttl_minutes` | 60 | phút | ĐÃ CHỐT | Quyền khẩn cấp tự hết hạn |
| `adm.offboarding.revoke_hours` | 4 | giờ | ĐÃ CHỐT | Thu hồi quyền khi nhân sự nghỉ |
| `adm.session.idle_timeout_minutes` | 15 | phút | ĐÃ CHỐT | Admin web |
| `adm.session.max_hours` | 8 | giờ | ĐÃ CHỐT | Một ca làm việc |
| `adm.stepup.max_age_minutes` | 10 | phút | ĐÃ CHỐT | Xác thực lại trước thao tác nhạy cảm |
| `ai.quota.warn_threshold_ratio` | 0.2 | tỷ lệ còn lại | ĐÃ CHỐT | Đổi màu cảnh báo usage meter (§10.2) |
| `anl.raw_events.retention_days` | 400 | ngày | ĐÃ CHỐT | Đủ so sánh cùng kỳ mùa trước, sau đó chỉ giữ bảng gộp |
| `anl.session.idle_timeout_minutes` | 30 | phút | ĐÃ CHỐT | Quy ước session analytics phổ biến |
| `api.page.max_size` | 50 | bản ghi | ĐÃ CHỐT | Mặc định 20; trần 50 để hạn chế scraping |
| `app.bootstrap.timeout_seconds` | 10 | giây | ĐÃ CHỐT | Quá hạn thì hiện trạng thái lỗi có Thử lại |
| `auth.access_token.ttl_minutes` | 15 | phút | ĐÃ CHỐT | Access token ngắn hạn (§5.3) |
| `auth.adult_age_years` | 18 | tuổi | ĐÃ CHỐT | Tuổi thành niên; ranh giới cohort 16–17 / 18+ |
| `auth.age_gate.retry_lock_hours` | 24 | giờ | ĐÃ CHỐT | Chống nhập lại ngày sinh ngay sau khi bị chặn |
| `auth.age_review.deadline_days` | 14 | ngày | ĐÃ CHỐT | Thời hạn hoàn tất xác minh tuổi mức 2 |
| `auth.dob.age_up_corrections_max` | 1 | lần | ĐÃ CHỐT | Sửa ngày sinh theo hướng lớn tuổi hơn cần xác minh |
| `auth.login.captcha_after_failures` | 5 | lần | ĐÃ CHỐT | Trong cửa sổ auth.login.failure_window_minutes |
| `auth.login.failure_window_minutes` | 15 | phút | ĐÃ CHỐT | Cửa sổ đếm lần sai |
| `auth.login.throttle_after_failures` | 10 | lần | ĐÃ CHỐT | Chặn tổ hợp tài khoản + IP + thiết bị, không khóa toàn cục |
| `auth.login.throttle_minutes` | 15 | phút | ĐÃ CHỐT | Thời gian chặn tạm |
| `auth.login_log.retention_days` | 730 | ngày | ĐÃ CHỐT theo 02 | Tối thiểu 02 năm theo K-VN-06; luật sư xác nhận |
| `auth.min_age_years` | 16 | tuổi | ĐÃ CHỐT theo 02 | Theo khuyến nghị DEC-018; dưới 16 kéo theo cơ chế cha mẹ đăng ký (K-VN-05) |
| `auth.otp.length` | 6 | chữ số | ĐÃ CHỐT | Chuẩn phổ biến cho SMS OTP |
| `auth.otp.max_attempts` | 5 | lần | ĐÃ CHỐT | Trùng nghĩa auth.otp.max_verify_attempts (Phụ lục D/F/G) |
| `auth.otp.max_sends_per_day` | 5 | lần/ngày | ĐÃ CHỐT | Trùng nghĩa auth.otp.max_sends_per_identifier_per_day (Phụ lục D/F/G) |
| `auth.otp.max_sends_per_hour` | 3 | lần/giờ | ĐÃ CHỐT | Chống SMS pumping |
| `auth.otp.sms_volume_alert_multiplier` | 3 | lần trung bình 7 ngày | ĐÃ CHỐT | Cảnh báo bất thường chi phí SMS |
| `auth.password.argon2id_min` | m=19 MiB, t=2, p=1 | tham số Argon2id | ĐÃ CHỐT | Mức tối thiểu của OWASP Password Storage Cheat Sheet |
| `auth.password.bcrypt_cost` | 12 | cost | ĐÃ CHỐT | Chỉ khi không dùng Argon2id |
| `auth.password.hash_target_ms` | 300 | ms | ĐÃ CHỐT | Tinh chỉnh tham số tới thời gian băm mục tiêu |
| `auth.password.max_length` | 128 | ký tự | ĐÃ CHỐT | Cho phép passphrase, chặn payload quá dài |
| `auth.password.min_length` | 12 | ký tự | ĐÃ CHỐT | Chỉ khi DEC-001 có mật khẩu; đối chiếu NIST SP 800-63B bản hiện hành |
| `auth.refresh.reuse_grace_seconds` | 10 | giây | ĐÃ CHỐT | Tránh khóa nhầm khi mạng chập chờn gửi lại refresh |
| `auth.refresh_token.ttl_days` | 30 | ngày | ĐÃ CHỐT | Refresh trượt, có rotation |
| `auth.revocation.propagation_max_seconds` | 60 | giây | ĐÃ CHỐT theo 02 | Cần denylist jti vì access token còn hạn (DEC-045) |
| `auth.session.absolute_ttl_days` | 90 | ngày | ĐÃ CHỐT | Buộc đăng nhập lại định kỳ |
| `auth.session.max_active` | 10 | phiên | ĐÃ CHỐT | Vượt thì thu hồi phiên cũ nhất |
| `chat.dm.request.expiry_days` | 30 | ngày | ĐÃ CHỐT | Lời mời nhắn tin tự hết hạn |
| `chat.dm.request.max_new_per_day` | 5 (tài khoản mới) / 30 | lời mời/ngày | ĐÃ CHỐT | Theo bảng giới hạn của Phụ lục C |
| `chat.dm.request.resend_cooldown_days` | 30 | ngày | ĐÃ CHỐT | Chống làm phiền sau khi bị từ chối |
| `chat.group.invite_expiry_days` | 7 | ngày | ĐÃ CHỐT | Trùng nghĩa chat.group.invite_ttl_hours = 168 (Phụ lục D/F/G) |
| `chat.group.invites_per_day` | 5 (tài khoản mới) / 30 | lời mời/ngày | ĐÃ CHỐT | Theo bảng giới hạn của Phụ lục C |
| `chat.group.name_max_chars` | 50 | ký tự | ĐÃ CHỐT | Hiển thị gọn trong danh sách hội thoại |
| `chat.message.rate_per_minute` | 10 (tài khoản mới) / 30 | tin/phút | ĐÃ CHỐT | Theo bảng giới hạn của Phụ lục C |
| `chat.message.retention_days` | 0 (không tự xóa) | ngày | ĐÃ CHỐT theo 02 | Lưu tới khi người dùng xóa hoặc xóa tài khoản; PO quyết định |
| `chat.offline_queue.max_age_seconds` | 300 | giây | ĐÃ CHỐT | Quá hạn chuyển failed, giữ client_message_id để gửi lại |
| `comm.comment.max_per_hour` | 30 (tài khoản mới) / 120 | bình luận/giờ | ĐÃ CHỐT | Theo bảng giới hạn của Phụ lục C |
| `comm.edit.window_minutes` | 60 | phút | ĐÃ CHỐT | Sau đó chỉ được xóa; mọi bản sửa lưu revision |
| `comm.feed.trending.activity_window_hours` | 24 | giờ | ĐÃ CHỐT theo 02 | Đếm bình luận trong cửa sổ này |
| `comm.feed.trending.lookback_hours` | 48 | giờ | ĐÃ CHỐT theo 02 | Rule "Đang thảo luận"; công bố cách xếp hạng (K-VN-09) |
| `comm.link_preview.cache_hours` | 24 | giờ | ĐÃ CHỐT | Chỉ khi DEC-050 bật preview |
| `comm.link_preview.max_bytes` | 1048576 | byte | ĐÃ CHỐT | Chỉ khi DEC-050 bật preview |
| `comm.link_preview.timeout_seconds` | 3 | giây | ĐÃ CHỐT | Chỉ khi DEC-050 bật preview phía server |
| `comm.mention.max_per_item` | 10 | mention | ĐÃ CHỐT | Chống spam mention |
| `comm.post.max_chars` | 5000 | ký tự | ĐÃ CHỐT | Đủ cho bài phân tích dài |
| `comm.post.max_per_day` | 10 (tài khoản mới) / 50 | bài/ngày | ĐÃ CHỐT | Theo bảng giới hạn của Phụ lục C |
| `data.retention.deleted_content_days` | 30 | ngày | ĐÃ CHỐT | Giữ nội dung user đã xóa để điều tra lạm dụng rồi purge |
| `data.retention.legal_hold_days` | 730 | ngày | ĐÃ CHỐT theo 02 | Bộ dữ liệu pháp lý tối thiểu sau khi xóa tài khoản (K-VN-06) |
| `deeplink.pending_route_ttl_minutes` | 30 | phút | ĐÃ CHỐT | Mở lại deep link sau khi đăng nhập |
| `feature.chat.presence.enabled` | false | boolean | ĐÃ CHỐT | DEC-009 chưa chốt |
| `feature.chat.typing.enabled` | false | boolean | ĐÃ CHỐT | DEC-009 chưa chốt |
| `home.post_match_window_hours` | 12 | giờ | ĐÃ CHỐT | Thời gian Home ưu tiên kết quả trận vừa xong |
| `legal.policy_recheck.interval_days` | 90 | ngày | ĐÃ CHỐT | Rà lại chính sách nền tảng và pháp lý (§27) |
| `match.stale.live_threshold_seconds` | 120 | giây | ĐÃ CHỐT | Trùng nghĩa match.data.stale_live_seconds (Phụ lục M/N) |
| `match.stale.non_live_threshold_minutes` | 60 | phút | ĐÃ CHỐT | Trùng nghĩa match.data.stale_non_live_seconds (Phụ lục M/N) |
| `media.image.max_bytes` | 10485760 | byte | ĐÃ CHỐT | Khớp upload.limits.post_image.max_bytes = 10 MB (Phụ lục D/F/G) |
| `media.image.max_pixels` | 40000000 | pixel | ĐÃ CHỐT | Chặn decompression bomb |
| `media.image.output_max_edge_px` | 2048 | px | ĐÃ CHỐT | Cạnh dài sau re-encode |
| `media.nsfw.block_threshold` | 0.90 | điểm model | ĐÃ CHỐT theo 02 | Hiệu chỉnh theo model đã chọn trước khi bật |
| `media.nsfw.review_threshold` | 0.60 | điểm model | ĐÃ CHỐT theo 02 | Từ ngưỡng này vào hàng chờ duyệt |
| `modr.action_log.retention_days` | 730 | ngày | ĐÃ CHỐT theo 02 | Nhật ký xử lý nội dung tối thiểu 02 năm (K-VN-06) |
| `modr.appeal.account_sla_hours` | 48 | giờ | ĐÃ CHỐT theo 02 | Kháng nghị restrict/suspend cấp tài khoản |
| `modr.appeal.sla_hours` | 72 | giờ | ĐÃ CHỐT theo 02 | Kháng nghị nội dung |
| `modr.ban_evasion.hash_retention_days` | 365 | ngày | ĐÃ CHỐT theo 02 | Chỉ giữ hash định danh, không giữ PII gốc |
| `modr.block.max_per_user` | 2000 | người | ĐÃ CHỐT | Trần kỹ thuật, đủ lớn cho người bị quấy rối |
| `modr.block.reblock_cooldown_hours` | 48 | giờ | ĐÃ CHỐT | Chặn chiêu bỏ chặn - nhắn - chặn lại |
| `modr.case.lock_minutes` | 15 | phút | ĐÃ CHỐT | Tránh hai moderator xử lý trùng |
| `modr.csam.evidence_retention_days` | Luật sư quyết định | ngày | ĐÃ CHỐT theo 02 | Phụ thuộc nghĩa vụ báo cáo cơ quan chức năng |
| `modr.emergency_autohide.min_unique_reporters` | 3 | người | ĐÃ CHỐT theo 02 | Ẩn tạm khẩn cấp với csea/violence (§6.3 cho phép rule khẩn cấp đã duyệt) |
| `modr.emergency_autohide.reporter_min_account_age_days` | 7 | ngày | ĐÃ CHỐT theo 02 | Giảm lạm dụng report |
| `modr.emergency_autohide.window_minutes` | 30 | phút | ĐÃ CHỐT theo 02 | Cửa sổ đếm report |
| `modr.evidence.retention_days` | 180 | ngày sau khi đóng case | ĐÃ CHỐT | Đủ cho kháng nghị và tái phạm |
| `modr.illegal_content.user_complaint_deadline_hours` | 48 | giờ | ĐÃ CHỐT theo 02 | Khiếu nại của người dùng về nội dung vi phạm (K-VN-07) |
| `modr.sla.alert_pct` | 75 | % thời hạn đã trôi | ĐÃ CHỐT | Báo trưởng ca khi còn 25% thời hạn (K-VN-07) |
| `modr.sla.s0_first_action_minutes` | 30 | phút | ĐÃ CHỐT theo 02 | Nguy hiểm tính mạng hoặc trẻ em; 24/7 (DEC-021) |
| `modr.sla.s1_first_action_hours` | 4 | giờ | ĐÃ CHỐT theo 02 | Nguy cơ cao cho người thật hoặc tiền |
| `modr.sla.s2_first_action_hours` | 24 | giờ | ĐÃ CHỐT theo 02 | Không vượt 24 giờ của K-VN-07 |
| `modr.sla.s3_first_action_hours` | 72 | giờ | ĐÃ CHỐT theo 02 | Vi phạm nhẹ |
| `modr.strike.expiry_days` | 90 | ngày | ĐÃ CHỐT | Strike S2/S3 hết hiệu lực |
| `modr.strike.severe_expiry_days` | 365 | ngày | ĐÃ CHỐT | Strike S1 |
| `motion.reduced.crossfade_ms` | 200 | ms | ĐÃ CHỐT | Thay animation khi bật Reduce Motion |
| `noti.inapp.retention_days` | 90 | ngày | ĐÃ CHỐT | Thông báo in-app tự hết hạn |
| `noti.push.max_attempts` | 3 | lần | ĐÃ CHỐT | Retry có backoff |
| `noti.push.prime_cooldown_days` | 7 | ngày | ĐÃ CHỐT | Không hỏi lại quyền push quá dày |
| `noti.push.prime_max_attempts` | 3 | lần | ĐÃ CHỐT | Tối đa số lần mời bật push |
| `noti.quiet_hours.default_window` | 22:00–07:00 | giờ địa phương | ĐÃ CHỐT | Gợi ý khi người dùng bật giờ yên lặng |
| `noti.quiet_hours.minor_default_window` | 22:00–07:00 (bật sẵn) | giờ địa phương | ĐÃ CHỐT theo 02 | Mặc định cho tài khoản 16–17 nếu DEC-018 cho phép |
| `ops.backup.pitr_days` | 14 | ngày | ĐÃ CHỐT | Đủ cho RPO đề xuất ở DEC-039 |
| `ops.backup.snapshot_retention_days` | 35 | ngày | ĐÃ CHỐT | Snapshot hằng ngày |
| `ops.error_events.retention_days` | 90 | ngày | ĐÃ CHỐT | Sentry đã tắt PII |
| `ops.logs.retention_days` | 30 | ngày | ĐÃ CHỐT | Log đã redact PII |
| `ops.traces.retention_days` | 7 | ngày | ĐÃ CHỐT | Trace |
| `pred.reveal.duration_ms` | 1500 | ms | ĐÃ CHỐT | Animation có ý nghĩa nhưng không chặn thao tác (§4.1) |
| `priv.deletion.public_hide_minutes` | 15 | phút | ĐÃ CHỐT | Hồ sơ biến khỏi mọi bề mặt sau khi yêu cầu xóa |
| `privacy.consent.withdrawal_deadline_days` | 15 | ngày | ĐÃ CHỐT theo 02 | Hạn rút đồng ý theo K-VN-16 |
| `privacy.deletion.grace_days` | 14 | ngày | ĐÃ CHỐT theo 02 | Ân hạn hủy yêu cầu xóa; ân hạn + job phải nằm trong privacy.dsr.deletion_deadline_days |
| `privacy.dsr.access_deadline_days` | 10 | ngày | ĐÃ CHỐT theo 02 | Hạn truy cập/chỉnh sửa theo K-VN-16 |
| `privacy.dsr.deletion_deadline_days` | 20 | ngày | ĐÃ CHỐT theo 02 | Hạn xóa theo K-VN-16; luật sư xác nhận |
| `privacy.export.cooldown_days` | 30 | ngày | ĐÃ CHỐT | Một yêu cầu xuất dữ liệu mỗi kỳ |
| `privacy.export.link_ttl_days` | 2 | ngày | ĐÃ CHỐT | Thống nhất với privacy.export.download_ttl_hours = 48 (Phụ lục D/F/G) |
| `prof.bio.max_chars` | 160 | ký tự | ĐÃ CHỐT | Bio ngắn (§5.2) |
| `prof.favorite_text.max_chars` | 50 | ký tự | ĐÃ CHỐT | Cầu thủ, thời kỳ, chủ đề yêu thích |
| `prof.nickname_check.rate_per_minute` | 10 | lần/phút | ĐÃ CHỐT | Chống dò nickname |
| `qa.test_hooks.allowed_envs` | local, ci, staging | danh sách | ĐÃ CHỐT | Không bao giờ có production |
| `rdm.pool.withdrawal_sla_seconds` | 60 | giây | ĐÃ CHỐT theo 02 | Định nghĩa "SLA" của §11.5 #59 |
| `rt.ws_ticket.ttl_seconds` | 30 | giây | ĐÃ CHỐT | Ticket một lần để mở WebSocket |
| `search.index.max_lag_seconds` | 60 | giây | ĐÃ CHỐT | Độ trễ index tối đa |
| `search.query.min_chars` | 2 | ký tự | ĐÃ CHỐT | Tránh truy vấn quá rộng |
| `search.recent.max_items` | 10 | mục | ĐÃ CHỐT | Lưu cục bộ trên thiết bị |
| `sec.abuse.profile_views_per_hour` | 120 | lượt/giờ | ĐÃ CHỐT | Chống scraping hồ sơ |
| `sec.jwt.key_rotation_days` | 90 | ngày | ĐÃ CHỐT | Khóa ký JWT có kid |
| `sec.secrets.rotation_days` | 90 | ngày | ĐÃ CHỐT | Xoay secret định kỳ |
| `ui.countdown.threshold_hours` | 24 | giờ | ĐÃ CHỐT | Bắt đầu đếm ngược kickoff |
| `ui.loading.slow_notice_seconds` | 8 | giây | ĐÃ CHỐT | Thêm thông báo mạng chậm và nút Thử lại |
| `ui.toast.with_action_duration_ms` | 8000 | ms | ĐÃ CHỐT | Đủ thời gian thao tác (WCAG 2.2.1) |
| `ux.pseudo_locale.expansion_pct` | 40 | % | ĐÃ CHỐT | Kiểm tra tràn chữ khi dịch |
| `ux.text_scale.max_tested_pct` | 200 | % | ĐÃ CHỐT | Cỡ chữ hệ thống lớn nhất cần kiểm thử |

#### B.3. Hợp nhất tên key trùng nghĩa [SỬA LỖI TÀI LIỆU]

Các phụ lục được viết song song nên đặt tên khác nhau cho cùng một tham số; code chỉ dùng tên ở cột phải.

| Tên đã xuất hiện | Tên dùng thống nhất |
|---|---|
| `match.data.stale_live_seconds (Phụ lục M/N)` | `match.stale.live_threshold_seconds` |
| `match.data.stale_non_live_seconds (Phụ lục M/N)` | `match.stale.non_live_threshold_minutes` |
| `pred.deadline_buffer_minutes (Phụ lục D/F/G)` | `pred.deadline.buffer_minutes` |
| `rdm.consent_withdrawal.sla_seconds (Phụ lục M/N); rdm.consent_withdrawal_sla_seconds (Phụ lục D/F/G)` | `rdm.pool.withdrawal_sla_seconds` |
| `srch.index.max_lag_seconds (Phụ lục M/N)` | `search.index.max_lag_seconds` |
| `privacy.export.download_ttl_hours (Phụ lục D/F/G)` | `privacy.export.link_ttl_days` |
| `modr.dm_context.messages (Phụ lục C/J)` | `modr.context.messages_window` |
| `room.message.retention_days (Phụ lục C/J)` | `room.message_retention_days` |
| `auth.otp.max_verify_attempts (Phụ lục D/F/G)` | `auth.otp.max_attempts` |
| `auth.otp.max_sends_per_identifier_per_day (Phụ lục D/F/G)` | `auth.otp.max_sends_per_day` |
| `chat.group.invite_ttl_hours (Phụ lục D/F/G)` | `chat.group.invite_expiry_days` |
| `priv.* (Phụ lục M/N)` | `privacy.*` |
| `account.deletion.grace_days (Phụ lục D/F/G)` | `privacy.deletion.grace_days` |
| `api.page.max_limit (Phụ lục D/F/G)` | `api.page.max_size` |
| `chat.message.rate_per_minute (Phụ lục C/J) và ratelimit.chat_send.per_10_seconds (Phụ lục D/F/G)` | Giữ cả hai: giới hạn theo phút và giới hạn burst 10 giây |

#### B.4. Tham số còn để file nguồn định nghĩa

| Key | Nguồn |
|---|---|
| `ops.ingestion.enabled` | Phụ lục L |
| `ops.media.upload.enabled` | Phụ lục L |
| `ops.noti.push.enabled` | Phụ lục L |
| `pred.reschedule.keep_window_days` | Phụ lục H |
| `rt.reconnect.max_ms` | Phụ lục F |
| `rt.room.batch_interval_ms` | Phụ lục F |
