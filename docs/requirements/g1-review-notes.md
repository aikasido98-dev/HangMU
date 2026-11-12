# Gói duyệt Register — gate G1

Người duyệt: PO (spec 31 §31.5). Agent soạn, không phê duyệt. Số liệu lấy từ `register.yaml` và `coverage.md` (sinh tự động).

## 1. Register

| Loại | Số lượng | Ghi chú |
| --- | --- | --- |
| Requirement (HM) | 489 | 484 MVP, 5 [V1]; gồm cả ID định nghĩa bằng gạch đầu dòng hoặc dòng tiêu đề bảng |
| Acceptance criterion (AC) | 381 | |
| Test case (TC) | 400 | |
| Màn hình | 95 | |
| Quyết định (DEC) | 57 | DEC-001…057, đủ dãy |
| Xác nhận bên ngoài (X) | 17 | spec 02 §2.6 |

Mọi requirement đang ở trạng thái **Draft**. Khi PO duyệt, trạng thái được ghi ở `docs/requirements/status.yaml` (lớp phủ, không bị mất khi sinh lại Register).

## 2. Câu hỏi PO cần trả lời ở G1

| # | Câu hỏi | Bằng chứng | Đề xuất của agent |
| --- | --- | --- | --- |
| G1-1 | 7 chương không định nghĩa HM nào: 01, 02, 03, 30, 31, 40, 41. Chương 03 có 10 AC và 8 TC nền tảng nhưng không có HM; HM nền tảng chỉ nằm ở P-F, P-G. Spec 31 §31.7 yêu cầu không chương nào thiếu yêu cầu | `coverage.md` §3 | Chấp nhận 02, 31, 40, 41 là chương quyết định/quy trình/tra cứu; cấp HM cho 01, 03, 30 qua CR hoặc chấp nhận HM của P-E, P-F, P-G, P-M là HM của các chương đó |
| G1-2 | 51 ID được nhắc nhưng không được định nghĩa ở đâu (bảng hay gạch đầu dòng), gồm HM-PROC-001…010, HM-RDM (9, [V2]), HM-QA-001…007, TC-PRED (7), HM-NFR (5), HM-COMM (4) | `coverage.md` §9 | Với ID v2.0 (P-A1 §A.3: HM-PROC, HM-QA, HM-NFR): định nghĩa lại hoặc đánh dấu Superseded; TC-PRED, HM-COMM: bổ sung dòng định nghĩa |
| G1-3 | 13 ID được định nghĩa ở hai chỗ trong các chương. Ví dụ: HM-NOTI-211 và HM-NOTI-212 dùng hai lần trong chương 17 với nghĩa khác nhau; HM-LEGAL-004 ở 18 và 20; AC-CHAT-02, AC-PRED-01 lặp lại ở phần ví dụ 30 §30.7 | `coverage.md` §10.1 | Chương sở hữu (spec 00 §0.7) giữ ID; dòng còn lại cấp ID mới; phần ví dụ ở 30 §30.7 chỉ trích, không định nghĩa |
| G1-4 | 186 ID có ở cả chương và phụ lục mà bảng ghi đè không nhắc tới. Đầu mỗi phụ lục ghi "đặc tả chính thắng khi có chỗ lệch", còn spec 00 §0.5 yêu cầu dừng và báo | `coverage.md` §10.2 | PO xác nhận một nguyên tắc chung: chương thắng toàn bộ dòng; agent chỉ dừng khi nội dung khác nhau về nghĩa |
| G1-5 | Mã module MINR (49 ID) không có trong danh sách spec 00 §0.8 | `coverage.md` §11 | Thêm MINR vào §0.8 (errata) |
| G1-6 | Spec 00 §0.8 ghi "ASM-001…036 và CR-001…024", nhưng spec dùng tới ASM-384 và CR-291 | đếm trên `docs/spec/v3` | Errata; mục mới tiếp từ ASM-385, CR-292 |
| G1-7 | Phần lớn HM chưa có AC liên kết: bảng AC của nhiều chương không ghi HM-ID; chỉ suy ra được 26 cặp qua TC | `coverage.md` §4–§8 | Agent lập bảng truy vết HM → AC → TC khi mở từng slice (spec 00 §0.6); PO xác nhận cách làm này thay cho việc sửa spec |

## 3. Quyết định Proposed đã mở

- [DEC-058](../decisions/proposed/DEC-058-registry-machine-schema.md): schema máy đọc của registry (kiểu, giá trị theo môi trường, khoảng cho phép, lớp duyệt, fail-safe).
- [DEC-059](../decisions/proposed/DEC-059-registry-values-vs-chapters.md): giá trị registry lệch chương sở hữu và khóa đã bỏ còn trong registry.

