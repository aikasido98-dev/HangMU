# P-IV · Phần IV — Đóng gói và quy trình giao việc cho AI (bản đầy đủ, đánh số AIP.x)

> Phụ lục chi tiết P-IV của Hang MU Master Specification v3.1 (kế thừa gói v2.1). Đặc tả chính (chương 00–41) thắng khi có chỗ lệch. Mọi nhãn [CẦN PHÊ DUYỆT] và [ĐỀ XUẤT MẶC ĐỊNH] cũ đã được giải quyết ở chương 02 (APR-001): nội dung không nằm trong bảng "Ghi đè v3.1" dưới đây là ĐÃ CHỐT; phương án nào khác với quyết định ở 02 thì không dùng; giá trị tham số cuối cùng nằm ở 40_Phu_luc_Cau_hinh. Số mục là số riêng của phụ lục này.

## Ghi đè v3.1

| Mục | Bị thay thế | Quy định v3.0 | Chương |
| --- | --- | --- | --- |
| AIP.6 dòng 12 | "DEC-009 (giữ OFF)" | Không flag V1; slice chat theo 13.2 | 13 |
| Bảng slice, dòng 10 và 11 | Phụ thuộc DEC-002 còn mở | DEC-002, DEC-025, DEC-026 đã chốt; slice dùng chương 15 | 15 |
| Prompt 07 | "fallback model/provider" | Không vendor dự phòng; chỉ refusal fallback phía server của Anthropic (DEC-037) | 16 |
| AIP.1 | Ba tệp lõi constitution, decision-log, glossary | Nạp theo 00 §0.2 | 31 |
| AIP.4 | G0 cần duyệt Register và DEC BLOCKER | G0 đã qua (APR-001); Register sinh ở slice 00 và duyệt ở G1 | 31 |
| AIP.6 | Thứ tự slice 00–19 cũ | 31.6 | 31 |
| AIP.8 | "requirement mới dùng HM-<MOD>-NEW-n"; nhãn [ĐỀ XUẤT MẶC ĐỊNH]/[CẦN PHÊ DUYỆT] | Dùng ID trong spec; thay đổi ghi CR | 31 |

---


Phần IV (AIP) đóng gói spec thành ngữ cảnh cho AI agent, đặt giao thức phiên, cổng duyệt của người, thứ tự slice MVP, biện pháp chống drift và sửa 15 prompt §24 cùng §25, để agent làm đúng phạm vi, dừng đúng lúc và để lại bằng chứng.

#### AIP.1. Gói ngữ cảnh [ĐÃ CHỐT]

[SỬA LỖI TÀI LIỆU] Spec chỉ có bản PDF; khi trích thành text, bảng lệch hàng và agent sẽ đọc sai: §18.1 thành "Web Flutter + Dart", §26 thành "DEC-002 MVP auth: email, phone…" (câu hỏi của DEC-001), §30 thành "Feature flag Sổ cái giao dịch append-only…", §3 thành "Bottom navigation AI Match Room.". Sửa: PO duyệt bản Markdown `docs/spec/hangmu-spec-v2.0.md`, đối chiếu từng bảng với PDF, ghi checksum PDF; agent chỉ đọc bản Markdown.

| Tệp | Nội dung | Nạp khi | Duyệt |
|---|---|---|---|
| `docs/constitution.md` | HM-GOV-001…010, nhãn §0.1, thứ tự ưu tiên A.2, §25, danh sách cấm | Mọi phiên | PO |
| `docs/decisions/decision-log.md` | DEC-001…057, trạng thái, APR (A.7.1) | Mọi phiên (bảng tóm tắt) | PO |
| `docs/glossary.md` | §30 + A.6 | Mọi phiên | PO |
| `docs/requirements/register.yaml` | HM, AC, nhãn, phase, trạng thái, `rev` (A.1) | Theo slice | PO (G0) |
| `docs/config/registry.yaml` | Key, flag, fail-safe (L.7) | Theo module | Tech Lead; PO cho giá trị ĐÃ CHỐT theo 02 |
| `docs/prd/<MOD>.md`, `docs/ux/<MOD>.md` | Đầu ra PROMPT 01, 02; Phụ lục E | Theo module | PO (G1, G2) |
| `contracts/**` | OpenAPI, JSON Schema WebSocket | Theo slice | Tech Lead (G3) |
| `docs/adr/**` | L.2 | Phiên kỹ thuật | Tech Lead (G4) |
| `docs/assumptions.md`, `docs/change-requests/**` | A.7.2, A.7.3 | Theo module | PO |
| `docs/traceability/**` | Sinh bởi `just trace` (M.10) | Chỉ đọc | — |
| `docs/spec/**` | v2.0 (Markdown + PDF), Phụ lục v2.1 | Tra cứu theo §, chỉ đọc | PO |

