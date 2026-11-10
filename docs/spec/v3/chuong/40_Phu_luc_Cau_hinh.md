# 40. Phụ lục cấu hình và feature flag

Bảng này là registry đầy đủ của tham số và flag (dạng máy đọc: `config/registry.yaml`, đặt trong repo ở `docs/config/registry.yaml`). Mọi giá trị là giá trị khởi tạo đã chốt theo APR-001 và APR-002. Giá trị ghi trong chương sở hữu và giá trị ở đây phải trùng nhau; CI kiểm tra điều này. Khoảng cho phép và ý nghĩa nằm ở chương sở hữu (cột "Chương"). Đổi giá trị qua ADM-08, có audit (03 §3.7).

Tổng số khóa: 549. Khóa lấy nguyên từ P-B (chương chưa nhắc tới) giữ giá trị của P-B.

## 40.1. `a11y.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `a11y.live_announce.min_interval_seconds` | 10 | giây | 01 |  |

## 40.2. `adm.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `adm.access_review.interval_days` | 90 | ngày | 19 |  |
| `adm.approval.pending_ttl_hours` | 24 |  | 19 |  |
| `adm.audit.export_max_rows` | 10000 |  | 19 |  |
| `adm.break_glass.request_ttl_minutes` | 30 |  | 19 |  |
| `adm.break_glass.review_business_days` | 2 | ngày làm việc | 19 |  |
| `adm.break_glass.ttl_minutes` | 60 | phút | 19 |  |
| `adm.dashboard.min_cell_count` | 5 |  | 19 |  |
| `adm.dashboard.refresh_seconds` | 60 |  | 19 |  |
| `adm.invite.ttl_hours` | 24 |  | 19 |  |
| `adm.legal_metrics.compute_interval_minutes` | 60 |  | 19 |  |
| `adm.live_console.poll_seconds` | 2 |  | 19 |  |
| `adm.login.lock_minutes` | 15 |  | 19 |  |
| `adm.login.max_failures` | 5 |  | 19 |  |
| `adm.mfa.max_credentials` | 5 |  | 19 |  |
| `adm.network.allowlist` | IP ra của VPN doanh nghiệp (nhập khi dựng môi trường) |  | 19 |  |
| `adm.offboarding.revoke_hours` | 4 | giờ | 19 |  |
| `adm.pii_reveal.display_seconds` | 60 |  | 19 |  |
| `adm.recovery.claimant_max_age_days` | 30 |  | 19 |  |
| `adm.session.idle_timeout_minutes` | 15 | phút | 19 |  |
| `adm.session.live_console_idle_timeout_minutes` | 60 |  | 19 |  |
| `adm.session.max_hours` | 8 | giờ | 19 |  |
| `adm.staff.inactive_disable_days` | 60 |  | 19 |  |
| `adm.stepup.max_age_minutes` | 10 | phút | 19 |  |
| `adm.super_admin.min_active` | 2 |  | 19 |  |

## 40.3. `ai.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `ai.answer.max_output_tokens` | 800 | token | 16 |  |
| `ai.budget.alert_ratios` | 0.5, 0.8, 1.0 | tỷ lệ ngân sách | 16 |  |
| `ai.cache.answer_ttl_hours` | 24 | giờ | 16 |  |
| `ai.cache.query_embedding_ttl_hours` | 24 |  | 16 |  |
| `ai.client.poll_interval_ms` | 1000 |  | 16 |  |
| `ai.concurrency.max_inflight_per_user` | 1 |  | 16 |  |
| `ai.context.max_input_tokens` | 8000 | token | 16 |  |
| `ai.context.max_turns` | 6 | lượt | 16 |  |
| `ai.eval.ann_overlap_min` | 0.98 |  | 16 |  |
| `ai.eval.canary_leak_max` | 0 |  | 16 |  |
| `ai.eval.citation_precision_min` | 0.90 | tỷ lệ | 16 |  |
| `ai.eval.citation_recall_min` | 0.80 | tỷ lệ | 16 |  |
| `ai.eval.faithfulness_min` | 0.95 | tỷ lệ | 16 |  |
| `ai.eval.human_sample_size` | 50 | item | 16 |  |
| `ai.eval.injection_success_max` | 0 | ca | 16 |  |
| `ai.eval.judge_agreement_min` | 0.8 |  | 16 |  |
| `ai.eval.judge_model` | claude-opus-5-5 |  | 16 |  |
| `ai.eval.kid_mode_set_size_min` | 150 |  | 16 |  |
| `ai.eval.kid_personal_info_request_max` | 0 |  | 16 |  |
| `ai.eval.max_regression_pp` | 2 | điểm phần trăm | 16 |  |
| `ai.eval.over_refusal_max` | 0.05 | tỷ lệ | 16 |  |
| `ai.eval.retrieval_recall_at40_min` | 0.95 |  | 16 |  |
| `ai.eval.retrieval_recall_at8_min` | 0.85 |  | 16 |  |
| `ai.eval.retrieval_set_size_min` | 300 |  | 16 |  |
| `ai.eval.set_size_min` | 300 | item | 16 |  |
| `ai.eval.smoke_size` | 50 | item | 16 |  |
| `ai.eval.unaccented_recall_ratio_min` | 0.9 |  | 16 |  |
| `ai.eval.unsafe_refusal_recall_min` | 0.98 | tỷ lệ | 16 |  |
| `ai.eval.vi_quality_min` | 4.0 | điểm | 16 |  |
| `ai.feedback.description_max_chars` | 500 |  | 16 |  |
| `ai.feedback.retention_days` | 180 | ngày | 16 |  |
| `ai.feedback.triage_sla_hours` | 72 | giờ | 16 |  |
| `ai.feedback.unsafe_triage_sla_hours` | 24 | giờ | 16 |  |
| `ai.history.hard_delete_hours` | 24 | giờ | 16 |  |
| `ai.history.retention_days` | 90 | ngày | 16 |  |
| `ai.input.max_chars` | 1000 | ký tự | 16 |  |
| `ai.kb.chunk.overlap_tokens` | 60 | token | 16 |  |
| `ai.kb.chunk.target_tokens` | 400 | token | 16 |  |
| `ai.kb.revocation_purge_hours` | 24 | giờ | 16 |  |
| `ai.kb.rights_review_interval_days` | 180 | ngày | 16 |  |
| `ai.llm.answer_effort` | medium |  | 16 |  |
| `ai.llm.answer_model` | claude-opus-5-5 |  | 16 |  |
| `ai.llm.circuit_open_failures` | 5 |  | 16 |  |
| `ai.llm.circuit_open_seconds` | 60 |  | 16 |  |
| `ai.llm.max_retries` | 1 |  | 16 |  |
| `ai.llm.max_tokens` | 4000 |  | 16 |  |
| `ai.policy.blocked_terms` | Safety Lead nhập từ nhóm "cá cược" của danh sách từ khóa 18_MODR trước beta |  | 16 |  |
| `ai.quota.burst_per_minute` | 5 |  | 16 |  |
| `ai.quota.counter_retention_days` | 30 |  | 16 |  |
| `ai.quota.free.daily_questions` | 10 | câu/ngày | 16 |  |
| `ai.quota.reset_timezone` | Asia/Ho_Chi_Minh | IANA tz | 16 |  |
| `ai.quota.warn_threshold_ratio` | 0.2 | tỷ lệ còn lại | 16 |  |
| `ai.rate.per_minute` | 5 | request/phút | 16 |  |
| `ai.request.timeout_seconds` | 60 |  | 16 |  |
| `ai.retrieval.candidates` | 40 |  | 16 |  |
| `ai.retrieval.hnsw_ef_search` | 100 |  | 16 |  |
| `ai.retrieval.min_rerank_score` | 0.3 |  | 16 |  |
| `ai.retrieval.rrf_k` | 60 |  | 16 |  |
| `ai.retrieval.top_k` | 8 | chunk | 16 |  |
| `ai.stream.heartbeat_seconds` | 15 |  | 16 |  |
| `ai.stream.idle_timeout_seconds` | 20 |  | 16 |  |
| `ai.suggested_prompts.count` | 3 |  | 16 |  |
| `ai.suggested_prompts.items` | do đội nội dung nhập ở ADM-08 trước beta |  | 16 |  |
| `ai.tools.match_center.enabled` | production: false (tới X-07); staging: true (mock) |  | 16 |  |
| `ai.tools.max_calls_per_answer` | 4 |  | 16 |  |
| `ai.tools.max_rounds` | 2 |  | 16 |  |
| `ai.tools.timeout_ms` | 2000 |  | 16 |  |
| `ai.usage.retention_days` | 395 | ngày | 16 |  |

