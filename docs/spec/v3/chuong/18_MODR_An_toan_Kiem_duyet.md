# 18. An toàn và kiểm duyệt (MODR)

## 18.1. Mục tiêu, phạm vi MVP, quyết định liên quan

Chương này quy định cách Hang MU giữ cộng đồng an toàn và đáp ứng nghĩa vụ pháp lý về nội dung. Chương sở hữu: báo cáo, ma trận chặn, lọc tự động bằng từ khóa và domain, luật kiểm duyệt trước (`PremodPolicy`), mức độ S0–S3 và SLA, hàng đợi, xử phạt và strike, thông báo xử lý, kháng nghị một cấp, quy trình khẩn cấp S0 (gồm CSAM), quy trình yêu cầu của cơ quan có thẩm quyền, độ phủ nhân sự kiểm duyệt, và phần kiểm duyệt của an toàn trẻ em (18.3.15): lý do báo cáo `child_safety` và `suspected_age_misrepresentation`, mức tối thiểu S1 cho vụ việc có người dưới 18 tuổi, quy trình grooming, danh sách từ khóa "người lớn" gắn nhãn `adults_only`, kiểm duyệt trước cho nhóm `13_15`. Giao diện admin (ADM-02…07, ADM-15…17) đặc tả ở 19_ADM; chương này quy định hành vi, API và dữ liệu mà các màn đó dùng.

App mở cho mọi lứa tuổi (APR-002, DEC-018). Nhóm tuổi, Khu vực phụ huynh, giới hạn thời gian chơi, ma trận hạn chế theo nhóm tuổi và ý nghĩa nhãn `adults_only` thuộc chương 22 (MINR); chương này chỉ làm phần kiểm duyệt mà chương 22 giao (22.16).

| Hạng mục | MVP | Ghi chú |
| --- | --- | --- |
| Báo cáo bài, bình luận, hồ sơ, tin nhắn, nhóm, tin Match Room | Có | DM kèm tin do người báo cáo chọn, có xác nhận đồng ý (DEC-047) |
| Chặn người dùng, hiệu lực trên mọi bề mặt | Có | DEC-019 |
| Lọc từ khóa tiếng Việt (`reject`/`hold`/`flag`/`mask`/`adults_only`) và domain chặn | Có | DEC-020; nhãn `adults_only` theo 22.7 |
| Kiểm duyệt trước theo rủi ro | Có | DEC-020; ảnh NSFW theo 12_COMM (DEC-017); mọi bài và bình luận của nhóm `13_15` (APR-002) |
| An toàn trẻ em: lý do `child_safety`, `suspected_age_misrepresentation`; mức tối thiểu S1; grooming S0 (rule CG-1); báo cáo của phụ huynh; SMS phụ huynh khi trẻ là nạn nhân | Có | DEC-018, DEC-021 (APR-002); 22.3, 22.4, 22.9 |
| Phân loại văn bản tự động bằng ML/LLM | [V1] | DEC-013 |
| S0–S3, SLA, strike, kháng nghị một cấp, token giới hạn khi bị suspend | Có | DEC-021, DEC-048 |
| Quy trình S0, kho bằng chứng CSAM | Có | DEC-017; bật upload ảnh cần X-08 |
| Hàng đợi yêu cầu pháp lý, vai trò Compliance Officer | Có | HM-LEGAL-004, X-12 |
| Mute người dùng toàn app, nhãn "Nhân sự Hang MU", nhãn "Tin đồn", tích xanh | Không | CR-013, CR-015, CR-016; DEC-049 |

Quyết định áp dụng: APR-002; DEC-013, DEC-015, DEC-017, DEC-018, DEC-019, DEC-020, DEC-021, DEC-022, DEC-023, DEC-047, DEC-048, DEC-049, DEC-050, DEC-053; [XNBN] X-08, X-12, X-14.

## 18.2. Yêu cầu

| HM-ID | Yêu cầu | Nguồn |
| --- | --- | --- |
| HM-MODR-201 | Mỗi báo cáo lưu một dòng `reports`; mỗi (người báo cáo, đối tượng) chỉ một báo cáo mở. Mỗi đối tượng chỉ một case mở (`moderation_cases`). Báo cáo luôn kèm snapshot nội dung lúc báo cáo | v2.0 §6.3; P-D2 D.8 |
| HM-MODR-202 | Báo cáo tới sau khi case `resolved` tạo case mới có `previous_case_id`. Không tự gỡ hay phạt chỉ vì có báo cáo; hành động tự động chỉ theo rule ở 18.3.6, mang `rule_id`, và case vẫn cần người xem | v2.0 §6.3; P-D2 D.8 |
| HM-MODR-203 | Loại hành động theo 18.3.8. Trạng thái đối tượng = hành động đang hiệu lực nặng nhất (remove > hide; ban > suspend > restrict) | P-D2 D.9 |
| HM-MODR-204 | Một kháng nghị cho mỗi hành động; quyết định kháng nghị là cuối cùng trong app | P-D2 D.10 |
| HM-MODR-501 | Chặn lưu một chiều ở `user_blocks`, hiệu lực hai chiều; thực thi ở REST, WebSocket, tìm kiếm, worker thông báo và cache. Không áp cho tài khoản nhân sự | DEC-019; P-C C.2.1 |
| HM-MODR-502 | Không báo cho người bị chặn. Mọi truy cập của người bị chặn tới người chặn trả như đối tượng không tồn tại (cùng 404, mã, schema) | P-C C.2.1 |
| HM-MODR-503 | Chặn và bỏ chặn có hiệu lực từ request đầu tiên sau commit | P-C C.2.1 |
| HM-MODR-504 | Ma trận chặn theo bề mặt ở 18.3.3 | DEC-019; P-C C.2.2 |
| HM-MODR-505 | `restrict` mang `scopes[]` ⊂ {`post`, `comment`, `message`, `room_message`, `group_invite`, `profile_edit`, `reaction`}; preset `all_ugc` = mọi scope trừ `reaction`. Người bị hạn chế vẫn đọc, dự đoán, hỏi AI, báo cáo, kháng nghị, xuất dữ liệu, xóa tài khoản | P-C C.2.3 |
| HM-MODR-506 | SLA tính tới hành động đầu tiên (ẩn, gỡ, restrict, hoặc kết luận không vi phạm) theo mức S0–S3 (18.3.5) | P-J J.1; DEC-021 |
| HM-MODR-507 | Thứ tự hàng đợi và khóa case khi nhận xử lý theo 18.3.5 | P-J J.1 |
| HM-MODR-508 | MODR-01 chọn lý do hai bước (nhóm → chi tiết tùy chọn); bộ lý do ở 18.3.1, gồm `illegal_vn`, `child_safety`, `suspected_age_misrepresentation`, `csam` | P-J J.2; HM-LEGAL-005; DEC-018; 22.9 |
| HM-MODR-509 | Danh sách từ khóa và domain có version, quy trình đề xuất → duyệt → kích hoạt, so khớp sau chuẩn hóa tiếng Việt (18.3.4) | DEC-020; P-J J.3 |
| HM-MODR-510 | Tự động không cần người chỉ gồm: hash CSAM khớp; từ khóa `reject`/`hold`/`adults_only`; giữ chờ duyệt bài và bình luận của nhóm `13_15`; rate limit; rule ẩn khẩn cấp ER-1; rule cắt liên lạc grooming CG-1; rule khóa vi phạm pháp luật LV-1 (18.3.6) | v2.0 §6.3; P-J J.3; APR-002 |
| HM-MODR-511 | `PremodPolicy.evaluate` là điểm kiểm duyệt trước duy nhất cho bài, bình luận, trường hồ sơ, tên và mô tả nhóm, tin nhắn, tin phòng (18.3.4); hook cũng trả nhãn `audience_restriction` (22.7) | DEC-020; 22.7 |
| HM-MODR-512 | Strike theo mức, có hạn, thang xử phạt gợi ý cấu hình được; moderator làm khác thang phải ghi lý do (18.3.7) | P-J J.4 |
| HM-MODR-513 | Mọi hành động ghi actor, role, đối tượng, reason code, ghi chú, thời hạn, `case_id`, `request_id`; audit cùng transaction | v2.0 §6.3; HM-GOV-010 |
| HM-MODR-514 | Kháng nghị một cấp: phạm vi, thời hạn, người xử lý khác người quyết định gốc, SLA (18.3.9) | v2.0 §6.3; P-J J.4 |
| HM-MODR-515 | Thông báo xử lý (MODR-02) nêu hành động, lý do, thời hạn, strike, bước tiếp theo, nút kháng nghị; không nêu người báo cáo, ghi chú nội bộ, cách phát hiện (18.3.10) | P-J J.4 |
| HM-MODR-516 | Quy trình khẩn cấp S0 và xử lý bằng chứng CSAM (18.3.11) | DEC-017; DEC-021; P-J J.5 |
| HM-MODR-517 | Chính sách nội dung đặc thù bóng đá đưa vào Tiêu chuẩn cộng đồng (18.3.14) | P-J J.6 |
| HM-MODR-518 | Báo cáo tin nhắn riêng chỉ kèm tin do người báo cáo chọn và xác nhận đồng ý; moderator chỉ xem snapshot; không có API đọc hội thoại DM hay nhóm | DEC-047; 13_CHAT QT-09 |
| HM-MODR-519 | Danh tính người báo cáo không bao giờ xuất hiện trong response, thông báo hay export gửi cho người bị báo cáo; trong admin bị che, chỉ mở bằng quyền riêng kèm lý do và audit | v2.0 §6.4 #19 |
| HM-MODR-520 | Vi phạm pháp luật lặp lại: từ `modr.legal_lock.threshold_count = 3` lần trong `modr.legal_lock.window_days = 30` ngày thì khóa `modr.legal_lock.duration_days = 30` ngày; khóa vĩnh viễn theo 18.3.7 | X-12; NĐ 147 Đ35 k7; NĐ 333 Đ16 k4 |
| HM-MODR-521 | Hàng đợi yêu cầu pháp lý với thời hạn: gỡ 24 giờ (khẩn 6 giờ), cung cấp thông tin 24 giờ (khẩn 3 giờ), khóa tài khoản 24 giờ; khiếu nại của người dùng về nội dung vi phạm pháp luật 48 giờ (18.3.12) | HM-LEGAL-004; K-VN-07; R3 |
| HM-MODR-522 | Độ phủ nhân sự theo DEC-021; Match Room chỉ mở khi có moderator trực (18.3.13) | DEC-021; DEC-015 |
| HM-MODR-523 | Báo cáo `suspected_age_misrepresentation` → mức S1. Khi moderator kết luận người dùng có vẻ thuộc nhóm tuổi nhỏ hơn nhóm đang khai, hành động là `age_review_lock` theo 22.9 HM-MINR-602 (HM-AUTH-506); không dùng ảnh giấy tờ, không xóa tài khoản vì tuổi | DEC-018 (APR-002); 22.9 |
| HM-MODR-524 | Người bị `suspended` dùng token `limited.suspended` để xem thông báo xử lý, kháng nghị, xuất dữ liệu, xóa tài khoản | DEC-048; HM-AUTH-204 |
| HM-MODR-525 | Bài chờ duyệt quá `modr.premod.max_pending_hours = 24` giờ: vẫn ẩn, báo tác giả, đẩy lên đầu hàng duyệt | DEC-020 |
| HM-MODR-526 | Chống lách ban: giữ HMAC số điện thoại và `installation_id` của tài khoản bị ban trong `modr.ban_evasion.hash_retention_days = 365` ngày; đăng ký khớp thì bị từ chối (10_AUTH) | P-J J.9 |
| HM-MODR-527 | Case có người dưới 18 tuổi liên quan (`minor_involved = true`, 18.3.15) có mức tối thiểu `modr.minor.min_case_severity = S1`. Áp cho case `report`, `automated`, `legal`; không áp cho case `premod` | DEC-021 (APR-002); 22.16 |
| HM-MODR-528 | Mọi bài và bình luận của tác giả `age_band = 13_15` bị giữ chờ duyệt (`PremodPolicy` dòng 2, 18.3.4) | DEC-020 (APR-002); 22.5 |
| HM-MODR-529 | Danh sách từ khóa có nhóm "Nội dung người lớn" với action `adults_only`: khớp thì nội dung mang `audience_restriction = adults_only` (22.7 HM-MINR-401). Moderator gắn hoặc gỡ nhãn bằng action `set_audience_restriction` | 22.7 |
| HM-MODR-530 | Người lớn có hành vi tìm cách tiếp cận người dưới 18 tuổi (grooming) là S0: rule CG-1 cắt liên lạc ngay khi có báo cáo, moderator khóa tài khoản ngay khi có dấu hiệu, giữ bằng chứng (18.3.11, 18.3.15) | 22.9 HM-MINR-603 |
| HM-MODR-531 | Case S0/S1 mà moderator xác nhận một người dưới 18 tuổi là nạn nhân: phát `modr.minor_victim_confirmed` để 22 gửi SMS `guardian.child_safety_case` tới phụ huynh đang liên kết, không kèm chi tiết (22.3 HM-MINR-106) | 22.3; 17_NOTI HM-NOTI-212 |
| HM-MODR-532 | Phụ huynh báo cáo được người dùng hoặc nội dung liên quan tới con từ Khu vực phụ huynh; báo cáo đi cùng service với `POST /reports`, case `minor_involved = true` (18.3.2 mục 14) | 22.4 |
| HM-LEGAL-004 | Hàng đợi "Yêu cầu pháp lý" trong admin (quy trình ở 18.3.12, màn ADM-15) | P-K; 20_PRIV |
| HM-LEGAL-005 | Lý do báo cáo `illegal_vn` ("Vi phạm pháp luật Việt Nam"), xử lý trong hạn `modr.illegal_content.user_complaint_deadline_hours = 48` giờ | P-K K-VN-07 |

## 18.3. Quy tắc nghiệp vụ

### 18.3.1. Lý do báo cáo và mức độ (HM-MODR-508)

Người báo cáo chọn nhóm; chi tiết là tùy chọn. Moderator gắn hoặc sửa sub-code và mức (có audit). Mức của case = mức cao nhất trong các báo cáo và trigger tự động của case; case `minor_involved = true` không thấp hơn S1 (HM-MODR-527, 18.3.15). Cột "PL" = mặc định `legal_violation = true` khi vi phạm được xác nhận (dùng cho LV-1); danh sách ở `modr.legal_violation.reason_codes`.

| Code — nhãn cho người báo cáo | Mức mặc định của nhóm | Sub-code (mức) | PL |
| --- | --- | --- | --- |
| `spam` — Spam, quảng cáo | S3 | `commercial`, `flood` (S3) | — |
| `scam` — Lừa đảo | S1 | `phishing`, `betting` (nhà cái, bán "soi kèo"), `ticket_merch`, `fake_giveaway` (S1) | `phishing`, `betting` |
| `harassment` — Quấy rối, bắt nạt | S2 | `user`, `player_official` (S2); `brigading` (S1) | — |
| `hate` — Thù ghét, phân biệt đối xử | S2 | `racism`, `religion`, `gender_lgbt`, `region`, `disability`, `tragedy` (S2; moderator nâng S1 khi nhắm người cụ thể hoặc có chiến dịch) | — |
| `violence` — Bạo lực, đe dọa | S1 | `threat_credible` (S0), `terror_extremism` (S1), `graphic` (S2) | `threat_credible`, `terror_extremism` |
| `self_harm` — Tự hại, tự tử | S1 | `imminent` (S0), `discussion` (S2), `promotion` (S1) | — |
| `sexual_content` — Nội dung tình dục | S2 | `adult` (S2), `non_consensual` (S1) | `non_consensual` |
| `csam` — Xâm hại tình dục trẻ em | S0 | `material`, `grooming`, `sexualization` (S0) | Tất cả |
| `child_safety` — An toàn trẻ em (người dưới 18 tuổi bị tiếp cận, dụ dỗ, bắt nạt) | S1 | `grooming` (S0: người lớn tìm cách tiếp cận, lấy lòng, dụ dỗ trẻ, chưa có yếu tố tình dục rõ); `contact_request` (S1: xin số điện thoại, địa chỉ, ảnh, hẹn gặp, rủ sang app khác); `adult_content_to_minor` (S1: gửi nội dung người lớn cho trẻ); `bullying` (S1: bắt nạt trẻ) | `grooming` |
| `doxxing` — Lộ thông tin cá nhân | S1 | `contact`, `address`, `id_document` (S1) | `id_document` |
| `impersonation` — Mạo danh | S2 | `player_club`, `journalist`, `user` (S2); `staff` (S1) | — |
| `misinformation` — Tin sai sự thật | S3 | `fake_transfer`, `fake_quote`, `match_data` (S3) | — |
| `copyright` — Bản quyền | S3 | `piracy_link` (S2); `media` (S3) | — |
| `illegal_vn` — Vi phạm pháp luật Việt Nam | S2 | `general` (S2); `authority_request` (S2, chỉ Compliance Officer gắn) | Tất cả |
| `suspected_age_misrepresentation` — Người dùng có thể khai sai tuổi | S1 | `younger` (có vẻ nhỏ hơn tuổi khai), `older` (có vẻ lớn hơn tuổi khai, ví dụ người lớn giả làm trẻ em) (S1) | — |
| `other` — Khác | S3 | — | — |

- Mức mặc định của nhóm áp khi người báo cáo không chọn sub-code; chọn sub-code thì lấy mức của sub-code.
- `csam.grooming` dùng khi có yếu tố tình dục; `child_safety.grooming` dùng khi chưa có. Cả hai là S0 và đi cùng quy trình grooming (18.3.11, 18.3.15).
- `suspected_age_misrepresentation.older` mà moderator thấy dấu hiệu tiếp cận trẻ em thì đổi sang `child_safety.grooming` (có audit).
- `self_harm.discussion`, `self_harm.imminent` và `suspected_age_misrepresentation` không tạo strike cho người bị báo cáo.
- Khi người báo cáo chọn `self_harm` hoặc `child_safety`, bước xác nhận của MODR-01 hiện sheet tài nguyên hỗ trợ từ `safety.support_resources`. Người báo cáo dưới 18 tuổi thấy trước các mục `audience = minor` và câu "Hãy kể với cha mẹ hoặc một người lớn bạn tin cậy".

### 18.3.2. Báo cáo (HM-MODR-201, 202, 518, 519)