Mỗi sự thật nằm ở một tệp, nơi khác trích ID; đầu tệp ghi phiên bản, trạng thái, APR gần nhất; mỗi phiên nạp ba tệp lõi cộng tệp của module đang làm, không nạp toàn bộ spec khi không cần.

#### AIP.2. Mẫu AGENTS.md [ĐÃ CHỐT]

`AGENTS.md` ở gốc repo là bản chuẩn; `CLAUDE.md` chỉ chứa dòng `@AGENTS.md` và ghi chú riêng cho Claude Code; `backend/`, `web/`, `mobile/` có `AGENTS.md` con chứa lệnh của stack. Sửa `AGENTS.md` cần PO duyệt (CODEOWNERS, L.3).

```markdown
# AGENTS.md — Hang MU
Cộng đồng fan Manchester United, tiếng Việt trước; modular monolith (ADR-003). Không phải app chính thức của CLB.

## Nguồn sự thật (trên thắng dưới, A.2)
constitution.md → DEC Decided có APR → spec v2.0 + Phụ lục v2.1 → PRD/UX/contract đã duyệt → ADR.

## Luật cứng — vi phạm thì dừng và báo
- Không thêm tính năng ngoài Register; ý tưởng mới ghi CR (A.7.3).
- Không tự chốt giá, điểm, deadline buffer, quota, tuổi, consent, data provider, kết luận pháp lý.
- Không dùng logo, tên, ảnh, dữ liệu thật của CLB và cầu thủ; seed, test dùng tên hư cấu.
- Mọi lệnh ghi có authz server-side, audit, Idempotency-Key (HM-GOV-010).
- Không gán ĐÃ CHỐT; giá trị mới mang [ĐÃ CHỐT] hoặc [ĐÃ CHỐT theo 02].

## Lệnh
just up · just migrate · just seed demo · just gen · just check · just trace · just decisions

## Quy ước
ID, commit, nhánh theo A.1; API theo §18.2; contract và test trước code; client chỉ sinh từ OpenAPI;
giá trị nghiệp vụ chỉ đọc từ registry (L.7); tên test chứa TC và AC.

## Mỗi phiên (AIP.3)
Khai báo VS, HM/AC, trạng thái DEC → kiểm DoR (M.11, AIP.5) → contract, test, code → quy tắc chưa quyết theo L.7
→ just check, just trace → PR theo template → handoff ở docs/sessions/.

## Definition of Done
HM-QA-001…007, M.7, M.10: mọi AC có TC tự động pass kèm evidence CI; telemetry, runbook; flag và rollback;
CODEOWNER là người đã approve. Agent không tự khai Done.

## Cấm
Sửa docs/spec/**, docs/decisions/** (chỉ được thêm mục Proposed), packages/** (file sinh); đọc secret, dữ liệu
production, khóa ký; deploy production; tắt test hoặc hạ ngưỡng; đổi expected result của test gắn AC khi chưa có CR;
thêm phụ thuộc copyleft hoặc dịch vụ trả phí khi chưa có ADR; git --no-verify.
```

#### AIP.3. Giao thức phiên và điều kiện dừng [ĐÃ CHỐT]

| Bước | Agent làm | Đầu ra |
|---|---|---|
| Mở | Nạp ngữ cảnh (AIP.1); khai báo VS, HM/AC, trạng thái từng DEC liên quan | Phần đầu PR nháp |
| Kế hoạch | Liệt kê tệp sẽ đổi; viết contract và TC trước | Checklist trong PR |
| Thực thi | Trích HM/AC ở commit, test, `x-requirements` (A.1); không sửa spec | Commit nhỏ |
| Giả định | Ghi ASM hoặc DEC mới trạng thái Proposed; không tự áp giá trị | `docs/assumptions.md`, `docs/decisions/` |
| Đóng | `just check`, `just trace`; PR theo template; handoff gồm đã làm, còn lại, ASM/DEC mở, rủi ro | PR, `docs/sessions/<ngày>-<VS>-<agent>.md` |

