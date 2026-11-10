# 14. Match Center và dữ liệu bóng đá (MATCH)

Bản v3.1, cập nhật theo APR-002 (10/11/2026): dữ liệu bóng đá lấy từ API miễn phí công khai, không ký hợp đồng dữ liệu; mọi kết quả cuối do người xác nhận; không có đội hình và diễn biến trận ở MVP; app mở cho mọi lứa tuổi (chương 22).

## 14.1. Mục tiêu, phạm vi MVP, quyết định liên quan

Match Center cung cấp lịch thi đấu, giờ, trạng thái, tỷ số trực tiếp (nếu nguồn có), kết quả và bảng xếp hạng (nếu nguồn có) của đội 1 nam Manchester United. Đây là nguồn dữ liệu trận duy nhất cho Home widget (01), Dự đoán (15_PRED), Match Room (13_CHAT) và tool của AI (16_AI). Module không bao giờ tự tạo dữ liệu trận. Mọi giá trị đến từ một trong ba đường:
- API của nguồn dữ liệu đã cấu hình (14.3.2);
- trận nhập tay đã qua hai người duyệt (14.3.10);
- xác nhận kết quả hoặc trạng thái của Match Data Operator (vai trò `match_operator`, 19_ADM) ở ADM-11 (14.3.7).

| Thuộc MVP | Ngoài MVP |
| --- | --- |
| Adapter độc lập nguồn, mock, payload ghi sẵn. Nguồn: football-data.org gói Free (chính), API-Football gói Free (phụ), nhập tay ở ADM-11 (DEC-003) | Webhook, push feed; nguồn dữ liệu trả phí (CR-241) |
| Polling trong giới hạn lệnh gọi của gói miễn phí; giám sát độ tươi; tự chọn nguồn hiển thị khi trận diễn ra | Diễn biến trận (bàn thắng theo phút, thẻ, thay người, VAR) và đội hình: [V1], chỉ khi có nguồn trả phí (CR-241) |
| Lịch, giờ, trạng thái chuẩn hóa; tỷ số trực tiếp nếu nguồn có, kèm nhãn "Tỷ số có thể trễ"; tỷ số cuối tách 90 phút, hiệp phụ, luân lưu; bảng xếp hạng nếu nguồn có (DEC-024) | Thống kê trận và thống kê cầu thủ (DEC-024; CR-240) |
| Đối soát các nguồn thành đề xuất điền sẵn; Match Data Operator xác nhận mọi kết quả cuối trước khi chấm; sửa sau xác nhận cần hai người (DEC-025) | Chấm điểm tự động không có người xác nhận. `match.settle.auto_enabled = false` cố định ở MVP |
| Xác nhận trạng thái dẫn tới void (hoãn, hủy, xử thắng) trước khi áp | Push sự kiện trận, đính chính bàn thắng [V1] (DEC-054) |
| MATCH-01, MATCH-02; dữ liệu cho NAV-02 và ADM-11 | Đội nữ, đội trẻ, trận không có MU; chuông "Theo dõi trận" (HM-MATCH-105) [V1] |

Quyết định áp dụng:
- DEC-003 (APR-002): nguồn dữ liệu, giới hạn nội dung, ghi nguồn, polling trong giới hạn gói miễn phí.
- DEC-024 (APR-002): phạm vi dữ liệu.
- DEC-025 (APR-002): tỷ số chấm là tỷ số hết 90 phút cộng bù giờ; admin xác nhận mọi kết quả cuối.
- DEC-026: đầu vào cho trận bất thường. DEC-032: cửa sổ sửa 72 giờ.
- DEC-011 và HM-GOV-008: không logo, không ảnh.
- DEC-015: phòng chỉ cho trận chính thức. DEC-028: tool AI. DEC-034: giờ Việt Nam cho kỳ.
- DEC-018 và chương 22: người dưới 18 tuổi dùng Match Center trong giới hạn thời gian chơi (14.3.13).

[XNBN X-07, trước closed beta] Tech Lead kiểm tra điều khoản gói Free của football-data.org và API-Football có cho dùng trong app thương mại không, gồm cả việc lưu dữ kiện, hiển thị trong câu trả lời AI và câu ghi nguồn bắt buộc. Nguồn nào không cho phép thì đặt `match.provider.<nguồn>.enabled = false` và vận hành nhập tay ở ADM-11 phần dữ liệu đó. Trong lúc chờ, `ai.tools.match_center.enabled = false` ở production (16_AI).

## 14.2. Yêu cầu

| ID | Yêu cầu | Nguồn |
| --- | --- | --- |
| HM-MATCH-101 | Tab chi tiết: loại dữ liệu không có trong `match.rights.display` → ẩn tab; có trong danh sách nhưng chưa có dữ liệu → hiện tab với "Chưa có dữ liệu". Tab MVP: Bảng xếp hạng. Diễn biến, Đội hình thuộc [V1] (CR-241) | v2.0 §8.1; P-E; DEC-024 |
| HM-MATCH-102 | Khi trận diễn ra luôn hiện "Cập nhật lúc {HH:mm}" và nhãn "Tỷ số có thể trễ"; banner dữ liệu chậm khi vượt ngưỡng 14.3.4. Trận không có nguồn trực tiếp hiện "Chưa có cập nhật trực tiếp" | §8.1; P-E; DEC-024 |
| HM-MATCH-103 | Giờ 24h theo thiết bị, "Hôm nay"/"Ngày mai"; trận hoãn/hủy nằm ở ngày gốc, chip trung tính, giờ cũ gạch ngang hoặc "Chưa có giờ mới" | AC 27, 28; P-E |
| HM-MATCH-104 | Cập nhật trực tiếp qua WebSocket kênh `fixture:{id}`; mất kết nối thì poll REST theo 03 và hiện cảnh báo chậm khi vượt ngưỡng; animation đổi tỷ số ≤ 250 ms | P-E, P-F |
| HM-MATCH-105 | [V1] Chuông theo dõi trận ở MATCH-02 | P-E; DEC-054 |
| HM-MATCH-701 | Domain chỉ dùng DTO chuẩn hóa; mỗi nguồn là adapter cài `FootballProvider`; adapter không ghi DB | P-H §H.3 |
| HM-MATCH-702 | Upsert theo (provider, external_id); raw payload giữ `match.raw_payload.retention_days = 30` | §8.2; P-H |
| HM-MATCH-703 | Status không nhận diện → `unknown` + metric + alert, không bao giờ suy ra kết thúc; payload sai schema → DLQ | P-H |
| HM-MATCH-704 | Áp cập nhật của một nguồn theo `provider_updated_at` tăng dần (định nghĩa ở 14.3.2), bản cũ hơn bị bỏ; rời nhóm kết thúc chỉ qua sửa tay có audit | P-H §H.4 |
| HM-MATCH-705 | Lưu `minute`, `stoppage_minute`, `period` khi nguồn có; hiển thị "45+2'" chỉ khi có cả hai số; nguồn không có phút thì chỉ hiện chip trạng thái | P-H §H.5; DEC-024 |
| HM-MATCH-706 | [V1] Thứ tự sự kiện trận. Không có ở MVP (APR-002) | P-H; DEC-024 |
| HM-MATCH-707 | [V1] Sửa, rút sự kiện trận. Không có ở MVP (APR-002) | P-H; DEC-024 |
| HM-MATCH-708 | Tỷ số hiển thị lấy từ trường score của nguồn đang hiển thị, sau khi xác nhận thì lấy từ kết quả đã xác nhận; tỷ số chấm chỉ là kết quả đã xác nhận (`result_home`, `result_away`) | P-H; DEC-025 |
| HM-MATCH-709 | [V1] Đính chính push bàn thắng bị hủy | P-H; DEC-054 |
| HM-MATCH-710 | Thời điểm lưu `timestamptz` UTC; API trả RFC 3339 có `Z`; client đổi múi giờ bằng tz database | P-H §H.6 |
| HM-MATCH-711 | `kickoff_confirmed = false`: hiện ngày theo múi giờ sân kèm "giờ địa phương, chưa có giờ thi đấu"; không đổi ngày sang múi giờ thiết bị; không đếm ngược | P-H |
| HM-MATCH-712 | Mỗi lần `kickoff_at` đổi ghi `fixture_kickoff_changes`; phát sự kiện để 15_PRED tính lại deadline và báo khi lệch ≥ `pred.kickoff_change.notify_threshold_minutes = 15` | P-H; DEC-026 |
| HM-MATCH-713 | Không lưu offset cố định; test trước/sau đổi giờ Europe/London và trận qua nửa đêm giờ Việt Nam | P-H |
| HM-MATCH-714 | Mọi quyết định thời gian dùng `Clock` của server | P-H |
| HM-MATCH-715 | Ba nguồn: `football_data` (chính), `api_football` (phụ), `manual` (nhập tay ở ADM-11). Mỗi nguồn API có công tắc `match.provider.<nguồn>.enabled` | DEC-003 |
| HM-MATCH-716 | Polling theo pha trận (14.3.3), không vượt giới hạn gói Free: football-data.org tối đa `match.provider.football_data.minute_call_budget = 8` lời gọi/phút; API-Football tối đa `match.provider.api_football.daily_call_budget = 100` lời gọi/ngày | DEC-003 |
| HM-MATCH-717 | Giám sát độ tươi theo (fixture, provider); tự chọn nguồn hiển thị khi trận diễn ra và quay lại nguồn ưu tiên khi nguồn này khỏe (14.3.4) | DEC-003 |
| HM-MATCH-718 | [V1] Bàn bị VAR hủy. Không có ở MVP (APR-002) | DEC-024 |
| HM-MATCH-719 | Mọi kết quả cuối do Match Data Operator xác nhận ở ADM-11 trước khi chấm. Hệ thống chỉ đối soát các nguồn thành đề xuất; hai nguồn khớp thì màn xác nhận điền sẵn tỷ số. `match.settle.auto_enabled = false` cố định ở MVP | DEC-025 |
| HM-MATCH-720 | Khi các nguồn lệch nhau, chỉ có một nguồn, có `score_issue`, hoặc trận nhập tay: người xác nhận phải ghi nguồn công khai đã đối chiếu (`cross_check_source`) | DEC-025 |
| HM-MATCH-721 | Sửa tay (sửa kết quả sau xác nhận, trạng thái, cách xử lý trận bỏ dở, re-link, phân loại giải, trận nhập tay) qua đề xuất + duyệt bởi người khác, có audit | DEC-003, DEC-025, DEC-032; HM-GOV-010 |
| HM-MATCH-722 | Re-link khi nguồn đổi ID: dự đoán bám `fixture_id` nội bộ, không bám `external_id`; không tự gộp | P-H SCN-11; R2 |
| HM-MATCH-723 | Giao hữu chỉ hiển thị: nhãn "Giao hữu", `prediction_eligible = false`, không có Match Room, không poll trực tiếp | DEC-024, DEC-015 |
| HM-MATCH-724 | Mọi dữ liệu hiển thị truy ngược được nguồn, external_id, thời điểm đồng bộ, hoặc người xác nhận và nguồn đối chiếu (AC 30) | §8.3 |
| HM-MATCH-725 | Hiển thị dòng ghi nguồn theo yêu cầu của từng nguồn; không logo, crest, ảnh cầu thủ; adapter bỏ mọi URL ảnh trong payload; tên đội, giải lấy từ nguồn hoặc do vận hành nhập | DEC-003, DEC-011; HM-GOV-008 |
| HM-MATCH-726 | Mock provider và payload ghi sẵn (đã thay tên hư cấu) cho mọi môi trường không phải production | P-H, P-M |
| HM-MATCH-727 | Chỉ gọi API công khai đã cấu hình, qua egress allowlist. Không cào (scrape) website. Không sao chép bài viết, ảnh, video, logo, mô tả hay thống kê độc quyền của website khác | DEC-003 (APR-002) |
| HM-MATCH-728 | Trạng thái dẫn tới void (`postponed`, `cancelled`, `awarded`) từ nguồn API chỉ áp vào fixture sau khi Match Data Operator xác nhận (14.3.7 mục 9) | DEC-025, DEC-026 |
| HM-MATCH-729 | Trận đã kết thúc theo nguồn nhưng chưa xác nhận: hiện tỷ số của nguồn kèm chip "Chờ xác nhận kết quả" | DEC-025 |
| HM-MATCH-730 | Endpoint người dùng và kênh `fixture:{id}` tuân giới hạn thời gian chơi của người dưới 18 tuổi (22 §22.6) theo 14.3.13 | DEC-018; 22 |

## 14.3. Quy tắc nghiệp vụ

### 14.3.1. Phạm vi dữ liệu (DEC-024)

1. Đội theo dõi: `match.coverage.team_external_ids = {football_data, api_football}`. Giá trị do vận hành nhập từ dữ liệu của nguồn khi triển khai; code không có giá trị mặc định.
2. Giải: `match.coverage.competition_policy = all_official`. Giải mới được xử lý theo 14.3.5 mục 2 và có `category = unclassified`. Trận của giải chưa phân loại chỉ hiển thị, không đủ điều kiện dự đoán. Vận hành phân loại qua override `competition_category` (4-eyes). Có trận trong `match.alert.unclassified_competition_days = 7` ngày mà giải chưa phân loại → alert.
3. `category`: `league`, `cup`, `super_cup`, `friendly`, `unclassified`. `is_official = category IN (league, cup, super_cup)`.
4. `prediction_eligible = is_official AND một trong hai đội là đội theo dõi AND status không thuộc {cancelled, awarded}`. 15_PRED quyết định mở/khóa trên cơ sở cờ này.
5. Lịch sử: `match.history.seasons_back = 1` mùa trước, backfill một lần khi khởi tạo mùa, chỉ từ nguồn API có dữ liệu mùa đó. Không nhập tay lịch sử.
6. Loại dữ liệu được hiển thị: `match.rights.display = [fixtures, live, standings]`. Loại nào bị bỏ khỏi danh sách thì API không trả và UI ẩn phần đó (HM-MATCH-101). Không gọi, không lưu đội hình, diễn biến trận, thống kê trận, thống kê cầu thủ. Adapter bỏ các trường này nếu payload có.

### 14.3.2. Nguồn và adapter

| Nguồn | Key bật | Gói, giới hạn | Dùng cho |
| --- | --- | --- | --- |
| `football_data` (football-data.org API v4) | `match.provider.football_data.enabled = true` | Free: 12 giải, gồm Premier League và Champions League; tỷ số có độ trễ; 10 lời gọi/phút | Nguồn chính: tạo fixture cho các giải nó có; lịch, trạng thái, tỷ số, bảng xếp hạng; một nguồn của đối soát |
| `api_football` (API-Football v3) | `match.provider.api_football.enabled = true` | Free: 100 lời gọi/ngày, mọi giải | Nguồn phụ: tạo fixture cho cúp và giải mà football-data.org không có (FA Cup, EFL Cup, Europa League, Conference League, Community Shield, giao hữu); tỷ số trực tiếp trong trận MU; một nguồn của đối soát |
| `manual` | — | — | Trận mà không nguồn API nào có, hoặc của nguồn bị tắt; tạo qua override `manual_fixture` (14.3.10) |

Nguồn bị tắt thì không có lời gọi nào tới nguồn đó. Dữ liệu đã lưu của nguồn đó giữ nguyên. Fixture mà nguồn gốc bị tắt được vận hành chuyển sang `manual` bằng override `manual_fixture` (action `adopt`).

Interface `FootballProvider` (thay H.3; không có `parse_webhook`, không gọi `get_stats`, không lấy events hay lineups):

