# Hang MU — Master Specification v3.1 (bản chốt để phát triển)

Ngày: 10/11/2026 · Trạng thái: baseline G0 theo APR-001, điều chỉnh bởi APR-002 · Thay thế: Master Specification v3.0, Master Specification v2.0 (05/11/2026), gói phụ lục v2.1 và các decision log trước đó.

# 0. Hướng dẫn sử dụng, luật bất biến và quy ước

## 0.1. Tài liệu này là gì

Đây là đặc tả sản phẩm và kỹ thuật cuối cùng để AI agent phát triển và kiểm thử Hang MU. Ứng dụng là cộng đồng người hâm mộ Manchester United, ưu tiên thị trường Việt Nam: app iOS/Android bằng Flutter, admin web bằng Next.js, backend FastAPI + PostgreSQL. Mọi quyết định còn mở đã được chốt ở chương 02.

Tài liệu có hai phần:

| Phần | Gồm | Vai trò |
| --- | --- | --- |
| Đặc tả chính | Chương 00–41 | Quy định hành vi, luật nghiệp vụ, giá trị tham số, phạm vi. AI làm theo phần này |
| Phụ lục chi tiết | Các tệp `P-*` (kế thừa gói v2.1, đã căn chỉnh) | Bảng đầy đủ: DDL, endpoint, màn hình, state machine, test case, tham số. Đầu mỗi phụ lục có bảng "Ghi đè v3.0" nêu chỗ đã bị đặc tả chính thay thế |

Không dùng bản v2.0 (PDF) hoặc gói v2.1 cũ làm nguồn để code. Nguồn gốc của từng yêu cầu được ghi ở bảng truy vết trong 41_Phu_luc_Tra_cuu.

## 0.2. Cách nạp cho AI agent

| Khi làm | Nạp |
| --- | --- |
| Mọi phiên | 00, bảng tóm tắt của 02, chương module đang làm |
| Backend, API, WebSocket, dữ liệu | Thêm 03 và các phụ lục F, G, D liên quan |
| Giao diện mobile hoặc admin | Thêm mục 1.6 của 01 và phụ lục E |
| Kiểm thử | Thêm 30 và phụ lục M |
| Lập kế hoạch slice | Thêm 31 và 01 |
| Tra tham số | 40_Phu_luc_Cau_hinh |

Tệp gộp `HangMU_Master_Spec_v3.1.md` dùng để đọc tổng thể và lưu trữ. Không cần nạp toàn bộ tệp này vào một phiên.

## 0.3. Nhãn

| Nhãn | Ý nghĩa | Quy tắc cho AI |
| --- | --- | --- |
| (không nhãn) = ĐÃ CHỐT | Đã được duyệt theo APR-001 | Làm đúng như viết. Muốn đổi thì qua CR có APR |
| [XNBN] | Cần xác nhận bên ngoài (luật sư, hợp đồng nhà cung cấp, kho ứng dụng) trước gate ghi kèm (danh sách ở 2.6) | Không chặn code. Code theo phương án an toàn đã ghi; công tắc là flag hoặc tham số |
| [V1], [V2] | Ngoài MVP | Không thiết kế chi tiết, không viết code. Bản phát hành không được chứa đường code bật được tính năng này |

Chi tiết kỹ thuật nội bộ mà spec không quy định do agent chọn theo quy ước ở 03 và 31, Tech Lead duyệt qua PR. Ví dụ: tên hàm, cách chia file trong một module, thư viện phụ nằm trong khuôn khổ ADR. Ngược lại, hành vi người dùng thấy được, dữ liệu, contract, luật nghiệp vụ và giá trị số chỉ được lấy từ spec.

## 0.4. Luật bất biến (HM-GOV-001 → HM-GOV-010)

