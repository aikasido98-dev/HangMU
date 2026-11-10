# P-H · Phụ lục H — Dữ liệu bóng đá, Prediction và Leaderboard

> Phụ lục chi tiết P-H của Hang MU Master Specification v3.1 (kế thừa gói v2.1). Đặc tả chính (chương 00–41) thắng khi có chỗ lệch. Mọi nhãn [CẦN PHÊ DUYỆT] và [ĐỀ XUẤT MẶC ĐỊNH] cũ đã được giải quyết ở chương 02 (APR-001): nội dung không nằm trong bảng "Ghi đè v3.1" dưới đây là ĐÃ CHỐT; phương án nào khác với quyết định ở 02 thì không dùng; giá trị tham số cuối cùng nằm ở 40_Phu_luc_Cau_hinh. Số mục là số riêng của phụ lục này.

## Ghi đè v3.1

| Mục | Bị thay thế | Quy định v3.0 | Chương |
| --- | --- | --- | --- |
| §H.1 | Bảng phương án A/B/C, "Khuyến nghị: B", nhãn CẦN PHÊ DUYỆT | Phạm vi theo DEC-024 (14.3.1): mọi trận chính thức của đội 1 nam MU, giao hữu chỉ hiển thị, lịch sử 1 mùa; không thống kê, không đội hình, không diễn biến trận; `match.coverage.competition_policy = all_official`, không còn giá trị `allowlist` | 14 |
| §H.2 | Checklist "không khuyến nghị vendor" | Nguồn theo DEC-003 (APR-002), không hợp đồng dữ liệu; gate P2–P4, P12 thành [XNBN] X-07 (điều khoản gói Free); P13 (gate chấm tự động) bỏ | 14 |
| §H.3 | `parse_webhook`, hành động mock `webhook_duplicate`/`webhook_out_of_order`, `get_stats`, cờ `webhooks`/`stats`; events, lineups trong bundle | Không webhook; polling 14.3.3; interface 14.3.2 chỉ có `list_fixtures`, `get_fixture`, `get_standings`, `health`; không lấy events, lineups, stats | 14 |
| §H.3 | `score.extra_time`, `score.regular_time` chưa định nghĩa nguồn | `regular_time` = football-data.org `score.regularTime` khi `duration ≠ REGULAR`, ngược lại `score.fullTime`; API-Football `score.fulltime`; `extra_time` = chỉ bàn trong hiệp phụ; kiểm nhất quán 14.4.3 | 14 |
| §H.3 | Kịch bản SCN đến SCN-21 | Thêm SCN-22…36 (14.3.12); kịch bản diễn biến, VAR là [V1]; payload ghi sẵn phải scrub | 14 |
| §H.4 | Bảng trạng thái 16 dòng; cột Prediction "Theo DEC-026"; `awarded` "Có kết quả" | Bảng 14.4.1; ánh xạ football-data.org và API-Football 14.4.3; chuyển tiếp 14.4.2; `postponed`, `cancelled`, `awarded` từ nguồn chờ xác nhận; `awarded` không xác nhận tỷ số, 15_PRED void; `abandoned` cần override `abandon_resolution` | 14 |
| §H.5 | HM-MATCH-705…708 và danh sách event type | Diễn biến trận và VAR là [V1] (APR-002); HM-MATCH-705 chỉ giữ phút khi nguồn có; HM-MATCH-708 chỉ giữ phần tỷ số | 14 |
| §H.5 | HM-MATCH-709 đính chính push bàn thắng | [V1]; MVP không có push sự kiện trận | 14 |
| §H.6 | HM-MATCH-710 chỉ ghi múi giờ thiết bị | Dự phòng `match.display.fallback_timezone = Asia/Ho_Chi_Minh`; văn bản server dùng Asia/Ho_Chi_Minh | 14 |
| §H.7 | HM-PRED-707 chấm sau 10 phút kể từ finished | Mọi kết quả do Match Data Operator xác nhận ở ADM-11, sớm nhất sau `pred.scoring.settle_delay_minutes = 10` phút; không chấm tự động (14.3.7) | 14 |
| §H.11 | ASM-025…028 trạng thái mở | ASM-025, ASM-026 cập nhật ở 14.12; ASM-027 không còn dùng; ASM-028 thay bằng ASM-243 | 14 |
| H.7 HM-PRED-701…706 (cột "Phương án", "Khuyến nghị", nhãn) | Bảng phương án A/B/C và nhãn CẦN PHÊ DUYỆT | Đã chốt: 701 = tỷ số 90 phút cộng bù giờ; 702 = 5 phút; 704 = giữ dự đoán, tính lại hạn chót; 705 = void rồi mở lượt mới; 706 = chờ 14 ngày, đá tiếp thì chấm, đá lại hoặc quá hạn thì void; xử thắng và hủy thì void (15.3 A, C) | 15 |
| H.7 HM-PRED-707, 708 | Chấm sau 10 phút "kể từ finished" mà không cần hai nguồn; "tạo case" chung chung | Chấm khi hai provider khớp sau 10 phút; lệch, thiếu nguồn hoặc chấm tự động tắt thì `held` và duyệt hai người; trong 72 giờ tự chấm lại, sau đó thủ công có người thứ hai (15.3 D) | 15 |
| H.7 HM-PRED-711 | Phương án A/B/C; "dự đoán cá nhân trên hồ sơ theo cài đặt" | Không hiện dự đoán cá nhân của người khác ở đâu cả; chỉ có thống kê tổng hợp sau khi khóa khi có ≥ 20 dự đoán (15.3 E) | 15 |
| H.7 AC-PRED-71…76 | Bản AC đề xuất; AC-PRED-76 nói về "tháng mới" | Thay bằng 15.11.1. AC-PRED-76 nói về ranh giới mùa (không có leaderboard tháng) | 15 |
| H.8 (YAML luật, `combination`, `team_goals`, `additive`, `score_basis: after_extra_time`, P_exact/P_outcome) | Schema luật và ký hiệu điểm chờ PO | Schema bốn bậc `exact` 5, `goal_difference` 3, `outcome` 2, `miss` 0; `score_basis` chỉ có `regular_time`; v1 seed với APR-001 (15.3 mục 10–12) | 15 |
| H.8 "`feature.pred.scoring.enabled` = false cho đến khi có APR" | Scoring tắt tới khi có bảng điểm | Bảng điểm đã chốt. Chấm tự động theo kết quả `final` của 14_MATCH; gate shadow DEC-025 là `match.settle.auto_enabled` (14.3.7) | 15 |
| H.8 bảng TV-01…TV-16 | Test vector dùng ký hiệu và giá trị TEST_ONLY; TV-02, TV-07, TV-08 cho điểm `team_goals` | Thay bằng TV-01…TV-21 ở 15.3 mục 11. Không còn điểm cho số bàn một đội | 15 |
| H.8 HM-PRED-714 | Ghim version lúc khóa, theo `effective_from ≤ D` | Ghim lúc lượt mở, theo bản `published` mới nhất có `effective_from ≤` thời điểm mở | 15 |
| H.8 "Đề xuất bổ sung schema" | Thêm cột vào `fixtures` (`result_revision`, `result_final_at`) và `predictions.rule_version_pinned` | Revision và luật nằm ở `prediction_rounds` và `prediction_round_results`; không thêm cột vào `fixtures` (15.7) | 15 |
| H.9 | Scope tháng và bạn bè; `pred.season.current`; "mọi người đồng hạng nhận huy hiệu"; snapshot bất biến, sửa sau snapshot chỉ tạo case | MVP chỉ có `fixture` và `season`; mùa lưu ở bảng `prediction_seasons`; không có huy hiệu ở MVP; chấm lại thủ công sau khi đóng mùa tạo snapshot version mới (15.3 F) | 15 |
| H.4 cột "Prediction" (dòng `awarded`, `abandoned`, `postponed`, `suspended`) | "Theo DEC-026", "Chờ" | Theo bảng phản ứng 15.3 mục 17 | 15 |
| H.11 ASM-025 | Giả định provider có tỷ số tách giai đoạn | Đã xác định ánh xạ (football-data.org `score.regularTime`/`fullTime` theo `duration`, API-Football `score.fulltime`); mọi kết quả do admin xác nhận (DEC-025, APR-002) | 15 |
| §H.3 SCN-18; §H.5 HM-MATCH-709 | Push bàn thắng và đính chính VAR | [V1]; MVP chỉ có `room.event` trong Match Room | 17 |