| Operation | Đầu ra | Ghi chú |
| --- | --- | --- |
| `capabilities()` | cờ `live_score`, `minute`, `standings`, `score_breakdown`, `last_updated` | football_data: `last_updated = true`. api_football: `last_updated = false` |
| `list_fixtures(team_ids, from_utc, to_utc)` | `FixtureDTO[]` | Adapter tự chia khoảng ngày theo giới hạn của nguồn; mỗi lời gọi đều trừ vào ngân sách |
| `get_fixture(external_id)` | `FixtureDTO` | football_data: `GET /v4/matches/{id}`. api_football: `GET /fixtures?id={id}` |
| `get_standings(competition_ext, season_ext)` | `StandingRowDTO[]` | football_data: `GET /v4/competitions/{code}/standings`, chỉ bảng `TOTAL`. api_football: `GET /standings?league={id}&season={yyyy}` |
| `health()` | trạng thái, độ trễ lần gọi cuối, quota còn lại theo header của nguồn | |

DTO giữ trường của P-H §H.3, với các điểm chốt sau:
- `score` gồm `current`, `regular_time` (hết 90 phút cộng bù giờ), `extra_time` (chỉ bàn trong hiệp phụ), `penalties`. Mỗi phần nullable.
- Adapter không xác định được `regular_time` (thiếu trường, mâu thuẫn ở 14.4.3) thì trả `regular_time = null` kèm `score_issue`. Đề xuất kết quả khi đó không được điền sẵn.
- `provider_updated_at`: football_data dùng `lastUpdated` của match; api_football (không có thời điểm cập nhật) dùng thời điểm nhận response theo `Clock`. Mọi lần ghi của một (fixture, provider) chạy tuần tự dưới khóa advisory, nên thứ tự nhận là thứ tự áp.
- Adapter bỏ mọi trường URL ảnh (`crest`, `logo`, `flag`, `photo`, `emblem`) và không đưa vào DTO (HM-MATCH-725).

Lỗi gọi:
- Timeout `match.ingest.http_timeout_seconds = 8`. Retry lũy thừa từ `match.ingest.retry_base_seconds = 2`, tối đa `match.ingest.max_attempts = 5`, chỉ cho job không định kỳ. Job polling định kỳ không retry mà chờ chu kỳ sau. Mỗi lần retry cũng trừ ngân sách.
- football_data trả 429 → không gọi trước thời điểm cho phép theo header `X-RequestCounter-Reset` (giây) hoặc `Retry-After`.
- api_football trả 429, hoặc trả 200 với `errors.requests` khác rỗng (hết quota ngày) → đánh dấu nguồn hết quota tới 00:00 UTC kế tiếp, mở case `source_quota_exhausted`, chuyển nguồn hiển thị theo 14.3.4. `errors.token` khác rỗng → alert cấu hình, không gọi tiếp tới khi vận hành sửa secret.
- Payload sai schema (Pydantic strict) → không ghi fixture, đưa vào DLQ, alert, case `schema_drift` (SCN-12).

### 14.3.3. Lịch polling theo pha và ngân sách lời gọi

Scheduler (03) mỗi 5 giây tính pha của từng fixture trong cửa sổ và xếp job. Mỗi fixture có khóa advisory, không chạy hai job ghi song song. Pha "Trực tiếp" chỉ áp cho fixture `is_official` có đội theo dõi; giao hữu chỉ cập nhật qua pha "Lịch".

| Pha | Điều kiện | `football_data` | `api_football` |
| --- | --- | --- | --- |
| Lịch | Mọi lúc | `list_fixtures` cửa sổ [now − `match.sync.lookback_days = 3`, now + `match.sync.horizon_days = 180`] mỗi `match.poll.schedule_interval_minutes = 30` | `GET /fixtures?team={id}&season={yyyy}` mỗi `match.poll.af_schedule_interval_hours = 12` |
| Trước trận | kickoff trong `match.poll.prematch_window_hours = 24` giờ | `get_fixture` mỗi `match.poll.prematch_interval_seconds = 900` | Một lần `get_fixture` lúc kickoff − `match.poll.af_prematch_offset_minutes = 60` |
| Trực tiếp | từ kickoff − `match.poll.live_lead_minutes = 5` tới khi trạng thái cuối, tối đa `match.poll.live_max_duration_minutes = 180`; gồm nhóm `live`, `halftime`, `unknown` | `get_fixture` mỗi `match.poll.fd_live_interval_seconds = 60` | `get_fixture` mỗi `match.poll.af_live_interval_seconds = 120`; khi `halftime`, `break_et`, `break_pen` thì mỗi `match.poll.af_break_interval_seconds = 300` |
| Tạm dừng | `suspended` | Như trực tiếp trong `match.poll.suspended_live_minutes = 60`, sau đó như bất thường | Như trực tiếp trong 60 phút, sau đó chỉ qua pha Lịch |
| Sau trận | trạng thái cuối, trong `match.poll.postmatch_dense_hours = 6` giờ | mỗi `match.poll.postmatch_dense_interval_seconds = 600` | `get_fixture` ở các mốc `match.poll.af_postmatch_offsets_minutes = [30, 180]` sau trạng thái cuối |
| Theo dõi sửa | sau pha trên tới `pred.result.final_after_hours = 72` giờ | mỗi `match.poll.postmatch_sparse_interval_minutes = 60` | Chỉ qua pha Lịch (response lịch mùa có tỷ số) |
| Bất thường | `postponed`, `abandoned`, `time_tbd` trong 7 ngày tới | mỗi `match.poll.irregular_interval_minutes = 15` | Chỉ qua pha Lịch |
| Bảng xếp hạng | giải có `standings_source` | mỗi `match.poll.standings_interval_minutes = 360` và một lần sau khi kết quả trận của giải được xác nhận | Một lần mỗi ngày lúc `match.poll.af_standings_run_at_local = 05:00` (Asia/Ho_Chi_Minh), chỉ cho giải có `standings_source = api_football` |

**Ngân sách football_data.** Bộ đếm cửa sổ trượt 60 giây dùng chung giữa mọi worker (Redis, 03). Không vượt `match.provider.football_data.minute_call_budget = 8` lời gọi/phút; 2 lời gọi còn lại của gói là dự phòng. Job vượt ngân sách bị lùi sang giây kế tiếp có chỗ trống. Thứ tự ưu tiên khi tranh chấp: trực tiếp, sau trận, trước trận, bất thường, lịch, bảng xếp hạng.

**Ngân sách api_football.** Bộ đếm theo ngày UTC (gói Free reset lúc 00:00 UTC), dùng chung giữa mọi worker. Khi response có header quota còn lại thì lấy số nhỏ hơn giữa header và bộ đếm nội bộ.
1. Trần ngày `match.provider.api_football.daily_call_budget = 100`. Dự trữ `match.provider.api_football.daily_reserve_calls = 5` lời gọi cho resync tay ở ADM-11; job tự động không dùng phần dự trữ.
2. Đầu mỗi ngày UTC và trước mỗi lời gọi, scheduler tính `live_need` = số lời gọi pha Trực tiếp và Sau trận cần cho các fixture còn lại trong ngày, theo chu kỳ ở bảng trên.
3. Lời gọi pha Lịch, Trước trận và Bảng xếp hạng chỉ chạy khi quota còn lại − dự trữ − `live_need` ≥ 1. Không đủ thì bỏ lượt, ghi metric.
4. Trong pha Trực tiếp, nếu quota còn lại − dự trữ < số lời gọi cần cho thời gian trận còn lại thì chu kỳ giãn ra: `interval = max(match.poll.af_live_interval_seconds, ceil(phút còn lại tối đa × 60 / (quota còn lại − dự trữ)))`. Phút còn lại tối đa = `match.poll.live_max_duration_minutes` − số phút đã qua của pha.
5. Hết quota (còn lại − dự trữ = 0) → dừng gọi tự động tới 00:00 UTC, chuyển nguồn hiển thị theo 14.3.4.
6. Đạt `match.provider.budget_alert_ratio = 0.8` ngân sách ngày hoặc phút của một nguồn → alert.

Ước tính cho một trận MU trong ngày (để kiểm tra cấu hình, không phải quy tắc): lịch 2, trước trận 1, trực tiếp tối đa khoảng 85 (180 phút, chu kỳ 120 s, giãn 300 s khi nghỉ), sau trận 2, bảng xếp hạng 1 → khoảng 91 lời gọi, cộng dự trữ 5, dưới trần 100. Validator config (19_ADM C5) từ chối giá trị làm ước tính này vượt `daily_call_budget` − `daily_reserve_calls`, trả 409 `MATCH_POLL_BUDGET_EXCEEDED`.

### 14.3.4. Độ tươi, chọn nguồn hiển thị

1. Mỗi (fixture, provider) lưu `last_success_at`, `consecutive_failures`. `data_updated_at` của fixture = `last_success_at` của nguồn đang hiển thị (`active_provider`). Với `active_provider = manual`: thời điểm áp override hoặc xác nhận gần nhất.
2. `live_coverage` của fixture:
   - `live` khi có ít nhất một nguồn API được liên kết, đang bật, còn quota và có pha Trực tiếp cho fixture này;
   - `none` trong các trường hợp còn lại (trận nhập tay, giao hữu, nguồn hết quota hoặc bị tắt).

   Fixture `live_coverage = none` mà now ≥ `kickoff_at` và status vẫn ở nhóm `upcoming`: API trả cờ `live_data_unavailable = true`, app hiện "Chưa có cập nhật trực tiếp". Server không đổi status theo đồng hồ.
3. `stale = true` khi:
   - fixture ở nhóm `live`, `halftime`, `interrupted`, `live_coverage = live`, và now − `data_updated_at` > `match.stale.live_threshold_seconds = 300`;
   - nhóm khác, `active_provider = football_data`, và vượt `match.stale.non_live_threshold_minutes = 90`;
   - nhóm khác, `active_provider = api_football`, và vượt `match.stale.daily_source_threshold_hours = 26`.

   `manual` không bao giờ stale. Server tính bằng `Clock` ở mỗi response và phát `fixture.updated` khi cờ đổi. Khi stale, API trả dữ liệu cuối, không suy trạng thái theo đồng hồ, không tạo dữ liệu mới (AC 29).
4. Chọn `active_provider`:
   - ngoài pha Trực tiếp: nguồn gốc của fixture (`origin_provider`, nguồn đã tạo fixture). Nguồn gốc bị tắt thì dùng nguồn API còn lại có liên kết;
   - trong pha Trực tiếp: `api_football` nếu được liên kết, đang bật và còn quota; nếu không thì `football_data`.
5. Chuyển tự động (khi `match.failover.auto_enabled = true`): trong pha Trực tiếp, nguồn đang hiển thị không có lần gọi thành công cho fixture trong `match.failover.trigger_seconds = 300` giây, hoặc hết quota, và nguồn còn lại có lần thành công trong cùng khoảng → đổi `active_provider`, alert mức thông tin. Quay lại nguồn ưu tiên của mục 4 khi nguồn đó thành công liên tục `match.failover.failback_healthy_seconds = 360` giây.
6. Tỷ số và trạng thái hiển thị chỉ lấy từ `active_provider`. Không trộn trường của hai nguồn. Đổi nguồn có thể làm tỷ số hiển thị lùi lại vì nguồn kia trễ hơn; app luôn hiện nhãn "Tỷ số có thể trễ" và dòng ghi nguồn theo `active_provider`.
7. Vận hành có thể chuyển `active_provider` bằng tay ở ADM-11 (một người, có audit). Lệnh tay khóa chuyển tự động của fixture đó tới khi kết quả được xác nhận.
8. Chọn nguồn chỉ đổi phần hiển thị. Kết quả luôn theo 14.3.7.

### 14.3.5. Dedupe, liên kết, re-link

1. `provider_fixture_links` unique (provider, external_id): cùng external_id nhận nhiều lần, kể cả job song song, chỉ có một fixture (AC 26). Upsert dùng `INSERT … ON CONFLICT` trong transaction có khóa advisory theo (provider, external_id).
2. Giải và nguồn gốc:
   - giải thấy lần đầu từ `football_data` được tạo tự động với `primary_source = football_data`, `category = unclassified`;
   - giải thấy lần đầu từ `api_football` mà chưa có `provider_entity_links` → không tạo fixture. Hệ thống mở case `unclassified_competition` (mã giải, tên giải, số trận). Vận hành liên kết giải đó vào giải đã có, hoặc tạo giải mới với `primary_source = api_football` bằng override `competition_category` (4-eyes). Fixture được tạo ở lần đồng bộ kế tiếp;
   - chỉ nguồn gốc của giải (`competitions.primary_source`) tạo fixture mới. Nguồn khác chỉ liên kết vào fixture đã có (mục 4).
3. Đội và giải giữa các nguồn liên kết qua `provider_entity_links`. Liên kết do vận hành tạo ở ADM-11 (một người, có audit). Hệ thống chỉ gợi ý theo tên chuẩn hóa, không tự liên kết.
4. Fixture của nguồn không phải nguồn gốc tự liên kết khi có đúng một fixture nội bộ cùng giải, cùng hai đội đã liên kết, kickoff lệch ≤ `match.crossmatch.kickoff_tolerance_hours = 36` giờ. Không có hoặc nhiều hơn một ứng viên → case `crossmatch_ambiguous`; fixture vẫn có kết quả từ nguồn gốc, đề xuất kết quả ghi `single_source`.
5. Fixture biến mất khỏi kết quả lịch của nguồn gốc hai lần đồng bộ liên tiếp, hoặc `get_fixture` của nguồn gốc trả 404 hai lần liên tiếp, trong khi một fixture mới cùng giải, cùng hai đội xuất hiện → case `relink_candidate`. Không tự gộp. Re-link là override `relink` (4-eyes): link cũ `superseded`, link mới gắn vào `fixture_id` cũ; dự đoán, phòng, lịch sử giữ nguyên. external_id mới đã gắn fixture khác → 409 `MATCH_RELINK_CONFLICT`.
6. Fixture nội bộ không bao giờ bị xóa vật lý.

### 14.3.6. Diễn biến và đội hình [V1]

Không có ở MVP (DEC-024, APR-002). MATCH không gọi, không lưu, không hiển thị sự kiện trận (bàn thắng theo phút, thẻ, thay người, VAR, luân lưu từng lượt) và đội hình. Không có endpoint `/fixtures/{id}/events`, `/fixtures/{id}/lineups`, không có frame `fixture.event`. Phần này chỉ được thiết kế lại khi CR-241 (nguồn trả phí) được duyệt.

### 14.3.7. Tỷ số chấm, đối soát, xác nhận kết quả

Tỷ số chấm là `regular_time` (DEC-025). Ánh xạ ở 14.4.3. Người xác nhận là Match Data Operator: người có permission `match.result.confirm` (mặc định vai trò `match_operator`, 19_ADM).

`result_status` của fixture: `none` → `provisional` hoặc `disputed` → `final` → `corrected`. `provisional` ↔ `disputed` đổi theo lần đối soát mới nhất trước khi xác nhận.

1. **Mở xác nhận.** Fixture vào trạng thái cuối (`finished`, `finished_aet`, `finished_pen`) theo nguồn đang hiển thị → ghi `final_status_at`. Nguồn API khác có liên kết báo trạng thái cuối trước nguồn đang hiển thị → cũng ghi `final_status_at` và mở xác nhận, status hiển thị vẫn theo nguồn đang hiển thị. Sau `pred.scoring.settle_delay_minutes = 10` phút (key của 15_PRED) mà trạng thái vẫn cuối, hệ thống chạy đối soát và mở case `result_confirmation`. Fixture không có nguồn nào báo trạng thái cuối tới kickoff + `match.confirm.open_after_kickoff_minutes = 150` phút (gồm trận nhập tay) → mở case `result_confirmation` với `outcome = no_source`, ưu tiên cao.
2. **Đối soát.** Lấy bản mới nhất ở `fixture_provider_states` của mọi nguồn API có liên kết, ghi một `result_reconciliations` (`kind = settle`), đánh dấu bản trước `is_current = false`. `outcome`:
   - `agreed`: ít nhất hai nguồn ở trạng thái cuối; cùng `regular_time`; cùng việc có hay không có hiệp phụ; không nguồn nào có `score_issue`;
   - `disagreed`: hai nguồn ở trạng thái cuối nhưng khác `regular_time` hoặc khác việc có hiệp phụ;
   - `single_source`: chỉ một nguồn ở trạng thái cuối, hoặc chỉ một nguồn có liên kết;
   - `score_issue`: nguồn ở trạng thái cuối có `score_issue`;
   - `no_source`: không nguồn nào ở trạng thái cuối, hoặc trận nhập tay.

   Đối soát chạy lại mỗi khi một nguồn đổi trạng thái hoặc tỷ số trước lúc xác nhận.