| ID | Luật |
| --- | --- |
| HM-GOV-001 | Không tạo tính năng ngoài phạm vi. Thấy cần thì ghi Change Request (CR), không tự đưa vào sản phẩm |
| HM-GOV-002 | Không tự đổi tên tính năng đã chốt hay mục tiêu sản phẩm. Tên hiển thị lấy từ bảng chuỗi (DEC-011) |
| HM-GOV-003 | Không bịa dữ liệu thật: số liệu người dùng, kết quả trận, lịch thi đấu, giá bán, chính sách pháp lý, số liệu hiệu năng. Seed và test dùng dữ liệu hư cấu |
| HM-GOV-004 | Không tiền thật, phần thưởng tiền, cá cược, đổi tiền mặt, giao dịch P2P hay pay-to-win trong Dự đoán |
| HM-GOV-005 | Không phát livestream hay phát lại trận đấu. Match Room chỉ có chữ |
| HM-GOV-006 | App mở cho mọi lứa tuổi (APR-002). Người dưới 18 tuổi luôn được bảo vệ theo chương 22: dưới 16 tuổi do cha mẹ đăng ký, giới hạn thời gian chơi, ma trận hạn chế, không bao giờ để người lớn chưa quen biết liên lạc riêng với trẻ. Tính năng kết nối fan [V2] chỉ dành cho người 18+, cần đồng ý hai chiều |
| HM-GOV-007 | Người dùng không tự phong quyền Admin hay Moderator. Không bán quyền quản trị hay danh hiệu thành tích |
| HM-GOV-008 | Không đưa logo, crest, áo đấu, ảnh cầu thủ, ảnh sân, bài viết, video hay thống kê độc quyền của bên khác vào production khi chưa xác minh quyền. Dữ liệu trận chỉ gồm dữ kiện công khai (lịch, giờ, trạng thái, tỷ số, bảng xếp hạng) lấy từ API miễn phí hoặc nhập tay (APR-002, DEC-003); không cào website. Tên cầu thủ chỉ xuất hiện trong dữ liệu trận, trong kho tri thức do đội nội dung Hang MU tự viết về sự nghiệp công khai của cầu thủ (không ảnh), và trong nội dung người dùng tạo |
| HM-GOV-009 | Không dựng microservices, Kafka, sharding hay hạ tầng đắt tiền chỉ vì dự đoán tương lai. Chỉ tách khi có số đo và lý do |
| HM-GOV-010 | Mọi hành động ảnh hưởng tới dữ liệu, tiền hoặc quyền truy cập phải có phân quyền ở server, audit trail và xử lý idempotency |

## 0.5. Thứ tự ưu tiên khi mâu thuẫn

1. Luật bất biến (0.4).
2. Quyết định ở chương 02. Quyết định có APR mới hơn thắng.
3. Chương sở hữu định nghĩa (bảng 0.7), chỉ với phần chương đó sở hữu.
4. Giá trị tham số trong 40_Phu_luc_Cau_hinh. Giá trị này phải trùng với giá trị ghi trong chương.
5. Phụ lục chi tiết `P-*`, trừ những chỗ bảng "Ghi đè v3.0" đã thay thế.

Hai chương mâu thuẫn nhau, hoặc giá trị trong chương khác registry, hoặc phụ lục khác đặc tả chính mà không có trong bảng ghi đè: dừng phần việc đó và báo theo 0.6. Không tự chọn.

## 0.6. Khi thấy thiếu hoặc mâu thuẫn

- **BLOCKER** (không thể làm đúng hoặc an toàn nếu thiếu câu trả lời):
  - dừng phần việc đó;
  - ghi câu hỏi vào `docs/decisions/` ở trạng thái Proposed, kèm 2–3 phương án;
  - báo Tech Lead;
  - làm tiếp phần việc khác.
- **NON-BLOCKER:**
  - chọn phương án an toàn hơn, đặt sau flag hoặc tham số;
  - ghi giả định ASM gồm nội dung, lý do, tác động nếu sai, người duyệt;
  - Tech Lead duyệt trong PR.
- **Luôn áp dụng:**
  - không bịa dữ liệu thật;
  - không tự đánh dấu một yêu cầu là xong khi chưa có evidence test;
  - trước khi code một slice phải có bảng truy vết: yêu cầu → màn hình → API → bảng dữ liệu → test case.

## 0.7. Bản đồ chương và quyền sở hữu

Mỗi bảng dữ liệu, endpoint, sự kiện, loại thông báo và tham số được định nghĩa ở đúng một chương. Chương khác chỉ tham chiếu.

