# 15. Dự đoán và leaderboard (PRED)

## 15.1. Mục tiêu, phạm vi MVP, quyết định liên quan

**Mục tiêu.** Người dùng dự đoán tỷ số các trận chính thức của Manchester United, nhận điểm theo luật đã công bố và so thứ hạng với cộng đồng. Đây là tính năng so tài bằng hiểu biết bóng đá. Không có tiền, cược, giải thưởng, vật phẩm ảo hay lợi thế mua được (HM-GOV-004).

**Phạm vi MVP:**
- Một dự đoán tỷ số cho mỗi người dùng trong mỗi lượt dự đoán của một trận. Được sửa tới hạn chót.
- Hạn chót và khóa do server quyết định.
- Chấm điểm 5/3/2/0 theo luật có phiên bản. Chỉ chấm khi hai nguồn dữ liệu khớp nhau. Có sổ điểm (ledger) với bút toán đảo.
- Chấm lại tự động trong 72 giờ, sau đó chấm lại thủ công có người duyệt thứ hai.
- Xử lý trận bất thường theo DEC-026.
- Thống kê cộng đồng sau khi khóa.
- Leaderboard theo trận và theo mùa.
- Trang luật PRED-05.
- Vận hành ở ADM-12. Màn admin thuộc 19_ADM; luật nghiệp vụ của ADM-12 nằm ở chương này.

**Ngoài MVP:** xem 15.12.

**Quyết định áp dụng:**

| DEC | Áp dụng trong chương |
| --- | --- |
| DEC-002 | Bảng điểm 5/3/2/0 loại trừ. Tie-break. Luật là dữ liệu có `rule_version`. Không gọi là "trò chơi" hay "game". Không có vật phẩm hay giải thưởng. [XNBN X-03] |
| DEC-003 | Chấm khi hai provider khớp nhau sau `pred.scoring.settle_delay_minutes = 10`. Lệch thì giữ lại và duyệt tay hai người |
| DEC-024 | Chỉ trận chính thức của đội 1 nam MU. Trận giao hữu chỉ hiển thị, không cho dự đoán |
| DEC-025 | Tỷ số 90 phút cộng bù giờ, không tính hiệp phụ và luân lưu. Chấm tự động chỉ bật sau gate shadow |
| DEC-026 | Hạn chót, dời giờ, hoãn, bỏ dở, xử thắng, hủy |
| DEC-032 | Cửa sổ chấm lại tự động `pred.result.final_after_hours = 72` |
| DEC-033 | Ẩn dự đoán của người khác tới hạn chót. Thống kê cộng đồng khi có ≥ 20 dự đoán |
| DEC-034 | Leaderboard theo trận và theo mùa, tính theo giờ Việt Nam, mùa do admin cấu hình |
| DEC-035 | Leaderboard bạn bè: [V1] |
| DEC-055, DEC-056 | Điểm dự đoán chỉ đến từ chấm điểm. Không quy đổi sang Fan Point [V1] hay tiền ảo [V2]. Không có phần thưởng ở MVP |
| DEC-013, DEC-019, DEC-018, DEC-048 | Phạm vi; chặn trên leaderboard; mọi lứa tuổi, người dưới 18 tuổi theo chương 22 (giới hạn thời gian chơi, hiển thị phân loại độ tuổi MINR-04); token giới hạn khi bị suspended |
| DEC-022 (APR-002) | Dự đoán là trò chơi G2: phát hành sau khi có Giấy chứng nhận G2 và Giấy xác nhận thông báo phát hành (X-03); hiển thị phân loại độ tuổi `minr.game.age_rating = 00+` ở màn đầu PRED-01 và PRED-05 |

## 15.2. Yêu cầu

| HM-ID | Yêu cầu | Nguồn |
| --- | --- | --- |
| HM-PRED-001 | Server khóa dự đoán khi tới hạn chót `deadline_at = kickoff_at − pred.deadline.buffer_minutes`, dù client vẫn mở màn cũ | v2.0 §9.2; P-A1 A.4; DEC-026 |
| HM-PRED-002 | Dự đoán miễn phí, không cược, không giải thưởng, không bán lợi thế. Giao diện gọi là "Dự đoán" | v2.0 §9.1; DEC-002, DEC-056 |
| HM-PRED-003 | Luồng nhập: MATCH-02 → thẻ dự đoán → PRED-01 (chọn tỷ số, thấy hạn chót) → Xác nhận → PRED-02 | v2.0 §9.2 |
| HM-PRED-004 | Mỗi người dùng có tối đa một dự đoán chưa void cho mỗi trận. Sửa trước hạn chót sẽ tạo version mới. Chỉ bản cuối được chấm | v2.0 §9.2, §9.3; P-H HM-PRED-710 |
| HM-PRED-005 | Luật chấm được công bố ở PRED-05 trước khi người dùng tham gia. Lượt dự đoán chỉ mở khi đã có luật `published` | v2.0 §9.2; P-D2 HM-PRED-202 |
| HM-PRED-006 | Leaderboard MVP có hai scope: `fixture` (theo trận) và `season` (theo mùa), trên toàn cộng đồng | v2.0 §9.2; DEC-034 |
| HM-PRED-007 | Chấm điểm là hàm thuần, có phiên bản, deterministic, idempotent, có ledger và audit, được test đủ các trường hợp đúng, sai, hòa, hoãn, hủy, đổi giờ | v2.0 §25.1 |
| HM-PRED-008 | Tie-break được công bố và áp dụng nhất quán | v2.0 §9.3, §25.1; DEC-002 |
| HM-PRED-009 | Trận bất thường xử lý theo 15.3 mục C. Không tự gán tỷ số khi tỷ số không đến từ provider hoặc từ quyết định có duyệt hai người | v2.0 §9.3, AC 35; DEC-026 |
| HM-PRED-101 | Chưa có luật `published` thì PRED-01 ở trạng thái Dis, hiện `pred.entry.rules_unpublished`. PRED-04 hiện "Xếp hạng sẽ có khi luật tính điểm được công bố" | P-E E.9.4 |
| HM-PRED-102 | Hai stepper chọn từ 0 tới `pred.input.max_goals`, ban đầu để trống "–" (không mặc định 0–0). "Xác nhận" chỉ bật khi đã chọn đủ hai số | P-E E.9.4 |
| HM-PRED-103 | Đếm ngược dùng `deadline_at` và `server_now` do API trả về. Không lấy giờ máy làm chuẩn | P-E E.9.4; P-H HM-MATCH-714 |
| HM-PRED-104 | Đếm ngược về 0 khi sheet đang mở thì khóa UI ngay. Server từ chối thì hiện `pred.entry.locked`. Không giữ bản chờ gửi | P-E E.9.4 |
| HM-PRED-105 | Khi sửa, màn xác nhận hiện tỷ số cũ → mới. PRED-02 là biên nhận ghi giờ server | P-E E.9.4 |
| HM-PRED-106 | PRED-06 phát một lần cho mỗi cặp (thiết bị cài đặt, lượt dự đoán), hiện điểm kèm `rule_version` | P-E E.9.4; ASM-253 |
| HM-PRED-107 | Lượt bị void hiện "Dự đoán bị hủy, không tính điểm" kèm lý do. Trận bỏ dở đang chờ hiện "Đang chờ xử lý theo luật" | P-E E.9.4; DEC-026 |
| HM-PRED-201 | `locked` không bao giờ quay về `active`. `void` là trạng thái kết thúc | P-D2 D.11 |
| HM-PRED-202 | Lượt dự đoán gắn với một luật `published`. Chấm lại cùng bộ (prediction, rule_version, result_revision) không tạo bản ghi mới | P-D2 D.11 |
| HM-PRED-701 | Tỷ số để chấm là tỷ số khi hết thời gian thi đấu chính thức (90 phút cộng bù giờ) | DEC-025 |
| HM-PRED-702 | `pred.deadline.buffer_minutes = 5` | DEC-026 |
| HM-PRED-703 | Trận bắt đầu sớm: khóa ở mốc sớm hơn trong hai mốc `deadline_at` và lần đầu nhận trạng thái live | P-H H.7; DEC-026 |
| HM-PRED-704 | Dời giờ trước khi khóa: giữ dự đoán và tính lại hạn chót. Hạn chót mới đã qua thì khóa ngay. Báo cho người đã dự đoán khi giờ đổi từ `pred.kickoff_change.notify_threshold_minutes = 15` phút trở lên | DEC-026 |
| HM-PRED-705 | Hoãn chưa có ngày mới: void cả lượt. Khi có lịch mới thì mở lượt mới | DEC-026 |
| HM-PRED-706 | Bỏ dở: chờ tối đa `pred.result.pending_max_days = 14` ngày. Đá tiếp từ phút dừng thì giữ dự đoán và chấm theo kết quả cuối. Đá lại từ đầu thì void và mở lượt mới. Quá 14 ngày thì void. Xử thắng và hủy: void | DEC-026 |
| HM-PRED-707 | Chấm sau `pred.scoring.settle_delay_minutes = 10` kể từ khi trận vào nhóm kết thúc, và chỉ khi hai provider khớp nhau | DEC-003, DEC-025 |
| HM-PRED-708 | Sửa kết quả trong `pred.result.final_after_hours = 72`: tự chấm lại bằng bút toán đảo. Sau mốc này: chỉ chấm lại thủ công, cần người thứ hai duyệt, có audit | DEC-032 |
| HM-PRED-709 | Tỷ số nhập là số nguyên 0…`pred.input.max_goals = 20`. Ngoài khoảng trả 422 | P-H H.7 |
| HM-PRED-710 | Sửa tối đa `pred.edit.rate_limit_per_minute = 10` lần/phút. Version chỉ tăng khi tỷ số đổi | P-H H.7 |
| HM-PRED-711 | Không API nào trả dự đoán của người khác hay thống kê trước khi khóa. Sau khi khóa chỉ có thống kê tổng hợp theo HM-PRED-719 | DEC-033 |
| HM-PRED-712 | Không mở dự đoán cho trận không có MU hoặc trận giao hữu | DEC-024 |
| HM-PRED-713 | Tín hiệu nhiều tài khoản chỉ tạo cờ để người duyệt xem. Loại khỏi xếp hạng chỉ sau kết luận của người duyệt, và người dùng được kháng nghị | P-H H.7 |
| HM-PRED-714 | Luật áp cho một lượt được ghim khi lượt mở: là bản `published` mới nhất có `effective_from ≤` thời điểm mở. Luật publish sau đó không áp cho lượt đã mở | P-H H.8 (đã sửa, xem 15.13) |
| HM-PRED-715 | Có thực thể lượt dự đoán `prediction_rounds` cho mỗi (fixture, round_no). Một fixture có tối đa một lượt chưa void | Mới (DEC-026) |
| HM-PRED-716 | Kết quả để chấm (`prediction_round_results`) có `result_revision` tăng dần. Nguồn duy nhất là kết quả `final`/`corrected` do 14_MATCH chốt (đối soát hai provider hoặc override có duyệt hai người). Ngoại lệ: quyết định `rescore` thủ công sau cửa sổ 72 giờ, có duyệt hai người (DEC-032) | Mới (DEC-003) |
| HM-PRED-717 | Lượt đã kết thúc mà chưa nhận kết quả `final` từ 14_MATCH quá `pred.held.alert_after_minutes = 60` phút thì chuyển `held` (`awaiting_match_result`), tạo cảnh báo vận hành. PRED không tự đối soát nguồn và không có luồng tự chốt riêng | Mới (DEC-003) |
| HM-PRED-718 | PRED không có gate chấm riêng: chấm ngay khi nhận kết quả đã được admin xác nhận từ 14_MATCH (APR-002, DEC-025) | Mới (DEC-025) |
| HM-PRED-719 | Sau khi khóa: khi lượt có ≥ `pred.crowd.min_participants = 20` dự đoán thì hiện phân bố thắng/hòa/thua và `pred.crowd.top_scores_count = 5` tỷ số phổ biến | Mới (DEC-033) |
| HM-PRED-720 | Mùa do admin cấu hình trong bảng `prediction_seasons`, ranh giới 00:00 giờ Việt Nam, các mùa không chồng nhau | Mới (DEC-034) |
| HM-PRED-721 | Điều kiện xuất hiện trên leaderboard; che tên người bị chặn | Mới (DEC-019) |
| HM-PRED-722 | Leaderboard lấy ledger làm nguồn sự thật. Có cache và job đối soát | Mới (P-H H.9) |
| HM-PRED-723 | Đóng mùa bằng snapshot có version. Chấm lại thủ công sau đó tạo snapshot version mới | Mới (P-G G.2) |
| HM-PRED-724 | Nội dung PRED-05 và các chuỗi của module tuân 15.3 mục G. Cấm từ vựng cá cược và các từ "trò chơi", "game" | Mới (DEC-002; 01 §1.6.6) |
| HM-PRED-725 | Kill switch `feature.pred.enabled` (X-03) tắt toàn bộ bề mặt người dùng của PRED | Mới (DEC-002) |
| HM-PRED-726 | API thống kê dự đoán cho hồ sơ, áp mức hiển thị do 11_PROF quản lý | Mới (DEC-005) |
| HM-PRED-727 | Loại khỏi leaderboard bằng moderation action `pred_leaderboard_exclusion` (18_MODR), có kháng nghị một cấp | Mới (HM-PRED-713) |

## 15.3. Quy tắc nghiệp vụ

### A. Lượt dự đoán, hạn chót, nhập liệu

