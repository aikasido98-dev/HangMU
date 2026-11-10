# P-G · Phụ lục G — Bổ sung schema cơ sở dữ liệu

> Phụ lục chi tiết P-G của Hang MU Master Specification v3.1 (kế thừa gói v2.1). Đặc tả chính (chương 00–41) thắng khi có chỗ lệch. Mọi nhãn [CẦN PHÊ DUYỆT] và [ĐỀ XUẤT MẶC ĐỊNH] cũ đã được giải quyết ở chương 02 (APR-001): nội dung không nằm trong bảng "Ghi đè v3.1" dưới đây là ĐÃ CHỐT; phương án nào khác với quyết định ở 02 thì không dùng; giá trị tham số cuối cùng nằm ở 40_Phu_luc_Cau_hinh. Số mục là số riêng của phụ lục này.

## Ghi đè v3.1

| Mục | Bị thay thế | Quy định v3.0 | Chương |
| --- | --- | --- | --- |
| G.6 | Không cache dữ liệu Red Devils Match | Không áp dụng ở MVP | 03 |
| `users` | `email_normalized`, `password_hash`, `uq_users_email`, `age_band` có `16_17` | Bỏ các cột email và mật khẩu; `age_band` theo 22.13 | 10 |
| Hồ sơ fan | `favorite_era` theo danh mục PO duyệt | Văn bản ngắn tự do `favorite_era_text`, qua bộ lọc từ khóa | 11 |
| G.2 dòng Bài viết | Cột `visibility` | Không có cột `visibility` (một audience "cộng đồng", DEC-005); thêm `has_link`, `media_count`, `search_tsv`, `status_changed_at`, `deleted_at`; thêm `audience_restriction` ∈ `all`, `adults_only` (APR-002, 22 §22.13, R41) | 12 |
| G.2 dòng Bình luận | Không có nhãn đối tượng | Thêm `audience_restriction` ∈ `all`, `adults_only` (22 §22.13, R41) | 12 |
| G.2 dòng Media | `post_media.moderation_status` | Bỏ; trạng thái nằm ở `media_objects` (12.7), có `pending_review`, `pdq_original`, `pdq_output`, `nsfw_score` | 12 |
| G.6 | Producer `media.uploaded`, `media.scanned` là "MEDIA" | Producer là module COMM (chương 12) | 12 |
| G.8 | Khóa `feed:hot:{snapshot_id}` | [V1], không dùng ở MVP | 12 |
| G.3 `messages` | `status` ∈ {visible, removed_by_moderator}; `body` luôn bắt buộc | Thêm `erased`; `body` NULL khi `erased` | 13 |
| G.3 | Thiếu bảng lời mời, cài đặt nhắn tin, vận hành phòng | Thêm `message_requests`, `chat_user_settings`, `match_rooms`, `match_room_moderators`; `conversation_members.invite_expires_at` | 13 |
| G.5 dòng Tin nhắn | "Tin nhắn không còn khả dụng" | "Tin nhắn đã bị xóa" (DEC-012) | 13 |
| G.8 Presence | `presence:{user_id}` | Không có ở MVP; giữ `room:{id}:count` | 13 |
| G.3 `messages` | Không có cột theo đối tượng | Thêm `audience_restriction`, `body_masked` (13.7, 22 §22.13) | 13 |
| §G.2 | `result_status` {provisional, final, corrected}; `fixtures.prediction_rule_version_id`; bảng `fixture_events`, `fixture_lineups` | `result_status` {none, provisional, disputed, final, corrected}; DDL đầy đủ ở 14.7; `fixture_events`, `fixture_lineups` không có ở MVP; rule version theo fixture lưu ở bảng của 15_PRED | 14 |
| §G.6 | Ba event fixture; NOTI (match) là consumer của `fixture.event_ingested` | Thêm `fixture.result_disputed`, `fixture.abandon_resolved`, `fixture.relinked`; dedupe key 14.8; không có `fixture.event_ingested` ở MVP | 14 |
| G.2 dòng "Dự đoán", "Leaderboard"; dòng "Kết quả" (`result_status`, `result_revision` trên fixtures) | `fixtures.prediction_rule_version_id`; `leaderboard_snapshots(scope, period_key, rule_version_id, …)`; revision ở fixtures | Bảng ở 15.7; snapshot chỉ cho mùa, có `version`, `supersedes_id`; revision chấm ở `prediction_round_results` | 15 |
| G.3 DDL `prediction_rule_versions`, `predictions`, `prediction_revisions`, `prediction_scores`, `score_ledger` | Cột và CHECK cũ (`rule_version_id` trên predictions, status không có `rescored`, key ledger `score:{score_id}`, không có `season_id`, `reversal_of`) | DDL ở 15.7; key ledger `pred:award:{prediction_id}:{rule_version}:{result_revision}` và `pred:reverse:…` | 15 |
| G.5 dòng "Prediction, score_ledger" | — | Giữ nguyên ý; thêm việc gỡ khỏi snapshot hiển thị và Redis | 15 |
| G.6 dòng `fixture.result_final, fixture.result_corrected` và dòng `prediction.scored, prediction.voided` | MATCH phát sự kiện kết quả cho PRED; dedupe theo `fixture_id` | PRED tiêu thụ `fixture.updated` và đọc `regulation_score`; event PRED theo 15.8, dedupe theo `round_id` | 15 |
| G.7 nhóm prediction | `pred.submitted`, `pred.updated`, `pred.fixture_voided` trong `audit_logs` | Gửi và sửa của người dùng truy vết qua `prediction_revisions`; danh sách audit theo 15.8 | 15 |
| G.8 dòng Leaderboard | `lb:{scope}:{period}` cho mọi scope | `lb:season:{season_id}` cho mùa đang mở; trang top TTL 60 giây; theo trận đọc DB | 15 |
| G.2 | `knowledge_documents/chunks`, bảng `knowledge_sources` có `allowed_uses`, `attribution_text`; điều kiện nguồn `approved` | Bảng `kb_documents`, `kb_chunks`, `kb_synonyms` (16.7); quyền ghi trên `kb_documents.rights_status = owned`; không có `knowledge_sources` | 16 |
| G.4 | `ai_messages.citations_json` chỉ chứa `chunk_id`, `source_id` | Cột `citations` jsonb gồm `ref`, `type`, `chunk_id`, `doc_id`, `doc_version`, `tool`, `data_updated_at` | 16 |
| G.6 | `ai.answer_reported` có consumer MODR | Consumer là hàng đợi ADM-13; không tạo case MODR | 16 |
| §G.2 dòng "Thông báo" | `user_devices`, `user_notification_settings` (giờ yên lặng, xem trước push) | Bỏ `user_notification_settings`; token ở `push_tokens` (NOTI); thêm `notification_actors`, `notification_dedupe_keys`, `notification_deliveries` (17.7) | 17 |
| §G.3 `user_devices` | Cột `push_provider`, `push_token`, `push_enabled_os`, `token_updated_at`; `platform` có `web`; `timezone` "dùng cho quiet hours" | Cột push chuyển sang `push_tokens` (`ios`, `android`; `provider = 'fcm'`); phần thiết bị còn lại thuộc 10_AUTH; không dùng `timezone` cho thông báo | 17 |
| §G.3 `notification_preferences` | `category` gồm `match`, `ai`, `safety`; cột `channel` (`push`, `in_app`) | `pref_group` ∈ {`social`, `chat`, `prediction`, `prediction_reminder`}, chỉ điều khiển push; không hàng cho safety, security | 17 |
| §G.6 | `fixture.event_ingested` → "NOTI (match)"; `consent.changed` → NOTI | NOTI không tiêu thụ hai event này ở MVP; thêm consumer `report.resolved`, `premod.overdue`, `session.created`, `user.phone_changed`, `prediction.kickoff_changed`, `prediction.deadline_changed` (17.8) | 17 |
| G.2, G.3 | Chỉ có DDL `moderation_actions`, `appeals` | Thêm `moderation_cases` (có `minor_involved`), `reports` (có `reporter_kind`, `reporter_guardian_id`), `report_evidence`, `case_minor_victims`, `user_strikes`, `moderation_notices`, `keyword_*`, `evidence_*`, `ban_evasion_hashes`, `legal.legal_requests`, `legal.legal_disclosures` (18.7) | 18 |
| G.3 `moderation_actions` | CHECK 7 `action_type`; `target_type` 5 giá trị; `status` 3 giá trị | 14 `action_type`; thêm `profile_field`; thêm `pending_approval`, `rejected`; cột `approved_by`, `legal_request_id`, `override_note`, `notice_deferred_until` | 18 |
| G.4 `follows_blocks` | `user_blocks(blocker_id, blocked_id)` | Thêm `id`, `removed_at`, unique partial khi đang hiệu lực | 18 |
| G.6 `block.changed` | Producer COMM | Producer MODR; `state` ∈ {`blocked`, `unblocked`} | 18 |
| G.6 `ai.answer_reported` | Consumer MODR | Không có consumer MODR (16_AI) | 18 |
| G.3 `staff_users` | Cột `email_normalized`, `status` ∈ {active, disabled}, `mfa_enrolled_at` | DDL 19.7: thêm `display_name`, `is_break_glass`, `declared_user_id`, `status` ∈ {invited, active, disabled, expired, sealed} | 19 |
| G.3 `staff_role_assignments` | `role_code` ∈ {super_admin, content_moderator, community_manager, support, finance_operator, analyst}; CHECK `super_admin` cần `approved_by` | `role_code` theo 8 vai trò 19.3.2; mọi lần cấp vai trò cần approval `role_grant`; thêm `id`, `approval_id`, `revoked_by`, `revoke_reason` | 19 |
| G.2 dòng "Config, flag" | `config_change_requests` có `CHECK (approved_by <> requested_by)` | `approvals` (loại `config_change`) + `config_changes` append-only (19.7) | 19 |
| G.3 `audit_logs` | Không có `approval_id`; `target_id uuid` | Thêm `approval_id`; `target_id text` (key cấu hình); thêm index `(action, occurred_at)`; DDL thuộc 19_ADM | 19 |
| G.3 HM-ADM-201 | "Super admin đầu tiên tạo bằng thủ tục break-glass có audit" | Lệnh CLI `hangmu-admin bootstrap` tạo 2 lời mời SA và tài khoản break-glass `sealed` khi chưa có nhân sự (S13) | 19 |
| G.7 nhóm "staff, config" | Danh sách action `staff.*`, `config.*` | Danh sách 19.8 | 19 |
| G.7 nhóm "ops, V1" | `ledger.adjustment_*`, `payment.*` | Không có ở MVP | 19 |