1. **Đối tượng:** `post`, `comment`, `user` (hồ sơ), `message` (DM, nhóm hoặc Match Room), `conversation` (nhóm). Câu trả lời AI báo cáo theo 16_AI, không vào hàng đợi này.
2. **Người báo cáo:** tài khoản `active` hoặc `restricted`, kể cả tài khoản đang `age_review_lock` và tài khoản dưới 18 tuổi đã hết thời gian chơi trong ngày (`POST /reports`, `GET /safety/support-resources` nằm trong danh sách được phép của 22.6 HM-MINR-305). Token `limited.*` không báo cáo được. Phụ huynh báo cáo theo mục 14. Không tự báo cáo nội dung, tài khoản của mình (422 `MODR_REPORT_SELF`).
3. **Quyền thấy đối tượng:** đối tượng phải hiển thị với người báo cáo, trừ trường hợp người báo cáo là người chặn và đối tượng là hồ sơ hoặc tin nhắn cũ của người bị chặn (báo cáo từ PRIV-02 hoặc lịch sử DM). Không thỏa → 404.
4. **Trùng:** cùng người báo cáo, cùng đối tượng, báo cáo cũ còn mở → trả 200 báo cáo cũ (`duplicate = true`), không tạo dòng mới; client hiện "Bạn đã báo cáo nội dung này".
5. **Gom case:** báo cáo gắn vào case mở của đối tượng; chưa có thì tạo case `new`. `reporter_count` đếm người báo cáo khác nhau. Mức case = max (18.3.1).
6. **Snapshot:** trong cùng transaction, lưu `report_evidence` gồm văn bản, version, tác giả, thời điểm, tham chiếu ảnh của đối tượng. Ảnh được gắn cờ giữ bằng chứng để job dọn của 12_COMM không xóa khi case còn mở.
7. **DM và nhóm (DEC-047, 13_CHAT QT-09):** request có `attached_message_ids[]` (tin bị báo cáo luôn có; thêm tối đa `chat.report.max_attached_messages = 20` tin) và `attachment_consent = true`. Thiếu đồng ý → 422 `MODR_ATTACHMENT_CONSENT_REQUIRED`. Tin không cùng hội thoại, không `visible` với người báo cáo → 422 `MODR_REPORT_ATTACHMENT_INVALID`. Server lưu snapshot từng tin. Admin chỉ đọc snapshot; không có API nào đọc hội thoại DM hay nhóm.
8. **Match Room:** báo cáo tin phòng không cần chọn tin; case gắn cờ `room_live = true` khi phòng `active` (ưu tiên 18.3.5).
9. **Ghi chú:** tùy chọn, tối đa `modr.report.note_max_chars = 500` ký tự, qua bộ lọc `reject`.
10. **Phản hồi:** chuỗi `modr.report.submitted`; MODR-01 gợi ý chặn người bị báo cáo (MODR-05).
11. **Rate limit:** lớp `rep` của 03 (`ratelimit.report.per_hour = 20`, chung với kháng nghị).
12. **Ẩn danh người báo cáo (HM-MODR-519):** người bị báo cáo, người thứ ba không bao giờ biết ai báo cáo, qua bất kỳ API, thông báo, export hay audit nào họ đọc được. Admin thấy `reporter_id` bị che; mở cần quyền `modr.reporter.reveal`, nhập lý do, audit `modr.sensitive_content_viewed`.
13. **Kết quả cho người báo cáo:** khi case `resolved`, mỗi báo cáo đóng với `outcome`; phát `report.resolved` với `outcome` ∈ {`removed`, `actioned`, `no_violation`}: `removed` khi đối tượng bị `hide`/`remove`/`reject` hoặc tài khoản bị suspend/ban; `actioned` khi chỉ có warn/restrict/`set_audience_restriction`; `no_violation` khi kết luận không vi phạm. Case `duplicate`, `target_gone` không phát. Báo cáo của phụ huynh không phát `report.resolved` vào trung tâm thông báo; `outcome` hiện ở MINR-01 (22.4).
14. **Báo cáo của phụ huynh (HM-MODR-532, 22.4):** phiên `guardian` gọi endpoint của 22 (`POST /guardian/children/{child_id}/reports`), endpoint này gọi cùng service báo cáo với `reporter_kind = guardian`, `reporter_guardian_id`, `reporter_id = NULL`, `child_user_id`.
    - Đối tượng được phép: `user` (người trong danh sách hội thoại, người theo dõi hoặc người được trẻ theo dõi); `post`, `comment` của trẻ và bình luận trên bài của trẻ. Không có `message` vì phụ huynh không xem nội dung tin nhắn (22.4); moderator chỉ xem tin khi trẻ hoặc người khác báo cáo kèm tin (DEC-047).
    - Mọi lý do ở 18.3.1 dùng được; case luôn `minor_involved = true`, mức tối thiểu S1.
    - Trùng, gom case, snapshot, rate limit `rep` tính theo `guardian_id`; danh tính phụ huynh được che như người báo cáo (HM-MODR-519).
    - Đối tượng ngoài phạm vi trên → 404.

### 18.3.3. Ma trận chặn (HM-MODR-501…504, DEC-019)

A chặn B. Lưu một dòng (A → B); mọi kiểm tra dùng điều kiện hai chiều `EXISTS (blocker=A, blocked=B) OR (blocker=B, blocked=A)` với dòng đang hiệu lực. Không báo cho B.

| Bề mặt | Hiệu lực (hai chiều trừ phần ghi "A:", "B:") | Chương thực thi |
| --- | --- | --- |
| Hồ sơ | A: mở hồ sơ B (từ PRIV-02, link) thấy thẻ tối thiểu "Bạn đã chặn {nickname}" + "Bỏ chặn", không có nội dung. B: hồ sơ A trả 404 `common.denied.generic` | 11_PROF |
| Feed, chi tiết bài | Không thấy bài của nhau; link trực tiếp → 404 | 12_COMM R16 |
| Bình luận | Không thấy bình luận của nhau; không bình luận vào bài của nhau. Bình luận của bên kia ở bài người thứ ba mà còn trả lời hiển thị → placeholder "Bình luận không khả dụng" để giữ luồng | 12_COMM |
| Like | Không Like nội dung của nhau (404); số đếm giữ nguyên; danh sách người Like ẩn bên kia | 12_COMM |
| Mention | Không gợi ý; gõ tay thành chữ thường; không thông báo | 12_COMM, 17_NOTI |
| Follow | Follow hai chiều bị xóa trong cùng transaction chặn; không follow lại được (404); ẩn nhau trong danh sách người theo dõi của người thứ ba | 11_PROF |
| DM 1:1 | Không tạo mới; không bên nào gửi được; lịch sử giữ để báo cáo; lời mời `pending` → `cancelled` | 13_CHAT QT-10 |
| Nhóm chung | Cả hai ở lại; không mời nhau; tin của bên kia thu gọn với người chặn, banner một lần; không push do tin của bên kia | 13_CHAT QT-10 |
| Match Room | Tin của B thu gọn với A (`collapsed = true`); B không mention, trích dẫn A | 13_CHAT QT-10 |
| Tìm kiếm | Không tìm thấy nhau (người, bài) | 12_COMM |
| Thông báo | Không tạo thông báo do bên kia gây ra; mục cũ ẩn khi tải; push đã xếp hàng được kiểm lại lúc gửi và hủy | 17_NOTI |
| Leaderboard | Vẫn xếp hạng đầy đủ; người xem có quan hệ chặn thấy "Người dùng đã chặn", avatar mặc định, không mở hồ sơ; áp cả hai chiều | 15_PRED mục 36 |
| Báo cáo | Chặn không ảnh hưởng quyền báo cáo của A (18.3.2 mục 3) | 18 |
| Nhân sự | Không áp với tài khoản admin | 19_ADM |

**Quy tắc chặn:**
- Chặn chính mình → 422 `MODR_BLOCK_SELF`. Người đích không tồn tại hoặc `deleted` → 404. Chặn khi bên kia đã chặn mình vẫn thành công như bình thường (không lộ chiều ngược).
- Lặp lại lệnh chặn khi đang chặn → 200 kết quả cũ (idempotent tự nhiên).
- Tối đa `modr.block.max_per_user = 2000` người đang chặn; vượt → 409 `MODR_BLOCK_LIMIT`.
- **Bỏ chặn:** hiển thị khôi phục từ request kế tiếp; không khôi phục follow, lời mời; không báo B.
- **Chặn lại:** phải chờ `modr.block.reblock_cooldown_hours = 48` giờ từ lúc bỏ chặn; sớm hơn → 409 `MODR_REBLOCK_COOLDOWN` kèm `details.retry_at`.
- **Tác dụng phụ trong cùng transaction:** dòng `user_blocks`; xóa `follows` hai chiều và cập nhật bộ đếm (11_PROF); outbox `block.changed`; audit `block.created`/`block.removed`. Sau commit xóa cache `blocks:{user_id}` của cả hai (`cache.blocks.ttl_seconds = 600`) và phát nội bộ tới node `rt` để gắn `collapsed`, thu hồi subscription liên quan.

**Restrict, suspend, ban với người khác nhìn vào (không phải chặn):**

| Trạng thái của B | Người khác thấy | B |
| --- | --- | --- |
| `restricted` | Bình thường | Lệnh ghi thuộc scope bị chặn: 403 `ACCOUNT_RESTRICTED` kèm `details.scopes`, `details.until`; banner MODR-04 |
| `suspended` (có thời hạn) | Hồ sơ, bài cũ vẫn hiện; không xuất hiện trong tìm kiếm, gợi ý mention | Token `limited.suspended`; MODR-04 toàn màn; WebSocket đóng `4403` |
| Ban | Hồ sơ 404; bài, bình luận chuyển `hidden` cùng transaction; khôi phục khi ban bị thu hồi | Như suspended, không có thời hạn |
| `age_review_lock` (22.9 HM-MINR-602) | Hồ sơ hiện, không xuất hiện trong tìm kiếm | Chỉ đọc (mọi scope ghi bị chặn); quyền đọc theo ma trận 22.5 của nhóm tuổi nghi ngờ `scope.suspected_age_band` (ví dụ ẩn nội dung `adults_only`); banner MODR-04 biến thể tuổi |

Ma trận chặn ở trên áp như nhau cho mọi nhóm tuổi. Hạn chế theo nhóm tuổi (ai nhắn tin, theo dõi, tìm thấy ai) là lớp riêng của 22.5, kiểm sau khi kiểm chặn; người bị chặn vì tuổi của người nhận nhận phản hồi chung của 22.5, không phải phản hồi chặn.

### 18.3.4. Lọc tự động và kiểm duyệt trước (HM-MODR-509, 510, 511, DEC-020)

**Chuẩn hóa văn bản** (cùng một hàm cho mọi bề mặt, có test vector):
1. Unicode NFC; chữ thường.
2. Bỏ ký tự zero-width, bidi control.
3. Gộp ký tự lặp từ 3 lần trở lên thành 1.
4. Bỏ ký tự chèn giữa các chữ cái của một từ (dấu chấm, khoảng trắng đơn, gạch, gạch dưới) khi chuỗi tạo thành khớp một mục.
5. Ánh xạ leet và teencode theo bảng `teencode_map` của version danh sách đang hoạt động (ví dụ `0→o`, `1→i`, `3→e`, `4→a`, `@→a`, `$→s`).
6. Tạo bản bỏ dấu (`đ→d`).
7. Khớp theo âm tiết, không theo chuỗi con. Mục có dấu chỉ so với văn bản có dấu; mục không dấu so với bản bỏ dấu (nhiều từ thường và từ tục chỉ khác dấu).
8. Mục có `exceptions[]` (cụm từ hợp lệ chứa mục) thì không khớp khi cụm ngoại lệ có mặt.

**Danh sách:** mỗi mục có `kind` (`term` | `domain`), `group`, `action` ∈ {`reject`, `hold`, `flag`, `mask`, `adults_only`}, `surfaces[]`. Domain khớp theo host và mọi subdomain sau khi chuẩn hóa IDN. Danh sách ban đầu do Safety Lead người Việt soạn, kiểm bằng bộ mẫu dương và âm; AI không tự sinh mục.

| Nhóm khởi tạo | Action | Ghi chú |
| --- | --- | --- |
| Tục tĩu | `mask` | Hiện `***` |
| Miệt thị, phân biệt chủng tộc, vùng miền | `hold` | Case S2 |
| Đe dọa | `hold` | Case S1 |
| Tự hại | `flag` | Không phạt; case S2; tác giả được hiện tài nguyên hỗ trợ |
| Lừa đảo, cá cược, xem lậu (từ và domain) | `reject` | Nhóm "cá cược" là nguồn của `ai.policy.blocked_terms` (16_AI) |
| Nội dung người lớn (tình dục không phạm pháp, rượu bia, chất kích thích, bạo lực nặng, từ ngữ chỉ hợp người lớn) | `adults_only` | Gắn `audience_restriction = adults_only` (22.7 HM-MINR-401); không phạt, không tạo case |

**`PremodPolicy.evaluate(surface, author_id, normalized_text, has_link, image_count, image_state, minor_context)`** trả `{decision ∈ allow|mask|hold|reject, reason_code, case_severity?, show_support, audience_restriction ∈ all|adults_only}`. Hook tự đọc `age_band` của tác giả từ `author_id`. `minor_context = true` khi bề mặt `message` có thành viên hội thoại dưới 18 tuổi (13_CHAT truyền vào). Thứ tự đánh giá, dừng ở dòng đầu tiên cho `reject` hoặc `hold`:

| # | Điều kiện | Bề mặt áp dụng | Kết quả |
| --- | --- | --- | --- |
| 1 | Khớp mục `reject` (từ hoặc domain) | Mọi bề mặt | `reject`, `reason_code` = nhóm |
| 1a | Tác giả dưới 18 tuổi khớp mục `hold` hoặc `adults_only`; hoặc `minor_context = true` và khớp mục `hold` hoặc `adults_only` | `room_message` (tác giả dưới 18 tuổi); `message` (DM, nhóm) | `reject` (`minor_strict_filter`). Đây là "lọc từ khóa ở mức chặt nhất" của 22.5 |
| 2 | Tác giả `age_band = 13_15` (HM-MODR-528) | `post`, `comment` | `hold` (`minor_premod`) |
| 3 | Tài khoản tạo chưa đủ `modr.premod.new_account_hours = 72` giờ và bài có ảnh hoặc link | `post` | `hold` (`new_account_media_link`) |
| 4 | Khớp mục `hold` | `post`, `comment`, `profile` | `hold` |
| 5 | Tác giả có ≥ `modr.premod.min_active_strikes = 1` strike còn hiệu lực | `post` | `hold` (`active_strike`) |
| 6 | Có ảnh ở trạng thái `pending_review` (vùng "giữ" NSFW, `media.nsfw.hold_threshold = 0.60`, 12_COMM) | `post`, avatar, ảnh nhóm | `hold` (`media_review`) |
| 7 | Khớp mục `mask` | `post`, `comment`, `profile` | `mask` (lưu bản gốc, hiển thị bản che) |
| 8 | Khớp mục `flag` | `post`, `comment`, `profile` | `allow` + tạo case tự động mức của nhóm; `show_support = true` với nhóm tự hại |
| 9 | Còn lại | — | `allow` |

- **Nhãn `audience_restriction`** tính độc lập với `decision`: khớp mục `adults_only` trên `post`, `comment`, `room_message` → `audience_restriction = adults_only`, kể cả khi `decision` là `hold` hoặc `mask`; còn lại `all`. Module nội dung (12_COMM, 13_CHAT) lưu cột `audience_restriction` cùng transaction ghi nội dung và áp hiển thị theo 22.7 (ẩn với người dưới 18 tuổi; Match Room che ký tự với người dưới 18 tuổi, HM-MINR-403). Gắn nhãn tự động không tạo case, không tạo `moderation_actions`; moderator đổi nhãn bằng action `set_audience_restriction` (18.3.8), action đang hiệu lực thắng kết quả từ khóa.
- Tác giả `under_13` không tới được hook ở `post`, `comment`, `room_message`: 12_COMM, 13_CHAT trả `403 MINR_AGE_RESTRICTED` trước (22.5).
- Bề mặt `message` (DM, nhóm), `room_message`, `group_name`/`group_description`/`group_rules`: chỉ áp dòng 1 và dòng 1a. Không giữ chờ duyệt, không mask (DEC-020, 13_CHAT HM-CHAT-508). Lọc chạy bằng máy, không lưu kết quả cho người đọc.
- Bình luận chỉ bị giữ khi khớp `hold` (dòng 4), trừ bình luận của tác giả `13_15` (dòng 2).
- Case `premod` lý do `minor_premod` có mức S2 như mọi case `premod`; mức tối thiểu S1 của HM-MODR-527 không áp cho hàng `premod`. Duyệt bài `minor_premod` cũng kiểm nhãn: moderator gắn `adults_only` thì bài được duyệt nhưng ẩn với người dưới 18 tuổi.
- Áp cả khi sửa (12_COMM R12).
- `hold` tạo case `case_type = premod` ở hàng `premod` (ADM-16), mức S2 trừ khi nhóm ghi khác.
- Từ chối tự động bằng từ khóa không tạo strike.
- Hiệu năng: đánh giá ≤ `modr.keyword.eval_p95_ms = 50` ms p95 cho văn bản 2.000 ký tự. Danh sách biên dịch thành automaton trong bộ nhớ mỗi node, nạp lại khi có `keyword_list.activated` (tối đa 60 giây).
- **Version danh sách:** `draft` → `pending_approval` → `active` → `retired`. Người kích hoạt khác người đề xuất. Một version `active` tại mỗi thời điểm. Trước khi duyệt, admin chạy bộ mẫu kiểm (`POST /admin/keyword-lists/{id}/test`); version mới không được làm hỏng mẫu nào đang pass.

**Quá hạn kiểm duyệt trước (HM-MODR-525):** job mỗi 5 phút tìm item `premod` quá `modr.premod.max_pending_hours = 24` giờ: phát `premod.overdue` (17_NOTI loại 15, chỉ cho `post`), đặt `priority_boost = true` để item lên đầu ADM-16; nội dung vẫn ẩn.

**Quyết định ở ADM-16:** duyệt → nội dung `published` (ảnh `attached`), case `resolved` (`no_violation`); từ chối → action `reject_content` có reason code, strike theo 18.3.7, thông báo MODR-02, kháng nghị được.

### 18.3.5. Mức độ, SLA, hàng đợi (HM-MODR-506, 507)

| Mức | Định nghĩa | SLA hành động đầu tiên | Trực |
| --- | --- | --- | --- |
| S0 | Nguy hiểm tính mạng; trẻ em bị xâm hại; người lớn tìm cách tiếp cận người dưới 18 tuổi (grooming) | `modr.sla.s0_first_action_minutes = 60` | 24/7 on-call, page ngay khi tạo case |
| S1 | Nguy cơ cao cho người thật hoặc tiền; mọi vụ việc có người dưới 18 tuổi liên quan (mức tối thiểu, HM-MODR-527); nghi khai sai tuổi | `modr.sla.s1_first_action_hours = 4` | 24/7 on-call |
| S2 | Vi phạm rõ, ảnh hưởng cá nhân; vi phạm pháp luật do người dùng báo | `modr.sla.s2_first_action_hours = 24` | Ca ngày |
| S3 | Vi phạm nhẹ hoặc cần thẩm định | `modr.sla.s3_first_action_hours = 72` | Ca ngày |
| Phòng live | Báo cáo tin Match Room khi phòng `active` | `modr.sla.room_live_first_action_minutes = 10` (nếu mức S cho hạn ngắn hơn thì lấy hạn ngắn hơn) | Moderator trực phòng (ADM-17) |

- `sla_due_at` = thời điểm tạo case + SLA của mức; đổi mức thì tính lại từ thời điểm tạo case. Báo cáo `illegal_vn` không bao giờ có hạn quá `modr.illegal_content.user_complaint_deadline_hours = 48` giờ.
- Tới `modr.sla.alert_pct = 75`% thời hạn mà chưa có hành động đầu tiên: cảnh báo trưởng ca ở ADM-02. Quá hạn S0, S1: page on-call (kênh cảnh báo của 03). Case S0 page ngay khi tạo.

