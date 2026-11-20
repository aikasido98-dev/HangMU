# CR-293 — Một mặc định chung, chặt hơn, cho danh sách theo dõi và thống kê dự đoán

| Trường | Nội dung |
| --- | --- |
| CR-ID | CR-293 |
| Người/agent đề xuất | agent claude-code (phiên 1d7cbf58), từ phản biện DEC-064 |
| Ngày | 20/11/2026 |
| Loại | đổi yêu cầu |
| Mô tả và lý do | HM-PROF-110 và DEC-005 muốn hồ sơ người dưới 18 tuổi ở mức `followers`, nhưng HM-PROF-110 và 22.5 cũng cấm để lộ tuổi. Năm trường tùy chọn không gặp vấn đề: trường trống và trường bị ẩn trông như nhau. Danh sách theo dõi và thống kê dự đoán thì khác: chúng luôn có, nên nếu mặc định khác nhau theo tuổi (người lớn `public`, trẻ `followers`), người lớn thử mở danh sách của một hồ sơ mới là biết chủ hồ sơ có thể chưa đủ 18 tuổi. Vì vậy DEC-064 mục 1 tạm giữ `public` cho mọi người theo HM-PROF-203, HM-PROF-103. Nhược điểm: danh sách theo dõi của trẻ 16–17 tuổi mặc định công khai với người lớn (trẻ dưới 16 tuổi đã bị lọc khỏi danh sách người lớn xem). |
| HM / § bị ảnh hưởng | 11 HM-PROF-103, HM-PROF-203; 02 DEC-005; 22 §22.5 dòng "Người khác theo dõi mình"; DEC-064 mục 1 |
| Tác động | UX: người lớn mới cũng phải mở công khai nếu muốn khoe danh sách. An toàn: đồ thị quan hệ của trẻ 16–17 tuổi không lộ mặc định, và vẫn không lộ tuổi. Kỹ thuật: đổi một giá trị mặc định và migration dữ liệu, không đổi API. Pháp lý, chi phí, lịch: không đáng kể. |
| Phương án và khuyến nghị | **A** (khuyến nghị): `follow_lists` và `prediction_stats` mặc định `followers` cho mọi nhóm tuổi; người dùng tự mở `public`. **B**: giữ như DEC-064, mọi người `public`. **C**: trẻ `followers`, người lớn `public`. *Đổi*: lộ nhóm tuổi qua khả năng mở danh sách (trái HM-PROF-110). |
| Trạng thái | Đề xuất – chưa duyệt |
| Người duyệt, APR | (PO điền) |
| Phiên bản nhận thay đổi | |
