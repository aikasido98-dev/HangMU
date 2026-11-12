# DEC-059 — Giá trị registry lệch chương sở hữu và khóa đã bỏ còn trong registry

| Trường | Nội dung |
| --- | --- |
| ID | DEC-059 |
| Trạng thái | Proposed (agent đề xuất ngày 12/11/2026; chờ PO) |
| Câu hỏi | Spec 00 §0.5 mục 4 yêu cầu giá trị trong chương 40 và registry trùng giá trị ghi trong chương; các chỗ dưới đây lệch nhau. Giá trị nào đúng? |
| Bối cảnh | Đã đối chiếu bản gốc: (1) `ops.ai.llm_calls.enabled`: `true` ở 03:209 và 16:487; `false` ở 40:608 và `registry.yaml:1730`. (2) `feature.pred.enabled`: 15:599 ghi `true` (phải là `false` trước bản 1.0 nếu X-03 chưa xong); bảng flag 03 §3.7 ghi production OFF tới khi có X-07, X-03 và Match Center ổn định. (3) `auth.min_age_years = 16` (`registry.yaml:474`) và `auth.age_gate.retry_lock_hours = 24` (`registry.yaml:442`) còn trong registry, trong khi 10:261 ghi "Bỏ; thay bằng `minr.age.*`" và APR-002 mở app cho mọi lứa tuổi. (4) Hạn link xuất dữ liệu: 20:234 dùng `privacy.export.download_ttl_hours = 48` và 20:290 bỏ `privacy.export.link_ttl_days`; bảng alias của registry lại ánh xạ ngược (`download_ttl_hours` → `link_ttl_days`). (5) Registry có `feature.chat.read_receipts/typing/presence.enabled` là tính năng [V1]; AGENTS.md cấm tạo flag cho V1. (6) `feature.pred.entry/leaderboard/scoring.enabled` còn trong registry, nhưng 03 §3.7 gộp thành `feature.pred.enabled`. (7) `minr.ai.enabled_for_minors`: registry ghi `false (tới X-17)` cho mọi môi trường; bảng flag 03 §3.7 ghi staging `true`. (8) Kill switch `ops.match.ingestion.enabled` (03 §3.7) không có trong registry; P-L §L.6 gọi là `ops.ingestion.enabled`, cũng không có. (9) `ops.chat.send.enabled` bị đảo cột trong registry (value `kill`, unit `true`). Script đối chiếu còn ghi khoảng 25 khóa khác mà bảng ghi đè đã thay |
| Phương án | **A.** PO sửa `registry.yaml` và chương 40 theo chương sở hữu: (1) `true`, (2) production `false` với điều kiện bật theo 03 §3.7, (3) xóa hai khóa tuổi, (4) dùng `download_ttl_hours = 48`, (5) và (6) xóa các flag. *Đổi*: cần một APR. **B.** Giữ registry, sửa các chương cho khớp. *Đổi*: trái APR-002 ở mục (3) và trái luật không flag cho V1. **C.** Trong lúc chờ: agent đánh dấu các khóa này `deprecated` trong lớp meta (DEC-058); code không đọc chúng, và giá trị lệch lấy phương án an toàn hơn: (1) giữ `false` (AI không gọi LLM), (2) giữ `false` ở production |
| Khuyến nghị mặc định | A, với C áp dụng ngay để slice 00 không bị chặn (spec 00 §0.6, NON-BLOCKER kèm ASM) |
| BLOCKER / NON-BLOCKER | NON-BLOCKER cho slice 00 (dùng C). BLOCKER cho slice 01 (mục 3), 07 (mục 4), 09–10 (mục 2, 6), 11 (mục 5), 13 (mục 1) |
| Chặn gì | Các slice nêu trên; CI "giá trị chương = registry" |
| Owner | PO |
| Hạn | Trước slice 01 cho mục (3); trước từng slice cho các mục còn lại |
| Quyết định · Ngày · Người quyết định · APR | (PO điền) |