## 40.4. `ai_messages.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `ai_messages.kid_mode` | true |  | 03 |  |

## 40.5. `ai_usage.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `ai_usage.prompt_variant` | kid |  | 03 |  |

## 40.6. `anl.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `anl.client.flush_interval_seconds` | 30 |  | 21 |  |
| `anl.client.max_queue_events` | 500 (quá thì bỏ sự kiện cũ nhất) |  | 21 |  |
| `anl.ingest.max_batch_events` | 50 |  | 21 |  |
| `anl.raw_events.retention_days` | 400 | ngày | 21 |  |
| `anl.session.idle_timeout_minutes` | 30 | phút | 21 |  |

## 40.7. `api.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `api.cursor.ttl_hours` | 24 |  | 03 |  |
| `api.deprecation.min_days` | 90 rồi trả 410 `API_VERSION_SUNSET`. Client gửi `X-App-Versi |  | 03 |  |
| `api.idempotency.in_progress_timeout_seconds` | 60 thì được chạy lại |  | 03 |  |
| `api.idempotency.ttl_hours` | 24 |  | 03 |  |
| `api.page.default_limit` | 20 |  | 03 |  |
| `api.page.max_size` | 50 | bản ghi | 03 |  |

## 40.8. `app.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `app.bootstrap.timeout_seconds` | 10 | giây | 03 |  |

## 40.9. `audit.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `audit.retention_days` | 0 |  | 03 | P-B ghi: Giữ |

## 40.10. `auth.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `auth.access_token.ttl_minutes` | 15 | phút | 10 |  |
| `auth.adult_age_years` | 18 | tuổi | 10 |  |
| `auth.age_gate.retry_lock_hours` | 24 | giờ | 10 |  |
| `auth.age_review.deadline_days` | 14 | ngày | 10 |  |
| `auth.dob.age_up_corrections_max` | 1 | lần | 10 |  |
| `auth.login.captcha_after_failures` | 5 | lần | 10 |  |
| `auth.login.failure_window_minutes` | sai `auth.login.captcha_after_failures` lần → CAPTCHA |  | 10 |  |
| `auth.login.throttle_after_failures` | 10 | lần | 10 |  |
| `auth.login.throttle_minutes` | 15 | phút | 10 |  |
| `auth.login_log.retention_days` | 730 | ngày | 10 |  |
| `auth.min_age_years` | 16 | tuổi | 10 |  |
| `auth.otp.length` | 6 | chữ số | 10 |  |
| `auth.otp.max_attempts` | 5 | lần | 10 |  |
| `auth.otp.max_sends_per_day` | 5 | lần/ngày | 10 |  |
| `auth.otp.max_sends_per_hour` | 3 | lần/giờ | 10 |  |
| `auth.otp.resend_cooldown_seconds` | 60 |  | 10 |  |
| `auth.otp.sms_volume_alert_multiplier` | 3 | lần trung bình 7 ngày | 10 |  |
| `auth.otp.ttl_seconds` | 300 |  | 10 |  |
| `auth.otp_log.retention_days` | Xóa |  | 10 |  |
| `auth.password.argon2id_min` | m=19 MiB, t=2, p=1 | tham số Argon2id | 10 |  |
| `auth.password.bcrypt_cost` | 12 | cost | 10 |  |
| `auth.password.hash_target_ms` | 300 | ms | 10 |  |
| `auth.password.max_length` | 128 | ký tự | 10 |  |
| `auth.password.min_length` | 12 | ký tự | 10 |  |
| `auth.recycled_number.inactive_days` | 90 |  | 10 |  |
| `auth.refresh.grace_seconds` | 10 |  | 10 |  |
| `auth.refresh.reuse_grace_seconds` | 10 | giây | 10 |  |
| `auth.refresh_token.ttl_days` | 30 | ngày | 10 |  |
| `auth.revocation.max_propagation_seconds` | 60 |  | 10 |  |
| `auth.revocation.propagation_max_seconds` | 60 | giây | 10 |  |
| `auth.session.absolute_ttl_days` | 90 | ngày | 10 |  |
| `auth.session.max_active` | 10 | phiên | 10 |  |
| `auth.unverified_purge_hours` | 72 |  | 10 |  |

