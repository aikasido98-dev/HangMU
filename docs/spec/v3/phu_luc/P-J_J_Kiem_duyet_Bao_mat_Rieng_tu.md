# P-J · Phụ lục J — Kiểm duyệt, an toàn, phân quyền admin, bảo mật, quyền riêng tư

> Phụ lục chi tiết P-J của Hang MU Master Specification v3.1 (kế thừa gói v2.1). Đặc tả chính (chương 00–41) thắng khi có chỗ lệch. Mọi nhãn [CẦN PHÊ DUYỆT] và [ĐỀ XUẤT MẶC ĐỊNH] cũ đã được giải quyết ở chương 02 (APR-001): nội dung không nằm trong bảng "Ghi đè v3.1" dưới đây là ĐÃ CHỐT; phương án nào khác với quyết định ở 02 thì không dùng; giá trị tham số cuối cùng nằm ở 40_Phu_luc_Cau_hinh. Số mục là số riêng của phụ lục này.

## Ghi đè v3.1

| Mục | Bị thay thế | Quy định v3.0 | Chương |
| --- | --- | --- | --- |
| J.4, J.7 | Xác minh tuổi "Mức 2" cho 16–17 | Không dùng; nghi khai sai tuổi theo 22.9 | 10 |
| J.8 HM-SEC-509 | `media.nsfw.review_threshold`; `media.image.max_bytes`; ngưỡng "hiệu chỉnh theo model" | `media.nsfw.hold_threshold = 0.60`, `media.nsfw.block_threshold = 0.90` (max của hai mô hình DEC-017); `upload.limits.<purpose>.max_bytes`; cấm thêm ảnh động, HEIC phía server | 12 |
| J.4 bảng action `room_mute` | `room.moderator_mute.durations` không giá trị | `10, 30, 60, until_readonly` phút | 13 |
| J.5 dòng Grooming | "cắt hội thoại với minor" | Người lớn tìm cách tiếp cận trẻ em: S0, khóa ngay, giữ bằng chứng (22 HM-MINR-603, 18_MODR); QT-14 đã chặn mọi tin nhắn giữa người lớn và người dưới 16 tuổi, và giữa người lớn với `16_17` khi chưa theo dõi lẫn nhau | 13 |
| J.7 chú thích (6) | Xem tin được báo cáo ± `modr.dm_context.messages` tin | Chỉ tin người báo cáo đính kèm (QT-09) | 13 |
| J.9 dòng Tin nhắn 1:1, nhóm và Tin Match Room | Cách xóa [CẦN PHÊ DUYỆT] | DM, nhóm không tự xóa; xóa tài khoản → `erased`; phòng xóa cứng 30 ngày sau `locked_at` | 13 |
| §J.9 dòng "Hồ sơ, push token…" | "Suốt thời gian dùng" | Token theo 17.3.5 (`stale` sau 60 ngày, hàng `disabled` xóa sau 30 ngày); thông báo 90 ngày, delivery 30 ngày (17.7) | 17 |
| J.1 bảng mức | `modr.sla.s0_first_action_minutes` (P-B: 30) | 60 phút (DEC-021, ASM-280) | 18 |
| J.1 HM-MODR-507 | Tiêu chí "có minor liên quan", "lượt xem 1 giờ qua" | "Có `csam` hoặc `child_safety`" rồi `minor_involved` (APR-002, 18.3.15); bỏ lượt xem (ASM-285); thêm hàng `room_live` | 18 |
| J.1 bảng mức | Không có mức tối thiểu theo tuổi | Case `minor_involved` tối thiểu `modr.minor.min_case_severity = S1`, trừ hàng `premod` (DEC-021 APR-002, HM-MODR-527, ASM-380) | 18 |
| J.1 | DEC-021 ba phương án (a)(b)(c) | Ca 08:00–24:00, trực trọn trận có phòng, on-call 24/7 S0/S1/pháp lý; nhân sự tối thiểu beta (18.3.13) | 18 |
| J.2 | `csea` (sub `csam`, `grooming`, `sexualization`) | Nhóm `csam`, sub `material`, `grooming`, `sexualization` (S0) | 18 |
| J.2 | `underage_user` S2 | `suspected_age_misrepresentation` S1 (sub `younger`, `older`); `age_review_lock` nghĩa là "có thể thuộc nhóm tuổi nhỏ hơn" theo 22.9, không xóa tài khoản vì tuổi (APR-002, ASM-282) | 18 |
| J.2 | Không có nhóm an toàn trẻ em ngoài `csea` | Thêm `child_safety` (sub `grooming` S0, `contact_request`, `adult_content_to_minor`, `bullying` S1) (APR-002, 22.16) | 18 |
| J.3 | Danh sách từ khóa không có nhóm nội dung người lớn | Nhóm "Nội dung người lớn", action `adults_only` gắn `audience_restriction = adults_only` (22.7, HM-MODR-529) | 18 |
| J.3 | Match Room, DM không có lọc theo tuổi | Dòng 1a: tin phòng của người dưới 18 tuổi và DM, nhóm có thành viên dưới 18 tuổi bị từ chối khi khớp `hold` hoặc `adults_only` (22.5, ASM-383) | 18 |
| J.2 | `illegal_vn` "theo luật sư (S2)" | S2, sub `general`, `authority_request`; mọi vi phạm `illegal_vn` có `legal_violation = true` | 18 |
| J.3 HM-MODR-509 | ML (a)(b)(c) | MVP chỉ từ khóa, domain và báo cáo; phân loại văn bản [V1] (DEC-013) | 18 |
| J.3 | Nhóm SĐT, CCCD "nhắc tác giả trước khi đăng" | Ngoài MVP | 18 |
| J.3 HM-MODR-510 ER-1 | [CẦN PHÊ DUYỆT, DEC-021] | Bật ở MVP với 3 người, 7 ngày, 30 phút (ASM-281) | 18 |
| J.4 HM-MODR-511 | "Ảnh chờ kiểm tự động (hash, NSFW, malware)" giữ bài | Chỉ ảnh vùng giữ NSFW (`media.nsfw.hold_threshold = 0.60`) làm bài `pending_moderation`; ảnh đang xử lý tự động thuộc 12_COMM | 18 |
| J.4 HM-MODR-512 | Keys `modr.strike.ladder`, `modr.restrict.durations`, `modr.suspend.durations`, `modr.premod.min_active_strikes` không có giá trị | Giá trị ở 18.9 (`modr.restrict.durations_hours = 24, 72, 168`, `modr.suspend.durations_days = 1, 7, 30`) | 18 |
| J.4 | Bảng action thiếu khóa vi phạm pháp luật | Thêm LV-1 (X-12): 3 lần/30 ngày → khóa 30 ngày; vĩnh viễn sau 3 lần LV-1 hoặc xâm phạm an ninh quốc gia | 18 |
| J.4 HM-MODR-513 | Không báo với `hide_content` | Giữ; tác giả thấy banner, không notice (ASM-287) | 18 |
| J.4 HM-MODR-514 | "senior nếu S0/S1"; khôi phục CSAM khi "Safety Lead và luật sư duyệt" | Giữ; trong hệ thống là Safety Lead và Compliance Officer cùng duyệt sau khi có ý kiến luật sư | 18 |
| J.5 dòng Grooming | "Cắt hội thoại với minor" | Áp dụng (APR-002): S0; rule CG-1 cắt liên lạc giữa người lớn bị báo cáo và người dưới 18 tuổi ngay khi có báo cáo; moderator `suspend` ngay khi có dấu hiệu; xác nhận thì `ban`; bằng chứng legal hold (18.3.11, 18.3.15, 22.9 HM-MINR-603) | 18 |
| J.5 | Không có thông báo cho phụ huynh | SMS `guardian.child_safety_case` khi moderator xác nhận trẻ là nạn nhân của case S0/S1, không kèm chi tiết (22.3 HM-MINR-106, HM-MODR-531, ASM-384) | 18 |
| J.2 | Chưa quy định báo cáo của phụ huynh | Phụ huynh báo cáo từ Khu vực phụ huynh (22.4, HM-MODR-532) | 18 |
| J.5 dòng CSAM | `modr.csam.evidence_retention_days` "luật sư quyết định" | 730 ngày hoặc tới khi giải phóng legal hold (ASM-284, X-08) | 18 |
| J.6 | DEC-049 [CẦN PHÊ DUYỆT] | Không tích xanh ở MVP (DEC-049) | 18 |
| J.7 | Bảng role × hành động kiểm duyệt | Định nghĩa role ở 19_ADM; permission kiểm duyệt theo 18.12; Compliance Officer không xem DM ngoài snapshot và gói disclosure hợp lệ | 18 |
| J.7 chú thích (6) | Xem tin bị báo cáo ± `modr.dm_context.messages` tin | Chỉ tin người báo cáo đính kèm (DEC-047) | 18 |
| J.7 chú thích (8), (9) | Xem email | Không có email ở MVP; PII theo 19_ADM | 18 |
| J.10 AC-MODR-54 | "deadline đúng J.1" | Deadline theo 18.3.5 (S0 = 60 phút) | 18 |
| J.11 ASM-021 | Chờ duyệt | Đã chốt trong 18.3.13 | 18 |
| J.4, J.7 xác minh tuổi Mức 2 ở phía admin | Xác minh tuổi bằng giấy tờ; quy tắc riêng cho 16–17 tuổi; xóa tài khoản xác định dưới 18 tuổi | Mọi lứa tuổi (APR-002, 22). Không dùng ảnh giấy tờ; xem xét tuổi theo 22 §22.9 và R9; sửa ngày sinh theo HM-MINR-003 và R3 | 19 |
| J.7 quyền xem dữ liệu người dùng | Không phân biệt người lớn và trẻ em | D9: vai trò hỗ trợ chỉ thấy `age_band`; chỉ CO bật xem dữ liệu của trẻ và phụ huynh, có audit; quyền `minr.guardian.*` (19.3.2) | 19 |
| J.7 HM-ADM-501 (danh sách vai trò) | SA, CMod (`senior`), CMgr, Sup, Fin, Ana, CO | 8 vai trò 19.3.2: `super_admin`, `safety_lead` (thay CMod senior), `moderator`, `compliance_officer`, `content_editor` (thay CMgr), `match_operator`, `analyst`, `tech_ops`. Bỏ Support (chia cho SL, MOD) và Finance Operator (V1) | 19 |
| J.7 bảng hành động | Ma trận hành động × vai trò và chú thích (1)–(19) | Ma trận permission 19.3.2. CMgr theo nhóm/Fan Squad bỏ (Fan Squad V1); "Điều chỉnh số dư, hoàn tiền" bỏ (V1); "Xuất dữ liệu" của Ana bỏ (analyst chỉ số gộp, không xuất); "Xem audit log" theo phạm vi vai trò ở 19.3.2 | 19 |
| J.7 chú thích (6), (7) và dòng "Xem nội dung DM" | Xem tin được báo cáo ± `modr.dm_context.messages` tin; CO xem DM theo yêu cầu pháp lý four-eyes | Chỉ snapshot tin người báo cáo đính kèm (DEC-047, 13_CHAT QT-09); không API đọc hội thoại; cung cấp cho cơ quan có thẩm quyền qua approval `legal_disclosure` theo 18_MODR | 19 |
| J.7 chú thích (8), (9), (10) | Support thấy email/SĐT che một phần; Fin thấy giao dịch; có email | Không có email người dùng (DEC-001); che và bật xem theo D1–D2; SL bật xem số điện thoại, CO mọi trường khi gắn yêu cầu pháp lý hoặc DSR | 19 |
| J.7 HM-ADM-502 MFA | WebAuthn cho SA, CO, CMod senior, Fin; TOTP cho vai trò khác | WebAuthn khóa FIDO2 phần cứng có UV cho mọi vai trò; không TOTP, không SMS, không mật khẩu | 19 |
| J.7 HM-ADM-502 SSO | "SSO OIDC nếu có IdP doanh nghiệp (ASM-019)" | Không SSO ở MVP (ASM-290, CR-290) | 19 |
| J.7 HM-ADM-502 mạng | "VPN/ZTNA hoặc IP allowlist `adm.network.allowlist`" | VPN doanh nghiệp + IP allowlist ở ingress; ngoài danh sách trả 404 (S3) | 19 |
| J.7 HM-ADM-502 four-eyes | Danh sách gồm "xem DM ngoài phạm vi report", "điều chỉnh số dư trên ngưỡng", "xuất hàng loạt" | Loại approval ở 19.3.3; không có xem DM ngoài báo cáo, không điều chỉnh số dư, không xuất hàng loạt ở MVP | 19 |
| J.7 HM-ADM-502 break-glass | Mở cần hai người, không nói ai | Approval `break_glass` (SA, SL, CO duyệt, khác người yêu cầu), hạn yêu cầu 30 phút, mở 60 phút (S14) | 19 |
| J.9 HM-PRIV-509 | "dữ liệu của minor truy cập như C4"; tin nhắn khi xóa có hai phương án | Dữ liệu người dưới 18 tuổi truy cập ở mức C4 (HM-PRIV-518); tin nhắn: xóa nội dung, người kia thấy "Tin nhắn đã bị xóa"; dữ liệu hành vi xếp C4 | 20 |
| J.9 HM-PRIV-510 | Thu hồi token Sign in with Apple, rút khỏi pool | Không có đăng nhập Apple và pool ở MVP | 20 |
| J.4, J.7 | Xác minh tuổi Mức 2 | Không dùng; 22.9 | 22 |