1. **Mở lượt.** Lượt dự đoán (round) được tạo khi có đủ bốn điều kiện:
   - fixture thuộc phạm vi `match.coverage.competition_policy = all_official` (14_MATCH) và không phải giao hữu;
   - status là `scheduled` hoặc `time_tbd`;
   - fixture chưa có lượt nào chưa void;
   - có luật `published`.

   Khi tạo lượt: `round_no` bằng số lớn nhất hiện có cộng 1, ghim `rule_version_id` (HM-PRED-714). Lượt được tạo kể cả khi `feature.pred.enabled = false`.
2. **Nhận dự đoán.** Lượt nhận dự đoán khi và chỉ khi, đọc trong transaction ghi:
   - lượt ở trạng thái `open`;
   - `kickoff_confirmed = true`;
   - giờ server (`Clock`) `< deadline_at`.

   Giờ client bị bỏ qua. `time_tbd` trả 409 `PRED_FIXTURE_NOT_OPEN`.
3. **Hạn chót.** `deadline_at = kickoff_at − pred.deadline.buffer_minutes`, với `kickoff_at` là giá trị mới nhất từ 14_MATCH.
   - Đổi `pred.deadline.buffer_minutes` qua admin config: tính lại cho mọi lượt `open`.
   - Nhận status live (`live_1h`, `halftime`, `live_2h`, `break_et`, `live_et`, `break_pen`, `penalties`) trước hạn chót: khóa ngay (HM-PRED-703).
4. **Dời giờ** (status vẫn `scheduled`, chỉ đổi `kickoff_at`):
   - Lượt `open`: tính lại `deadline_at`. Hạn chót mới ≤ now thì khóa ngay.
   - Lượt `locked`: giữ khóa, kể cả khi trận dời muộn hơn.
   - Khi |giờ mới − giờ cũ| ≥ `pred.kickoff_change.notify_threshold_minutes = 15` phút và lượt còn `open`: phát `prediction.kickoff_changed` cho người đã dự đoán.
5. **Tỷ số nhập.** Hai số nguyên `home_score`, `away_score` trong khoảng 0…`pred.input.max_goals = 20`. Sai kiểu hoặc ngoài khoảng trả 422 `VALIDATION_FAILED`.
6. **Gửi và sửa.** `PUT /fixtures/{id}/prediction` là upsert:
   - chưa có dự đoán: tạo bản ghi `version = 1`;
   - tỷ số khác bản hiện tại: `version + 1` và ghi `prediction_revisions`;
   - tỷ số trùng bản hiện tại: trả 200 với bản hiện tại, không tạo version.

   Không có thao tác rút dự đoán (CR-022 chưa duyệt). Rate limit `pred.edit.rate_limit_per_minute = 10` mỗi người dùng.
7. **Quyền gửi.**
   - Tài khoản `active` và `restricted` được dự đoán. Restrict chỉ chặn UGC (18_MODR).
   - Token giới hạn của tài khoản `suspended` (DEC-048) trả 403 `ACCOUNT_SUSPENDED`.
   - Tài khoản đang chờ xóa bị ẩn, không dùng app (20_PRIV).
8. **Offline.** Không bao giờ xếp hàng dự đoán. Nút ở trạng thái Dis kèm "Cần kết nối mạng để lưu dự đoán". Không dùng optimistic UI (01 §1.6.4).

### B. Chấm điểm

9. **Tỷ số chấm (DEC-025).** Lấy tỷ số khi hết thời gian thi đấu chính thức. Không tính hiệp phụ và luân lưu. 14_MATCH chuẩn hóa thành `regulation_score` cho từng provider:
   - football-data.org: `score.regularTime` khi `duration` khác `REGULAR`, ngược lại `score.fullTime`;
   - API-Football: `score.fulltime`;
   - trận nhập tay: tỷ số 90 phút do admin nhập.
   Kết quả chỉ được dùng để chấm sau khi Match Data Operator xác nhận ở ADM-11 (DEC-025, APR-002).
10. **Bảng điểm `rule_version = 1`** (DEC-002). Chấm loại trừ, lấy bậc cao nhất đạt được:

| Bậc (`tier`) | Điều kiện, với (h_p, a_p) là dự đoán và (h_r, a_r) là tỷ số chấm | Điểm |
| --- | --- | --- |
| `exact` | h_p = h_r và a_p = a_r | 5 |
| `goal_difference` | Đúng kết quả và h_p − a_p = h_r − a_r | 3 |
| `outcome` | sign(h_p − a_p) = sign(h_r − a_r) | 2 |
| `miss` | Sai kết quả | 0 |

Hệ quả cần ghi rõ ở PRED-05: dự đoán hòa đúng nhưng sai tỷ số luôn được 3 điểm, vì hiệu số của mọi trận hòa đều bằng 0. Đúng số bàn của riêng một đội không có điểm.

11. **Ví dụ chuẩn** (cũng là test vector, TC-PRED-020):

| TV | Dự đoán | Tỷ số chấm | Bậc | Điểm |
| --- | --- | --- | --- | --- |
| TV-01 | 2–1 | 2–1 | exact | 5 |
| TV-02 | 2–1 | 3–2 | goal_difference | 3 |
| TV-03 | 2–1 | 1–0 | goal_difference | 3 |
| TV-04 | 2–1 | 3–1 | outcome | 2 |
| TV-05 | 2–1 | 4–0 | outcome | 2 |
| TV-06 | 1–1 | 0–0 | goal_difference (hòa) | 3 |
| TV-07 | 0–0 | 0–0 | exact | 5 |
| TV-08 | 1–1 | 3–3 | goal_difference (hòa) | 3 |
| TV-09 | 2–1 | 1–1 | miss | 0 |
| TV-10 | 1–1 | 2–1 | miss | 0 |
| TV-11 | 2–1 | 1–2 | miss | 0 |
| TV-12 | 2–1 | 2–3 | miss (đúng bàn đội nhà vẫn 0) | 0 |
| TV-13 | 0–2 | 1–3 | goal_difference | 3 |
| TV-14 | 0–1 | 0–3 | outcome | 2 |
| TV-15 | 1–1; 90' + bù giờ 1–1, sau hiệp phụ 2–1, có luân lưu | 1–1 | exact | 5 |
| TV-16 | 2–1; 90' + bù giờ 1–1, sau hiệp phụ 2–1 | 1–1 | miss | 0 |
| TV-17 | 2–1; trận hoãn | — | void | 0 dòng score, 0 dòng ledger |
| TV-18 | 2–1; kết quả 2–1 sửa thành 2–2 trong 72 giờ | 2–2 | miss | Ledger: −5 (đảo), +0 → tổng 0 |
| TV-19 | 1–0; kết quả 1–0 sửa thành 2–1 trong 72 giờ | 2–1 | goal_difference | Ledger: −5, +3 → tổng 3 |
| TV-20 | Job chấm chạy hai lần, kể cả song song | — | — | Số dòng và tổng ledger không đổi |
| TV-21 | Lượt ghim v1, sau đó v2 được publish | — | — | Chấm theo v1 |

12. **Luật là dữ liệu.** `prediction_rule_versions.rules` theo schema:
    ```json
    {"schema":1,"score_basis":"regular_time",
     "tiers":[{"code":"exact","points":5},{"code":"goal_difference","points":3},{"code":"outcome","points":2},{"code":"miss","points":0}],
     "tie_break":["points","exact_count","outcome_count"],"ranking":"competition_1224"}
    ```
    - Validator yêu cầu: điểm là số nguyên ≥ 0, không tăng theo thứ tự bậc, đúng bốn bậc như trên, `score_basis = regular_time`.
    - Điểm không phải tham số config. Đổi điểm phải qua CR có APR, tạo version mới (15.4.3).
    - Version 1 được seed bằng migration với `approval_ref = APR-001`.
13. **Thuật toán chấm** (hàm thuần, không I/O): input là (dự đoán bản cuối trước khi khóa, tỷ số chấm của `result_revision` hiện hành, rules của version đã ghim). Output là (`tier`, `points`, `breakdown`).
14. **Ghi điểm (idempotent).** Mỗi lượt được chấm dưới `pg_advisory_xact_lock(round_id)`, theo lô `pred.scoring.batch_size = 1000` (mới) dự đoán mỗi transaction. Với mỗi dự đoán `locked`:
    - insert `prediction_scores`, unique (prediction_id, rule_version_id, result_revision);
    - insert `score_ledger` với `idempotency_key = pred:award:{prediction_id}:{rule_version}:{result_revision}`. Dòng điểm 0 vẫn được ghi;
    - chuyển dự đoán sang `scored`.

    Gặp conflict ở unique thì bỏ qua (`ON CONFLICT DO NOTHING`). Lượt chuyển `settled` sau khi lô cuối commit. Outbox `prediction.scored` có dedupe `pred:{round_id}:{rule_version}:{result_revision}:scored`.
15. **Chấm lại.** Cùng transaction với từng dự đoán:
    - ghi bút toán đảo `pred:reverse:{prediction_id}:{rule_version}:{old_revision}` với `delta = −điểm cũ`, `reversal_of` trỏ dòng cũ;
    - đặt score cũ `superseded`;
    - chạy lại bước 13–14 với revision mới;
    - dự đoán chuyển `rescored`, `score_revision + 1`.

    Không sửa hay xóa dòng ledger nào: ledger là append-only, có trigger chặn UPDATE và DELETE.
16. **Void sau khi đã chấm.** Ghi bút toán đảo cho mọi score `active`, đặt chúng `superseded`, dự đoán chuyển `void`. Không ghi score mới.

### C. Trận bất thường và phản ứng với trạng thái fixture

17. Bảng phản ứng của lượt trước status chuẩn hóa từ 14_MATCH (sự kiện `fixture.updated`):

| Status fixture | Lượt `open` | Lượt `locked` | Lượt `settling`, `held` | Lượt `settled` |
| --- | --- | --- | --- | --- |
| `scheduled` | Tính lại hạn chót (mục 3–4) | Giữ khóa. Nếu đang chờ quyết định bỏ dở: xem dòng `abandoned` | Về `locked`, hủy hẹn chấm, tạo case | Tạo case ADM-12 |
| `time_tbd` | Ngừng nhận (409 `PRED_FIXTURE_NOT_OPEN`), giữ dự đoán | Không đổi | Như dòng `scheduled` | Tạo case |
| live, `halftime`, `suspended` | Khóa ngay | Không đổi | Về `locked` nếu rời nhóm kết thúc | Tạo case |
| `finished`, `finished_aet`, `finished_pen` | Khóa rồi chuyển `settling` | `settling`: ghi `finished_at` lần đầu, `settle_due_at = finished_at + pred.scoring.settle_delay_minutes`, `final_at = finished_at + pred.result.final_after_hours` | Không đổi | Kiểm tra sửa kết quả (mục 22) |
| `abandoned` | Khóa | Đặt `awaiting_decision_until = now + pred.result.pending_max_days` | Về `locked` và đặt như cột trước | Tạo case |
| Sau `abandoned`, status chuyển sang live hoặc nhóm kết thúc (đá tiếp) | — | Xóa `awaiting_decision_until`, xử lý bình thường | — | — |
| Sau `abandoned`, status chuyển sang `scheduled`, `time_tbd` hoặc `postponed` (đá lại) | — | void `abandoned_replayed`. Mở lượt mới theo mục 1 | Như cột trước | — |
| `postponed` | void `postponed` | void `postponed` | void `postponed` | Tạo case |
| `cancelled` | void `cancelled` | void `cancelled` | void `cancelled` | Tự void có đảo điểm nếu now < `final_at`; sau đó tạo case |
| `awarded` | void `awarded` | void `awarded` | void `awarded` | Như dòng `cancelled` |
| `unknown` | Khóa nếu now ≥ `deadline_at`, còn lại không đổi | Không đổi | Không đổi | Không đổi |

18. Job `pred.abandoned_expiry` chạy mỗi giờ. Lượt có `awaiting_decision_until ≤ now` thì void `abandoned_expired`.
19. Void là một chiều. Dự đoán và lượt đã void không bao giờ quay lại `active`. Khi có lịch mới, lượt mới có `round_no + 1`, người dùng dự đoán lại từ đầu. Dự đoán void cũ vẫn giữ trong lịch sử (PRED-03, tab "Bị hủy").
20. "Tạo case" nghĩa là ghi một `prediction_resolutions` ở trạng thái `pending`, `kind = review`, kèm dữ liệu nguồn hiện hành, rồi cảnh báo vận hành. Trạng thái của lượt không đổi cho tới khi hai người xử lý xong.

### D. Chốt kết quả (settlement), giữ lại, duyệt hai người

21. **Chốt kết quả do 14_MATCH thực hiện.** PRED không đọc tỷ số của từng provider. Khi nhận `fixture.result_final` (revision 1) từ 14_MATCH, job `pred.settle`:
    - tạo `prediction_round_results` revision 1 với `source = match_final`, lưu `match_result_revision`;
    - chấm điểm (mục 14);
    - chuyển lượt sang `settled`.
    14_MATCH chỉ phát `fixture.result_final` sau khi Match Data Operator xác nhận kết quả ở ADM-11 (APR-002, DEC-025; trận nhập tay cần hai người). Trạng thái dẫn tới void (`postponed`, `cancelled`, `awarded`) cũng chỉ tới PRED sau khi được xác nhận (HM-MATCH-728). Lượt `settling` chưa nhận kết quả quá `pred.held.alert_after_minutes = 60` phút thì chuyển `held` (`awaiting_match_result`) và cảnh báo; người dùng thấy "Đang chấm điểm". Kết quả tới thì lượt `held` tự chuyển `settled`.