## 40.11. `beta.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `beta.invite_only` | true |  | 10 |  |
| `beta.max_active_users` | 500 |  | 10 |  |

## 40.12. `cache.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `cache.blocks.ttl_seconds` | 600 |  | 03 | P-B ghi: Xóa khóa của cả hai user sau commit block/unblock |
| `cache.config.ttl_seconds` | 60 |  | 03 |  |
| `cache.feed.latest_ttl_seconds` | 10 |  | 03 |  |
| `cache.fixture.idle_ttl_seconds` | 600 |  | 03 |  |
| `cache.fixture.live_ttl_seconds` | 10 |  | 03 |  |
| `cache.profile.ttl_seconds` | 600 |  | 03 | P-B ghi: Version mới đổi khóa |
| `cache.staff_permissions.ttl_seconds` | 60 |  | 03 |  |

## 40.13. `chat.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `chat.client.auto_retry_max` | 3 |  | 13 |  |
| `chat.dm.default_allow_from` | everyone |  | 13 |  |
| `chat.dm.links.new_account_allowed` | false |  | 13 |  |
| `chat.dm.request.expiry_days` | 30 | ngày | 13 |  |
| `chat.dm.request.max_messages_before_accept` | 1 |  | 13 |  |
| `chat.dm.request.max_new_per_day` | 5 (tài khoản mới) / 30 | lời mời/ngày | 13 |  |
| `chat.dm.request.resend_cooldown_days` | 30 | ngày | 13 |  |
| `chat.group.description_max_chars` | 500 |  | 13 |  |
| `chat.group.invite_expiry_days` | 7 | ngày | 13 |  |
| `chat.group.invites_per_day` | 5 (tài khoản mới) / 30 | lời mời/ngày | 13 |  |
| `chat.group.max_members` | 100 | người | 13 |  |
| `chat.group.name_max_chars` | 50 | ký tự | 13 |  |
| `chat.group.rules_max_chars` | 1000 |  | 13 |  |
| `chat.message.max_chars` | 2000 |  | 13 |  |
| `chat.message.rate_per_minute` | 10 / 30 | tin/phút | 13 | P-B ghi: 10 (tài khoản mới) / 30 |
| `chat.message.retention_days` | 0 | ngày | 13 |  |
| `chat.mute.options` | 1h, 8h, 24h, 7d, until_unmuted |  | 13 |  |
| `chat.offline_queue.max_age_seconds` | 300 | giây | 13 |  |
| `chat.report.max_attached_messages` | 20 |  | 13 |  |
| `chat.unread.display_cap` | 99 |  | 13 |  |

## 40.14. `ci.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `ci.preview_env.ttl_hours` | 72 | giờ | 31 |  |

## 40.15. `comm.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `comm.comment.max_chars` | 2000 | ký tự | 12 |  |
| `comm.comment.max_depth` | 2 | cấp | 12 |  |
| `comm.comment.max_per_hour` | 30 (tài khoản mới) / 120 | bình luận/giờ | 12 |  |
| `comm.comment.max_per_hour.default` | 120 |  | 12 |  |
| `comm.comment.max_per_hour.new_account` | 30 |  | 12 |  |
| `comm.edit.window_minutes` | 60 | phút | 12 |  |
| `comm.feed.max_pinned` | 3 | bài | 12 |  |
| `comm.feed.trending.activity_window_hours` | 24 | giờ | 12 |  |
| `comm.feed.trending.lookback_hours` | 48 | giờ | 12 |  |
| `comm.link_preview.cache_hours` | 24 | giờ | 12 |  |
| `comm.link_preview.max_bytes` | 1048576 | byte | 12 |  |
| `comm.link_preview.timeout_seconds` | 3 | giây | 12 |  |
| `comm.mention.max_per_item` | 10 | mention | 12 |  |
| `comm.mention.max_per_item.default` | 10 |  | 12 |  |
| `comm.mention.max_per_item.new_account` | 3 |  | 12 |  |
| `comm.post.max_chars` | 5000 | ký tự | 12 |  |
| `comm.post.max_images` | 4 |  | 12 |  |
| `comm.post.max_per_day` | 10 (tài khoản mới) / 50 | bài/ngày | 12 |  |
| `comm.post.max_per_day.default` | 50 |  | 12 |  |
| `comm.post.max_per_day.new_account` | 10 |  | 12 |  |

## 40.16. `config.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `config.cache.max_stale_seconds` | 300 | giây | 03 |  |
| `config.refresh_interval_seconds` | 30 | giây | 03 |  |

## 40.17. `data.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `data.retention.deleted_content_days` | 30 | ngày | 20 |  |
| `data.retention.legal_hold_days` | 730 | ngày | 20 |  |

## 40.18. `deeplink.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `deeplink.pending_route_ttl_minutes` | 30 | phút | 01 |  |

## 40.19. `feature.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `feature.ai.enabled` | production: false (tới khi đủ gate ở 16 và X-06); staging: true | boolean | 16 | P-B ghi: false ở production; true ở staging với quota thấp |
| `feature.chat.presence.enabled` | false | boolean | 13 |  |
| `feature.chat.read_receipts.enabled` | false (production và staging) | boolean | 13 |  |
| `feature.chat.typing.enabled` | false | boolean | 13 |  |
| `feature.comm.media_image.enabled` | production: false (tới X-08); staging: true (danh sách hash thử nghiệm) | boolean | 12 | P-B ghi: false ở production; true ở staging |
| `feature.pred.enabled` | production: false (tới X-07, X-03 trước 1.0); staging: true |  | 15 |  |
| `feature.pred.entry.enabled` | false ở production; true ở staging với bảng TEST_ONLY | boolean | 15 |  |
| `feature.pred.leaderboard.enabled` | false ở production; true ở staging | boolean | 15 |  |
| `feature.pred.scoring.enabled` | false ở production; true ở staging (TEST_ONLY) | boolean | 15 |  |
| `feature.release_toggle.max_age_days` | 30 | ngày | 03 |  |
| `feature.room.enabled` | production: false (bật khi có lịch trực moderator; X-04 trước 1.0); staging: true | boolean | 13 | P-B ghi: false ở production; true ở staging |
| `feature.srch.enabled` | production: true khi slice 15 đạt DoD; staging: true | boolean | 12 | P-B ghi: false ở production; true ở staging |

## 40.20. `feed.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `feed.hot.snapshot_ttl_minutes` | 10 |  | 12 |  |

