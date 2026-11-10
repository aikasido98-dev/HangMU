# P-A2 · Phụ lục A (phần 2) — Lỗi cấu trúc và mâu thuẫn của v2.0 cần sửa

> Phụ lục chi tiết P-A2 của Hang MU Master Specification v3.1 (kế thừa gói v2.1). Đặc tả chính (chương 00–41) thắng khi có chỗ lệch. Mọi nhãn [CẦN PHÊ DUYỆT] và [ĐỀ XUẤT MẶC ĐỊNH] cũ đã được giải quyết ở chương 02 (APR-001): nội dung không nằm trong bảng "Ghi đè v3.1" dưới đây là ĐÃ CHỐT; phương án nào khác với quyết định ở 02 thì không dùng; giá trị tham số cuối cùng nằm ở 40_Phu_luc_Cau_hinh. Số mục là số riêng của phụ lục này.

## Ghi đè v3.1

Không có mục bị thay thế. Phụ lục áp dụng nguyên văn, trừ nhãn đã nêu ở trên.

---


Các lỗi dưới đây nằm trong chính v2.0; mỗi dòng có trích dẫn nguyên văn và cách sửa để AI không phải tự diễn giải. Số thứ tự cũ được trích kèm ID mới theo Phụ lục A.3.

#### Lỗi cấu trúc và quản trị tài liệu

| # | Vị trí | Vấn đề | Bằng chứng | Đề xuất sửa |
|---|---|---|---|---|
| 1 | Toàn văn, §0.2 → §29 | Một dãy số 1–82 chạy xuyên chương, trộn luật bất biến, AC, bước pipeline, luồng người dùng, DoD và quy trình | §5.4 mở đầu "11. Người dùng đăng ký hợp lệ…"; §29 kết thúc "82. Giữ tài liệu sống…" | [SỬA LỖI TÀI LIỆU] Đánh số lại từng danh sách; chỉ trích dẫn bằng ID theo A.3 |
| 2 | Bìa, §0.1 | Tên nhãn thứ ba không thống nhất | Bìa: "CẦN CHỦ SẢN PHẨM PHÊ DUYỆT"; §0.1: "ĐÃ CHỐT theo 02" | [SỬA LỖI TÀI LIỆU] Chỉ dùng "ĐÃ CHỐT theo 02" (nghĩa: cần chủ sản phẩm phê duyệt) |
| 3 | Bìa, §0.1 so với toàn văn | Tuyên bố mọi yêu cầu đã phân loại, nhưng nhãn chính thức chỉ có ở §9.3 (6 hàng) và cột "Đã chốt" của §11.2 | "Mọi yêu cầu được phân loại thành: ĐÃ CHỐT, ĐÃ CHỐT, hoặc CẦN CHỦ SẢN PHẨM PHÊ DUYỆT" | Áp quy tắc nhãn A.2; PO duyệt Register bằng APR (DEC-031) |
| 4 | Prompt 00 bước 2 | Giao AI gắn cả nhãn ĐÃ CHỐT, trái định nghĩa ở §0.1 ("Đã được người dùng quyết định") | "Gắn nhãn mọi mục: ĐÃ CHỐT / ĐÃ CHỐT / ĐÃ CHỐT theo 02." | [SỬA LỖI TÀI LIỆU] "Đề xuất nhãn cho mọi mục; ĐÃ CHỐT chỉ lấy từ v2.0 hoặc từ APR" |
| 5 | §0.2 mục 1 (HM-GOV-001), §29 mục 82 (HM-PROC-010), Prompt 02 | Ba tên cho một cơ chế thay đổi, không có mẫu | "ghi vào Change Proposal"; "phải qua Change Request, version bump"; "'Optional proposal — not approved'" | [SỬA LỖI TÀI LIỆU] Thống nhất thành Change Request (CR) theo mẫu A.7.3 |
| 6 | Prompt 00 bước 3; §17.2 | Tên giai đoạn không thống nhất; "Phase" trùng nghĩa với pha P0–P7 của §23 | "Tạo scope MVP, V1, later"; §2: "V2/đánh giá sau"; "61. Phase 1: PostgreSQL managed…" | [SỬA LỖI TÀI LIỆU] Dùng MVP/V1/V2; §17.2 đổi thành "Bậc hạ tầng S1–S3" |
| 7 | §26 | Decision log thiếu trạng thái, owner, BLOCKER/NON-BLOCKER, phương án, hạn, dù §0.3 yêu cầu phân loại BLOCKER | Cột: "Mã / Quyết định cần chốt / Vì sao quan trọng" | Mẫu và phân loại DEC-001…012 ở A.7.1 |
| 8 | §5.2, COMM-02, §6.2, §7.2, §9.2, §13.4, §14.1, §11.5 mục 59 | Mục "cần duyệt" rải rác không có DEC tương ứng | "con số buffer cần chủ sản phẩm phê duyệt"; "(ngưỡng cần duyệt)"; "phải được chốt"; "trong SLA được định nghĩa" | Gán DEC theo danh sách ở A.7.1 |
| 9 | Bìa, §0.3, §27 | Không có lịch sử phiên bản, assumption log, mẫu CR, biên bản phê duyệt, thứ tự ưu tiên giữa v2.0 và phụ lục | Chỉ có dòng bìa "Phiên bản 2.0" (05/11/2026); §27: "lưu ngày kiểm tra và người phê duyệt" | A.2 (thứ tự ưu tiên), A.7 (mẫu) |
| 10 | §18.1, Prompt 03, 05, 06 | Stack ghi "đề xuất" nhưng prompt cố định công nghệ, AI sẽ coi là đã chốt | "18.1. Stack đề xuất"; "trên Python FastAPI + PostgreSQL + Redis"; "Hang MU Web bằng Next.js + TypeScript"; "Senior Flutter Engineer" | [SỬA LỖI TÀI LIỆU] Prompt ghi "theo ADR đã duyệt, mặc định §18.1"; ADR duyệt ở G0 |
| 11 | §7.4 | Contract realtime duy nhất mang nhãn đề xuất trong khi AC 21–25 (AC-CHAT-01…05) dựa vào nó | "7.4. WebSocket contract đề xuất" | Coi là ĐÃ CHỐT làm baseline; phụ lục API/realtime chốt schema |