| Hàng | Nội dung | Màn |
| --- | --- | --- |
| `s0` | Case S0 (báo cáo, hash CSAM, ER-1) | ADM-03 (ghim đầu), ADM-04 |
| `reports` | Case báo cáo S1–S3 | ADM-03, ADM-04 |
| `room_live` | Case `room_live = true` | ADM-17 và ADM-03 |
| `premod` | Item giữ chờ duyệt: bài, bình luận, trường hồ sơ, avatar, ảnh nhóm | ADM-16 |
| `appeals` | Kháng nghị | ADM-05 |
| `legal` | Yêu cầu của cơ quan có thẩm quyền | ADM-15 |

**Thứ tự trong hàng** (HM-MODR-507): mức S → có `csam` hoặc `child_safety` → `minor_involved` → `sla_due_at` sớm hơn → `reporter_count` lớn hơn → `room_live` → `created_at` cũ hơn. Bộ lọc ADM-03: mức, nhóm lý do, loại đối tượng, tuổi case (thời gian chờ), trạng thái, `minor_involved`. Trong hàng `premod`, item `minor_premod` sắp như item khác theo `created_at`, `priority_boost` lên đầu.

**Khóa case:** moderator nhận case → `in_review`, khóa `modr.case.lock_minutes = 15` phút, gia hạn khi còn thao tác; người khác thao tác trên case đang khóa → 409 `MODR_CASE_LOCKED`. Hết khóa không thao tác → case về `new`.

### 18.3.6. Rule tự động đã duyệt (HM-MODR-510)

| Rule | Điều kiện | Hành động tự động | Sau đó |
| --- | --- | --- | --- |
| CSAM-1 | Ảnh khớp hash CSAM (12_COMM R26, R31) | Ảnh `rejected`; nội dung chứa ảnh `hidden`; action `ban` tài khoản (`rule_id = CSAM-1`), thu hồi phiên; bằng chứng vào kho (18.3.11); legal hold chặn xóa tài khoản | Case S0; Safety Lead xác nhận trong `modr.zero_tolerance.review_hours = 24` giờ |
| CG-1 | Báo cáo `child_safety.grooming` hoặc `csam.grooming` nhắm tới tài khoản `age_band = 18_plus`, khi người báo cáo dưới 18 tuổi, hoặc là phụ huynh (18.3.2 mục 14), hoặc tin bị báo cáo nằm trong hội thoại có thành viên dưới 18 tuổi | `restrict` scope `message`, `room_message`, `group_invite`, `comment` (`rule_id = CG-1`) tới khi case đóng; 13_CHAT chặn gửi trong mọi hội thoại DM và nhóm giữa người bị báo cáo và người dưới 18 tuổi; người bị báo cáo ẩn khỏi tìm kiếm của người dưới 18 tuổi; snapshot của case mang `legal_hold = true` | Case S0, page ngay; moderator làm theo 18.3.15; không strike, notice chỉ ghi "Tài khoản đang được xem xét theo Tiêu chuẩn cộng đồng" |
| ER-1 | ≥ `modr.emergency_autohide.min_unique_reporters = 3` người báo cáo khác nhau, mỗi người có tài khoản ≥ `modr.emergency_autohide.reporter_min_account_age_days = 7` ngày, báo `csam` hoặc `violence` cùng một nội dung trong `modr.emergency_autohide.window_minutes = 30` phút | `hide_content` (`rule_id = ER-1`) | Case S0; không gỡ vĩnh viễn, không strike khi chưa có người xác nhận |
| KW-1 | Khớp từ khóa `reject`/`hold`; tác giả `13_15` (dòng 2) | Theo 18.3.4 | — |
| KW-2 | Khớp từ khóa `adults_only` | `audience_restriction = adults_only` theo 18.3.4 | Không case, không strike |
| LV-1 | Xác nhận vi phạm pháp luật thứ `modr.legal_lock.threshold_count = 3` trong `modr.legal_lock.window_days = 30` ngày | `suspend` `modr.legal_lock.duration_days = 30` ngày (`rule_id = LV-1`), trong cùng transaction với xác nhận | Notice, kháng nghị được |
| RL | Rate limit 03, 12_COMM R4, 13_CHAT QT-11 | 429 | Không tự restrict |

### 18.3.7. Strike và thang xử phạt (HM-MODR-512, 520)

- **Strike:** mỗi case có vi phạm được xác nhận tạo một dòng `user_strikes` cho người vi phạm với điểm `modr.strike.points = {S3: 1, S2: 2, S1: 3}`. Hết hạn sau `modr.strike.expiry_days = 90` ngày (S1: `modr.strike.severe_expiry_days = 365`). Mức dùng để tính điểm là mức của vi phạm theo reason code đã xác nhận (18.3.1), không phải mức tối thiểu S1 do `minor_involved` (HM-MODR-527): ví dụ người dùng 16 tuổi spam vẫn nhận strike S3. Không strike cho: `hide_content` chưa xác nhận, `room_mute`, `close_comments`, `revoke_sessions`, `set_audience_restriction`, `age_review_lock`, `restrict` của rule CG-1, `self_harm.discussion`, `self_harm.imminent`, `suspected_age_misrepresentation`, giữ chờ duyệt `minor_premod`, từ chối tự động bằng từ khóa.
- **Thang gợi ý** `modr.strike.ladder` theo tổng điểm còn hiệu lực sau khi cộng:

| Tổng điểm | 1 | 2 | 3 | 4 | 5 | ≥ 6 |
| --- | --- | --- | --- | --- | --- | --- |
| Gợi ý | `warn` | `restrict` 24 giờ | `restrict` 7 ngày | `suspend` 7 ngày | `suspend` 30 ngày | `ban` (cần người duyệt thứ hai) |

- Moderator chọn hành động khác gợi ý → bắt buộc `override_note`. Thời hạn chọn được: `modr.restrict.durations_hours = 24, 72, 168`; `modr.suspend.durations_days = 1, 7, 30`.
- **Không khoan nhượng** (ban ngay, senior duyệt lại trong `modr.zero_tolerance.review_hours = 24` giờ): `csam.*`, `child_safety.grooming`, `violence.threat_credible`, `violence.terror_extremism`, lừa đảo có tổ chức, lách ban, bot spam.
- **Vi phạm pháp luật (X-12, HM-MODR-520):** strike có `legal_violation = true` khi reason code thuộc `modr.legal_violation.reason_codes` hoặc Compliance Officer đánh dấu (có lý do, audit). Đếm theo cửa sổ trượt 30 ngày tính theo `confirmed_at`. Tới ngưỡng → LV-1. Hành động nặng hơn đang hiệu lực (suspend dài hơn, ban) thì không tạo thêm. Người đã bị LV-1 từ `modr.legal_lock.permanent_after_locks = 3` lần, hoặc vi phạm được Compliance Officer xác nhận xâm phạm an ninh quốc gia → `ban`, duyệt hai người (Compliance Officer và Safety Lead), thực hiện trong `modr.legal_request.account_lock_hours = 24` giờ. [XNBN, X-12] Luật sư chọn khung NĐ 147 Đ35 k7 hay NĐ 333 Đ16 k4; giá trị mặc định nằm trong khung của cả hai.
- **Thu hồi hành động** (kháng nghị chấp nhận, staff sửa sai) xóa strike liên quan (`revoked_at`).

### 18.3.8. Hành động kiểm duyệt (HM-MODR-203, 513)

| `action_type` | Đối tượng | Hiệu lực | Thời hạn | Notice + kháng nghị | Quyền tối thiểu |
| --- | --- | --- | --- | --- | --- |
| `hide_content` | post, comment, message | Ẩn với mọi người trừ tác giả (banner "Đang được xem xét") và staff | Tới khi case đóng | Không | `modr.action.create` |
| `remove_content` | post, comment, message, profile field | Gỡ vĩnh viễn; bằng chứng giữ theo 18.7 | Vĩnh viễn | Có | `modr.action.create` |
| `reject_content` | Item premod | Nội dung `rejected` | Vĩnh viễn | Có | `modr.premod.decide` |
| `warn` | user | Notice + strike | — | Có | `modr.action.create` |
| `restrict` | user | `scope.scopes[]` (HM-MODR-505) | `modr.restrict.durations_hours` | Có | `modr.action.create` |
| `suspend` | user | Theo 18.3.3 | `modr.suspend.durations_days`, LV-1 30 ngày | Có | `modr.action.create` |
| `ban` | user | Suspend vĩnh viễn, nội dung công khai `hidden`, ghi HMAC chống lách ban | Vĩnh viễn | Có | Tạo: `modr.action.create`; kích hoạt: `modr.action.approve` (người thứ hai), trừ rule CSAM-1 và không khoan nhượng |
| `room_mute` | user + `scope.conversation_id` | Không gửi trong một Match Room | `room.moderator_mute.durations = 10, 30, 60, until_readonly` phút | Không (tin hệ thống riêng cho người bị mute, 13_CHAT) | `room.moderate` hoặc `modr.action.create` |
| `close_comments` | post | `comments_locked = true` | Tới khi mở | Không | `modr.action.create` |
| `lock_group` | conversation | Nhóm `locked` (13_CHAT 13.4.4) | Có hạn hoặc vĩnh viễn | Có (owner nhóm) | `modr.action.create` |
| `age_review_lock` | user + `scope.suspected_age_band` ∈ {`under_13`, `13_15`, `16_17`} (nhỏ hơn nhóm đang khai) | 22.9 HM-MINR-602 (HM-AUTH-506): chỉ đọc, ẩn khỏi tìm kiếm, đọc theo ma trận 22.5 của nhóm nghi ngờ | `auth.age_review.deadline_days = 14` | Có | `modr.action.create` |
| `set_audience_restriction` | post, comment, message (Match Room) + `scope.audience_restriction` ∈ {`all`, `adults_only`} | Đặt nhãn 22.7, thắng nhãn từ khóa KW-2 | Tới khi thu hồi | Không | `modr.action.create` |
| `revoke_sessions` | user | Thu hồi mọi phiên (biện pháp bảo mật, không phạt) | — | Không (thông báo `security.sessions_revoked`) | `modr.action.create` |
| `pred_leaderboard_exclusion` | user + `scope.season_id` | Loại khỏi leaderboard mùa (15_PRED HM-PRED-727) | Tới hết mùa | Có | `pred.integrity.review` qua 15_PRED |

- Mỗi hành động trong một transaction: dòng `moderation_actions`; tính lại trạng thái đối tượng (12_COMM, 13_CHAT, `users.status` theo HM-AUTH-201); `moderation_notices` nếu có; strike; audit `modr.action_created`; outbox `moderation.action_applied`, và tùy loại `content.status_changed`, `message.removed`, `user.status_changed`. `suspend`, `ban` thu hồi phiên và đóng WebSocket `4403` (03); thu hồi có hiệu lực ≤ 60 giây (DEC-045).
- Bắt buộc `reason_code` (theo 18.3.1) cho mọi hành động; thiếu → 422 `MODR_REASON_REQUIRED`.
- Hành động trên đối tượng đã `deleted` bởi tác giả vẫn được ghi (cho strike) nhưng không đổi trạng thái nội dung.
- **`age_review_lock` (22.9):** chỉ dùng khi moderator kết luận người dùng có vẻ thuộc nhóm tuổi nhỏ hơn nhóm đang khai; không xóa tài khoản vì tuổi. Gỡ khóa khi Safety Lead kết luận ở 19_ADM (`POST /admin/users/{id}/age-review/resolve`, kết quả `confirmed` hoặc `dob_corrected`, 19_ADM R9): action chuyển `revoked` trong cùng transaction, không strike; nếu ngày sinh đã sửa cho kết quả dưới 16 tuổi mà chưa có phụ huynh liên kết thì tài khoản chuyển sang khóa chờ phụ huynh tới khi hoàn tất luồng 22.3 (10_AUTH, 19_ADM, 22). Hết `auth.age_review.deadline_days = 14` ngày mà chưa xác nhận: action `expired` và 10_AUTH chuyển `users.status = suspended` lý do `age_unverified` (HM-MINR-602); đây không phải hành động kiểm duyệt, không strike.
- Hành động trên tài khoản đang liên kết phụ huynh (`user_guardians.unlinked_at IS NULL`) loại `restrict`, `suspend`, `ban`, `age_review_lock`: outbox `moderation.action_applied` mang `guardian_linked = true` để 22 gửi SMS `guardian.child_restricted` (HM-MINR-106, 17_NOTI HM-NOTI-212), không kèm lý do chi tiết. `restrict` của rule CG-1 không áp cho tài khoản dưới 18 tuổi nên không gửi SMS loại này.

### 18.3.9. Kháng nghị (HM-MODR-204, 514)

1. Kháng nghị được với hành động có cột "Notice + kháng nghị" = Có (18.3.8). Hành động khác → 409 `MODR_APPEAL_NOT_ALLOWED`.
2. Người gửi: người bị xử lý (hoặc owner nhóm với `lock_group`), token `user` hoặc `limited.suspended`.
3. Thời hạn: trong `modr.appeal.window_days = 14` ngày kể từ `delivered_at` của notice; quá hạn → 409 `MODR_APPEAL_WINDOW_CLOSED`. Một kháng nghị cho mỗi hành động; trùng → 409 `MODR_APPEAL_EXISTS`.
4. Nội dung: giải thích bắt buộc 10–`modr.appeal.statement_max_chars = 1000` ký tự, qua bộ lọc `reject`.
5. Người xử lý khác người tạo hành động gốc (và khác người duyệt `ban`); case gốc mức S0/S1 cần moderator `senior`. Vi phạm → 403 `MODR_SAME_ACTOR`.
6. SLA: `modr.appeal.sla_hours = 72` giờ với hành động trên nội dung; `modr.appeal.account_sla_hours = 48` giờ với `restrict`, `suspend`, `ban`, `age_review_lock`, `lock_group`, `pred_leaderboard_exclusion`. Cảnh báo theo `modr.sla.alert_pct`.
7. Kết quả: `upheld` (giữ nguyên); `overturned` (thu hồi hành động, khôi phục trạng thái trước nếu không còn hành động khác, xóa strike); `modified` (thu hồi và tạo hành động nhẹ hơn có `replaces_action_id`, cùng transaction). Người dùng rút được khi còn `submitted`.
8. CSAM khớp hash vẫn kháng nghị được (hash có thể nhầm). Nội dung chỉ khôi phục khi Safety Lead và Compliance Officer cùng duyệt sau khi có ý kiến luật sư; khi khôi phục, gỡ hash khỏi danh sách nội bộ nếu hash đến từ danh sách nội bộ.
9. Kháng nghị trong lúc chờ không làm dừng hành động.
10. Quyết định phát `appeal.decided` → 17_NOTI loại 13.

### 18.3.10. Thông báo xử lý (HM-MODR-515)

- Notice tạo cho hành động có cột "Notice" = Có. Nội dung: trích đoạn ≤ `modr.notice.excerpt_max_chars = 200` ký tự (không có với `csam` và nội dung ảnh), loại hành động, lý do (reason code → chuỗi `modr.reason.<code>`), thời hạn, số strike còn hiệu lực và bước tiếp theo theo thang, nút "Khiếu nại" kèm hạn.
- Không nêu người báo cáo, ghi chú nội bộ, cách phát hiện (báo cáo, từ khóa, hash). Với `csam.*`, lý do chỉ ghi "Vi phạm nghiêm trọng Tiêu chuẩn cộng đồng".
- **Hoãn notice:** chỉ khi yêu cầu hợp lệ của cơ quan có thẩm quyền đòi giữ bí mật (`legal_requests.notice_deferred = true`): `deferred_until` đặt theo yêu cầu, audit; chưa phát `moderation.action_applied` có notice cho tới khi hết hoãn (17_NOTI quy tắc 9). Khi hoãn, đồng hồ kháng nghị bắt đầu lúc notice được giao.
- Kênh: 17_NOTI loại 12 (`safety.moderation_notice`, bắt buộc, P+T), WebSocket `moderation.notice` trên `user:{id}`, route `/moderation/{notice_id}` → MODR-02. Đọc được bằng token `limited.suspended`.

### 18.3.11. Quy trình khẩn cấp S0 (HM-MODR-516)

| Tình huống | Trong SLA S0 (60 phút) | Bằng chứng, báo ra ngoài |
| --- | --- | --- |
| CSAM (hash khớp hoặc báo cáo `csam.material` được xác nhận) | Gỡ, `ban`, thu hồi phiên, legal hold chặn xóa tài khoản (20_PRIV `blocked_legal_hold`); moderator xác nhận thì thêm hash vào danh sách nội bộ HMA (12_COMM) | Bản gốc và metadata vào kho bằng chứng mã hóa riêng tại Việt Nam; giữ `modr.csam.evidence_retention_days = 730` ngày hoặc tới khi Compliance Officer giải phóng legal hold. Cấm tải về máy, đính kèm ticket, gửi LLM hay dịch vụ ngoài dịch vụ hash. Compliance Officer báo cơ quan công an có thẩm quyền theo mẫu luật sư soạn trước khi bật upload ảnh (X-08); kênh quốc tế (NCMEC, IWF) chỉ dùng khi luật sư xác nhận |
| `csam.grooming`, `child_safety.grooming` (người lớn tiếp cận người dưới 18 tuổi, 22.9 HM-MINR-603) | Lúc báo cáo: rule CG-1 cắt liên lạc (18.3.6). Moderator nhận case: có dấu hiệu thì `suspend` ngay `modr.suspend.durations_days = 30` ngày làm khóa tạm (không theo thang strike, không cần người duyệt thứ hai), thu hồi phiên; xác nhận grooming thì `ban` (không khoan nhượng). Rà các hội thoại DM, nhóm khác của người bị báo cáo có người dưới 18 tuổi qua báo cáo của những người đó, không đọc hội thoại (DEC-047) | Snapshot vào `report_evidence` với `legal_hold = true`; legal hold chặn xóa tài khoản người bị báo cáo (20_PRIV `blocked_legal_hold`); Safety Lead và Compliance Officer quyết định báo cơ quan công an, ghi lý do. Phụ huynh của trẻ là nạn nhân nhận SMS theo 18.3.15 |
| `csam.sexualization` | `restrict` scope `message`, `group_invite` ngay; xác nhận thì `ban` | Snapshot trong phạm vi báo cáo; báo cơ quan công an nếu có dấu hiệu tội phạm |
| Đe dọa cụ thể (người, địa điểm, buổi xem trận) | Gỡ, `suspend` hoặc `ban`, thu hồi phiên | Snapshot, IP và phiên lấy từ kho pháp lý bởi Compliance Officer; Safety Lead quyết định báo công an, ghi lý do |
| Tự hại tức thời | `hide_content` với người khác; tác giả nhận thông điệp kèm `safety.support_resources`; không strike | Liên hệ dịch vụ khẩn cấp chỉ khi nguy cơ tức thời và nhận diện được người, Safety Lead quyết định và ghi lý do |
| Tấn công phối hợp vào bài hoặc phòng | `close_comments`, slow mode khẩn (13_CHAT), `room_mute` hàng loạt, đóng phòng | Danh sách tài khoản trong case |