22. **Sửa kết quả.** Khi nhận `fixture.result_corrected` từ 14_MATCH:
    - `corrected_at < final_at` (trong `pred.result.final_after_hours = 72` giờ, DEC-032): tạo revision mới (`source = match_corrected`) và chấm lại tự động (mục 15);
    - `corrected_at ≥ final_at` (override tay sau cửa sổ ở 14_MATCH): tạo case `review`. Chỉ chấm lại khi một quyết định `rescore` được duyệt hai người (mục 23).
23. **Quyết định thủ công** (`prediction_resolutions`), thực hiện ở ADM-12:

| `kind` | Khi nào | Nội dung đề xuất | Khi duyệt |
| --- | --- | --- | --- |
| `settle` | Không dùng | — | Kết quả do 14_MATCH chốt (override `result` ở ADM-11) |
| `rescore` | Lượt `settled` có case `review` từ sửa kết quả sau `final_at` | `home`, `away` theo kết quả đã sửa của 14_MATCH, lý do | Revision mới với `source = manual`, chấm lại (mục 15). Audit `pred.rescore_executed` |
| `void` | Lượt `held` hoặc `settled` có căn cứ DEC-026 mà nguồn không phản ánh | `void_reason` thuộc tập ở mục 17, lý do | Void lượt (mục 16) |
| `review` | Hệ thống tạo (mục 20, 22) | — | Đóng bằng `dismiss`, hoặc bằng một quyết định `rescore` hay `void` |

Quy tắc duyệt:
- Người đề xuất cần quyền `pred.ops.propose`. Người duyệt cần quyền `pred.ops.approve` và phải khác người đề xuất. Cùng người thì trả 409 `PRED_SECOND_APPROVER_REQUIRED` (mới).
- Server kiểm cả hai điều kiện, không chỉ UI.
- Mỗi lượt có tối đa một đề xuất `settle`/`rescore`/`void` ở `pending` (partial unique). Đề xuất bị `rejected` không có tác dụng. Đề xuất được duyệt thì case `review` đang mở của lượt cũng đóng theo.
- `dismiss` một case `review` không đổi điểm nên chỉ cần một người có `pred.ops.approve`, bắt buộc ghi lý do, có audit.
- Không có thao tác sửa điểm tay của từng người dùng. Mọi thay đổi điểm đều đi qua tỷ số chấm hoặc void.
24. **Cảnh báo.** Lượt ở `held` quá `pred.held.alert_after_minutes = 60` (mới) thì báo kênh vận hành và hiện trên ADM-02 (19_ADM). Trong lúc chờ, người dùng thấy "Đang chấm điểm".
25. **Không có chấm tự động không người xác nhận** (APR-002): mọi kết quả đi qua màn xác nhận ADM-11 của 14_MATCH; `match.settle.auto_enabled = false` cố định ở MVP. PRED không có flag chấm riêng.
### E. Thống kê cộng đồng (DEC-033)

26. Trước khi khóa: API không trả dự đoán của người khác, số người đã dự đoán, phân bố hay bất kỳ thống kê nào.
27. Thống kê được tính một lần khi lượt khóa và lưu vào `prediction_rounds.crowd`. Chỉ đếm dự đoán của tài khoản đủ điều kiện leaderboard (mục 31) tại thời điểm khóa.
    - Có ≥ `pred.crowd.min_participants = 20` dự đoán: lưu `participants`, `outcome_pct {home, draw, away}` và `top_scores` gồm `pred.crowd.top_scores_count = 5` tỷ số nhiều nhất, mỗi tỷ số kèm `pct`.
    - Phần trăm là số nguyên, làm tròn theo largest remainder để tổng bằng 100.
    - Hai tỷ số cùng số lượt thì xếp theo `home` tăng dần, rồi `away` tăng dần.
    - Dưới ngưỡng thì `crowd = null` và UI hiện "Chưa đủ dự đoán để hiển thị thống kê".
28. Dự đoán cá nhân của người khác không được hiển thị ở bất kỳ đâu trong MVP, kể cả sau khi khóa. Leaderboard chỉ hiện hạng, nickname, avatar và điểm.

### F. Leaderboard

29. **Scope `fixture`.** Lấy từ score `active` của lượt `settled` hiện hành của fixture. Lượt chưa `settled` thì trả `status = pending`, UI hiện "Đang chấm điểm".
30. **Scope `season`.** Mùa nằm trong bảng `prediction_seasons`: `key`, `name`, `starts_at`, `ends_at`, nhập theo ngày giờ Việt Nam và lưu UTC.
    - Ranh giới mùa là 00:00 Asia/Ho_Chi_Minh. Các mùa không được chồng nhau (exclusion constraint).
    - Lượt thuộc mùa nếu `kickoff_at` (tại lúc chấm lần đầu) nằm trong [`starts_at`, `ends_at`). `season_id` được ghi vào ledger. Lượt không thuộc mùa nào chỉ có leaderboard theo trận.
    - Ví dụ hư cấu: mùa bắt đầu 01/08/2026 00:00 giờ Việt Nam = `2026-07-31T17:00:00Z`. Trận có kickoff `2026-07-31T17:30:00Z` (00:30 ngày 01/08 giờ Việt Nam) thuộc mùa. Trận có kickoff `2026-07-31T16:45:00Z` (23:45 ngày 31/07) không thuộc mùa.
    - Sửa mùa: sau `starts_at` không đổi được `starts_at`. `ends_at` chỉ đổi được khi chưa tới, và giá trị mới phải ≥ now.
31. **Điều kiện xuất hiện** (HM-PRED-721):
    - có ≥ 1 score `active` trong kỳ;
    - tài khoản `active` hoặc `restricted`.

    Loại khỏi bảng:
    - tài khoản `suspended`, trong thời gian bị đình chỉ;
    - tài khoản đang chờ xóa;
    - tài khoản đã xóa: gỡ hẳn, ledger giữ với user đã pseudonymize (20_PRIV);
    - tài khoản test hoặc synthetic (cờ do 10_AUTH quản lý);
    - người có action `pred_leaderboard_exclusion` đang hiệu lực cho mùa đó, áp cho cả leaderboard theo trận của các trận trong mùa.

Người chỉ có cờ nghi vấn (chưa kết luận) vẫn hiện.
32. **Xếp hạng** (DEC-002):
    - so lần lượt `points`, `exact_count`, `outcome_count`. `outcome_count` là số score có điểm > 0, tức gồm cả `exact` và `goal_difference` (ASM-254);
    - bằng nhau ở cả ba tiêu chí thì đồng hạng kiểu 1-2-2-4, hiển thị "=2";
    - trong nhóm đồng hạng, thứ tự hiển thị theo `user_id`. Thứ tự này không mang nghĩa xếp hạng.

Ví dụ:

| Người dùng | Điểm | exact_count | outcome_count | Hạng |
| --- | --- | --- | --- | --- |
| A | 42 | 5 | 12 | 1 |
| B | 40 | 4 | 13 | =2 |
| C | 40 | 4 | 13 | =2 |
| D | 40 | 3 | 14 | 4 |
| E | 38 | 6 | 11 | 5 |

33. **Quanh tôi.** Trả hạng của tôi kèm `pred.leaderboard.around_me_window = 3` người phía trên và 3 người phía dưới theo thứ tự hiển thị. Chưa đủ điều kiện xuất hiện thì trả `me = null`, UI hiện "Bạn chưa có điểm trong kỳ này".
34. **Phân trang.** Keyset trên (rank, user_id), `pred.leaderboard.page_size = 50`.
35. **Cache.**
    - Mùa đang mở có Redis sorted set `lb:season:{season_id}`:
      - score tổng hợp = `points·10^8 + exact_count·10^4 + outcome_count`;
      - hạng = 1 + số phần tử có score tổng hợp lớn hơn;
      - cập nhật sau khi mỗi lô chấm commit (consumer của `prediction.scored`, `prediction.voided`);
      - gỡ hoặc thêm phần tử khi có `user.status_changed`, `user.erased` hoặc action loại trừ.
    - Trang top cache `pred.leaderboard.cache_ttl_seconds = 60`.
    - Che tên người bị chặn (mục 36) làm lúc trả response cho từng người xem, không làm trong cache.
36. **Chặn** (DEC-019). Người bị chặn vẫn được xếp hạng đầy đủ. Với người chặn, dòng đó hiện "Người dùng đã chặn", avatar mặc định và không bấm vào được hồ sơ. Áp theo cả hai chiều chặn.
37. **Đối soát.** Job `pred.leaderboard_reconcile` chạy hằng đêm, tính lại từ `score_ledger` và `prediction_scores`, so với Redis và snapshot. Có lệch thì:
    - cảnh báo `pred_leaderboard_mismatch`;
    - dựng lại Redis từ DB;
    - không bao giờ sửa ledger.
38. **Đóng mùa.** Tại `ends_at + pred.result.final_after_hours`:
    - job `pred.season_close` tạo `leaderboard_snapshots` version 1 (bất biến) và `leaderboard_entries`;
    - mùa chuyển `closed`. Từ đó đọc từ snapshot.

    Chấm lại thủ công làm đổi điểm trong mùa đã đóng thì tạo snapshot version mới, `supersedes_id` trỏ bản cũ, có audit `pred.snapshot_superseded`.

### G. Trang luật PRED-05 và ngôn từ

39. PRED-05 hiển thị từ luật đang áp. Điểm lấy từ `rules`, không viết cứng trong chuỗi. Nội dung gồm:
    1. `pred.disclaimer`: miễn phí, không cược, không thưởng tiền, không vật phẩm hay giải thưởng.
    2. Ai dự đoán được trận nào: trận chính thức của MU; không có trận giao hữu.
    3. Hạn chót: giờ bóng lăn trừ {buffer} phút. Khóa sớm nếu trận bắt đầu sớm. Sửa được tới hạn chót, chỉ bản cuối được tính.
    4. Tỷ số dùng để chấm: 90 phút cộng bù giờ, không tính hiệp phụ, không tính luân lưu.
    5. Bảng điểm, kèm ít nhất các ví dụ TV-01, TV-03, TV-04, TV-06, TV-12, TV-15.
    6. Khi nào có điểm: khoảng {settle_delay} phút sau khi trận kết thúc, khi hai nguồn dữ liệu khớp nhau; có thể lâu hơn nếu cần đối chiếu. Điểm có thể được điều chỉnh trong {final_after_hours} giờ nếu nguồn sửa kết quả.
    7. Trận dời giờ, hoãn, bỏ dở, xử thắng, hủy (mục 17).
    8. Xếp hạng: theo trận và theo mùa, giờ Việt Nam, tie-break, đồng hạng 1-2-2-4.
    9. Công bằng: không ai xem được dự đoán của người khác trước khi khóa; thống kê cộng đồng sau khóa khi có từ {min_participants} dự đoán; dùng nhiều tài khoản có thể bị loại khỏi xếp hạng sau khi xem xét, và người dùng được kháng nghị.
    10. `rule_version` và ngày hiệu lực.
40. Mọi chuỗi `pred.*` không được chứa: "cược", "kèo", "nhà cái", "tỷ lệ cược", "ăn tiền", "trò chơi", "game", "chơi", "thắng thưởng". CI có lint trên bảng chuỗi. Không gọi điểm là "tiền" hay "xu".

### H. Kill switch (X-03)

41. Khi `feature.pred.enabled = false`:
    - **Ẩn trên giao diện:** segment "Xếp hạng dự đoán" ở tab Match, thẻ dự đoán ở MATCH-02, CTA dự đoán ở Home (H1/H3), mục "Dự đoán của tôi" và khối thống kê dự đoán trên hồ sơ.
    - **API người dùng của PRED:** trả 403 `FEATURE_DISABLED`.
    - **Thông báo `prediction.*`:** không tạo.
    - **Vẫn chạy:** job mở, khóa, void, chốt kết quả, chấm điểm, để dữ liệu nhất quán khi bật lại. Admin API vẫn hoạt động.
    - Xuất dữ liệu (20_PRIV) vẫn gồm dữ liệu dự đoán.

## 15.4. Trạng thái

### 15.4.1. Lượt dự đoán (`prediction_rounds.status`)

| Trạng thái | Ý nghĩa | Chuyển tới | Trigger, actor | Tác dụng phụ (cùng transaction) |
| --- | --- | --- | --- | --- |
| `open` | Có thể nhận dự đoán (mục 2) | `locked`, `void` | Job `pred.lock_due` mỗi phút khi `deadline_at ≤ now`; `fixture.updated` (live, abandoned, finished); void theo mục 17 | Khi khóa: ghi `locked_at`, tính `crowd`, chuyển mọi dự đoán `active` sang `locked`, outbox `prediction.round_locked` |
| `locked` | Đã khóa, chờ kết thúc hoặc chờ quyết định trận bỏ dở | `settling`, `void` | `fixture.updated`; `pred.abandoned_expiry` | Outbox tương ứng |
| `settling` | Đã kết thúc, chờ kết quả `final` từ 14_MATCH | `settled`, `held`, `locked`, `void` | Sự kiện `fixture.result_final`; job `pred.settle` | Tạo result, chấm điểm |
| `held` | Quá 60 phút chưa có kết quả `final` từ 14_MATCH (`awaiting_match_result`) | `settled`, `void` | Kết quả tới (tự động); void có duyệt hai người | Outbox `prediction.round_held` khi vào trạng thái; audit khi void |
| `settled` | Đã có kết quả hiện hành và đã chấm | `settled` (chấm lại), `void` | Mục 22, 23 | Bút toán đảo; outbox `prediction.scored` với revision mới |
| `void` | Không tính điểm, trạng thái kết thúc | — | — | Đảo điểm nếu đã chấm; outbox `prediction.voided`; audit `pred.round_voided` |