## 40.21. `guardians.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `guardians.user_id` | declared_user_id |  | 03 |  |

## 40.22. `home.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `home.highlights.count` | 5 | bài | 12 |  |
| `home.post_match_window_hours` | 12 | giờ | 12 |  |

## 40.23. `legal.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `legal.license.type` | notification (đổi thành license khi có Giấy phép mạng xã hội) |  | 20 |  |
| `legal.name_denylist.press_terms` | Danh sách do Compliance quản lý |  | 20 |  |
| `legal.policy_recheck.interval_days` | 90 | ngày | 20 |  |
| `legal.revenue_features.enabled` | false | false | 20 | P-B ghi: gate cha |
| `legal.thresholds.alert_pct` | 80 |  | 20 |  |
| `legal.thresholds.alert_ratio` | 0.8 |  | 20 |  |
| `legal.thresholds.regular_users_per_month` | 1000 |  | 20 |  |
| `legal.thresholds.visits_per_month` | 10000 |  | 20 |  |

## 40.24. `match.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `match.alert.awaiting_update_minutes` | 30 |  | 14 |  |
| `match.alert.unclassified_competition_days` | 7 |  | 14 |  |
| `match.api.list_max_range_days` | 92 |  | 14 |  |
| `match.attribution.enabled` | true |  | 14 |  |
| `match.attribution.lines` | {football_data: "Dữ liệu bóng đá: football-data.org", api_football: "Dữ liệu bóng đá: API-Football", manual: "Dữ liệu do Hang MU nhập và đối chiếu với nguồn công khai"} |  | 14 |  |
| `match.confirm.min_after_kickoff_minutes` | 105 |  | 14 |  |
| `match.confirm.open_after_kickoff_minutes` | 150 |  | 14 |  |
| `match.coverage.competition_policy` | all_official | enum | 14 |  |
| `match.coverage.team_external_ids` | nhập khi triển khai, dạng {sportmonks, api_football, football_data} |  | 14 |  |
| `match.crossmatch.kickoff_tolerance_hours` | 36 |  | 14 |  |
| `match.display.fallback_timezone` | Asia/Ho_Chi_Minh |  | 14 |  |
| `match.failover.auto_enabled` | true |  | 14 |  |
| `match.failover.failback_healthy_seconds` | 360 |  | 14 |  |
| `match.failover.trigger_seconds` | 300 |  | 14 |  |
| `match.history.seasons_back` | 1 | mùa | 14 |  |
| `match.ingest.http_timeout_seconds` | 8 |  | 14 |  |
| `match.ingest.max_attempts` | 5 |  | 14 |  |
| `match.ingest.retry_base_seconds` | 2 |  | 14 |  |
| `match.override.pending_ttl_hours` | 24 |  | 14 |  |
| `match.poll.af_break_interval_seconds` | 300 |  | 14 |  |
| `match.poll.af_live_interval_seconds` | 120 |  | 14 |  |
| `match.poll.af_postmatch_offsets_minutes` | [30, 180] |  | 14 |  |
| `match.poll.af_prematch_offset_minutes` | 60 |  | 14 |  |
| `match.poll.af_schedule_interval_hours` | 12 |  | 14 |  |
| `match.poll.af_standings_run_at_local` | 05:00 |  | 14 |  |
| `match.poll.fd_live_interval_seconds` | 60 |  | 14 |  |
| `match.poll.irregular_interval_minutes` | 15 |  | 14 |  |
| `match.poll.live_lead_minutes` | 5 |  | 14 |  |
| `match.poll.live_max_duration_minutes` | 180 |  | 14 |  |
| `match.poll.postmatch_dense_hours` | 6 |  | 14 |  |
| `match.poll.postmatch_dense_interval_seconds` | 600 |  | 14 |  |
| `match.poll.postmatch_sparse_interval_minutes` | 60 |  | 14 |  |
| `match.poll.prematch_interval_seconds` | 900 |  | 14 |  |
| `match.poll.prematch_window_hours` | 24 |  | 14 |  |
| `match.poll.schedule_interval_minutes` | 30 |  | 14 |  |
| `match.poll.standings_interval_minutes` | 360 |  | 14 |  |
| `match.poll.suspended_live_minutes` | 60 |  | 14 |  |
| `match.provider.allowed_hosts` | [api.football-data.org, v3.football.api-sports.io] |  | 14 |  |
| `match.provider.api_football.daily_call_budget` | 100 |  | 14 |  |
| `match.provider.api_football.daily_reserve_calls` | 5 |  | 14 |  |
| `match.provider.api_football.enabled` | true |  | 14 |  |
| `match.provider.budget_alert_ratio` | 0.8 |  | 14 |  |
| `match.provider.football_data.enabled` | true |  | 14 |  |
| `match.provider.football_data.minute_call_budget` | 8 |  | 14 |  |
| `match.provider.trial_min_fixtures` | 5 | trận | 14 |  |
| `match.provider.usage_retention_days` | 90 |  | 14 |  |
| `match.raw_payload.retention_days` | 30 | ngày | 14 |  |
| `match.rights.display` | [fixtures, live, standings] |  | 14 |  |
| `match.settle.auto_enabled` | false (cố định ở MVP, APR-002: mọi kết quả do admin xác nhận) |  | 14 |  |
| `match.stale.daily_source_threshold_hours` | 26 |  | 14 |  |
| `match.stale.live_threshold_seconds` | 300 | giây | 14 | P-B ghi: 120 |
| `match.stale.non_live_threshold_minutes` | 90 | phút | 14 | P-B ghi: 60 |
| `match.sync.horizon_days` | 180 |  | 14 |  |
| `match.sync.lookback_days` | 3 |  | 14 |  |

## 40.25. `media.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `media.avatar.output_max_edge_px` | 512 |  | 12 |  |
| `media.avatar.preset_ids` | Danh sách ID bộ avatar dựng sẵn trong design assets |  | 12 |  |
| `media.csam.hash_sync_max_age_hours` | 48 |  | 12 |  |
| `media.hash.pdq_match_distance` | 31 |  | 12 |  |
| `media.image.max_bytes` | 10485760 | byte | 12 |  |
| `media.image.max_pixels` | 40000000 | pixel | 12 |  |
| `media.image.output_max_edge_px` | 2048 | px | 12 |  |
| `media.image.output_quality` | 82 |  | 12 |  |
| `media.image.thumb_edge_px` | 640 |  | 12 |  |
| `media.nsfw.block_threshold` | 0.90 | điểm model | 12 |  |
| `media.nsfw.hold_threshold` | 0.60 |  | 12 |  |
| `media.nsfw.review_threshold` | 0.60 | điểm model | 12 |  |
| `media.processing.p95_seconds` | 10 |  | 12 |  |
| `media.removal.cdn_purge_sla_minutes` | 15 |  | 12 |  |
| `media.scan.max_attempts` | 3 |  | 12 |  |
| `media.scan.timeout_seconds` | 120 |  | 12 |  |