---


Phụ lục này lấp khoảng trống mô hình dữ liệu §17 cho MVP bằng quy ước DDL, danh sách bảng/cột thiếu, DDL PostgreSQL cho bảng trọng yếu, phê bình baseline, quy trình xóa dữ liệu và danh mục outbox, audit, cache; mọi nội dung là [ĐÃ CHỐT] trừ ô ghi khác, tên bảng có thể chuẩn hóa nhưng giữ semantics (§17).

#### G.1 Quy ước DDL

| ID | Quy tắc |
|---|---|
| HM-DATA-206 | Khóa chính `uuid` UUIDv7 (F.2); thời điểm luôn `timestamptz` UTC; chỉ `birth_date` dùng `date`; cấm `timestamp without time zone`. |
| HM-DATA-207 | Trạng thái, loại: `text` + `CHECK`, không dùng PG enum (giá trị enum không bỏ, không đổi tên được); đổi tập giá trị bằng expand-contract: thêm CHECK mới `NOT VALID` → `VALIDATE` → bỏ CHECK cũ. |
| HM-DATA-208 | Tiền, điểm, số lượng là `integer`/`bigint`; cấm `float`/`real`. |
| HM-DATA-209 | FK mặc định `ON DELETE RESTRICT`; không hard delete `users` (G.5) nên không cascade từ user. Bản ghi bằng chứng (moderation, audit, ledger) tham chiếu đa hình không FK có chủ đích, vì phải tồn tại sau khi nội dung bị xóa. |
| HM-DATA-210 | Aggregate sửa được có `version integer NOT NULL DEFAULT 1` (ETag, F.4); counter (`comment_count`, `reaction_count`, `member_count`) cập nhật cùng transaction với thao tác gốc. |
| HM-DATA-211 | Độ dài text có `CHECK (char_length(...) <= N)`, N ở DB lớn hơn hoặc bằng giá trị config để đổi config không cần migration. |
| HM-DATA-212 | "Một bản ghi đang hiệu lực" dùng partial unique index; ledger và audit append-only: `REVOKE UPDATE, DELETE, TRUNCATE` khỏi role ứng dụng và trigger từ chối. |

