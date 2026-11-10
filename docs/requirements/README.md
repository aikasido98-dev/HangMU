# Requirement Register

`register.yaml` được sinh từ spec v3.1 bằng công cụ trong `tools/trace/` (slice 00, prompt P-00 ở spec 31 §31.7): mọi HM, AC, TC, màn hình, chương, phase, DEC, kèm báo cáo phủ. Không sửa tay; chạy lại công cụ sau khi spec đổi.

- PO duyệt Register ở gate G1, trước slice 01 (spec 31 §31.5).
- Vòng đời requirement: Draft → Approved → In progress → Implemented → Verified → Released; nhánh phụ Deprecated, Superseded-by. Không xóa dòng (P-A1 §A.1).
- Chỉ Register cấp ID; ý tưởng mới đi qua Change Request.
