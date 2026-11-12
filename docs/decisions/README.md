# Sổ quyết định (DEC)

- Quyết định đã chốt nằm ở spec chương 02 (`docs/spec/v3/chuong/02_Quyet_dinh_da_chot.md`). Đó là nguồn sự thật; `decision-log.md` (sinh tự động từ chương 02) chỉ để tra nhanh.
- Theo [APR-003](APR-003-uy-quyen-agent.md) (12/11/2026) PO ủy quyền cho agent quyết định: agent ghi DEC trạng thái **Decided theo APR-003** ở thư mục này, kèm lý do và phương án bị loại. Ngoài phạm vi APR-003, agent chỉ được **thêm** mục mới ở trạng thái **Proposed**, mỗi mục một tệp `proposed/DEC-NNN-<slug>.md` (AGENTS.md; spec 00 §0.6, 31 §31.8). Không gán ĐÃ CHỐT. PO quyết bằng biên bản APR và cập nhật chương 02.
- Số mới tiếp theo số lớn nhất đã dùng (spec 00 §0.8): hiện là DEC-057, nên mục mới bắt đầu từ DEC-058.
- BLOCKER: dừng phần việc bị chặn, báo Tech Lead, làm tiếp phần khác (spec 00 §0.6).

## Mẫu (P-A1 §A.7.1)

| Trường | Nội dung |
| --- | --- |
| ID | DEC-NNN |
| Câu hỏi | |
| Bối cảnh (§, tệp:dòng) | |
| Phương án (2–3) và trade-off | |
| Khuyến nghị mặc định | |
| BLOCKER / NON-BLOCKER | |
| Chặn gì (HM, slice, gate) | |
| Owner | |
| Hạn (gate) | |
| Trạng thái | Proposed |
| Quyết định · Ngày · Người quyết định · APR | (PO điền) |