#### G.2 Khoảng trống so với §17

| Khái niệm | §17 hiện có | Bổ sung |
|---|---|---|
| Tuổi | Không có | `users.birth_date` chỉ thu khi age gate cần (AUTH-02), `age_band`, `age_band_source`, `age_assured_at`; tập band và cách xác minh theo chính sách tuổi Phụ lục C/J/K và DEC-004 |
| Hồ sơ fan (AUTH-03, §12.1) | nickname, avatar_key, bio, locale, privacy_json | `favorite_player_text` (tự do, có kiểm duyệt; chưa dùng catalog cầu thủ trước DEC-011), `favorite_era` (danh mục PO duyệt), `favorite_topics text[]`, `fan_since_year smallint` (từ `prof.fan_since.min_year` = 1900 tới năm hiện tại), `field_visibility jsonb` có schema thay `privacy_json` |
| Bài viết | id, author_id, body, status, visibility, created_at, updated_at | `published_at`, `edited_at`, `version`, `comments_locked`, `comment_count`, `reaction_count`; `content_revisions(content_type, content_id, version, body, edited_at)` (HM-COMM-201) |
| Media | `post_media.moderation_status` | `media_objects` theo D.5 (owner_id, purpose, status, sha256, scan_attempts, rejected_reason, expires_at) và bảng nối `post_media(post_id, media_id, position)` |
| Hội thoại, Match Room | id, type, created_by, created_at, last_message_at | Metadata nhóm §7.2, `status`, `last_seq`, `direct_key`, `fixture_id`, `slow_mode_seconds` (G.3) |
| Thành viên, tin nhắn | role, joined_at, last_read_message_id, muted_until; không có `seq` | `state`, `last_read_seq`, `hidden_at`; `messages.seq`, `type`, `system_payload`, `request_hash` |
| Phiên | `sessions.refresh_token_hash` | `refresh_tokens(session_id, token_hash, family_id, replaced_by, used_at, expires_at)`; `sessions.installation_id`, `last_seen_at`, `revoke_reason` |
| OTP | Không có | Redis `otp:{purpose}:{sha256(identifier)}` chứa HMAC của mã và số lần thử, TTL `auth.otp.ttl_seconds` = 300; sai quá `auth.otp.max_verify_attempts` = 5 thì xóa; xóa ngay khi dùng (AC-AUTH-02). DB `verification_events` để audit, không lưu mã. Tài khoản chưa xác minh bị dọn sau `auth.unverified_purge_hours` = 72 |
| Thông báo | dedupe_key, delivery_state | `user_devices`, `notification_preferences` (G.3), `user_notification_settings` (quiet hours, xem trước push), `notifications(type, category, aggregation_key, actor_count, target_type, target_id, read_at, expires_at)`, `notification_deliveries` (D.12) |
| Idempotency | Chỉ `wallet_ledger.idempotency_key` | `idempotency_keys` (G.3) |
| Staff, quyền | Không có | `staff_users`, `staff_role_assignments` (G.3), `role_permissions` seed bằng migration |
| Kiểm duyệt | reports/moderation_actions gộp | `reports`, `moderation_cases`, `moderation_actions`, `moderation_notices`, `appeals` (D.8–D.10) |
| Config, flag | Không có | `config_entries(key, value jsonb, version)`, `config_change_requests` có `CHECK (approved_by <> requested_by)` |
| Dự đoán | `predictions.version`; `prediction_scores.rule_version` | `prediction_rule_versions`, `prediction_revisions`, `fixtures.prediction_rule_version_id` (G.3) |
| Leaderboard | Không có | `leaderboard_snapshots(scope, period_key, rule_version_id, source_watermark, status)`, `leaderboard_entries(snapshot_id, rank, user_id, points, tiebreak jsonb)`; kỳ đã đóng là snapshot bất biến, chấm lại tạo snapshot mới |
| Kết quả, độ tươi dữ liệu | kickoff_at, status | `result_home`, `result_away`, `result_status` (`provisional`, `final`, `corrected`), `result_revision`, `provider_updated_at`, `last_synced_at`; `provider_raw_payloads` có retention (§8.2, AC-MATCH-04, AC-MATCH-05) |
| Consent | `user_consents.version` | `consent_documents(type, version, locale, content_hash, effective_at)`; `user_consents.document_id`, `evidence jsonb` (phiên bản app, màn hình, không IP thô) |
| Quota AI | `ai_messages.token_usage` | `ai_usage_counters(user_id, period_key, used_requests, used_tokens)`; giữ chỗ bằng `UPDATE ... SET used_requests = used_requests + 1 WHERE ... AND used_requests < $limit RETURNING` (AC-AI-03) |
| Nguồn tri thức | `knowledge_documents/chunks.rights_status` | `knowledge_sources(license_ref, rights_status, allowed_uses text[], attribution_text, valid_from, valid_to, reviewed_by)`; retrieval chỉ lấy nguồn `approved` còn hiệu lực (HM-AI-003); `embedding_model` trên chunk; phase theo Phụ lục H/I |
| Xóa, xuất dữ liệu | `users.deleted_at` | `deletion_requested_at`, `deletion_scheduled_for`, `pseudonymized_at`; `data_export_requests`; `erasure_log` (G.5) |

#### G.3 DDL trọng yếu