## 4. Ứng viên BLOCKER của slice sau (chưa kiểm chứng độc lập)

Agent đọc từng tệp đã đánh dấu các điểm dưới đây. Mỗi điểm sẽ được đối chiếu lại bản gốc và lập DEC Proposed khi mở slice tương ứng (Definition of Ready, spec 30 §30.8). PO có thể xử lý sớm.

| Slice | Vấn đề | Vị trí |
| --- | --- | --- |
| 01, 17 | Claim `age_band` trong token "chỉ `18_plus`" không còn đúng khi app mở cho mọi lứa tuổi (APR-002) | 03 §3.3, §3.15; P-F F.5 |
| 01, 17 | Onboarding dừng ở người dưới 18 tuổi; quy tắc tuổi tối thiểu của P-C (HM-AUTH-503, 505, 506; AC-AUTH-51) chưa có dòng ghi đè | 01:118; P-C:70, 81, 170 |
| 01, 17 | Chưa định nghĩa cách tài khoản trẻ đăng nhập bằng số phụ huynh chuyển sang số riêng khi tròn 16 tuổi | 22:32, 53, 198 |
| 01, 03 | AUTH-13 "Không phải tôi" tách số khỏi tài khoản cũ nhưng unique `uq_users_phone` vẫn áp với tài khoản `suspended` | 10:72, 88–89, 150 |
| 03, 05 | Tên vai trò và khóa permission ở chương 18 khác hoàn toàn chương 19 (chương sở hữu) | 18:463–475; 19:79–135 |
| 03 | Bootstrap super admin có thể kẹt nếu cả hai lời mời đầu tiên hết hạn | 19:66–71, 269, 375 |
| 07, 11 | Purpose đồng ý `chat_messaging` (chương 13) khác `dm_processing` (chương 20, chương sở hữu) | 13:129; 20:42, 55 |
| 07, 13, 17 | Thời hạn giữ `ai_feedback` của người dưới 18 tuổi: 180 ngày (16) hay 30 ngày (22) | 16:229, 242; 22 HM-MINR-502 |
| 08 | Trận nhập tay chưa có đường nhập tỷ số, nên không xác định được "người đã nhập tỷ số" phải khác người xác nhận | 14:202, 241–254; 19 M6 |
| 14, 17 | Không giờ yên lặng cho người dưới 18 tuổi trong pipeline thông báo, enum `suppress_reason` không có giá trị tương ứng | 17:19, 91–102, 215 |

## 5. Kết quả duyệt G1 — 12/11/2026, theo APR-003

| # | Quyết định |
| --- | --- |
| G1-1 | Chương 02, 31, 40, 41 là chương quyết định, quy trình, tra cứu: không cần HM. Yêu cầu của chương 01 nằm ở P-E (HM-NAV, HM-UX), của chương 03 ở P-F, P-G (HM-API, HM-DATA, HM-SEC), của chương 30 ở các AC/TC của từng chương; không cấp ID mới |
| G1-2 | HM-PROC, HM-QA, HM-NFR, HM-RDM (ID v2.0, P-A1 §A.3) coi là đã được thay bằng chương 31, 30, 03 §3.12 và backlog [V2]; không triển khai riêng. TC-PRED, HM-COMM còn thiếu dòng định nghĩa được viết khi mở slice 09–10 và 04 |
| G1-3 | Chương sở hữu (00 §0.7) giữ ID. HM-NOTI-211, HM-NOTI-212 giữ nghĩa mà chương 22, 18 và P-C trích (giờ yên lặng cho người dưới 18 tuổi; SMS phụ huynh); hai nghĩa còn lại của chương 17 được truy vết bằng mô tả trong bảng truy vết của slice 14. Phần ví dụ ở 30 §30.7 chỉ trích, không định nghĩa |
| G1-4 | Nguyên tắc chung: khi một ID có ở cả chương và phụ lục, dòng của chương thắng toàn bộ. Agent chỉ dừng khi hai dòng khác nhau về hành vi và chương không nói gì; trường hợp đó ghi DEC |
| G1-5 | Chấp nhận mã module MINR (chương 22) |
| G1-6 | Số mới tiếp từ ASM-385, CR-292, DEC-058 |
| G1-7 | Bảng truy vết HM → màn hình → API → bảng → TC được lập khi mở từng slice, trong tệp handoff của slice |

Register: 484 yêu cầu MVP chuyển sang **Approved** (`docs/requirements/status.yaml`); 5 yêu cầu [V1] giữ Draft. Slice 01 được mở.