Ràng buộc chung:
- Chuyển tiếp không có trong bảng thì domain service trả `STATE_TRANSITION_INVALID` và không đổi dữ liệu.
- Kiểm tra khóa luôn tính theo thời điểm request. Job chỉ đồng bộ cột (D.0 HM-DATA-204).

### 15.4.2. Dự đoán (`predictions.status`)

| Trạng thái | Chuyển tới | Trigger | Tác dụng phụ |
| --- | --- | --- | --- |
| `active` | `active` (sửa), `locked`, `void` | Người dùng PUT khi lượt đang nhận (mục 2); lượt khóa; lượt void | Sửa: `version + 1`, ghi `prediction_revisions` |
| `locked` | `scored`, `void` | Chấm (mục 14); void | Ghi score và ledger |
| `scored` | `rescored`, `void` | Chấm lại (mục 15); void (mục 16) | Bút toán đảo và bút toán mới |
| `rescored` | `rescored`, `void` | Như trên | `score_revision ≥ 2` |
| `void` | — | — | `voided_at`, `void_reason` |

Người dùng không bao giờ gửi trạng thái đích. PUT khi dự đoán hoặc lượt không còn nhận thì trả:
- `PRED_LOCKED`: lượt `locked`, `settling`, `held` hoặc `settled`, hoặc lượt `open` nhưng đã qua hạn chót;
- `PRED_FIXTURE_NOT_OPEN`: không có lượt nhận dự đoán, lượt void, `time_tbd`, hoặc trận ngoài phạm vi.

### 15.4.3. Phiên bản luật và quyết định thủ công

| Thực thể | Trạng thái | Chuyển tiếp hợp lệ | Ràng buộc |
| --- | --- | --- | --- |
| `prediction_rule_versions` | `draft` → `approved` → `published` → `retired` | Người duyệt ≠ người soạn. Publish cần `approval_ref` (APR của CR) và `effective_from ≥ now` | Publish version mới thì version trước chuyển `retired`, nhưng vẫn áp cho các lượt đã ghim nó. Audit `pred.rule_published` |
| `prediction_resolutions` | `pending` → `approved`, `rejected` hoặc `dismissed` | `approved` và `rejected` cần người thứ hai. `dismissed` chỉ cho `review`, do một người có `pred.ops.approve` kèm lý do | Mỗi lượt có tối đa một `pending`. Audit `pred.resolution_proposed`, `pred.resolution_decided` |

## 15.5. Màn hình

Các trạng thái chung L, Er, Off, ST, FF theo 01 §1.6.4 và P-E E.0. Bảng dưới chỉ ghi phần riêng của module.

| ID | Mục đích | Thành phần chính | Trạng thái đặc thù | Hành động → API |
| --- | --- | --- | --- | --- |
| Thẻ dự đoán trên MATCH-02, Home H1/H3 (khung thuộc 14, 01) | Lối vào và tóm tắt | Chưa dự đoán: "Dự đoán ngay". Đã dự đoán: "Bạn dự đoán h–a · Sửa". Đã khóa: tỷ số của tôi kèm thống kê cộng đồng. Đã chấm: điểm | Dis khi luật chưa publish (HM-PRED-101); hoãn hoặc hủy (HM-PRED-107); FF | `GET /fixtures/{id}/prediction` |
| PRED-01 Nhập/sửa (sheet) | Gửi hoặc sửa dự đoán | Hai stepper (HM-PRED-102); "Khóa lúc …" hoặc "Khóa sau hh:mm:ss" (HM-PRED-103); link PRED-05; `pred.disclaimer`; "Xác nhận"; khi sửa có xác nhận cũ → mới | Dis: luật chưa publish, đã khóa (`pred.entry.locked`), lượt void, `time_tbd`, offline; Q khi bị 429 | `PUT /fixtures/{id}/prediction` kèm `Idempotency-Key` |
| PRED-02 Biên nhận | Xác nhận đã lưu | Tỷ số đã lưu; "Đã lưu lúc {HH:mm:ss}" theo giờ server; "Sửa" tới hạn chót | — | — |
| PRED-03 Dự đoán của tôi | Lịch sử | Bốn tab: Đang mở, Đã khóa, Đã chấm (điểm, bậc, `rule_version`, ghi chú "đã điều chỉnh" nếu `score_revision ≥ 2`), Bị hủy (lý do) | E kèm CTA trận sắp tới | `GET /me/predictions?status=` |
| PRED-04 Xếp hạng | Leaderboard | Segment "Theo trận \| Theo mùa"; chọn trận (mặc định trận đã chấm gần nhất) hoặc mùa (mặc định mùa hiện hành); hạng ("=2"), nickname, avatar, điểm; dòng "Bạn" ghim đáy, bấm vào mở quanh tôi; link PRED-05 | Dis khi luật chưa publish; "Đang chấm điểm"; "Chưa có mùa xếp hạng"; E | `GET /leaderboards`, `GET /leaderboards/me`, `GET /prediction-seasons` |
| PRED-05 Luật dự đoán và tính điểm | Công bố luật | Nội dung theo mục 39 | E "Luật tính điểm chưa được công bố" | `GET /prediction-rules/current` |
| PRED-06 Reveal kết quả | Xem kết quả lần đầu | Tỷ số chấm đặt cạnh dự đoán; bậc; điểm; CTA PRED-04; hiệu ứng ≤ `pred.reveal.duration_ms = 1500` | Bật Reduce Motion thì hiện ngay (HM-PRED-106) | `GET /fixtures/{id}/prediction` |
| ADM-12 Vận hành dự đoán (19_ADM) | Vận hành PRED | Danh sách lượt theo trạng thái (lọc `held`, có case `review`); chi tiết lượt: kết quả hiện hành từ 14_MATCH (revision, nguồn chốt, link tới case ADM-11), lịch sử revision, số dự đoán; đề xuất và duyệt `rescore`/`void`/`dismiss`; quản lý phiên bản luật; quản lý mùa; hàng cờ nghi vấn | Nút duyệt ẩn với người đề xuất, server vẫn kiểm | Admin API ở 15.6 |

Deep link (P-E E.2): `/match/{fixture_id}/predict` mở MATCH-02 kèm PRED-01 sau khi kiểm quyền và lượt còn nhận; `/leaderboard/{scope}` mở PRED-04; `/predictions/me` mở PRED-03. Deep link không tự gửi dự đoán (HM-NAV-009).

## 15.6. API và realtime

Quy ước chung (envelope, lỗi, cursor, idempotency, rate limit) theo 03 và P-F F.1–F.4. Prefix `/api/v1`. Mọi API người dùng của PRED trả 403 `FEATURE_DISABLED` khi `feature.pred.enabled = false`.

| Method, path | Quyền | Request chính | Response chính | Lỗi | Idem | RL |
| --- | --- | --- | --- | --- | --- | --- |
| GET /fixtures/{id}/prediction | user | — | `server_now`; `round {id, round_no, status, accepting, kickoff_at, deadline_at, locked_at, rule_version, void_reason, awaiting_decision}`; `my_prediction {id, home_score, away_score, version, status, updated_at}` hoặc null; `result {home, away, result_revision, is_final}` hoặc null; `my_score {points, tier, rule_version, result_revision, adjusted}` hoặc null; `crowd` hoặc null (chỉ khi lượt đã khóa) | 404 | — | read |
| PUT /fixtures/{id}/prediction | user (`active`, `restricted`) | `{home_score, away_score}`; `If-Match` tùy chọn | 200 `my_prediction` và `round` | 400 thiếu key; 403 `ACCOUNT_SUSPENDED`, `FEATURE_DISABLED`; 404; 409 `PRED_LOCKED`, `PRED_FIXTURE_NOT_OPEN`, `PRED_RULE_NOT_PUBLISHED`; 412; 422; 429 | IK bắt buộc | `pred.edit.rate_limit_per_minute` |
| GET /me/predictions?status=open\|locked\|scored\|void | user | cursor | Danh sách gồm fixture tóm tắt, dự đoán, điểm, `rule_version`, `void_reason` | 400 `CURSOR_INVALID` | — | read |
| GET /prediction-rules/current; GET /prediction-rules/{version} | user | — | `version`, `rules`, `effective_from`, `published_at` | 404 khi version chưa publish | — | read |
| GET /prediction-seasons | user | — | Danh sách mùa `scheduled`/`active`/`closed`, `is_current` | — | — | read |
| GET /leaderboards?scope=fixture&fixture_id= hoặc ?scope=season&season_id= | user | cursor; thiếu `season_id` thì lấy mùa hiện hành | `status` (`pending`, `live`, `closed`), `snapshot_version`, `entries[{rank, tied, user {id, nickname, avatar} hoặc masked, points, exact_count, outcome_count}]` | 400 scope không hỗ trợ; 404 | — | read |
| GET /leaderboards/me?scope=&fixture_id=&season_id= | user | — | `me {rank, tied, points, …}` hoặc null; `around[]` | Như trên | — | read |
| GET /users/{id}/prediction-stats | user | — | `season_points`, `season_rank`, `scored_count`, `exact_count`; áp mức hiển thị của 11_PROF | 404 nếu bị chặn hoặc ẩn | — | read |
| GET /admin/prediction/rounds?status=&has_review= ; GET /admin/prediction/rounds/{id} | `pred.ops.read` | cursor | Lượt, nguồn, revision, resolution | — | — | adm |
| POST /admin/prediction/rounds/{id}/resolutions | `pred.ops.propose` | `{kind: settle\|rescore\|void, home?, away?, void_reason?, reason, evidence}` | 201 resolution `pending` | 409 `STATE_TRANSITION_INVALID`, đã có `pending`; 422 | IK | adm |
| POST /admin/prediction/resolutions/{id}/approve, /reject, /dismiss | `pred.ops.approve` | `{note}` | Resolution đã quyết; lượt sau khi xử lý | 409 `PRED_SECOND_APPROVER_REQUIRED`, `STATE_TRANSITION_INVALID` | nat | adm |
| POST /admin/prediction-rules; POST /admin/prediction-rules/{id}/approve; POST /admin/prediction-rules/{id}/publish | `pred.rule.manage`; `pred.rule.approve`; `pred.rule.manage` | `rules` (validator ở mục 12), `approval_ref`, `effective_from` | Rule version | 409 `PRED_SECOND_APPROVER_REQUIRED`; 422 | IK; nat; nat | adm |
| POST /admin/prediction-seasons; PATCH /admin/prediction-seasons/{id} | `pred.season.manage` | `{key, name, starts_on, ends_on}` (ngày giờ Việt Nam); PATCH kèm `If-Match` | Season | 409 `PRED_SEASON_OVERLAP` (mới), `STATE_TRANSITION_INVALID`; 412; 428 | IK; If-Match | adm |
| GET /admin/prediction/integrity-flags; POST /admin/prediction/integrity-flags/{id}/decide | `pred.integrity.review` | `{decision: dismiss\|confirm, reason}` | Cờ; khi `confirm` thì tạo action `pred_leaderboard_exclusion` qua 18_MODR | 409 | nat | adm |

Ghi chú:
- PUT lưu replay theo P-F F.4. Không lưu replay cho 409 để client đánh giá lại.
- Audit: mọi admin API ghi audit gồm actor, target, reason, `request_id`. Gửi và sửa dự đoán của người dùng được truy vết qua `prediction_revisions` (append-only, có `request_id`), không ghi vào `audit_logs`.
- Realtime: MVP không có WebSocket event riêng cho PRED. Client làm mới khi mở màn và khi nhận push `prediction.*`.

## 15.7. Dữ liệu

Quy ước DDL theo 03 và P-G G.1: UUIDv7, `timestamptz`, `text` + `CHECK`, ledger append-only. Bảng `fixtures` thuộc 14_MATCH. PRED không thêm cột vào `fixtures`.