```sql
-- Hội thoại, thành viên, tin nhắn (F.2, D.6, D.7)
CREATE TABLE conversations (
  id uuid PRIMARY KEY,
  type text NOT NULL CHECK (type IN ('direct','group','match_room')),
  status text NOT NULL DEFAULT 'active'
    CHECK (status IN ('scheduled','active','locked','archived','removed')),
  direct_key text UNIQUE,                      -- 'min_user_id:max_user_id'
  fixture_id uuid REFERENCES fixtures(id),
  name text, description text, rules text,
  avatar_media_id uuid REFERENCES media_objects(id),
  member_count integer NOT NULL DEFAULT 0,
  last_seq bigint NOT NULL DEFAULT 0,
  slow_mode_seconds integer NOT NULL DEFAULT 0 CHECK (slow_mode_seconds >= 0),
  created_by uuid REFERENCES users(id),
  created_at timestamptz NOT NULL DEFAULT now(),
  last_message_at timestamptz,
  version integer NOT NULL DEFAULT 1,
  CHECK ((type = 'direct') = (direct_key IS NOT NULL)),
  CHECK ((type = 'match_room') = (fixture_id IS NOT NULL))
);
CREATE UNIQUE INDEX uq_room_fixture ON conversations (fixture_id) WHERE type = 'match_room'; -- §7.3

CREATE TABLE conversation_members (
  conversation_id uuid NOT NULL REFERENCES conversations(id),
  user_id uuid NOT NULL REFERENCES users(id),
  role text NOT NULL CHECK (role IN ('owner','admin','member')),
  state text NOT NULL
    CHECK (state IN ('invited','active','left','removed','declined','expired','revoked')),
  invited_by uuid REFERENCES users(id),
  joined_at timestamptz, left_at timestamptz,
  last_read_seq bigint NOT NULL DEFAULT 0,
  muted_until timestamptz, hidden_at timestamptz,
  PRIMARY KEY (conversation_id, user_id)
);
CREATE INDEX ix_member_user ON conversation_members (user_id) WHERE state = 'active';
CREATE UNIQUE INDEX uq_one_owner ON conversation_members (conversation_id)
  WHERE role = 'owner' AND state = 'active';

CREATE TABLE messages (
  id uuid PRIMARY KEY,
  conversation_id uuid NOT NULL REFERENCES conversations(id),
  seq bigint NOT NULL,
  sender_id uuid REFERENCES users(id),         -- NULL: tin hệ thống
  client_message_id uuid,
  type text NOT NULL CHECK (type IN ('text','system')),
  body text, system_payload jsonb,
  request_hash bytea,                          -- phát hiện cùng key khác nội dung
  status text NOT NULL DEFAULT 'visible'
    CHECK (status IN ('visible','removed_by_moderator')), -- deleted_by_sender chỉ thêm khi CR-012 được duyệt
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (conversation_id, seq),
  UNIQUE (sender_id, client_message_id),
  CHECK (type = 'system' OR (sender_id IS NOT NULL AND client_message_id IS NOT NULL AND body IS NOT NULL))
);
-- Gửi tin trong một transaction: SELECT ... FROM conversations WHERE id = $1 FOR UPDATE;
-- (sender_id, client_message_id) đã có → trả bản cũ (so request_hash, khác → 422);
-- chưa có → UPDATE conversations SET last_seq = last_seq + 1, last_message_at = now() RETURNING last_seq; INSERT.

-- Idempotency (F.4)
CREATE TABLE idempotency_keys (
  scope_key text NOT NULL,                     -- 'user:{uuid}' hoặc 'device:{installation_id}'
  route text NOT NULL,                         -- 'POST /api/v1/posts'
  key uuid NOT NULL,
  request_hash bytea NOT NULL,
  status text NOT NULL CHECK (status IN ('in_progress','completed')),
  response_status smallint, response_body jsonb,
  created_at timestamptz NOT NULL DEFAULT now(),
  expires_at timestamptz NOT NULL,
  PRIMARY KEY (scope_key, route, key)
);
CREATE INDEX ix_idem_expiry ON idempotency_keys (expires_at);

-- Dự đoán, chấm điểm, sổ điểm (D.11, AC-PRED-02, AC-PRED-03)
CREATE TABLE prediction_rule_versions (
  id uuid PRIMARY KEY,
  version integer NOT NULL UNIQUE,
  status text NOT NULL CHECK (status IN ('draft','approved','published','retired')),
  rules jsonb NOT NULL,      -- schema có version; giá trị điểm do PO quyết (DEC-002), chưa có thì scoring tắt (§25.1)
  approved_by uuid REFERENCES staff_users(id),
  published_at timestamptz,
  CHECK (status NOT IN ('approved','published') OR approved_by IS NOT NULL),
  CHECK (status <> 'published' OR published_at IS NOT NULL)
);
CREATE TABLE predictions (
  id uuid PRIMARY KEY,
  user_id uuid NOT NULL REFERENCES users(id),
  fixture_id uuid NOT NULL REFERENCES fixtures(id),
  rule_version_id uuid NOT NULL REFERENCES prediction_rule_versions(id),
  home_score smallint NOT NULL CHECK (home_score >= 0),
  away_score smallint NOT NULL CHECK (away_score >= 0),
  status text NOT NULL CHECK (status IN ('active','locked','scored','void')),
  version integer NOT NULL DEFAULT 1,
  score_revision integer NOT NULL DEFAULT 0,
  submitted_at timestamptz NOT NULL, updated_at timestamptz NOT NULL,
  locked_at timestamptz, scored_at timestamptz, voided_at timestamptz, void_reason text
);
CREATE UNIQUE INDEX uq_prediction_open ON predictions (user_id, fixture_id) WHERE status <> 'void';
CREATE TABLE prediction_revisions (
  prediction_id uuid NOT NULL REFERENCES predictions(id),
  version integer NOT NULL,
  home_score smallint NOT NULL, away_score smallint NOT NULL,
  submitted_at timestamptz NOT NULL,
  PRIMARY KEY (prediction_id, version)
);
CREATE TABLE prediction_scores (
  id uuid PRIMARY KEY,
  prediction_id uuid NOT NULL REFERENCES predictions(id),
  rule_version_id uuid NOT NULL REFERENCES prediction_rule_versions(id),
  result_revision integer NOT NULL,
  points integer NOT NULL, breakdown jsonb NOT NULL,
  scored_at timestamptz NOT NULL,
  superseded_by uuid REFERENCES prediction_scores(id),
  UNIQUE (prediction_id, rule_version_id, result_revision)
);
CREATE TABLE score_ledger (
  id uuid PRIMARY KEY,
  user_id uuid NOT NULL REFERENCES users(id),
  delta integer NOT NULL,
  reason text NOT NULL CHECK (reason IN ('prediction_score','prediction_reversal')),
  reference_type text NOT NULL, reference_id uuid NOT NULL,
  idempotency_key text NOT NULL UNIQUE,        -- 'score:{score_id}', 'reverse:{score_id}'
  season_key text NOT NULL, fixture_id uuid REFERENCES fixtures(id),
  created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ix_ledger_user ON score_ledger (user_id, created_at);
CREATE FUNCTION forbid_mutation() RETURNS trigger LANGUAGE plpgsql AS
$$ BEGIN RAISE EXCEPTION 'append-only: %', TG_TABLE_NAME; END $$;
CREATE TRIGGER score_ledger_append_only BEFORE UPDATE OR DELETE ON score_ledger
  FOR EACH ROW EXECUTE FUNCTION forbid_mutation();

-- Kiểm duyệt (D.9, D.10)
CREATE TABLE moderation_actions (
  id uuid PRIMARY KEY,
  case_id uuid REFERENCES moderation_cases(id),
  action_type text NOT NULL CHECK (action_type IN
    ('hide_content','remove_content','warn','restrict','suspend','room_mute','lock_group')),
  target_type text NOT NULL CHECK (target_type IN ('post','comment','message','user','conversation')),
  target_id uuid NOT NULL,                     -- đa hình có chủ đích (HM-DATA-209)
  target_user_id uuid NOT NULL REFERENCES users(id),
  scope jsonb,                                 -- phạm vi restrict theo phụ lục moderation
  status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','expired','revoked')),
  previous_target_status text,
  starts_at timestamptz NOT NULL DEFAULT now(),
  expires_at timestamptz,
  reason_code text NOT NULL, reason_note text,
  actor_staff_id uuid REFERENCES staff_users(id),
  rule_id text,                                -- rule khẩn cấp đã duyệt (§6.3)
  replaces_action_id uuid REFERENCES moderation_actions(id),
  revoked_at timestamptz, revoked_by uuid REFERENCES staff_users(id), revoke_reason text,
  created_at timestamptz NOT NULL DEFAULT now(),
  CHECK (actor_staff_id IS NOT NULL OR rule_id IS NOT NULL),
  CHECK (expires_at IS NULL OR expires_at > starts_at)
);
CREATE INDEX ix_action_active ON moderation_actions (target_type, target_id) WHERE status = 'active';
CREATE INDEX ix_action_expiry ON moderation_actions (expires_at)
  WHERE status = 'active' AND expires_at IS NOT NULL;
CREATE TABLE appeals (
  id uuid PRIMARY KEY,
  action_id uuid NOT NULL UNIQUE REFERENCES moderation_actions(id),
  appellant_id uuid NOT NULL REFERENCES users(id),
  statement text NOT NULL,
  status text NOT NULL
    CHECK (status IN ('submitted','in_review','upheld','overturned','modified','withdrawn')),
  decided_by uuid REFERENCES staff_users(id), decision_reason_code text,
  submitted_at timestamptz NOT NULL DEFAULT now(), decided_at timestamptz
);

-- Outbox, audit (G.6, G.7)
CREATE TABLE outbox_events (
  id uuid PRIMARY KEY,                         -- UUIDv7 = thứ tự relay
  event_type text NOT NULL, event_version smallint NOT NULL DEFAULT 1,
  aggregate_type text NOT NULL, aggregate_id uuid NOT NULL,
  payload jsonb NOT NULL,                      -- chỉ ID, enum; không nội dung, không PII
  dedupe_key text NOT NULL UNIQUE,
  status text NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','published','dead')),
  attempts integer NOT NULL DEFAULT 0, last_error text,
  available_at timestamptz NOT NULL DEFAULT now(),
  created_at timestamptz NOT NULL DEFAULT now(), published_at timestamptz
);
CREATE INDEX ix_outbox_pending ON outbox_events (available_at, id) WHERE status = 'pending';
CREATE TABLE consumer_inbox (
  consumer text NOT NULL, event_id uuid NOT NULL,
  processed_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (consumer, event_id)
);
CREATE TABLE audit_logs (
  id uuid PRIMARY KEY,
  occurred_at timestamptz NOT NULL DEFAULT now(),
  actor_type text NOT NULL CHECK (actor_type IN ('user','staff','system')),
  actor_id uuid, actor_roles text[],
  action text NOT NULL,                        -- danh mục G.7
  target_type text, target_id uuid,
  result text NOT NULL CHECK (result IN ('success','denied','failed')),
  reason_code text, reason_note text,
  changes jsonb,                               -- diff trường; không PII thô, không secret
  request_id uuid, session_id uuid,
  row_hash bytea NOT NULL                      -- sha256 nội dung hàng
);
CREATE INDEX ix_audit_target ON audit_logs (target_type, target_id, occurred_at);
CREATE INDEX ix_audit_actor ON audit_logs (actor_id, occurred_at);
-- REVOKE UPDATE, DELETE, TRUNCATE ON audit_logs; job niêm phong theo giờ ghi gốc băm vào audit_seals
-- và object storage hỗ trợ WORM/Object Lock (§20 "audit log bất biến").

-- Thiết bị, tùy chọn thông báo (Phụ lục N (catalog thông báo))
CREATE TABLE user_devices (
  installation_id uuid PRIMARY KEY,            -- app sinh khi cài
  user_id uuid REFERENCES users(id),           -- NULL sau logout
  session_id uuid REFERENCES sessions(id),
  platform text NOT NULL CHECK (platform IN ('ios','android','web')),
  push_provider text CHECK (push_provider IN ('apns','fcm')),
  push_token text UNIQUE,
  push_enabled_os boolean NOT NULL DEFAULT false,
  app_version text NOT NULL, locale text, timezone text,   -- IANA, dùng cho quiet hours
  last_seen_at timestamptz NOT NULL, token_updated_at timestamptz,
  disabled_at timestamptz, disabled_reason text
);
CREATE TABLE notification_preferences (
  user_id uuid NOT NULL REFERENCES users(id),
  category text NOT NULL CHECK (category IN ('social','chat','match','prediction','ai','safety')),
  channel text NOT NULL CHECK (channel IN ('push','in_app')),
  enabled boolean NOT NULL,
  PRIMARY KEY (user_id, category, channel)
);                                             -- 'security' không có hàng: luôn bật

-- Người dùng, staff (G.5, §0.2 #7)
ALTER TABLE users
  ADD COLUMN birth_date date,
  ADD COLUMN age_band text NOT NULL DEFAULT 'unknown'
    CHECK (age_band IN ('unknown','16_17','18_plus')),     -- tập band theo chính sách tuổi Phụ lục C/J/K
  ADD COLUMN age_band_source text CHECK (age_band_source IN ('self_declared','assured')),
  ADD COLUMN deletion_requested_at timestamptz,
  ADD COLUMN deletion_scheduled_for timestamptz,
  ADD COLUMN pseudonymized_at timestamptz;
CREATE UNIQUE INDEX uq_users_email ON users (email_normalized) WHERE email_normalized IS NOT NULL;
CREATE UNIQUE INDEX uq_users_phone ON users (phone_e164) WHERE phone_e164 IS NOT NULL;

CREATE TABLE staff_users (
  id uuid PRIMARY KEY,
  email_normalized text NOT NULL UNIQUE,
  status text NOT NULL CHECK (status IN ('active','disabled')),
  mfa_enrolled_at timestamptz,
  created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE staff_role_assignments (
  staff_id uuid NOT NULL REFERENCES staff_users(id),
  role_code text NOT NULL CHECK (role_code IN
    ('super_admin','content_moderator','community_manager','support','finance_operator','analyst')),
  scope jsonb,                                 -- nhóm được phân công cho community_manager
  granted_by uuid NOT NULL REFERENCES staff_users(id),
  approved_by uuid REFERENCES staff_users(id),
  granted_at timestamptz NOT NULL DEFAULT now(), revoked_at timestamptz,
  CHECK (granted_by <> staff_id),
  CHECK (approved_by IS NULL OR approved_by NOT IN (staff_id, granted_by)),
  CHECK (role_code <> 'super_admin' OR approved_by IS NOT NULL)
);
CREATE UNIQUE INDEX uq_staff_role ON staff_role_assignments (staff_id, role_code)
  WHERE revoked_at IS NULL;
```