Dừng và hỏi (PO cho phạm vi và nghiệp vụ, Tech Lead cho kỹ thuật) khi:
1. Chạm HM-GOV-001…010, tuổi, consent, tiền, dữ liệu cá nhân, IP của CLB.
2. Cần giá trị không có trong registry, hoặc registry ghi `production: null`.
3. Hai nguồn mâu thuẫn mà thứ tự A.2 không phân xử được.
4. Phải đổi contract đã qua G3, migration bảng ledger, audit, consent, hoặc expected result của test gắn AC.
5. Cần phụ thuộc copyleft, dịch vụ trả phí, hoặc gửi dữ liệu cho bên thứ ba.
6. CI fail cùng nguyên nhân sau `proc.agent.max_fix_attempts` lần sửa.
7. PR vượt `proc.pr.max_changed_lines` dòng mà không tách được.
8. Cần dữ liệu production, secret, khóa ký hoặc quyền deploy.

#### AIP.4. Cổng duyệt và RACI [ĐÃ CHỐT; vai trò người theo A.7.6]

| Gate | Artifact | Duyệt (A) | Khi |
|---|---|---|---|
| G0 | Register, phạm vi MVP, DEC BLOCKER (A.7) | PO | Trước P1 |
| G1 | PRD module | PO | Trước UX module |
| G2 | UX spec, copy, design token | PO; brand reviewer tham vấn | Trước contract |
| G3 | OpenAPI, WS schema, ERD, migration của slice | Tech Lead; PO cho rule nghiệp vụ | Trước tích hợp client (HM-PROC-005) |
| G4 | ADR | Tech Lead; PO đồng ký nếu đổi chi phí | Trước khi áp dụng |
| G5 | Merge PR | CODEOWNER là người | Mỗi PR |
| G6 | Deploy production | Tech Lead hoặc Release Manager | Mỗi release |
| G7 | Go/No-Go closed beta, public launch (M.9) | PO; QA Lead, Security, luật sư tham vấn | P5, launch |
| G8 | Bật flag gate ở production (L.6) | PO kèm APR (luật sư, Safety Lead tùy flag) | Trước khi bật |

| Hoạt động | PO | Tech Lead | Luật sư, Safety Lead | QA Lead | AI agent |
|---|---|---|---|---|---|
| Register, PRD | A | C | C khi chạm pháp lý | C | R |
| UX, copy | A | I | C (cảnh báo an toàn) | I | R |
| Contract, schema, ADR | C | A | — | C | R |
| Code, test | I | A (review) | — | A (evidence) | R |
| Deploy, secret, khóa ký | I | A, R | — | I | Cấm |
| Câu hỏi pháp lý | A | I | R (ý kiến bằng văn bản) | — | Soạn câu hỏi, không kết luận |
| Sự cố | I | A | C | I | Phân tích log đã che PII |

[ĐÃ CHỐT theo 02] DEC-030 — BLOCKER (chi tiết hóa DEC-031). §24 giao mọi vai kỹ thuật cho AI và spec không nêu người nào ngoài PO giữ vai kỹ thuật, trong khi HM-QA-002 đòi "Code review hoàn tất" và A.7.6 cấm AI phê duyệt. Cần ít nhất một Tech Lead là người.

| Phương án | Trade-off |
|---|---|
| A (khuyến nghị): Tech Lead bán thời gian làm CODEOWNER đường trọng yếu, duyệt ADR, G3, G6, nhận page sự cố | Tốn chi phí người; an toàn nhất cho auth, tiền, tuổi |
| B: đơn vị gia công review theo hợp đồng | Linh hoạt; phản hồi chậm, phụ thuộc bên ngoài |
| C: PO tự duyệt, AI review hỗ trợ | Rẻ; trái A.7.6, dễ lọt lỗi bảo mật; chỉ chấp nhận cho prototype không có dữ liệu thật |