---


Phụ lục này cụ thể hóa dữ liệu bóng đá, Prediction, Leaderboard và Quiz đến mức AI có thể dựng adapter, chấm điểm và kiểm thử mà không phải tự đặt luật chơi: mọi giá trị trong đây là đề xuất có nhãn, và luật chơi nào chưa có APR thì nằm sau `feature.pred.scoring.enabled=false` (§25.1).

Quy ước riêng [ĐÃ CHỐT]: requirement mới dùng dải 7xx (HM-…-701) và AC mới đánh số từ 71 để không trùng với các phụ lục khác; Register cấp lại ID khi hợp nhất (A.1). Kịch bản mock giữ nguyên SCN-01…12 của phụ lục QA (Phụ lục M/N) và đánh số tiếp từ SCN-13. Mã lỗi đánh dấu * là placeholder, sẽ thay theo error catalog.

#### H.1. Phạm vi dữ liệu bóng đá — DEC-024 [ĐÃ CHỐT theo 02, BLOCKER của DEC-003]

v2.0 chưa nói Match Center phủ những đội nào, giải nào (§8.1 chỉ ghi "đối thủ, giải đấu"), trong khi chưa có phạm vi thì chưa thể chọn provider.

| Hạng mục | A. Tối thiểu | B. Khuyến nghị | C. Mở rộng |
|---|---|---|---|
| Lịch, kết quả | Đội 1 nam MU, chỉ Premier League | Đội 1 nam MU, mọi giải chính thức mà đội tham dự trong mùa (danh sách lấy từ provider, không hard-code) | B cộng MU Women và các đội trẻ |
| Giao hữu, tiền mùa giải | Không | Hiển thị nếu provider có; không mở prediction | Có, kèm prediction |
| Bảng xếp hạng giải | Không | Chỉ các giải MU đang đá mà provider cho phép hiển thị (HM-MATCH-101) | Mọi giải trong phạm vi |
| Độ sâu lịch sử | Mùa hiện tại | Mùa hiện tại và `match.history.seasons_back` = 1 mùa trước [ĐÃ CHỐT] | Nhiều mùa (phục vụ AI, quiz) |
| Trận được dự đoán | Trận PL | Mọi trận chính thức của đội 1 nam MU | B cộng các trận lớn không có MU (CR-023) |
| Trade-off | Rẻ, ít dữ liệu, nhưng bỏ sót các trận cúp | Khớp định vị §1.1, chi phí ở mức vừa | Chi phí, độ phức tạp và phạm vi quyền dữ liệu đều tăng mạnh |

Khuyến nghị: B. Phạm vi được lưu trong config `match.coverage.team_external_ids` và `match.coverage.competition_policy` (`all_official` | `allowlist`), nên đổi phạm vi không cần phát hành bản mới [ĐÃ CHỐT]. Quyết định này trả lời ASM-008.

#### H.2. Checklist đánh giá provider cho DEC-003 [ĐÃ CHỐT]