---


Phụ lục này chuyển nguyên tắc an toàn của v2.0 (§6.3, §16, §20) thành quy trình và tham số kiểm thử được cho kiểm duyệt, ứng phó khẩn cấp, chính sách bóng đá, phân quyền admin, bảo mật và quyền riêng tư; mọi con số là đề xuất chờ PO duyệt, mọi điểm pháp lý cần luật sư xác nhận.

#### J.1. Mức độ, SLA, hàng đợi [ĐÃ CHỐT; SLA S0 theo DEC-021]

HM-MODR-506 — SLA tính tới hành động đầu tiên (ẩn, gỡ, restrict hoặc kết luận không vi phạm); mức của từng reason code ở J.2.

| Mức | Định nghĩa | SLA |
|---|---|---|
| S0 | Nguy hiểm tính mạng hoặc trẻ em đang bị xâm hại | `modr.sla.s0_first_action_minutes`, 24/7 |
| S1 | Nguy cơ cao cho người thật hoặc tiền | `modr.sla.s1_first_action_hours` |
| S2 | Vi phạm rõ, ảnh hưởng cá nhân | `modr.sla.s2_first_action_hours` (không vượt 24 giờ của K-VN-07) |
| S3 | Vi phạm nhẹ hoặc cần thẩm định | `modr.sla.s3_first_action_hours` |

