# P-K · Phụ lục K — Pháp lý Việt Nam và chính sách App Store/Google Play

> Phụ lục chi tiết P-K của Hang MU Master Specification v3.1 (kế thừa gói v2.1). Đặc tả chính (chương 00–41) thắng khi có chỗ lệch. Mọi nhãn [CẦN PHÊ DUYỆT] và [ĐỀ XUẤT MẶC ĐỊNH] cũ đã được giải quyết ở chương 02 (APR-001): nội dung không nằm trong bảng "Ghi đè v3.1" dưới đây là ĐÃ CHỐT; phương án nào khác với quyết định ở 02 thì không dùng; giá trị tham số cuối cùng nằm ở 40_Phu_luc_Cau_hinh. Số mục là số riêng của phụ lục này.

## Ghi đè v3.1

| Mục | Bị thay thế | Quy định v3.0 | Chương |
| --- | --- | --- | --- |
| K-VN-09 | Công bố rule "Đang thảo luận" | MVP không có xếp hạng; công bố "bài sắp theo thời gian" trong Tiêu chuẩn cộng đồng (20_PRIV) | 12 |
| K-VN-13 "LQ-15 trước khi build PRED" | Chặn việc build | Được build. Gate X-03 trước 1.0 qua `feature.pred.enabled` | 15 |
| HM-LEGAL-012 | Nhãn "Do AI tạo" trên câu trả lời | Banner "Bạn đang trò chuyện với AI" + nhãn "AI" trên mỗi câu trả lời (DEC-027) | 16 |
| K-VN-12, K-IP-09 | "AI chỉ trích ngắn kèm link" bài báo; nạp nguồn {licensed, own, public_domain, cc_by_sa} | Không nạp hay trích báo chí, Wikipedia; chỉ nguồn `owned` (DEC-028) | 16 |
| HM-LEGAL-004, K-VN-07 | Hàng đợi pháp lý đề xuất; khóa tạm 07–30 ngày | Quy trình 18.3.12 với 5 khóa `modr.legal_request.*`; khóa theo LV-1 (X-12) | 18 |
| HM-LEGAL-005 | [ĐỀ XUẤT MẶC ĐỊNH] | Đã chốt: `illegal_vn`, hạn 48 giờ | 18 |
| K.4 HM-LEGAL-004 | "Vai trò mới Compliance Officer (§16.1)" | `compliance_officer` với quyền ở 19.3.2; quy trình hàng đợi ở 18_MODR, màn ADM-15 | 19 |
| HM-LEGAL-002 | `verification_status` với `unverified`, `eid_verified` | Mọi tài khoản đã xác thực số di động; không có số định danh ở MVP | 20 |
| HM-LEGAL-008 | Có `marketing`, `rdm_pool` | MVP chỉ có 6 loại ở 20.3.1 | 20 |
| K-VN-01 | Ngưỡng chưa rõ | Ngưỡng NĐ 147 Đ24 k6a: trên 1.000 người sử dụng thường xuyên/tháng hoặc từ 10.000 lượt truy cập/tháng → cần Giấy phép | 20 |
| K-VN-05 | Cơ chế cho người dưới 16 | Luồng phụ huynh và Khu vực phụ huynh ở chương 22 (APR-002) | 20 |
| K-VN-05 | Cơ chế cho trẻ dưới 16 tuổi chưa thiết kế | Luồng 22.3 và Khu vực phụ huynh 22.4 | 22 |
| K-VN-13 | Câu hỏi Dự đoán có là trò chơi không | Dự đoán là trò chơi G2 (APR-002); nghĩa vụ ở 22.6 và DEC-022 | 22 |

---


Phụ lục K liệt kê các nghĩa vụ pháp luật Việt Nam, chính sách Apple/Google và rủi ro sở hữu trí tuệ có thể làm thay đổi requirement của Hang MU, đã đối chiếu với nguồn mở ngày 08/11/2026; phụ lục không kết luận điều gì hợp pháp hay bất hợp pháp, mọi khả năng áp dụng đều cần luật sư xác nhận.

#### K.0 Quy ước và giả định