3. **Đề xuất.** `agreed` → `result_status = provisional`; đề xuất điền sẵn `proposed_home/away`, `proposed_status`, `extra_time`, `penalties`. Các `outcome` khác → `result_status = disputed`, phát `fixture.result_disputed`. Đề xuất không điền sẵn; màn xác nhận hiện giá trị của từng nguồn để tham khảo.
4. **Xác nhận** (`POST /admin/match/fixtures/{id}/confirm-result`, một người):
   - người xác nhận nhập hoặc giữ: `final_status` (`finished`, `finished_aet`, `finished_pen`), `regular_time` (0–99 mỗi đội), `extra_time` (bắt buộc khi `finished_aet`, `finished_pen`), `penalties` (bắt buộc khi `finished_pen`), `reconciliation_id` hiện hành;
   - `outcome ≠ agreed`, hoặc giá trị nhập khác đề xuất đã điền sẵn → bắt buộc `cross_check_source` (URL hoặc tên một nguồn công khai khác đã đối chiếu, ví dụ trang chính thức của giải) và `note`. Thiếu → 422 `MATCH_CROSS_CHECK_REQUIRED`. Hệ thống không truy cập URL này;
   - chỉ được xác nhận khi case `result_confirmation` đã mở (mục 1) và now ≥ kickoff + `match.confirm.min_after_kickoff_minutes = 105` phút. Sai → 409 `MATCH_RESULT_NOT_READY`;
   - `reconciliation_id` không phải bản hiện hành (nguồn vừa đổi) → 409 `MATCH_RESULT_PROPOSAL_STALE`, màn tải lại đề xuất;
   - kết quả đã `final` hoặc `corrected` → 409 `MATCH_RESULT_ALREADY_FINAL` (sửa qua override `result`);
   - trận nhập tay (`source = manual`): người xác nhận phải khác người đã nhập tỷ số (19_ADM M6). Cùng người → 403 `MATCH_OVERRIDE_SELF_APPROVAL`.
5. **Hiệu lực xác nhận**, trong một transaction kèm audit `match.result_confirmed`:
   - `result_home/away = regular_time`, `result_status = final`, `result_revision = 1`, `result_source = operator_confirmed`, `result_confirmed_by`, `result_confirmed_at`, `result_final_at`, `cross_check_source`, `confirmed_reconciliation_id`;
   - status đặt thành `final_status`. Tỷ số hiển thị (`score_*`, `regular_time_*`, `extra_time_*`, `penalties_*`) đặt theo giá trị đã xác nhận, các trường này vào `locked_fields`;
   - phát `fixture.result_final` đúng một lần (dedupe `fixture.result:{fixture_id}:{result_revision}`); case `result_confirmation` đóng.
6. **Sau khi xác nhận.** Trong `pred.result.final_after_hours = 72` giờ tính từ `final_status_at`, nguồn nào đổi `regular_time` hoặc trạng thái cuối thì hệ thống chạy đối soát `kind = post_final` và mở case `post_final_change` kèm giá trị mới. Kết quả không tự đổi. Sửa chỉ qua override `result` (4-eyes, 14.3.10), phát `fixture.result_corrected`, `result_status = corrected`. Sau 72 giờ, thay đổi từ nguồn chỉ ghi vào `fixture_provider_states` (DEC-032).
7. **Không chấm tự động.** `match.settle.auto_enabled = false` cố định ở MVP. Validator config (19_ADM C5) từ chối mọi giá trị khác `false`, trả 409 `MATCH_SETTLE_GATE_NOT_MET`. MATCH không có đường code nào phát `fixture.result_final` mà không có `result_confirmed_by` hoặc override đã duyệt.
8. Kết quả `awarded` (xử thắng) không phải kết quả thi đấu, không xác nhận tỷ số; 15_PRED void (DEC-026).
9. **Xác nhận trạng thái dẫn tới void.** Nguồn API báo `postponed`, `cancelled` hoặc `awarded` → giá trị chỉ ghi vào `fixture_provider_states`, fixture giữ status cũ, mở case `status_confirmation` (ưu tiên cao). Match Data Operator xác nhận qua `POST /admin/match/fixtures/{id}/confirm-status` (một người; `cross_check_source` bắt buộc khi chỉ một nguồn báo): status được áp, ghi `fixture_status_history` với `confirmed_by`, phát `fixture.updated`. Từ chối → case đóng, status giữ nguyên, nguồn đó báo lại cùng giá trị thì không mở case mới tới khi giá trị đổi. Trong lúc chờ, 15_PRED vẫn khóa lượt theo deadline như bình thường.

### 14.3.8. Trận bất thường: đầu vào cho 15_PRED (DEC-026)

MATCH chỉ phát dữ kiện; 15_PRED áp luật void/giữ/mở lượt mới.

| Tình huống | MATCH ghi nhận | Phát |
| --- | --- | --- |
| Dời giờ (status vẫn chưa bắt đầu, `kickoff_at` đổi) | `fixture_kickoff_changes` | `fixture.updated` có `kickoff_changed {old, new}` |
| Bắt đầu sớm (trạng thái live đến trước deadline) | Status live | `fixture.updated` ngay trong lần ghi đó |
| Hoãn | Sau xác nhận (14.3.7 mục 9): `postponed`; giờ cũ giữ để hiển thị gạch ngang | `fixture.updated`; khi có lịch mới: `play_attempt + 1` |
| Tạm dừng | `suspended` | `fixture.updated` |
| Bỏ dở | `abandoned`, `abandoned_at`; case `abandoned_pending`. api_football báo `ABD`; football_data không có trạng thái riêng nên vận hành dùng override `status` | `fixture.updated`; khi override `abandon_resolution` được duyệt: `fixture.abandon_resolved {resume \| replay}` |
| Đá lại từ đầu (`replay`) | `play_attempt + 1`; tỷ số và trạng thái của lượt cũ không hiển thị; reset tỷ số, `result_status = none` | `fixture.abandon_resolved` |
| Đá tiếp (`resume`) | Giữ dữ liệu; tiếp tục nhận trạng thái từ nguồn | `fixture.abandon_resolved` |
| Xử thắng (`AWARDED`, `AWD`, `WO`) | Sau xác nhận: `awarded`; không xác nhận tỷ số | `fixture.updated` |
| Hủy | Sau xác nhận: `cancelled` | `fixture.updated` |

Nguồn không báo tin cậy việc đá tiếp hay đá lại, nên `abandoned` luôn cần quyết định 4-eyes. Fixture `abandoned` mà nguồn chuyển sang chưa bắt đầu hoặc live trước khi có quyết định → giữ dữ liệu ở `fixture_provider_states`, không áp vào fixture, case ưu tiên cao. Quá `pred.result.pending_max_days = 14` ngày không có kết quả: 15_PRED tự void.

### 14.3.9. Thời gian và múi giờ

1. Lưu UTC (`timestamptz`); API trả RFC 3339 có `Z` (HM-MATCH-710). football_data: `utcDate`. api_football: `fixture.date` (ISO 8601 có offset), đổi sang UTC trong adapter.
2. App hiển thị theo múi giờ IANA của thiết bị; thiết bị không trả múi giờ hợp lệ → `match.display.fallback_timezone = Asia/Ho_Chi_Minh`. MATCH-02 ghi "Giờ theo thiết bị (GMT{offset})".
3. Văn bản do server tạo (push của 15_PRED, câu trả lời AI, admin) dùng Asia/Ho_Chi_Minh.
4. Trận chưa có giờ: lưu `kickoff_date_local` + `kickoff_tz` (múi giờ sân; thiếu thì `competitions.default_timezone`) theo HM-MATCH-711. Ngày lấy từ phần ngày của giờ nguồn đổi sang `kickoff_tz`.

### 14.3.10. Sửa tay 4-eyes

| Override `type` | Payload | Hiệu lực khi áp |
| --- | --- | --- |
| `result` | `final_status`, `regular_time`, `extra_time`, `penalties` (như 14.3.7 mục 4), `cross_check_source` | Chỉ khi `result_status IN (final, corrected)`, nếu không → 409 `MATCH_RESULT_NOT_CONFIRMED`. Sửa kết quả; `result_source = override`; `result_revision + 1`; `result_status = corrected`; phát `fixture.result_corrected`; sau 72 giờ đây là đường duy nhất (DEC-032) |
| `status` | `status` đích | Đặt trạng thái; khóa trường trạng thái khỏi cập nhật của nguồn. Dùng cho trận nhập tay và cho trạng thái mà nguồn không báo (ví dụ `abandoned` từ football_data) |
| `abandon_resolution` | `resume` \| `replay` | 14.3.8 |
| `relink` | `provider`, `external_id` mới | 14.3.5 |
| `competition_category` | `competition_id` hoặc (`provider`, `external_id`, `name`) cho giải mới; `category`; `primary_source`; `standings_source`; `default_timezone` | Tạo hoặc phân loại giải; đổi `is_official`, tính lại `prediction_eligible` của trận chưa bắt đầu |
| `manual_fixture` | `action` (`create`, `update`, `adopt`); `competition_id`, `home_team_id`, `away_team_id`, `kickoff_at` hoặc (`kickoff_date_local`, `kickoff_tz`), `kickoff_confirmed`, `round_name`, `venue_name`; `cross_check_source` bắt buộc | `create`: fixture mới, `origin_provider = active_provider = manual`, `live_coverage = none`. `update`: đổi trường của trận nhập tay; đổi giờ ghi `fixture_kickoff_changes` (`source = override`). `adopt`: chuyển fixture có nguồn gốc bị tắt sang `manual` |
| `release_lock` | trường được mở khóa | Nguồn lại được ghi trường đó |

1. Người đề xuất có `match.override.request`; người duyệt có `match.override.approve` và khác người đề xuất (DB CHECK). Tự duyệt → 403 `MATCH_OVERRIDE_SELF_APPROVAL`.
2. Đề xuất chưa duyệt sau `match.override.pending_ttl_hours = 24` giờ → `expired`.
3. Áp override và ghi audit trong cùng transaction. Duyệt lại cùng Idempotency-Key trả kết quả cũ; hai người duyệt đồng thời → một thành công, người sau nhận 409 `MATCH_OVERRIDE_NOT_PENDING`.
4. Trường bị khóa bởi override hoặc bởi xác nhận vẫn nhận dữ liệu nguồn vào `fixture_provider_states`; nguồn lệch giá trị khóa → case `override_divergence` (sau 72 giờ thì chỉ ghi, không mở case).
5. Trạng thái đích phải hợp lệ theo 14.4.2, sai → 409 `STATE_TRANSITION_INVALID`.
6. Trận nhập tay không có tỷ số trực tiếp. Kết quả của trận nhập tay vẫn qua xác nhận 14.3.7 với `outcome = no_source`, `cross_check_source` bắt buộc.

### 14.3.11. Nguồn dữ liệu, ghi nguồn và hiển thị

1. `teams.logo_asset_id` luôn NULL ở MVP. Không ảnh cầu thủ, không ảnh sân, không crest. Tên đội, giải lấy từ nguồn hoặc do vận hành nhập (trận nhập tay); tên tiếng Việt (`name_vi`) do vận hành nhập, không bắt buộc.
2. Chỉ lấy dữ kiện: lịch, giờ, trạng thái, tỷ số, bảng xếp hạng (DEC-003). Không lấy bài viết, ảnh, video, logo, mô tả, nhận định, odds, predictions hay thống kê độc quyền. Không cào website. Worker chỉ gọi host trong egress allowlist `match.provider.allowed_hosts = [api.football-data.org, v3.football.api-sports.io]` (03); host khác bị chặn ở mức mạng.
3. Ghi nguồn: khi `match.attribution.enabled = true`, MATCH-01 và MATCH-02 có dòng chân lấy từ `match.attribution.lines` theo `active_provider` của dữ liệu đang hiện; bảng xếp hạng ghi nguồn theo `standings.provider`. Giá trị khởi tạo:
   - `football_data`: "Dữ liệu bóng đá: football-data.org";
   - `api_football`: "Dữ liệu bóng đá: API-Football";
   - `manual`: "Dữ liệu do Hang MU nhập và đối chiếu với nguồn công khai".

   [XNBN X-07] Tech Lead xác nhận câu ghi nguồn bắt buộc của từng nguồn; câu được sửa bằng config, không cần phát hành.
4. Không gửi dữ liệu người dùng tới nguồn. API key nằm trong secret store, chỉ backend gọi nguồn.

### 14.3.12. Mock và payload ghi sẵn

1. `tools/mock_football` cài `FootballProvider`, chạy kịch bản YAML theo `Clock` inject, mốc `t+mm:ss`. Hành động: `set_status`, `set_score`, `move_kickoff`, `delete_fixture`, `change_external_id`, `set_quota`, `inject_error` (5xx, timeout, 429, `quota_body_error`, `token_error`, schema_drift). Chạy được ở vai trò `football_data` và `api_football` cùng lúc, mô phỏng giới hạn 10 lời gọi/phút và 100 lời gọi/ngày.
2. Kịch bản: SCN-01…12 (P-M §M.4) và SCN-13…21 (P-H §H.3), trừ kịch bản về diễn biến trận và VAR ([V1]); thêm SCN-22…36 ở bảng dưới.
3. Payload ghi sẵn: công cụ ghi chạy ở staging, lưu response thật của từng nguồn trong giới hạn ngân sách. Script scrub thay mọi tên đội, cầu thủ, sân, giải bằng tên hư cấu ("Đội A") và đánh lại ID trước khi commit vào `tests/fixtures/providers/{provider}/`. Contract test: payload → DTO so với golden file. Không commit payload chưa scrub.
4. Test hook và mock chỉ khởi tạo ở môi trường thuộc `qa.test_hooks.allowed_envs` (30_QA).

| SCN | Kịch bản | Kiểm tra |
| --- | --- | --- |
| SCN-22 | api_football lỗi 360 s giữa trận rồi hồi phục | Chuyển `active_provider = football_data` ở giây 300; quay lại `api_football` sau 360 s khỏe |
| SCN-23 | Hai nguồn lệch `regular_time` | `disputed`, đề xuất không điền sẵn, không có `fixture.result_final` tới khi xác nhận có `cross_check_source` |
| SCN-24 | [V1] VAR hủy bàn | Không chạy ở MVP |
| SCN-25 | Fixture biến mất khỏi lịch của nguồn gốc 2 lần + fixture mới cùng cặp đấu | Case `relink_candidate`; re-link giữ `fixture_id` |
| SCN-26 | Trận giao hữu | `prediction_eligible = false`, không phòng, không poll trực tiếp |
| SCN-27 | Không dùng (APR-002) | — |
| SCN-28 | football_data 429 kèm `X-RequestCounter-Reset: 30` | Không gọi lại trước 30 s |
| SCN-29 | Bỏ dở rồi đá lại từ đầu | `play_attempt = 2`, tỷ số lượt 1 ẩn |
| SCN-30 | Cúp chỉ có ở api_football | `outcome = single_source`, xác nhận bắt buộc `cross_check_source` |
| SCN-31 | api_football trả 200 với `errors.requests` giữa trận | Hết quota tới 00:00 UTC; hiển thị chuyển sang football_data hoặc `live_coverage = none`; case `source_quota_exhausted` |
| SCN-32 | api_football còn 40 lời gọi (sau dự trữ) khi trận còn tối đa 120 phút | Chu kỳ giãn thành 180 s; không vượt trần; lịch và bảng xếp hạng bị bỏ lượt |
| SCN-33 | football_data `PAUSED` sau `live_1h`, sau `live_2h`, sau `live_et` | `halftime`, `break_et`, `break_pen` |
| SCN-34 | Một nguồn báo `CANCELLED` | Fixture giữ status; case `status_confirmation`; xác nhận → `cancelled` |
| SCN-35 | Trận nhập tay: tạo (4-eyes), xác nhận kết quả | `origin_provider = manual`; không có lời gọi API; xác nhận thiếu `cross_check_source` → 422 |
| SCN-36 | Payload có `crest`, `logo`, `photo` | Không có trong DTO, DB, API |

