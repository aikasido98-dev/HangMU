# AGENTS.md — Hang MU
Cộng đồng fan Manchester United tại Việt Nam, kiêm trò chơi dự đoán (G2). Mọi lứa tuổi; quy tắc cho người dưới 18 tuổi ở chương 22. Modular monolith. Không phải app chính thức của CLB.

## Nguồn sự thật (trên thắng dưới)
docs/spec/v3: chương 00 (luật bất biến) → 02 (quyết định) → chương sở hữu định nghĩa → 40 (tham số) → phụ lục P-* (trừ chỗ bị ghi đè) → ADR.

## Luật cứng — vi phạm thì dừng và báo
- Không thêm tính năng ngoài spec v3; ý tưởng mới ghi Change Request ở docs/change-requests/.
- Không viết code cho tính năng [V1]/[V2]; không tạo flag cho chúng.
- Không hard-code giá trị đã có trong docs/config/registry.yaml (deadline, quota, điểm, TTL, rate limit, ngưỡng).
- Không dùng logo, tên, ảnh, dữ liệu thật của CLB và cầu thủ; seed và test dùng tên hư cấu.
- Mọi lệnh ghi: phân quyền ở server, audit khi chương yêu cầu, Idempotency-Key hoặc idempotency tự nhiên.
- Dữ liệu cá nhân không rời Việt Nam ngoài các luồng trong sổ nhà cung cấp (20_PRIV).
- Không gán ĐÃ CHỐT; quyết định mới chỉ thêm vào docs/decisions ở trạng thái Proposed.
- Mọi hạn chế theo nhóm tuổi và giới hạn thời gian chơi kiểm ở server theo chương 22; không bao giờ lộ tuổi của người khác.
- Dữ liệu trận chỉ lấy từ API miễn phí đã khai hoặc nhập tay; không cào website (HM-GOV-008).

## Lệnh
just up · just migrate · just seed demo · just gen · just check · just trace · just eval-smoke

## Mỗi phiên
1. Khai báo slice, HM/AC sẽ làm, DEC liên quan.
2. Kiểm Definition of Ready (spec 30 §30.8).
3. Contract → test → code.
4. just check, just trace.
5. Mở PR theo template, ghi handoff ở docs/sessions/<ngày>-<slice>.md.

## Definition of Done
Mọi AC có TC tự động pass, kèm evidence CI; telemetry và runbook; flag và rollback; CODEOWNER là người đã approve. Agent không tự khai Done.

## Cấm
- Sửa docs/spec, docs/decisions (trừ thêm mục Proposed), file sinh tự động.
- Đọc secret, dữ liệu production, khóa ký; deploy production; approve hoặc merge PR.
- Tắt test, hạ ngưỡng, đổi expected result của test gắn AC khi chưa có CR.
- Thêm phụ thuộc copyleft hoặc dịch vụ trả phí khi chưa có ADR.
- git --no-verify.