```sql
CREATE TABLE prediction_seasons (
  id uuid PRIMARY KEY, key text NOT NULL UNIQUE, name text NOT NULL,
  starts_at timestamptz NOT NULL, ends_at timestamptz NOT NULL,
  status text NOT NULL CHECK (status IN ('scheduled','active','closed')),
  version integer NOT NULL DEFAULT 1, created_by uuid NOT NULL REFERENCES staff_users(id),
  CHECK (ends_at > starts_at),
  EXCLUDE USING gist (tstzrange(starts_at, ends_at, '[)') WITH &&));

CREATE TABLE prediction_rule_versions (
  id uuid PRIMARY KEY, version integer NOT NULL UNIQUE,
  status text NOT NULL CHECK (status IN ('draft','approved','published','retired')),
  rules jsonb NOT NULL, checksum text NOT NULL,
  effective_from timestamptz, approval_ref text,              -- 'APR-001' cho v1 seed
  created_by uuid REFERENCES staff_users(id), approved_by uuid REFERENCES staff_users(id),
  published_at timestamptz, created_at timestamptz NOT NULL DEFAULT now(),
  CHECK (approved_by IS NULL OR approved_by <> created_by),
  CHECK (status = 'draft' OR approval_ref IS NOT NULL),
  CHECK (status NOT IN ('published','retired') OR (published_at IS NOT NULL AND effective_from IS NOT NULL)));

CREATE TABLE prediction_rounds (
  id uuid PRIMARY KEY, fixture_id uuid NOT NULL REFERENCES fixtures(id), round_no smallint NOT NULL,
  status text NOT NULL CHECK (status IN ('open','locked','settling','held','settled','void')),
  rule_version_id uuid NOT NULL REFERENCES prediction_rule_versions(id),
  kickoff_at timestamptz, deadline_at timestamptz,
  opened_at timestamptz NOT NULL, locked_at timestamptz, finished_at timestamptz,
  settle_due_at timestamptz, final_at timestamptz, awaiting_decision_until timestamptz,
  held_reason text CHECK (held_reason IN ('awaiting_match_result')),
  settled_at timestamptz, current_result_id uuid,
  voided_at timestamptz,
  void_reason text CHECK (void_reason IN ('postponed','cancelled','awarded','abandoned_replayed','abandoned_expired','staff_decision')),
  crowd jsonb, season_id uuid REFERENCES prediction_seasons(id), version integer NOT NULL DEFAULT 1,
  UNIQUE (fixture_id, round_no));
CREATE UNIQUE INDEX uq_round_live ON prediction_rounds (fixture_id) WHERE status <> 'void';
CREATE INDEX ix_round_due ON prediction_rounds (status, deadline_at);
CREATE INDEX ix_round_settle ON prediction_rounds (status, settle_due_at);

CREATE TABLE predictions (
  id uuid PRIMARY KEY, user_id uuid NOT NULL REFERENCES users(id),
  round_id uuid NOT NULL REFERENCES prediction_rounds(id), fixture_id uuid NOT NULL REFERENCES fixtures(id),
  home_score smallint NOT NULL CHECK (home_score BETWEEN 0 AND 99),   -- config ≤ 99 (G.1 HM-DATA-211)
  away_score smallint NOT NULL CHECK (away_score BETWEEN 0 AND 99),
  status text NOT NULL CHECK (status IN ('active','locked','scored','rescored','void')),
  version integer NOT NULL DEFAULT 1, score_revision integer NOT NULL DEFAULT 0,
  submitted_at timestamptz NOT NULL, updated_at timestamptz NOT NULL,
  locked_at timestamptz, scored_at timestamptz, voided_at timestamptz, void_reason text,
  UNIQUE (user_id, round_id));
CREATE UNIQUE INDEX uq_prediction_open ON predictions (user_id, fixture_id) WHERE status <> 'void';
CREATE INDEX ix_pred_round ON predictions (round_id, status);

CREATE TABLE prediction_revisions (            -- append-only
  prediction_id uuid NOT NULL REFERENCES predictions(id), version integer NOT NULL,
  home_score smallint NOT NULL, away_score smallint NOT NULL,
  submitted_at timestamptz NOT NULL, request_id text NOT NULL,
  PRIMARY KEY (prediction_id, version));

CREATE TABLE prediction_round_results (
  id uuid PRIMARY KEY, round_id uuid NOT NULL REFERENCES prediction_rounds(id),
  result_revision integer NOT NULL, home smallint NOT NULL, away smallint NOT NULL,
  basis text NOT NULL DEFAULT 'regular_time' CHECK (basis = 'regular_time'),
  source text NOT NULL CHECK (source IN ('match_final','match_corrected','manual')),
  match_result_revision integer NOT NULL,      -- result_revision của fixture ở 14_MATCH
  had_extra_time boolean NOT NULL DEFAULT false, resolution_id uuid,
  status text NOT NULL CHECK (status IN ('active','superseded')),
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (round_id, result_revision),
  CHECK (source <> 'manual' OR resolution_id IS NOT NULL));

CREATE TABLE prediction_resolutions (
  id uuid PRIMARY KEY, round_id uuid NOT NULL REFERENCES prediction_rounds(id),
  kind text NOT NULL CHECK (kind IN ('review','settle','rescore','void')),
  status text NOT NULL CHECK (status IN ('pending','approved','rejected','dismissed')),
  payload jsonb NOT NULL, reason text, trigger text,     -- trigger: lý do hệ thống khi kind='review'
  proposed_by uuid REFERENCES staff_users(id),           -- NULL khi hệ thống tạo review
  decided_by uuid REFERENCES staff_users(id), decided_at timestamptz,
  created_at timestamptz NOT NULL DEFAULT now(),
  CHECK (decided_by IS NULL OR proposed_by IS NULL OR decided_by <> proposed_by));
CREATE UNIQUE INDEX uq_resolution_pending ON prediction_resolutions (round_id)
  WHERE status = 'pending' AND kind <> 'review';

CREATE TABLE prediction_scores (
  id uuid PRIMARY KEY, prediction_id uuid NOT NULL REFERENCES predictions(id),
  rule_version_id uuid NOT NULL REFERENCES prediction_rule_versions(id),
  result_id uuid NOT NULL REFERENCES prediction_round_results(id), result_revision integer NOT NULL,
  tier text NOT NULL CHECK (tier IN ('exact','goal_difference','outcome','miss')),
  points integer NOT NULL CHECK (points >= 0), breakdown jsonb NOT NULL,
  status text NOT NULL CHECK (status IN ('active','superseded')),
  scored_at timestamptz NOT NULL, superseded_at timestamptz,
  UNIQUE (prediction_id, rule_version_id, result_revision));
CREATE UNIQUE INDEX uq_score_active ON prediction_scores (prediction_id) WHERE status = 'active';

CREATE TABLE score_ledger (                    -- append-only: REVOKE UPDATE/DELETE + trigger forbid_mutation
  id uuid PRIMARY KEY, user_id uuid NOT NULL REFERENCES users(id), delta integer NOT NULL,
  reason text NOT NULL CHECK (reason IN ('prediction_score','prediction_reversal')),
  prediction_id uuid NOT NULL, score_id uuid NOT NULL, round_id uuid NOT NULL, fixture_id uuid NOT NULL,
  season_id uuid, reversal_of uuid REFERENCES score_ledger(id),
  idempotency_key text NOT NULL UNIQUE,        -- pred:award:… | pred:reverse:…
  created_at timestamptz NOT NULL DEFAULT now(),
  CHECK ((reason = 'prediction_reversal') = (reversal_of IS NOT NULL)));
CREATE INDEX ix_ledger_season_user ON score_ledger (season_id, user_id);
CREATE INDEX ix_ledger_user ON score_ledger (user_id, created_at);

CREATE TABLE leaderboard_snapshots (
  id uuid PRIMARY KEY, season_id uuid NOT NULL REFERENCES prediction_seasons(id),
  version integer NOT NULL, status text NOT NULL CHECK (status IN ('active','superseded')),
  source_watermark uuid NOT NULL,              -- id ledger lớn nhất đã tính
  supersedes_id uuid REFERENCES leaderboard_snapshots(id), created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (season_id, version));
CREATE UNIQUE INDEX uq_snapshot_active ON leaderboard_snapshots (season_id) WHERE status = 'active';
CREATE TABLE leaderboard_entries (
  snapshot_id uuid NOT NULL REFERENCES leaderboard_snapshots(id), user_id uuid NOT NULL,
  rank integer NOT NULL, points integer NOT NULL, exact_count integer NOT NULL,
  outcome_count integer NOT NULL, scored_count integer NOT NULL,
  PRIMARY KEY (snapshot_id, user_id));
CREATE INDEX ix_lb_entries_rank ON leaderboard_entries (snapshot_id, rank, user_id);

CREATE TABLE prediction_integrity_flags (
  id uuid PRIMARY KEY, user_id uuid NOT NULL REFERENCES users(id), season_id uuid,
  signal text NOT NULL CHECK (signal IN ('shared_installation','network_cluster_identical','registration_burst','synchronized_edits')),
  evidence jsonb NOT NULL,                     -- id liên quan, hash mạng; không IP thô
  status text NOT NULL CHECK (status IN ('open','dismissed','confirmed')),
  decided_by uuid REFERENCES staff_users(id), decided_at timestamptz, moderation_action_id uuid,
  created_at timestamptz NOT NULL DEFAULT now());
```

Lưu giữ:
- `predictions`, `prediction_revisions`, `prediction_scores`, `score_ledger`, `leaderboard_*`: giữ suốt vòng đời dịch vụ. Khi xóa tài khoản thì pseudonymize theo 20_PRIV, ledger giữ nguyên.
- `prediction_integrity_flags`: giữ theo lịch lưu giữ hồ sơ kiểm duyệt ở 20_PRIV.

Redis:
- `lb:season:{season_id}`: sorted set, không TTL.
- `lb:page:{scope}:{period}:{cursor}`: TTL `pred.leaderboard.cache_ttl_seconds`.

## 15.8. Sự kiện miền, thông báo, analytics

**Outbox do PRED phát.** Payload chỉ chứa ID và enum.

| Event | Consumer | Payload | dedupe_key |
| --- | --- | --- | --- |
| `prediction.round_opened` | ANL, cache | round_id, fixture_id, round_no | `pred:{round_id}:opened` |
| `prediction.round_locked` | NOTI (hủy nhắc), ANL | round_id | `pred:{round_id}:locked` |
| `prediction.deadline_approaching` | NOTI (`prediction.reminder`) | round_id, deadline_at | `pred:{round_id}:reminder` |
| `prediction.kickoff_changed` | NOTI | round_id, old_kickoff_at, new_kickoff_at | `pred:{round_id}:kickoff:{new_kickoff_at}` |
| `prediction.round_held` | ADM (cảnh báo), ops | round_id, held_reason | `pred:{round_id}:held:{held_reason}` |
| `prediction.scored` | NOTI (`prediction.result`), leaderboard, ANL | round_id, rule_version, result_revision | `pred:{round_id}:{rule_version}:{result_revision}:scored` |
| `prediction.voided` | NOTI, leaderboard, ANL | round_id, void_reason | `pred:{round_id}:voided` |
| `prediction.rule_published` | cache, ANL | rule_version | `pred.rule:{version}` |

`prediction.deadline_approaching` được phát tại `deadline_at − noti.pred.reminder_before_minutes` (60, do 17_NOTI sở hữu). Lượt đã khóa hoặc void trước mốc đó thì không phát.

**Sự kiện tiêu thụ:**
- `fixture.updated`: 14_MATCH;
- `user.status_changed`, `user.erased`: 10_AUTH, 20_PRIV;
- `moderation.action_applied`, `moderation.action_ended`: 18_MODR;
- `config.changed`: 03.

**Thông báo** (catalog, mẫu và tùy chọn ở 17_NOTI). Mọi loại chỉ gửi cho người đã dự đoán trong lượt, trừ `prediction.reminder`:

| Loại | Khi nào | Người nhận |
| --- | --- | --- |
| `prediction.reminder` (opt-in, mặc định tắt) | `prediction.deadline_approaching` | Người đã bật nhóm nhắc dự đoán và chưa có dự đoán trong lượt |
| `prediction.result` | `prediction.scored`, gồm cả chấm lại (nội dung ghi "điểm đã được điều chỉnh" khi revision ≥ 2) | Người có score |
| `prediction.voided` | `prediction.voided` | Người có dự đoán trong lượt |
| `prediction.kickoff_changed` | Mục 4 | Người có dự đoán `active` |

**Audit** (`audit_logs`, 03 hoặc 19_ADM): `pred.rule_published`, `pred.resolution_proposed`, `pred.resolution_decided`, `pred.result_settled`, `pred.rescore_executed`, `pred.round_voided`, `pred.season_changed`, `pred.snapshot_superseded`, `pred.integrity_flag_decided`.

**Analytics** (từ điển ở 21_ANL): `prediction_viewed`, `prediction_submitted`, `prediction_edited`, `result_viewed`, `leaderboard_viewed`, `prediction_scored`. Thuộc tính: `fixture_id`, `is_edit`, `scope`, `rule_version`, `points`, `tier`. Không gửi tỷ số dự đoán. Chỉ ghi khi người dùng đồng ý (DEC-043).

**Metric vận hành** (03):
- `pred_rounds_held` (gauge);
- `pred_settle_latency_seconds`;
- `pred_scoring_duplicates_total`: phải bằng 0;
- `pred_leaderboard_mismatch_total`;
- `pred_provider_disagreement_total`.

## 15.9. Cấu hình

Registry đầy đủ ở 40_Phu_luc_Cau_hinh.

| Key | Giá trị | Đơn vị | Khoảng cho phép |
| --- | --- | --- | --- |
| `feature.pred.enabled` | `true`. Trước bản 1.0 phải là `false` nếu X-03 chưa xong | boolean | — |
| `pred.deadline.buffer_minutes` | 5 | phút | 0–60 |
| `pred.kickoff_change.notify_threshold_minutes` | 15 | phút | 5–120 |
| `pred.result.pending_max_days` | 14 | ngày | 1–30 |
| `pred.scoring.settle_delay_minutes` | 10 | phút | 5–120 |
| `pred.result.final_after_hours` | 72 | giờ | 24–168 |
| `pred.held.alert_after_minutes` (mới) | 60 | phút | 10–720 |
| `pred.scoring.batch_size` (mới) | 1000 | dự đoán/transaction | 100–5000 |
| `pred.crowd.min_participants` | 20 | dự đoán | 10–1000 |
| `pred.crowd.top_scores_count` (mới) | 5 | tỷ số | 3–10 |
| `pred.input.max_goals` | 20 | bàn | 10–30 |
| `pred.edit.rate_limit_per_minute` | 10 | request/phút/người | 3–60 |
| `pred.leaderboard.around_me_window` | 3 | người mỗi phía | 1–10 |
| `pred.leaderboard.page_size` | 50 | dòng | 20–100 |
| `pred.leaderboard.cache_ttl_seconds` | 60 | giây | 10–600 |
| `pred.reveal.duration_ms` | 1500 | ms | 0–2000 |
| `pred.integrity.cluster_min_accounts` (mới) | 5 | tài khoản | 3–50 |
| `pred.integrity.cluster_window_minutes` (mới) | 10 | phút | 1–60 |