#### Mâu thuẫn phạm vi giữa các mục

| # | Vị trí | Vấn đề | Bằng chứng | Đề xuất sửa |
|---|---|---|---|---|
| 12 | §2, §3, §7.3, §23 | Match Room vừa V1 vừa MVP | §2 V1: "Match room, quiz/challenges…"; §7.3: "tối đa một room chính thức của Hang MU cho MVP"; §23 P4: "1:1/group/room chat" | DEC-015 |
| 13 | §2, §10.2, §10.5, §25.5, §23 | Citation của AI vừa xếp V1 vừa là điều kiện của MVP | §2 V1: "AI RAG citations"; mục 43 (AC-AI-01): "phải có nguồn và timestamp"; §23 P4: "AI RAG, quota, citations" | DEC-027 |
| 14 | §11.2 hàng Tuổi | Mục chưa quyết định nằm trong cột "Đã chốt"; chữ "MVP" trái §2 (Red Devils Match ở V2); DEC-004 vẫn mở | "Tuổi — Từ 16 đã được nêu — Không ghép 16–17 với 18+. Cân nhắc MVP 18+ đến khi legal/child-safety duyệt." | [SỬA LỖI TÀI LIỆU] Chuyển hàng Tuổi sang ĐÃ CHỐT theo 02 (DEC-004); "MVP" thành "bản phát hành Red Devils Match đầu tiên (V2)". Trong lúc chờ áp HM-GOV-006, §11.4, §25.2 (flag OFF). Không đụng bốn hàng còn lại |
| 15 | §2 hàng MVP | Ghi "matching 16–17" là không làm, ngụ ý matching 18+ có thể vào MVP | "Không làm ở giai đoạn này … matching 16–17." | [SỬA LỖI TÀI LIỆU] "Không làm ở MVP: Red Devils Match ở mọi độ tuổi" |
| 16 | §3 Profile, Community | Bản đồ màn hình MVP chứa mục V1 hoặc chưa xếp phase | "Chỉnh profile, quyền riêng tư, subscription."; "Feed, chủ đề, nhóm, tìm kiếm."; "tham gia nhóm" | [SỬA LỖI TÀI LIỆU] Mỗi mục điều hướng gắn phase và feature flag theo A.5; nghĩa "nhóm", "chủ đề" theo A.6 |
| 17 | §3, §2, §18.3, COMM-01 | Notifications và Search là màn global nhưng không có phase; API Notifications nằm trong inventory "MVP"; Search không có API dù COMM-01 có nút Search | §3: "Tìm bài, người, nhóm, phòng trận."; "18.3. API inventory — MVP" gồm "GET /notifications" | A.5 dòng 13 và 42; DEC-013 |
| 18 | §3, §7.1 | Chat 1:1 và nhóm thuộc MVP nhưng không có lối vào trong bản đồ màn hình | Bảng §3 chỉ có "chat phòng trận" ở tab Match | Phụ lục UX bổ sung lối vào; không thêm tab thứ sáu (§3.1) |
| 19 | §6.1 | Filter cần rule xếp hạng trong khi câu kế tiếp cấm tự tạo rule | "Filter đề xuất: Mới nhất, Đang thảo luận, Theo dõi. Không tự tạo ranking phức tạp nếu chưa có rule." | A.5 dòng 6 (ẩn ở MVP) |
| 20 | COMM-03, COMM-02, §18.3 | Có sửa bài nhưng vòng đời bài không có trạng thái edited và inventory không có API sửa | "edit/delete nếu là chủ bài"; §18.3: "GET /feed, POST /posts, GET /posts/{id}, DELETE /posts/{id}" | Phụ lục API bổ sung endpoint sửa và quy tắc nhãn edited |
| 21 | §6.2, COMM-02 | Nhắc "bài private" khi audience control còn chờ duyệt | "feed không được lộ bài private"; "chọn audience nếu sản phẩm có audience control (cần duyệt)" | DEC-005; MVP một audience (A.5 dòng 10) |
| 22 | §2, §14.3, §14.4, §23 | Watch Party phần không có voice và Match Day Club không có phase; Match Day Club chồng lấn Match Room | §2 V2: "Watch Party voice"; §14.4: "Không gian theo trận với lịch hoạt động, poll, challenge, chat và recap." | A.5 dòng 41; định nghĩa A.6 |
| 23 | Tiêu đề §12, §12.2 | Hall of Fame chỉ có trong tiêu đề, không có nội dung | "12.2. Badges và Hall of Fame" (bảng chỉ liệt kê huy hiệu) | A.5 dòng 29; cần CR đặc tả |
| 24 | §23, §2 | Roadmap không khớp phạm vi | §23 P6: "Fan Shop physical goods" (§2 xếp V2); P4 chứa mục V1; quiz, huy hiệu, Fan Squad không thuộc pha nào | Bảng ánh xạ pha ở A.5 |
| 25 | §16, §2 | Admin có Finance Operator và Payment operations khi MVP chưa có thanh toán | "Xem giao dịch/refund theo phạm vi"; "Payment operations: transaction state…" | A.5 dòng 16 |
| 26 | §21, §22.1 | Event và test của tính năng V1 nằm chung danh sách, không gắn phase | §21: "paywall_viewed, purchase_started"; §22.1: "subscription sandbox" | Gắn phase cho từng event và test theo A.5 |