Cột "Loại": Gate nghĩa là không đạt thì loại; Điểm nghĩa là tech lead và PO chấm 0–3. Mọi câu trả lời của provider phải có bằng văn bản (hợp đồng, tài liệu hoặc email chính thức). Điều khoản về quyền sử dụng cần luật sư xác nhận. Tài liệu này không ghi giá và không khuyến nghị vendor cụ thể.

| # | Tiêu chí | Câu hỏi bắt buộc | Bằng chứng, cách đo | Loại |
|---|---|---|---|---|
| P1 | Coverage | Có đủ phạm vi H.1 (lịch, live, event, lineup, stats, standings) cho mọi giải liên quan không? | Danh sách coverage theo giải, dữ liệu mẫu của một mùa | Gate |
| P2 | Quyền hiển thị lại (redistribution) | Được hiển thị trong app mobile, web public và admin không? Được cache trong bao lâu? | Điều khoản hợp đồng | Gate |
| P3 | Quyền push | Được đưa tỷ số và sự kiện vào push notification, Match Room, Home widget không? | Điều khoản hợp đồng | Gate nếu bật thông báo trận |
| P4 | Quyền dùng cho AI và dữ liệu phái sinh | Được dùng dữ liệu trong câu trả lời AI, prediction, leaderboard, recap không? | Điều khoản hợp đồng | Gate |
| P5 | Attribution | Phải hiển thị tên hoặc logo nguồn ở đâu, kích thước nào? | Brand guideline của provider | Điểm |
| P6 | Độ trễ live | Từ lúc sự kiện xảy ra đến lúc có trong API hoặc webhook mất bao lâu? | Tự đo p50/p95 khi chạy thử (P13); không dùng con số quảng cáo | Điểm |
| P7 | Webhook hay polling | Có webhook ký số không? Nếu chỉ có polling thì được gọi với tần suất nào? | Tài liệu API | Điểm |
| P8 | Rate limit | Hạn mức theo phút và theo ngày là bao nhiêu? Vượt hạn mức thì xử lý thế nào? | Tài liệu, chạy thử tải | Gate nếu không đủ cho H.3 |
| P9 | Mô hình định giá | Tính theo gói, theo giải hay theo lượt gọi? Phí vượt mức và điều kiện tăng giá? | Báo giá, lưu ngoài tài liệu này | Điểm |
| P10 | SLA, hỗ trợ | Uptime cam kết, kênh báo sự cố, giờ hỗ trợ so với giờ thi đấu tính theo giờ Việt Nam | Hợp đồng | Điểm |
| P11 | Mô hình dữ liệu | Danh sách status và event type; tỷ số tách riêng theo giai đoạn (hết thời gian chính thức, hiệp phụ, luân lưu); event VAR hoặc hủy bàn; cách sửa kết quả | Tài liệu và payload mẫu | Gate (tỷ số tách theo giai đoạn là điều kiện của DEC-025) |
| P12 | ID ổn định | external_id có giữ nguyên khi đổi giờ hoặc hoãn trận không? ID cầu thủ và đội có ổn định qua các mùa không? | Tài liệu, hỏi trực tiếp | Gate |
| P13 | Sandbox, replay | Có môi trường thử và dữ liệu replay trận cũ không? Chạy shadow ingestion tối thiểu `match.provider.trial_min_fixtures` = 5 trận [ĐÃ CHỐT] | Kết quả shadow ingestion | Điểm |
| P14 | Lịch sử | Có bao nhiêu mùa? Có lấy hàng loạt được không? | Tài liệu | Điểm |
| P15 | Tên tiếng Việt | Có tên tiếng Việt hoặc bản địa hóa không? Nếu không, Hang MU tự quản lý bảng alias | Payload mẫu | Điểm |
| P16 | Bảo mật, chấm dứt hợp đồng | Xác thực bằng API key hay IP allowlist? Khi hết hợp đồng phải xóa dữ liệu gì? Luật áp dụng? | Hợp đồng (luật sư xác nhận) | Gate |

#### H.3. Adapter độc lập với provider và mock [ĐÃ CHỐT]

- HM-MATCH-701: Domain chỉ làm việc với DTO đã chuẩn hóa. Mỗi provider là một adapter cài interface `FootballProvider`. Adapter không ghi DB.
- HM-MATCH-702: Ingestion upsert theo (provider, external_id) (AC-MATCH-01). Raw payload giữ `match.raw_payload.retention_days` = 30 ngày [ĐÃ CHỐT], đủ để debug một tháng thi đấu mà không lưu dữ liệu có bản quyền lâu hơn cần thiết.
- HM-MATCH-703: Status hoặc event không nhận diện được thì ghi `unknown`, kèm metric và alert; không bao giờ suy ra trạng thái finished (AC-MATCH-04). Payload sai schema được chuyển vào DLQ (SCN-12).

| Operation | Đầu ra | Ghi chú |
|---|---|---|
| `capabilities()` | Các cờ live_events, lineups, stats, standings, webhooks, var_events, score_breakdown, localized_names | UI ẩn tab theo cờ (HM-MATCH-101) |
| `list_fixtures(team_ids, from_utc, to_utc)` | `FixtureDTO[]` | Adapter tự xử lý phân trang |
| `get_fixture(external_id)` | `FixtureDTO` | |
| `get_events(external_id, since_cursor?)` | `EventDTO[]`, `next_cursor` | Gồm cả event sửa và hủy |
| `get_lineups(external_id)`, `get_stats(external_id)` | `LineupDTO`, `StatsDTO` | Chỉ gọi khi cờ tương ứng bật |
| `get_standings(competition_external_id, season)` | `StandingRowDTO[]` | |
| `parse_webhook(headers, body)` | `ChangeNotice[]` | Verify chữ ký trước khi parse; chữ ký sai thì trả 401 và bỏ qua |
| `health()` | Trạng thái, độ trễ của lần gọi gần nhất, quota còn lại | Phục vụ cảnh báo vận hành |