| Tệp | Nội dung, phần sở hữu |
| --- | --- |
| 00_Huong_dan_va_Luat_bat_bien | Cách dùng, luật bất biến, nhãn, thứ tự ưu tiên, luật dừng, quy ước ID |
| 01_San_pham_va_Pham_vi | Tầm nhìn, trụ cột, persona, nguyên tắc trải nghiệm, ma trận phạm vi, nền tảng, giai đoạn phát hành, IA và điều hướng, design system |
| 02_Quyet_dinh_da_chot | DEC-001…057, APR-001, danh sách [XNBN] |
| 03_Kien_truc_va_Ha_tang | Ranh giới module; quy ước API, lỗi, phân trang, idempotency; token và scope; giao thức WebSocket; outbox và job; bảng dùng chung; flag và cấu hình; upload; cloud và môi trường; CI/CD; bảo mật nền; quan sát; NFR, tải, chi phí |
| 10_AUTH_Tai_khoan | Đăng ký, đăng nhập OTP (kể cả bằng số của phụ huynh), khai ngày sinh, phiên, thiết bị, trạng thái tài khoản, tài khoản review store |
| 11_PROF_Ho_so_Theo_doi | Hồ sơ, nickname, mức hiển thị, theo dõi |
| 12_COMM_Cong_dong_Media_Tim_kiem | Feed, bài viết, bình luận, Like, chia sẻ, pipeline media, tìm kiếm |
| 13_CHAT_Tin_nhan_Match_Room | Hội thoại 1:1 và nhóm, chính sách nhắn tin, lời mời, Match Room |
| 14_MATCH_Match_Center | Adapter provider, giải, đội, trận, sự kiện, đội hình, bảng xếp hạng, đồng bộ |
| 15_PRED_Du_doan_Leaderboard | Vòng đời dự đoán, deadline, chấm điểm, ledger, leaderboard |
| 16_AI_Manucian | Chế độ trả lời, kho tri thức, truy hồi, tool, an toàn, quota, gateway LLM, eval |
| 17_NOTI_Thong_bao | Catalog thông báo, push token, trung tâm thông báo, tùy chọn |
| 18_MODR_An_toan_Kiem_duyet | Báo cáo, ma trận chặn, lọc tự động, kiểm duyệt trước, mức độ và SLA, xử phạt, kháng nghị, S0, yêu cầu của cơ quan có thẩm quyền |
| 19_ADM_Admin | Tài khoản nhân sự, vai trò và quyền, các màn admin, duyệt hai người, audit |
| 20_PRIV_Quyen_rieng_tu_Tuan_thu | Đồng ý, xuất dữ liệu, xóa tài khoản, lịch lưu giữ, kho pháp lý, nghĩa vụ hiển thị theo NĐ 147, trang pháp lý |
| 21_ANL_Analytics | Từ điển sự kiện, envelope, đồng ý, pipeline, dashboard, chỉ số |
| 22_MINR_Tre_em_Phu_huynh_Thoi_gian_choi | Nhóm tuổi, cha mẹ đăng ký và Khu vực phụ huynh, giới hạn thời gian chơi, ma trận hạn chế theo nhóm tuổi, nội dung `adults_only`, AI cho trẻ em |
| 30_QA_Kiem_thu_Phat_hanh | Chiến lược test, môi trường và dữ liệu test, test double, quality gate, mức độ lỗi, tiêu chí release, ma trận thiết bị |
| 31_PROC_Quy_trinh_giao_AI | Repo, AGENTS.md, giao thức phiên, cổng duyệt, kế hoạch slice, CR, ASM, APR |
| 40_Phu_luc_Cau_hinh | Registry đầy đủ của tham số và flag |
| 41_Phu_luc_Tra_cuu | Glossary, backlog V1/V2, truy vết v2.0 → v3.1 |
| P-A1 … P-N3, P-IV | Phụ lục chi tiết kế thừa v2.1 |

## 0.8. Quy ước ID

| Loại | Định dạng | Quy tắc |
| --- | --- | --- |
| Yêu cầu | `HM-<MOD>-NNN` | Giữ ID đã có. ID mới tiếp số lớn nhất của MOD đó. Không tái sử dụng |
| Acceptance criterion | `AC-<MOD>-NN` | Viết theo Given/When/Then |
| Test case | `TC-<MOD>-NNN` | Mỗi TC trỏ tới ít nhất một AC hoặc HM |
| Màn hình | `<MOD>-NN` | Theo phụ lục E |
| Quyết định, giả định, thay đổi, phê duyệt | `DEC-NNN`, `ASM-NNN`, `CR-NNN`, `APR-NNN` | Gói hiện có ASM-001…036 và CR-001…024 |
| Tham số, flag | lower.snake.dotted | Flag có dạng `feature.<mod>.<khả_năng>.enabled` |

Mã module: GOV, NAV, UX, AUTH, PROF, COMM, MODR, CHAT, ROOM, SRCH, MATCH, PRED, QUIZ, AI, RDM, BADGE, ECON, CLUB, NOTI, ADM, DATA, API, RT, NFR, SEC, PRIV, LEGAL, ANL, QA, OPS, PROC.

Ngôn ngữ: nội dung viết bằng tiếng Việt. Định danh kỹ thuật (path, bảng, cột, enum, tham số, tên sự kiện) viết bằng tiếng Anh, đúng như định nghĩa.