#### AIP.5. Definition of Ready bổ sung [ĐÃ CHỐT]

Ngoài 10 điều kiện M.11, slice giao cho agent cần thêm: (11) danh sách tệp ngữ cảnh phải nạp; (12) trạng thái các DEC liên quan tại thời điểm giao; (13) prompt dùng (AIP.8) và đường dẫn đầu ra; (14) key, flag mới đã có dòng registry kèm fail-safe; (15) phạm vi tệp được sửa, các VS phụ thuộc đã merge.

#### AIP.6. Thứ tự vertical slice MVP [ĐÃ CHỐT; phạm vi theo A.5]

[SỬA LỖI TÀI LIỆU] HM-PROC-005 ("Chốt OpenAPI/ERD/migrations trước khi frontend/mobile code tích hợp") đọc cùng HM-PROC-006 ("Phát triển từng vertical slice") thành: contract chốt theo từng slice tại G3; thay đổi sau G3 đi qua oasdiff và CR, không chờ chốt toàn bộ API.

| VS | Nội dung (HM, AC neo) | Phụ thuộc | DEC chặn bật production | §23 |
|---|---|---|---|---|
| 00 | Repo, CI, compose, registry và flag, error envelope, Idempotency-Key, audit_logs, outbox, OTel | — | DEC-029, DEC-030 | P1 |
| 01 | Auth (AC-AUTH-01…04) | 00 | DEC-001 | P1 |
| 02 | Hồ sơ, privacy (AC-PROF-01) | 01 | DEC-005 | P1 |
| 03 | Admin nền: MFA, RBAC §16.1, xem audit, màn Configuration | 01 | — | P1 |
| 04 | Post, feed cursor, chi tiết bài (HM-COMM-001, AC-COMM-01, AC-COMM-04) | 02 | DEC-005 | P2 |
| 05 | Comment, Like, follow (AC-COMM-03) | 04 | — | P2 |
| 06 | Report, block, moderation, kháng nghị (AC-COMM-02, AC-MODR-01) | 03, 05 | Rule xóa khẩn cấp (phụ lục an toàn) | P2 |
| 07 | Ảnh trong bài: presign, quét | 04 | DEC-017 | P2 |
| 08 | Xóa tài khoản, xuất dữ liệu | 02–07 | DEC-012 | P2 |
| 09 | Ingestion, Match Center trên mock-football (AC-MATCH-01…05) | 00 | DEC-003 | P3 |
| 10 | Prediction, khóa deadline (HM-PRED-001, AC-PRED-01, -02, -05) | 09 | DEC-002 | P3 |
| 11 | Scoring, leaderboard (AC-PRED-03, -04) | 10 | DEC-002 | P3 |
| 12 | Chat 1:1 REST + WS (HM-CHAT-001, AC-CHAT-01…05) | 06 | DEC-009 (giữ OFF) | P4 |
| 13 | Nhóm chat | 12 | — | P4 |
| 14 | Match Room | 09, 12 | DEC-015 | P4 |
| 15 | AI Manucian (HM-AI-001…007, AC-AI-01…05) | 01; 09 cho dữ liệu live | DEC-027, DEC-040 | P4 |
| 16 | Notifications | 05, 10, 12 | — | P4 |
| 17 | Search | 04 | DEC-005 | P2 |
| 18 | Analytics: event của từng VS, pipeline | Mỗi VS | DEC-012 | P2–P5 |
| 19 | Hardening beta: profile Phụ lục N, pentest, hồ sơ store | Tất cả | DEC-010, DEC-011, DEC-023 | P5 |

Mỗi slice có một agent sở hữu; hai agent không sửa cùng module cùng lúc; slice phụ thuộc DEC chưa chốt vẫn làm được trên mock hoặc bảng `TEST_ONLY` nhưng flag production giữ OFF.

#### AIP.7. Chống drift và bịa [ĐÃ CHỐT]