- HM-MODR-507: report cùng đối tượng gộp một case (§6.3), đếm reporter khác nhau. Thứ tự: mức S → có minor liên quan → thời gian chờ/SLA → số reporter → Match Room đang live → lượt xem 1 giờ qua. Nhận case khóa `modr.case.lock_minutes` (ADM-04). Tới `modr.sla.alert_pct`% SLA báo trưởng ca; quá SLA S0/S1 page on-call. Yêu cầu của cơ quan có thẩm quyền đi hàng đợi pháp lý HM-LEGAL-004.
- DEC-021 [ĐÃ CHỐT theo 02] độ phủ: (a) đội nội bộ 24/7; (b) khuyến nghị cho beta: ca trong ngày + on-call 24/7 cho S0, S1, yêu cầu pháp lý; (c) thuê ngoài (thêm hồ sơ chuyển dữ liệu, kiểm soát chất lượng). Phạm vi "trực 24/7" của K-VN-08: cần luật sư xác nhận trước launch.

#### J.2. Reason code [ĐÃ CHỐT; mở rộng §6.3, HM-LEGAL-005]

HM-MODR-508: MODR-01 chọn hai bước (nhóm → chi tiết tùy chọn) thay danh sách 8 lý do; sub-code do moderator gắn.

| Code — nhãn cho reporter | Sub-code (mức) |
|---|---|
| `spam` — Spam, quảng cáo | commercial, flood (S3) |
| `scam` — Lừa đảo | phishing, betting (nhà cái, bán "soi kèo"), ticket_merch, fake_giveaway (S1) |
| `harassment` — Quấy rối, bắt nạt | user, player_official — cầu thủ, HLV, trọng tài (S2); brigading (S1) |
| `hate` — Thù ghét, phân biệt đối xử | racism, religion, gender_lgbt, region (vùng miền), disability, tragedy (S2; nhắm người cụ thể hoặc chiến dịch: S1) |
| `violence` — Bạo lực, đe dọa | threat_credible (S0), terror_extremism (S1), graphic (S2) |
| `self_harm` — Tự hại, tự tử | imminent (S0), discussion (S2, không phạt), promotion (S1) |
| `sexual_content` — Nội dung tình dục | adult (S2), non_consensual (S1) |
| `csea` — Xâm hại tình dục trẻ em | csam, grooming, sexualization (S0) |
| `doxxing` — Lộ thông tin cá nhân | contact, address, id_document (S1) |
| `impersonation` — Mạo danh | player_club, journalist, user (S2); staff (S1) |
| `misinformation` — Tin sai sự thật | fake_transfer, fake_quote, match_data (S3) |
| `copyright` — Bản quyền | piracy_link — link xem lậu (S2); media (S3) |
| `illegal_vn` — Vi phạm pháp luật Việt Nam | theo luật sư (S2) |
| `underage_user` — Người dùng dưới tuổi quy định | S2 |
| `other` — Khác | S3 |

#### J.3. Kiểm duyệt tự động [ĐÃ CHỐT]