Tham chiếu, không định nghĩa ở chương này:
- `noti.pred.reminder_before_minutes = 60`: 17_NOTI;
- `ui.countdown.threshold_hours`: 01;
- `match.coverage.competition_policy`: 14_MATCH.

Điểm của từng bậc là dữ liệu luật (mục 12), không phải tham số.

## 15.10. Bảo mật, quyền riêng tư, chống lạm dụng

| Chủ đề | Quy tắc |
| --- | --- |
| Quyền server | Mọi kiểm tra (khóa, trạng thái, quyền tài khoản, hai người duyệt) chạy ở server. Không API nào nhận `user_id` của người khác để đọc dự đoán; chỉ trả dự đoán của người gọi |
| Thời gian | Domain đọc giờ qua `Clock`. Lint cấm đọc giờ hệ thống trong `domain/`. Giờ client không tham gia quyết định |
| Đồng thời | PUT dùng `SELECT … FOR UPDATE` trên dòng `prediction_rounds`, kiểm hạn chót trong cùng transaction. Hai thiết bị gửi song song thì có đúng một dòng chưa void. Chấm điểm dùng advisory lock theo lượt |
| Idempotency | PUT bắt buộc `Idempotency-Key`. Chấm điểm và ledger có unique key (mục 14). Consumer outbox idempotent |
| Toàn vẹn điểm | Ledger append-only; không có API sửa điểm. Tổng ledger theo người dùng phải khớp tổng score `active` (job đối soát). Điểm dự đoán không quy đổi, chuyển nhượng hay mua bán (DEC-055) |
| Hai người duyệt | Settle, rescore, void và duyệt luật đều cần người thứ hai khác người đề xuất, kiểm bằng CHECK ở DB và ở service |
| Chống nhiều tài khoản | Job ban đêm tạo `prediction_integrity_flags` cho bốn tín hiệu: (1) cùng `installation_id` có ≥ 2 tài khoản cùng dự đoán trong một lượt; (2) ≥ `pred.integrity.cluster_min_accounts` tài khoản cùng tiền tố mạng (lưu dạng hash) gửi dự đoán giống hệt nhau trong `pred.integrity.cluster_window_minutes`; (3) đợt đăng ký dồn dập do 10_AUTH gắn cờ; (4) các lần sửa trùng thời điểm. Cờ không tự loại ai. Người duyệt `confirm` thì tạo action `pred_leaderboard_exclusion` (18_MODR) cho mùa đó, người dùng nhận thông báo xử lý và được kháng nghị một cấp |
| Chống sao chép | Không lộ thống kê trước khi khóa (mục 26). Response trước khi khóa không có số người tham gia |
| Lạm dụng tần suất | Rate limit PUT; GET theo lớp `read` |
| Quyền riêng tư | Analytics không có tỷ số dự đoán. Hồ sơ chỉ hiện thống kê tổng theo mức hiển thị của 11_PROF. Dữ liệu dự đoán có trong bản xuất dữ liệu (20_PRIV). Bằng chứng tín hiệu không lưu IP thô |
| Pháp lý | Không phần thưởng, không vật phẩm (DEC-056). Kill switch X-03 (mục 41). Từ vựng (mục 40) |

## 15.11. Acceptance criteria và test case

### 15.11.1. Acceptance criteria

| AC | Given | When | Then |
| --- | --- | --- | --- |
| AC-PRED-01 | Lượt `open`, `kickoff_at` = T, buffer = 5 | PUT lúc giờ server = T − 5 phút (đúng D) hoặc D + 1 s | 409 `PRED_LOCKED`; không tạo version; lúc D − 1 s thì 200 |
| AC-PRED-02 | Người dùng có dự đoán `active` | Hai PUT song song với tỷ số khác nhau trước D; một PUT trùng tỷ số hiện tại | Đúng 1 dòng chưa void; mỗi lần đổi tỷ số `version + 1` và có revision; PUT trùng tỷ số không tạo version |
| AC-PRED-03 | Lượt đã `settled` với (v1, rev1) | Job chấm chạy lại ≥ 2 lần, song song, hoặc sau khi crash giữa lô | Mỗi (prediction, v1, rev1) có 1 score; không có ledger trùng; tổng điểm không đổi |
| AC-PRED-04 | A, B, C, D, E như bảng ví dụ mục 32 | Tính leaderboard mùa nhiều lần | Hạng 1, =2, =2, 4, 5; thứ tự giống nhau ở mọi lần tính |
| AC-PRED-05 | Lượt có dự đoán | Fixture chuyển `postponed`, `cancelled`, `awarded`; hoặc `abandoned` rồi quá 14 ngày | Lượt và mọi dự đoán `void` với đúng `void_reason`; 0 score; không có tỷ số nào không đến từ nguồn hoặc từ quyết định hai người |
| AC-PRED-06 | Có ledger trong mùa | Tính lại leaderboard | Bằng tổng `score_ledger` theo `season_id`; người `suspended`, đang chờ xóa, test bị loại; người đã xóa bị gỡ |
| AC-PRED-07 | Trận kết thúc, hai nguồn khớp, chưa có người xác nhận | Chờ | Lượt ở `settling`, 0 score, UI "Đang chấm điểm"; sau 60 phút chuyển `held` kèm cảnh báo; khi Match Data Operator xác nhận ở ADM-11 và 14_MATCH phát `fixture.result_final`, lượt được chấm trong ≤ 2 phút |
| AC-PRED-11 | Các vector TV-01…TV-19 | Chấm | Bậc và điểm đúng như bảng mục 11 |
| AC-PRED-12 | Trận vào `finished` lúc F; 14_MATCH phát `fixture.result_final` 2–1 lúc F + 10 phút | Nhận sự kiện | Không chấm trước khi nhận sự kiện; chấm trong ≤ 2 phút sau khi nhận; result `match_final` revision 1; nhận lại sự kiện trùng không chấm lần hai |
| AC-PRED-13 | Hai nguồn lệch; Match Data Operator đối chiếu nguồn công khai thứ ba rồi xác nhận 2–1 | Nhận `fixture.result_final` | Lượt chấm theo 2–1; ledger ghi `result_revision = 1`; nếu sau đó sửa kết quả (hai người duyệt) thì chấm lại theo mục 22 |
| AC-PRED-14 | Lượt đã chấm theo 2–1, now = F + 30 giờ | Hai nguồn cùng sửa thành 2–2 và giữ ổn định 10 phút | Rev 2; bút toán đảo và bút toán mới đúng TV-18; `prediction.result` gửi một lần cho mỗi người với revision 2; leaderboard cập nhật |
| AC-PRED-15 | now = F + 73 giờ | Nguồn sửa kết quả | Không tự chấm lại; có case `review`; chỉ chấm lại khi có hai người duyệt `rescore`; có audit `pred.rescore_executed` |
| AC-PRED-16 | Lượt `open` có 30 dự đoán | Người khác gọi GET trước D | Không có `crowd`, không có số người tham gia. Sau khi khóa: `crowd` có phân bố tổng 100% và 5 tỷ số. Lượt chỉ có 19 dự đoán thì `crowd = null` |
| AC-PRED-17 | Lượt `open` có dự đoán | `kickoff_at` lùi 15 phút; lần khác lùi 14 phút | `deadline_at` tính lại cả hai lần; `prediction.kickoff_changed` chỉ gửi ở lần 15 phút |
| AC-PRED-18 | Lượt `locked`, fixture `abandoned` | (a) chuyển `live_2h` rồi `finished`; (b) chuyển `scheduled` với giờ mới | (a) chấm theo kết quả cuối; (b) lượt cũ void `abandoned_replayed`, mở lượt `round_no = 2`, người dùng dự đoán lại được |
| AC-PRED-19 | Dự đoán đã `void` | Mọi thao tác | Không quay về `active`; dòng cũ vẫn ở tab "Bị hủy" |
| AC-PRED-20 | `feature.pred.enabled = false` | Gọi API người dùng của PRED; trận kết thúc | 403 `FEATURE_DISABLED`; UI ẩn mọi lối vào; không tạo thông báo; lượt vẫn được chốt và chấm |
| AC-PRED-21 | Mùa có 500 người, tôi hạng 200 | GET `/leaderboards/me` | `me.rank = 200`; `around` có 3 người trên và 3 người dưới; trang đầu có 50 dòng; cursor kế tiếp không lặp, không sót |
| AC-PRED-22 | A chặn B; cả hai có điểm | A xem leaderboard | Dòng của B có hạng thật, tên "Người dùng đã chặn", không mở được hồ sơ. B xem thì thấy A cũng bị che |
| AC-PRED-23 | Lượt mở khi v1 đang áp | Publish v2 trước khi trận diễn ra | Lượt vẫn chấm theo v1 (TV-21); lượt mở sau `effective_from` của v2 thì ghim v2 |
| AC-PRED-24 | PRED nhận `fixture.result_corrected` với `corrected_at ≥ final_at` | Xử lý sự kiện | Không chấm lại tự động; tạo case `review`; chỉ chấm lại khi `rescore` được người thứ hai duyệt; cùng người thì 409 `PRED_SECOND_APPROVER_REQUIRED` |
| AC-PRED-25 | Lượt `open` | PUT 20–0; 21–0; −1–0; 1.5–0; thiếu `away_score` | 200; bốn trường hợp sau trả 422 kèm `details.fields` |
| AC-PRED-26 | Người dùng đã sửa 10 lần trong 60 giây | Lần thứ 11 | 429 `RATE_LIMITED` kèm `Retry-After` |
| AC-PRED-27 | Thiết bị offline | Mở PRED-01 | Nút Xác nhận ở trạng thái Dis kèm lý do; không có gì được xếp hàng |
| AC-PRED-28 | Bảng chuỗi `pred.*` | CI chạy lint | Không chứa từ cấm ở mục 40; PRED-05 có đủ 10 mục |
| AC-PRED-29 | Kỳ mùa đã đóng (snapshot v1) | Hai người duyệt `rescore` một trận trong mùa | Snapshot v2 `active`, v1 `superseded`, có audit |
| AC-PRED-30 | Lượt đã `settled`, now < `final_at` | Fixture chuyển `awarded` | Lượt `void`; bút toán đảo cho mọi score; `prediction.voided` |
| AC-PRED-71 | Trận nhận status live trước D (SCN-14) | PUT sau thời điểm đó | 409 `PRED_LOCKED` |
| AC-PRED-72 | Dự đoán đã lưu; `kickoff_at` sớm lên khiến D mới ≤ now (SCN-15) | Đổi giờ được áp | Dự đoán giữ nguyên ở `locked`, không sửa được nữa |
| AC-PRED-73 | Fixture `time_tbd` | PUT | 409 `PRED_FIXTURE_NOT_OPEN` |
| AC-PRED-74 | Fixture chuyển `postponed` | Áp sự kiện | Mọi dự đoán của lượt chuyển `void` trong một transaction; không có score hay ledger; có outbox `prediction.voided` |
| AC-PRED-75 | A và B bằng điểm, bằng `exact_count`, bằng `outcome_count` | Xếp hạng | Cùng hạng; hạng kế tiếp nhảy cách (1-2-2-4) |
| AC-PRED-76 | Mùa bắt đầu 00:00 ngày 01/08 giờ Việt Nam | Lượt có kickoff 00:30 ngày 01/08 giờ Việt Nam, và lượt có kickoff 23:45 ngày 31/07 | Lượt đầu thuộc mùa (`season_id` có trong ledger); lượt sau không thuộc mùa |

### 15.11.2. Test case

Danh mục test đầy đủ, kịch bản provider mock và dữ liệu test ở 30_QA và P-M. Bảng dưới là các TC bắt buộc của module.