### 14.3.13. Người dưới 18 tuổi

Chương 22 sở hữu mọi quy tắc cho người dưới 18 tuổi. MATCH chỉ làm phần sau:
1. Ma trận 22.5 không hạn chế việc đọc dữ liệu trận theo nhóm tuổi. Bảng MATCH không chứa nội dung người dùng tạo, nên không có nhãn `adults_only`.
2. Khi `minr.playtime.scope = whole_app` (mặc định, X-13), mọi endpoint người dùng của 14.6 thuộc phạm vi tính thời gian chơi. Tài khoản đã hết giờ nhận `403 MINR_PLAYTIME_EXCEEDED` từ middleware của chương 22; kênh `fixture:{id}` đóng mã `4403` với lý do `playtime_exceeded` (HM-MINR-307). Khi `minr.playtime.scope = game_screens`, MATCH-01 và MATCH-02 không thuộc phạm vi; thẻ dự đoán trong MATCH-02 theo 15_PRED.
3. Analytics của 14.8 theo 21_ANL: không ghi cho người dưới 16 tuổi; người 16–17 tuổi chỉ ghi khi chính họ đồng ý (22.5).

## 14.4. Trạng thái

### 14.4.1. Trạng thái chuẩn hóa

| `status` | `status_group` | Chip (`match.status.<status>`) | Kết quả chính thức |
| --- | --- | --- | --- |
| `scheduled` | upcoming | "Sắp diễn ra" | — |
| `time_tbd` | upcoming | "Chưa có giờ" | — |
| `delayed` | upcoming | "Lùi giờ" | — |
| `live_1h`, `live_2h` | live | "TRỰC TIẾP" | — |
| `halftime` | halftime | "Nghỉ giữa hiệp" | — |
| `break_et` | live | "Chờ hiệp phụ" | `regular_time` cố định từ đây |
| `live_et` | live | "Hiệp phụ" | — |
| `break_pen`, `penalties` | live | "Luân lưu" | — |
| `finished` | finished | "Kết thúc" | Có, sau xác nhận |
| `finished_aet` | finished | "Kết thúc · Sau hiệp phụ" | Có, sau xác nhận |
| `finished_pen` | finished | "Kết thúc · Luân lưu" | Có, sau xác nhận |
| `suspended` | interrupted | "Tạm dừng" | — |
| `abandoned` | abandoned | "Bỏ dở" | — |
| `awarded` | finished | "Xử thắng" | Không phải kết quả thi đấu, không xác nhận tỷ số |
| `postponed` | postponed | "Hoãn" | — |
| `cancelled` | cancelled | "Hủy" | — |
| `awaiting_update` | unknown | "Đang chờ cập nhật" | — |
| `unknown` | unknown | "Đang chờ cập nhật" | — |

Nhóm `finished` mà `result_status IN (provisional, disputed)` hiện thêm chip "Chờ xác nhận kết quả" (HM-MATCH-729). `unknown` luôn kèm alert ngay. Ở MVP không nguồn nào ánh xạ tới `awaiting_update`; giá trị giữ trong tập để không đổi schema, alert khi kéo dài quá `match.alert.awaiting_update_minutes = 30`. Cả hai hiển thị dữ liệu cuối kèm cảnh báo chậm và không bao giờ được coi là kết thúc.

### 14.4.2. Chuyển tiếp hợp lệ (áp cho dữ liệu nguồn, xác nhận và override `status`)

| Từ | Đến |
| --- | --- |
| `scheduled`, `time_tbd`, `delayed` | lẫn nhau; `live_1h`; `postponed`; `cancelled`; `awarded`; `abandoned` |
| `live_1h` | `halftime`, `suspended`, `abandoned` |
| `halftime` | `live_2h`, `suspended`, `abandoned` |
| `live_2h` | `finished`, `break_et`, `break_pen`, `suspended`, `abandoned` |
| `break_et` → `live_et` → `break_pen` → `penalties` | bước kế; `live_et` → `finished_aet`; `penalties` → `finished_pen`; mọi bước → `suspended`, `abandoned` |
| `suspended` | trạng thái live trước đó, `abandoned`, `postponed` |
| `abandoned` | chỉ sau `abandon_resolution`: `resume` → trạng thái live/cuối; `replay` → `scheduled`, `time_tbd` |
| `postponed` | `scheduled`, `time_tbd` (lịch mới, `play_attempt + 1`), `cancelled` |
| `finished*` | chỉ qua xác nhận kết quả (đổi giữa các trạng thái cuối) hoặc override (`awarded`, `cancelled`, trạng thái cuối khác) |
| `awarded`, `cancelled` | chỉ qua override |
| mọi trạng thái | `awaiting_update`, `unknown`, và quay lại trạng thái hợp lệ kế tiếp |

Bước nhảy cùng hướng tiến (ví dụ `scheduled` → `finished` khi nguồn trễ bỏ qua cả trận) được chấp nhận. Chuyển lùi hoặc không có trong bảng từ nguồn → bỏ qua, metric `match_invalid_transition_total`, case `invalid_transition`; từ override → 409 `STATE_TRANSITION_INVALID`. Mỗi chuyển ghi `fixture_status_history`. Chuyển tới `postponed`, `cancelled`, `awarded` từ nguồn API theo 14.3.7 mục 9.

### 14.4.3. Bảng ánh xạ nguồn

**football-data.org v4** (ASM-249, xác nhận bằng payload ghi sẵn trước closed beta). Map theo `status`, kèm trạng thái trước đó của fixture khi cần:

| `status` | → status |
| --- | --- |
| `SCHEDULED` | `time_tbd` (`kickoff_confirmed = false`) |
| `TIMED` | `scheduled` (`kickoff_confirmed = true`) |
| `IN_PLAY`, `LIVE` | trước đó `halftime` → `live_2h`; trước đó là một trạng thái live → giữ; trước đó `suspended` → trạng thái live trước khi tạm dừng; còn lại → `live_1h` |
| `PAUSED` | trước đó `live_2h` → `break_et`; trước đó `live_et` → `break_pen`; còn lại → `halftime` |
| `EXTRA_TIME` | `live_et` |
| `PENALTY_SHOOTOUT` | `penalties` |
| `FINISHED` | theo `score.duration`: `REGULAR` → `finished`; `EXTRA_TIME` → `finished_aet`; `PENALTY_SHOOTOUT` → `finished_pen`; thiếu hoặc giá trị lạ → `finished` kèm `score_issue` |
| `SUSPENDED` | `suspended` |
| `POSTPONED` | `postponed` (chờ xác nhận, 14.3.7 mục 9) |
| `CANCELLED` | `cancelled` (chờ xác nhận) |
| `AWARDED` | `awarded` (chờ xác nhận) |
| khác | `unknown` |

Tỷ số football-data.org:
- `regular_time` = `score.regularTime` khi `score.duration ≠ REGULAR`, ngược lại `score.fullTime` (DEC-025);
- `extra_time` = `score.extraTime`; `penalties` = `score.penalties`; `current` = `score.fullTime` (khi trận diễn ra là tỷ số hiện tại, có độ trễ);
- `minute`, `stoppage_minute` = `minute`, `injuryTime` nếu payload có;
- kiểm nhất quán khi trạng thái cuối: `duration = EXTRA_TIME` thì `fullTime = regularTime + extraTime`; `duration = PENALTY_SHOOTOUT` thì `fullTime` bằng `regularTime + extraTime` hoặc bằng `regularTime + extraTime + penalties` (ASM-249); `duration ≠ REGULAR` mà thiếu `regularTime` → sai. Sai → `score_issue`.

**API-Football v3** (ASM-240, xác nhận bằng payload ghi sẵn trước closed beta). Map theo `fixture.status.short`:

| status.short | → status | | status.short | → status |
| --- | --- | --- | --- | --- |
| TBD | `time_tbd` | | FT / AET / PEN | `finished` / `finished_aet` / `finished_pen` |
| NS | `scheduled` | | SUSP, INT | `suspended` |
| 1H / HT / 2H | `live_1h` / `halftime` / `live_2h` | | ABD | `abandoned` |
| ET, BT | `live_et` | | AWD, WO | `awarded` (chờ xác nhận) |
| P | `penalties` | | PST / CANC | `postponed` / `cancelled` (chờ xác nhận) |
| LIVE | giữ trạng thái live trước đó, chưa có thì `live_1h` | | khác | `unknown` |

Tỷ số API-Football:
- `regular_time` = `score.fulltime`; `extra_time` = `score.extratime`; `penalties` = `score.penalty`; `current` = `goals`;
- `minute` = `fixture.status.elapsed`; `stoppage_minute` = `fixture.status.extra` nếu có;
- kiểm nhất quán: `finished` thì `goals = fulltime`; `finished_aet`, `finished_pen` thì `goals = fulltime + extratime`. Sai → `score_issue`.

**Bảng xếp hạng.** football-data.org: `standings[]` có `type = TOTAL`; mỗi dòng `position`, `team`, `playedGames`, `won`, `draw`, `lost`, `goalsFor`, `goalsAgainst`, `points`; `group` (null → `''`). API-Football: `league.standings[][]`; mỗi dòng `rank`, `team`, `all.played`, `all.win`, `all.draw`, `all.lose`, `all.goals.for`, `all.goals.against`, `points`, `group`.

### 14.4.4. Override

`pending` → `approved` → `applied`; `pending` → `rejected` | `expired` | `cancelled` (người đề xuất hủy). `approved` và `applied` xảy ra trong cùng transaction; áp lỗi thì rollback về `pending` và trả lỗi. Thao tác lên đề xuất không ở `pending` → 409 `MATCH_OVERRIDE_NOT_PENDING`.

## 14.5. Màn hình

| ID | Mục đích, thành phần | Trạng thái | Hành động → API |
| --- | --- | --- | --- |
| MATCH-01 Lịch & kết quả (segment đầu của tab Match) | Một danh sách theo ngày (giờ thiết bị), tự cuộn tới "Hôm nay"; hàng: hai đội (tên, không logo), giờ HH:mm hoặc tỷ số, giải, chip trạng thái, chip "Chờ xác nhận kết quả", nhãn "Giao hữu"; trận hoãn/hủy ở ngày gốc theo HM-MATCH-103; chip lọc giải; dòng ghi nguồn | L skeleton; E "Chưa có lịch thi đấu từ nguồn dữ liệu"; Er + Thử lại; Off: cache + "Cập nhật lúc"; ST banner `match.data.stale`; hết giờ chơi (22): MINR-03 | Cuộn hai chiều → `GET /fixtures` (cursor); chạm hàng → MATCH-02 |
| MATCH-02 Chi tiết trận | Header: giải, vòng, hai đội, tỷ số (tabular numerals), chip, phút "45+2'" nếu nguồn có, giờ + "Giờ theo thiết bị (GMT{offset})", sân nếu có, "Cập nhật lúc HH:mm", nhãn "Tỷ số có thể trễ" khi trận diễn ra; "Chưa có cập nhật trực tiếp" khi `live_data_unavailable`; dòng "Hết 90 phút: h–a · Hiệp phụ: h–a · Luân lưu: h–a" khi có hiệp phụ; chip "Chờ xác nhận kết quả"; thẻ dự đoán (15_PRED) chỉ khi `prediction_eligible`; lối vào Match Room khi phòng mở (13_CHAT); tab Bảng xếp hạng (hàng của hai đội được tô); dòng ghi nguồn | L; PD → NAV-06 (`common.denied.generic`); tab rỗng "Chưa có dữ liệu"; ST; Off; H5 hoãn/hủy: không đếm ngược, không CTA dự đoán | `GET /fixtures/{id}`, `GET /competitions/{id}/standings`; WS `fixture:{id}` |
| NAV-02 Match widget (thuộc 01) | Dữ liệu trạng thái H1–H6 | — | `GET /fixtures/featured` |
| ADM-11 Dữ liệu trận, job (UI ở 19_ADM) | Danh sách fixture: nguồn đang hiển thị, độ tươi từng nguồn, trạng thái đối soát, case mở; màn xác nhận kết quả (giá trị từng nguồn, đề xuất điền sẵn khi `agreed`, ô `cross_check_source`); xác nhận trạng thái; quota từng nguồn hôm nay; chi tiết truy vết (AC 30); tạo/duyệt override, gồm trận nhập tay; chuyển nguồn tay; đồng bộ lại; liên kết đội/giải; DLQ | Nút duyệt ẩn với người đề xuất, server vẫn kiểm | Endpoint admin 14.6 |

Widget và màn chỉ render dữ liệu từ API, không tự sinh đội, giờ hay tỷ số.

## 14.6. API và realtime

Prefix `/api/v1`. Quy ước lỗi, phân trang, rate limit theo 03. Mọi GET hỗ trợ `If-None-Match` → 304. Fixture không tồn tại → 404 `NOT_FOUND` (thông điệp chung). Người dưới 18 tuổi hết giờ chơi → `403 MINR_PLAYTIME_EXCEEDED` theo 14.3.13.

| Method, path | Quyền | Request chính | Response chính | Lỗi | Idem | RL |
| --- | --- | --- | --- | --- | --- | --- |
| GET /fixtures | user | `from`, `to` (khoảng ≤ `match.api.list_max_range_days = 92`), `status_group`, `competition_id`, `cursor` | `items[]` {id, competition, home, away, kickoff_at, kickoff_confirmed, kickoff_date_local, kickoff_tz, status, status_group, score.current, result_status, is_official, prediction_eligible, live_coverage, live_data_unavailable, data_updated_at, stale} | 422 `VALIDATION_FAILED`; 403 `MINR_PLAYTIME_EXCEEDED` | — | read |
| GET /fixtures/featured | user | — | `mode` (`live`, `recent`, `next`, `none`), `fixture`, `last_result` theo ưu tiên live → kết thúc trong `home.post_match_window_hours = 12` → kế tiếp → không có | 403 `MINR_PLAYTIME_EXCEEDED` | — | read |
| GET /fixtures/{id} | user | — | Như item + venue, round, minute, stoppage_minute, score {current, regular_time, extra_time, penalties}, result {home, away, revision} khi `final`/`corrected`, play_attempt, tabs[], active_provider_display, attribution, score_may_be_delayed (true khi nhóm live) | 404; 403 `MINR_PLAYTIME_EXCEEDED` | — | read |
| GET /competitions/{id}/standings | user | `season_id` (mặc định mùa hiện hành) | rows {group_name, rank, team, played, won, drawn, lost, goals_for, goals_against, points}, `as_of`, `attribution`; 404 khi `standings` không có trong `match.rights.display` | 404; 403 `MINR_PLAYTIME_EXCEEDED` | — | read |