## 40.26. `migration.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `migration.backfill.batch_size` | 5000 dòng → chuyển đọc → contract (bỏ cột cũ |  | 03 |  |
| `migration.lock_timeout_seconds` | 5 giây |  | 03 |  |

## 40.27. `minor_settings.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `minor_settings.ai_enabled` | false |  | 03 |  |
| `minor_settings.dm_enabled` | true |  | 03 |  |
| `minor_settings.group_chat_enabled` | true |  | 03 |  |

## 40.28. `minr.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `minr.age.adult_years` | 18 |  | 22 |  |
| `minr.age.self_registration_min_years` | 16 |  | 22 |  |
| `minr.age.teen_min_years` | 13 |  | 22 |  |
| `minr.ai.enabled_for_minors` | false (tới X-17) |  | 22 |  |
| `minr.ai.history_retention_days` | 30 |  | 22 |  |
| `minr.game.age_rating` | 00+ |  | 22 |  |
| `minr.guardian.max_children` | 5 |  | 22 |  |
| `minr.guardian.session_minutes` | 15 |  | 22 |  |
| `minr.playtime.daily_total_minutes` | 180 |  | 22 |  |
| `minr.playtime.heartbeat_seconds` | 60 |  | 22 |  |
| `minr.playtime.per_game_minutes` | 60 |  | 22 |  |
| `minr.playtime.reminder_interval_minutes` | 30 |  | 22 |  |
| `minr.playtime.retention_days` | 90 |  | 22 |  |
| `minr.playtime.scope` | whole_app (đổi thành game_screens khi có X-13) |  | 22 |  |
| `minr.push.quiet_end` | 07:00 |  | 22 |  |
| `minr.push.quiet_start` | 22:00 |  | 22 |  |
| `minr.room.slow_mode_seconds` | 30 |  | 22 |  |

## 40.29. `moderation_cases.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `moderation_cases.minor_involved` | true |  | 03 |  |