HM-MODR-509 — danh sách từ khóa tiếng Việt ở ADM-08 (version; đề xuất → duyệt → áp dụng; audit):
- Chuẩn hóa: NFC → chữ thường → bỏ zero-width, bidi → gộp ký tự lặp → bỏ ký tự chèn giữa chữ (chấm, cách, gạch) → ánh xạ leet/teencode (0→o, 1→i, 3→e, 4→a, @→a, $→s…).
- Khớp theo âm tiết, không theo chuỗi con. Token có dấu chỉ so với dạng có dấu; token không dấu mới so với dạng bỏ dấu (đ→d), vì nhiều từ thường và từ tục chỉ khác dấu.
- Mỗi mục có action `reject` (từ chối khi gửi, nêu lý do), `hold` (pending_moderation, case S2), `flag` (vẫn đăng, case S3) hoặc `mask` (hiện ***), kèm ngoại lệ.
- Danh sách ban đầu do Safety Lead người Việt soạn, kiểm bằng bộ mẫu dương/âm; AI không tự sinh. Nhóm: tục tĩu (mask); miệt thị, racism (hold); đe dọa (hold, S1); tự hại (không phạt, hiện tài nguyên J.5); lừa đảo, cá cược, xem lậu (reject link); SĐT, số CCCD trong bài công khai (nhắc tác giả trước khi đăng).
- ML (không bắt buộc MVP): (a) khuyến nghị cho beta: chỉ từ khóa + report; (b) API phân loại bên thứ ba: kiểm chất lượng tiếng Việt, vào sổ nhà cung cấp, DPIA; (c) mô hình tự host: chi phí vận hành. NSFW classifier cho ảnh bắt buộc nếu bật ảnh (HM-SEC-509).

HM-MODR-510 — tự động không cần người chỉ gồm các "rule an toàn khẩn cấp" sau (§6.3): (1) hash CSAM khớp → chặn upload, bảo toàn, case S0; (2) từ khóa `reject`/`hold` trước khi đăng; (3) rate limit HM-SEC-501; (4) ER-1 [ĐÃ CHỐT theo 02, DEC-021]: ≥ `modr.emergency_autohide.min_unique_reporters` reporter khác nhau có tài khoản ≥ `modr.emergency_autohide.reporter_min_account_age_days` ngày tuổi báo `csea` hoặc `violence` cùng nội dung trong `modr.emergency_autohide.window_minutes` → ẩn tạm, case S0. Không gỡ vĩnh viễn hay phạt chỉ vì report.

#### J.4. Pre-moderation, strike, action, kháng nghị, thông báo [ĐÃ CHỐT]

- HM-MODR-511 (chi tiết hóa DEC-020): mặc định post-moderation. Giữ `pending_moderation` khi: tài khoản mới đăng bài có link hoặc ảnh; khớp `hold`; tác giả có ≥ `modr.premod.min_active_strikes` strike còn hiệu lực; ảnh chờ kiểm tự động (hash, NSFW, malware; đạt thì không cần người). Match Room, DM không pre-moderation.
- HM-MODR-512: vi phạm đã xác nhận cộng S3 = 1, S2 = 2, S1 = 3 strike; hết hạn sau `modr.strike.expiry_days` (strike S1: `modr.strike.severe_expiry_days`). Hệ thống gợi ý theo `modr.strike.ladder`; moderator làm khác phải ghi lý do.

| Tổng strike còn hiệu lực | 1 | 2 | 3 | 4 | 5 | ≥ 6 |
|---|---|---|---|---|---|---|
| Gợi ý | warn | restrict 24 giờ | restrict 7 ngày | suspend 7 ngày | suspend 30 ngày | ban, người duyệt thứ hai |

Ban ngay, senior duyệt lại trong `modr.zero_tolerance.review_hours`: csea, violence.threat_credible, violence.terror_extremism, lừa đảo có tổ chức, lách ban, bot spam.

HM-MODR-513 — mọi action ghi actor, role, target, reason code, ghi chú, thời hạn, case_id, request_id (§6.3, AC-ADM-02); báo user và cho kháng nghị, trừ hide_content, room_mute, close_comments, revoke_sessions.

| Action | Hiệu lực | Thời hạn |
|---|---|---|
| hide_content | Ẩn với mọi người trừ tác giả ("Đang được xem xét") | Tới khi đóng case |
| remove_content | Gỡ; bằng chứng giữ theo J.9 | Vĩnh viễn |
| warn | Thông báo + strike | — |
| restrict | `scopes[]` theo HM-MODR-505 | `modr.restrict.durations` |
| suspend | Theo D.1 | `modr.suspend.durations` |
| ban | Suspend vĩnh viễn; nội dung công khai chuyển ẩn | Vĩnh viễn |
| room_mute | Không gửi trong một Match Room/nhóm (§7.3) | `room.moderator_mute.durations` |
| close_comments | Đóng bình luận một bài (§6.2 "post còn mở comment") | Tới khi mở |
| age_review_lock | HM-AUTH-506 | `auth.age_review.deadline_days` |
| revoke_sessions | Biện pháp bảo mật, không phạt | — |
| restore | Đảo action, xóa strike liên quan | — |

- HM-MODR-514 kháng nghị: với remove, warn, restrict, suspend, ban, age_review_lock, rejected; trong `modr.appeal.window_days`; một lần mỗi quyết định; người xử lý khác người quyết định gốc (senior nếu S0/S1); SLA `modr.appeal.sla_hours`, action cấp tài khoản `modr.appeal.account_sla_hours`; kết quả giữ nguyên, đảo hoặc giảm nhẹ. CSAM khớp hash vẫn kháng nghị được (hash có thể nhầm), nội dung chỉ khôi phục khi Safety Lead và luật sư duyệt.
- HM-MODR-515 thông báo (MODR-02; nhóm Safety §15; bắt buộc trong app): trích đoạn, action, lý do (reason code → copy E.7), thời hạn, số strike và bước kế tiếp, nút kháng nghị kèm hạn; không nêu reporter, ghi chú nội bộ, cách phát hiện. `csea` chỉ ghi "vi phạm nghiêm trọng Tiêu chuẩn cộng đồng"; chỉ hoãn thông báo khi có yêu cầu hợp lệ của cơ quan có thẩm quyền, có audit. Reporter nhận "đã gỡ" hoặc "không vi phạm", không nêu hình phạt tài khoản.

#### J.5. Quy trình khẩn cấp [ĐÃ CHỐT; nghĩa vụ báo cáo cần luật sư xác nhận]