**Kho bằng chứng:**
- Bucket riêng `evidence` tại Việt Nam, mã hóa, Object Lock theo hạn giữ; không có URL công khai.
- Xem bằng chứng S0 cần hai người: người yêu cầu (`modr.evidence.access`) và người duyệt khác người (`modr.evidence.approve`: Safety Lead hoặc Compliance Officer). Quyền xem hết hạn sau `modr.evidence.access_grant_minutes = 60` phút.
- Admin web chỉ hiển thị bản làm mờ; bật từng ảnh, stream qua server, không cho tải. Mọi lần xem ghi audit `modr.sensitive_content_viewed`; xuất cho cơ quan có thẩm quyền ghi `modr.evidence_exported` và cần hai người.
- Moderator xem nội dung nặng được luân phiên, tối đa `modr.welfare.sensitive_review_max_minutes_per_shift = 120` phút mỗi ca; ADM-02 hiển thị thời lượng đã xem.

**Tài nguyên hỗ trợ:** `safety.support_resources` là danh sách {tên, kênh liên hệ, giờ hoạt động, mô tả, `audience` ∈ {`all`, `minor`}} do Safety Lead xác minh và nhập trước closed beta. Danh sách phải có ít nhất một mục `audience = minor` dành cho trẻ em (ví dụ tổng đài bảo vệ trẻ em quốc gia, Safety Lead xác minh số và giờ trước khi nhập). Danh sách rỗng hoặc thiếu mục `minor` thì không mở closed beta. Chế độ AI cho trẻ em dùng cùng danh sách (22.8 HM-MINR-502). AI không tự điền số (16_AI R10).

### 18.3.12. Yêu cầu của cơ quan có thẩm quyền (HM-MODR-521, HM-LEGAL-004)

| Loại (`request_type`) | Thời hạn thường | Khẩn | Căn cứ |
| --- | --- | --- | --- |
| `takedown` — gỡ, chặn nội dung | `modr.legal_request.takedown_hours = 24` | `modr.legal_request.takedown_urgent_hours = 6` | NĐ 147 Đ24 k4, Đ35 k6; Luật ANM 2025 Đ25 k2; NĐ 333 Đ16 k4b |
| `user_info` — cung cấp thông tin người dùng | `modr.legal_request.user_info_hours = 24` | `modr.legal_request.user_info_urgent_hours = 3` | Luật ANM 2025 Đ25 k2; NĐ 333 Đ16 k3 |
| `account_lock` — khóa tài khoản, nhóm | `modr.legal_request.account_lock_hours = 24` | Như thường | NĐ 147 Đ35 k7 |

- Kênh nhận: điện thoại, văn bản, điện tử. `received_at` là lúc nhận đầu tiên qua bất kỳ kênh nào; `deadline_at = received_at + thời hạn` (khẩn khi văn bản ghi khẩn cấp).
- **Vai trò Compliance Officer** (người kiêm nhiệm khi beta, DEC-021): nhận, xác minh thẩm quyền, thực hiện, lưu hồ sơ. Trực on-call 24/7 cùng S0/S1.
- **Thực hiện:**
  - `takedown`: action `remove_content` (hoặc `hide_content` khi yêu cầu là ngăn chặn tạm) với `reason_code = illegal_vn.authority_request`, `legal_request_id`; tính là vi phạm pháp luật của tác giả (LV-1).
  - `user_info`: Compliance Officer lập gói dữ liệu từ kho pháp lý (20_PRIV) và bảng sản phẩm theo đúng phạm vi văn bản; người thứ hai (`legal.request.approve`) duyệt trước khi giao; ghi `legal_disclosures` (phạm vi, hash gói, người nhận, kênh, thời điểm). Không giao nội dung DM ngoài phạm vi yêu cầu hợp lệ.
  - `account_lock`: action `suspend` hoặc `ban` theo yêu cầu, `legal_request_id`.
- Notice cho người dùng bị xử lý theo 18.3.10 (có thể hoãn).
- Cảnh báo ở `modr.sla.alert_pct = 75`% thời hạn; quá hạn page on-call và Compliance Officer. Hồ sơ yêu cầu và quyết định giữ `data.retention.legal_hold_days = 730` ngày.
- **Khiếu nại của người dùng về nội dung vi phạm pháp luật:** báo cáo `illegal_vn` trong app hoặc form khiếu nại ở LEGAL-02 (20_PRIV) tạo case S2, hạn tối đa 48 giờ.
- **Nội dung tự phát hiện vi phạm Điều 8 Luật An ninh mạng:** xử lý trong 24 giờ kể từ khi phát hiện (mức S2 trở lên).

### 18.3.13. Độ phủ nhân sự và Match Room (HM-MODR-522, DEC-021)

| Hạng mục | Quy định |
| --- | --- |
| Ca trực | `modr.coverage.day_shift = 08:00–24:00` hằng ngày, giờ Việt Nam |
| Trận có Match Room | Trực trọn khung 60 phút trước tới 60 phút sau trận; tối thiểu `room.min_moderators_on_duty = 1` người được phân công (13_CHAT HM-ROOM-203); không có người trực thì phòng không mở |
| On-call 24/7 | S0, S1, yêu cầu pháp lý. Phản hồi S0 trong 60 phút |
| Nhân sự tối thiểu khi closed beta | 1 Safety Lead, 2 moderator bán thời gian, 1 Compliance Officer kiêm nhiệm |
| Người phụ trách nội dung | Quốc tịch Việt Nam (NĐ 147 Đ27 k1). Moderator dùng tiếng Việt, làm theo giờ Việt Nam |
| Ngoài ca ngày | Case S2/S3 vẫn chạy đồng hồ; SLA S2 24 giờ đã tính khoảng nghỉ đêm |

### 18.3.14. Chính sách nội dung đặc thù bóng đá (HM-MODR-517)

Đưa vào Tiêu chuẩn cộng đồng (20_PRIV LEGAL-01); luật sư rà câu chữ trước closed beta.

| Chủ đề | Được phép | Vi phạm (reason code) |
| --- | --- | --- |
| Cầu thủ, HLV, trọng tài | Phê bình chuyên môn, kể cả gay gắt | Lăng mạ theo chủng tộc, màu da, quốc tịch, tôn giáo, giới, khuyết tật; emoji miệt thị; đe dọa; kêu gọi quấy rối tài khoản thật của họ, gia đình (`hate.*`, `harassment.player_official`, `violence.*`) |
| Fan đối thủ | Trêu chọc, chế ảnh không miệt thị | Phi nhân hóa; miệt thị vùng miền, quốc gia; chế giễu thảm kịch; brigading (`hate.region`, `hate.tragedy`, `harassment.brigading`) |
| Tin chuyển nhượng | Tin đồn có nguồn hoặc ghi rõ "tin đồn" | Trích dẫn, ảnh chụp, thông báo "chính thức" bịa gắn nhà báo hoặc câu lạc bộ (`misinformation.*`) |
| Mạo danh | Parody ghi rõ "fan" hoặc "parody" ở nickname và bio | Giả cầu thủ, câu lạc bộ, nhà báo, nhân sự Hang MU (`impersonation.*`); nickname khớp `prof.nickname.reserved` bị chặn ở 11_PROF |
| Cá cược, xem lậu | Bàn chuyện tỷ số, phong độ | Quảng cáo nhà cái, bán "soi kèo", link xem lậu (`scam.betting`, `copyright.piracy_link`); domain vào danh sách `reject` |
| Trẻ em trong cộng đồng | Trẻ thảo luận bóng đá, dự đoán, bình luận như mọi fan; người lớn trả lời công khai, lịch sự | Người lớn xin số điện thoại, địa chỉ, ảnh, hẹn gặp, rủ trẻ sang app khác, tặng quà để làm quen, gửi nội dung người lớn cho trẻ; bắt nạt trẻ (`child_safety.*`, `csam.*`) |
| Nội dung chỉ hợp người lớn | Được đăng nếu không vi phạm mục khác; mang nhãn "Nội dung không phù hợp với trẻ em" (22.7) | Cố ý lách nhãn để đưa nội dung người lớn tới trẻ (`child_safety.adult_content_to_minor`) |

### 18.3.15. An toàn trẻ em trong kiểm duyệt (HM-MODR-527…532)

Chương 22 sở hữu nhóm tuổi, ma trận hạn chế và nghĩa vụ với phụ huynh. Mục này chỉ quy định phần kiểm duyệt mà 22.16 giao cho chương này.

**Cờ `minor_involved` (HM-MODR-527).** Server đặt `moderation_cases.minor_involved = true` khi tạo case hoặc khi gắn thêm báo cáo, nếu có một trong các điều kiện sau (tính theo `age_band` tại thời điểm đó):
1. `target_user_id` (tác giả nội dung hoặc chủ hồ sơ bị báo cáo) dưới 18 tuổi;
2. một người báo cáo của case dưới 18 tuổi, hoặc báo cáo do phụ huynh gửi (18.3.2 mục 14);
3. reason code thuộc `csam.*` hoặc `child_safety.*`;
4. đối tượng là tin DM hoặc nhóm trong hội thoại có thành viên dưới 18 tuổi; bình luận trên bài của người dưới 18 tuổi; nội dung mention người dưới 18 tuổi;
5. moderator đánh dấu, có lý do và audit `modr.case_minor_flagged`.

Khi cờ bật: `severity = max(severity, modr.minor.min_case_severity)` và `sla_due_at` tính lại từ thời điểm tạo case. Cờ chỉ tắt khi moderator `senior` ghi lý do (nhập sai tuổi người liên quan); không tự tắt khi người liên quan tròn 18 tuổi. Không áp cho case `premod` (18.3.4). ADM-03, ADM-04 hiện nhãn "Dưới 18 tuổi" cho từng bên liên quan (19_ADM D8); không hiện tuổi, ngày sinh hay thông tin phụ huynh. Riêng case `suspected_age_misrepresentation`, ADM-04 hiện nhóm tuổi đang khai của người bị báo cáo để moderator so với nội dung và hành vi.

**Trẻ là nạn nhân và SMS phụ huynh (HM-MODR-531, 22.3 HM-MINR-106).**
- Khi case bật `minor_involved`, hệ thống tạo ứng viên trong `case_minor_victims` (`status = candidate`): người báo cáo dưới 18 tuổi; con của phụ huynh báo cáo; thành viên dưới 18 tuổi của hội thoại có tin bị báo cáo (trừ tác giả tin); chủ bài dưới 18 tuổi khi đối tượng là bình luận trên bài đó; người dưới 18 tuổi bị mention. Người là `target_user_id` không thành ứng viên.
- Moderator đặt `confirmed` hoặc `not_victim` cho từng ứng viên, thêm được người dưới 18 tuổi khác (audit `modr.minor_victim_decided`). Case S0/S1 còn ứng viên `candidate` thì không `resolve` được: 409 `MODR_MINOR_VICTIM_DECISION_REQUIRED`. Với case S0, moderator quyết trong SLA S0 cùng hành động đầu tiên.
- `confirmed` trên case S0/S1 → outbox `modr.minor_victim_confirmed {case_id, child_user_id}`, một lần cho mỗi (case, trẻ). 22 gửi SMS `guardian.child_safety_case` (17_NOTI HM-NOTI-212) tới phụ huynh đang liên kết (`user_guardians.unlinked_at IS NULL`); trẻ không có phụ huynh liên kết thì không gửi. SMS không chứa nội dung, lý do, nickname hay hành động với người kia.
- Case gắn yêu cầu pháp lý có `notice_deferred = true`: hoãn phát sự kiện tới `deferred_until` (18.3.10).

**Grooming (HM-MODR-530, 22.9 HM-MINR-603).** Người bị báo cáo có `age_band = 18_plus`:
1. Báo cáo `child_safety.grooming` hoặc `csam.grooming` tới: case S0, page ngay; rule CG-1 cắt liên lạc với người dưới 18 tuổi nếu thỏa điều kiện (18.3.6).
2. Moderator nhận case trong SLA S0, xem snapshot. Có dấu hiệu: `suspend` ngay 30 ngày làm khóa tạm, thu hồi phiên, quyết định nạn nhân. Người duyệt thứ hai không cần cho bước này.
3. Xác nhận grooming: `ban` theo không khoan nhượng (18.3.7), bằng chứng giữ legal hold (18.3.11), Safety Lead và Compliance Officer quyết định báo cơ quan công an.
4. Kết luận không vi phạm: `resolve` `no_violation`; `restrict` của CG-1 và khóa tạm chuyển `revoked` trong cùng transaction, hội thoại mở lại. Notice của CG-1 không nêu người báo cáo.
5. Báo cáo grooming sai cố ý lặp lại là `spam` của người báo cáo (18.10).

Người bị báo cáo dưới 18 tuổi: không có CG-1; moderator xử lý theo lý do (`child_safety.*` S1 hoặc S0 theo sub-code) và theo thang strike.

**Nghi khai sai tuổi (22.9).**
- `suspected_age_misrepresentation.younger`: moderator xem hồ sơ, nội dung, hành vi; không đòi ảnh giấy tờ (HM-MINR-004). Kết luận người dùng có vẻ thuộc nhóm nhỏ hơn → `age_review_lock` với `scope.suspected_age_band` (18.3.8). Không đủ căn cứ → `resolve` `no_violation`.
- `suspected_age_misrepresentation.older` (tài khoản khai dưới 18 tuổi có vẻ là người lớn): moderator tìm dấu hiệu tiếp cận trẻ em; có thì đổi sang `child_safety.grooming` và làm theo quy trình grooming với người bị báo cáo được coi là người lớn; không có thì `resolve` `no_violation`.

**Nhãn `adults_only` và kiểm duyệt trước nhóm `13_15`:** theo 18.3.4 (HM-MODR-528, 529).

## 18.4. Trạng thái

Quy ước P-D1 D.0: client gửi lệnh; chuyển tiếp không có trong bảng → 409 `STATE_TRANSITION_INVALID`, audit `denied`; chuyển tiếp theo thời gian do job idempotent, quyền tính theo thời điểm request.

| Thực thể | Trạng thái và chuyển tiếp | Trigger, actor | Tác dụng phụ |
| --- | --- | --- | --- |
| Case (`moderation_cases.status`) | `new` → `in_review` (nhận) → `escalated` (chuyển senior, Compliance) → `in_review`; `in_review`/`escalated` → `resolved`; `in_review` → `new` (trả hàng, hết khóa); `new` → `resolved` (tự đóng khi đối tượng đã bị xóa: `target_gone`; trùng: `duplicate`) | Moderator; job | Audit `modr.case_assigned`, `modr.case_escalated`, `modr.case_resolved`; `resolved` đóng mọi báo cáo của case, phát `report.resolved` (18.3.2 mục 13). `outcome` ∈ {`action_taken`, `no_violation`, `duplicate`, `target_gone`}. Nhãn AC-MODR-01: `new` = "Mới"; `in_review`, `escalated` = "Đang xử lý"; `resolved` = "Đã xử lý" |
| Báo cáo (`reports.status`) | `open` → `closed` | Theo case | `outcome` sao từ case |
| Hành động (`moderation_actions.status`) | `pending_approval` → `active` (người duyệt thứ hai) \| `rejected`; `active` → `expired` (job, `expires_at`) \| `revoked` (staff có lý do; kháng nghị `overturned`/`modified`) | Moderator, job, rule | 18.3.8; `expired`/`revoked` phát `moderation.action_ended`, tính lại đối tượng, audit `modr.action_expired`/`modr.action_revoked`. Chỉ `ban` có `pending_approval` |
| Kháng nghị (`appeals.status`) | `submitted` → `in_review` → `upheld` \| `overturned` \| `modified`; `submitted` → `withdrawn` | Người dùng; staff | 18.3.9; audit `modr.appeal_submitted`, `modr.appeal_decided`; outbox `appeal.submitted`, `appeal.decided` |
| Notice | `pending` → `delivered`; `deferred` → `delivered` (hết hoãn) | Hệ thống; Compliance | `delivered_at` mở đồng hồ kháng nghị |
| Chặn (`user_blocks`) | `active` (`removed_at IS NULL`) → `removed` | Người chặn | 18.3.3 |
| Version danh sách từ khóa | `draft` → `pending_approval` → `active` → `retired`; `pending_approval` → `draft` (bị trả) | Người đề xuất; người duyệt khác người | Kích hoạt version mới chuyển version cũ sang `retired`; outbox `keyword_list.activated` |
| Yêu cầu pháp lý (`legal_requests.status`) | `received` → `verified` → `executing` → `completed`; `received`/`verified` → `rejected` (không đủ thẩm quyền hoặc không hợp lệ, có lý do) | Compliance Officer | Cờ `overdue` khi `now() > deadline_at` và chưa `completed`/`rejected`; audit mọi chuyển tiếp |
| Quyền xem bằng chứng (`evidence_access_grants`) | `requested` → `approved` → `expired`; `requested` → `denied` | Người yêu cầu; người duyệt khác người | Audit |
| Nạn nhân là trẻ em (`case_minor_victims.status`) | `candidate` → `confirmed` \| `not_victim`; moderator thêm thẳng `confirmed` | Hệ thống tạo `candidate`; moderator quyết | `confirmed` trên case S0/S1 phát `modr.minor_victim_confirmed` (18.3.15); audit `modr.minor_victim_decided` |

## 18.5. Màn hình

Màn admin (ADM-02 dashboard backlog theo mức và tuổi case cũ nhất; ADM-03 hàng đợi; ADM-04 chi tiết case; ADM-05 kháng nghị; ADM-06 chi tiết người dùng, lịch sử vi phạm; ADM-07 chi tiết nội dung; ADM-08 danh sách từ khóa; ADM-15 yêu cầu pháp lý; ADM-16 kiểm duyệt trước; ADM-17 Match Room trực tiếp) đặc tả ở 19_ADM theo hành vi và API của chương này. Màn người dùng:

| ID | Mục đích, lối vào | Thành phần chính | Trạng thái đặc thù | API |
| --- | --- | --- | --- | --- |
| MODR-01 Báo cáo (sheet) | Menu bài, bình luận, hồ sơ (PROF-02), tin nhắn (nhấn giữ), nhóm (CHAT-04), lời mời (CHAT-07), tin phòng, PRIV-02 | B1 chọn nhóm lý do (16 nhóm, 18.3.1); B2 chi tiết tùy chọn và ghi chú ≤ 500 ký tự; B3 (DM, nhóm) chọn thêm ≤ 20 tin, checkbox không tick sẵn "Tôi đồng ý gửi {n} tin nhắn đã chọn cho đội kiểm duyệt Hang MU"; xác nhận; sau gửi: `modr.report.submitted` + nút "Chặn {nickname}". Chọn `self_harm` hoặc `child_safety` → sheet tài nguyên hỗ trợ. Người dùng dưới 18 tuổi: `child_safety` đứng đầu danh sách với nhãn "Có người làm mình thấy không an toàn"; sau gửi hiện câu "Hãy kể với cha mẹ hoặc một người lớn bạn tin cậy" và tài nguyên `audience = minor` | Trùng: "Bạn đã báo cáo nội dung này"; offline: nút gửi disabled "Cần kết nối mạng để gửi báo cáo"; không optimistic UI | `POST /reports` |
| MODR-02 Thông báo xử lý | NOTI-01, push, route `/moderation/{notice_id}`, banner nội dung, MODR-04 | Trích đoạn, hành động, lý do, thời hạn, strike và bước tiếp theo, nút "Khiếu nại" kèm hạn, trạng thái kháng nghị nếu có | Notice của người khác → NAV-06; quá hạn kháng nghị: nút disabled kèm ngày hết hạn | `GET /me/moderation-notices/{id}` |
| MODR-03 Kháng nghị | MODR-02, MODR-04 | Ô giải thích bắt buộc 10–1000 ký tự; trạng thái: Đã gửi, Đang xem xét, Giữ nguyên, Đã khôi phục, Đã giảm mức | Đã có kháng nghị → hiện trạng thái thay vì form; hết hạn | `POST /appeals`, `GET /appeals/{id}` |
| MODR-04 Tài khoản bị hạn chế | Response 403 `ACCOUNT_RESTRICTED`, đăng nhập với `limited.suspended`, `account.status_changed` | Restricted: banner trên màn ghi, nút ghi thuộc scope disabled kèm lý do và hạn. Suspended/ban: màn toàn app với lý do, hạn (hoặc "vĩnh viễn"), nút Khiếu nại, Xuất dữ liệu, Xóa tài khoản, Đăng xuất, Trợ giúp (LEGAL-02). Age review (22.9): "Tài khoản đang được xem xét về độ tuổi", hạn, kênh hỗ trợ để xác nhận lại ngày sinh; nếu `suspected_age_band` dưới 16 tuổi thì thêm "Cần cha, mẹ hoặc người giám hộ xác nhận cùng bạn" và lối vào luồng 22.3; không có nút xóa tài khoản vì tuổi | — | `GET /me/moderation-status` |
| MODR-05 Chặn (sheet) | Menu PROF-02, COMM-03, CHAT-02, sau MODR-01 | Liệt kê hiệu ứng: không thấy nội dung của nhau, không nhắn tin, gỡ theo dõi hai chiều, người kia không được báo, bỏ chặn rồi phải chờ 48 giờ mới chặn lại được; "Chặn" / "Hủy" | Đạt trần 2.000: thông báo; cooldown: "Bạn có thể chặn lại người này sau {time}" | `POST /users/{id}/block` |

Danh sách đã chặn và bỏ chặn ở PRIV-02 (20_PRIV) dùng `GET /me/blocks`, `POST /users/{id}/unblock`; sheet bỏ chặn nêu cooldown 48 giờ.

## 18.6. API và realtime

Quy ước 03 (prefix `/api/v1`, envelope lỗi, cursor, Idempotency-Key, rate limit). Admin: audience `admin`, MFA, mọi lệnh ghi có Idempotency-Key, `reason_code` hoặc lý do bắt buộc, audit (P-F F.7). Ánh xạ permission → vai trò ở 19_ADM (yêu cầu ở 18.12).

**Người dùng**

| Method, path | Quyền | Request chính | Response chính | Lỗi | Idem | RL |
| --- | --- | --- | --- | --- | --- | --- |
| POST /reports | `user` (`active`, `restricted`) | `{target_type, target_id, reason_code, sub_reason?, note?, attached_message_ids?[], attachment_consent?}` | 201 `{report_id, case_status_label}`; 200 khi trùng `{report_id, duplicate: true}` | 404; 422 `VALIDATION_FAILED`, `MODR_REPORT_SELF`, `MODR_ATTACHMENT_CONSENT_REQUIRED`, `MODR_REPORT_ATTACHMENT_INVALID`, `CONTENT_BLOCKED` (ghi chú); 429 | IK | `rep` |
| POST /users/{id}/block | `user` | — | 200 `{blocked: true, since}` | 404; 409 `MODR_BLOCK_LIMIT`, `MODR_REBLOCK_COOLDOWN` (`details.retry_at`); 422 `MODR_BLOCK_SELF` | Tự nhiên | `soc` |
| POST /users/{id}/unblock | `user` | — | 200 `{blocked: false, reblock_allowed_at}` | 404 | Tự nhiên | `soc` |
| GET /me/blocks | `user` | cursor | `{data: [{user_id, nickname, avatar, since}]}` | — | — | `read` |
| GET /me/moderation-status | `user`, `limited.suspended` | — | `{status, age_review_lock, suspected_age_band?, actions: [{action_id, type, scopes, until, notice_id}]}` | — | — | `read` |
| GET /me/moderation-notices; GET /me/moderation-notices/{id} | `user`, `limited.suspended` | cursor | Notice 18.3.10, `appeal: {appeal_id, status} \| null`, `appealable_until` | 404 (không phải của mình) | — | `read` |
| POST /appeals | `user`, `limited.suspended` | `{action_id, statement}` | 201 `{appeal_id, status: submitted}` | 403 `FORBIDDEN` (không phải người bị xử lý); 409 `MODR_APPEAL_EXISTS`, `MODR_APPEAL_WINDOW_CLOSED`, `MODR_APPEAL_NOT_ALLOWED`; 422 | IK | `rep` |
| GET /appeals/{id}; POST /appeals/{id}/withdraw | `user`, `limited.suspended` (chủ) | — | Trạng thái | 404; 409 `STATE_TRANSITION_INVALID` | Tự nhiên | `read`; `rep` |
| GET /safety/support-resources | `user` | — | `safety.support_resources`; người dưới 18 tuổi nhận mục `audience = minor` trước | — | — | `read` |

Phụ huynh báo cáo qua `POST /guardian/children/{child_id}/reports` của 22 (scope `guardian`, IK, lớp `rep`), request và lỗi như `POST /reports` trừ `attached_message_ids`, `attachment_consent`; hành vi ở 18.3.2 mục 14.

**Admin**

| Method, path | Permission | Ghi chú |
| --- | --- | --- |
| GET /admin/cases?queue=&severity=&reason=&target_type=&status=&age= ; GET /admin/cases/{id} | `modr.case.read` | Sắp theo 18.3.5; `reporter_id` che |
| POST /admin/cases/{id}/assign, /release, /escalate, /resolve | `modr.case.update` | `resolve {outcome, note}`; 409 `MODR_CASE_LOCKED`, `MODR_MINOR_VICTIM_DECISION_REQUIRED` |
| POST /admin/cases/{id}/minor-flag | `modr.case.update` (bật); `modr.action.approve` (tắt) | `{minor_involved, reason}`; tính lại mức và `sla_due_at` (18.3.15) |
| GET /admin/cases/{id}/minor-victims; POST /admin/cases/{id}/minor-victims | `modr.case.update` | `{user_id, status: confirmed\|not_victim, note}`; người không dưới 18 tuổi → 422 `VALIDATION_FAILED` |
| GET /admin/cases/{id}/evidence | `modr.content.read` | Snapshot (gồm tin DM đính kèm); audit `modr.sensitive_content_viewed` khi có tin nhắn |
| POST /admin/cases/{id}/reveal-reporter | `modr.reporter.reveal` | `{reason}` bắt buộc; audit |
| POST /admin/moderation-actions; POST /admin/moderation-actions/{id}/approve, /revoke | `modr.action.create`; `modr.action.approve`; `modr.action.revoke` | `{action_type, target_type, target_id, case_id?, reason_code, note, duration?, scope?, override_note?}`; người duyệt ≠ người tạo (403 `MODR_SAME_ACTOR`); response gồm `suggested_action` theo thang |
| GET /admin/users/{id}/moderation | `modr.case.read` | Strike còn hiệu lực, hành động, case, số lần LV-1 |
| POST /admin/strikes/{id}/legal-flag | `legal.request.manage` | Đánh dấu hoặc bỏ `legal_violation`, có lý do |
| GET /admin/premod-queue; POST /admin/premod/{case_id}/decide | `modr.premod.decide` | `{decision: approve\|reject, reason_code?}` |
| GET /admin/appeals; POST /admin/appeals/{id}/assign, /decide | `modr.appeal.decide` | `decide {result: upheld\|overturned\|modified, replacement_action?, note}` |
| GET, POST /admin/keyword-lists; POST /admin/keyword-lists/{id}/entries; POST /admin/keyword-lists/{id}/test, /submit, /approve, /activate | `modr.keyword.propose`; `modr.keyword.approve` | Người duyệt, kích hoạt ≠ người đề xuất |
| POST /admin/evidence/{id}/access-requests; POST /admin/evidence/access-requests/{id}/approve, /deny; GET /admin/evidence/{id}/view | `modr.evidence.access`; `modr.evidence.approve` | Stream bản làm mờ hoặc ảnh đã bật; không có endpoint tải |
| GET, POST /admin/legal-requests; POST /admin/legal-requests/{id}/verify, /execute, /complete, /reject | `legal.request.manage` | `execute` tạo action hoặc disclosure gắn `legal_request_id` |
| POST /admin/legal-requests/{id}/disclosures; POST /admin/legal-disclosures/{id}/approve | `legal.request.manage`; `legal.request.approve` | Người duyệt ≠ người lập |

Không có endpoint admin nào đọc hội thoại DM hoặc nhóm ngoài snapshot (HM-MODR-518).

**WebSocket** (kênh `user:{id}`, sự kiện chung của 03): `moderation.notice {notice_id, action_type}`; `account.status_changed {status, until}`. Thu hồi phiên đóng `4403`. Thay đổi chặn và gỡ tin dùng frame của 13_CHAT (`subscription.revoked`, `message.deleted`).

**Mã lỗi riêng** (03 sinh registry): `MODR_REPORT_SELF` 422, `MODR_ATTACHMENT_CONSENT_REQUIRED` 422, `MODR_REPORT_ATTACHMENT_INVALID` 422, `MODR_BLOCK_SELF` 422, `MODR_BLOCK_LIMIT` 409, `MODR_REBLOCK_COOLDOWN` 409, `MODR_APPEAL_EXISTS` 409, `MODR_APPEAL_WINDOW_CLOSED` 409, `MODR_APPEAL_NOT_ALLOWED` 409, `MODR_CASE_LOCKED` 409, `MODR_SAME_ACTOR` 403, `MODR_REASON_REQUIRED` 422, `MODR_MINOR_VICTIM_DECISION_REQUIRED` 409 (mới). Lỗi do nhóm tuổi (`MINR_*`) thuộc 22.

## 18.7. Dữ liệu

Quy ước 03 §3.6 và P-G G.1. Bản ghi bằng chứng tham chiếu đa hình, không FK tới nội dung (HM-DATA-209). DDL đầy đủ của `moderation_actions`, `appeals`: P-G §G.3, cộng các thay đổi dưới đây.

| Bảng | Cột và ràng buộc mà luật nghiệp vụ dựa vào | Retention |
| --- | --- | --- |
| `user_blocks` | `id`, `blocker_id`, `blocked_id`, `created_at`, `removed_at`; CHECK `blocker_id <> blocked_id`; unique partial (`blocker_id`, `blocked_id`) WHERE `removed_at IS NULL`; index (`blocked_id`) WHERE `removed_at IS NULL` | Dòng `removed` xóa sau 30 ngày; xóa khi tài khoản bị xóa |
| `moderation_cases` | `id`, `case_type` (`report`, `premod`, `automated`, `legal`), `target_type`, `target_id`, `target_user_id`, `queue`, `severity` CHECK ('S0'…'S3'), `reason_code`, `reporter_count`, `room_live`, `minor_involved` bool NOT NULL DEFAULT false, `status`, `outcome`, `assignee_staff_id`, `locked_until`, `sla_due_at`, `first_action_at`, `priority_boost`, `previous_case_id`, `created_at`, `resolved_at`; unique partial (`target_type`, `target_id`, `case_type`) WHERE `status <> 'resolved'`; index (`queue`, `status`, `severity`, `sla_due_at`) | Theo `modr.action_log.retention_days = 730` |
| `reports` | `id`, `case_id`, `reporter_kind` CHECK IN ('user','guardian') DEFAULT 'user', `reporter_id` (null sau khi người báo cáo bị xóa; null khi `reporter_kind = guardian`), `reporter_guardian_id` (FK `guardians`, 22), `child_user_id` (khi phụ huynh báo cáo), `target_type`, `target_id`, `reason_code`, `sub_reason`, `note`, `status`, `outcome`, `created_at`; CHECK (`reporter_kind = 'guardian'`) = (`reporter_guardian_id IS NOT NULL`); unique partial (`reporter_id`, `target_type`, `target_id`) WHERE `status = 'open'`; unique partial (`reporter_guardian_id`, `child_user_id`, `target_type`, `target_id`) WHERE `status = 'open'` | 730 ngày |
| `report_evidence` | `id`, `report_id`, `case_id`, `kind` (`content_snapshot`, `message_snapshot`), `snapshot` jsonb mã hóa cột, `media_ids[]`, `legal_hold` bool (true với case grooming, 18.3.11), `created_at` | `modr.evidence.retention_days = 180` ngày sau khi case đóng, trừ legal hold |
| `case_minor_victims` (mới) | `case_id`, `child_user_id`, `status` CHECK IN ('candidate','confirmed','not_victim'), `source` (`reporter`, `guardian_report`, `conversation_member`, `post_owner`, `mention`, `moderator`), `decided_by`, `decided_at`, `guardian_event_emitted_at`; PK (`case_id`, `child_user_id`) | Như `moderation_cases` |
| `moderation_actions` | Như P-G, thêm: `action_type` CHECK gồm 14 loại ở 18.3.8; `target_type` thêm `profile_field`; `status` thêm `pending_approval`, `rejected`; `approved_by`; `legal_request_id`; `override_note`; `notice_deferred_until` | 730 ngày; chỉ thêm, không sửa trừ cột trạng thái |
| `user_strikes` | `id`, `user_id`, `case_id`, `action_id`, `severity`, `points`, `legal_violation`, `confirmed_at`, `expires_at`, `revoked_at`; index (`user_id`, `expires_at`) WHERE `revoked_at IS NULL` | 730 ngày |
| `moderation_notices` | `id`, `user_id`, `action_id` UNIQUE, `reason_code`, `excerpt`, `status`, `deferred_until`, `delivered_at`, `appealable_until`, `viewed_at` | 730 ngày |
| `appeals` | Như P-G; thêm `assignee_staff_id`, `sla_due_at`, `replacement_action_id`; `statement` ≤ 1000 | 730 ngày |
| `keyword_list_versions`, `keyword_entries` | Version: `version`, `status`, `proposed_by`, `approved_by` CHECK `approved_by <> proposed_by`, `activated_at`, `teencode_map` jsonb; entry: `kind`, `term`, `term_normalized`, `accented` bool, `group`, `action` CHECK IN ('reject','hold','flag','mask','adults_only'), `surfaces[]`, `exceptions[]` | Giữ lịch sử |
| `keyword_test_samples` | `text`, `surface`, `expected_decision` | Giữ |
| `evidence_items` | `id`, `case_id`, `object_key` (bucket `evidence`), `sha256`, `pdq`, `legal_hold`, `retain_until`; `evidence_access_grants`: `evidence_id`, `requested_by`, `approved_by` CHECK khác `requested_by`, `status`, `expires_at` | `modr.csam.evidence_retention_days = 730` hoặc tới khi giải phóng legal hold |
| `ban_evasion_hashes` | `phone_hmac`, `installation_hmac`, `action_id`, `expires_at` | `modr.ban_evasion.hash_retention_days = 365` |
| `legal.legal_requests` | Schema `legal`. `id`, `request_type`, `urgent`, `authority`, `channel`, `reference_no`, `received_at`, `deadline_at`, `status`, `notice_deferred`, `deferred_until`, `handler_staff_id`, `document_object_key`, `completed_at` | `data.retention.legal_hold_days = 730` |
| `legal.legal_disclosures` | `legal_request_id`, `scope` jsonb, `package_sha256`, `prepared_by`, `approved_by` CHECK khác `prepared_by`, `delivered_at`, `channel` | 730 ngày |

Cột `audience_restriction` của `posts`, `comments`, `messages` thuộc 12_COMM, 13_CHAT (22.13); chương này chỉ cung cấp giá trị qua hook và action `set_audience_restriction`. Admin không đọc ngày sinh hay thông tin phụ huynh qua API của chương này; `age_band` của người liên quan đọc từ `users` (10_AUTH).

Khi xóa tài khoản (20_PRIV): `reports.reporter_id` → null; hành động, strike gắn user đã pseudonymize; dữ liệu của case mở hoặc legal hold giữ tới khi đóng. Nhật ký xử lý nội dung (hành động, quyết định) là một phần bộ dữ liệu pháp lý 24 tháng (DEC-012).

Cache: `blocks:{user_id}` (tập hai chiều), TTL `cache.blocks.ttl_seconds = 600`, xóa của cả hai người sau commit; trạng thái tài khoản đọc từ phiên (10_AUTH).

## 18.8. Sự kiện miền, thông báo, analytics

| Outbox event | Khi | Consumer | Payload | dedupe_key |
| --- | --- | --- | --- | --- |
| `report.created` | Tạo báo cáo | Xếp hàng, ANL | `report_id`, `case_id` | `report:{report_id}` |
| `report.resolved` | Case `resolved` (trừ `duplicate`, `target_gone`) | NOTI loại 14 | `report_id`, `reporter_id`, `outcome` | `report:{report_id}:{outcome}` |
| `moderation.action_applied`, `moderation.action_ended` | 18.4 | RT, NOTI loại 12, SRCH, COMM, CHAT, PRED, MINR (SMS `guardian.child_restricted` khi `guardian_linked = true`) | `action_id`, `type`, `target_type`, `target_id`, `status`, `notice_id?`, `recipient_id?`, `guardian_linked`, `audience_restriction?` (với `set_audience_restriction`) | `modr.action:{action_id}:{status}` |
| `modr.minor_victim_confirmed` (mới) | Moderator xác nhận trẻ là nạn nhân trên case S0/S1 (18.3.15) | MINR (SMS `guardian.child_safety_case`, 22.3 HM-MINR-106) | `case_id`, `child_user_id`, `severity`; không có nội dung, lý do, người kia | `minor_victim:{case_id}:{child_user_id}` |
| `appeal.submitted`, `appeal.decided` | 18.4 | Hàng đợi, NOTI loại 13 | `appeal_id`, `status`, `notice_id` | `appeal:{appeal_id}:{status}` |
| `premod.overdue` | 18.3.4 | NOTI loại 15 | `post_id` | `premod.overdue:{post_id}` |
| `block.changed` | Chặn, bỏ chặn | RT, cache, NOTI, CHAT | `blocker_id`, `blocked_id`, `state` ∈ {`blocked`, `unblocked`} | `block:{blocker_id}:{blocked_id}:{state}:{at}` |
| `content.status_changed` | Hành động trên bài, bình luận (đồng phát với 12_COMM) | SRCH, feed cache, CDN, NOTI | Theo 12_COMM | Theo 12_COMM |
| `message.removed` | `remove_content` trên tin | RT | `message_id`, `conversation_id`, `seq`, `action_id` | `message.removed:{message_id}:{action_id}` |
| `user.status_changed` | Trạng thái suy ra đổi (đồng phát với 10_AUTH) | RT, SRCH, NOTI | `user_id`, `from`, `to`, `action_id` | `user.status:{user_id}:{action_id}:{to}` |
| `keyword_list.activated` | Kích hoạt version | Mọi node | `version_id` | `kwl:{version_id}` |