| Rủi ro | Biện pháp | Cưỡng chế |
|---|---|---|
| Bịa endpoint, field | Contract-first; client sinh tự động | `just gen` + diff; Schemathesis (M.5) |
| Bịa giá trị nghiệp vụ | Registry, fail-safe (L.7) | Kiểm tra CI (1)–(3) ở L.7 |
| Tự khai Done | Done chỉ lấy từ báo cáo CI (M.10) | Mục Evidence bắt buộc trong PR |
| Sửa spec, quyết định | Chỉ đọc | pre-commit, CODEOWNERS |
| API thư viện lỗi thời | Pin theo ADR-001; mỗi lớp có một ví dụ mẫu trong repo | Lint, build fail |
| Sửa test cho pass | Đổi expected result của test gắn AC cần CR | CI gắn nhãn `test-oracle-changed`, bắt QA Lead duyệt |
| Scope creep | `x-requirements` phải là HM ở trạng thái Approved | Kiểm ID (L.5) |
| Dữ liệu thật trong seed, ảnh | Tên hư cấu (M.3) | Denylist tên CLB, cầu thủ trong seed, fixture, screenshot |
| Lệch giữa các agent | Một artifact một chủ; chỉ Register cấp ID (A.1) | CODEOWNERS, review |
| Prompt injection từ issue, tài liệu ngoài | Coi là dữ liệu; agent không giữ secret | Quyền tối thiểu (ASM-033) |

#### AIP.8. Rà soát prompt §24 và §25

§24 yêu cầu "AI phải trả kết quả theo format yêu cầu" nhưng không prompt nào nêu đường dẫn, định dạng tệp hay điều kiện dừng. Thêm khối P-COMMON vào đầu mọi prompt [ĐÃ CHỐT]: *"Đầu vào: ba tệp lõi AIP.1 và các tệp prompt liệt kê. Không gán ĐÃ CHỐT; giá trị mới gắn [ĐÃ CHỐT] hoặc [ĐÃ CHỐT theo 02]. ID theo A.1; requirement mới dùng `HM-<MOD>-NEW-n`. Ghi đúng đường dẫn và định dạng nêu dưới, kết thúc bằng mục Assumptions (ASM) và Open decisions (DEC mới, Proposed). Dừng theo AIP.3."*