- Mã dòng: K-VN (luật Việt Nam), K-PF (Apple/Google), K-IP (tên gọi, SHTT), LQ (câu hỏi luật sư). Nguồn ghi [S#], xem danh sách cuối phụ lục.
- Xác minh: **VB** = đã mở văn bản gốc, bản Công báo hoặc trang chính sách chính thức; **TC** = đã mở nguồn thứ cấp (trang đăng lại, tóm tắt), số điều cần đối chiếu Công báo; **CXM** = chưa xác minh.
- Hạn: **Beta** = trước closed beta có người dùng thật (P5, §23); **Launch** = trước public launch; **Monet** = trước khi bật bất kỳ tính năng thu tiền (P6); **Tính năng** = trước khi bật tính năng được nêu.
- ASM-022 [ĐÃ CHỐT]: đơn vị vận hành là doanh nghiệp thành lập tại Việt Nam. Nếu sai (đơn vị nước ngoài), K-VN-01…05 phải đánh giá lại theo chế độ cung cấp thông tin xuyên biên giới (NĐ 147 Đ23) và Đ37 k4 (game chỉ do doanh nghiệp Việt Nam cung cấp).
- ASM-023 [ĐÃ CHỐT]: người dùng chủ yếu ở Việt Nam; phân phối qua App Store, Google Play và web.
- ASM-024 [ĐÃ CHỐT]: chính sách nền tảng như tại ngày kiểm tra (Apple Guidelines ghi "Last Updated: October 16, 2026").
- [SỬA LỖI TÀI LIỆU] §20 và §27 chỉ nêu NĐ 147/2024 và Luật 91/2025. Bổ sung các văn bản đã có hiệu lực trước ngày ra spec: Luật An ninh mạng 116/2025/QH15 (01/07/2026, thay Luật An ninh mạng 2018), NĐ 356/2025/NĐ-CP (01/01/2026, thay NĐ 13/2023), Luật Quảng cáo sửa đổi 75/2025/QH15 (01/01/2026), Luật Thương mại điện tử 122/2025/QH15 và NĐ 248/2026/NĐ-CP (01/07/2026), Luật SHTT sửa đổi 131/2025/QH15, Luật Trí tuệ nhân tạo 134/2025/QH15 (01/03/2026).

#### K.1 Ma trận nghĩa vụ — pháp luật Việt Nam

| # | Nguồn đã mở | Nghĩa vụ hoặc rủi ro | Ảnh hưởng requirement/module | Hành động đề xuất | Hạn | Xác minh |
|---|---|---|---|---|---|---|
| K-VN-01 | NĐ 147 Đ3 k25, Đ24 k1, k6(a)(b), Đ25 k4, Đ27 k1, Đ31 [S1] | Mạng xã hội là hệ thống cho người dùng "cung cấp, trao đổi, tương tác, chia sẻ thông tin với nhau". Doanh nghiệp tại Việt Nam chỉ được cung cấp khi có Giấy phép (MXH "lớn": từ 10.000 lượt truy cập/tháng, trung bình 6 tháng, hoặc trên 1.000 người dùng thường xuyên/tháng) hoặc Giấy xác nhận thông báo (MXH "thấp", nộp Mẫu 20 trước khi cung cấp dịch vụ). Điều kiện: pháp nhân Việt Nam có ngành nghề phù hợp, bộ phận quản lý nội dung (người phụ trách quốc tịch Việt Nam) và bộ phận kỹ thuật. Hang MU có thuộc định nghĩa không: cần luật sư xác nhận. | GOV, OPS, LEGAL; gate P0/P5 §23 | [ĐÃ CHỐT theo 02] DEC-022; nộp thông báo trước beta; theo dõi hai ngưỡng (K-VN-11). | Beta | VB |
| K-VN-02 | NĐ 147 Đ24 k6(d), Đ25 k5(a) [S1] | "Chỉ các mạng xã hội đã được … cấp Giấy phép … mới được cung cấp tính năng livestream hoặc cung cấp các hoạt động có phát sinh doanh thu dưới mọi hình thức." | ECON §13 (subscription, MU Coin, cosmetic, ad-free), Fan Shop, P6 | [ĐÃ CHỐT theo 02] gate Monet = đã có Giấy phép; HM-LEGAL-001. | Monet | VB |
| K-VN-03 | NĐ 147 Đ26 k2, Đ27 k2(e), Đ35 k10 [S1]; Luật ANM 2025 Đ25 k3 [S2] | MXH cung cấp qua tên miền dùng ".vn" làm tên miền chính và lưu dữ liệu người dùng "tại hệ thống máy chủ có địa chỉ IP ở Việt Nam"; có ít nhất 01 hệ thống máy chủ đặt tại Việt Nam. Doanh nghiệp xử lý dữ liệu cá nhân, dữ liệu quan hệ, dữ liệu do người dùng tại Việt Nam tạo ra phải lưu tại Việt Nam "trong thời gian theo quy định của Chính phủ" (văn bản hướng dẫn: CXM). Spec không nêu vùng lưu trữ (§17.2, §18.1). | NFR, OPS, DATA, web | [ĐÃ CHỐT theo 02] DEC-023. | Beta | VB (NĐ 147); TC (Luật ANM 2025) |
| K-VN-04 | NĐ 147 Đ27 k3(a)(b), Đ35 k11 [S1]; Luật ANM 2025 Đ25 k2(a) [S2] | Lưu họ tên, ngày sinh, số điện thoại di động Việt Nam (hoặc số định danh cá nhân) khi đăng ký; xác thực bằng số di động Việt Nam, chỉ khi người dùng xác nhận không có mới dùng số định danh cá nhân; "chỉ những tài khoản đã xác thực mới được đăng tải thông tin (viết bài, bình luận, livestream) và chia sẻ thông tin". Mâu thuẫn tiềm ẩn với AUTH-02 ("email hoặc số điện thoại", "ngày sinh chỉ khi cần age gate"). | AUTH (DEC-001), COMM, CHAT, CLUB, RDM, bảng users | [ĐÃ CHỐT theo 02] DEC-001; HM-LEGAL-002, 003. | Beta | VB |
| K-VN-05 | NĐ 147 Đ27 k3(a) [S1]; Luật ANM 2025 Đ16 k2 [S2]; Luật 91 Đ24 [S3] | Trẻ em dưới 16 tuổi: cha, mẹ hoặc người giám hộ đăng ký tài khoản bằng thông tin của mình và giám sát; người đại diện thực hiện quyền chủ thể dữ liệu; công khai đời sống riêng tư của trẻ từ đủ 07 tuổi cần đồng ý của trẻ và người đại diện. Spec chỉ có chính sách tuổi cho RDM (§11), không có cho toàn app. | AUTH, PROF, RDM, NOTI, PRIV | [ĐÃ CHỐT theo 02] DEC-018. | Beta | VB/TC |
| K-VN-06 | NĐ 147 Đ27 k2(b) [S1]; Luật ANM 2025 Đ25 k2(d) [S2] | Lưu tối thiểu 02 năm thông tin tài khoản, thời gian đăng nhập, đăng xuất, địa chỉ IP và nhật ký xử lý thông tin được đăng tải; xóa khi hết hạn. Cần dung hòa với xóa tài khoản (§5.3, K-PF-08) và DEC-012. | DATA, AUTH, PRIV, SEC | [ĐÃ CHỐT theo 02] HM-LEGAL-006; công bố trong Chính sách quyền riêng tư. | Beta | VB |
| K-VN-07 | NĐ 147 Đ24 k4, Đ35 k5–k9 [S1]; Luật ANM 2025 Đ25 k2(a)(b) [S2] | Gỡ, chặn nội dung chậm nhất 24 giờ theo yêu cầu (điện thoại, văn bản, điện tử) của cơ quan có thẩm quyền, khẩn cấp an ninh quốc gia 06 giờ; tự phát hiện vi phạm "Điều 8 Luật An ninh mạng": 24 giờ; khiếu nại của người dùng về nội dung đó: 48 giờ; tạm khóa tài khoản, nhóm 07–30 ngày hoặc khóa vĩnh viễn theo yêu cầu; cung cấp thông tin người dùng cho lực lượng chuyên trách trong 24 giờ, khẩn cấp 03 giờ. §6.3 thiếu lý do "vi phạm pháp luật", §16.1 thiếu vai trò pháp chế. | MODR, ADM, OPS, SEC | [ĐÃ CHỐT] HM-LEGAL-004, 005; ca trực theo K-VN-08. | Beta | VB/TC |
| K-VN-08 | NĐ 147 Đ28 k2, Đ29 k2(d) [S1] | Thỏa thuận cung cấp và sử dụng dịch vụ có nội dung tối thiểu (nội dung cấm, trách nhiệm hai bên, xử lý vi phạm, cảnh báo rủi ro, giải quyết khiếu nại, công khai việc thu thập thông tin); người dùng đồng ý điện tử trước khi dùng; nhân sự trực 24/7 xử lý yêu cầu cơ quan có thẩm quyền và khiếu nại; giải pháp kiểm duyệt; "phân loại và hiển thị cảnh báo các nội dung không phù hợp với trẻ em". | LEGAL, AUTH-01/02, MODR, OPS | [ĐÃ CHỐT theo 02] luật sư soạn ToS, Tiêu chuẩn cộng đồng, Chính sách quyền riêng tư; version lưu ở user_consents (§17). | Beta | VB |
| K-VN-09 | NĐ 147 Đ28 k2(e), Đ35 k2–k4 [S1] | "Không sắp xếp nội dung đăng tải của người sử dụng theo các chuyên mục cố định"; không sản xuất phóng sự, điều tra, phỏng vấn báo chí; công bố cách thức phân phối nội dung; người dùng quyết định cho phép dùng thông tin của mình để quảng bá hoặc cung cấp cho bên khác. | COMM (§3 "chủ đề"; COMM-01 bộ lọc "Đang thảo luận"), PRIV | [ĐÃ CHỐT theo 02] luật sư xác nhận cách làm "chủ đề" (tag do người dùng gắn hay chuyên mục cố định); công bố quy tắc xếp hạng feed. | Beta | VB |
| K-VN-10 | NĐ 147 Đ24 k9, Đ26 k1, Đ31, Đ36 k7 [S1] | Trên đầu giao diện chính của app: tên trang và tên loại hình "mạng xã hội" (ngay dưới tên trang, cỡ chữ bằng 2/3); mục "Thông tin liên hệ": tên doanh nghiệp, địa chỉ, email, điện thoại, người chịu trách nhiệm nội dung, số giấy phép, ngày cấp, cơ quan cấp; gắn đoạn mã cấp phép vào mô tả trên kho ứng dụng. Tên trang, tài khoản, nhóm không chứa từ dễ gây nhầm là báo chí ("Báo, đài, tạp chí, tin, tin tức, phát thanh, truyền hình, truyền thông, thông tấn, thông tấn xã"); chủ nhóm gỡ vi phạm trong 24 giờ theo yêu cầu, 48 giờ với khiếu nại có căn cứ. | UX (header Home, AUTH-01), Cài đặt, store listing, PROF nickname, CHAT nhóm, CLUB | [ĐÃ CHỐT theo 02] HM-LEGAL-009, 010. | Beta | VB |
| K-VN-11 | NĐ 147 Đ24 k10, Đ35 k14–k16 [S1] | Báo cáo định kỳ chậm nhất 25/11 hằng năm (Mẫu 15); kết nối hệ thống giám sát của Bộ để thống kê người dùng, lượt truy cập; cung cấp công cụ tìm kiếm, rà quét nội dung khi được yêu cầu. Cơ quan tiếp nhận hiện hành sau sắp xếp bộ máy 2025: CXM. | ANL, ADM, OPS | [ĐÃ CHỐT] dashboard chỉ số pháp lý theo định nghĩa của NĐ; backlog OPS cho kết nối giám sát. | Launch | VB |
| K-VN-12 | NĐ 147 Đ24 k6(đ), Đ25 k3, Đ28 k1(h) [S1] | Dẫn lại tin báo chí thuộc "trang thông tin điện tử tổng hợp", cần giấy phép riêng (có thỏa thuận nguồn tin với ít nhất 03 cơ quan báo chí); nền tảng đa dịch vụ phải tách chuyên mục. Persona §1.3 có nhu cầu "Đọc tin". | COMM, AI, MATCH | [ĐÃ CHỐT] giữ §6.1 ("không phải trang tin chính thức"); không đăng lại bài báo; AI chỉ trích ngắn kèm link. | Beta | VB |
| K-VN-13 | NĐ 147 Đ37–38, Đ54, Đ56–57 [S1] | Nếu quiz, prediction, challenge, Battle Pass bị coi là "trò chơi điện tử trên mạng" (G1–G4): cần giấy phép hoặc chứng nhận và quyết định/xác nhận phát hành; hiển thị phân loại tuổi; người chơi khai họ tên, ngày sinh, số di động; giới hạn giờ chơi với trẻ em, người dưới 18; vật phẩm ảo, đơn vị ảo, điểm thưởng không quy đổi ra tiền hay hiện vật, không mua bán giữa người chơi; "không được gắn chương trình khuyến mãi có thưởng (bằng tiền hoặc hiện vật thật…)"; báo trước 90 ngày khi ngừng dịch vụ. Phân loại: cần luật sư xác nhận. | PRED (MVP), QUIZ, ECON (Fan Point, MU Coin, Battle Pass), BADGE | [ĐÃ CHỐT theo 02] LQ-15 trước khi build PRED. | Beta | VB |
| K-VN-14 | Luật 91 Đ2, Đ8, Đ9 [S3]; NĐ 356 Đ4 [S4] | Đồng ý tự nguyện, theo từng mục đích; "Sự im lặng hoặc không phản hồi không được coi là sự đồng ý". Dữ liệu nhạy cảm gồm vị trí xác định qua dịch vụ định vị, đời sống và xu hướng tình dục, sinh trắc học, thông tin tài chính. Phạt tối đa 5% doanh thu năm trước (chuyển dữ liệu xuyên biên giới), 03 tỷ đồng (vi phạm khác của tổ chức). | PRIV, AUTH, RDM Date mode, ECON, ANL | [ĐÃ CHỐT] HM-LEGAL-008; không thu xu hướng tình dục, không thu vị trí GPS ở MVP. | Beta | TC |
| K-VN-15 | Luật 91 Đ20–22, Đ38 [S3]; NĐ 356 Đ17–18, Đ41 [S4] | Hồ sơ đánh giá tác động xử lý dữ liệu cá nhân gửi cơ quan chuyên trách trong 60 ngày kể từ khi bắt đầu xử lý; hồ sơ đánh giá tác động chuyển dữ liệu xuyên biên giới (kể cả lưu trên cloud nhà cung cấp nước ngoài) trong 60 ngày kể từ lần chuyển đầu tiên. Miễn trừ 5 năm cho doanh nghiệp nhỏ, khởi nghiệp không áp dụng khi xử lý dữ liệu nhạy cảm hoặc từ 100.000 chủ thể. Luồng tiềm năng: LLM API (§10), APNs/FCM, SMS OTP, Sentry, analytics, email, CDN. | PRIV, GOV, AI, NOTI, OPS | [ĐÃ CHỐT theo 02] lập hồ sơ trước beta; HM-LEGAL-014. | Beta | TC |
| K-VN-16 | Luật 91 Đ23 [S3]; NĐ 356 Đ5 [S4]; Luật ANM 2025 Đ41 k3 [S2] | Thông báo vi phạm dữ liệu cá nhân "chậm nhất là 72 giờ kể từ khi phát hiện"; sự cố an ninh mạng báo cáo ngay lực lượng chuyên trách. Hạn xử lý yêu cầu chủ thể: xác nhận 02 ngày làm việc; rút đồng ý 15 ngày; truy cập, chỉnh sửa 10 ngày; xóa 20 ngày; gia hạn một lần. | OPS (runbook PROMPT 12), PRIV, AUTH, AI §10.3 bước 42 | [ĐÃ CHỐT theo 02] config privacy.*; mỗi yêu cầu có deadline_at và audit. | Beta | TC |
| K-VN-17 | Luật 91 Đ29 [S3] | MXH: thông báo rõ dữ liệu thu thập khi cài đặt, sử dụng; "không được yêu cầu cung cấp hình ảnh, video chứa nội dung đầy đủ hoặc một phần giấy tờ tùy thân" để xác thực tài khoản; cho từ chối cookies; tùy chọn "không theo dõi" hoặc chỉ theo dõi khi đồng ý; không "đọc tin nhắn văn bản khi không có sự đồng ý"; công cụ truy cập, sửa, xóa, cài đặt quyền riêng tư. | RDM §11.4 (age assurance), ADM §16.2 (xem tin nhắn), ANL §21, onboarding | [ĐÃ CHỐT theo 02] DEC-047; không dùng ảnh giấy tờ tùy thân cho age assurance khi chưa có ý kiến luật sư. | Beta | TC |
| K-VN-18 | Luật 91 Đ30 [S3]; Luật Trí tuệ nhân tạo 134/2025 [S5] | Xử lý dữ liệu cá nhân bằng AI phải đúng mục đích và phân loại theo mức độ rủi ro; Luật AI có nghĩa vụ minh bạch, gắn nhãn nội dung AI tạo ra có thể gây nhầm lẫn; nghĩa vụ báo người dùng đang tương tác với AI: CXM. | AI §10 | [ĐÃ CHỐT] HM-LEGAL-012; hồ sơ phân loại rủi ro AI Manucian. | Beta | TC/CXM |
| K-VN-19 | Luật Quảng cáo sửa đổi 75/2025 Đ23 [S6] | Quảng cáo trên mạng phải có dấu hiệu nhận diện; quảng cáo không ở vùng cố định phải cho tắt, báo vi phạm, từ chối; MXH "phải cung cấp cho người sử dụng tính năng để phân biệt nội dung quảng cáo"; người dùng quảng cáo phải gắn dấu hiệu quảng cáo hoặc được tài trợ. §13.3 có gói ad-free nhưng spec không đặc tả quảng cáo. | ECON, COMM-02, PRIV | [ĐÃ CHỐT theo 02] DEC-057. | Monet | VB |
| K-VN-20 | Luật TMĐT 122/2025; NĐ 248/2026 [S7] | Hiệu lực 01/07/2026; người mua phải có thông tin rõ về người bán, hàng hóa, giá, xuất xứ, đổi trả, bảo hành, khiếu nại. Thủ tục thông báo hoặc đăng ký với app bán hàng của chính doanh nghiệp: CXM. | Fan Shop (§13.3, V2) | [ĐÃ CHỐT theo 02] LQ-18 trước khi thiết kế Fan Shop. | Tính năng | TC/CXM |
| K-VN-21 | NĐ 81/2018 sửa đổi bởi NĐ 128/2024, NĐ 239/2026 [S8] | Giải thưởng gắn với mua hàng, dịch vụ có thể là khuyến mại; chương trình may rủi phải có chứng kiến khi xác định trúng thưởng và trích nộp 50% giá trị giải không có người trúng. Prediction/quiz miễn phí có giải: phân loại cần luật sư xác nhận. Cơ chế "trả tiền hoặc coin để tham gia + kết quả phụ thuộc trận + giải có giá trị" có rủi ro bị coi là đặt cược (khung đặt cược: CXM). | PRED, QUIZ, CLUB challenge (§9.4) | [ĐÃ CHỐT theo 02] DEC-056; HM-LEGAL-016. | Tính năng | TC |

#### K.2 Ma trận chính sách nền tảng

| # | Nguồn đã mở | Nghĩa vụ hoặc rủi ro | Ảnh hưởng | Hành động đề xuất | Hạn | Xác minh |
|---|---|---|---|---|---|---|
| K-PF-01 | Apple 1.2 [S11] | UGC phải có lọc nội dung, báo cáo kèm "timely responses", chặn người dùng, thông tin liên hệ công bố; app bị dùng chủ yếu cho "Chatroulette-style experiences, random or anonymous chat" có thể bị gỡ. | MODR, CHAT, RDM roulette (§11.1) | [ĐÃ CHỐT] Notes for Review mô tả roulette chỉ là reveal trong pool opt-in; hiện nickname, avatar trước khi đồng ý; không có chat ẩn danh. | Launch | VB |
| K-PF-02 | Apple age ratings [S12][S13] | Social media: tối thiểu 13+; frequent contests: 13+; gambling: 18+. Từ 16/11/2026 phải khai "Dating and Relationships" ("features that enable dating or relationship connections between real people"), app có mục này tối thiểu 18+; mọi app hoàn tất khai báo trước 12/01/2027; thêm mục "Shared Location". | RDM Date mode, độ tuổi toàn app (DEC-004) | [ĐÃ CHỐT theo 02] DEC-004; khai lại questionnaire khi đổi tính năng. | Launch | VB |
| K-PF-03 | Apple 4.3(b), 1.1.4 [S11] | Dating là loại app đã bão hòa, chỉ nhận mới nếu "meaningfully different"; cấm app "hookup". | RDM | [ĐÃ CHỐT] mô tả RDM là tính năng cộng đồng fan, không phải app hẹn hò độc lập. | Tính năng | VB |
| K-PF-04 | Apple 2.5.19, 2.3.1(a) [S11] | Cấm "hidden, dormant, or undocumented features"; tính năng mới phải mô tả cụ thể trong Notes for Review. §25.2, §25.3 để RDM, MU Coin sau feature flag OFF: code có sẵn trong bản store rồi bật từ server là rủi ro. | PROC, OPS, RDM, ECON | [ĐÃ CHỐT theo 02] HM-LEGAL-013. | Launch | VB |
| K-PF-05 | Apple 3.1.1, 3.1.2 [S11] | Mở khóa tính năng, in-game currency, subscription phải dùng IAP; "credits or in-game currencies purchased via in-app purchase may not expire"; có restore; công bố tỉ lệ loot box; quà tặng chỉ hoàn tiền cho người mua gốc, không đổi; subscription tối thiểu 7 ngày, dùng được trên mọi thiết bị, mô tả rõ quyền lợi trước khi mua. | ECON MU Coin, virtual gifts §13.2, subscription | [ĐÃ CHỐT theo 02] DEC-007. | Monet | VB |
| K-PF-06 | Apple 3.1.3(e) [S11]; Google Payments [S19] | Hàng vật lý phải dùng thanh toán ngoài IAP và không dùng Google Play billing; Google: tiền ảo chỉ dùng trong app đã mua; thanh toán thay thế chỉ ở quốc gia đủ điều kiện (Việt Nam: CXM). | Fan Shop, ECON | [ĐÃ CHỐT] Fan Shop dùng cổng thanh toán nội địa; vật phẩm số chỉ bán qua IAP/Play billing. | Tính năng | VB |
| K-PF-07 | Apple 4.8 [S11] | Dùng đăng nhập bên thứ ba (Google Sign-In…) cho tài khoản chính thì phải có thêm lựa chọn tương đương (chỉ lấy tên, email; cho ẩn email; không theo dõi quảng cáo khi chưa đồng ý); ngoại lệ gồm chỉ dùng hệ thống tài khoản riêng hoặc định danh điện tử do nhà nước bảo trợ. | AUTH-01, DEC-001 | [ĐÃ CHỐT] bật Google thì bật Sign in with Apple trên iOS. | Launch | VB |
| K-PF-08 | Apple 5.1.1(v), trang account deletion [S14]; Google [S16] | Khởi tạo xóa trong app; xóa cả bản ghi và dữ liệu cá nhân (chỉ vô hiệu hóa là không đủ); không bắt gọi điện, email; thu hồi token Sign in with Apple; báo subscription vẫn tính phí qua Apple; cho biết thời gian; UGC cũng xóa trừ khi luật buộc giữ (phải thông báo). Google: đường dẫn trong app và "web link resource" ngoài app; công bố thực hành lưu giữ; khai trong Data safety. | AUTH §5.3, PROF, DATA, K-VN-06 | [ĐÃ CHỐT] HM-LEGAL-007. | Launch | VB |
| K-PF-09 | Apple 5.1.1(ix), 5.2.1 [S11] | App cần thông tin nhạy cảm "should be submitted by a legal entity"; app nên do bên sở hữu hoặc được cấp phép quyền SHTT nộp. | GOV | [ĐÃ CHỐT] tài khoản developer Apple, Google đứng tên pháp nhân ở DEC-022. | Launch | VB |
| K-PF-10 | Apple 5.1.2(i) [S11] | "You must clearly disclose where personal data will be shared with third parties, including with third-party AI, and obtain explicit permission before doing so"; tracking cần ATT; không buộc bật push, vị trí, tracking để dùng chức năng. | AI §10, ANL §21, NOTI §15 | [ĐÃ CHỐT theo 02] HM-LEGAL-012; MVP không dùng SDK theo dõi chéo app. | Launch | VB |
| K-PF-11 | Apple App Privacy Details, privacy manifest [S15]; Google Data safety [S18] | Khai mọi dữ liệu thu thập kể cả của SDK và giữ cập nhật; SDK phổ biến cần privacy manifest và lý do hợp lệ cho required reason API; Google: khai sai có thể bị chặn cập nhật hoặc gỡ. | ANL, OPS, PROMPT 14 | [ĐÃ CHỐT] sinh bảng khai từ HM-LEGAL-014. | Launch | VB |
| K-PF-12 | Apple 5.3.1–5.3.4 [S11]; Google RMG [S21] | Contest, sweepstakes do developer tài trợ, thể lệ trong app, nêu Apple không tài trợ; không dùng IAP mua credit cho real-money gaming. Google: không cho app nhận tiền và trao giải có giá trị thực ngoài khuôn khổ cờ bạc được cấp phép; vật phẩm mua bằng tiền không được dùng để chơi lấy giải. | PRED, QUIZ, CLUB | [ĐÃ CHỐT theo 02] DEC-056. | Tính năng | VB |
| K-PF-13 | Google UGC [S17]; Child Safety Standards [S20] | Chấp nhận điều khoản trước khi tạo UGC; kiểm duyệt liên tục; báo cáo người dùng, nội dung và chặn người dùng trong app. App danh mục Social/Dating: tiêu chuẩn công khai cấm CSAE, cơ chế phản hồi trong app, xử lý CSAM, đầu mối liên hệ an toàn trẻ em, tự chứng nhận trong Play Console. | AUTH-02, COMM, CHAT, MODR, LEGAL | [ĐÃ CHỐT] chặn tạo UGC khi chưa chấp nhận ToS hiện hành; trang web "Tiêu chuẩn an toàn trẻ em". | Launch | VB |
| K-PF-14 | Google Age-Restricted Content [S22]; incidental dating [S23] | App hẹn hò cốt lõi phải dùng công cụ Play Console chặn người chưa thành niên; hẹn hò là tính năng phụ phải có "appropriate age-gating safeguards"; "Simple age gates that can be easily circumvented may not be considered reasonable". | RDM Date mode, §11.4 | [ĐÃ CHỐT theo 02] DEC-004, trong giới hạn K-VN-17. | Tính năng | VB |
| K-PF-15 | Google IP [S24], Impersonation [S25]; Apple 2.3.7 [S11] | Không dùng nhãn hiệu, logo của bên khác khi chưa được phép (ví dụ vi phạm: "College and professional sports team logos"); cấm tự nhận là app chính thức hoặc ngụ ý quan hệ; Apple cấm nhồi từ khóa nhãn hiệu vào metadata. | Tên app, icon, store listing | [ĐÃ CHỐT theo 02] DEC-011. | Launch | VB |

#### K.3 Rủi ro tên gọi và sở hữu trí tuệ

Mức rủi ro dưới đây là đánh giá sơ bộ [ĐÃ CHỐT], chưa tra cứu cơ sở dữ liệu nhãn hiệu; cần luật sư SHTT xác nhận.

| # | Tên hoặc tài sản | Rủi ro sơ bộ | Lý do | Hành động đề xuất | Xác minh |
|---|---|---|---|---|---|
| K-IP-01 | "Hang MU" (tên app, icon, tên miền, store) | Cao | Spec dùng "MU" để chỉ CLB (§0.2.8 "MU logo, tên CLB"); K-PF-09, K-PF-15 | [ĐÃ CHỐT theo 02] tra cứu nhãn hiệu tại Cục SHTT và WIPO trước khi đăng ký tên miền, tạo store listing; không dùng "chính thức/official"; chuẩn bị tên dự phòng | CXM |
| K-IP-02 | "MU Coin" | Cao | Ghép "MU" với "Coin": dễ hiểu là tiền tệ của CLB hoặc tài sản mã hóa; §13.1 đã nêu tên không làm mô hình hợp pháp | [ĐÃ CHỐT] HM-LEGAL-011; LQ-16 | CXM |
| K-IP-03 | "Red Devils Match" | Trung bình–cao | "Red Devils" là biệt danh gắn với CLB (§1.4 dùng làm yếu tố nhận diện) | [ĐÃ CHỐT] HM-LEGAL-011; tra cứu | CXM |
| K-IP-04 | "My Old Trafford" | Cao | Tên sân của CLB; §0.2.8 hạn chế hình ảnh sân vận động; dễ ngụ ý sản phẩm của CLB | [ĐÃ CHỐT] HM-LEGAL-011; tra cứu | CXM |
| K-IP-05 | "Manucian" (AI Manucian, Manucian Identity, True Manucian) | Trung bình | Nguồn gốc, tình trạng đăng ký chưa tra cứu | [ĐÃ CHỐT] tra cứu | CXM |
| K-IP-06 | Crest, logo, áo đấu, ảnh sân | Cao | §0.2.8, §25.6; K-PF-15 | [ĐÃ CHỐT] mỗi asset trong build có nguồn và license trong manifest; CI chặn asset thiếu license | VB |
| K-IP-07 | Tên, hình ảnh cầu thủ | Cao khi dùng thương mại | BLDS Đ32 [S9]: dùng hình ảnh phải được đồng ý, mục đích thương mại phải trả thù lao trừ thỏa thuận khác; ngoại lệ hình ảnh từ hoạt động công cộng như thi đấu thể thao nếu không tổn hại danh dự | [ĐÃ CHỐT] không dùng hình, tên cầu thủ trong cosmetic, badge, quảng bá, store; tên cầu thủ chỉ xuất hiện trong dữ liệu provider và UGC | TC |
| K-IP-08 | Fixture list, dữ liệu live | Trung bình–cao | Quyền phụ thuộc hợp đồng provider (DEC-003); vụ Football Dataco v Yahoo (C-604/10) chỉ liên quan EU [S27]; tình trạng cấp phép ngoài EU: CXM | [ĐÃ CHỐT] hợp đồng ghi rõ redistribution trong app/web, dùng cho prediction và AI, lưu raw payload, attribution | TC/CXM |
| K-IP-09 | Bài báo, nội dung có bản quyền cho AI KB | Cao nếu sao chép hoặc hiển thị nguyên văn | K-VN-12; Luật SHTT 131/2025 [S10] thêm ngoại lệ cho nghiên cứu, thử nghiệm, huấn luyện AI với điều kiện "không ảnh hưởng bất hợp lý" đến quyền chủ thể; RAG hiển thị lại nội dung có thuộc ngoại lệ không: cần luật sư xác nhận | [ĐÃ CHỐT] chỉ nạp nguồn có rights_status ∈ {licensed, own, public_domain, cc_by_sa}; loại nguồn unknown | TC |
| K-IP-10 | Wikipedia | Trung bình | Văn bản theo CC BY-SA; ghi công bằng link hoặc danh sách tác giả; bản sửa đổi cấp phép CC BY-SA 4.0; media có giấy phép riêng [S26] | [ĐÃ CHỐT] citation hiển thị link và giấy phép; không nạp ảnh Wikipedia; LQ-23 về share-alike | VB |

#### K.4 Yêu cầu phát sinh

| ID | Yêu cầu | Nhãn | Truy vết |
|---|---|---|---|
| HM-LEGAL-001 | Flag server `legal.revenue_features.enabled` (mặc định false) chặn mọi API mua, subscription, MU Coin, quảng cáo, Fan Shop (lỗi FEATURE_DISABLED); bật cần dual approval và số Giấy phép MXH trong config. | [ĐÃ CHỐT theo 02] | K-VN-02 |
| HM-LEGAL-002 | `users.verification_status` ∈ {unverified, vn_phone_verified, eid_verified}; server (REST và WebSocket) từ chối các hành động trong `auth.verification.required_actions` khi unverified. | [ĐÃ CHỐT theo 02] | K-VN-04 |
| HM-LEGAL-003 | Ngày sinh bắt buộc khi đăng ký, không hiển thị công khai; chặn tạo tài khoản dưới `auth.min_age_years`; họ tên pháp lý lưu mã hóa, tách khỏi nickname. | [ĐÃ CHỐT theo 02] | K-VN-04, 05 |
| HM-LEGAL-004 | Hàng đợi "Yêu cầu pháp lý" trong admin: loại (takedown, user_info, account_lock), cơ quan, kênh nhận, received_at, deadline_at tính từ config, trạng thái, người xử lý, bằng chứng, audit; cảnh báo khi còn 25% thời hạn; vai trò mới Compliance Officer (§16.1). | [ĐÃ CHỐT] | K-VN-07 |
| HM-LEGAL-005 | Thêm lý do báo cáo `illegal_vn` ("Vi phạm pháp luật Việt Nam") vào §6.3, SLA theo `modr.illegal_content.user_complaint_deadline_hours`. | [ĐÃ CHỐT] | K-VN-07 |
| HM-LEGAL-006 | Khi xóa tài khoản: xóa hoặc ẩn danh hồ sơ, UGC; giữ bản ghi pháp lý tối thiểu (định danh tài khoản, số điện thoại, thời điểm đăng nhập/đăng xuất, IP, nhật ký xử lý nội dung) trong `data.retention.legal_hold_days`, chỉ Compliance Officer truy cập, tự xóa khi hết hạn. | [ĐÃ CHỐT theo 02] | K-VN-06, K-PF-08 |
| HM-LEGAL-007 | Xóa tài khoản trong app (Profile → Cài đặt) và trên web; xác thực lại; nêu dữ liệu bị giữ và lý do; nhắc hủy subscription; thu hồi token Sign in with Apple; xác nhận khi hoàn tất trong `privacy.dsr.deletion_deadline_days`. | [ĐÃ CHỐT] | K-PF-08, K-VN-16 |
| HM-LEGAL-008 | `user_consents.consent_type` tối thiểu: terms, privacy_notice, analytics, marketing, ai_third_party, rdm_pool; không tick sẵn; rút đồng ý có hiệu lực trong hạn K-VN-16. | [ĐÃ CHỐT] | K-VN-14, 17, K-PF-10 |
| HM-LEGAL-009 | Header màn hình chính hiện "Hang MU" và dòng "Mạng xã hội" (cỡ chữ 2/3); màn "Thông tin liên hệ" đọc thông tin pháp lý từ config. | [ĐÃ CHỐT theo 02] | K-VN-10 |
| HM-LEGAL-010 | Kiểm tra nickname, tên nhóm, tên Fan Squad với `legal.name_denylist.press_terms` (khớp theo từ, có dấu và không dấu). | [ĐÃ CHỐT theo 02] | K-VN-10 |
| HM-LEGAL-011 | API path, enum DB, sự kiện analytics, tên feature flag dùng mã trung tính (vd. `premium_currency`, `fan_match`, `showcase`, `ai_assistant`); tên hiển thị lấy từ i18n/config để đổi tên không cần migration. | [ĐÃ CHỐT] | K-IP-01…05 |
| HM-LEGAL-012 | Trước câu hỏi AI đầu tiên: màn đồng ý `ai_third_party` nêu nhà cung cấp, nơi xử lý, dữ liệu gửi đi; không đưa số điện thoại, email, họ tên pháp lý vào prompt; mọi câu trả lời gắn nhãn "Do AI tạo". | [ĐÃ CHỐT theo 02] | K-PF-10, K-VN-15, 18 |
| HM-LEGAL-013 | Bản build gửi store không chứa code bật được từ server cho RDM Date mode, mua MU Coin, Fan Shop khi chưa được duyệt; nếu buộc phải có, mô tả trong Notes for Review. | [ĐÃ CHỐT theo 02] | K-PF-04 |
| HM-LEGAL-014 | Sổ đăng ký nhà cung cấp, SDK: dữ liệu, mục đích, quốc gia lưu trữ, trạng thái hồ sơ chuyển dữ liệu xuyên biên giới; CI chặn SDK ngoài danh sách. | [ĐÃ CHỐT] | K-VN-15, K-PF-11 |
| HM-LEGAL-015 | Nhật ký rà soát chính sách (URL, ngày cập nhật của nguồn, người rà soát, ngày) bắt buộc trước mỗi lần submit và theo `legal.policy_recheck.interval_days`. | [ĐÃ CHỐT] | §27 |
| HM-LEGAL-016 | Phần thưởng prediction, quiz, challenge chỉ là badge, cosmetic, Fan Point; cấu hình giải thưởng có giá trị ngoài app bị chặn khi `legal.prizes.enabled=false`. | [ĐÃ CHỐT theo 02] | K-VN-21, K-PF-12 |

Change Request (chưa duyệt), chỉ là phương án để PO cân nhắc, không phải scope: CR-018 tách Date mode sang ứng dụng riêng 18+ (DEC-004); CR-019 quảng cáo qua mạng quảng cáo bên thứ ba (DEC-057); CR-020 giải thưởng hiện vật cho leaderboard (DEC-056).

#### K.5 Câu hỏi cho luật sư

A. Cấp phép và vận hành mạng xã hội
- LQ-01: Hang MU (feed, bình luận, chat 1:1 và nhóm, Fan Squad, Match Room) có là "mạng xã hội" theo NĐ 147 Đ3 k25? Closed beta không thu phí có cần Giấy xác nhận thông báo trước khi mở cho người dùng thật?
- LQ-02: Cách hiểu ngưỡng Đ24 k6(a) và phương pháp đo "người sử dụng thường xuyên" được chấp nhận?
- LQ-03: "Hoạt động có phát sinh doanh thu dưới mọi hình thức" có gồm IAP, subscription qua Apple/Google, MU Coin, cosmetic, quảng cáo, Fan Shop? Thời gian dự kiến xin Giấy phép?
- LQ-04: Cơ quan tiếp nhận hồ sơ, yêu cầu gỡ bỏ và báo cáo hiện hành (NĐ 147 ghi Bộ Thông tin và Truyền thông) sau sắp xếp bộ máy 2025?
- LQ-05: NĐ 147 Đ26 k2 có áp dụng khi dịch vụ chủ yếu qua app? Luật ANM 2025 Đ25 k3: phạm vi dữ liệu, thời hạn lưu tại Việt Nam, văn bản hướng dẫn đã ban hành chưa; có được dùng CDN, backup, LLM ở nước ngoài?
- LQ-06: Ánh xạ "Điều 8 Luật An ninh mạng" (luật 2018, hết hiệu lực 01/07/2026) trong NĐ 147 sang Luật ANM 2025; cách xác thực yêu cầu nhận qua điện thoại; ai được ký cung cấp dữ liệu người dùng?

B. Tài khoản, tuổi, trẻ em
- LQ-07: Tài khoản chưa xác thực số điện thoại được làm gì (đọc, reaction, chat 1:1, prediction, hỏi AI)? "Chia sẻ thông tin" có gồm tin nhắn riêng?
- LQ-08: Người không có số di động Việt Nam: doanh nghiệp tư nhân xác thực bằng số định danh cá nhân như thế nào; có được từ chối phục vụ?
- LQ-09: Mức xác minh "họ và tên, ngày sinh" khi đăng ký; có được chỉ hiển thị nickname?
- LQ-10: Có được đặt tuổi tối thiểu toàn app (16 hoặc 18) và từ chối người dưới 16 thay vì cơ chế cha mẹ đăng ký? Có nghĩa vụ xác minh tuổi?
- LQ-11: RDM: cohort 16–17 (Friend mode) phát sinh nghĩa vụ riêng nào; dữ liệu Date mode có thuộc dữ liệu nhạy cảm; phương thức age assurance nào hợp lệ khi Luật 91 Đ29 cấm yêu cầu ảnh, video giấy tờ tùy thân?

C. Dữ liệu cá nhân
- LQ-12: Hang MU có được miễn trừ Luật 91 Đ38? Cần bao nhiêu hồ sơ đánh giá tác động và hồ sơ chuyển dữ liệu xuyên biên giới (LLM, APNs/FCM, SMS, Sentry, analytics, email); ngoại lệ nào của NĐ 356 Đ17 áp dụng?
- LQ-13: Moderator xem tin nhắn riêng bị báo cáo, quét tự động spam hoặc CSAM trong DM cần hình thức đồng ý nào?
- LQ-14: Phạm vi dữ liệu được giữ 02 năm sau khi xóa tài khoản và cách thông báo để phù hợp yêu cầu xóa của Apple, Google?

D. Game, tiền ảo, giải thưởng, thương mại
- LQ-15: Quiz, prediction, challenge, leaderboard, Battle Pass, Fan Point có bị coi là "trò chơi điện tử trên mạng" (G1–G4)? Hệ quả về giới hạn giờ chơi, vật phẩm ảo?
- LQ-16: Phân loại MU Coin mua qua IAP (đơn vị ảo, tiền trả trước, tài sản số theo Luật Công nghiệp công nghệ số 71/2025: CXM); hoàn tiền; không hết hạn; tên có chữ "Coin"?
- LQ-17: Giải thưởng có giá trị cho prediction, quiz miễn phí là khuyến mại, trò chơi có thưởng hay đặt cược? Điều kiện thiết kế để tránh bị coi là cá cược?
- LQ-18: Fan Shop: nghĩa vụ theo Luật TMĐT 2025, NĐ 248/2026 với app bán hàng của chính doanh nghiệp; đổi trả, hóa đơn; Hang MU có thành "mạng xã hội có hoạt động thương mại điện tử"?
- LQ-19: Quảng cáo và nội dung tài trợ do người dùng đăng: nghĩa vụ theo Luật Quảng cáo sửa đổi Đ23 và Luật 91 về quảng cáo?
- LQ-20: Thuế với doanh thu IAP qua Apple, Google và quảng cáo (chỉ gắn cờ, CXM).

E. Sở hữu trí tuệ và AI
- LQ-21: Tra cứu "MU", "MANCHESTER UNITED", "MAN UTD", "RED DEVILS", "OLD TRAFFORD", "MANUCIAN" tại Việt Nam và các thị trường phát hành; rủi ro của "Hang MU", "MU Coin", "Red Devils Match", "My Old Trafford"; câu "ứng dụng của người hâm mộ, không liên kết với CLB" có giảm rủi ro; có nên xin license?
- LQ-22: Điều khoản tối thiểu trong hợp đồng data provider và có cần license fixture list riêng?
- LQ-23: AI Manucian: nghĩa vụ theo Luật AI 134/2025 và Luật 91 Đ30; RAG hiển thị trích dẫn báo chí có thuộc ngoại lệ Luật SHTT 131/2025; share-alike của CC BY-SA với câu trả lời dùng Wikipedia?
- LQ-24: Giới hạn dùng tên, hình ảnh cầu thủ trong UGC, badge, câu trả lời AI, thông báo (BLDS Đ32)?

#### Sources (trang đã mở ngày 08/11/2026)

- [S1] NĐ 147/2024/NĐ-CP: trang văn bản https://vanban.chinhphu.vn/?classid=1&docid=211654&pageid=27160 (PDF ký số dạng ảnh); bản Công báo số 1261+1262 ngày 20/11/2024 có lớp chữ: https://legalzone.vn/wp-content/uploads/legal-sources/social-media-speech/nghi-dinh-147-2024-nd-cp-internet-thong-tin-mang-phan-1.pdf và https://legalzone.vn/wp-content/uploads/legal-sources/social-media-speech/nghi-dinh-147-2024-nd-cp-internet-thong-tin-mang-phan-2.pdf
- [S2] Luật An ninh mạng 116/2025/QH15 (bản .docx do Apolat Legal đăng): https://apolatlegal.com/wp-content/uploads/2026/08/Luat-116-2025-QH15.docx
- [S3] Luật 91/2025/QH15: trang văn bản https://vanban.chinhphu.vn/?classid=1&docid=214590&pageid=27160&typegroup= ; nội dung (thứ cấp) https://hethongphapluat.com/luat-bao-ve-du-lieu-ca-nhan-2025 , https://hethongphapluat.com/luat-bao-ve-du-lieu-ca-nhan-2025/dieu-24 , https://hethongphapluat.com/luat-bao-ve-du-lieu-ca-nhan-2025/dieu-29 , https://hethongphapluat.com/luat-bao-ve-du-lieu-ca-nhan-2025/dieu-30 , https://hethongphapluat.com/luat-bao-ve-du-lieu-ca-nhan-2025/dieu-38
- [S4] NĐ 356/2025/NĐ-CP (thứ cấp): https://ketoananpha.vn/nghi-dinh-356-2025-nd-cp
- [S5] Luật Trí tuệ nhân tạo 134/2025/QH15 (tóm tắt): https://apolatlegal.com/vi/laws/luat-tri-tue-nhan-tao-2025-so-134-2025-qh15/
- [S6] Luật Quảng cáo sửa đổi 75/2025/QH15 (PDF trên cổng TP Hà Nội): https://storage-vnportal.vnpt.vn/gov-hni/7218/VanBan/2025/7/30/LU%E1%BA%ACT%20S%E1%BB%ACA%20%C4%90%E1%BB%94I%20B%E1%BB%94%20SUNG%20LU%E1%BA%ACT%20QU%E1%BA%A2NG%20C%C3%81O.pdf
- [S7] Luật TMĐT 122/2025/QH15, NĐ 248/2026/NĐ-CP: https://luatvietnam.vn/tin-van-ban-moi/da-co-luat-thuong-mai-dien-tu-2025-so-122-2025-qh15-186-106402-article.html ; https://moit.gov.vn/tin-tuc/bo-cong-thuong-pho-bien-luat-thuong-mai-dien-tu-va-nghi-dinh-so-248-2026-nd-cp.html
- [S8] NĐ 239/2026/NĐ-CP (bản tin KPMG 07/2026): https://assets.kpmg.com/content/dam/kpmgsites/vn/pdf/2026/07/decree-239-on-trade-promotion-vi.pdf.coredownload.inline.pdf
- [S9] BLDS 2015 Đ32 (trích lại): https://lsvn.vn/quyen-cua-ca-nhan-doi-voi-hinh-anh-a27361.html
- [S10] Luật SHTT sửa đổi 131/2025/QH15 (tóm tắt): https://luatvietan.vn/luat-sua-doi-luat-so-huu-tri-tue-2025.html
- [S11] Apple App Review Guidelines: https://developer.apple.com/app-store/review/guidelines/
- [S12] Apple, "Upcoming: New age rating content descriptors" (02/11/2026): https://developer.apple.com/news/?id=yxkh08us
- [S13] Apple, Age ratings values and definitions: https://developer.apple.com/help/app-store-connect/reference/app-information/age-ratings-values-and-definitions/
- [S14] Apple, Offering account deletion in your app: https://developer.apple.com/support/offering-account-deletion-in-your-app/
- [S15] Apple, App Privacy Details: https://developer.apple.com/app-store/app-privacy-details/ ; Privacy updates for App Store submissions: https://developer.apple.com/news/?id=r1henawx
- [S16] Google Play, account deletion: https://support.google.com/googleplay/android-developer/answer/13327111
- [S17] Google Play, User Generated Content: https://support.google.com/googleplay/android-developer/answer/9876937
- [S18] Google Play, Data safety: https://support.google.com/googleplay/android-developer/answer/10787469
- [S19] Google Play, Payments: https://support.google.com/googleplay/android-developer/answer/9858738
- [S20] Google Play, Child Safety Standards: https://support.google.com/googleplay/android-developer/answer/14747720
- [S21] Google Play, Real-Money Gambling, Games, and Contests: https://support.google.com/googleplay/android-developer/answer/9877032
- [S22] Google Play, Age-Restricted Content and Functionality: https://support.google.com/googleplay/android-developer/answer/16302250
- [S23] Google Play, incidental dating or matchmaking features: https://support.google.com/googleplay/android-developer/answer/16838200
- [S24] Google Play, Intellectual Property: https://support.google.com/googleplay/android-developer/answer/9888072
- [S25] Google Play, Impersonation: https://support.google.com/googleplay/android-developer/answer/9888374
- [S26] Wikipedia, Reusing Wikipedia content: https://en.wikipedia.org/wiki/Wikipedia:Reusing_Wikipedia_content
- [S27] Wikipedia, Football DataCo: https://en.wikipedia.org/wiki/Football_DataCo
- Chưa mở được hoặc chỉ thấy qua kết quả tìm kiếm (CXM): NĐ 06/2017/NĐ-CP về đặt cược; chi tiết Luật Công nghiệp công nghệ số 71/2025/QH15; NĐ 142/2026/NĐ-CP về gắn nhãn AI; nghị định hướng dẫn Luật ANM 2025; toàn văn NĐ 248/2026; khả dụng tại Việt Nam của Apple Declared Age Range API và Google Play Age Signals API; danh sách quốc gia thanh toán thay thế của Google Play; điều khoản Football DataCo hiện hành; quy định thuế.