| DTO | Trường tối thiểu |
|---|---|
| `FixtureDTO` | provider, external_id, competition {external_id, name, season}, home/away {external_id, name, short_name}, kickoff_at (UTC, nullable), kickoff_confirmed, venue (nullable), status (H.4), status_raw, minute, stoppage_minute, score {current, regular_time, extra_time, penalties}, mỗi phần gồm {home, away} và nullable, result_revision, provider_updated_at, fetched_at, raw_ref |
| `EventDTO` | source_event_id, fixture_external_id, type (H.5), period, minute, stoppage_minute, team_side, player_ref, related_player_ref, detail, corrects_event_id (nullable), is_deleted, provider_sequence, occurred_at (nullable) |
| `TeamDTO`, `CompetitionDTO` | external_id, name, short_name, localized_name_vi (nullable), logo_ref (chỉ khi có quyền, §0.2 #8) |
| `StandingRowDTO` | competition, season, team, rank, played, won, drawn, lost, goals_for, goals_against, points, as_of |

Mock provider cài cùng interface và chạy kịch bản YAML theo `Clock` inject (Phụ lục M/N), với mốc tương đối `t+mm:ss`. Các hành động: set_status, add_event, correct_event, delete_event, set_score, move_kickoff, inject_error (5xx, timeout, 429, schema_drift), webhook_duplicate, webhook_out_of_order.

| SCN | Kịch bản bổ sung | Điều cần kiểm tra |
|---|---|---|
| SCN-13 | Trận có ngày nhưng chưa có giờ (time_tbd), sau đó xác nhận giờ | Chưa mở prediction khi chưa có giờ; mở khi giờ được xác nhận |
| SCN-14 | Trận bắt đầu sớm hơn lịch (status live đến trước D) | Khóa prediction ngay khi nhận status live |
| SCN-15 | Kickoff dời sớm hơn và D mới đã qua | Khóa ngay lúc nhận thay đổi; bản đã gửi trước đó vẫn hợp lệ |
| SCN-16 | Trận tạm dừng (suspended), hôm sau đá tiếp | Nhóm interrupted; chưa chấm khi trận chưa kết thúc |
| SCN-17 | Trận xử thắng (awarded) | Xử lý theo DEC-026 |
| SCN-18 | VAR hủy bàn thắng sau khi đã phát room.event và push | Phát event.retracted; tỷ số lấy từ trường score của provider; gửi thông báo đính chính |
| SCN-19 | Trận diễn ra trong tuần nước Anh chuyển giờ (Europe/London) | Giờ Việt Nam đúng ở cả trước và sau thời điểm chuyển giờ (AC-MATCH-03) |
| SCN-20 | Tỷ số hết thời gian chính thức khác tỷ số chung cuộc (có hiệp phụ, luân lưu) | Chấm theo score_basis (TV-09, TV-10) |
| SCN-21 | Provider sửa tỷ số sau cửa sổ chốt kết quả | Không tự chấm lại; tạo case cho admin (HM-PRED-708) |

#### H.4. Trạng thái fixture chuẩn hóa [ĐÃ CHỐT] và nhóm hiển thị [SỬA LỖI TÀI LIỆU]

§7.3 chỉ có sáu trạng thái ("upcoming, live, halftime, finished, postponed, cancelled"), không biểu diễn được trận tạm dừng, bỏ dở, xử thắng hay chưa có giờ. Sửa: API trả về `status` (giá trị chuẩn hóa) và `status_group`, trong đó `status_group` gồm sáu nhóm của §7.3 cộng ba nhóm mới `interrupted`, `abandoned`, `unknown`. Câu chữ trên chip hiển thị do Phụ lục E chốt.

| status | Nghĩa | status_group | Prediction | Có kết quả chính thức |
|---|---|---|---|---|
| scheduled | Đã có giờ | upcoming | Mở đến D | — |
| time_tbd | Có ngày, chưa có giờ | upcoming | Chưa mở | — |
| live_1h, live_2h | Hiệp 1, hiệp 2 | live | Khóa | — |
| halftime | Nghỉ giữa hiệp | halftime | Khóa | — |
| break_et | Hết thời gian chính thức, chờ hiệp phụ | live | Khóa | Tỷ số regular_time cố định từ thời điểm này |
| live_et | Hiệp phụ, gồm cả quãng nghỉ giữa hai hiệp phụ | live | Khóa | — |
| break_pen, penalties | Chờ luân lưu, đang luân lưu | live | Khóa | — |
| finished | Kết thúc trong thời gian chính thức | finished | Chấm | Có |
| finished_aet | Kết thúc sau hiệp phụ | finished | Chấm | Có |
| finished_pen | Kết thúc sau luân lưu | finished | Chấm | Có |
| suspended | Tạm dừng, có thể đá tiếp | interrupted | Khóa, chưa chấm | — |
| abandoned | Bỏ dở, chưa có quyết định | abandoned | Chờ (DEC-026) | — |
| awarded | Kết quả do cơ quan quản lý quyết định | finished | Theo DEC-026 | Có, nhưng không phải kết quả thi đấu |
| postponed | Hoãn | postponed | Theo DEC-026 | — |
| cancelled | Hủy | cancelled | Void | — |
| unknown | Không nhận diện được | unknown | Khóa nếu đã qua D; hiển thị dữ liệu cuối kèm nhãn stale | — |

HM-MATCH-704: Thay đổi trạng thái từ provider được áp theo `provider_updated_at` tăng dần; bản cập nhật cũ hơn bị bỏ qua. Fixture chỉ ra khỏi nhóm finished qua luồng sửa kết quả (HM-PRED-708), có audit. Match Room dùng `status_group`; giờ mở và đóng chat room theo phụ lục Room (AC-ROOM-04).

#### H.5. Sự kiện trận, phút bù giờ và sửa sai [ĐÃ CHỐT]

Các event type: `goal` (detail: normal, penalty, own_goal), `penalty_missed`, `card` (yellow, second_yellow, red), `substitution`, `var_review`, `goal_disallowed`, `period_start` và `period_end` (period: 1H, 2H, ET1, ET2, PEN), `shootout_kick` (scored, missed), `event_corrected`, `event_deleted`.

| Requirement | Nội dung |
|---|---|
| HM-MATCH-705 Phút | Lưu `minute` (phút danh nghĩa), `stoppage_minute` (nullable) và `period`; hiển thị dạng "45+2'"; không cộng gộp thành 47 |
| HM-MATCH-706 Thứ tự | Sắp theo (thứ tự period, minute, stoppage_minute, provider_sequence); occurred_at chỉ dùng để phân xử khi trùng, vì nhiều provider không gửi trường này hoặc gửi giờ nhận dữ liệu. SCN-09 của Phụ lục M đã thống nhất theo thứ tự này |
| HM-MATCH-707 Sửa, hủy event | Không xóa vật lý. Event cũ chuyển `status` thành corrected hoặc retracted, kèm `superseded_by`. WebSocket phát `room.event` có event_type `event.corrected` hoặc `event.retracted`, tham chiếu source_event_id gốc; client thay dòng cũ, không thêm dòng mới |
| HM-MATCH-708 Tỷ số | Tỷ số để hiển thị và để chấm lấy từ trường score của provider, không cộng từ các event goal. Nếu hai nguồn lệch nhau, giữ score và ghi metric `match_score_event_mismatch` |
| HM-MATCH-709 Đính chính | Khi bàn thắng đã có push (V1, §15) bị hủy, gửi đúng một thông báo đính chính (dedupe key theo source_event_id), chỉ cho những người đã nhận push gốc |

#### H.6. Quy tắc thời gian [ĐÃ CHỐT]

| Requirement | Nội dung |
|---|---|
| HM-MATCH-710 Lưu trữ | Mọi mốc thời gian lưu kiểu `timestamptz` theo UTC; API trả ISO-8601 có hậu tố `Z` (§18.2); client chuyển đổi bằng tz database theo múi giờ thiết bị (AC-MATCH-03) |
| HM-MATCH-711 Chưa có giờ | Khi `kickoff_confirmed=false`: hiển thị ngày theo múi giờ của sân, kèm nhãn "giờ địa phương, chưa có giờ thi đấu"; không đổi một ngày không có giờ sang múi giờ thiết bị (có thể lệch sang ngày khác); không đếm ngược |
| HM-MATCH-712 Đổi giờ | Mỗi lần kickoff_at thay đổi thì ghi vào `fixture_kickoff_changes` (old_kickoff_at, new_kickoff_at, detected_at, provider_updated_at); D tính lại theo giá trị mới nhất; báo cho người đã dự đoán khi giờ lệch ≥ `pred.kickoff_change.notify_threshold_minutes` = 15 phút [ĐÃ CHỐT], để không gửi thông báo mỗi khi provider chỉnh vài phút |
| HM-MATCH-713 Giờ Anh và giờ Việt Nam | Không lưu offset cố định. Việt Nam không đổi giờ, còn Europe/London có giờ mùa hè, nên chênh lệch giữa hai nơi thay đổi theo mùa. Bắt buộc có test cho trận trước và sau thời điểm chuyển giờ (SCN-19) và trận qua nửa đêm giờ Việt Nam (nhóm "Hôm nay"/"Ngày mai" tính theo ngày trên thiết bị) |
| HM-MATCH-714 Đồng hồ server | Mọi quyết định khóa dùng giờ server qua `Clock`; client chỉ hiển thị (HM-PRED-103) |

#### H.7. Các luật Prediction cần chốt

| ID | Chủ đề | Phương án và trade-off | Khuyến nghị | Nhãn |
|---|---|---|---|---|
| HM-PRED-701 | Tỷ số dùng để chấm (DEC-025) | A. Tỷ số khi hết thời gian thi đấu chính thức, tính cả bù giờ, không tính hiệp phụ và luân lưu; B. Tính cả hiệp phụ, không tính luân lưu; C. Như A, thêm câu phụ "đội đi tiếp" (CR-021) | A: một luật dùng chung cho mọi giải, dễ giải thích | [ĐÃ CHỐT theo 02] BLOCKER |
| HM-PRED-702 | Buffer của deadline (§9.2) | 0 phút: dễ hiểu nhưng dễ bị ảnh hưởng khi dữ liệu trễ; 5 phút: hấp thụ lệch giờ và độ trễ của provider; 60 phút: khóa trước khi thông tin đội hình được công bố | `pred.deadline.buffer_minutes` = 5 | [ĐÃ CHỐT theo 02] BLOCKER |
| HM-PRED-703 | Trận bắt đầu sớm | Khóa tại min(D, thời điểm nhận status live đầu tiên) | — | [ĐÃ CHỐT] |
| HM-PRED-704 | Đổi giờ trong cùng fixture | A. Giữ prediction; D tính theo giờ mới; người dùng sửa được đến D mới; nếu D mới đã qua thì khóa ngay; B. Void khi giờ lệch quá N giờ | A | [ĐÃ CHỐT theo 02] (DEC-026) |
| HM-PRED-705 | Hoãn rồi xếp lịch lại | A. Void ngay khi chuyển sang postponed; khi có giờ mới thì mở lượt dự đoán mới (bản void không tính là active, AC-PRED-02); B. Giữ prediction và chuyển sang giờ mới; C. Giữ nếu trận được đá lại trong `pred.reschedule.keep_window_days`, quá hạn thì void | A, khớp gợi ý của §9.3 | [ĐÃ CHỐT theo 02] (DEC-026) |
| HM-PRED-706 | Bỏ dở, xử thắng | A. Void cả hai trường hợp; B. Trận bỏ dở chờ quyết định tối đa `pred.result.pending_max_days` = 14 ngày: nếu kết quả được giữ nguyên (provider báo finished) thì chấm, nếu đá lại thì xử lý như hoãn; trận xử thắng thì void vì không phải kết quả thi đấu; C. Chấm cả kết quả xử thắng | B | [ĐÃ CHỐT theo 02] (DEC-026) |
| HM-PRED-707 | Thời điểm chấm | Chấm sau `pred.scoring.settle_delay_minutes` = 10 phút kể từ khi trận chuyển sang finished*, để giảm việc chấm lại do sửa sai ngay sau trận. Kết quả còn tạm thời trong `pred.result.final_after_hours` = 72 giờ (DEC-032) | — | Độ trễ chấm [ĐÃ CHỐT]; cửa sổ chốt [ĐÃ CHỐT theo 02] |
| HM-PRED-708 | Sửa kết quả | Trong cửa sổ chốt: result_revision tăng 1, hệ thống tự chấm lại kèm bút toán đảo (H.8). Sau cửa sổ: không tự chấm lại; tạo case ở ADM-12; chấm lại thủ công cần người thứ hai duyệt và có audit (§0.2 #10) | — | [ĐÃ CHỐT] |
| HM-PRED-709 | Giới hạn tỷ số nhập | Số nguyên từ 0 đến `pred.input.max_goals` = 20, đủ cho mọi tỷ số hợp lý và chặn dữ liệu rác; ngoài khoảng thì trả 422 | — | [ĐÃ CHỐT] |
| HM-PRED-710 | Sửa dự đoán | Theo §9.3: sửa được đến D, mỗi lần sửa tạo một version, chỉ bản cuối được chấm. Rate limit `pred.edit.rate_limit_per_minute` = 10 | — | [ĐÃ CHỐT] |
| HM-PRED-711 | Xem dự đoán của người khác (DEC-033) | A. Ẩn mọi dự đoán cá nhân và mọi thống kê đến D; sau D hiện phân bố tổng hợp khi có ≥ `pred.crowd.min_participants` = 20 người; dự đoán cá nhân trên hồ sơ theo cài đặt quyền riêng tư (DEC-005); B. Hiện thống kê trước D: tăng tương tác nhưng gây hiệu ứng bầy đàn và cho phép chép; C. Không bao giờ hiện | A | [ĐÃ CHỐT theo 02] |
| HM-PRED-712 | Trận không có MU | Không mở trong MVP (H.1) | — | [ĐÃ CHỐT] |
| HM-PRED-713 | Nhiều tài khoản | Tín hiệu: trùng device fingerprint; cùng mạng và dự đoán giống nhau hàng loạt; tài khoản đăng ký dồn dập; thời điểm sửa trùng nhau. Tín hiệu chỉ tạo `anti_cheat_flags` để người duyệt xem xét. Chỉ loại khỏi bảng xếp hạng hoặc thu huy hiệu sau khi người duyệt kết luận, và người dùng được kháng nghị (§9.4) | — | [ĐÃ CHỐT] |

Acceptance criteria bổ sung [ĐÃ CHỐT]:
- AC-PRED-71: Given kịch bản SCN-14, When status live đến trước D, Then mọi PUT prediction từ thời điểm đó trả 409 `PRED_LOCKED`.
- AC-PRED-72: Given kịch bản SCN-15, Then bản lưu trước khi đổi giờ vẫn active và không sửa được nữa.
- AC-PRED-73: Given fixture có status time_tbd, Then PUT trả 409 `PRED_FIXTURE_NOT_OPEN`.
- AC-PRED-74: Given fixture chuyển sang postponed, Then mọi prediction active chuyển sang void trong cùng một transaction, không sinh score hay ledger, có outbox event.

#### H.8. Scoring dạng dữ liệu [ĐÃ CHỐT; giá trị điểm ĐÃ CHỐT theo 02 – DEC-002]

`feature.pred.scoring.enabled` = false cho đến khi có APR (§25.1, AC-PRED-07). Rule chấm điểm là dữ liệu, không viết cứng trong code:

```yaml
rule_version: 1                  # số nguyên tăng dần, không tái sử dụng
status: draft                    # draft → approved → published → retired
effective_from: "<UTC ISO-8601>"
score_basis: regular_time        # regular_time | after_extra_time (DEC-025)
combination: exclusive           # exclusive | additive
points: {exact: P_exact, outcome: P_outcome, team_goals: P_team_goals}   # số nguyên ≥ 0, PO điền
void_on: [postponed, cancelled, awarded]   # theo DEC-026
tie_break: [exact_count, outcome_count]    # theo DEC-002
approved_by: APR-NNN
published_at: null
checksum: "<sha256 của nội dung rule>"
```

HM-PRED-714: Version áp cho một fixture là version published có effective_from ≤ D lớn nhất, ghi vào `predictions.rule_version_pinned` lúc khóa. Version publish sau D không áp cho fixture đó. Rule chỉ được publish khi đã hiển thị cho người dùng ở PRED-05, vì §9.2 yêu cầu công bố trước khi user tham gia.

Thuật toán chấm là hàm thuần, không I/O và deterministic:
1. Fixture void thì prediction chuyển `void`; không ghi score, không ghi ledger.
2. Lấy (h_r, a_r) theo score_basis từ result_revision hiện hành; lấy (h_p, a_p) từ version cuối trước khi khóa.
3. exact = (h_p = h_r và a_p = a_r); outcome = (sign(h_p − a_p) = sign(h_r − a_r)); tg = [h_p = h_r] + [a_p = a_r].
4. Với exclusive: điểm = P_exact nếu exact, ngược lại điểm = P_outcome·outcome + P_team_goals·tg. Với additive: điểm = P_exact·exact + P_outcome·outcome + P_team_goals·tg.
5. Ghi `prediction_scores` với ràng buộc unique (prediction_id, rule_version, result_revision); ghi ledger với khóa idempotency `pred:award:{prediction_id}:{rule_version}:{result_revision}`.
6. Khi sửa kết quả: trong cùng một transaction, ghi bút toán đảo `pred:reverse:{prediction_id}:{rule_version}:{old_revision}` (trừ đúng điểm cũ, có `reversal_of`), đánh dấu score cũ là `superseded`, rồi chạy lại bước 2–5 với revision mới.

Đề xuất bổ sung schema §17, cần hợp nhất với phụ lục dữ liệu [ĐÃ CHỐT]:
- `prediction_scores` thêm result_revision, status (active/superseded), superseded_at.
- `score_ledger` thêm idempotency_key (unique) và reversal_of.
- `fixtures` thêm result_revision, result_final_at, kickoff_confirmed.
- `predictions` thêm rule_version_pinned.
- Thêm CHECK points ≥ 0.

Bảng test vector dùng ký hiệu điểm; khi chạy test dùng giá trị gắn nhãn TEST_ONLY (Phụ lục M/N):

| TV | Dự đoán | Kết quả theo basis | exact/outcome/tg | exclusive | additive |
|---|---|---|---|---|---|
| TV-01 | 2–1 | 2–1 | 1/1/2 | P_exact | P_exact + P_outcome + 2·P_team_goals |
| TV-02 | 2–1 | 3–1 | 0/1/1 | P_outcome + P_team_goals | như exclusive |
| TV-03 | 2–1 | 1–0 | 0/1/0 | P_outcome | P_outcome |
| TV-04 | 1–1 | 0–0 | 0/1/0 | P_outcome | P_outcome |
| TV-05 | 0–0 | 0–0 | 1/1/2 | P_exact | như TV-01 |
| TV-06 | 2–1 | 1–2 | 0/0/0 | 0 | 0 |
| TV-07 | 2–1 | 2–3 | 0/0/1 | P_team_goals | P_team_goals |
| TV-08 | 1–0 | 1–1 | 0/0/1 | P_team_goals | P_team_goals |
| TV-09 | 1–1; hết giờ chính thức 1–1, sau hiệp phụ 2–1, có luân lưu | basis regular_time: 1–1 | 1/1/2 | P_exact | như TV-01 |
| TV-10 | như TV-09 | basis after_extra_time: 2–1 | 0/0/1 | P_team_goals | P_team_goals |
| TV-11 | 2–1, fixture bị hoãn | — | — | void; 0 dòng score, 0 dòng ledger | như exclusive |
| TV-12 | 2–1; kết quả 2–1 được sửa thành 2–2 trong cửa sổ chốt | 2–2 | 0/0/1 | đảo −P_exact, ghi +P_team_goals | đảo toàn bộ điểm TV-01, ghi +P_team_goals |
| TV-13 | Job chấm chạy hai lần, kể cả song song | — | — | số dòng và tổng ledger không đổi (AC-PRED-03) | như exclusive |
| TV-14 | Rule v2 publish sau D | — | — | chấm theo v1 | như exclusive |
| TV-15 | Scoring đang tắt | — | — | 0 dòng; UI hiện "Chưa chấm" (AC-PRED-07) | như exclusive |
| TV-16 | Nhập 20–0, nhập 21–0 | — | — | chấp nhận; 422 | — |

#### H.9. Leaderboard [ĐÃ CHỐT, trừ ô ghi nhãn khác]

| Thuộc tính | Đề xuất |
|---|---|
| Scope MVP | Theo trận và theo mùa, toàn cộng đồng (A.5 hàng 23). V1 thêm theo tháng và bạn bè |
| Kỳ và múi giờ (DEC-034) | Fixture thuộc kỳ nào tính theo kickoff_at quy đổi sang Asia/Ho_Chi_Minh [ĐÃ CHỐT theo 02]. Mùa của Hang MU là khoảng ngày do admin cấu hình trong `pred.season.current` {id, starts_at, ends_at}, không suy ra từ giải đấu vì mỗi giải có lịch riêng. Tháng là tháng dương lịch theo giờ Việt Nam |
| Bạn bè (DEC-035, V1) | Follow hai chiều [ĐÃ CHỐT theo 02]; tôn trọng block |
| Điều kiện xuất hiện | Có ≥ 1 prediction đã chấm trong kỳ; tài khoản active hoặc restricted. Tài khoản suspended bị ẩn trong thời gian đình chỉ. Tài khoản deleted bị xóa khỏi bảng và ẩn danh. Tài khoản synthetic hoặc test bị loại. Tài khoản có cờ HM-PRED-713 vẫn hiện cho đến khi có kết luận |
| Nguồn điểm | Tổng ledger active trong kỳ (AC-PRED-06) |
| Xếp hạng, đồng hạng (DEC-002) | So điểm, rồi số lần đúng tỷ số, rồi số lần đúng kết quả. Nếu vẫn bằng thì đồng hạng theo kiểu 1-2-2-4 và hiển thị "=2". Trong nhóm đồng hạng, thứ tự theo user_id để ổn định, không mang nghĩa xếp hạng. Mọi người đồng hạng đều nhận huy hiệu gắn với hạng đó [ĐÃ CHỐT theo 02] |
| Tính lại | Cập nhật tăng dần sau mỗi lô chấm. Job ban đêm tính lại toàn bộ từ ledger; nếu lệch thì alert, không tự sửa |
| Snapshot | Đóng kỳ tại ends_at + `pred.result.final_after_hours`. Snapshot bất biến và là căn cứ cấp huy hiệu. Sửa kết quả sau khi snapshot không làm đổi snapshot, chỉ tạo case |
| Quanh tôi | Hạng của tôi và `pred.leaderboard.around_me_window` = 3 người phía trên, 3 người phía dưới |
| Phân trang | Keyset cursor trên (rank, user_id); `pred.leaderboard.page_size` = 50; cache top `pred.leaderboard.cache_ttl_seconds` = 60 |

- AC-PRED-75: Given A và B bằng điểm, bằng exact_count và bằng outcome_count, Then cả hai hiển thị cùng hạng và hạng kế tiếp nhảy cách (1-2-2-4).
- AC-PRED-76: Given kickoff lúc 00:30 giờ Việt Nam ngày đầu tháng, Then fixture được tính vào tháng mới.

#### H.10. Quiz và Fan Challenge (V1) [ĐÃ CHỐT]

| Mảng | Đề xuất |
|---|---|
| Quy trình soạn | draft → in_review → approved → scheduled → open → closed → archived. Community Manager soạn; một người thứ hai (Content Moderator hoặc CM khác) duyệt nội dung và nguồn; người soạn không tự duyệt bài của mình. Câu đã có attempt thì không sửa đáp án, chỉ tạo version mới (§9.4) |
| CMS | ADM-13* "Quiz & Challenge": ngân hàng câu, lọc theo tag và độ khó, xem trước, lịch mở/đóng, thống kê tỷ lệ trả lời đúng. Màn người dùng: QUIZ-01* danh sách, QUIZ-02* làm bài, QUIZ-03* kết quả (*tên tạm, chốt theo catalog Phụ lục E) |
| Định dạng câu hỏi | JSON gồm id, version, language, type (single_choice, true_false), prompt, options[{id, text}], correct_option_ids, explanation, sources[{title, publisher, url, accessed_at, rights_status}], difficulty 1–3, tags, valid_until (cho dữ kiện có thể thay đổi), author_id, reviewer_id, status |
| Nguồn | Mỗi câu có ≥ 1 nguồn với rights_status hợp lệ (I.2). Bản nháp do AI tạo phải được người kiểm chứng và gắn nguồn. Không dùng ảnh cầu thủ hay logo khi chưa có quyền (§0.2 #8) |
| Ngẫu nhiên | Mỗi attempt rút `quiz.questions_per_attempt` = 10 câu từ pool có ít nhất 3 lần số câu đó; xáo thứ tự câu và đáp án bằng seed của server, seed lưu trong attempt |
| Thời gian | `quiz.question.time_limit_seconds` = 20; dung sai mạng `quiz.question.grace_ms` = 1500; attempt hết hạn sau `quiz.attempt.ttl_minutes` = 15; tính theo giờ server từ lúc phát câu |
| Chấm điểm | Mỗi câu đúng được Q_correct điểm [ĐÃ CHỐT theo 02, giữ ký hiệu]. V1 không thưởng điểm tốc độ để tránh bất lợi do chất lượng mạng. Điểm quiz tách riêng khỏi điểm prediction |
| Chống gian lận | Phát từng câu; đáp án chỉ lộ sau khi câu đó đã được nộp. Quiz tính hạng có `quiz.max_attempts` = 1. Mỗi attempt có attempt token, Idempotency-Key và nonce cho từng câu. Trả lời nhanh hơn `quiz.anticheat.min_answer_ms` = 800 ở ≥ `quiz.anticheat.fast_ratio` = 0.5 số câu thì gắn cờ, sau đó xử lý như HM-PRED-713 |
| Challenge | Nhiệm vụ chọn từ danh mục loại sự kiện do server ghi nhận (gửi prediction, hoàn thành quiz…); tiến độ tính từ event của server, không nhận từ client |
| Phần thưởng | Chỉ lấy từ `reward_catalog` đã có APR (huy hiệu, cosmetic, Fan Point theo DEC-055). Không có tiền, vật phẩm chuyển nhượng được hay phí tham gia (§0.2 #4, #7). Cấp thưởng idempotent qua ledger |

#### H.11. Giả định và Change Request

| ASM | Nội dung | Tác động nếu sai | Người duyệt |
|---|---|---|---|
| ASM-025 | Provider trả tỷ số tách riêng cho thời gian chính thức, hiệp phụ và luân lưu | Không chấm được theo HM-PRED-701 | Tech lead |
| ASM-026 | external_id giữ nguyên khi trận đổi giờ hoặc bị hoãn | Cần luồng merge fixture (SCN-11) | Tech lead |
| ASM-027 | Provider gửi event sửa/hủy, hoặc gửi lại toàn bộ timeline | Phải so sánh toàn bộ timeline ở mỗi lần đồng bộ | Tech lead |
| ASM-028 | Thiết bị cung cấp được múi giờ IANA | Phải hỏi múi giờ người dùng | Phụ lục E |

Change Request (chưa duyệt): CR-021 câu phụ "đội đi tiếp" cho trận loại trực tiếp; CR-022 cho rút dự đoán trước D; CR-023 dự đoán các trận lớn không có MU; CR-024 thưởng điểm tốc độ trong quiz.