| TC | AC/HM | Loại | Kịch bản và kỳ vọng |
| --- | --- | --- | --- |
| TC-PRED-001 | AC-PRED-01 | Ranh giới thời gian | PUT ở D + 1 s → 409, không có dòng mới |
| TC-PRED-002 | AC-PRED-01, HM-PRED-104 | E2E | Client giữ màn cũ sau D, bấm Xác nhận → hiện `pred.entry.locked` |
| TC-PRED-003 | AC-PRED-02 | Đồng thời | Hai thiết bị PUT song song trước D → 1 dòng, version đúng |
| TC-PRED-004 | AC-PRED-02 | Idempotency | Cùng key và cùng body → replay có `Idempotent-Replayed: true`; cùng key, body khác → 422 `IDEMPOTENCY_KEY_REUSED` |
| TC-PRED-005 | AC-PRED-25 | Âm tính | Bảng giá trị biên của tỷ số |
| TC-PRED-006 | AC-PRED-26 | Lạm dụng | 11 PUT trong 60 giây → 429 |
| TC-PRED-007 | HM-PRED-711 | Phân quyền | Không endpoint nào trả dự đoán của user khác; thử thay `fixture_id`, cursor → chỉ thấy dữ liệu của mình |
| TC-PRED-008 | 15.3 mục 7 | Phân quyền | Token `suspended` → 403; `restricted` → 200; không token → 401 |
| TC-PRED-009 | AC-PRED-20 | Flag | Tắt `feature.pred.enabled` → 403 trên mọi API người dùng; job vẫn chấm; không tạo thông báo |
| TC-PRED-010 | AC-PRED-71, AC-PRED-72, AC-PRED-17 | SCN-14, SCN-15, SCN-03 | Live sớm; đổi giờ sớm hoặc muộn; ngưỡng 15/14 phút |
| TC-PRED-011 | AC-PRED-73 | Trạng thái | `time_tbd` → 409; có giờ → nhận lại, giữ dự đoán cũ |
| TC-PRED-012 | AC-PRED-05, AC-PRED-74 | SCN-02, SCN-05 | Hoãn hoặc hủy → void trong một transaction, outbox một lần |
| TC-PRED-013 | AC-PRED-18 | SCN-04 | Bỏ dở rồi đá tiếp; bỏ dở rồi đá lại; quá 14 ngày (Clock giả lập) |
| TC-PRED-014 | AC-PRED-30 | Trạng thái | `awarded` trước khi chốt và sau khi chốt (trong cửa sổ) → void có đảo điểm; sau cửa sổ → chỉ tạo case |
| TC-PRED-015 | AC-PRED-19, HM-PRED-201 | Âm tính | Thử chuyển `void → active` hoặc `locked → active` ở domain service → `STATE_TRANSITION_INVALID`, dữ liệu không đổi |
| TC-PRED-020 | AC-PRED-11 | Unit (bảng quyết định) | Hàm chấm với TV-01…TV-16 và thêm bộ property-based: điểm ∈ {0,2,3,5}; hai tỷ số giống hệt → 5; mọi trận hòa không trúng tỷ số mà dự đoán hòa → 3 |
| TC-PRED-021 | AC-PRED-03, TV-20 | Idempotency, đồng thời | Hai worker chấm cùng lượt; giết worker giữa lô rồi chạy lại → số dòng và tổng không đổi |
| TC-PRED-022 | AC-PRED-14, TV-18, TV-19 | SCN-08 | Sửa kết quả trong cửa sổ → đảo điểm và ghi mới; tổng ledger = điểm mới |
| TC-PRED-023 | AC-PRED-15 | Ranh giới thời gian | Sửa ở `final_at − 1 s` → tự chấm lại; ở `final_at` → chỉ tạo case |
| TC-PRED-024 | AC-PRED-12 | Ranh giới thời gian | Chốt ở F + 10 phút − 1 s → chưa chạy; ở F + 10 phút → chạy |
| TC-PRED-025 | AC-PRED-13 | SCN mới (nguồn lệch) | Lệch → `held`; tự duyệt → 409; người thứ hai duyệt → chấm; audit đủ |
| TC-PRED-026 | 15.3 mục 21 | `fixture.result_final` tới muộn 90 phút | Lượt `held` ở phút 60 kèm cảnh báo; tự chuyển `settled` và chấm khi sự kiện tới |
| TC-PRED-027 | AC-PRED-07, AC-PRED-24 | Flag, gate | Chấm tự động tắt → `held`; gate shadow từ chối hoặc chấp nhận theo số lượt |
| TC-PRED-028 | AC-PRED-23, TV-21 | Phiên bản | Luật được ghim khi lượt mở; checksum của luật khớp |
| TC-PRED-029 | 15.3 mục 15 | DB | UPDATE hoặc DELETE trên `score_ledger` bằng role ứng dụng → bị từ chối |
| TC-PRED-030 | DEC-025 | SCN-06 | Trận có hiệp phụ và luân lưu → chấm theo tỷ số 90 phút cộng bù giờ (TV-15, TV-16) |
| TC-PRED-040 | AC-PRED-04, AC-PRED-75 | Unit | Xếp hạng 1-2-2-4; thứ tự trong nhóm đồng hạng theo `user_id` |
| TC-PRED-041 | AC-PRED-06 | Tích hợp | Leaderboard bằng tổng ledger; trạng thái tài khoản lọc đúng; người bị loại trừ biến mất, hết hiệu lực thì quay lại |
| TC-PRED-042 | AC-PRED-21 | API | Around-me ở đầu và cuối bảng (ít hơn 3 người phía trên hoặc dưới); phân trang keyset ổn định khi có điểm mới chen vào |
| TC-PRED-043 | AC-PRED-22 | Chặn | Che tên hai chiều; cache dùng chung không bị lộ tên giữa các người xem |
| TC-PRED-044 | AC-PRED-76 | Ranh giới thời gian | Ranh giới mùa theo giờ Việt Nam; mùa chồng nhau → 409 `PRED_SEASON_OVERLAP` |
| TC-PRED-045 | AC-PRED-29 | Snapshot | Đóng mùa → snapshot v1; rescore → v2; đọc mùa đã đóng lấy từ snapshot active |
| TC-PRED-046 | 15.3 mục 37 | Đối soát | Làm lệch Redis có chủ đích → cảnh báo và dựng lại; ledger không đổi |
| TC-PRED-047 | AC-PRED-16 | Quyền riêng tư | Thống kê trước và sau khóa; ngưỡng 19/20; phần trăm tổng 100 |
| TC-PRED-050 | HM-PRED-713, HM-PRED-727 | Lạm dụng | 6 tài khoản cùng mạng gửi cùng tỷ số trong 10 phút → có cờ, không ai bị loại; `confirm` → có action và thông báo; kháng nghị thắng → hiện lại |
| TC-PRED-051 | AC-PRED-28 | Lint | Chuỗi có từ cấm → CI đỏ |
| TC-PRED-052 | AC-PRED-27 | E2E | Offline → Dis, không có hàng đợi |
| TC-PRED-101…108 | AC-PRED-01, AC-PRED-02 | Race (P-M M.13.3) | D − 1 s; D; D + 1 s; request rời client trước D nhưng tới server sau D; hai thiết bị song song sát D; giờ máy lệch ±1 giờ; gửi sau khi offline; đổi `kickoff_at` khi request đang bay |

Độ phủ: module chấm điểm, ledger và deadline ≥ 90% dòng; 100% hàng của bảng quyết định ở mục 10, 17 và 23 có TC (30_QA).

## 15.12. Giả định, ngoài MVP, yêu cầu tới chương khác

### Giả định

| ASM | Nội dung | Lý do | Tác động nếu sai | Người duyệt |
| --- | --- | --- | --- | --- |
| ASM-250 | Tham gia dự đoán thì nickname được hiện trên leaderboard, bất kể mức hiển thị "thống kê dự đoán" trên hồ sơ. Mức hiển thị đó chỉ áp cho khối thống kê ở PROF-01/02. PRED-05 nêu rõ điều này | DEC-005 có nói nickname luôn công khai; DEC-019 yêu cầu xếp hạng đầy đủ | Cần thêm tùy chọn rút khỏi bảng | Tech Lead, PO |
| ASM-251 | `fixture_id` giữ nguyên khi trận dời giờ hoặc hoãn (X-07 điểm 4). Nếu provider đổi danh tính, vận hành gộp fixture ở ADM-11 (14_MATCH), PRED trỏ lượt sang fixture mới bằng migration dữ liệu có duyệt hai người | DEC-003 | Mất liên kết dự đoán (SCN-11) | Tech Lead |
| ASM-252 | Phân biệt "đá tiếp" với "đá lại" sau khi bỏ dở dựa trên chuỗi status (mục 17). Nhân sự có thể thay bằng quyết định `void` hai người | DEC-026 | Chấm hoặc void nhầm trận bỏ dở hiếm gặp | Tech Lead |
| ASM-253 | Reveal PRED-06 được lưu cục bộ trên từng bản cài đặt, nên có thể phát lại trên thiết bị thứ hai | Tránh thêm API ghi | Người dùng nhiều thiết bị thấy reveal hai lần | Lead Designer |
| ASM-254 | `outcome_count` dùng cho tie-break là số dự đoán đúng kết quả, gồm cả đúng tỷ số và đúng hiệu số | DEC-002 không định nghĩa rõ | Đổi thứ tự trong vài trường hợp đồng điểm | PO |
| ASM-255 | `prediction.reminder` chỉ gửi cho người đã bật nhóm nhắc và chưa dự đoán trong lượt | Nhắc người đã dự đoán không có giá trị | Đổi bộ lọc người nhận | PO |
| ASM-256 | Mùa lưu ở bảng `prediction_seasons`, không ở config key. Trận ngoài mọi mùa chỉ có leaderboard theo trận | DEC-034 "mùa do admin cấu hình"; cần lịch sử mùa | Thêm migration | Tech Lead |
| ASM-257 | Chấm lại thủ công sau khi mùa đã đóng tạo snapshot version mới thay vì giữ bất biến. MVP không có huy hiệu nào dựa vào snapshot | Người dùng cần thứ hạng đúng | Khi có huy hiệu [V1] phải xem lại | PO |
| ASM-258 | Khi tắt `feature.pred.enabled`, các job vẫn chạy. Dữ liệu vẫn được tạo nhưng không hiển thị | Bật lại không cần sửa dữ liệu | Nếu luật sư yêu cầu ngừng xử lý hẳn thì thêm công tắc job | Tech Lead, luật sư |

### Ngoài MVP

| Hạng mục | Nhãn |
| --- | --- |
| Leaderboard bạn bè (theo dõi lẫn nhau, loại trừ quan hệ chặn) | [V1] (DEC-035) |
| Huy hiệu và Hall of Fame theo thứ hạng; Fan Point | [V1] (DEC-055, DEC-056) |
| Quiz, Fan Challenge, poll | [V1] |
| Leaderboard theo tháng hoặc toàn thời gian | Cần CR |
| CR-021 câu phụ "đội đi tiếp"; CR-022 rút dự đoán; CR-023 dự đoán trận không có MU; CR-020 giải thưởng hiện vật | CR chưa duyệt, không dựng |
| Xem dự đoán cá nhân của người khác | Không có ở MVP |

### Yêu cầu tới chương khác

| Chương | Yêu cầu |
| --- | --- |
| 14_MATCH | (1) Là nguồn duy nhất của kết quả chấm: phát `fixture.result_final` và `fixture.result_corrected` kèm `result_revision`, `result_home`, `result_away` (theo `regular_time`), `had_extra_time`, `corrected_at`. (2) Phát `fixture.updated` khi đổi status, `kickoff_at`, `kickoff_confirmed`. (3) Dùng tập status chuẩn hóa P-H H.4, map `AWAITING_UPDATES` và `PENDING` thành status không thuộc nhóm kết thúc. (4) Gate `match.settle.auto_enabled` và bằng chứng shadow thuộc 14_MATCH. (5) HM-MATCH-704 dùng override `result` ở ADM-11 cho mọi chốt thủ công; PRED chỉ duyệt `rescore` sau cửa sổ và `void` |
| 17_NOTI | Định nghĩa 4 loại `prediction.*` với người nhận theo 15.8. Dedupe: `pred.result:{prediction_id}:{result_revision}`, `pred.voided:{round_id}:{user_id}`, `pred.kickoff:{round_id}:{new_kickoff_at}:{user_id}`, `pred.reminder:{round_id}:{user_id}`. Không tạo khi `feature.pred.enabled = false`. Thêm nhóm "Nhắc dự đoán", mặc định tắt |
| 18_MODR | Thêm action type `pred_leaderboard_exclusion` (phạm vi: `season_id`), reason code và mẫu thông báo xử lý; kháng nghị một cấp; phát `moderation.action_applied` và `moderation.action_ended`. Ma trận chặn: dòng Leaderboard theo 15.3 mục 36 |
| 19_ADM | ADM-12 theo 15.5. Quyền `pred.ops.read`, `pred.ops.propose`, `pred.ops.approve`, `pred.rule.manage`, `pred.rule.approve`, `pred.season.manage`, `pred.integrity.review`. Không vai trò nào được gán đồng thời `propose` và `approve` cho cùng một case (server kiểm). ADM-02 hiện số lượt `held` và cảnh báo. Gate chấm tự động thuộc 14_MATCH (`match.settle.auto_enabled`). |
| 20_PRIV | Bản xuất gồm `predictions`, `prediction_revisions`, `prediction_scores`, `score_ledger` của người dùng. Khi xóa tài khoản: gỡ khỏi leaderboard và snapshot hiển thị; pseudonymize; giữ ledger. Retention của `prediction_integrity_flags` |
| 11_PROF | Khối thống kê dự đoán gọi `GET /users/{id}/prediction-stats`; trường hiển thị `prediction_stats`, mặc định Công khai (DEC-005); ASM-250 |
| 10_AUTH | Cờ tài khoản test hoặc synthetic; tín hiệu đợt đăng ký dồn dập; `installation_id` theo phiên cho tín hiệu (1) |
| 21_ANL | 6 sự kiện ở 15.8 với thuộc tính đã liệt kê, không có tỷ số dự đoán |
| 03 | Mã lỗi mới `PRED_SECOND_APPROVER_REQUIRED` (409), `PRED_SEASON_OVERLAP` (409). Outbox events ở 15.8. Khóa Redis ở 15.7. Metric ở 15.8. Validator cho config gate |
| 40 | Đăng ký các key ở 15.9 kể cả key "(mới)". Xóa `feature.pred.entry.enabled`, `feature.pred.leaderboard.enabled`, `feature.pred.scoring.enabled`, `pred.rescore_window_hours`, `pred.season.current`, `pred.reschedule.keep_window_days`, `pred.deadline_buffer_minutes` |
| 01 | Bảng chuỗi: tên màn PRED-05 là "Luật dự đoán và tính điểm"; các chuỗi trạng thái ở 15.3 và 15.5; lint từ cấm ở mục 40 |
| 30_QA | Thêm vào provider mock: SCN-14 (live trước D), SCN-15 (đổi giờ khiến D đã qua), SCN-16 (hai nguồn lệch), SCN-17 (thiếu nguồn dự phòng), SCN-18 (`awarded` sau khi đã chốt), SCN-19 (bỏ dở rồi đá lại) |