Admin (audience `admin`, MFA, lệnh ghi bắt buộc `Idempotency-Key` + `reason_code`, audit; RL lớp admin của 03):

| Method, path | Permission | Mục đích | Lỗi riêng |
| --- | --- | --- | --- |
| GET /admin/match/fixtures | `match.read` | Danh sách ADM-11, lọc theo `sync_state`, case, ngày, `result_status` | — |
| GET /admin/match/fixtures/{id}/trace | `match.read` | AC 30: link nguồn, `fixture_provider_states`, status history, kickoff changes, reconciliations, người xác nhận và `cross_check_source`, raw payload refs còn hạn | — |
| POST /admin/match/fixtures/{id}/confirm-result | `match.result.confirm` | Xác nhận kết quả 14.3.7 mục 4: `final_status`, `regular_time`, `extra_time`, `penalties`, `reconciliation_id`, `cross_check_source`, `note` | 409 `MATCH_RESULT_NOT_READY`; 409 `MATCH_RESULT_PROPOSAL_STALE`; 409 `MATCH_RESULT_ALREADY_FINAL`; 422 `MATCH_CROSS_CHECK_REQUIRED`; 409 `STATE_TRANSITION_INVALID` |
| POST /admin/match/fixtures/{id}/confirm-status | `match.result.confirm` | Xác nhận hoặc từ chối trạng thái chờ (14.3.7 mục 9): `decision` (`accept`, `reject`), `cross_check_source`, `note` | 409 không có case `status_confirmation` mở; 422 `MATCH_CROSS_CHECK_REQUIRED` |
| POST /admin/match/fixtures/{id}/resync | `match.ops` | Xếp job `get_fixture` cho mọi nguồn API có liên kết; api_football dùng phần dự trữ ngày | 429 `MATCH_PROVIDER_QUOTA_EXHAUSTED` khi hết ngân sách kể cả dự trữ |
| POST /admin/match/fixtures/{id}/active-provider | `match.ops` | Chuyển nguồn hiển thị (14.3.4 mục 7) | 409 nguồn không có link |
| GET /admin/match/provider-usage | `match.read` | Lời gọi và quota còn lại của từng nguồn: phút hiện tại, ngày UTC hiện tại, 30 ngày gần nhất | — |
| GET, POST /admin/match/entity-links | `match.read`; `match.ops` | Liên kết đội/giải giữa các nguồn | 409 `MATCH_RELINK_CONFLICT` |
| GET /admin/match/cases; POST /admin/match/cases/{id}/resolve | `match.read`; `match.ops` | Hàng đợi case vận hành. Case `result_confirmation`, `status_confirmation` chỉ đóng qua confirm-result, confirm-status | 409 case đã đóng; 409 case phải đóng bằng xác nhận |
| GET, POST /admin/match/overrides | `match.read`; `match.override.request` | Liệt kê; tạo đề xuất 14.3.10 | 422 payload sai; 409 `STATE_TRANSITION_INVALID`; 409 `MATCH_RESULT_NOT_CONFIRMED` |
| POST /admin/match/overrides/{id}/approve, /reject, /cancel | `match.override.approve`; `match.override.approve`; người đề xuất | Duyệt (áp ngay), từ chối, hủy | 403 `MATCH_OVERRIDE_SELF_APPROVAL`; 409 `MATCH_OVERRIDE_NOT_PENDING` |

Đổi config `match.*` qua `POST /admin/config/changes` của 19_ADM. MATCH cung cấp validator: `match.settle.auto_enabled` khác `false` → 409 `MATCH_SETTLE_GATE_NOT_MET`; tham số polling làm ước tính 14.3.3 vượt ngân sách → 409 `MATCH_POLL_BUDGET_EXCEEDED`.

WebSocket kênh `fixture:{id}` (người dùng đã đăng nhập; kiểm quyền và giờ chơi (22) khi subscribe; không replay: reconnect thì gọi lại REST):

| Frame | Data | Khi phát |
| --- | --- | --- |
| `fixture.updated` | `seq`, status, status_group, minute, stoppage_minute, score, kickoff_at, result_status, `data_updated_at`, `stale`, `live_coverage`, `active_provider_display` | Sau commit mỗi thay đổi, khi cờ stale đổi, khi đổi nguồn hiển thị, khi kết quả được xác nhận |

Không có frame sự kiện trận ở MVP (14.3.6). Frame live publish trực tiếp sau commit, không qua outbox (03). Tài khoản hết giờ chơi bị đóng kênh mã `4403`, lý do `playtime_exceeded`.

## 14.7. Dữ liệu

Quy ước DDL theo 03 (UUIDv7, `timestamptz`, `text` + CHECK, `version`). MATCH sở hữu các bảng dưới; không bảng nào chứa dữ liệu cá nhân của người dùng (người xác nhận là `staff_id`).

```sql
CREATE TABLE competitions (
  id uuid PRIMARY KEY, name text NOT NULL, short_name text, name_vi text,
  category text NOT NULL DEFAULT 'unclassified'
    CHECK (category IN ('league','cup','super_cup','friendly','unclassified')),
  is_official boolean GENERATED ALWAYS AS (category IN ('league','cup','super_cup')) STORED,
  primary_source text NOT NULL CHECK (primary_source IN ('football_data','api_football','manual','mock')),
  standings_source text CHECK (standings_source IN ('football_data','api_football','mock')),
  has_standings boolean GENERATED ALWAYS AS (standings_source IS NOT NULL) STORED,
  default_timezone text NOT NULL,
  version integer NOT NULL DEFAULT 1, created_at timestamptz NOT NULL, updated_at timestamptz NOT NULL);
CREATE TABLE seasons (
  id uuid PRIMARY KEY, competition_id uuid NOT NULL REFERENCES competitions(id),
  name text NOT NULL, starts_on date, ends_on date, is_current boolean NOT NULL DEFAULT false);
CREATE UNIQUE INDEX uq_season_current ON seasons (competition_id) WHERE is_current;
CREATE TABLE teams (
  id uuid PRIMARY KEY, name text NOT NULL, short_name text, name_vi text,
  is_covered boolean NOT NULL DEFAULT false,
  logo_asset_id uuid CHECK (logo_asset_id IS NULL),          -- DEC-011: luôn NULL ở MVP
  created_at timestamptz NOT NULL, updated_at timestamptz NOT NULL);
CREATE TABLE provider_entity_links (
  provider text NOT NULL CHECK (provider IN ('football_data','api_football','mock')),
  entity_type text NOT NULL CHECK (entity_type IN ('team','competition','season')),
  external_id text NOT NULL, entity_id uuid NOT NULL,
  status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','superseded')),
  created_by uuid, created_at timestamptz NOT NULL);
CREATE UNIQUE INDEX uq_entity_link_ext ON provider_entity_links (provider, entity_type, external_id) WHERE status='active';
CREATE UNIQUE INDEX uq_entity_link_int ON provider_entity_links (provider, entity_type, entity_id) WHERE status='active';
CREATE TABLE fixtures (
  id uuid PRIMARY KEY,
  competition_id uuid NOT NULL REFERENCES competitions(id), season_id uuid REFERENCES seasons(id),
  round_name text, home_team_id uuid NOT NULL REFERENCES teams(id), away_team_id uuid NOT NULL REFERENCES teams(id),
  kickoff_at timestamptz, kickoff_confirmed boolean NOT NULL DEFAULT false,
  kickoff_date_local date, kickoff_tz text NOT NULL, venue_name text,
  status text NOT NULL CHECK (status IN ('scheduled','time_tbd','delayed','live_1h','halftime','live_2h',
    'break_et','live_et','break_pen','penalties','finished','finished_aet','finished_pen','suspended',
    'abandoned','awarded','postponed','cancelled','awaiting_update','unknown')),
  status_group text NOT NULL CHECK (status_group IN ('upcoming','live','halftime','finished','interrupted',
    'abandoned','postponed','cancelled','unknown')),
  status_raw text, minute smallint, stoppage_minute smallint,
  score_home smallint, score_away smallint,
  regular_time_home smallint, regular_time_away smallint,
  extra_time_home smallint, extra_time_away smallint, penalties_home smallint, penalties_away smallint,
  result_home smallint CHECK (result_home BETWEEN 0 AND 99), result_away smallint CHECK (result_away BETWEEN 0 AND 99),
  result_status text NOT NULL DEFAULT 'none'
    CHECK (result_status IN ('none','provisional','disputed','final','corrected')),
  result_revision integer NOT NULL DEFAULT 0,
  result_source text CHECK (result_source IN ('operator_confirmed','override')),
  result_confirmed_by uuid, result_confirmed_at timestamptz, cross_check_source text,
  confirmed_reconciliation_id uuid,
  final_status_at timestamptz, result_final_at timestamptz,
  play_attempt smallint NOT NULL DEFAULT 1, abandoned_at timestamptz,
  abandon_resolution text CHECK (abandon_resolution IN ('resume','replay')),
  origin_provider text NOT NULL CHECK (origin_provider IN ('football_data','api_football','manual','mock')),
  active_provider text NOT NULL CHECK (active_provider IN ('football_data','api_football','manual','mock')),
  failover_locked boolean NOT NULL DEFAULT false,
  live_coverage text NOT NULL DEFAULT 'none' CHECK (live_coverage IN ('live','none')),
  locked_fields text[] NOT NULL DEFAULT '{}',
  prediction_eligible boolean NOT NULL DEFAULT false,
  rt_seq bigint NOT NULL DEFAULT 0,
  provider_updated_at timestamptz, data_updated_at timestamptz,
  version integer NOT NULL DEFAULT 1, created_at timestamptz NOT NULL, updated_at timestamptz NOT NULL,
  CHECK (home_team_id <> away_team_id),
  CHECK (result_status IN ('none','provisional','disputed') OR (result_home IS NOT NULL AND result_away IS NOT NULL)),
  CHECK (result_status NOT IN ('final','corrected') OR result_confirmed_by IS NOT NULL));   -- DEC-025: không có kết quả không người xác nhận
CREATE INDEX ix_fixtures_kickoff ON fixtures (kickoff_at, id);
CREATE INDEX ix_fixtures_live ON fixtures (status_group) WHERE status_group IN ('live','halftime','interrupted','unknown');
CREATE INDEX ix_fixtures_unconfirmed ON fixtures (final_status_at) WHERE result_status IN ('provisional','disputed');
CREATE TABLE provider_fixture_links (
  id uuid PRIMARY KEY, fixture_id uuid NOT NULL REFERENCES fixtures(id),
  provider text NOT NULL CHECK (provider IN ('football_data','api_football','mock')), external_id text NOT NULL,
  status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','superseded','deleted')),
  linked_by text NOT NULL CHECK (linked_by IN ('system','override')), override_id uuid,
  created_at timestamptz NOT NULL, ended_at timestamptz,
  UNIQUE (provider, external_id));                                   -- AC 26
CREATE UNIQUE INDEX uq_fixture_link_active ON provider_fixture_links (fixture_id, provider) WHERE status='active';
CREATE TABLE fixture_provider_states (                               -- bản chuẩn hóa mới nhất của từng nguồn
  fixture_id uuid NOT NULL REFERENCES fixtures(id), provider text NOT NULL,
  status text, status_raw text, score jsonb, score_issue text, minute smallint, stoppage_minute smallint,
  provider_updated_at timestamptz, last_success_at timestamptz, last_error_at timestamptz,
  last_error_code text, consecutive_failures integer NOT NULL DEFAULT 0, payload_hash text,
  PRIMARY KEY (fixture_id, provider));
-- [V1] fixture_events, fixture_lineups: không có ở MVP (14.3.6, CR-241)
CREATE TABLE standings (
  competition_id uuid NOT NULL REFERENCES competitions(id), season_id uuid NOT NULL REFERENCES seasons(id),
  group_name text NOT NULL DEFAULT '', team_id uuid NOT NULL REFERENCES teams(id),
  rank smallint NOT NULL, played smallint NOT NULL, won smallint NOT NULL, drawn smallint NOT NULL,
  lost smallint NOT NULL, goals_for smallint NOT NULL, goals_against smallint NOT NULL, points smallint NOT NULL,
  provider text NOT NULL CHECK (provider IN ('football_data','api_football','mock')), as_of timestamptz NOT NULL,
  PRIMARY KEY (competition_id, season_id, group_name, team_id));
CREATE TABLE fixture_kickoff_changes (
  id uuid PRIMARY KEY, fixture_id uuid NOT NULL REFERENCES fixtures(id),
  old_kickoff_at timestamptz, new_kickoff_at timestamptz, detected_at timestamptz NOT NULL,
  provider_updated_at timestamptz, source text NOT NULL CHECK (source IN ('provider','override')));
CREATE TABLE fixture_status_history (
  id uuid PRIMARY KEY, fixture_id uuid NOT NULL REFERENCES fixtures(id),
  from_status text, to_status text NOT NULL, provider text, provider_updated_at timestamptz,
  detected_at timestamptz NOT NULL, override_id uuid, confirmed_by uuid);
CREATE TABLE result_reconciliations (
  id uuid PRIMARY KEY, fixture_id uuid NOT NULL REFERENCES fixtures(id),
  kind text NOT NULL CHECK (kind IN ('settle','post_final')),
  source_scores jsonb NOT NULL,   -- {provider: {status, regular_time, extra_time, penalties, score_issue, provider_updated_at}}
  outcome text NOT NULL CHECK (outcome IN ('agreed','disagreed','single_source','score_issue','no_source')),
  proposed_status text, proposed_home smallint, proposed_away smallint,
  proposed_extra_time jsonb, proposed_penalties jsonb,
  had_extra_time boolean, result_revision integer,
  is_current boolean NOT NULL DEFAULT true, created_at timestamptz NOT NULL,
  CHECK (outcome = 'agreed' OR (proposed_home IS NULL AND proposed_away IS NULL)));
CREATE UNIQUE INDEX uq_recon_current ON result_reconciliations (fixture_id, kind) WHERE is_current;
CREATE TABLE match_ops_cases (
  id uuid PRIMARY KEY, fixture_id uuid REFERENCES fixtures(id), competition_id uuid REFERENCES competitions(id),
  type text NOT NULL CHECK (type IN ('unknown_status','invalid_transition','result_confirmation','status_confirmation',
    'post_final_change','relink_candidate','crossmatch_ambiguous','abandoned_pending','unclassified_competition',
    'schema_drift','override_divergence','source_quota_exhausted')),
  priority smallint NOT NULL, status text NOT NULL DEFAULT 'open' CHECK (status IN ('open','resolved')),
  details jsonb NOT NULL, created_at timestamptz NOT NULL, resolved_at timestamptz, resolved_by uuid);
CREATE UNIQUE INDEX uq_case_open ON match_ops_cases (fixture_id, type) WHERE status='open';
CREATE TABLE match_overrides (
  id uuid PRIMARY KEY, fixture_id uuid REFERENCES fixtures(id), competition_id uuid REFERENCES competitions(id),
  type text NOT NULL CHECK (type IN ('result','status','abandon_resolution','relink','competition_category',
    'manual_fixture','release_lock')),
  payload jsonb NOT NULL, reason_code text NOT NULL, note text,
  status text NOT NULL DEFAULT 'pending'
    CHECK (status IN ('pending','approved','applied','rejected','expired','cancelled')),
  requested_by uuid NOT NULL, requested_at timestamptz NOT NULL,
  decided_by uuid, decided_at timestamptz, applied_at timestamptz, expires_at timestamptz NOT NULL,
  CHECK (decided_by IS NULL OR decided_by <> requested_by));
CREATE UNIQUE INDEX uq_override_pending ON match_overrides (fixture_id, type) WHERE status='pending';
CREATE TABLE provider_call_usage (                                   -- bản lưu theo ngày UTC; bộ đếm thời gian thực ở Redis
  provider text NOT NULL CHECK (provider IN ('football_data','api_football')),
  day_utc date NOT NULL, calls integer NOT NULL DEFAULT 0, remaining_reported integer,
  quota_exhausted_at timestamptz, updated_at timestamptz NOT NULL,
  PRIMARY KEY (provider, day_utc));
CREATE TABLE provider_raw_payloads (
  id uuid PRIMARY KEY, provider text NOT NULL, resource text NOT NULL, external_id text,
  payload_hash text NOT NULL, payload jsonb NOT NULL, fetched_at timestamptz NOT NULL,
  UNIQUE (provider, resource, external_id, payload_hash));
CREATE INDEX ix_raw_fetched ON provider_raw_payloads (fetched_at);
```