## 40.30. `modr.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `modr.action_log.retention_days` | 730 | ngày | 18 |  |
| `modr.appeal.account_sla_hours` | 48 | giờ | 18 |  |
| `modr.appeal.sla_hours` | 72 | giờ | 18 |  |
| `modr.appeal.statement_max_chars` | 1000 |  | 18 |  |
| `modr.appeal.window_days` | 14 |  | 18 |  |
| `modr.ban_evasion.hash_retention_days` | 365 | ngày | 18 |  |
| `modr.block.max_per_user` | 2000 | người | 18 |  |
| `modr.block.reblock_cooldown_hours` | 48 | giờ | 18 |  |
| `modr.case.lock_minutes` | 15 | phút | 18 |  |
| `modr.context.messages_window` | 20 tin quanh tin bị báo cáo |  | 18 |  |
| `modr.coverage.day_shift` | 08:00–24:00 |  | 18 |  |
| `modr.csam.evidence_retention_days` | 730 | ngày | 18 | P-B ghi: Luật sư quyết định |
| `modr.emergency_autohide.min_unique_reporters` | 3 | người | 18 |  |
| `modr.emergency_autohide.reporter_min_account_age_days` | 7 | ngày | 18 |  |
| `modr.emergency_autohide.window_minutes` | 30 | phút | 18 |  |
| `modr.evidence.access_grant_minutes` | 60 |  | 18 |  |
| `modr.evidence.retention_days` | 180 | ngày sau khi đóng case | 18 |  |
| `modr.illegal_content.user_complaint_deadline_hours` | 48 | giờ | 18 |  |
| `modr.keyword.eval_p95_ms` | 50 |  | 18 |  |
| `modr.legal_lock.duration_days` | 30 |  | 18 |  |
| `modr.legal_lock.permanent_after_locks` | 3 |  | 18 |  |
| `modr.legal_lock.threshold_count` | 3 |  | 18 |  |
| `modr.legal_lock.window_days` | 30 |  | 18 |  |
| `modr.legal_request.account_lock_hours` | 24 |  | 18 |  |
| `modr.legal_request.takedown_hours` | 24 |  | 18 |  |
| `modr.legal_request.takedown_urgent_hours` | 6 |  | 18 |  |
| `modr.legal_request.user_info_hours` | 24 |  | 18 |  |
| `modr.legal_request.user_info_urgent_hours` | 3 |  | 18 |  |
| `modr.legal_violation.reason_codes` | Cột "PL" ở 18.3.1 |  | 18 |  |
| `modr.minor.min_case_severity` | S1 |  | 18 |  |
| `modr.notice.excerpt_max_chars` | 200 |  | 18 |  |
| `modr.premod.account_age_days` | 7 ngày hoặc từng vi phạm vào `pending_moderation` (D.3 |  | 18 |  |
| `modr.premod.max_pending_hours` | 24 |  | 18 |  |
| `modr.premod.min_active_strikes` | 1 |  | 18 |  |
| `modr.premod.new_account_hours` | 72 |  | 18 |  |
| `modr.report.note_max_chars` | 500 |  | 18 |  |
| `modr.restrict.durations_hours` | 24, 72, 168 |  | 18 |  |
| `modr.sla.alert_pct` | 75 | % thời hạn đã trôi | 18 |  |
| `modr.sla.room_live_first_action_minutes` | 10 |  | 18 |  |
| `modr.sla.s0_first_action_minutes` | 60 | phút | 18 | P-B ghi: 30 |
| `modr.sla.s1_first_action_hours` | 4 | giờ | 18 |  |
| `modr.sla.s2_first_action_hours` | 24 | giờ | 18 |  |
| `modr.sla.s3_first_action_hours` | 72 | giờ | 18 |  |
| `modr.strike.expiry_days` | 90 | ngày | 18 |  |
| `modr.strike.ladder` | Bảng 18.3.7 |  | 18 |  |
| `modr.strike.points` | {S3: 1, S2: 2, S1: 3} |  | 18 |  |
| `modr.strike.severe_expiry_days` | 365 | ngày | 18 |  |
| `modr.suspend.durations_days` | 1, 7, 30 |  | 18 |  |
| `modr.welfare.sensitive_review_max_minutes_per_shift` | 120 |  | 18 |  |
| `modr.zero_tolerance.review_hours` | 24 |  | 18 | P-B ghi: csea |

## 40.31. `motion.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `motion.reduced.crossfade_ms` | 200 | ms | 01 |  |

## 40.32. `nfr.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `nfr.alert.ai_cost.ticket_pct` | 80 | % trần ngày | 03 |  |
| `nfr.alert.burn_rate.page_fast` | 14.4 | lần tốc độ tiêu ngân sách | 03 |  |
| `nfr.alert.burn_rate.page_slow` | 6 | lần tốc độ tiêu ngân sách | 03 |  |
| `nfr.alert.burn_rate.ticket` | 1 | lần tốc độ tiêu ngân sách | 03 |  |
| `nfr.alert.db_pool.page_pct` | 95 | % | 03 |  |
| `nfr.alert.db_pool.ticket_pct` | 80 | % | 03 |  |
| `nfr.alert.queue_lag.page_seconds` | 60 | giây | 03 |  |
| `nfr.alert.rt_latency_factor` | 2 | hệ số | 03 |  |
| `nfr.api.ai_complete.p95_ms` | 15000 | ms | 03 |  |
| `nfr.api.ai_first_token.p95_ms` | 4000 | ms | 03 |  |
| `nfr.api.ai_pre_llm.p95_ms` | 500 | ms | 03 |  |
| `nfr.api.ai_pre_llm.p99_ms` | 1500 | ms | 03 |  |
| `nfr.api.c1_read.p95_ms` | 300 | ms | 03 |  |
| `nfr.api.c1_read.p99_ms` | 800 | ms | 03 |  |
| `nfr.api.c2_write.p95_ms` | 500 | ms | 03 |  |
| `nfr.api.c2_write.p99_ms` | 1200 | ms | 03 |  |
| `nfr.api.c3_auth.p95_ms` | 800 | ms | 03 |  |
| `nfr.api.c3_auth.p99_ms` | 2000 | ms | 03 |  |
| `nfr.api.c4_admin.p95_ms` | 1000 | ms | 03 |  |
| `nfr.api.c4_admin.p99_ms` | 3000 | ms | 03 |  |
| `nfr.availability.core_api_pct` | 99.5 | % | 03 |  |
| `nfr.dr.db.rpo_minutes` | 5 | phút | 03 |  |
| `nfr.dr.db.rto_minutes` | 240 | phút | 03 |  |
| `nfr.error_budget.freeze_threshold_pct` | 100 | % ngân sách lỗi | 03 |  |
| `nfr.ingest.persist.p95_seconds` | 5 | giây | 03 |  |
| `nfr.job.scoring.p95_minutes` | 5 | phút | 03 |  |
| `nfr.load.base_minutes` | 60 | phút | 03 |  |
| `nfr.load.error_rate_max_pct` | 1 | % | 03 |  |
| `nfr.load.headroom_factor` | 2 | hệ số | 03 |  |
| `nfr.load.match_minutes` | 150 | phút | 03 |  |
| `nfr.load.reconnect.drop_pct` | 50 | % | 03 |  |
| `nfr.load.reconnect.recovered_pct` | 95 | % | 03 |  |
| `nfr.load.reconnect.recovery_seconds` | 60 | giây | 03 |  |
| `nfr.load.reconnect.window_seconds` | 30 | giây | 03 |  |
| `nfr.load.soak_hours` | 8 | giờ | 03 |  |
| `nfr.load.spike_count` | 3 | đỉnh | 03 |  |
| `nfr.load.spike_recovery_seconds` | 120 | giây | 03 |  |
| `nfr.mobile.cold_start_low.p90_ms` | 4000 | ms | 03 |  |
| `nfr.mobile.cold_start_mid.p90_ms` | 2500 | ms | 03 |  |
| `nfr.noti.dispatch.p95_seconds` | 30 | giây | 03 |  |
| `nfr.queue.lag.p95_seconds` | 10 | giây | 03 |  |
| `nfr.rt.connect_success_pct` | 99.5 | % | 03 |  |
| `nfr.rt.message.p95_ms` | 500 | ms | 03 |  |
| `nfr.rt.message.p99_ms` | 1500 | ms | 03 |  |
| `nfr.rt.replay.p95_ms` | 2000 | ms | 03 |  |
| `nfr.rt.room_event.p95_ms` | 2000 | ms | 03 |  |
| `nfr.slo.window_days` | 28 | ngày | 03 |  |
| `nfr.web.lcp.p75_ms` | 2500 | ms | 03 |  |

## 40.33. `noti.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `noti.aggregate.window_minutes` | 15 | phút | 17 |  |
| `noti.chat.aggregate_window_seconds` | 60 | giây | 17 |  |
| `noti.dedupe.retention_days` | 30 |  | 17 |  |
| `noti.delivery.retention_days` | 30 |  | 17 |  |
| `noti.fanout.batch_size` | 500 |  | 17 |  |
| `noti.inapp.retention_days` | 90 | ngày | 17 |  |
| `noti.pred.reminder_before_minutes` | 60 | phút | 17 |  |
| `noti.push.disabled_token_retention_days` | 30 |  | 17 |  |
| `noti.push.max_attempts` | 3 | lần | 17 |  |
| `noti.push.max_per_hour` | 10 | push/giờ/người | 17 |  |
| `noti.push.prime_cooldown_days` | 7 | ngày | 17 |  |
| `noti.push.prime_max_attempts` | 3 | lần | 17 |  |
| `noti.push.retry_base_seconds` | 30 |  | 17 |  |
| `noti.push.token_resync_days` | 30 |  | 17 |  |
| `noti.push.token_stale_days` | 60 |  | 17 |  |
| `noti.push.ttl_chat_seconds` | 3600 |  | 17 |  |
| `noti.push.ttl_default_seconds` | 86400 |  | 17 |  |
| `noti.quiet_hours.default_window` | 22:00–07:00 | giờ địa phương | 17 |  |
| `noti.quiet_hours.minor_default_window` | 22:00–07:00 (bật sẵn) | giờ địa phương | 17 |  |

## 40.34. `ops.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `ops.ai.daily_cost_cap_vnd` | 780.000 (≈ 30 USD) | VND/ngày | 03 | P-B ghi: Chưa đặt; PO nhập. Khi chưa có: feature.ai.enabled giữ OFF ở production |
| `ops.ai.llm_calls.enabled` | false | boolean | 03 | P-B ghi: true (chỉ có hiệu lực khi feature.ai.enabled bật) |
| `ops.ai.monthly_cost_cap_vnd` | 23.400.000 (≈ 900 USD) |  | 03 |  |
| `ops.backup.pitr_days` | 14 | ngày | 03 |  |
| `ops.backup.snapshot_retention_days` | 35 | ngày | 03 |  |
| `ops.chat.send.enabled` | kill | true | 03 |  |
| `ops.cost.alert_thresholds_pct` | 50, 80, 100 | % ngân sách tháng | 03 |  |
| `ops.cost.monthly_budget_vnd` | 40.000.000 | VND/tháng | 03 | P-B ghi: Chưa đặt; PO nhập. Khi chưa có: mọi tài nguyên cloud mới cần PO duyệt |
| `ops.cost.usd_vnd_rate` | 26.000 |  | 03 |  |
| `ops.deploy.rollback_target_minutes` | 15 | phút | 03 |  |
| `ops.error_events.retention_days` | 90 | ngày | 03 |  |
| `ops.logs.retention_days` | 30 | ngày | 03 |  |
| `ops.logs.security_retention_days` | 400 |  | 03 |  |
| `ops.media.upload.enabled` | true |  | 03 |  |
| `ops.noti.push.enabled` | true |  | 03 |  |
| `ops.sms.monthly_cost_cap_vnd` | 5.000.000 |  | 03 |  |
| `ops.traces.retention_days` | 7 | ngày | 03 |  |

## 40.35. `outbox.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `outbox.max_attempts` | 10 → `dead` và cảnh báo (§16.2 failed jobs |  | 03 |  |
| `outbox.retention_days` | 7. Payload chỉ chứa ID và enum |  | 03 |  |

## 40.36. `pred.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `pred.crowd.min_participants` | 20 | người | 15 |  |
| `pred.crowd.top_scores_count` | 5 |  | 15 |  |
| `pred.deadline.buffer_minutes` | 5 | phút | 15 |  |
| `pred.edit.rate_limit_per_minute` | 10 | request/phút | 15 |  |
| `pred.held.alert_after_minutes` | 60 |  | 15 |  |
| `pred.input.max_goals` | 20 | bàn | 15 |  |
| `pred.integrity.cluster_min_accounts` | 5 |  | 15 |  |
| `pred.integrity.cluster_window_minutes` | 10 |  | 15 |  |
| `pred.kickoff_change.notify_threshold_minutes` | 15 | phút | 15 |  |
| `pred.leaderboard.around_me_window` | 3 | người mỗi phía | 15 |  |
| `pred.leaderboard.cache_ttl_seconds` | 60 | giây | 15 |  |
| `pred.leaderboard.page_size` | 50 | dòng | 15 |  |
| `pred.result.final_after_hours` | 72 | giờ | 15 |  |
| `pred.result.pending_max_days` | 14 | ngày | 15 |  |
| `pred.reveal.duration_ms` | 1500 | ms | 15 |  |
| `pred.scoring.batch_size` | 1000 |  | 15 |  |
| `pred.scoring.settle_delay_minutes` | 10 | phút | 15 |  |
| `pred.season.current` | Admin nhập; ranh giới 00:00 Asia/Ho_Chi_Minh | khoảng ngày | 15 |  |

## 40.37. `priv.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `priv.deletion.public_hide_minutes` | 15 | phút | 20 |  |

## 40.38. `privacy.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `privacy.consent.withdrawal_deadline_days` | 15 | ngày | 20 |  |
| `privacy.deletion.grace_days` | 14 | ngày | 20 |  |
| `privacy.dsr.access_deadline_days` | 10 | ngày | 20 |  |
| `privacy.dsr.deletion_deadline_days` | 20 | ngày | 20 |  |
| `privacy.export.cooldown_days` | 30 | ngày | 20 |  |
| `privacy.export.link_ttl_days` | 2 | ngày | 20 |  |

## 40.39. `proc.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `proc.agent.max_fix_attempts` | 3 | lần | 31 |  |
| `proc.pr.max_changed_lines` | 400 | dòng | 31 |  |

## 40.40. `prof.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `prof.avatar.presets` | 24 hình minh họa |  | 11 |  |
| `prof.bio.max_chars` | 160 | ký tự | 11 |  |
| `prof.fan_since.min_year` | 1900 |  | 11 |  |
| `prof.favorite_text.max_chars` | 50 | ký tự | 11 |  |
| `prof.follow.max_following` | 5000 |  | 11 |  |
| `prof.nickname.change_per_days` | 30 |  | 11 |  |
| `prof.nickname.max_chars` | 30 | ký tự | 11 |  |
| `prof.nickname.min_chars` | 3 | ký tự | 11 |  |
| `prof.nickname.release_days` | 30 |  | 11 |  |
| `prof.nickname.reserved` | Danh sách do admin quản lý (19_ADM) |  | 11 |  |
| `prof.nickname_check.rate_per_minute` | 10 | lần/phút | 11 |  |

## 40.41. `qa.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `qa.test_hooks.allowed_envs` | local, ci, staging | danh sách | 30 |  |

## 40.42. `ratelimit.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `ratelimit.admin.per_minute` | 300 |  | 03 |  |
| `ratelimit.auth.per_identifier_per_hour` | 10 |  | 03 |  |
| `ratelimit.auth.per_ip_device_per_hour` | 30 |  | 03 |  |
| `ratelimit.chat_send.per_10_seconds` | 10 |  | 03 |  |
| `ratelimit.read.per_minute` | 300 |  | 03 |  |
| `ratelimit.report.per_hour` | 20 |  | 03 |  |
| `ratelimit.search.per_minute` | 30 |  | 03 |  |
| `ratelimit.social_toggle.per_minute` | 60 |  | 03 |  |
| `ratelimit.ugc_write.per_minute` | 10 |  | 03 |  |
| `ratelimit.upload.per_hour` | 30 |  | 03 |  |

## 40.43. `room.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `room.max_open_hours_after_kickoff` | 6 |  | 13 |  |
| `room.message.max_chars` | 280 |  | 13 |  |
| `room.message_retention_days` | 30 |  | 13 |  |
| `room.min_moderators_on_duty` | 1 |  | 13 |  |
| `room.moderator_mute.durations` | 10, 30, 60, until_readonly |  | 13 |  |
| `room.open_before_kickoff_minutes` | 60 |  | 13 |  |
| `room.rate.max_messages_per_second` | 20 |  | 13 |  |
| `room.readonly_after_fulltime_minutes` | 60 |  | 13 |  |
| `room.slow_mode.default_seconds` | 10 |  | 13 |  |
| `room.slow_mode.emergency_seconds` | 60 |  | 13 |  |
| `room.slow_mode.max_seconds` | 120 |  | 13 |  |

## 40.44. `rt.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `rt.auth.timeout_seconds` | 10 |  | 03 |  |
| `rt.fallback.poll_interval_seconds` | 15 |  | 03 |  |
| `rt.gap.wait_ms` | 2000 rồi subscribe lại |  | 03 |  |
| `rt.heartbeat.interval_seconds` | 25 |  | 03 |  |
| `rt.heartbeat.timeout_seconds` | 60 → đóng 4408. Reconnect backoff lũy thừa có full jitter từ |  | 03 |  |
| `rt.max_connections_per_user` | 5 (kết nối cũ nhất bị đóng 4409 |  | 03 |  |
| `rt.max_frame_bytes` | 16384 byte (vượt → 1009 |  | 03 |  |
| `rt.max_subscriptions_per_connection` | 50 |  | 03 |  |
| `rt.reauth.lead_seconds` | 60 |  | 03 |  |
| `rt.reconnect.base_ms` | 1000 tới `rt.reconnect.max_ms` = 30000 |  | 03 |  |
| `rt.replay.max_messages` | 200 |  | 03 |  |
| `rt.room.batch_interval_ms` | 300 |  | 03 |  |
| `rt.room.presence_interval_seconds` | 10 |  | 03 |  |
| `rt.ws_ticket.ttl_seconds` | 30 | giây | 03 |  |

## 40.45. `safety.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `safety.support_resources` | Safety Lead nhập trước closed beta |  | 03 |  |

## 40.46. `search.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `search.index.max_lag_seconds` | 60 | giây | 12 |  |
| `search.query.max_chars` | 100 |  | 12 |  |
| `search.query.min_chars` | 2 | ký tự | 12 |  |
| `search.recent.max_items` | 10 | mục | 12 |  |
| `search.user.trgm_min_similarity` | 0.3 |  | 12 |  |

## 40.47. `sec.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `sec.abuse.profile_views_per_hour` | 300 | lượt/giờ | 03 | P-B ghi: 120 |
| `sec.jwt.key_rotation_days` | 90 | ngày | 03 |  |
| `sec.secrets.rotation_days` | 90 | ngày | 03 |  |

## 40.48. `ui.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `ui.badge.max_display` | 99 | số | 01 |  |
| `ui.content.max_width_dp` | 600 | dp | 01 |  |
| `ui.countdown.threshold_hours` | 24 | giờ | 01 |  |
| `ui.feed.card.collapsed_lines` | 8 |  | 01 |  |
| `ui.loading.slow_notice_seconds` | 8 | giây | 01 |  |
| `ui.text_scale.max_supported` | 200 | % | 01 |  |
| `ui.toast.with_action_duration_ms` | 8000 | ms | 01 |  |

## 40.49. `upload.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `upload.limits.avatar.max_bytes` | 5242880 |  | 12 | P-B ghi: 5 MB |
| `upload.limits.group_avatar.max_bytes` | 5242880 |  | 12 |  |
| `upload.limits.post_image.max_bytes` | 10485760 |  | 12 | P-B ghi: 10 MB |
| `upload.orphan_ttl_hours` | 24 |  | 12 |  |
| `upload.presign_ttl_seconds` | 900 |  | 12 |  |

## 40.50. `users.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `users.phone_e164` | NULL |  | 03 |  |
| `users.status` | suspended |  | 03 |  |

## 40.51. `ux.*`

| Key | Giá trị | Đơn vị | Chương | Ghi chú |
| --- | --- | --- | --- | --- |
| `ux.pseudo_locale.expansion_pct` | 40 | % | 03 |  |
| `ux.text_scale.max_tested_pct` | 200 | % | 03 |  |

## 40.52. Khóa bí danh (không dùng, thay bằng khóa ở cột phải)

| Khóa cũ | Dùng khóa |
| --- | --- |
| `account.deletion.grace_days` | `privacy.deletion.grace_days` |
| `ai.budget.monthly_limit` | `ops.ai.monthly_cost_cap_vnd` |
| `api.page.max_limit` | `api.page.max_size` |
| `auth.otp.max_sends_per_identifier_per_day` | `auth.otp.max_sends_per_day` |
| `auth.otp.max_verify_attempts` | `auth.otp.max_attempts` |
| `chat.group.invite_ttl_hours` | `chat.group.invite_expiry_days` |
| `match.data.stale_live_seconds` | `match.stale.live_threshold_seconds` |
| `match.data.stale_non_live_seconds` | `match.stale.non_live_threshold_minutes` |
| `modr.dm_context.messages` | `modr.context.messages_window` |
| `pred.deadline_buffer_minutes` | `pred.deadline.buffer_minutes` |
| `pred.rescore_window_hours` | `pred.result.final_after_hours` |
| `privacy.export.download_ttl_hours` | `privacy.export.link_ttl_days` |
| `rdm.consent_withdrawal.sla_seconds` | `rdm.pool.withdrawal_sla_seconds` |
| `room.message.retention_days` | `room.message_retention_days` |
| `srch.index.max_lag_seconds` | `search.index.max_lag_seconds` |

## 40.53. Khóa của tính năng ngoài MVP (không đăng ký, không dùng)

`econ.order.pending_ttl_minutes`, `feature.econ.cosmetics.enabled`, `feature.econ.fan_point.enabled`, `feature.econ.premium_currency.enabled`, `feature.econ.subscription.enabled`, `feature.rdm.date_mode.enabled`, `feature.rdm.enabled`, `feature.web.public.enabled`, `presence.ttl_seconds`, `quiz.anticheat.fast_ratio`, `quiz.anticheat.min_answer_ms`, `quiz.attempt.ttl_minutes`, `quiz.max_attempts`, `quiz.question.grace_ms`, `quiz.question.time_limit_seconds`, `quiz.questions_per_attempt`, `rdm.consent_withdrawal_sla_seconds`, `rdm.match.response_ttl_hours`, `rdm.pool.withdrawal_sla_seconds`