## 15.13. Ghi đè phụ lục

| Phụ lục | Mục | Nội dung bị thay thế | Quy tắc v3.0 |
| --- | --- | --- | --- |
| P-H | H.7 HM-PRED-701…706 (cột "Phương án", "Khuyến nghị", nhãn) | Bảng phương án A/B/C và nhãn CẦN PHÊ DUYỆT | Đã chốt: 701 = tỷ số 90 phút cộng bù giờ; 702 = 5 phút; 704 = giữ dự đoán, tính lại hạn chót; 705 = void rồi mở lượt mới; 706 = chờ 14 ngày, đá tiếp thì chấm, đá lại hoặc quá hạn thì void; xử thắng và hủy thì void (15.3 A, C) |
| P-H | H.7 HM-PRED-707, 708 | Chấm sau 10 phút "kể từ finished" mà không cần hai nguồn; "tạo case" chung chung | Chấm khi hai provider khớp sau 10 phút; lệch, thiếu nguồn hoặc chấm tự động tắt thì `held` và duyệt hai người; trong 72 giờ tự chấm lại, sau đó thủ công có người thứ hai (15.3 D) |
| P-H | H.7 HM-PRED-711 | Phương án A/B/C; "dự đoán cá nhân trên hồ sơ theo cài đặt" | Không hiện dự đoán cá nhân của người khác ở đâu cả; chỉ có thống kê tổng hợp sau khi khóa khi có ≥ 20 dự đoán (15.3 E) |
| P-H | H.7 AC-PRED-71…76 | Bản AC đề xuất; AC-PRED-76 nói về "tháng mới" | Thay bằng 15.11.1. AC-PRED-76 nói về ranh giới mùa (không có leaderboard tháng) |
| P-H | H.8 (YAML luật, `combination`, `team_goals`, `additive`, `score_basis: after_extra_time`, P_exact/P_outcome) | Schema luật và ký hiệu điểm chờ PO | Schema bốn bậc `exact` 5, `goal_difference` 3, `outcome` 2, `miss` 0; `score_basis` chỉ có `regular_time`; v1 seed với APR-001 (15.3 mục 10–12) |
| P-H | H.8 "`feature.pred.scoring.enabled` = false cho đến khi có APR" | Scoring tắt tới khi có bảng điểm | Bảng điểm đã chốt. Chấm tự động theo kết quả `final` của 14_MATCH; gate shadow DEC-025 là `match.settle.auto_enabled` (14.3.7) |
| P-H | H.8 bảng TV-01…TV-16 | Test vector dùng ký hiệu và giá trị TEST_ONLY; TV-02, TV-07, TV-08 cho điểm `team_goals` | Thay bằng TV-01…TV-21 ở 15.3 mục 11. Không còn điểm cho số bàn một đội |
| P-H | H.8 HM-PRED-714 | Ghim version lúc khóa, theo `effective_from ≤ D` | Ghim lúc lượt mở, theo bản `published` mới nhất có `effective_from ≤` thời điểm mở |
| P-H | H.8 "Đề xuất bổ sung schema" | Thêm cột vào `fixtures` (`result_revision`, `result_final_at`) và `predictions.rule_version_pinned` | Revision và luật nằm ở `prediction_rounds` và `prediction_round_results`; không thêm cột vào `fixtures` (15.7) |
| P-H | H.9 | Scope tháng và bạn bè; `pred.season.current`; "mọi người đồng hạng nhận huy hiệu"; snapshot bất biến, sửa sau snapshot chỉ tạo case | MVP chỉ có `fixture` và `season`; mùa lưu ở bảng `prediction_seasons`; không có huy hiệu ở MVP; chấm lại thủ công sau khi đóng mùa tạo snapshot version mới (15.3 F) |
| P-H | H.4 cột "Prediction" (dòng `awarded`, `abandoned`, `postponed`, `suspended`) | "Theo DEC-026", "Chờ" | Theo bảng phản ứng 15.3 mục 17 |
| P-H | H.11 ASM-025 | Giả định provider có tỷ số tách giai đoạn | Đã xác định ánh xạ (football-data.org `score.regularTime`/`fullTime` theo `duration`, API-Football `score.fulltime`); mọi kết quả do admin xác nhận (DEC-025, APR-002) |
| P-D2 | D.11 | Key `pred.deadline_buffer_minutes`, `pred.rescore_window_hours`; `rescored` chỉ là trạng thái logic; "mở lại là bản ghi mới nếu DEC cho phép"; "hiển thị dự đoán của người khác sau khóa theo DEC-005"; trigger "kết quả final (G.2)"; void do "staff có duyệt" | Key `pred.deadline.buffer_minutes`, `pred.result.final_after_hours`; `rescored` là giá trị lưu trong `predictions.status`; thêm máy trạng thái lượt (15.4.1); void một chiều, lượt mới có `round_no + 1`; chỉ có thống kê tổng hợp; trigger theo 15.3 D; void thủ công cần hai người |
| P-D2 | D.11 HM-PRED-202 | "fixture chỉ nhận dự đoán khi đã gắn rule version" | Luật được ghim vào lượt dự đoán; khóa idempotency gồm `result_revision` (15.3 mục 14) |
| P-G | G.2 dòng "Dự đoán", "Leaderboard"; dòng "Kết quả" (`result_status`, `result_revision` trên fixtures) | `fixtures.prediction_rule_version_id`; `leaderboard_snapshots(scope, period_key, rule_version_id, …)`; revision ở fixtures | Bảng ở 15.7; snapshot chỉ cho mùa, có `version`, `supersedes_id`; revision chấm ở `prediction_round_results` |
| P-G | G.3 DDL `prediction_rule_versions`, `predictions`, `prediction_revisions`, `prediction_scores`, `score_ledger` | Cột và CHECK cũ (`rule_version_id` trên predictions, status không có `rescored`, key ledger `score:{score_id}`, không có `season_id`, `reversal_of`) | DDL ở 15.7; key ledger `pred:award:{prediction_id}:{rule_version}:{result_revision}` và `pred:reverse:…` |
| P-G | G.5 dòng "Prediction, score_ledger" | — | Giữ nguyên ý; thêm việc gỡ khỏi snapshot hiển thị và Redis |
| P-G | G.6 dòng `fixture.result_final, fixture.result_corrected` và dòng `prediction.scored, prediction.voided` | MATCH phát sự kiện kết quả cho PRED; dedupe theo `fixture_id` | PRED tiêu thụ `fixture.updated` và đọc `regulation_score`; event PRED theo 15.8, dedupe theo `round_id` |
| P-G | G.7 nhóm prediction | `pred.submitted`, `pred.updated`, `pred.fixture_voided` trong `audit_logs` | Gửi và sửa của người dùng truy vết qua `prediction_revisions`; danh sách audit theo 15.8 |
| P-G | G.8 dòng Leaderboard | `lb:{scope}:{period}` cho mọi scope | `lb:season:{season_id}` cho mùa đang mở; trang top TTL 60 giây; theo trận đọc DB |
| P-F | F.7 dòng `GET /prediction-rules/{version}; GET /me/predictions` | Không có rule hiện hành | Thêm `GET /prediction-rules/current`, `GET /prediction-seasons`, `GET /users/{id}/prediction-stats` (15.6) |
| P-F | F.7 dòng `GET /leaderboards?scope=&period=` | Scope `month`, `friends`, `all`; tham số `period` | Chỉ `fixture` (kèm `fixture_id`) và `season` (kèm `season_id`) |
| P-F | F.7 dòng admin `POST /admin/prediction-rules…, /admin/fixtures/{id}/void, /rescore` | Endpoint và quyền `pred.rule.manage`, `pred.ops` | Admin API ở 15.6: resolutions có hai người duyệt; quyền tách `propose`/`approve` |
| P-F | F.3 bảng 409 | — | Thêm `PRED_SECOND_APPROVER_REQUIRED`, `PRED_SEASON_OVERLAP` |
| P-E | E.3.6 PRED-04, PRED-05, PRED-03 | PRED-04 "Dis: scoring chưa bật"; PRED-05 tên "Luật chơi và tính điểm", API `GET /prediction/rules*` | PRED-04 có trạng thái "Đang chấm điểm" và "Chưa có mùa xếp hạng"; PRED-05 tên "Luật dự đoán và tính điểm", API `GET /prediction-rules/current`, nội dung theo 15.3 mục 39 |
| P-E | E.9.4 HM-PRED-106, HM-PRED-107 | Reveal một lần cho mỗi người dùng; "chỉ khi DEC-002 quy định void" | Một lần cho mỗi bản cài đặt (ASM-253); void theo DEC-026 đã chốt, hiển thị lý do |
| P-E | E.3.9 ADM-12 | "Super Admin + người duyệt"; chỉ rule và trạng thái chấm | Quyền và chức năng theo 15.5 và yêu cầu tới 19_ADM |
| P-B | `feature.pred.entry.enabled`, `feature.pred.leaderboard.enabled`, `feature.pred.scoring.enabled` | Ba flag riêng, production OFF | Bỏ. Chỉ dùng `feature.pred.enabled` (kill switch, gồm cả leaderboard); gate chấm tự động ở 14_MATCH |
| P-B | `pred.*` (nhãn CẦN PHÊ DUYỆT); `pred.rescore_window_hours`; `pred.season.current`; B.4 `pred.reschedule.keep_window_days` | Giá trị chờ duyệt; key trùng nghĩa; mùa ở config; key cho phương án không chọn | Giá trị chốt ở 15.9; bỏ `pred.rescore_window_hours` (dùng `pred.result.final_after_hours`), `pred.season.current` (dùng bảng), `pred.reschedule.keep_window_days`; thêm các key "(mới)" |
| P-L | L.6 dòng `feature.pred.entry.enabled`, `feature.pred.scoring.enabled`, `feature.pred.leaderboard.enabled` | Flag gate với bảng TEST_ONLY | Theo dòng P-B ở trên; staging dùng luật v1 thật, không cần TEST_ONLY |
| P-L | L.7 ví dụ registry và bảng fail-safe dòng "Deadline, scoring, tie-break (DEC-002)" | Giá trị production `null`, fail-safe "không nhận prediction" | DEC-002, DEC-026 đã chốt; giá trị production theo 15.9; fail-safe pháp lý là `feature.pred.enabled = false` (X-03) |
| P-M | M.5 ghi chú "scoring engine test bằng bảng TEST_ONLY…" | Chờ DEC-002 | Test bằng luật v1 thật và TV ở 15.3 mục 11 |
| P-M | M.13.2 dòng "Prediction của người khác"; M.13.3 dòng `kickoff_at` đổi, Hoãn/hủy | Nhãn CẦN PHÊ DUYỆT | Không đọc được dự đoán của người khác (HM-PRED-711); xử lý theo 15.3 A, C |
| P-M | M.13.1 dòng Leaderboard | "vẫn hiện cả hai, không có nút tương tác" | Vẫn xếp hạng, tên hiện "Người dùng đã chặn", không mở hồ sơ, theo cả hai chiều |
| P-M | M.13.4 dòng "Scoring" | Khóa (prediction_id, rule_version) | Khóa (prediction_id, rule_version, result_revision) và ledger `idempotency_key` |
| P-M | M.14 AC-PRED-01…05; M.15 AC-PRED-06, 07 | Bản AC kèm nhãn CẦN PHÊ DUYỆT; AC-PRED-07 "scoring tắt khi chưa có bảng điểm" | Thay bằng 15.11.1; AC-PRED-07 nói về chấm tự động tắt → `held` |
| P-N3 | N.6 dòng `prediction.result, prediction.voided, prediction.kickoff_changed`, `prediction.reminder` | "trận bị huỷ/hoãn"; dedupe theo `fixture_id`; nhắc "trận bạn đã bật nhắc" | Void gồm mọi lý do ở 15.3 mục 17; dedupe theo 15.12 (17_NOTI); nhắc theo nhóm opt-in, chỉ cho người chưa dự đoán |
| P-C | Ma trận chặn dòng Leaderboard | "Cả hai vẫn hiện; không mở được hồ sơ" | Thêm: che tên thành "Người dùng đã chặn" với người xem có quan hệ chặn (DEC-019) |
| P-A1 | A.4 dòng HM-PRED-001; A.5 hàng 22, 23; ASM-004 | "Blocked" chờ DEC-026; "Scoring tắt tới khi có bảng điểm"; bạn bè chờ duyệt | Hết block; scoring 5/3/2/0 thuộc MVP; bạn bè là [V1] (DEC-035) |
| P-K | K-VN-13 "LQ-15 trước khi build PRED" | Chặn việc build | Được build. Gate X-03 trước 1.0 qua `feature.pred.enabled` |
| P-IV | Bảng slice, dòng 10 và 11 | Phụ thuộc DEC-002 còn mở | DEC-002, DEC-025, DEC-026 đã chốt; slice dùng chương 15 |