`provider_raw_payloads.payload` lưu sau khi adapter đã bỏ trường URL ảnh (HM-MATCH-725).

| Bảng | Lưu giữ |
| --- | --- |
| `provider_raw_payloads` | Chỉ ghi khi hash đổi; xóa theo lô sau `match.raw_payload.retention_days = 30` |
| `fixtures`, `standings`, lịch sử trạng thái/giờ | Giữ lâu dài cho lịch sử, leaderboard, AI (ASM-244) |
| `provider_call_usage` | `match.provider.usage_retention_days = 90` ngày |
| `result_reconciliations`, `match_overrides`, `match_ops_cases` | Giữ cùng thời hạn audit (19_ADM) |

Cache Redis: `fixture:{id}`, `fixtures:{filter_hash}`; TTL `cache.fixture.live_ttl_seconds = 10` khi live, `cache.fixture.idle_ttl_seconds = 600` khi khác; xóa khi `fixture.updated`. Bộ đếm ngân sách: `match:budget:football_data:{minute}`, `match:budget:api_football:{day_utc}` (tăng nguyên tử trước mỗi lời gọi).

## 14.8. Sự kiện miền, thông báo, analytics

Outbox (giao at-least-once, consumer idempotent theo 03):

| Event | Consumer | Payload | dedupe_key |
| --- | --- | --- | --- |
| `fixture.updated` | PRED (mở, khóa, void, deadline), CHAT (phòng), RT, cache, AI cache | fixture_id, changes[] (`status`, `kickoff_changed`, `score`, `eligibility`, `result_status`), status, kickoff_at, kickoff_confirmed, play_attempt | `fixture:{fixture_id}:{version}` |
| `fixture.result_final` | PRED (chấm), CHAT | fixture_id, result_revision (1), result_home, result_away, had_extra_time, final_status, confirmed_at | `fixture.result:{fixture_id}:{result_revision}` |
| `fixture.result_corrected` | PRED (chấm lại hoặc case review), CHAT | fixture_id, result_revision, result_home, result_away, had_extra_time, final_status, corrected_at, override_id | `fixture.result:{fixture_id}:{result_revision}` |
| `fixture.result_disputed` | ADM dashboard, PRED (hiện "Đang chờ xác nhận kết quả") | fixture_id, reconciliation_id, outcome | `fixture.disputed:{fixture_id}:{reconciliation_id}` |
| `fixture.abandon_resolved` | PRED | fixture_id, resolution, play_attempt | `fixture.abandon:{fixture_id}:{override_id}` |
| `fixture.relinked` | PRED, CHAT (chỉ ghi nhận) | fixture_id, provider, old_external_id, new_external_id | `fixture.relink:{fixture_id}:{override_id}` |

Không có `fixture.event_ingested` ở MVP (14.3.6).

Thông báo: MATCH không gửi thông báo cho người dùng ở MVP. Push sự kiện trận và đính chính bàn thắng là [V1] (17_NOTI). Thông báo đổi giờ, hoãn, void do 15_PRED gửi qua 17_NOTI.

Audit (bảng của 19_ADM): `match.result_confirmed`, `match.status_confirmed`, `match.status_rejected`, `match.override_requested`, `match.override_approved`, `match.override_rejected`, `match.override_applied`, `match.override_expired`, `match.active_provider_changed`, `match.resync_requested`, `match.entity_linked`, `match.case_resolved`.

Analytics (21_ANL): `fixture_list_viewed` {competition_filter}, `fixture_detail_viewed` {fixture_id, status_group, tab}. Chỉ ghi khi người dùng đồng ý analytics; không ghi cho người dưới 16 tuổi (14.3.13).

Metric vận hành (03): `match_provider_call_total{provider,resource,result}`, `match_provider_quota_remaining{provider,window}`, `match_provider_budget_ratio{provider}`, `match_poll_skipped_total{provider,phase}`, `match_freshness_seconds{fixture,provider}`, `match_failover_total`, `match_invalid_transition_total`, `match_unknown_status_total`, `match_reconciliation_total{outcome}`, `match_result_confirmation_lag_seconds` (từ `final_status_at` tới lúc xác nhận), `match_confirmed_differs_from_proposal_total`.

## 14.9. Cấu hình

Key "(mới)" chưa có trong P-B; "(đổi)" là giá trị đổi theo APR-002. Đổi qua admin config có audit, trong khoảng cho phép.

| Key | Giá trị | Đơn vị | Khoảng |
| --- | --- | --- | --- |
| `match.coverage.competition_policy` | all_official | enum | all_official |
| `match.coverage.team_external_ids` (đổi) | nhập khi triển khai, dạng {football_data, api_football} | map nguồn → id | bắt buộc |
| `match.history.seasons_back` | 1 | mùa | 0–3 |
| `match.rights.display` (đổi) | [fixtures, live, standings] | tập | tập con của {fixtures, live, standings} |
| `match.provider.football_data.enabled` (mới) | true | boolean | — |
| `match.provider.api_football.enabled` (mới) | true | boolean | — |
| `match.provider.football_data.minute_call_budget` (mới) | 8 | lời gọi/phút | 1–10 |
| `match.provider.api_football.daily_call_budget` (mới) | 100 | lời gọi/ngày UTC | 1–100 |
| `match.provider.api_football.daily_reserve_calls` (mới) | 5 | lời gọi | 0–20 |
| `match.provider.budget_alert_ratio` | 0.8 | tỷ lệ | 0.5–0.95 |
| `match.provider.allowed_hosts` (mới) | [api.football-data.org, v3.football.api-sports.io] | tập host | chỉ host của nguồn đã chốt ở DEC-003 |
| `match.provider.usage_retention_days` (mới) | 90 | ngày | 30–365 |
| `match.sync.lookback_days` / `match.sync.horizon_days` | 3 / 180 | ngày | 1–14 / 30–365 |
| `match.poll.schedule_interval_minutes` | 30 | phút | 10–59 |
| `match.poll.af_schedule_interval_hours` (mới) | 12 | giờ | 6–24 |
| `match.poll.prematch_window_hours` / `match.poll.prematch_interval_seconds` (đổi) | 24 / 900 | giờ / giây | 6–72 / 300–3600 |
| `match.poll.af_prematch_offset_minutes` (mới) | 60 | phút | 30–180 |
| `match.poll.live_lead_minutes` (đổi) | 5 | phút | 0–15 |
| `match.poll.fd_live_interval_seconds` (mới) | 60 | giây | 30–300 |
| `match.poll.af_live_interval_seconds` (mới) | 120 | giây | 60–600 |
| `match.poll.af_break_interval_seconds` (mới) | 300 | giây | 120–900 |
| `match.poll.live_max_duration_minutes` (đổi) | 180 | phút | 150–240 |
| `match.poll.suspended_live_minutes` | 60 | phút | 15–120 |
| `match.poll.postmatch_dense_hours` / `match.poll.postmatch_dense_interval_seconds` (đổi) | 6 / 600 | giờ / giây | 1–12 / 300–1800 |
| `match.poll.af_postmatch_offsets_minutes` (mới) | [30, 180] | phút | 1–3 mốc, mỗi mốc 10–720 |
| `match.poll.postmatch_sparse_interval_minutes` | 60 | phút | 15–240 |
| `match.poll.irregular_interval_minutes` | 15 | phút | 5–60 |
| `match.poll.standings_interval_minutes` | 360 | phút | 60–1440 |
| `match.poll.af_standings_run_at_local` (mới) | 05:00 | giờ Asia/Ho_Chi_Minh | 00:00–23:59 |
| `match.ingest.http_timeout_seconds` / `retry_base_seconds` / `max_attempts` | 8 / 2 / 5 | giây / giây / lần | 3–20 / 1–10 / 1–10 |
| `match.stale.live_threshold_seconds` (đổi) | 300 | giây | 180–900 |
| `match.stale.non_live_threshold_minutes` (đổi) | 90 | phút | 60–240 |
| `match.stale.daily_source_threshold_hours` (mới) | 26 | giờ | 13–48 |
| `match.failover.auto_enabled` | true | boolean | — |
| `match.failover.trigger_seconds` (đổi) | 300 | giây | 240–600 |
| `match.failover.failback_healthy_seconds` (đổi) | 360 | giây | 240–1800 |
| `match.settle.auto_enabled` (đổi) | false, cố định ở MVP | boolean | chỉ false |
| `match.confirm.min_after_kickoff_minutes` (mới) | 105 | phút | 95–180 |
| `match.confirm.open_after_kickoff_minutes` (mới) | 150 | phút | 120–360 |
| `match.crossmatch.kickoff_tolerance_hours` | 36 | giờ | 6–72 |
| `match.override.pending_ttl_hours` | 24 | giờ | 1–72 |
| `match.alert.awaiting_update_minutes` | 30 | phút | 10–120 |
| `match.alert.unclassified_competition_days` | 7 | ngày | 1–30 |
| `match.raw_payload.retention_days` | 30 | ngày | 7–30 |
| `match.display.fallback_timezone` | Asia/Ho_Chi_Minh | IANA | IANA hợp lệ |
| `match.attribution.enabled` | true | boolean | — |
| `match.attribution.lines` (mới) | {football_data: "Dữ liệu bóng đá: football-data.org", api_football: "Dữ liệu bóng đá: API-Football", manual: "Dữ liệu do Hang MU nhập và đối chiếu với nguồn công khai"} | map nguồn → chuỗi | ≤ 120 ký tự mỗi chuỗi |
| `match.api.list_max_range_days` | 92 | ngày | 7–366 |
| `cache.fixture.live_ttl_seconds` / `cache.fixture.idle_ttl_seconds` | 10 / 600 | giây | 5–30 / 60–3600 |

Key bỏ theo APR-002 (40_Phu_luc_Cau_hinh xóa khỏi registry): `match.provider.primary`, `match.provider.secondary`, `match.provider.tertiary`, `match.provider.primary.hourly_call_budget`, `match.provider.secondary.daily_call_budget`, `match.provider.trial_min_fixtures`, `match.provider.trial_min_extra_time_fixtures`, `match.poll.near_kickoff_minutes`, `match.poll.near_kickoff_interval_seconds`, `match.poll.live_change_interval_seconds`, `match.poll.live_detail_interval_seconds`, `match.poll.secondary_live_interval_seconds`, `match.event.missing_confirmations`, `match.var.link_window_minutes`, `match.settle.secondary_wait_minutes`, `match.reconcile.tertiary_enabled`, `match.reconcile.tertiary_run_at_local`, `match.reconcile.tertiary_lookback_days`, `match.attribution.line`.

Tham chiếu (định nghĩa ở chương khác): `pred.scoring.settle_delay_minutes = 10`, `pred.result.final_after_hours = 72`, `pred.result.pending_max_days = 14`, `pred.kickoff_change.notify_threshold_minutes = 15` (15_PRED); `home.post_match_window_hours = 12`, `ui.countdown.threshold_hours = 24` (01); `ai.tools.match_center.enabled` (16_AI); `minr.playtime.scope` (22). Secret: `FOOTBALL_DATA_TOKEN` (header `X-Auth-Token`), `API_FOOTBALL_KEY` (header `x-apisports-key`) (03).

## 14.10. Bảo mật, quyền riêng tư, chống lạm dụng

1. Client không bao giờ gọi nguồn; API key chỉ ở backend, xoay theo chính sách secret của 03; log che key.
2. Worker ingest chỉ ra Internet tới `match.provider.allowed_hosts` (egress allowlist, 03). Không có thành phần nào tải trang web để trích dữ liệu (HM-MATCH-727). `cross_check_source` chỉ là chuỗi lưu lại, hệ thống không truy cập.
3. Endpoint người dùng chỉ đọc, cần token scope `user`; scope `limited.suspended` không gọi được; giới hạn thời gian chơi theo 14.3.13.
4. Endpoint admin: audience `admin`, MFA, permission ở server; xác nhận kết quả và trạng thái cần `match.result.confirm`; 4-eyes cho mọi override (DB CHECK và kiểm ở service); audit trong cùng transaction.
5. Dữ liệu nguồn là dữ liệu không tin cậy: validate schema; text (tên đội, giải) escape khi hiển thị, giới hạn độ dài 200 ký tự, và được đánh dấu là dữ liệu (không phải chỉ thị) khi đưa vào tool AI (16_AI).
6. Không có dữ liệu cá nhân của người dùng trong bảng MATCH; analytics không chứa tỷ số dự đoán.
7. Chống lạm dụng: rate limit lớp `read`; `If-None-Match`; cache; danh sách fixture giới hạn khoảng ngày. Lượng truy cập của người dùng không bao giờ sinh lời gọi tới nguồn: mọi lời gọi chỉ do scheduler hoặc resync của admin.
8. Payload ghi sẵn trong repo đã scrub; công cụ ghi không chạy ở production.

## 14.11. Acceptance criteria và test case