- Thông báo: 17_NOTI loại 12–15 (`safety.moderation_notice`, `safety.appeal_decided`, `safety.report_resolved`, `safety.premod_overdue`).
- Analytics (21_ANL, T0, server): `report_submitted`, `block_created`, `block_removed`, `appeal_submitted`, `moderation_notice_viewed` với `reason_code`, `target_type`, `action_type`; `moderation_action` tổng hợp từ `moderation_actions` (gồm `severity`, `time_to_action_minutes`, `minor_involved`). Không gửi danh tính người báo cáo, nội dung, snapshot. Sự kiện T0 này không mang `age_band` hay danh tính trẻ; quy tắc T1 cho người dưới 16 tuổi theo 22.5 và 21_ANL.
- Audit (03): `modr.case_assigned`, `modr.case_escalated`, `modr.case_resolved`, `modr.action_created`, `modr.action_approved` (mới), `modr.action_revoked`, `modr.action_expired`, `modr.appeal_submitted`, `modr.appeal_decided`, `modr.sensitive_content_viewed`, `modr.evidence_exported`, `modr.reporter_revealed` (mới), `modr.keyword_list_activated` (mới), `legal.request_changed` (mới), `legal.disclosure_delivered` (mới), `block.created`, `block.removed`, `modr.case_minor_flagged` (mới), `modr.minor_victim_decided` (mới).

## 18.9. Cấu hình

Nhóm an toàn, pháp lý: đổi cần người thứ hai duyệt (03 §3.7).

| Key | Giá trị | Đơn vị | Khoảng cho phép |
| --- | --- | --- | --- |
| `modr.premod.new_account_hours` | 72 | giờ | 24–336 |
| `modr.premod.max_pending_hours` | 24 | giờ | 1–48 |
| `modr.premod.min_active_strikes` (mới) | 1 | strike | 1–5 |
| `modr.block.reblock_cooldown_hours` | 48 | giờ | 0–168 |
| `modr.block.max_per_user` | 2000 | người | 500–10000 |
| `cache.blocks.ttl_seconds` | 600 | giây | 60–3600 |
| `modr.report.note_max_chars` (mới) | 500 | ký tự | 100–2000 |
| `modr.sla.s0_first_action_minutes` | 60 | phút | 15–60 |
| `modr.sla.s1_first_action_hours` | 4 | giờ | 1–12 |
| `modr.sla.s2_first_action_hours` | 24 | giờ | 4–24 |
| `modr.sla.s3_first_action_hours` | 72 | giờ | 24–168 |
| `modr.sla.room_live_first_action_minutes` (mới) | 10 | phút | 2–30 |
| `modr.sla.alert_pct` | 75 | % | 50–90 |
| `modr.illegal_content.user_complaint_deadline_hours` | 48 | giờ | 1–48 |
| `modr.case.lock_minutes` | 15 | phút | 5–60 |
| `modr.emergency_autohide.min_unique_reporters` | 3 | người | 2–10 |
| `modr.emergency_autohide.reporter_min_account_age_days` | 7 | ngày | 1–30 |
| `modr.emergency_autohide.window_minutes` | 30 | phút | 10–120 |
| `modr.strike.points` (mới) | `{S3: 1, S2: 2, S1: 3}` | điểm | 1–5 mỗi mức |
| `modr.strike.expiry_days` | 90 | ngày | 30–365 |
| `modr.strike.severe_expiry_days` | 365 | ngày | 90–730 |
| `modr.strike.ladder` (mới) | Bảng 18.3.7 | — | — |
| `modr.restrict.durations_hours` (mới) | 24, 72, 168 | giờ | 1–720 |
| `modr.suspend.durations_days` (mới) | 1, 7, 30 | ngày | 1–180 |
| `modr.zero_tolerance.review_hours` | 24 | giờ | 4–72 |
| `modr.legal_violation.reason_codes` (mới) | Cột "PL" ở 18.3.1 | danh sách | — |
| `modr.legal_lock.threshold_count` (mới) | 3 | lần | 3–5 |
| `modr.legal_lock.window_days` (mới) | 30 | ngày | 30–90 |
| `modr.legal_lock.duration_days` (mới) | 30 | ngày | 7–60 |
| `modr.legal_lock.permanent_after_locks` (mới) | 3 | lần | 3 |
| `modr.appeal.window_days` | 14 | ngày | 7–30 |
| `modr.appeal.sla_hours` | 72 | giờ | 24–168 |
| `modr.appeal.account_sla_hours` | 48 | giờ | 12–72 |
| `modr.appeal.statement_max_chars` (mới) | 1000 | ký tự | 300–3000 |
| `modr.notice.excerpt_max_chars` (mới) | 200 | ký tự | 50–500 |
| `modr.keyword.eval_p95_ms` (mới) | 50 | ms | — |
| `modr.action_log.retention_days` | 730 | ngày | ≥ 730 |
| `modr.evidence.retention_days` | 180 | ngày sau đóng case | 90–730 |
| `modr.csam.evidence_retention_days` | 730 | ngày | ≥ 365, legal hold ưu tiên |
| `modr.evidence.access_grant_minutes` (mới) | 60 | phút | 15–240 |
| `modr.welfare.sensitive_review_max_minutes_per_shift` (mới) | 120 | phút | 30–240 |
| `modr.ban_evasion.hash_retention_days` | 365 | ngày | 90–730 |
| `modr.legal_request.takedown_hours` (mới) | 24 | giờ | ≤ 24 |
| `modr.legal_request.takedown_urgent_hours` (mới) | 6 | giờ | ≤ 6 |
| `modr.legal_request.user_info_hours` (mới) | 24 | giờ | ≤ 24 |
| `modr.legal_request.user_info_urgent_hours` (mới) | 3 | giờ | ≤ 3 |
| `modr.legal_request.account_lock_hours` (mới) | 24 | giờ | ≤ 24 |
| `modr.coverage.day_shift` (mới) | 08:00–24:00 | giờ Việt Nam | — |
| `safety.support_resources` (mới) | Safety Lead nhập trước closed beta | danh sách | Không rỗng và có ít nhất một mục `audience = minor` khi mở beta |
| `modr.minor.min_case_severity` (mới) | S1 | mức | S0–S1 |

Tham chiếu, chương khác sở hữu: `chat.report.max_attached_messages = 20`, `room.moderator_mute.durations`, `room.min_moderators_on_duty = 1`, `room.slow_mode.emergency_seconds = 60` (13_CHAT); `media.nsfw.hold_threshold = 0.60`, `media.nsfw.block_threshold = 0.90`, `media.hash.pdq_match_distance = 31` (12_COMM); `auth.age_review.deadline_days = 14` (10_AUTH); `ratelimit.report.per_hour = 20` lớp `rep`, `ratelimit.social_toggle.per_minute = 60` (03); `data.retention.legal_hold_days = 730` (20_PRIV); `minr.age.adult_years = 18` (22).

## 18.10. Bảo mật, quyền riêng tư, chống lạm dụng

| Chủ đề | Quy định |
| --- | --- |
| Phân quyền | Mọi kiểm tra ở server. Chặn kiểm ở tầng service của từng module bằng một hàm dùng chung `is_blocked(a, b)` (hai chiều). Permission admin tra DB mỗi request (cache ≤ 60 giây, 03) |
| Four-eyes | `ban` (trừ CSAM-1, không khoan nhượng: duyệt lại sau), kích hoạt danh sách từ khóa, giao thông tin người dùng, xem bằng chứng S0, khôi phục nội dung CSAM, khôi phục tài khoản bị ban vì `csam`. Người duyệt ≠ người đề xuất, kiểm bằng CHECK DB và service |
| Tin nhắn riêng (DEC-047) | Không người nào quét DM; lọc máy không lưu kết quả; moderator chỉ xem snapshot do người báo cáo gửi kèm có đồng ý; mọi lần xem có audit |
| Danh tính người báo cáo | Che mặc định; mở cần quyền và lý do; không bao giờ ra ngoài admin |
| Lạm dụng báo cáo | Rate limit `rep`; ER-1 chỉ đếm tài khoản ≥ 7 ngày tuổi; báo cáo không tự gây phạt; báo cáo sai lặp lại có thể là `spam` của người báo cáo. CG-1 chỉ cắt liên lạc với người dưới 18 tuổi, không khóa tài khoản và không tạo strike khi chưa có người xác nhận |
| Dữ liệu trẻ em | Moderator thấy nhãn "Dưới 18 tuổi" của người liên quan, không thấy tuổi hay ngày sinh (nhóm tuổi đang khai chỉ hiện với case nghi khai sai tuổi); không thấy thông tin phụ huynh; SMS phụ huynh không chứa chi tiết vụ việc; báo cáo của phụ huynh che danh tính như mọi người báo cáo. Quyền xem dữ liệu trẻ em của từng vai trò theo 19_ADM (22.16) |
| Dữ liệu C4 | Bằng chứng CSAM ở bucket riêng, mã hóa, hai người mới mở, không rời Việt Nam (DEC-023), không gửi LLM hay vendor ngoài dịch vụ hash |
| Notice | Không lộ cách phát hiện; với `csam` chỉ thông điệp chung (không cảnh báo kẻ phạm tội về hash) |
| Lách ban | `ban_evasion_hashes` kiểm ở đăng ký (10_AUTH) |
| Nhân sự | Nickname, tên nhân sự nằm trong `prof.nickname.reserved`; không role nào sửa hay xóa audit |

## 18.11. Acceptance criteria và test case

