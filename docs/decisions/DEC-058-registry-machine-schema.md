# DEC-058 — Schema máy đọc của registry tham số và flag

| Trường | Nội dung |
| --- | --- |
| ID | DEC-058 |
| Trạng thái | Decided (12/11/2026, theo APR-003) |
| Câu hỏi | Registry máy đọc lấy kiểu, giá trị theo môi trường, khoảng cho phép, lớp duyệt và fail-safe ở đâu? |
| Bối cảnh | Spec 03 §3.7 yêu cầu registry có "key, kiểu, giá trị theo môi trường, khoảng cho phép, chương sở hữu, DEC, fail-safe". Spec 19 §19.3.4 C1–C2 và HM-ADM-505 cần khoảng cho phép và trường `change_approval`. `docs/config/registry.yaml` chỉ có `value`, `unit`, `owner_chapter` (chuỗi) cho cả 549 khóa. 56 giá trị không đọc được bằng máy: 36 là văn xuôi, 10 là giá trị theo môi trường viết bằng văn xuôi (`feature.*`), 7 bị cắt giữa câu (ví dụ `outbox.max_attempts: "10 → dead và cảnh báo (§16.2 failed jobs"`), 2 bị đảo cột (`ops.chat.send.enabled: value "kill", unit "true"`), 1 có đơn vị nằm trong giá trị. Khoảng cho phép chỉ có trong bảng §x.9 của chương sở hữu (307 khóa); lớp duyệt chỉ có cho 25 khóa (§19.9). Số liệu từ script `check_params.py` |
| Phương án | **A.** Giữ nguyên `registry.yaml` của PO. Thêm `docs/config/registry.meta.yaml` (Tech Lead sở hữu) ghi kiểu, giá trị theo môi trường, khoảng, fail-safe cho từng khóa; lớp duyệt suy theo luật C2/C3. CI kiểm hai chiều: mỗi khóa đều có meta, và giá trị meta khớp chuỗi trong registry. *Đổi*: hai tệp phải đồng bộ, nhưng CI giữ đồng bộ. **B.** PO sinh lại `registry.yaml` theo schema đầy đủ của §3.7 (một tệp duy nhất). *Đổi*: phải chờ PO; slice 00 và 03 bị chặn tới lúc đó. **C.** Giữ chuỗi, ứng dụng tự đoán kiểu khi đọc. *Đổi*: sai lặng lẽ với 56 giá trị bẩn; không có khoảng để ADM-08 kiểm. Không khuyến nghị |
| Khuyến nghị mặc định | A. Agent sinh bản nháp `registry.meta.yaml` từ bảng §x.9 và đánh dấu từng khóa cần người xác nhận; Tech Lead duyệt trong PR. Giá trị nghiệp vụ vẫn chỉ đến từ `registry.yaml`, không đổi |
| BLOCKER / NON-BLOCKER | BLOCKER cho slice 03 (ADM-08 cần khoảng và lớp duyệt). NON-BLOCKER cho slice 00 nếu chọn A, vì loader đọc được registry hiện tại |
| Chặn gì | Slice 00 (loader và flag), slice 03 (ADM-08), CI "mọi key có trong registry" |
| Owner | Tech Lead (kỹ thuật); PO (giá trị) |
| Hạn | Trước khi merge slice 03 |
| Quyết định · Ngày · Người quyết định · APR | Phương án A: giữ `registry.yaml` làm nguồn giá trị, thêm `registry.meta.yaml` (Tech Lead sở hữu) khai kiểu, giá trị theo môi trường và loại flag cho mọi khóa code đọc; loader kiểm meta khớp chuỗi gốc khi khởi động. Khoảng cho phép và lớp duyệt của ADM-08 thêm vào meta ở slice 03 từ bảng §x.9 và luật C2/C3. · 12/11/2026 · agent theo ủy quyền của PO · APR-003 |