| AC | Given / When / Then |
| --- | --- |
| AC-MATCH-01 | Given cùng (provider, external_id) được nhận 3 lần, trong đó 2 job chạy song song; When ingestion chạy; Then có đúng 1 fixture và 1 link, các lần sau là update |
| AC-MATCH-02 | Given fixture `postponed` hoặc `cancelled`; When mở NAV-02, MATCH-01, MATCH-02; Then chip "Hoãn"/"Hủy", không đếm ngược, không CTA dự đoán, giờ cũ gạch ngang hoặc "Chưa có giờ mới" |
| AC-MATCH-03 | Given `kickoff_at` = 2026-10-25T00:30:00Z và thiết bị ở Asia/Ho_Chi_Minh, Europe/London (trước và sau ngày đổi giờ), America/New_York; When hiển thị; Then giờ đúng theo tz database; mã client không có hằng offset (lint) |
| AC-MATCH-04 | Given fixture live `live_coverage = live` và nguồn đang hiển thị lỗi 301 s (nguồn kia cũng lỗi); When mở MATCH-02; Then dữ liệu cuối + "Cập nhật lúc HH:mm" + nhãn "Tỷ số có thể trễ" + banner chậm; không có tỷ số mới; ở 299 s chưa có banner |
| AC-MATCH-05 | Given một tỷ số, một kết quả đã xác nhận, một hàng xếp hạng đang hiển thị; When gọi `/admin/match/fixtures/{id}/trace`; Then trả nguồn, external_id, thời điểm đồng bộ; với kết quả thì thêm người xác nhận, `cross_check_source`, reconciliation |
| AC-MATCH-11 | Given payload football-data.org với mỗi `status` và API-Football với mỗi `status.short` của 14.4.3; When ánh xạ; Then đúng status; `FINISHED` theo `score.duration`; `POSTPONED`, `CANCELLED`, `AWARDED`, `PST`, `CANC`, `AWD`, `WO` chỉ mở `status_confirmation`; giá trị lạ → `unknown` + alert |
| AC-MATCH-12 | Given đã áp cập nhật của một nguồn có `provider_updated_at` T; When đến bản T−1 của cùng nguồn; Then bỏ qua, fixture không đổi |
| AC-MATCH-13 | Không còn dùng (APR-002: không có diễn biến trận ở MVP) |
| AC-MATCH-14 | Không còn dùng (APR-002) |
| AC-MATCH-15 | Given trận live, `active_provider = api_football`; When api_football 300 s không thành công và football_data khỏe; Then `active_provider = football_data`, alert thông tin, dòng ghi nguồn đổi; khi api_football khỏe 360 s thì quay lại |
| AC-MATCH-16 | Given `match.settle.auto_enabled = false`, hai nguồn báo FT với `regular_time` 2–1; When đủ 10 phút; Then `result_status = provisional`, case `result_confirmation` có đề xuất điền sẵn 2–1, không có `fixture.result_final`; When Match Data Operator xác nhận 2–1; Then `final`, revision 1, `result_source = operator_confirmed`, đúng một `fixture.result_final`; xác nhận ở 9 phút 59 giây → 409 `MATCH_RESULT_NOT_READY` |
| AC-MATCH-17 | Given hai nguồn báo 2–1 và 2–2; When đối soát; Then `disputed`, `fixture.result_disputed`, đề xuất không điền sẵn; xác nhận thiếu `cross_check_source` → 422 `MATCH_CROSS_CHECK_REQUIRED`; có `cross_check_source` → `final` |
| AC-MATCH-18 | Given override do A tạo; When A duyệt; Then 403 `MATCH_OVERRIDE_SELF_APPROVAL`, override vẫn `pending` |
| AC-MATCH-19 | Given kết quả 2–1 xác nhận lúc T; When api_football đổi sang 3–1 lúc T+5 giờ; Then kết quả không đổi, case `post_final_change` kèm 3–1; When A đề xuất override `result` 3–1 và B duyệt; Then revision 2, `corrected`, `fixture.result_corrected`; nguồn đổi lúc sau 72 giờ thì không mở case |
| AC-MATCH-20 | Given trận AET: football-data.org `duration = EXTRA_TIME`, `regularTime` 1–1, `extraTime` 1–0, `fullTime` 2–1; API-Football `fulltime` 1–1, `extratime` 1–0, `goals` 2–1; When đối soát; Then `agreed`, đề xuất `finished_aet` 1–1; nếu `fullTime ≠ regularTime + extraTime` thì `score_issue`, `disputed`, không điền sẵn |
| AC-MATCH-21 | Given trận của giải `friendly`; When hiển thị và gọi API; Then nhãn "Giao hữu", `prediction_eligible = false`, `is_official = false`, không có lời gọi pha Trực tiếp |
| AC-MATCH-22 | Given fixture có dự đoán và nguồn cấp external_id mới; When override `relink` được duyệt; Then cùng `fixture_id`, link cũ `superseded`, không fixture trùng; gắn external_id đang thuộc fixture khác → 409 `MATCH_RELINK_CONFLICT` |
| AC-MATCH-23 | Given `time_tbd`, `kickoff_date_local` = 2026-12-26, `kickoff_tz` = Europe/London; When thiết bị ở Asia/Ho_Chi_Minh; Then hiện "26/12 · giờ địa phương, chưa có giờ thi đấu", không đếm ngược |
| AC-MATCH-24 | Given đề xuất đổi `match.settle.auto_enabled = true`; When validator chạy; Then 409 `MATCH_SETTLE_GATE_NOT_MET`, giá trị giữ `false` |
| AC-MATCH-25 | Given trận `abandoned`; When override `replay` được duyệt; Then `play_attempt = 2`, tỷ số lượt 1 không trả qua API, phát `fixture.abandon_resolved {replay}` |
| AC-MATCH-26 | Given `standings` bị bỏ khỏi `match.rights.display`; When mở MATCH-02; Then không có tab Bảng xếp hạng và `/competitions/{id}/standings` trả 404; có trong danh sách nhưng chưa có dữ liệu → tab hiện "Chưa có dữ liệu"; `/fixtures/{id}/events`, `/fixtures/{id}/lineups` không tồn tại (404) |
| AC-MATCH-27 | Given payload thiếu trường bắt buộc; When ingest; Then fixture không đổi, bản ghi vào DLQ, alert, case `schema_drift` |
| AC-MATCH-28 | Given football_data trả 429 kèm `X-RequestCounter-Reset: 30`, hoặc api_football trả 200 với `errors.requests`; When scheduler chạy; Then không có lời gọi tới football_data trong 30 s; không có lời gọi tự động tới api_football tới 00:00 UTC, case `source_quota_exhausted` |
| AC-MATCH-29 | Given fixture `finished`; When nguồn gửi `live_2h` mới hơn; Then bỏ qua, case `invalid_transition` |
| AC-MATCH-30 | Given raw payload `fetched_at` cách đây 30 ngày + 1 phút; When job dọn chạy; Then bản ghi bị xóa; bản 29 ngày còn |
| AC-MATCH-31 | Given api_football còn 45 lời gọi, dự trữ 5, trận còn tối đa 120 phút; When pha Trực tiếp chạy; Then chu kỳ = 180 s; tổng lời gọi tự động trong ngày không vượt 95; lời gọi pha Lịch và Bảng xếp hạng bị bỏ lượt |
| AC-MATCH-32 | Given 3 worker cùng xếp job cho football_data; When chạy 10 phút; Then không cửa sổ 60 giây nào có quá 8 lời gọi |
| AC-MATCH-33 | Given payload có `crest`, `logo`, `photo`; When ingest; Then không trường nào trong DTO, `provider_raw_payloads`, DB và API chứa URL ảnh |
| AC-MATCH-34 | Given override `manual_fixture` `create` do A tạo, B duyệt; When áp; Then fixture `origin_provider = manual`, `live_coverage = none`, không lời gọi API nào cho fixture; sau kickoff hiện "Chưa có cập nhật trực tiếp"; xác nhận kết quả trước kickoff + 105 phút → 409 `MATCH_RESULT_NOT_READY`; thiếu `cross_check_source` → 422 |
| AC-MATCH-35 | Given trận `scheduled` và football_data báo `CANCELLED`; When ingest; Then fixture vẫn `scheduled`, case `status_confirmation`, không phát `fixture.updated` với status `cancelled`; When Match Data Operator xác nhận; Then `cancelled`, `fixture_status_history.confirmed_by` có giá trị, phát `fixture.updated` |
| AC-MATCH-36 | Given người dùng 15 tuổi đã hết giờ chơi hôm nay và `minr.playtime.scope = whole_app`; When gọi `GET /fixtures` và subscribe `fixture:{id}`; Then `403 MINR_PLAYTIME_EXCEEDED` và WS đóng `4403` (`playtime_exceeded`) |
| AC-MATCH-37 | Given trận live với `active_provider = api_football`; When mở MATCH-02; Then có nhãn "Tỷ số có thể trễ" và dòng "Dữ liệu bóng đá: API-Football"; bảng xếp hạng từ football_data ghi "Dữ liệu bóng đá: football-data.org" |
| AC-MATCH-38 | Given màn xác nhận mở với reconciliation R1, sau đó một nguồn đổi tỷ số tạo R2; When gửi xác nhận kèm R1; Then 409 `MATCH_RESULT_PROPOSAL_STALE`, kết quả không đổi |

| TC | Mô tả | AC/HM | Loại |
| --- | --- | --- | --- |
| TC-MATCH-001 | Ingest song song 2 worker cùng external_id → 1 fixture | AC-MATCH-01 | concurrency |
| TC-MATCH-002 | SCN-02, SCN-05 qua API và golden UI | AC-MATCH-02 | UI |
| TC-MATCH-003 | Bộ tz + SCN-19; lint cấm offset cứng | AC-MATCH-03 | time boundary |
| TC-MATCH-004 | SCN-10: biên 299/301 s khi live, 89/91 phút (football_data) và 25/27 giờ (api_football) khi không live | AC-MATCH-04 | time boundary |
| TC-MATCH-005 | Trace trả đủ nguồn cho mọi loại dữ liệu và cho kết quả đã xác nhận | AC-MATCH-05 | — |
| TC-MATCH-006 | Bảng ánh xạ football-data.org, API-Football bằng payload ghi sẵn (table-driven), gồm `PAUSED` theo trạng thái trước (SCN-33) | AC-MATCH-11 | contract |
| TC-MATCH-007 | Cập nhật đến sai thứ tự | AC-MATCH-12 | negative |
| TC-MATCH-008 | Không còn dùng (APR-002) | — | — |
| TC-MATCH-009 | Không còn dùng (APR-002) | — | — |
| TC-MATCH-010 | SCN-22 đổi nguồn hiển thị và quay lại; biên 299/301 s, 359/361 s | AC-MATCH-15 | failover |
| TC-MATCH-011 | Xác nhận kết quả; gửi lại cùng Idempotency-Key 3 lần → 1 `fixture.result_final`; xác nhận lần hai với key khác → 409 `MATCH_RESULT_ALREADY_FINAL` | AC-MATCH-16 | idempotency |
| TC-MATCH-012 | SCN-23 lệch → xác nhận có `cross_check_source` | AC-MATCH-17 | — |
| TC-MATCH-013 | Tự duyệt; user thường gọi `/admin/match/*` → 401/403; staff thiếu `match.override.approve` → 403; staff thiếu `match.result.confirm` gọi confirm-result, confirm-status → 403 | AC-MATCH-18 | authz |
| TC-MATCH-014 | Hai người duyệt đồng thời → 1 áp, 1 nhận 409; duyệt lại cùng Idempotency-Key → cùng kết quả | HM-MATCH-721 | concurrency |
| TC-MATCH-015 | SCN-08, SCN-21: nguồn đổi trong/sau 72 giờ → chỉ case; sửa qua override 4-eyes; override `result` trước xác nhận → 409 `MATCH_RESULT_NOT_CONFIRMED` | AC-MATCH-19 | time boundary |
| TC-MATCH-016 | SCN-06, SCN-20: hiệp phụ, luân lưu (cả hai dạng `fullTime` của ASM-249), mâu thuẫn tỷ số | AC-MATCH-20 | — |
| TC-MATCH-017 | SCN-26 giao hữu; giải `unclassified` → không đủ điều kiện; giải mới từ api_football chưa phân loại → không tạo fixture, case `unclassified_competition` | AC-MATCH-21 | negative |
| TC-MATCH-018 | SCN-11, SCN-25 re-link; xung đột external_id | AC-MATCH-22 | negative |
| TC-MATCH-019 | SCN-13 time_tbd rồi có giờ; football_data `SCHEDULED` → `TIMED` | AC-MATCH-23 | — |
| TC-MATCH-020 | Validator: `match.settle.auto_enabled = true` → 409; tham số polling vượt ngân sách ước tính → 409 `MATCH_POLL_BUDGET_EXCEEDED` | AC-MATCH-24 | negative |
| TC-MATCH-021 | SCN-04, SCN-29: đá tiếp và đá lại; nguồn đổi trạng thái trước khi có quyết định → không áp | AC-MATCH-25 | — |
| TC-MATCH-022 | Quyền hiển thị từng loại dữ liệu; route events, lineups không tồn tại | AC-MATCH-26 | — |
| TC-MATCH-023 | SCN-12 schema drift | AC-MATCH-27 | negative |
| TC-MATCH-024 | SCN-28, SCN-31: 429, `errors.requests`, `errors.token` | AC-MATCH-28, HM-MATCH-716 | abuse |
| TC-MATCH-025 | Chuyển trạng thái lùi từ nguồn và qua override | AC-MATCH-29 | negative |
| TC-MATCH-026 | Job dọn raw payload biên 30 ngày | AC-MATCH-30 | time boundary |
| TC-MATCH-027 | SCN-14, SCN-15: bắt đầu sớm, dời giờ sớm → `fixture.updated` phát trong cùng lần ghi | HM-MATCH-712 | time boundary |
| TC-MATCH-028 | Status lạ từ cả hai nguồn → `unknown`, alert ngay, không bao giờ vào nhóm kết thúc | HM-MATCH-703 | negative |
| TC-MATCH-029 | SCN-30 chỉ một nguồn → `single_source`, bắt buộc `cross_check_source` | HM-MATCH-720 | — |
| TC-MATCH-030 | Không còn dùng (APR-002: bỏ đối soát bậc ba) | — | — |
| TC-MATCH-031 | `GET /fixtures` khoảng 93 ngày → 422; fixture không tồn tại → 404 thông điệp chung | HM-MATCH-701 | negative |
| TC-MATCH-032 | Build production khởi động khi có cờ mock → từ chối | HM-MATCH-726 | security |
| TC-MATCH-033 | SCN-32: ngân sách api_football giãn chu kỳ; clock inject qua 00:00 UTC thì quota reset | AC-MATCH-31 | time boundary |
| TC-MATCH-034 | Cửa sổ trượt football_data với 3 worker | AC-MATCH-32 | concurrency |
| TC-MATCH-035 | SCN-36: bỏ URL ảnh ở mọi lớp | AC-MATCH-33 | security |
| TC-MATCH-036 | SCN-35: trận nhập tay tạo, sửa giờ, xác nhận; `adopt` khi tắt `match.provider.api_football.enabled` | AC-MATCH-34, HM-MATCH-715 | — |
| TC-MATCH-037 | SCN-34: xác nhận và từ chối trạng thái chờ; nguồn gửi lại cùng giá trị sau khi từ chối → không mở case mới | AC-MATCH-35 | — |
| TC-MATCH-038 | Giờ chơi của người dưới 18 tuổi trên REST và WS của MATCH; `game_screens` thì MATCH-01, MATCH-02 không bị chặn | AC-MATCH-36 | — |
| TC-MATCH-039 | Nhãn "Tỷ số có thể trễ" và dòng ghi nguồn theo `active_provider`, golden UI | AC-MATCH-37 | UI |
| TC-MATCH-040 | Xác nhận với reconciliation cũ → 409 | AC-MATCH-38 | concurrency |
| TC-MATCH-041 | Worker ingest gọi host ngoài `match.provider.allowed_hosts` → bị chặn ở mạng (test hạ tầng staging) | HM-MATCH-727 | security |
| TC-MATCH-042 | DB CHECK: cập nhật `result_status = final` khi `result_confirmed_by` NULL → lỗi | HM-MATCH-719 | negative |

## 14.12. Giả định, ngoài MVP, yêu cầu tới chương khác