| Prompt | Thiếu hoặc lỗi | Sửa cụ thể |
|---|---|---|
| 00 PO AI | Một lượt làm sáu đầu ra; "Gắn nhãn mọi mục: ĐÃ CHỐT…" trái A.2; "tự audit… không có requirement nào bị bỏ sót" không có thước đo | Tách 00a Register (`register.yaml`), 00b decision/assumption/risk log và mẫu CR, 00c khung traceability; audit bằng bảng § → số HM, không § nào bằng 0 |
| 01 PRD | "Mỗi requirement có ID dạng HM-[MODULE]-NNN" trái A.1 (chỉ Register cấp ID); thiếu đầu vào Register, decision log, Phụ lục E, K | Dùng ID Register hoặc `HM-<MOD>-NEW-n`; OPEN DECISION ghi DEC mới (Proposed); ra `docs/prd/<MOD>.md`; gán lớp NFR (N.1) cho mỗi endpoint |
| 02 UI/UX | "football atmosphere, premium" là kiểu từ mơ hồ PROMPT 01 cấm; thiếu design system, copy deck, DEC-011 | Đầu vào P15, E.3, E.7; ra `docs/ux/<MOD>.md` + tệp thiết kế; dừng khi cần tài sản CLB hoặc tab mới (§3.1) |
| 03 Backend | Cố định stack trước DEC-029; chồng với 04, 08, 11; "alert thresholds đề xuất" không có chuẩn chung | Đầu vào ADR, Phụ lục D, N; 03 sở hữu API và domain, 04 DDL, 08 WS, 11 review; alert theo N.4; ra `contracts/openapi/` |
| 04 Database | "migration SQL up/down" trái forward-fix (L.5) và Alembic (ADR-004); thiếu phân loại PII, retention, khối lượng dữ liệu cho EXPLAIN | Alembic revision, downgrade chỉ chạy ở CI; khối lượng theo N.3, SEED-LOAD; ra `backend/migrations/`, ERD Mermaid ở `docs/erd/` |
| 05 Web | Không nói web MVP là admin (DEC-014); "typed API client" không nêu generator | Orval (ADR-007), cấm fetch tay; danh sách màn từ E.3; giao bằng PR vào `web/` |
| 06 Flutter | "state management chọn một phương án" để mỗi phiên tự chọn; giao "signing/release guide" cho AI; thiếu min OS (DEC-042), HM-LEGAL-013 | Theo ADR-008; loại tính năng chờ duyệt khỏi store build; ký app chỉ người làm |
| 07 AI/RAG | Thiếu LLM provider, trần chi phí, nguồn có quyền (DEC-003, DEC-011), ngưỡng eval, đánh giá chuyển dữ liệu; "fallback model/provider" cần hợp đồng thứ hai | Đầu vào Phụ lục AI, DEC-040; dừng khi chưa có provider hoặc quyền với nguồn; eval set JSONL ở `backend/tests/ai_eval/` |
| 08 Realtime | Thiếu mục tiêu latency, kích thước room, giá trị slow mode, DEC-009 | Đầu vào N.2, N.3, ADR-006, registry; schema ở `contracts/ws/` |
| 09 QA | Chồng với Phụ lục M | Tham chiếu M.2–M.10; ra `docs/test-plans/<MOD>.md`; AC mơ hồ thì dừng, không tự đặt expected result |
| 10 Performance | Thiếu SLO và template; "cost estimate" cần giá | Dùng N.1–N.3; chỉ chạy staging với dữ liệu tổng hợp; giá lấy từ bảng giá chính thức có ngày tra, PO duyệt |
| 11 Security | Thiếu data inventory, Phụ lục K, danh sách bên xử lý dữ liệu, thang mức | Ra `docs/security/<MOD>-threat-model.md`; mức theo M.8; không kết luận pháp lý |
| 12 DevOps | Thiếu cloud/region, ngân sách, RPO/RTO, người trực | Đầu vào L.2–L.5, N, DEC-023, DEC-040; IaC ở `infra/`, runbook ở `docs/runbooks/`; dừng khi vượt ngân sách |
| 13 Admin | Thiếu taxonomy mức độ report, SLA queue, ngưỡng dual approval (§13.4), quy tắc che dữ liệu | Đầu vào §16.1, phụ lục an toàn; MFA admin (§20); đầu ra theo cấu trúc 03, 04 |
| 14 Release | Thiếu tài khoản store pháp nhân (K-PF-09), age rating (K-PF-02), Notes for Review (K-PF-04), tiêu chí M.9 | Ra `docs/release/<version>-go-no-go.md`; AI chuẩn bị, PO ký G7 |
| §25 | Có giá trị yêu cầu (A.2) nhưng nằm giữa các prompt; thiếu mục cho thông báo, moderation tự động, dữ liệu provider, tuổi toàn app, analytics | Đưa §25 vào `constitution.md` kèm HM-ID; mục mới thêm qua CR |

Vai trò còn thiếu — prompt mới P15–P21, dùng P-COMMON [ĐÃ CHỐT]:

| Prompt | Vai trò | Đầu ra | Dừng khi |
|---|---|---|---|
| P15 | Brand, design system | Token, component, quy tắc icon, tài sản gốc thay cho IP của CLB (§1.4, §25.6) | Cần crest, kit, ảnh sân, cầu thủ (DEC-011) |
| P16 | Content, copy | Copy deck tiếng Việt, quy tắc cộng đồng, thông điệp an toàn, empty/error | Nội dung mang tính pháp lý (chuyển P20) |
| P17 | Tích hợp data provider | Adapter, mapping schema, mock theo SCN (M.4), contract test | Chưa có DEC-003 hoặc điều khoản redistribution |
| P18 | Analytics engineer | Event dictionary, schema, consent, dashboard §21 | Event chứa PII hoặc nội dung chat/AI (§21) |
| P19 | Technical writer | README, runbook, tài liệu API, trợ giúp người dùng | Tài liệu mâu thuẫn với contract |
| P20 | Legal liaison | Gói câu hỏi cho luật sư, theo dõi APR, ngày kiểm chính sách (§27) | Bị yêu cầu kết luận pháp lý |
| P21 | Support ops | Macro hỗ trợ, quy trình kháng nghị, kênh liên hệ cho người dùng (§20) | Cần dữ liệu ngoài phạm vi vai Support (§16.1) |