- HM-ADM-201: staff là danh tính tách khỏi tài khoản người dùng (§16.1 "không dùng tài khoản thường ngày"): đăng nhập portal riêng, MFA bắt buộc; super admin đầu tiên tạo bằng thủ tục break-glass có audit; `role_permissions` seed bằng migration và chỉ đổi qua CR; không API nào cho người dùng tự đổi role (§0.2 #7).

#### G.4 Phê bình baseline §17

| Điểm §17 | Vấn đề | Đề xuất |
|---|---|---|
| `reactions` đa hình | Không FK: reaction mồ côi khi xóa nội dung, không ràng buộc target tồn tại | MVP chỉ hai target: `post_reactions(post_id, user_id)` và `comment_reactions(comment_id, user_id)`, PK kép, `reaction_type CHECK IN ('like')` (§6.2), upsert `ON CONFLICT`; API `/targets/{type}/{id}/reaction` giữ nguyên |
| `follows_blocks` gộp | Follow một chiều, có counter và thông báo; block hai chiều, phải lọc trên mọi đường đọc; unique theo `relation_type` cho phép follow và block cùng tồn tại | Tách `follows(follower_id, followee_id)` và `user_blocks(blocker_id, blocked_id)`, `CHECK` hai cột khác nhau, index cột thứ hai; tạo block xóa follow hai chiều cùng transaction; kiểm chặn hai chiều trong một truy vấn `EXISTS` |
| Unique active prediction (§17.1) | Unique toàn phần cản mở lại sau void | Partial unique `WHERE status <> 'void'`, đáp ứng AC-PRED-02 |
| `score_ledger`, `prediction_scores` | Không khóa idempotency, không unique: chạy lại job có thể cộng hai lần (AC-PRED-03) | `UNIQUE(idempotency_key)`, `UNIQUE(prediction_id, rule_version_id, result_revision)`, chấm lại bằng bút toán đảo; `wallet_ledger` thêm `UNIQUE(idempotency_key)` và `UNIQUE(provider_ref) WHERE provider_ref IS NOT NULL` |
| Index chat `conversation_id+created_at+id` | Không cho thứ tự đồng bộ chắc chắn (F.2) | `UNIQUE(conversation_id, seq)` |
| `deleted_at` + unique email/phone | Soft delete giữ PII và chặn đăng ký lại | Partial unique `WHERE ... IS NOT NULL`; pseudonymize đặt NULL (G.5) |
| `privacy_json` | Không kiểm soát khóa, khó lọc search | `field_visibility` validate theo schema có version; trường dùng để lọc thành cột |
| `ai_messages.content_ref` | Không rõ nội dung lưu ở đâu, khó xóa (HM-AI-007) | Cột `content text`, xóa cứng khi user xóa lịch sử hoặc hết retention; `citations_json` chỉ chứa `chunk_id`, `source_id` |
| `chunks.embedding vector` | Số chiều phụ thuộc model | Thêm `embedding_model`; đổi model thì re-embed sang cột/index mới (expand-contract) |
| `teams` | Logo, crest là IP (§0.2 #8) | `logo_asset_id` mặc định NULL, chỉ gán khi DEC-011 xác nhận quyền |

"Bạn bè" ở §9.2 chưa có định nghĩa trong đồ thị follow: đề xuất `friends` = hai người theo dõi lẫn nhau; bật scope hay không vẫn theo §9.2.

#### G.5 Xóa tài khoản: soft delete và pseudonymize [ĐÃ CHỐT theo 02, DEC-012]

Không xóa cứng hàng `users` (giữ FK cho ledger, audit, case). Tại T0 = thời điểm yêu cầu + `account.deletion.grace_days` = 14, job xóa hoặc ghi đè PII, đặt `status = deleted`, `pseudonymized_at`; mọi nơi hiển thị "Người dùng đã xóa". Bảng theo phương án khuyến nghị A; thời hạn và ngoại lệ lưu giữ cần luật sư xác nhận.

| Dữ liệu | Trong ân hạn | Tại T0 | Giữ lại |
|---|---|---|---|
| email, phone, password_hash, birth_date, social id | Giữ để đăng nhập hủy yêu cầu | Đặt NULL, giải phóng unique | — |
| Hồ sơ, avatar, bio, sở thích | Ẩn | Xóa; media → `deleted`, purge CDN | — |
| Bài, bình luận | Hiển thị | Xóa nội dung; tombstone nếu còn reply (HM-COMM-203) | Bản thuộc case mở vào kho bằng chứng hạn chế tới khi đóng case |
| Tin nhắn | Hiển thị | Tombstone "Tin nhắn không còn khả dụng" | Như trên |
| Reaction, follow, block, membership | Giữ | Xóa; nhóm chuyển owner theo HM-CHAT-105 | — |
| Prediction, score_ledger | Rút khỏi leaderboard | Gỡ khỏi snapshot hiển thị | Dòng ledger giữ với user đã pseudonymize (AC-PRED-03) |
| AI conversations | Giữ | Xóa cứng | — |
| Report đã gửi, case, action, appeal | Giữ | Pseudonymize người dùng | Toàn vẹn kiểm duyệt |
| Audit log | Giữ | Không sửa (không chứa PII thô theo thiết kế) | Theo DEC-012 |
| Session, device, push token | Thu hồi trừ phiên hiện tại; chỉ thông báo Security | Xóa | — |
| Consent, thanh toán (V1) | Giữ | Giữ bằng chứng tối thiểu; pseudonymize hồ sơ | Theo nghĩa vụ pháp lý, kế toán: cần luật sư xác nhận |
| Analytics | Dừng gửi event | Xóa ánh xạ user với analytics id | Số liệu aggregate |

- HM-PRIV-201: mỗi lần xóa ghi `erasure_log(user_id, erased_at)`; sau khi restore backup phải chạy lại erasure cho mọi bản ghi có `erased_at` sau thời điểm backup trước khi mở traffic; backup hết hạn theo retention của OPS và DEC-012 (§20 "backup cũng có retention").

#### G.6 Outbox

Event ghi cùng transaction nghiệp vụ (HM-DATA-203); relay đọc `FOR UPDATE SKIP LOCKED` theo `id`, giao at-least-once; consumer idempotent qua `consumer_inbox`; retry backoff, quá `outbox.max_attempts` = 10 → `dead` và cảnh báo (§16.2 failed jobs); dòng `published` xóa sau `outbox.retention_days` = 7. Payload chỉ chứa ID và enum, consumer đọc lại dữ liệu hiện hành. Đẩy WebSocket live publish trực tiếp sau commit, không qua outbox (F.8).

| Event | Producer | Consumers | Payload | dedupe_key |
|---|---|---|---|---|
| user.registered | AUTH | ANL | user_id | `user.registered:{user_id}` |
| user.status_changed | MODR, AUTH | RT, SRCH, NOTI | user_id, from, to, action_id | `user.status:{user_id}:{action_id}:{to}` |
| user.deletion_requested, user.deletion_cancelled, user.erased | PRIV | SRCH, NOTI, dọn media, ANL, cache | user_id, request_id | `user.del:{request_id}:{event}` |
| session.revoked | AUTH | RT, NOTI (vô hiệu token thiết bị) | session_id, user_id, reason | `session.revoked:{session_id}` |
| post.published, post.updated | COMM | SRCH, NOTI (mention mới), feed cache | post_id, version | `post:{post_id}:{version}` |
| content.status_changed | COMM, MODR | SRCH, feed cache, purge CDN, NOTI | content_type, content_id, from, to | `content:{type}:{id}:{to}:{version}` |
| comment.created | COMM | NOTI, ANL | comment_id, post_id, parent_id | `comment.created:{comment_id}` |
| reaction.created, follow.created | COMM | NOTI (gom) | target hoặc followee, actor_id | `{event}:{target_id}:{actor_id}:{yyyymmdd}` |
| block.changed | COMM | RT (thu hồi subscription), cache, NOTI | blocker_id, blocked_id, state | `block:{blocker_id}:{blocked_id}:{state}:{at}` |
| message.created | CHAT | NOTI (push), ANL | message_id, conversation_id, seq | `message:{message_id}` |
| message.removed | MODR | RT (`message.deleted`) | message_id, conversation_id, seq, action_id | `message.removed:{message_id}:{action_id}` |
| conversation.member_changed | CHAT | RT, NOTI (lời mời) | conversation_id, user_id, to_state | `conv.member:{conversation_id}:{user_id}:{to_state}:{at}` |
| media.uploaded, media.scanned | MEDIA, worker | Scan worker; RT, COMM | media_id, status, attempt | `media:{media_id}:{status}:{attempt}` |
| report.created | MODR | Xếp hàng case, ANL | report_id, case_id | `report:{report_id}` |
| moderation.action_applied, moderation.action_ended | MODR | RT, NOTI, SRCH | action_id, type, target, status | `modr.action:{action_id}:{status}` |
| appeal.submitted, appeal.decided | MODR | Hàng đợi, NOTI | appeal_id, status | `appeal:{appeal_id}:{status}` |
| fixture.updated | MATCH ingest | PRED (khóa, void), ROOM, RT, cache | fixture_id, status, kickoff_at | `fixture:{fixture_id}:{provider_updated_at}` |
| fixture.event_ingested | MATCH ingest | RT (`room.event`), NOTI (match) | fixture_id, source_event_id, event_type | `fixture.event:{provider}:{source_event_id}` |
| fixture.result_final, fixture.result_corrected | MATCH | PRED scoring | fixture_id, result_revision | `fixture.result:{fixture_id}:{result_revision}` |
| prediction.scored, prediction.voided | PRED | NOTI, leaderboard, ANL | fixture_id, rule_version_id, result_revision | `pred:{fixture_id}:{rule_version_id}:{result_revision}:{event}` |
| ai.answer_reported | AI | Hàng đợi chất lượng AI, MODR | ai_message_id, feedback_id | `ai.report:{feedback_id}` |
| consent.changed | PRIV | ANL, NOTI, RDM (V2) | user_id, type, version, granted | `consent:{user_id}:{type}:{version}:{granted}` |
| config.changed | ADM | Mọi node (xóa cache), RT | key, version | `config:{key}:{version}` |
| data_export.ready | PRIV | NOTI | export_id | `export:{export_id}` |

#### G.7 Audit log

Phạm vi (làm rõ §0.2 #10): audit ghi hành động đặc quyền, bảo mật, đổi quyền truy cập, tiền/điểm và chuyển trạng thái có tác dụng phụ; thao tác UGC thường (đăng bài, nhắn tin) truy vết qua chính bản ghi, `content_revisions` và log, không nhân đôi vào audit để tránh PII và khuếch đại ghi. Cột ở G.3; `request_id` là correlation ID của PROMPT 13.

| Nhóm | Action MVP |
|---|---|
| auth | `auth.registered`, `auth.verified`, `auth.otp_locked`, `auth.login_new_device`, `auth.password_changed`, `auth.password_reset`, `auth.session_revoked`, `auth.refresh_reuse_detected`, `auth.social_linked` |
| account, privacy | `account.deletion_requested`, `account.deletion_cancelled`, `account.erased`, `account.export_requested`, `account.export_downloaded`, `consent.granted`, `consent.withdrawn`, `account.age_band_changed`, `profile.visibility_changed` |
| graph, chat | `block.created`, `block.removed`, `conv.member_removed`, `conv.role_changed`, `conv.ownership_transferred` |
| prediction | `pred.submitted`, `pred.updated` (§9.2 "lưu version/audit"), `pred.rule_published`, `pred.fixture_voided`, `pred.rescore_executed` |
| moderation | `modr.case_assigned`, `modr.case_escalated`, `modr.case_resolved`, `modr.action_created`, `modr.action_revoked`, `modr.action_expired`, `modr.appeal_submitted`, `modr.appeal_decided`, `modr.sensitive_content_viewed`, `modr.evidence_exported` |
| staff, config | `staff.login`, `staff.mfa_reset`, `staff.role_granted`, `staff.role_revoked`, `staff.user_pii_viewed`, `staff.session_revoked`, `staff.break_glass_used`, `config.change_requested`, `config.change_approved`, `config.change_applied` |
| ops, V1 | `ops.job_retried`, `ops.dlq_replayed`, `ops.migration_applied`; `ledger.adjustment_requested`, `ledger.adjustment_approved`, `payment.webhook_rejected`, `payment.refund_processed` |

#### G.8 Cache

| Dữ liệu | Khóa Redis | TTL | Invalidation | Ghi chú |
|---|---|---|---|---|
| Session còn hiệu lực (HM-AUTH-203) | `sess:{sid}` | Bằng TTL access token | Xóa khi revoke, Pub/Sub tới mọi node | Miss thì đọc DB |
| Quyền staff | `perm:{staff_id}` | `cache.staff_permissions.ttl_seconds` = 60 | Xóa khi đổi role | — |
| Quan hệ chặn | `blocks:{user_id}` (tập hai chiều) | `cache.blocks.ttl_seconds` = 600 | Xóa khóa của cả hai user sau commit block/unblock | Lọc feed, search, notification |
| Hồ sơ công khai | `user:pub:{id}:v{version}` | `cache.profile.ttl_seconds` = 600 | Version mới đổi khóa | Đã áp `field_visibility`; không cache bản riêng tư |
| Feed "Mới nhất" | `feed:latest:ids` | `cache.feed.latest_ttl_seconds` = 10 | `post.published`, `content.status_changed` | Chỉ cache ID; lọc chặn, visibility theo người xem sau khi đọc |
| Snapshot feed xếp hạng | `feed:hot:{snapshot_id}` | `feed.hot.snapshot_ttl_minutes` = 10 | Hết hạn | F.2 |
| Fixture | `fixture:{id}`, `fixtures:{filter_hash}` | Live `cache.fixture.live_ttl_seconds` = 10; còn lại `cache.fixture.idle_ttl_seconds` = 600 | `fixture.updated` | Kèm `data_updated_at` để hiện stale (AC-MATCH-04) |
| Leaderboard | `lb:{scope}:{period}` (sorted set) | Không TTL | Dựng lại khi `prediction.scored`, `prediction.voided` | Kỳ đã đóng đọc snapshot DB |
| Remote config, flag | `config:v{version}` | `cache.config.ttl_seconds` = 60 | `config.changed` | — |
| Presence (khi DEC-009 bật), số người trong phòng | `presence:{user_id}`, `room:{id}:count` | `presence.ttl_seconds` = 60 | Hết hạn | Không phải bằng chứng online (§7.4) |

- HM-DATA-213 không bao giờ cache: eligibility, age cohort và danh sách ứng viên Red Devils Match (§25.2, tính mới mỗi request); response cá nhân trong CDN hay shared cache (`Cache-Control: private, no-store`; CDN chỉ phục vụ media `ready` công khai); token, OTP dạng rõ, nội dung tin nhắn ngoài transit Pub/Sub, số dư và trạng thái thanh toán. Rate limit và OTP trong Redis là dữ liệu chính có TTL: mất Redis thì OTP phải gửi lại, rate limit tạm dùng giới hạn cục bộ theo node.

#### G.9 Migration expand-contract (HM-DATA-214)

1. Mọi migration tương thích với phiên bản code đang chạy (rolling deploy): expand (bảng hoặc cột nullable mới, ghi kép) → backfill theo lô `migration.backfill.batch_size` = 5000 dòng → chuyển đọc → contract (bỏ cột cũ) ở release sau.
2. Đặt `lock_timeout` = `migration.lock_timeout_seconds` = 5 giây; `CREATE INDEX CONCURRENTLY`; ràng buộc mới `NOT VALID` rồi `VALIDATE CONSTRAINT`; không thêm cột `NOT NULL` không default trên bảng lớn trong một bước.
3. Migration có up/down (PROMPT 04); bước phá hủy chỉ chạy sau backup và đánh dấu forward-fix; đầu file ghi HM ID (Phụ lục A A.1).