| ID | Given | When | Then |
| --- | --- | --- | --- |
| AC-COMM-02 (v2.0 #17) | A chặn B | A hoặc B gọi feed, chi tiết bài, bình luận, danh sách Like, gợi ý mention, tìm kiếm, hồ sơ, follow, DM, nhóm chung, Match Room, thông báo, leaderboard | Đúng từng dòng ma trận 18.3.3, từ request đầu tiên sau commit, cả REST và WebSocket |
| AC-MODR-01 (v2.0 #19) | Có 2 báo cáo về bài P | Moderator mở ADM-03; người bị báo cáo nhận notice và đọc mọi API của mình | Case hiện "Mới", sau khi nhận là "Đang xử lý", sau `resolve` là "Đã xử lý"; không response, notice, push, export nào tới người bị báo cáo chứa `reporter_id` hay nickname người báo cáo |
| AC-MODR-51 | A chặn B | B gọi `GET /users/{A}`, `GET /posts/{bài của A}`, `POST /conversations` tới A | Response giống hệt với ID không tồn tại (status, mã, schema, header ngoài request id) |
| AC-MODR-52 | A bỏ chặn B lúc T | A chặn lại lúc T + 47:59:59; lúc T + 48:00:00 | 409 `MODR_REBLOCK_COOLDOWN` với `retry_at = T + 48h`; sau đó 200 |
| AC-MODR-53 | B bị `restrict` scope `message` | B gửi tin qua REST và WS; B báo cáo, kháng nghị, dự đoán | Gửi tin: 403 `ACCOUNT_RESTRICTED` ở cả hai kênh; các lệnh còn lại thành công |
| AC-MODR-54 | Case mỗi mức tạo lúc T, clock giả | Tới 75% SLA; quá SLA | Cảnh báo trưởng ca lúc 75%; quá hạn S0/S1 page on-call; S0 page ngay lúc T; `sla_due_at` = T + 60 phút / 4 / 24 / 72 giờ |
| AC-MODR-55 | Hành động X do moderator M tạo; M kháng nghị được gán | M gọi `assign` hoặc `decide` kháng nghị của X | 403 `MODR_SAME_ACTOR` |
| AC-MODR-56 | Version danh sách có mục `hold` "xyz" (có dấu) và từ thường chỉ khác dấu | Gửi biến thể bỏ dấu của mục không dấu, chèn dấu chấm, leet, lặp ký tự, zero-width; gửi từ thường khác dấu | Biến thể bị giữ; từ thường không khớp |
| AC-MODR-11 | U báo cáo bài P lúc T; V, W báo cáo P sau đó | U báo cáo P lần nữa với key khác | Trả báo cáo cũ `duplicate = true`; một case mở, `reporter_count = 3` |
| AC-MODR-12 | U báo cáo tin m1 trong DM, chọn thêm m2, m3 | Gửi thiếu `attachment_consent`; gửi m4 thuộc hội thoại khác; gửi đúng | 422 `MODR_ATTACHMENT_CONSENT_REQUIRED`; 422 `MODR_REPORT_ATTACHMENT_INVALID`; 201 và snapshot đúng 3 tin; không có API admin trả tin khác của hội thoại |
| AC-MODR-13 | Tài khoản U 71 giờ tuổi, V 73 giờ; W có 1 strike còn hiệu lực | U đăng bài có link; V đăng bài có link; W đăng bài chữ; X bình luận khớp `hold`; X gửi DM khớp `hold`; X gửi DM khớp `reject` | U `pending_moderation`; V `published`; W `pending_moderation`; bình luận X `pending_moderation`; DM `hold` gửi bình thường; DM `reject` 422 `CHAT_MESSAGE_REJECTED`, không lưu |
| AC-MODR-14 | Bài P `pending_moderation` lúc T | Job lúc T + 24h | Phát `premod.overdue` một lần; P ở đầu ADM-16; P vẫn ẩn với người khác |
| AC-MODR-15 | 3 người, tài khoản ≥ 7 ngày, báo `csam` cùng bài trong 29 phút; kịch bản 2: một người có tài khoản 6 ngày | Báo cáo thứ ba tới | KB1: bài `hidden` (`rule_id = ER-1`), case S0, không strike; KB2: không ẩn |
| AC-MODR-16 | U có 2 điểm strike còn hiệu lực | Moderator xác nhận vi phạm S2 | Strike 2 điểm hết hạn sau 90 ngày; gợi ý `suspend` 7 ngày; chọn khác mà thiếu `override_note` → 422 |
| AC-MODR-17 | U có 2 vi phạm pháp luật xác nhận lúc T và T + 10 ngày | Xác nhận vi phạm thứ ba lúc T + 29 ngày; kịch bản 2 lúc T + 31 ngày | KB1: `suspend` 30 ngày `rule_id = LV-1` cùng transaction, notice, WS 4403; KB2: không LV-1 |
| AC-MODR-18 | Moderator M tạo `ban` cho U | M tự duyệt; senior S duyệt | 403 `MODR_SAME_ACTOR`; sau S duyệt: `active`, phiên bị thu hồi ≤ 60 giây, bài công khai của U `hidden`, có `ban_evasion_hashes` |
| AC-MODR-19 | U bị `suspend` 7 ngày | U đăng nhập; gọi `GET /me/moderation-notices`, `POST /appeals`, `POST /posts`, mở WS | Token `limited.suspended`; hai lệnh đầu thành công; `POST /posts` 403 `SCOPE_INSUFFICIENT`; WS bị từ chối |
| AC-MODR-20 | Bài P bị `remove_content`, U kháng nghị | Người khác người quyết định chọn `overturned` | Action `revoked`, P `published`, strike `revoked_at` có giá trị, `safety.appeal_decided` gửi U |
| AC-MODR-21 | Notice giao lúc T | Kháng nghị lúc T + 14 ngày − 1 giây; lúc T + 14 ngày + 1 giây | 201; 409 `MODR_APPEAL_WINDOW_CLOSED` |
| AC-MODR-22 | Ảnh test X nằm trong danh sách hash nội bộ (ảnh vô hại dành cho test) | U đăng bài có X | Case S0, action `ban` `rule_id = CSAM-1`, phiên thu hồi, bằng chứng trong bucket `evidence`; notice chỉ ghi "Vi phạm nghiêm trọng Tiêu chuẩn cộng đồng"; xem bằng chứng khi chưa có người thứ hai duyệt → 403 |
| AC-MODR-23 | Yêu cầu `takedown` khẩn nhận lúc T | Clock tới T + 4h30; T + 6h chưa `completed` | `deadline_at = T + 6h`; cảnh báo lúc 4h30; quá hạn page on-call và Compliance Officer |
| AC-MODR-24 | Yêu cầu `user_info` | Compliance Officer C lập gói rồi tự duyệt; C2 duyệt | 403 `MODR_SAME_ACTOR`; sau C2 duyệt mới giao, có `legal_disclosures` với hash gói |
| AC-MODR-25 | Báo cáo `suspected_age_misrepresentation.younger` về U (khai `18_plus`) | Moderator áp `age_review_lock` với `suspected_age_band = 13_15`; kịch bản 2: quá 14 ngày không xác nhận | Case S1; U chỉ đọc, không có trong tìm kiếm, không thấy nội dung `adults_only`, MODR-04 hiện lối vào luồng phụ huynh 22.3, nhận notice và kháng nghị được; không strike; tài khoản không bị xóa. KB2: action `expired`, `users.status = suspended` lý do `age_unverified` |
| AC-MODR-26 | Case của bài P được `resolve` với `remove_content` | — | Mỗi người báo cáo nhận `safety.report_resolved` `outcome = removed` (chỉ trung tâm thông báo); U bị xử lý không nhận thông tin người báo cáo |
| AC-MODR-27 | Phòng `active`, có báo cáo tin phòng | Mở ADM-03, ADM-17 | Case `room_live = true` đứng trên case cùng mức không live; `sla_due_at` ≤ tạo + 10 phút |
| AC-MODR-28 | Version v2 `pending_approval` do P đề xuất | P kích hoạt; Q kích hoạt | 403 `MODR_SAME_ACTOR`; sau Q: mọi node dùng v2 trong ≤ 60 giây, v1 `retired` |
| AC-MODR-29 | Báo cáo `self_harm.imminent` về bài P | Moderator xử lý | Case S0; P `hidden` với người khác; tác giả nhận tài nguyên hỗ trợ; không strike |
| AC-MODR-30 | Người dùng 16 tuổi D đăng bài spam; người lớn báo cáo `spam` | Case được tạo; moderator xác nhận vi phạm | Case `minor_involved = true`, mức S1, `sla_due_at` = tạo + 4 giờ; strike của D tính mức S3 (1 điểm, hết hạn 90 ngày) |
| AC-MODR-31 | Trẻ K 14 tuổi và người lớn A theo dõi lẫn nhau, có DM (phụ huynh đã bật tin nhắn) | K báo cáo tin của A với lý do `child_safety.grooming` | CG-1: A bị `restrict` scope `message`, `room_message`, `group_invite`, `comment`; A không gửi được tin trong mọi hội thoại có người dưới 18 tuổi; A không có trong tìm kiếm của người dưới 18 tuổi; case S0 page ngay; snapshot `legal_hold = true`; A không có strike |
| AC-MODR-32 | Tiếp AC-MODR-31 | Moderator thấy dấu hiệu, áp `suspend` 30 ngày, đặt K `confirmed`; sau đó xác nhận grooming | `suspend` không cần người duyệt thứ hai, phiên của A thu hồi ≤ 60 giây; một sự kiện `modr.minor_victim_confirmed` cho (case, K); phụ huynh của K nhận đúng một SMS `guardian.child_safety_case` không có chi tiết; sau xác nhận: `ban` có hiệu lực ngay, senior duyệt lại trong 24 giờ; xóa tài khoản A bị `blocked_legal_hold` |
| AC-MODR-33 | Case S1 có ứng viên nạn nhân `candidate` | Moderator gọi `resolve` | 409 `MODR_MINOR_VICTIM_DECISION_REQUIRED`; sau khi đặt `not_victim` thì resolve thành công, không có SMS |
| AC-MODR-34 | Danh sách active có mục `adults_only` "xyz" | Người lớn đăng bài chứa "xyz"; người 15 tuổi mở feed; người lớn mở bài; moderator áp `set_audience_restriction` `all` | Bài `published` với `audience_restriction = adults_only`, không có case; người 15 tuổi không thấy bài; người lớn thấy nhãn "Nội dung không phù hợp với trẻ em"; sau action: mọi người thấy bài, không strike, không notice |
| AC-MODR-35 | Người dùng 14 tuổi | Đăng bài chữ không khớp từ khóa; bình luận không khớp từ khóa | Cả hai `pending_moderation` với lý do `minor_premod` ở hàng `premod`, mức S2; duyệt ở ADM-16 thì `published` |
| AC-MODR-36 | Người dùng 17 tuổi gửi tin Match Room khớp mục `hold`; người lớn gửi tin phòng khớp `adults_only`; người lớn gửi DM khớp `adults_only` tới người 16 tuổi | Gửi | Tin của người 17 tuổi bị từ chối (`minor_strict_filter`); tin của người lớn lưu với `audience_restriction = adults_only` và hiện che ký tự với người dưới 18 tuổi; DM bị từ chối, không lưu |
| AC-MODR-37 | Phụ huynh P của trẻ K 12 tuổi mở MINR-01 | P báo cáo người dùng B trong danh sách hội thoại của K; P báo cáo một người không liên quan tới K | Báo cáo đầu: case `minor_involved = true`, tối thiểu S1, `reporter_kind = guardian`, B không thấy danh tính P; báo cáo sau: 404 |

| TC | Nội dung | Trỏ tới |
| --- | --- | --- |
| TC-MODR-001 | 5 actor (không token, chủ, người khác, bị chặn, suspended) × `POST /reports`, `GET /me/moderation-notices/{id}`, `POST /appeals`, `GET /appeals/{id}` | AC-MODR-01, HM-MODR-519 |
| TC-MODR-002 | Báo cáo trùng, retry cùng Idempotency-Key, cùng key khác body (422), hai báo cáo đồng thời cùng (reporter, target) → một dòng | AC-MODR-11 |
| TC-MODR-003 | Snapshot giữ nguyên khi tác giả sửa, xóa bài sau báo cáo; ảnh không bị job dọn xóa khi case mở | HM-MODR-201 |
| TC-MODR-004 | Đính kèm DM: thiếu consent, tin hội thoại khác, tin `removed`, 21 tin bổ sung (422), người báo cáo đã rời nhóm | AC-MODR-12 |
| TC-MODR-005 | Quét mọi response, notice, export, analytics: không chứa `reporter_id` với người không có `modr.reporter.reveal` | AC-MODR-01 |
| TC-MODR-006 | `PremodPolicy.evaluate` bảng quyết định: mỗi dòng 1, 1a, 2–9 × mỗi bề mặt × nhóm tuổi tác giả (`13_15`, `16_17`, `18_plus`) × `minor_context`; ranh giới 71:59:59 / 72:00:00; `audience_restriction` trả đúng cả khi `decision = hold` | AC-MODR-13, AC-MODR-34…36 |
| TC-MODR-007 | Bộ test vector chuẩn hóa (NFC/NFD, leet, teencode, zero-width, bidi, lặp ký tự, chèn dấu, `exceptions[]`), p95 ≤ 50 ms với 2.000 ký tự | AC-MODR-56 |
| TC-MODR-008 | Job quá hạn premod chạy hai lần → một `premod.overdue` | AC-MODR-14 |
| TC-MODR-009 | ER-1: 2 người; 3 người trong 31 phút; tài khoản 6 ngày; lý do `spam` → không ẩn | AC-MODR-15 |
| TC-MODR-010 | Thang strike mọi tổng 1–6; hết hạn 90/365 ngày bằng clock giả; strike bị thu hồi không tính | AC-MODR-16 |
| TC-MODR-011 | LV-1 ranh giới 30 ngày; đã có suspend dài hơn → không tạo; lần LV-1 thứ 3 → `ban` chờ hai người | AC-MODR-17 |
| TC-MODR-012 | `ban` four-eyes, CSAM-1 không cần duyệt trước; `users.status` suy ra đúng khi có restrict + suspend chồng nhau và khi từng cái hết hạn | AC-MODR-18, HM-MODR-203 |
| TC-MODR-013 | Token `limited.suspended` × mọi endpoint ngoài danh sách DEC-048 → 403; WS 4403 | AC-MODR-19 |
| TC-MODR-014 | Kháng nghị: `upheld`, `overturned`, `modified` (hành động thay thế nhẹ hơn cùng transaction), `withdrawn`; kháng nghị hành động không cho phép | AC-MODR-20 |
| TC-MODR-015 | Ranh giới cửa sổ kháng nghị; notice hoãn rồi giao → cửa sổ tính từ lúc giao | AC-MODR-21 |
| TC-MODR-016 | CSAM-1 end-to-end với ảnh test vô hại; truy cập bằng chứng: một người, hai người, hết hạn grant; không có endpoint tải; audit mỗi lần xem | AC-MODR-22 |
| TC-MODR-017 | Hạn yêu cầu pháp lý: thường/khẩn × 3 loại, cảnh báo 75%, overdue | AC-MODR-23 |
| TC-MODR-018 | Disclosure four-eyes; phạm vi gói khớp phạm vi yêu cầu | AC-MODR-24 |
| TC-MODR-019 | `suspected_age_misrepresentation.younger` → `age_review_lock` với từng `suspected_age_band`; ẩn tìm kiếm; mọi scope ghi 403; đọc theo ma trận 22.5 của nhóm nghi ngờ; gỡ khóa khi hỗ trợ xác nhận; hết hạn → `suspended` `age_unverified`; không có đường xóa tài khoản vì tuổi | AC-MODR-25 |
| TC-MODR-020 | `report.resolved` outcome theo từng loại hành động; `duplicate`/`target_gone` không phát | AC-MODR-26 |
| TC-MODR-021 | Thứ tự hàng đợi theo 18.3.5 với bộ case trộn mức, `csam`, `child_safety`, `minor_involved`, `room_live`, `reporter_count` | AC-MODR-27, HM-MODR-507 |
| TC-MODR-022 | Khóa case: hai moderator nhận đồng thời → một thành công, một 409 `MODR_CASE_LOCKED`; hết khóa về `new` | HM-MODR-507 |
| TC-MODR-023 | Kích hoạt danh sách four-eyes; nạp lại nóng; mẫu kiểm hỏng chặn duyệt | AC-MODR-28 |
| TC-MODR-024 | Mọi admin endpoint thiếu `reason_code`/lý do → 422; role không có permission → 403; audit có actor, role, target, reason, `request_id` | HM-MODR-513 |
| TC-MODR-025 | `self_harm.imminent` → S0, không strike, sheet tài nguyên; `safety.support_resources` rỗng → kiểm tra gate beta fail | AC-MODR-29 |
| TC-MODR-026 | Ban → đăng ký lại cùng số hoặc cùng `installation_id` trong 365 ngày bị từ chối (10_AUTH) | HM-MODR-526 |
| TC-MODR-027 | `minor_involved`: từng điều kiện 1–5 ở 18.3.15 bật cờ; mức nâng lên S1 và `sla_due_at` tính lại; case `premod` không bị nâng; tắt cờ cần `senior` | AC-MODR-30, HM-MODR-527 |
| TC-MODR-028 | CG-1: người báo cáo dưới 18 tuổi, phụ huynh, tin trong hội thoại có trẻ → kích hoạt; người bị báo cáo dưới 18 tuổi hoặc báo cáo từ người lớn ngoài hội thoại có trẻ → không kích hoạt; kết luận `no_violation` → CG-1 `revoked`, hội thoại mở lại | AC-MODR-31, HM-MODR-530 |
| TC-MODR-029 | Ứng viên nạn nhân sinh đúng theo 5 nguồn; `confirmed` phát đúng một sự kiện cho mỗi (case, trẻ) khi chạy lại; trẻ không có phụ huynh liên kết → không SMS; notice hoãn theo yêu cầu pháp lý → sự kiện hoãn | AC-MODR-32, AC-MODR-33, HM-MODR-531 |
| TC-MODR-030 | Payload `modr.minor_victim_confirmed` và SMS không chứa nội dung, lý do, nickname, ID người kia (kiểm schema) | HM-MODR-531 |
| TC-MODR-031 | `adults_only` từ khóa × `post`, `comment`, `room_message`; action `set_audience_restriction` thắng nhãn từ khóa; thu hồi action trả về nhãn từ khóa | AC-MODR-34, HM-MODR-529 |
| TC-MODR-032 | Báo cáo của phụ huynh: đối tượng trong và ngoài phạm vi, trùng theo (`guardian_id`, trẻ, đối tượng), rate limit theo `guardian_id`, danh tính phụ huynh không có trong response, notice, export | AC-MODR-37, HM-MODR-532 |
| TC-MODR-033 | Người dưới 18 tuổi đã hết thời gian chơi vẫn gọi được `POST /reports` và `GET /safety/support-resources`; MODR-01 của người dưới 18 tuổi hiện `child_safety` đầu tiên và tài nguyên `audience = minor`; gate beta fail khi thiếu mục `minor` | 18.3.2, 18.3.11 |
| TC-MODR-101 | Chặn: feed, chi tiết, bình luận, reply ở bài người thứ ba (placeholder) | AC-COMM-02 |
| TC-MODR-102 | Chặn: Like, danh sách Like, mention gợi ý và gõ tay, thông báo mention | AC-COMM-02 |
| TC-MODR-103 | Chặn: follow bị xóa hai chiều, bộ đếm đúng, follow lại 404, danh sách người thứ ba | AC-COMM-02 |
| TC-MODR-104 | Chặn: tìm người, tìm bài, hồ sơ (A thấy thẻ tối thiểu, B 404 giống hệt) | AC-MODR-51 |
| TC-MODR-105 | Chặn: DM REST và WS, lời mời `pending` → `cancelled` | AC-COMM-02 |
| TC-MODR-106 | Chặn: nhóm chung và Match Room, `collapsed` chỉ với người chặn | AC-COMM-02 |
| TC-MODR-107 | Chặn: push đã xếp hàng bị hủy; mục thông báo cũ bị ẩn | AC-COMM-02 |
| TC-MODR-108 | Chặn: leaderboard che tên hai chiều, thứ hạng không đổi | AC-COMM-02 |
| TC-MODR-109 | Hiệu lực từ request đầu tiên sau commit với cache ấm ở nhiều node | HM-MODR-503 |
| TC-MODR-110 | Bỏ chặn: hiển thị khôi phục, follow không khôi phục, cooldown 48 giờ | AC-MODR-52 |
| TC-MODR-111 | Chặn 2.000 người rồi người thứ 2.001; chặn chính mình; chặn người đã xóa; chặn khi bên kia đã chặn mình | HM-MODR-504 |
| TC-MODR-112 | Restrict từng scope × REST và WS; preset `all_ugc` vẫn cho Like | AC-MODR-53 |

## 18.12. Giả định, ngoài MVP, yêu cầu tới chương khác

| ID | Giả định | Lý do | Tác động nếu sai | Người duyệt |
| --- | --- | --- | --- | --- |
| ASM-280 | SLA S0 là 60 phút đúng theo DEC-021, thay 30 phút của P-B | Quyết định thắng phụ lục | Đổi `modr.sla.s0_first_action_minutes` | Safety Lead |
| ASM-281 | Rule ER-1 được bật ở MVP với giá trị P-B, coi như "rule an toàn khẩn cấp đã duyệt" của v2.0 §6.3 (APR-001 duyệt giá trị khởi tạo của registry) | Phương án an toàn hơn cho `csam`, `violence` | Bỏ rule, chỉ còn người xử lý trong SLA S0 | Safety Lead, PO |
| ASM-282 | `suspected_age_misrepresentation` xếp S1 (P-J để S2 cho `underage_user`) | Theo 22.9 HM-MINR-601; trẻ khai tuổi lớn hơn thì không được ma trận 22.5 bảo vệ và có thể tiếp xúc người lạ qua DM | Không hạ được: 22.9 quy định S1 | Safety Lead |
| ASM-283 | "Vi phạm pháp luật" cho LV-1 = strike có `legal_violation = true` theo danh sách reason code hoặc Compliance Officer đánh dấu | Luật không định nghĩa cách đếm trong app | Đổi danh sách `modr.legal_violation.reason_codes` | Luật sư (X-12), Compliance Officer |
| ASM-284 | Bằng chứng CSAM giữ 730 ngày hoặc tới khi Compliance Officer giải phóng legal hold | P-B để "luật sư quyết định"; 730 khớp kho pháp lý | Đổi `modr.csam.evidence_retention_days` | Luật sư (X-08) |
| ASM-285 | Hàng đợi bỏ tiêu chí "lượt xem 1 giờ qua" của P-J | MVP không đo lượt xem nội dung | Thêm khi có số đo | Safety Lead |
| ASM-286 | Báo cáo tin Match Room đang live có SLA riêng 10 phút | Nội dung phòng trôi nhanh, có người trực | Đổi `modr.sla.room_live_first_action_minutes` | Safety Lead |
| ASM-287 | `hide_content` không tạo notice; tác giả chỉ thấy banner "Đang được xem xét" | Không báo trước cho người vi phạm S0; giảm thông báo tạm | Thêm notice cho `hide_content` | Safety Lead |
| ASM-288 | Tài khoản bị `suspended` có thời hạn vẫn hiện hồ sơ và bài cũ; chỉ `ban` ẩn nội dung | Không bêu tên công khai; khớp 12_COMM R16 | Ẩn hồ sơ khi suspend | PO |
| ASM-380 | Mức tối thiểu S1 cho vụ việc có người dưới 18 tuổi không áp cho hàng `premod`; bài của nhóm `13_15` chờ duyệt theo SLA S2 và `modr.premod.max_pending_hours = 24` | Bài kiểm duyệt trước không phải vụ việc; nếu áp S1 thì nhân sự beta (2 moderator bán thời gian) không đáp ứng được SLA 4 giờ | Thêm SLA riêng cho `minor_premod` | Safety Lead |
| ASM-381 | Strike tính theo mức của vi phạm, không theo mức tối thiểu S1 của case | Mức tối thiểu là để ưu tiên xử lý, không để phạt nặng hơn người dưới 18 tuổi | Đổi cách tính điểm | Safety Lead |
| ASM-382 | Rule CG-1 chạy theo một báo cáo, chỉ cắt liên lạc với người dưới 18 tuổi, chưa khóa tài khoản; moderator khóa trong SLA S0 | Cân bằng giữa "khóa ngay" (22.9) và rủi ro báo cáo sai | Cho CG-1 tự `suspend` | Safety Lead, PO |
| ASM-383 | Tin DM và nhóm có thành viên dưới 18 tuổi bị từ chối khi khớp mục `hold` hoặc `adults_only` (dòng 1a) | Ma trận 22.5 cho người 16–17 tuổi nhắn với người lớn đã theo dõi lẫn nhau; DM không có kiểm duyệt trước | Chỉ áp `reject` như người lớn | Safety Lead |
| ASM-384 | SMS phụ huynh gửi khi moderator xác nhận trẻ là nạn nhân, không gửi lúc mới có báo cáo | Tránh báo động sai; phụ huynh có thể chính là người cần biết sau xác nhận | Gửi lúc tạo case | Safety Lead, luật sư (X-14) |

**Ngoài MVP:** phân loại văn bản bằng ML/LLM (Qwen3Guard, PhoBERT) [V1]; nhắc tác giả khi bài công khai có số điện thoại hoặc số định danh [V1]; mute người dùng toàn app (CR-013); nhãn "Nhân sự Hang MU" (CR-015); nhãn "Tin đồn" (CR-016); tích xanh (DEC-049); `GET /me/reports` danh sách báo cáo của tôi (không có màn ở MVP).

**Yêu cầu tới chương khác:**

| Chương | Yêu cầu |
| --- | --- |
| 03 | Thêm mã lỗi `MODR_*` ở 18.6 vào registry; kênh page on-call cho S0/S1/yêu cầu pháp lý; bucket `evidence` tại Việt Nam có Object Lock; audit action mới ở 18.8 |
| 10_AUTH | Kiểm `ban_evasion_hashes` khi đăng ký; trạng thái suy ra gồm `ban` (suspend không hạn); `age_review_lock` do action `age_review_lock` đặt và gỡ, theo 22.9 (không xóa tài khoản vì tuổi); hết hạn khóa → `suspended` lý do `age_unverified`; quyền đọc khi khóa theo `suspected_age_band` |
| 11_PROF | Gọi `PremodPolicy.evaluate` với surface `profile`; thẻ tối thiểu "Bạn đã chặn {nickname}" ở PROF-02; xóa `follows` hai chiều khi `block.changed` (cùng transaction qua service dùng chung) |
| 12_COMM | Truyền `show_support` từ hook để client hiện sheet tài nguyên hỗ trợ; lưu `audience_restriction` trả từ hook và từ `moderation.action_applied` của `set_audience_restriction`; banner `hidden` không có link MODR-02 khi không có notice (ASM-287); cờ giữ bằng chứng trên `media_objects` khi case mở; placeholder "Bình luận không khả dụng" cho bình luận của người có quan hệ chặn ở bài người thứ ba; ẩn người bị CG-1 khỏi tìm kiếm người dùng của người dưới 18 tuổi |
| 13_CHAT | Consumer dùng `block.changed` (`state = blocked`) thay cho tên `block.created`; surface `message`, `room_message`, `group_*` của `PremodPolicy` chỉ áp dòng 1 và 1a; truyền `minor_context` cho `message`; lưu `audience_restriction` của tin phòng và che ký tự với người dưới 18 tuổi (22.7 HM-MINR-403); khi CG-1 có hiệu lực, chặn gửi trong DM và nhóm giữa người bị báo cáo và người dưới 18 tuổi, mở lại khi action `revoked` |
| 22_MINR | Endpoint `POST /guardian/children/{child_id}/reports` gọi service báo cáo của chương này (18.3.2 mục 14); MINR-01 hiện trạng thái và `outcome` báo cáo của phụ huynh; consumer `modr.minor_victim_confirmed` gửi `guardian.child_safety_case`, consumer `moderation.action_applied` (`guardian_linked = true`) gửi `guardian.child_restricted`; danh sách được phép khi hết giờ chơi (HM-MINR-305) gồm `POST /reports`, `GET /safety/support-resources`, `GET /me/moderation-status`, `GET /me/moderation-notices*`, `POST /appeals` |
| 15_PRED | `pred_leaderboard_exclusion` đi qua `POST /admin/moderation-actions` với permission `pred.integrity.review` |
| 16_AI | `safety.support_resources` và nhóm từ khóa "cá cược" lấy từ chương này; báo cáo AI không vào hàng đợi MODR (xác nhận) |
| 17_NOTI | Thêm outcome `actioned` cho `safety.report_resolved` (chuỗi "Chúng tôi đã xử lý nội dung bạn báo cáo theo Tiêu chuẩn cộng đồng") |
| 19_ADM | Ánh xạ permission: Content Moderator: `modr.case.read`, `modr.case.update`, `modr.action.create`, `modr.action.revoke` (của mình), `modr.premod.decide`, `modr.appeal.decide`, `modr.content.read`, `modr.keyword.propose`, `modr.evidence.access`, `room.moderate`; moderator `senior`/Safety Lead thêm `modr.action.approve`, `modr.keyword.approve`, `modr.evidence.approve`, `modr.reporter.reveal`; Compliance Officer: `legal.request.manage`, `legal.request.approve`, `modr.evidence.approve`, `modr.reporter.reveal` (trong hồ sơ pháp lý), `modr.case.read`, `modr.action.create` (chỉ `hide_content`, `remove_content`, `suspend`, `ban` gắn `legal_request_id`); Community Manager: `modr.case.read`, `modr.action.create` giới hạn `hide_content`, `remove_content`, `warn`, `restrict` ≤ 24 giờ, `room_mute`; Support: `modr.case.read` chỉ trạng thái. Màn ADM-02…07, ADM-15…17 theo 18.5; lịch trực và on-call theo 18.3.13. ADM-04 thêm nhãn "Dưới 18 tuổi" của các bên (D8; nhóm tuổi đang khai chỉ hiện với case `suspected_age_misrepresentation`), khối quyết định nạn nhân là trẻ em, khối kết luận xem xét tuổi theo R9; ADM-03 thêm bộ lọc `minor_involved`; ADM-08 thêm action `adults_only`; ADM-16 hiện lý do `minor_premod` |
| 20_PRIV | Form khiếu nại ở LEGAL-02 tạo case `illegal_vn` (S2, hạn 48 giờ); Tiêu chuẩn cộng đồng gồm 18.3.14 (có hai dòng về trẻ em); trang Tiêu chuẩn an toàn trẻ em (22.10) trỏ tới quy trình 18.3.15; `deletion_requests` → `blocked_legal_hold` khi có case mở hoặc legal hold, gồm case grooming |
| 21_ANL | Xác nhận tham số `outcome` không có trong sự kiện analytics người báo cáo; `minor_involved` chỉ ở dạng tổng hợp |
| 30_QA | Ma trận an toàn số 1 dùng TC-MODR-101…112; bộ ảnh hash test vô hại cho TC-MODR-016; bộ an toàn trẻ em dùng TC-MODR-027…033 cùng 22.15 |
| 40 | Thêm `modr.minor.min_case_severity = S1`; `safety.support_resources` có trường `audience` |

## 18.13. Ghi đè phụ lục

Cột cuối là quy định hiện hành ở v3.1; các dòng không gắn APR-002 giữ nguyên từ v3.0.

| Phụ lục | Mục | Bị thay thế | Quy định v3.1 |
| --- | --- | --- | --- |
| P-C | C.0 | minor = `minor_16_17`, người lớn = `adult_18_plus` | Mọi lứa tuổi (APR-002); bốn nhóm tuổi theo 22.2; phần kiểm duyệt theo tuổi ở 18.3.4 và 18.3.15, hạn chế theo nhóm tuổi ở 22.5 |
| P-C | C.2.1 HM-MODR-501 | [CẦN PHÊ DUYỆT] phương án khuyến nghị | Đã chốt (DEC-019); `user_blocks` có cột `removed_at` lưu lịch sử bỏ chặn |
| P-C | C.2.1 | Mute người dùng toàn app nếu CR-013 được duyệt | Ngoài MVP |
| P-C | C.2.2 dòng Hồ sơ | S: người khác thấy "Tài khoản không khả dụng" | Suspend có hạn: hồ sơ và bài cũ vẫn hiện, ẩn khỏi tìm kiếm, mention; ban: hồ sơ 404, nội dung `hidden` (18.3.3) |
| P-C | C.2.2 dòng Match Room | "A: tin của B ẩn hẳn" | Tin của B thu gọn với A (`collapsed`) (DEC-019) |
| P-C | C.2.2 dòng Leaderboard | Cả hai vẫn hiện, không mở hồ sơ | Che tên "Người dùng đã chặn", avatar mặc định, hai chiều (DEC-019, 15_PRED) |
| P-C | C.2.2 dòng RDM | Áp chặn trong pool, roulette | [V2], không thiết kế |
| P-C | C.2.3 | `modr.block.reblock_cooldown_hours`, `modr.block.max_per_user` không nhãn chốt | `= 48` giờ, `= 2000` |
| P-C | C.4 AC-PROF-51 | Kiểm minor × người lớn | Kiểm theo ma trận 22.5 (TC-MINR-001); ma trận chặn 18.3.3 áp như nhau cho mọi nhóm tuổi (APR-002) |
| P-D2 | D.8 đầu vào tiền kiểm | `modr.premod.account_age_days = 7` hoặc "từng vi phạm" | `modr.premod.new_account_hours = 72`; strike còn hiệu lực ≥ `modr.premod.min_active_strikes = 1`; khớp `hold`; ảnh vùng giữ NSFW (DEC-020); mọi bài và bình luận của nhóm `13_15` (APR-002, HM-MODR-528) |
| P-D2 | D.8 kết quả hook | `allow`/`mask`/`hold`/`reject` | Thêm `audience_restriction` ∈ {`all`, `adults_only`} và tham số `minor_context` (18.3.4, 22.7) |
| P-D2 | D.8 bảng case | Reporter nhận `safety.report_update` | `report.resolved` → `safety.report_resolved` với `outcome` `removed`/`actioned`/`no_violation` |
| P-D2 | D.9 HM-MODR-203 | 7 loại action | 14 loại ở 18.3.8 (thêm `ban`, `reject_content`, `close_comments`, `age_review_lock`, `revoke_sessions`, `pred_leaderboard_exclusion`, `set_audience_restriction`); `ban` có `pending_approval` |
| P-D2 | D.10 HM-AUTH-204 | [CẦN PHÊ DUYỆT, DEC-048] | Đã chốt: token `limited.suspended` |
| P-D2 | D.10 | Thời hạn kháng nghị ghi kèm `= 14` kể từ notice | `modr.appeal.window_days = 14` tính từ `delivered_at`; notice hoãn thì tính từ lúc giao |
| P-E | E.3.4 MODR-01 | "8 lý do §6.3" | Hai bước, 16 nhóm ở 18.3.1 (gồm `child_safety`, APR-002); bước chọn tin và đồng ý cho DM; người dưới 18 tuổi thấy `child_safety` đầu tiên |
| P-E | E.3.4 MODR-02 | `GET /moderation/notices/{id}` | `GET /me/moderation-notices/{id}` |
| P-E | E.3.4 MODR-04 | API `GET /me` | `GET /me/moderation-status`; thêm biến thể `age_review_lock` theo 22.9 (có lối vào luồng phụ huynh khi nhóm nghi ngờ dưới 16 tuổi) |
| P-E | E.3.4 MODR-05 | Hiệu ứng "theo Phụ lục C/J" | Danh sách hiệu ứng ở 18.5, gồm cooldown 48 giờ |
| P-E | E.3.9 ADM-03…05 | Đặc tả rút gọn | Hành vi và API ở 18.3.5, 18.6; màn ở 19_ADM; thêm ADM-15, ADM-16, ADM-17 |
| P-F | F.7 | `GET /me/reports` MVP "nếu Phụ lục E có màn" | Ngoài MVP |
| P-F | F.7 | Unblock bằng `POST /users/{id}/unblock` "§18.3"; PUT/DELETE block tự nhiên idempotent | `POST /users/{id}/block`, `POST /users/{id}/unblock`, idempotent tự nhiên |
| P-F | F.7 admin | `GET /admin/content/{type}/{id}` xem tin riêng trong `modr.context.messages_window = 20` tin quanh tin bị báo cáo | Chỉ `GET /admin/cases/{id}/evidence` (snapshot tin đính kèm có đồng ý); không API đọc hội thoại (DEC-047) |
| P-F | F.7 admin | Danh sách endpoint kiểm duyệt | Bảng admin 18.6 (thêm approve, premod, keyword, evidence, legal) |
| P-G | G.2, G.3 | Chỉ có DDL `moderation_actions`, `appeals` | Thêm `moderation_cases` (có `minor_involved`), `reports` (có `reporter_kind`, `reporter_guardian_id`), `report_evidence`, `case_minor_victims`, `user_strikes`, `moderation_notices`, `keyword_*`, `evidence_*`, `ban_evasion_hashes`, `legal.legal_requests`, `legal.legal_disclosures` (18.7) |
| P-G | G.3 `moderation_actions` | CHECK 7 `action_type`; `target_type` 5 giá trị; `status` 3 giá trị | 14 `action_type`; thêm `profile_field`; thêm `pending_approval`, `rejected`; cột `approved_by`, `legal_request_id`, `override_note`, `notice_deferred_until` |
| P-G | G.4 `follows_blocks` | `user_blocks(blocker_id, blocked_id)` | Thêm `id`, `removed_at`, unique partial khi đang hiệu lực |
| P-G | G.6 `block.changed` | Producer COMM | Producer MODR; `state` ∈ {`blocked`, `unblocked`} |
| P-G | G.6 `ai.answer_reported` | Consumer MODR | Không có consumer MODR (16_AI) |
| P-J | J.1 bảng mức | `modr.sla.s0_first_action_minutes` (P-B: 30) | 60 phút (DEC-021, ASM-280) |
| P-J | J.1 HM-MODR-507 | Tiêu chí "có minor liên quan", "lượt xem 1 giờ qua" | "Có `csam` hoặc `child_safety`" rồi `minor_involved` (APR-002, 18.3.15); bỏ lượt xem (ASM-285); thêm hàng `room_live` |
| P-J | J.1 bảng mức | Không có mức tối thiểu theo tuổi | Case `minor_involved` tối thiểu `modr.minor.min_case_severity = S1`, trừ hàng `premod` (DEC-021 APR-002, HM-MODR-527, ASM-380) |
| P-J | J.1 | DEC-021 ba phương án (a)(b)(c) | Ca 08:00–24:00, trực trọn trận có phòng, on-call 24/7 S0/S1/pháp lý; nhân sự tối thiểu beta (18.3.13) |
| P-J | J.2 | `csea` (sub `csam`, `grooming`, `sexualization`) | Nhóm `csam`, sub `material`, `grooming`, `sexualization` (S0) |
| P-J | J.2 | `underage_user` S2 | `suspected_age_misrepresentation` S1 (sub `younger`, `older`); `age_review_lock` nghĩa là "có thể thuộc nhóm tuổi nhỏ hơn" theo 22.9, không xóa tài khoản vì tuổi (APR-002, ASM-282) |
| P-J | J.2 | Không có nhóm an toàn trẻ em ngoài `csea` | Thêm `child_safety` (sub `grooming` S0, `contact_request`, `adult_content_to_minor`, `bullying` S1) (APR-002, 22.16) |
| P-J | J.3 | Danh sách từ khóa không có nhóm nội dung người lớn | Nhóm "Nội dung người lớn", action `adults_only` gắn `audience_restriction = adults_only` (22.7, HM-MODR-529) |
| P-J | J.3 | Match Room, DM không có lọc theo tuổi | Dòng 1a: tin phòng của người dưới 18 tuổi và DM, nhóm có thành viên dưới 18 tuổi bị từ chối khi khớp `hold` hoặc `adults_only` (22.5, ASM-383) |
| P-J | J.2 | `illegal_vn` "theo luật sư (S2)" | S2, sub `general`, `authority_request`; mọi vi phạm `illegal_vn` có `legal_violation = true` |
| P-J | J.3 HM-MODR-509 | ML (a)(b)(c) | MVP chỉ từ khóa, domain và báo cáo; phân loại văn bản [V1] (DEC-013) |
| P-J | J.3 | Nhóm SĐT, CCCD "nhắc tác giả trước khi đăng" | Ngoài MVP |
| P-J | J.3 HM-MODR-510 ER-1 | [CẦN PHÊ DUYỆT, DEC-021] | Bật ở MVP với 3 người, 7 ngày, 30 phút (ASM-281) |
| P-J | J.4 HM-MODR-511 | "Ảnh chờ kiểm tự động (hash, NSFW, malware)" giữ bài | Chỉ ảnh vùng giữ NSFW (`media.nsfw.hold_threshold = 0.60`) làm bài `pending_moderation`; ảnh đang xử lý tự động thuộc 12_COMM |
| P-J | J.4 HM-MODR-512 | Keys `modr.strike.ladder`, `modr.restrict.durations`, `modr.suspend.durations`, `modr.premod.min_active_strikes` không có giá trị | Giá trị ở 18.9 (`modr.restrict.durations_hours = 24, 72, 168`, `modr.suspend.durations_days = 1, 7, 30`) |
| P-J | J.4 | Bảng action thiếu khóa vi phạm pháp luật | Thêm LV-1 (X-12): 3 lần/30 ngày → khóa 30 ngày; vĩnh viễn sau 3 lần LV-1 hoặc xâm phạm an ninh quốc gia |
| P-J | J.4 HM-MODR-513 | Không báo với `hide_content` | Giữ; tác giả thấy banner, không notice (ASM-287) |
| P-J | J.4 HM-MODR-514 | "senior nếu S0/S1"; khôi phục CSAM khi "Safety Lead và luật sư duyệt" | Giữ; trong hệ thống là Safety Lead và Compliance Officer cùng duyệt sau khi có ý kiến luật sư |
| P-J | J.5 dòng Grooming | "Cắt hội thoại với minor" | Áp dụng (APR-002): S0; rule CG-1 cắt liên lạc giữa người lớn bị báo cáo và người dưới 18 tuổi ngay khi có báo cáo; moderator `suspend` ngay khi có dấu hiệu; xác nhận thì `ban`; bằng chứng legal hold (18.3.11, 18.3.15, 22.9 HM-MINR-603) |
| P-J | J.5 | Không có thông báo cho phụ huynh | SMS `guardian.child_safety_case` khi moderator xác nhận trẻ là nạn nhân của case S0/S1, không kèm chi tiết (22.3 HM-MINR-106, HM-MODR-531, ASM-384) |
| P-J | J.2 | Chưa quy định báo cáo của phụ huynh | Phụ huynh báo cáo từ Khu vực phụ huynh (22.4, HM-MODR-532) |
| P-J | J.5 dòng CSAM | `modr.csam.evidence_retention_days` "luật sư quyết định" | 730 ngày hoặc tới khi giải phóng legal hold (ASM-284, X-08) |
| P-J | J.6 | DEC-049 [CẦN PHÊ DUYỆT] | Không tích xanh ở MVP (DEC-049) |
| P-J | J.7 | Bảng role × hành động kiểm duyệt | Định nghĩa role ở 19_ADM; permission kiểm duyệt theo 18.12; Compliance Officer không xem DM ngoài snapshot và gói disclosure hợp lệ |
| P-J | J.7 chú thích (6) | Xem tin bị báo cáo ± `modr.dm_context.messages` tin | Chỉ tin người báo cáo đính kèm (DEC-047) |
| P-J | J.7 chú thích (8), (9) | Xem email | Không có email ở MVP; PII theo 19_ADM |
| P-J | J.10 AC-MODR-54 | "deadline đúng J.1" | Deadline theo 18.3.5 (S0 = 60 phút) |
| P-J | J.11 ASM-021 | Chờ duyệt | Đã chốt trong 18.3.13 |
| P-B | `modr.sla.s0_first_action_minutes` | 30 | 60 |
| P-B | `modr.premod.account_age_days` | 7 ngày hoặc từng vi phạm | Bỏ; dùng `modr.premod.new_account_hours = 72` và `modr.premod.min_active_strikes = 1` |
| P-B | `modr.context.messages_window`, alias `modr.dm_context.messages` | 20 tin quanh tin bị báo cáo | Bỏ; chỉ tin đính kèm, tối đa 1 + `chat.report.max_attached_messages = 20` |
| P-B | `modr.zero_tolerance.review_hours` | Giá trị hỏng "csea" | 24 |
| P-B | `modr.csam.evidence_retention_days` | "Luật sư quyết định" | 730 |
| P-B | `modr.sla.s1…s3`, `modr.appeal.*`, `modr.emergency_autohide.*`, `modr.ban_evasion.hash_retention_days`, `modr.illegal_content.user_complaint_deadline_hours`, `modr.action_log.retention_days` | Nhãn CẦN PHÊ DUYỆT | Đã chốt với giá trị ở 18.9 |
| P-B | `modr.*` | Thiếu khóa | Thêm các khóa "(mới)" ở 18.9 |
| P-M | M.13.1 | Kỳ vọng mặc định, nhãn [CẦN PHÊ DUYỆT] | Theo ma trận 18.3.3; TC-MODR-101…112 |
| P-M | M.13.1 dòng Presence, typing | Không phát giữa A và B | Không áp dụng (MVP không có presence, typing) |
| P-M | M.14 AC-MODR-01 | "lifecycle đầy đủ: Phụ lục an toàn" | Vòng đời ở 18.4; AC-MODR-01 ở 18.11 |
| P-N3 | Dòng safety | `safety.moderation`, `safety.appeal`, `safety.report_update` | `safety.moderation_notice`, `safety.appeal_decided`, `safety.report_resolved`, `safety.premod_overdue` (17_NOTI) |
| P-K | HM-LEGAL-004, K-VN-07 | Hàng đợi pháp lý đề xuất; khóa tạm 07–30 ngày | Quy trình 18.3.12 với 5 khóa `modr.legal_request.*`; khóa theo LV-1 (X-12) |
| P-K | HM-LEGAL-005 | [ĐỀ XUẤT MẶC ĐỊNH] | Đã chốt: `illegal_vn`, hạn 48 giờ |
| P-A1 | A.3 dòng 17 | AC 17 gắn chương COMM | AC-COMM-02 giữ ID, do 18_MODR sở hữu |
| §6.3 (v2.0) | Moderation | 8 lý do báo cáo; "rule an toàn khẩn cấp đã được phê duyệt" chưa định nghĩa | 16 nhóm (18.3.1); rule CSAM-1, CG-1, ER-1, KW-1, KW-2, LV-1 (18.3.6) |
| §16.2 (v2.0) | Report queue | "filter severity/type/age" | "age" là tuổi case (thời gian chờ), không phải tuổi người dùng; lọc theo người dưới 18 tuổi dùng bộ lọc riêng `minor_involved` |
| P-B | `safety.support_resources` | Không có phân loại đối tượng | Thêm trường `audience` ∈ {`all`, `minor`}; bắt buộc có mục `minor` trước closed beta (18.3.11) |
| P-B | `modr.*` | Không có khóa theo tuổi | Thêm `modr.minor.min_case_severity = S1` (18.9) |