#### Mâu thuẫn mô hình điểm, tiền và thuật ngữ

| # | Vị trí | Vấn đề | Bằng chứng | Đề xuất sửa |
|---|---|---|---|---|
| 27 | §13.1, §17, §13.2 | Tiêu đề "Hai loại" nhưng có ba đơn vị; Fan Point dùng cho "leaderboard" lẫn với leaderboard prediction | "13.1. Hai loại điểm/coin"; Fan Point: "Điểm tiến trình, leaderboard"; §17: "score_ledger"; §13.2: "điểm prediction" | [SỬA LỖI TÀI LIỆU] "Ba loại đơn vị"; quan hệ theo DEC-055 |
| 28 | §12.3, §13.1 | Cosmetic mua bằng tiền thật hay bằng MU Coin/Fan Point | §12.3: "hiển thị giá tiền thật rõ ràng"; §13.1 MU Coin: "Mua cosmetic trong app." | DEC-007 () |
| 29 | §13.2, §13.1, §25.3 | Virtual gifts là chuyển giá trị giữa user, trái giới hạn P2P | "virtual gifts và stadium decoration"; "Không cash-out, không chuyển P2P." | Ngoài phạm vi tới khi DEC-007 và DEC-007 có kết quả |
| 30 | §13.3 | Gói ad-free ngụ ý có quảng cáo, nhưng quảng cáo không được đặc tả ở đâu | "ad-free 29.000đ/tháng." | [SỬA LỖI TÀI LIỆU] Gỡ khỏi danh sách giá minh họa; muốn có quảng cáo thì lập CR |
| 31 | §5.2, §0.2, §11.4, §25.2 | Thời điểm thu ngày sinh không đủ cho yêu cầu phân tách tuổi; không có tuổi tối thiểu toàn app | "ngày sinh chỉ khi cần age gate"; "Không dùng self-declared age đơn độc nếu rủi ro/luật yêu cầu xác minh" | DEC tuổi toàn app ở phụ lục an toàn |
| 32 | §17 (Matching) | Bảng Red Devils Match dùng chữ "match" trùng với trận bóng (Match Center, Match Room) | "match_profiles/match_sessions/matches" | [SỬA LỖI TÀI LIỆU] Đổi thành rdm_profiles, rdm_sessions, rdm_pairs (§17 cho phép chuẩn hóa tên nếu giữ semantics) |
| 33 | §3.1, §4.1, §12.2; §5.3, §9.4; §7.2, §16.1 | Một từ hai nghĩa: badge, challenge, admin | "Badge chỉ hiện số thông báo chưa đọc"; "CAPTCHA/risk challenge"; "Không có quyền admin toàn hệ thống trong group." | Dùng thuật ngữ ở A.6 |
| 34 | §1.3, §16.2, §3.1 và COMM-01 | Từ mơ hồ hoặc không nhất quán | "Match room, thống kê, squad"; "filter severity/type/age"; "5 tab cố định Home, Community, Match, AI, Profile" so với "tiêu đề Cộng đồng" | ASM-003; phụ lục moderation chốt nghĩa "age"; phụ lục UX chốt nhãn hiển thị tab, đổi nhãn cần PO xác nhận vì §3.1 cố định |