| ASM | Nội dung | Tác động nếu sai | Người duyệt |
| --- | --- | --- | --- |
| ASM-025 | Nguồn tách tỷ số theo giai đoạn: football-data.org v4 có `score.duration`, `regularTime`, `extraTime`, `penalties`; API-Football có `score.fulltime`, `extratime`, `penalty`. Xác nhận bằng payload ghi sẵn trước closed beta | Đề xuất không điền sẵn được; Match Data Operator nhập tay sau khi đối chiếu. Kết quả luôn có người xác nhận nên sai lệch không tự vào điểm | Tech Lead |
| ASM-026 | ID trận của nguồn giữ nguyên khi đổi giờ/hoãn; luồng re-link 14.3.5 phòng trường hợp sai | Tăng case re-link | Tech Lead |
| ASM-027 | Không còn dùng (APR-002: không có diễn biến trận ở MVP) | — | — |
| ASM-240 | Ánh xạ status và tỷ số của API-Football, cách báo hết quota (200 kèm `errors.requests`) dựa trên kiến thức cũ. Gói Free truy cập được mùa hiện hành của các giải MU tham dự. Xác nhận bằng payload ghi sẵn trước closed beta | Hiển thị sai trạng thái; nếu gói Free không có mùa hiện hành thì đặt `match.provider.api_football.enabled = false`, cúp và tỷ số trực tiếp của trận ngoài 12 giải chuyển sang nhập tay, `live_coverage = none` | Tech Lead |
| ASM-241 | `score.fulltime` của API-Football và `score.regularTime` của football-data.org là tỷ số hết 90 phút cộng bù giờ, không gồm hiệp phụ | Đề xuất sai cho trận có hiệp phụ; giảm thiểu bằng đối soát hai nguồn và người xác nhận | Tech Lead |
| ASM-242 | Không còn dùng (APR-002: không có VAR ở MVP) | — | — |
| ASM-243 | Hiển thị theo múi giờ thiết bị, dự phòng Asia/Ho_Chi_Minh; văn bản server dùng Asia/Ho_Chi_Minh | Người dùng ở nước ngoài thấy giờ khác push | PO |
| ASM-244 | Điều khoản gói Free cho lưu lâu dài dữ kiện đã chuẩn hóa (lịch, tỷ số, bảng xếp hạng) (X-07); nếu không, chỉ giữ `result_home/away` đã xác nhận cho leaderboard | Mất lịch sử hiển thị | Tech Lead, PO |
| ASM-245 | Liên kết đội/giải giữa các nguồn do người làm, không tự khớp tên | Thêm việc vận hành mỗi mùa | PO |
| ASM-246 | Quyết định đá tiếp/đá lại của trận bỏ dở luôn do người nhập, vì nguồn không báo tin cậy | Chậm xử lý dự đoán | PO |
| ASM-247 | Tỷ số trực tiếp của gói Free có độ trễ. MVP không đặt mục tiêu độ trễ, chỉ hiện nhãn "Tỷ số có thể trễ". Trong closed beta đo độ trễ của từng nguồn để chỉnh polling | Người dùng phàn nàn tỷ số chậm; chỉnh chu kỳ trong khoảng của 14.9 | Tech Lead |
| ASM-248 | Chỉ nguồn gốc của giải tạo fixture; giải mới từ api_football chờ vận hành phân loại | Thiếu trận vài giờ khi có giải mới; alert `unclassified_competition` ngay khi thấy | Tech Lead |
| ASM-249 | football-data.org v4: `SCHEDULED` là chưa chốt giờ, `TIMED` là đã chốt giờ; `PAUSED` dùng cho mọi quãng nghỉ; `fullTime` của trận luân lưu có thể gồm hoặc không gồm bàn luân lưu. Xác nhận bằng payload ghi sẵn trước closed beta | Trận chưa mở dự đoán dù đã có giờ, hoặc ánh xạ nghỉ sai; sửa bảng 14.4.3 qua PR | Tech Lead |

Change Request (chưa duyệt, không dựng): CR-240 tab thống kê trận và thống kê cầu thủ; CR-241 thêm nguồn dữ liệu trả phí có diễn biến trận và đội hình (mở lại HM-MATCH-706, 707, 709, 718 ở [V1]), cần hợp đồng dữ liệu nên nằm ngoài APR-002.

Ngoài MVP: [V1] diễn biến trận, đội hình, push sự kiện trận, đính chính bàn thắng; chuông theo dõi trận (HM-MATCH-105, HM-MATCH-706…709, HM-MATCH-718).

Yêu cầu tới chương khác:

| Chương | Yêu cầu |
| --- | --- |
| 03_Kien_truc_va_Ha_tang | Đăng ký mã lỗi `MATCH_OVERRIDE_SELF_APPROVAL`, `MATCH_OVERRIDE_NOT_PENDING`, `MATCH_RELINK_CONFLICT`, `MATCH_SETTLE_GATE_NOT_MET`, `MATCH_RESULT_NOT_READY`, `MATCH_RESULT_PROPOSAL_STALE`, `MATCH_RESULT_ALREADY_FINAL`, `MATCH_RESULT_NOT_CONFIRMED`, `MATCH_CROSS_CHECK_REQUIRED`, `MATCH_PROVIDER_QUOTA_EXHAUSTED`, `MATCH_POLL_BUDGET_EXCEEDED`; kênh WS `fixture:{id}` chỉ có frame `fixture.updated`; job định kỳ ingest (Procrastinate, khóa theo fixture); bộ đếm ngân sách nguồn ở Redis; egress allowlist `match.provider.allowed_hosts` cho worker ingest; secret `FOOTBALL_DATA_TOKEN`, `API_FOOTBALL_KEY` (bỏ Sportmonks); bảng flag: `match.settle.auto_enabled` cố định `false` ở MVP, không còn lộ trình bật; alert: stale khi live và hết quota gọi on-call, `unknown`/case ưu tiên cao tạo ticket |
| 13_CHAT | Phòng chỉ cho fixture `is_official`; mở/đóng theo `fixture.updated` (đóng khi `postponed`, `cancelled`); ở MVP không có `fixture.event`, `room.event` và tab Diễn biến của ROOM-01 ([V1]); header phòng lấy từ `fixture.updated`, kèm nhãn "Tỷ số có thể trễ"; không lưu bản sao dữ liệu trận |
| 15_PRED | `fixture.result_final` chỉ phát sau khi Match Data Operator xác nhận (không còn đường hai nguồn khớp + `match.settle.auto_enabled = true`, không còn gate shadow; sửa HM-PRED-718, mục 21, mục 25, AC-PRED-07, AC-PRED-12, AC-PRED-13); `fixture.result_corrected` chỉ đến từ override `result` 4-eyes, kèm `corrected_at`; trạng thái `postponed`, `cancelled`, `awarded` chỉ tới sau xác nhận (14.3.7 mục 9); dùng `prediction_eligible`, `play_attempt`, các event 14.8; định nghĩa `pred.scoring.settle_delay_minutes`, `pred.result.final_after_hours`, `pred.result.pending_max_days` |
| 16_AI | Tool Match Center đọc qua service đọc của MATCH, tôn trọng `match.rights.display`; `get_fixture_detail` bỏ sự kiện trận và đội hình; output kèm `data_updated_at`, tên nguồn, `result_status` (kết quả chưa xác nhận phải nói rõ), `score_may_be_delayed`; X-07 nay là điều khoản gói Free của hai nguồn, không còn hợp đồng Sportmonks |
| 17_NOTI | Không có loại `match.*` ở MVP |
| 19_ADM | UI ADM-11 cho mọi endpoint admin 14.6, gồm màn xác nhận kết quả, xác nhận trạng thái, quota nguồn, trận nhập tay; permission mới `match.result.confirm` gán cho `match_operator` (Match Data Operator); giữ `match.read`, `match.ops`, `match.override.request`, `match.override.approve` (mặc định chỉ Super Admin; người duyệt khác người đề xuất); validator C5 cho `match.settle.auto_enabled` (chỉ `false`) và tham số polling (`MATCH_POLL_BUDGET_EXCEEDED`); action audit 14.8 |
| 21_ANL | `fixture_list_viewed`, `fixture_detail_viewed`; không ghi cho người dưới 16 tuổi |
| 22_MINR | Endpoint người dùng và kênh `fixture:{id}` của MATCH thuộc phạm vi `whole_app`; không thuộc `game_screens` |
| 30_QA | mock-football chạy SCN theo 14.3.12 (bỏ kịch bản diễn biến, VAR), mô phỏng giới hạn gói Free; công cụ ghi và scrub payload; test múi giờ trong ma trận thiết bị; test egress allowlist |
| 40_Phu_luc_Cau_hinh | Đăng ký mọi key 14.9, cập nhật giá trị "(đổi)", xóa danh sách key bỏ theo APR-002 |
| 01_San_pham_va_Pham_vi | NAV-02 dùng `GET /fixtures/featured`; chip trạng thái theo 14.4.1, thêm "Chờ xác nhận kết quả"; MATCH-02 không có tab Diễn biến, Đội hình ở MVP |
| 41_Phu_luc_Tra_cuu | Glossary: Match Data Operator = vai trò `match_operator`; bỏ Sportmonks |

## 14.13. Ghi đè phụ lục

| Phụ lục | Mục | Nội dung bị thay | Quy tắc v3.1 |
| --- | --- | --- | --- |
| v3.0 chương 14 | 14.1, 14.3.2–14.3.7, 14.4.3, 14.9, 14.12 | Sportmonks (chính), API-Football gói Pro (shadow, failover), Football-Data.org (đối soát bậc ba); gate shadow 5 trận; chốt tự động khi hai nguồn khớp; diễn biến, VAR, đội hình ở MVP | Theo APR-002 (bản này): football-data.org Free (chính), API-Football Free (phụ), nhập tay; mọi kết quả cuối do Match Data Operator xác nhận; `match.settle.auto_enabled = false` cố định; không diễn biến, không đội hình ở MVP |
| P-H | §H.1 | Bảng phương án A/B/C, "Khuyến nghị: B", nhãn CẦN PHÊ DUYỆT | Phạm vi theo DEC-024 (14.3.1): mọi trận chính thức của đội 1 nam MU, giao hữu chỉ hiển thị, lịch sử 1 mùa; không thống kê, không đội hình, không diễn biến trận; `match.coverage.competition_policy = all_official`, không còn giá trị `allowlist` |
| P-H | §H.2 | Checklist "không khuyến nghị vendor" | Nguồn theo DEC-003 (APR-002), không hợp đồng dữ liệu; gate P2–P4, P12 thành [XNBN] X-07 (điều khoản gói Free); P13 (gate chấm tự động) bỏ |
| P-H | §H.3 | `parse_webhook`, hành động mock `webhook_duplicate`/`webhook_out_of_order`, `get_stats`, cờ `webhooks`/`stats`; events, lineups trong bundle | Không webhook; polling 14.3.3; interface 14.3.2 chỉ có `list_fixtures`, `get_fixture`, `get_standings`, `health`; không lấy events, lineups, stats |
| P-H | §H.3 | `score.extra_time`, `score.regular_time` chưa định nghĩa nguồn | `regular_time` = football-data.org `score.regularTime` khi `duration ≠ REGULAR`, ngược lại `score.fullTime`; API-Football `score.fulltime`; `extra_time` = chỉ bàn trong hiệp phụ; kiểm nhất quán 14.4.3 |
| P-H | §H.3 | Kịch bản SCN đến SCN-21 | Thêm SCN-22…36 (14.3.12); kịch bản diễn biến, VAR là [V1]; payload ghi sẵn phải scrub |
| P-H | §H.4 | Bảng trạng thái 16 dòng; cột Prediction "Theo DEC-026"; `awarded` "Có kết quả" | Bảng 14.4.1; ánh xạ football-data.org và API-Football 14.4.3; chuyển tiếp 14.4.2; `postponed`, `cancelled`, `awarded` từ nguồn chờ xác nhận; `awarded` không xác nhận tỷ số, 15_PRED void; `abandoned` cần override `abandon_resolution` |
| P-H | §H.5 | HM-MATCH-705…708 và danh sách event type | Diễn biến trận và VAR là [V1] (APR-002); HM-MATCH-705 chỉ giữ phút khi nguồn có; HM-MATCH-708 chỉ giữ phần tỷ số |
| P-H | §H.5 | HM-MATCH-709 đính chính push bàn thắng | [V1]; MVP không có push sự kiện trận |
| P-H | §H.6 | HM-MATCH-710 chỉ ghi múi giờ thiết bị | Dự phòng `match.display.fallback_timezone = Asia/Ho_Chi_Minh`; văn bản server dùng Asia/Ho_Chi_Minh |
| P-H | §H.7 | HM-PRED-707 chấm sau 10 phút kể từ finished | Mọi kết quả do Match Data Operator xác nhận ở ADM-11, sớm nhất sau `pred.scoring.settle_delay_minutes = 10` phút; không chấm tự động (14.3.7) |
| P-H | §H.11 | ASM-025…028 trạng thái mở | ASM-025, ASM-026 cập nhật ở 14.12; ASM-027 không còn dùng; ASM-028 thay bằng ASM-243 |
| P-E | §E.3.6 MATCH-02 | Tab Thống kê; "chuông theo dõi"; analytics chỉ `prediction_viewed` | Tab MVP: Bảng xếp hạng; Diễn biến, Đội hình [V1]; nhãn "Tỷ số có thể trễ", chip "Chờ xác nhận kết quả", dòng ghi nguồn; chuông [V1]; thêm `fixture_detail_viewed` |
| P-E | §E.9.3 HM-MATCH-101 | Thứ tự tab có "Thống kê" | Bảng xếp hạng; quyền theo `match.rights.display` ⊆ {fixtures, live, standings} |
| P-E | §E.9.3 HM-MATCH-103; §E.6 status chip | Bộ chip 6 trạng thái | Chip theo 14.4.1 |
| P-E | §E.9.3 HM-MATCH-105 | Chuông theo dõi trận thuộc MVP | [V1] (DEC-054) |
| P-E | §E.3.1 NAV-02 | API `GET /fixtures` cho widget | `GET /fixtures/featured` |
| P-F | §F.7 | Chỉ có `GET /fixtures`, `GET /fixtures/{id}/events`; `/admin/fixtures/{id}/void, /rescore` dùng để sửa kết quả | Thêm `GET /fixtures/featured`, `/competitions/{id}/standings` và nhóm `/admin/match/*` (14.6), gồm `confirm-result`, `confirm-status`, `provider-usage`; không có `/events`, `/lineups` ở MVP; sửa kết quả sau xác nhận chỉ qua `/admin/match/overrides` |
| P-F | §F.7 | `POST /webhooks/{provider}` có thể dùng cho provider | Không có webhook dữ liệu bóng đá |
| P-F | §F.8 | `fixture.updated` không có `timeline_version`; không có frame event trên kênh fixture | Chỉ frame `fixture.updated` (thêm `result_status`, `live_coverage`, `active_provider_display`); không frame sự kiện trận ở MVP; không replay |
| P-G | §G.2 | `result_status` {provisional, final, corrected}; `fixtures.prediction_rule_version_id`; bảng `fixture_events`, `fixture_lineups` | `result_status` {none, provisional, disputed, final, corrected}; DDL đầy đủ ở 14.7; `fixture_events`, `fixture_lineups` không có ở MVP; rule version theo fixture lưu ở bảng của 15_PRED |
| P-G | §G.6 | Ba event fixture; NOTI (match) là consumer của `fixture.event_ingested` | Thêm `fixture.result_disputed`, `fixture.abandon_resolved`, `fixture.relinked`; dedupe key 14.8; không có `fixture.event_ingested` ở MVP |
| P-B | §match.* | 4 key, nhãn CẦN PHÊ DUYỆT/ĐỀ XUẤT | Giá trị chốt, key mới, key đổi và key bỏ ở 14.9 |
| P-B | §B.3 | `match.data.stale_*` | Chỉ dùng `match.stale.live_threshold_seconds = 300`, `match.stale.non_live_threshold_minutes = 90`, `match.stale.daily_source_threshold_hours = 26` |
| P-M | §M.4 | SCN-01…12; SCN-04 "không chấm khi chưa có rule"; SCN-06 "theo rule đã duyệt" | Mock chạy SCN theo 14.3.12; SCN-04 theo 14.3.8 (DEC-026); SCN-06 đề xuất theo `regular_time`, chấm sau xác nhận (DEC-025); kịch bản diễn biến trận là [V1] |
| P-M | §M.14 Match Center, AC-MATCH-04 | Ngưỡng `match.data.stale_*`, "ngưỡng: Phụ lục dữ liệu bóng đá" | AC-MATCH-04 ở 14.11 với `match.stale.*` |
| P-L | §L.4 (bảng công cụ, biến môi trường) | `FOOTBALL_PROVIDER`, `FOOTBALL_API_BASE_URL`, `FOOTBALL_API_KEY`; mock-football SCN-01…12 | `FOOTBALL_DATA_TOKEN`, `API_FOOTBALL_KEY`; không Sportmonks; mock-football theo 14.3.12 kèm payload ghi sẵn |
| P-N3 | §N.6 dòng `match.*` | — (giữ [V1]) | Không đổi; MVP không gửi thông báo sự kiện trận |