HM-MODR-516:

| Tình huống | Trong SLA S0 | Bằng chứng, báo ra ngoài |
|---|---|---|
| CSAM (hash khớp, `csea.csam`) | Chặn/gỡ, ban, thu hồi session, legal hold chặn xóa tài khoản; moderator xem bản làm mờ, bật từng ảnh | Bản gốc + metadata trong kho mã hóa riêng, mở cần hai người (Safety Lead, Compliance Officer), giữ `modr.csam.evidence_retention_days`; cấm tải về máy, đính kèm ticket, gửi LLM hay vendor ngoài dịch vụ hash. Báo cơ quan công an có thẩm quyền theo quy trình luật sư soạn trước beta; kênh quốc tế (ví dụ NCMEC, IWF) chỉ khi luật sư xác nhận |
| Grooming | Restrict người lớn (message, group_invite), cắt hội thoại với minor | Hội thoại trong phạm vi report; báo như trên nếu có dấu hiệu tội phạm |
| Đe dọa cụ thể (người, địa điểm, buổi xem trận) | Gỡ, suspend, thu hồi session | Nội dung, IP, phiên; Safety Lead quyết định báo công an, ghi lý do |
| Tự hại tức thời | Hiện màn tài nguyên hỗ trợ; ẩn nội dung với người khác; không strike | Liên hệ dịch vụ khẩn cấp chỉ khi nguy cơ tức thời và nhận diện được; cơ sở chia sẻ dữ liệu cần luật sư xác nhận |
| Tấn công phối hợp vào phòng/bài | Slow mode, close_comments, room_mute hàng loạt | Danh sách tài khoản |

Đường dây hỗ trợ (sức khỏe tâm thần, bảo vệ trẻ em) do Safety Lead xác minh trước beta, lưu ở `safety.support_resources`; AI không tự điền số. Moderator xem nội dung nặng có luân phiên, giới hạn thời lượng. Rò rỉ dữ liệu: runbook OPS (K-VN-16).

#### J.6. Chính sách bóng đá [ĐÃ CHỐT; đưa vào Tiêu chuẩn cộng đồng, luật sư rà]

HM-MODR-517:

| Chủ đề | Được phép | Vi phạm |
|---|---|---|
| Cầu thủ, HLV, trọng tài | Phê bình chuyên môn, kể cả gay gắt | Lăng mạ theo chủng tộc, màu da, quốc tịch, tôn giáo, giới, khuyết tật; emoji miệt thị; đe dọa; kêu gọi quấy rối tài khoản thật của họ, gia đình |
| Fan đối thủ | Trêu chọc, chế ảnh không miệt thị | Phi nhân hóa, miệt thị vùng miền/quốc gia; chế giễu thảm kịch (Munich 1958, Hillsborough, cái chết của cầu thủ); brigading |
| Tin chuyển nhượng | Tin đồn có nguồn hoặc ghi rõ "tin đồn" | Trích dẫn, ảnh chụp màn hình, thông báo "chính thức" bịa gắn nhà báo/CLB; MVP không có nhãn kiểm chứng (CR-016) |
| Mạo danh | Parody ghi rõ "fan/parody" ở nickname và bio | Giả cầu thủ, CLB, nhà báo, nhân sự Hang MU; nickname khớp `prof.nickname.reserved` sau chuẩn hóa confusable |
| Cá cược, xem lậu | Bàn tỷ lệ chung | Quảng cáo nhà cái, bán "soi kèo", link xem lậu; domain vào danh sách chặn |

Tài khoản xác minh: không có trong tài liệu. DEC-049 [ĐÃ CHỐT theo 02] khuyến nghị MVP không có tick, chống mạo danh bằng tên dành riêng + report; tick (nếu có) không bán, không tự cấp (như §0.2 #7). CR-015 (chưa duyệt): nhãn hệ thống "Nhân sự Hang MU".

#### J.7. Phân quyền admin [ĐÃ CHỐT; cụ thể hóa §16.1, kiểm bằng AC-ADM-01]

HM-ADM-501 — SA Super Admin; CMod Content Moderator (thuộc tính ABAC `senior` do SA gán, four-eyes); CMgr Community Manager; Sup Support; Fin Finance Operator; Ana Analyst; CO Compliance Officer (HM-LEGAL-004). Role không có trong dòng = không được.

| Hành động | Được | Có điều kiện |
|---|---|---|
| Xem queue, case | CMod | CMgr (1), Sup (2), CO (3) |
| Xem danh tính reporter | — | CMod (4), CO (3) |
| Ẩn, gỡ nội dung; warn; restrict; room_mute | CMod | CMgr (1); CO (3) chỉ ẩn, gỡ |
| Suspend ≤ 30 ngày | CMod | CO (3) |
| Ban, unsuspend, xóa strike | — | CMod senior (5) |
| Xem nội dung DM | — | CMod (6), CO (7) |
| Xem PII (email, SĐT, ngày sinh, IP) | — | CMod (8), Sup (9), Fin (10), CO (3) |
| Thu hồi session | CMod | Sup (11), SA (12) |
| Điều chỉnh số dư, hoàn tiền (V1) | — | Fin (13) |
| Cấu hình, flag, từ khóa | — | SA (14), CMod senior (15) |
| Quản lý vai trò | — | SA (16) |
| Xuất dữ liệu | — | Ana (17), CO (18) |
| Xem audit log | SA, CO | CMod (19) |

(1) nhóm, Fan Squad, phòng được phân công; restrict ≤ 24 giờ. (2) trạng thái case của user đang hỗ trợ, không nội dung. (3) trong hồ sơ yêu cầu pháp lý. (4) che mặc định, bật cần lý do (ví dụ reporter là nạn nhân DM). (5) ban cần người duyệt thứ hai. (6) tin được báo cáo ± `modr.dm_context.messages` tin cùng hội thoại, nhập lý do, hết quyền khi đóng case (DEC-047). (7) yêu cầu pháp lý hợp lệ, four-eyes. (8) chỉ `age_band`, tuổi tài khoản. (9) email/SĐT che một phần, bật đầy đủ cần lý do. (10) giao dịch, không ngày sinh. (11) theo yêu cầu chủ tài khoản đã xác minh. (12) sự cố bảo mật, qua break-glass. (13) lý do bắt buộc, dual approval trên ngưỡng §13.4; IAP hoàn qua Apple/Google. (14) đề xuất hoặc duyệt, không cả hai cho một thay đổi. (15) đề xuất danh sách từ khóa. (16) four-eyes, không tự cấp (§0.2 #7). (17) aggregate/ẩn danh. (18) DSR hoặc yêu cầu pháp lý, four-eyes. (19) case của mình. Mọi lần bật xem ghi audit (lý do, phạm vi, thời hạn); không role nào sửa/xóa audit.

HM-ADM-502 — xác thực admin:
- Tài khoản nhân sự riêng; MFA bắt buộc (AC-ADM-03): WebAuthn/passkey cho SA, CO, CMod senior, Fin; TOTP cho role khác; không SMS.
- SSO OIDC nếu có IdP doanh nghiệp (ASM-019); thu hồi quyền khi nghỉ việc trong `adm.offboarding.revoke_hours`.
- Portal chỉ qua VPN/ZTNA hoặc IP allowlist `adm.network.allowlist`.
- Session idle `adm.session.idle_timeout_minutes`, tối đa `adm.session.max_hours`; step-up khi lần xác thực cuối quá `adm.stepup.max_age_minutes` trước thao tác bật xem PII/DM, ban, đổi role, xuất dữ liệu, sửa cấu hình.
- Break-glass (§20): tài khoản niêm phong, mở cần hai người, báo ngay mọi SA và CO, hết hạn sau `adm.break_glass.ttl_minutes`, rà soát trong `adm.break_glass.review_business_days` ngày làm việc.
- Four-eyes: ban, cấp role, xuất hàng loạt, xem DM ngoài phạm vi report, đổi flag an toàn/doanh thu (HM-LEGAL-001), điều chỉnh số dư trên ngưỡng, khôi phục tài khoản bị ban vì csea, break-glass. Rà soát quyền mỗi `adm.access_review.interval_days`.

#### J.8. Bảo mật [ĐÃ CHỐT trừ ô ghi khác]

| ID | Chủ đề | Yêu cầu |
|---|---|---|
| HM-SEC-502 | Mật khẩu (nếu DEC-001 dùng) | `auth.password.min_length`–`auth.password.max_length` ký tự, nhận mọi ký tự Unicode; không quy tắc thành phần, không hết hạn định kỳ (tinh thần NIST SP 800-63B, đối chiếu bản hiện hành); chặn mật khẩu phổ biến/đã lộ và chứa nickname/email. Argon2id ≥ `auth.password.argon2id_min` (mức tối thiểu OWASP), tinh chỉnh tới ≈ `auth.password.hash_target_ms`; nếu bcrypt: cost `auth.password.bcrypt_cost`; rehash khi đổi tham số |
| HM-SEC-503 | OTP | `auth.otp.length` số; TTL `auth.otp.ttl_seconds`; sai `auth.otp.max_attempts` lần thì hủy; gửi lại sau `auth.otp.resend_cooldown_seconds`; ≤ `auth.otp.max_sends_per_hour`/giờ, `auth.otp.max_sends_per_day`/ngày mỗi định danh, cộng giới hạn IP/thiết bị; lưu HMAC, dùng một lần, gắn mục đích và định danh; chống SMS pumping: chỉ +84 trừ khi DEC-001 khác, cảnh báo khi SMS/giờ > `auth.otp.sms_volume_alert_multiplier` × trung bình 7 ngày |
| HM-SEC-504 | Enumeration, đăng nhập sai | Cùng status, body, thời gian đáp (AC-AUTH-10); đăng ký trùng → gửi "bạn đã có tài khoản" tới kênh đó; kiểm nickname ≤ `prof.nickname_check.rate_per_minute`. Trong `auth.login.failure_window_minutes`: sai `auth.login.captcha_after_failures` lần → CAPTCHA; `auth.login.throttle_after_failures` lần → chặn tổ hợp tài khoản + IP + thiết bị trong `auth.login.throttle_minutes`, không khóa toàn cục |
| HM-SEC-505 | Session, refresh | Access `auth.access_token.ttl_minutes`; refresh trượt `auth.refresh_token.ttl_days`, trần `auth.session.absolute_ttl_days`; ≤ `auth.session.max_active` session (vượt thì thu hồi cũ nhất); thiết bị mới đăng nhập → thông báo Security. Khép HM-AUTH-203: trình lại refresh đã rotate trong `auth.refresh.reuse_grace_seconds` từ cùng session → trả lại cặp vừa cấp; ngoài cửa sổ → thu hồi mọi session (D.2), audit, thông báo |
| HM-SEC-506 | Web, WebSocket | BFF cho web người dùng và admin: cookie `__Host-`, HttpOnly, Secure, SameSite=Lax (admin Strict); không token trong localStorage; CSRF token + kiểm Origin cho lệnh ghi; CORS allowlist. Mobile: bearer trong Keychain/Keystore. WS: ticket một lần TTL `rt.ws_ticket.ttl_seconds` lấy qua REST, kiểm Origin, không token trong URL |
| HM-SEC-507 | UGC, XSS | Lưu thô, hiển thị text (không HTML/Markdown UGC ở MVP); link, mention dựng từ entity server tách, chỉ http/https; không WebView cho UGC, không `dangerouslySetInnerHTML`; CSP nonce, `object-src 'none'`, `frame-ancestors 'none'`; nickname bỏ ký tự bidi/zero-width, so confusable (Unicode TR39) với `prof.nickname.reserved` |
| HM-SEC-508 | Link preview — DEC-050 [ĐÃ CHỐT theo 02] | (a) khuyến nghị: không preview; (b) server-side: worker egress riêng, chặn IP private, loopback, link-local, metadata cloud (IPv4/IPv6) sau phân giải DNS và sau mỗi redirect (≤ `comm.link_preview.max_redirects`), chỉ cổng 80/443, timeout `comm.link_preview.timeout_seconds`, ≤ `comm.link_preview.max_bytes`, không cookie, chỉ thẻ OG, cache `comm.link_preview.cache_hours`, ảnh qua media pipeline; (c) client-side: lộ IP người xem, dễ giả — không khuyến nghị |
| HM-SEC-509 | Media (chi tiết hóa D.5) | JPEG, PNG, WebP tĩnh; cấm SVG; ≤ `media.image.max_bytes` và `media.image.max_pixels`; presign `upload.presign_ttl_seconds`; magic bytes (AC-COMM-06); quét malware (AC-COMM-08); hash CSAM (DEC-017); giải mã trong sandbox, re-encode cạnh dài ≤ `media.image.output_max_edge_px`, xóa EXIF/GPS/XMP; NSFW ≥ `media.nsfw.block_threshold` → rejected, ≥ `media.nsfw.review_threshold` → chờ duyệt (hiệu chỉnh theo model); domain media riêng không cookie, `nosniff` |
| HM-SEC-510 | Secret, log | Secret manager, secret scanning chặn merge, xoay `sec.secrets.rotation_days`; khóa JWT có `kid`, xoay `sec.jwt.key_rotation_days`; khóa riêng mỗi môi trường. Log theo allowlist trường; cấm token, OTP, mật khẩu, Authorization/Cookie, nội dung tin nhắn, prompt AI; email/SĐT che; Sentry tắt PII + scrub; giữ log `ops.logs.retention_days`, trace `ops.traces.retention_days`, lỗi `ops.error_events.retention_days` |
| HM-SEC-511 | Chuỗi cung ứng | Lockfile, pin version, quét phụ thuộc và image trong CI, SBOM CycloneDX mỗi release, base image pin digest, CI dùng OIDC thay secret dài hạn, hai người review thay đổi CI/CD; SDK ngoài danh sách bị chặn (HM-LEGAL-014) |
| HM-SEC-512 | Mobile — DEC-044 [ĐÃ CHỐT theo 02] | (a) secure storage, TLS, obfuscate bản release, không secret; (b) khuyến nghị: (a) + app attestation (Play Integrity, App Attest) làm tín hiệu rủi ro ở đăng ký, OTP, đăng nhập, không chặn cứng; (c) (b) + certificate pinning, chặn root/jailbreak — rủi ro khóa người dùng khi xoay chứng chỉ |
| HM-SEC-513 | Bot, scraping | Mọi API cần đăng nhập (ASM-007); page ≤ `api.page.max_size`; không endpoint liệt kê user; xem hồ sơ ≤ `sec.abuse.profile_views_per_hour`; CAPTCHA chỉ khi rủi ro cao (nhà cung cấp vào HM-PRIV-513) |
| HM-SEC-514 | Mã hóa trường | Ngày sinh, họ tên pháp lý, SĐT, email mã hóa envelope (KMS); unique email/SĐT (§17.1) qua blind index HMAC |

#### J.9. Vận hành quyền riêng tư [ĐÃ CHỐT; lịch lưu giữ và xử lý khi xóa: ĐÃ CHỐT theo 02 — DEC-012]

HM-PRIV-509 — inventory, lưu giữ, xử lý khi xóa. Lớp: C1 công khai, C2 nội bộ, C3 cá nhân, C4 nhạy cảm (K-VN-14); dữ liệu của minor được truy cập như C4.

| Dữ liệu | Lớp | Khi tài khoản còn | Khi xóa tài khoản |
|---|---|---|---|
| Email, SĐT, mật khẩu, ngày sinh, họ tên pháp lý | C3 | Suốt thời gian dùng | `users` ẩn danh hóa (giữ id cho FK, null trường, nickname "Người dùng đã xóa", giải phóng định danh); bộ pháp lý tối thiểu theo HM-LEGAL-006 |
| Hồ sơ, push token, AI, consent ngoài bộ pháp lý | C1/C3 | Suốt thời gian dùng (AI theo phụ lục AI) | Xóa |
| Bài, bình luận, ảnh | C1 | Bản user xóa: ẩn ngay, giữ `data.retention.deleted_content_days` để điều tra lạm dụng rồi purge | Xóa nội dung, ảnh, purge CDN; giữ tombstone (id, parent, thời gian) cho luồng của người khác |
| Reaction, follow, block | C3 | Suốt thời gian dùng | Xóa, tính lại bộ đếm |
| Tin nhắn 1:1, nhóm | C3 | `chat.message.retention_days` (0 = không tự xóa) | [ĐÃ CHỐT theo 02] xóa nội dung, người kia thấy "Tin nhắn không còn khả dụng"; hoặc giữ cho người kia, ẩn danh người gửi |
| Tin Match Room | C3 | `room.message.retention_days` sau khi trận kết thúc | Như trên |
| Dự đoán, score_ledger | C2 | Suốt thời gian dùng | Giữ, gắn user đã ẩn danh (AC-PRED-06) |
| Session, IP, log đăng nhập | C3 | `auth.login_log.retention_days` | `data.retention.legal_hold_days` (K-VN-06), chỉ CO truy cập |
| Nhật ký gửi OTP | C3 | `auth.otp_log.retention_days` | Xóa |
| Report, action, strike | C3 | Action `modr.action_log.retention_days`; bằng chứng `modr.evidence.retention_days` sau khi đóng case | reporter_id → null; action gắn user đã ẩn danh; hash định danh tài khoản bị ban giữ `modr.ban_evasion.hash_retention_days` [ĐÃ CHỐT theo 02] |
| Bằng chứng CSAM | C4 | J.5 | Legal hold |
| Audit admin | C3 | `audit.retention_days` | Giữ |
| Analytics | C3 | ANL.3 | Xóa |
| Ví (V1), hồ sơ RDM (V2) | C4 | Phụ lục tương ứng | Ví theo nghĩa vụ kế toán (cần luật sư xác nhận); RDM xóa |
| Backup | — | PITR `ops.backup.pitr_days`, snapshot `ops.backup.snapshot_retention_days` | Hết hạn tự nhiên; restore phải phát lại nhật ký xóa trước khi mở dịch vụ |

HM-PRIV-510 — xóa tài khoản (khép HM-AUTH-202, HM-LEGAL-006/007, DEC-012): (1) AUTH-12 + xác thực lại → thu hồi session khác, ẩn hồ sơ và nội dung trong `priv.deletion.public_hide_minutes`, rút khỏi tìm kiếm, pool, hủy lời mời; (2) ân hạn `account.deletion.grace_days` [ĐÃ CHỐT theo 02], hủy bằng lệnh rõ ràng; ân hạn + job ≤ `privacy.dsr.deletion_deadline_days`; (3) job idempotent theo cột cuối bảng trên, xóa object, purge CDN, xóa analytics, thu hồi token Sign in with Apple; dữ liệu của case mở hoặc legal hold giữ tới khi đóng; (4) xác nhận tới kênh đã xác minh.

HM-PRIV-511 — xuất dữ liệu (PRIV-04): xác thực lại; job tạo ZIP (JSON + ảnh) gồm hồ sơ, bài, bình luận, reaction, follow, danh sách chặn, tin nhắn trong hội thoại user tham gia (người khác chỉ hiện nickname), lịch sử AI, dự đoán, consent, session, thông báo xử lý; không gồm danh tính reporter, ghi chú nội bộ, điểm rủi ro (cần luật sư xác nhận). Xong ≤ `privacy.dsr.access_deadline_days` [ĐÃ CHỐT theo 02]; link cần đăng nhập, hết hạn `privacy.export.link_ttl_days`; một yêu cầu mỗi `privacy.export.cooldown_days`.

HM-PRIV-512 — consent (mở rộng HM-LEGAL-008): bản ghi lưu hash version tài liệu, thời điểm, bề mặt UI, app_version, locale (§17 `evidence`); đổi nội dung đáng kể = version major, hỏi lại; sửa câu chữ = minor. Report tin nhắn hiện câu xác nhận phạm vi moderator được xem (J.7 chú thích 6).

| consent_type | Bắt buộc, thời điểm | Rút lại |
|---|---|---|
| terms, privacy_notice | Có; đăng ký, version major mới (LEGAL-03) | Chỉ bằng xóa tài khoản |
| analytics | Không, không tick sẵn; onboarding, PRIV-03 | Dừng T1, purge trong `privacy.consent.withdrawal_deadline_days` (ANL.5) |
| marketing | Không; PRIV-03 | Dừng gửi |
| ai_third_party | Trước câu hỏi AI đầu tiên (HM-LEGAL-012) | Tắt AI |
| rdm_pool_friend, rdm_pool_date (V2; tách theo mode §11.3 #49) | Trước khi vào pool (§11.3 #50) | Rời pool ≤ `rdm.pool.withdrawal_sla_seconds` — định nghĩa "SLA" của §11.5 #59 |

HM-PRIV-513 — cập nhật DPIA (hồ sơ K-VN-15) trước beta và khi thêm dữ liệu C4, nhà cung cấp hay luồng xuyên biên giới, quyết định tự động ảnh hưởng user (ML moderation, risk score, ghép RDM), tính năng cho minor, đổi nhà cung cấp LLM, quét tin nhắn. Sổ nhà cung cấp (HM-LEGAL-014), XB = xuyên biên giới: cloud, DB, CDN (theo vùng, DEC-023); SMS OTP (tùy nhà cung cấp); email (thường XB); APNs, FCM (XB); LLM (XB trừ khi host trong nước); Sentry/APM SaaS (XB); analytics (DEC-043); CAPTCHA (XB); hash CSAM (XB); malware, NSFW (không XB nếu tự host); Apple/Google sign-in (XB); helpdesk (thường XB). Mỗi nhà cung cấp cần DPA, mục DPIA, hồ sơ chuyển dữ liệu nếu XB.

#### J.10. Acceptance criteria [ĐÃ CHỐT]

| ID | Given / When | Then |
|---|---|---|
| AC-MODR-54 | Case mỗi mức, clock giả / tới `modr.sla.alert_pct`% và quá SLA | Có cảnh báo, rồi page (S0, S1); deadline đúng J.1 |
| AC-MODR-55 | Kháng nghị / gán cho người quyết định gốc | 403 |
| AC-MODR-56 | Bộ mẫu từ khóa / chạy chuẩn hóa | Từ thường chỉ khác dấu không khớp; biến thể không dấu, chèn ký tự, leet của mục `hold` bị giữ |
| AC-ADM-51 | Bật xem PII, DM, reporter / thiếu lý do | 422; có lý do thì audit; quyền DM hết khi đóng case |
| AC-SEC-51 | Hai refresh đồng thời cùng token trong `auth.refresh.reuse_grace_seconds`; trình lại sau cửa sổ | Cùng cặp mới; sau cửa sổ mọi session bị thu hồi |
| AC-SEC-52 | Ảnh có EXIF GPS; SVG; ảnh vượt `media.image.max_pixels` | Bản phục vụ không còn metadata; hai loại sau bị rejected |
| AC-SEC-53 | `<script>`, `javascript:`, bidi override trong bài, nickname, tin nhắn | Hiển thị trơ trên mobile, web, admin |
| AC-SEC-54 | Bộ e2e chạy xong / quét log, Sentry | 0 token, OTP, mật khẩu, nội dung tin nhắn, email/SĐT đầy đủ |
| AC-PRIV-51 | Job xóa xong / gọi API, search, export; restore backup cũ rồi phát lại nhật ký | Không trả dữ liệu cá nhân; sau restore vẫn đã xóa |

#### J.11. Giả định và Change Request

- ASM-019 (chờ duyệt, PO): chưa biết có IdP doanh nghiệp; nếu không, dùng tài khoản nội bộ + WebAuthn.
- ASM-020 (chờ duyệt, PO): MVP chỉ ảnh tĩnh (DEC-017), DM chỉ text (§7.1); nếu sai, thêm pipeline video/DM media và DPIA.
- ASM-021 (chờ duyệt, Safety Lead): moderator nói tiếng Việt, làm theo giờ Việt Nam.
- Change Request (chưa duyệt), không thuộc scope: CR-015 nhãn "Nhân sự Hang MU"; CR-016 nhãn "Tin đồn/chưa xác minh" cho bài chuyển nhượng.
