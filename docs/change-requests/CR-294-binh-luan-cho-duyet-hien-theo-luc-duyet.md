# CR-294 — Bình luận chờ duyệt hiện theo lúc được duyệt, không theo lúc gửi

| Trường | Nội dung |
| --- | --- |
| CR-ID | CR-294 |
| Người/agent đề xuất | agent claude-code (phiên 1d7cbf58), từ phản biện quyền riêng tư của DEC-065 |
| Ngày | 22/11/2026 |
| Loại | đổi yêu cầu |
| Mô tả và lý do | Mọi bình luận của người 13–15 tuổi đều chờ duyệt (12 R40, HM-MODR-528). 12.6 sắp bình luận theo (`created_at`, `id`), nên khi moderator duyệt, bình luận hiện ở vị trí lúc gửi, xen giữa các bình luận cũ. Người đọc theo dõi một luồng sẽ thấy một bình luận "chen vào quá khứ". Lặp lại nhiều lần, dấu hiệu đó gần như cho biết tác giả 13–15 tuổi, trái luật "không bao giờ lộ tuổi của người khác" (22.5, AGENTS.md). Với bài, DEC-065 mục 16 đã chặn kênh này: người khác chỉ thấy `published_at`, ID bài là UUID ngẫu nhiên. Bình luận không có `published_at` trong DDL 12.7 và 12.6 quy định thứ tự theo `created_at`, nên không đổi được nếu không có CR. |
| HM / § bị ảnh hưởng | 12 §12.6 (`GET /posts/{id}/comments`, `GET /comments/{id}/replies`), §12.7 (`comments`), R40; 18 §18.3.4 dòng 2; DEC-065 mục 6 và 16 |
| Tác động | An toàn: bỏ một kênh suy ra nhóm tuổi. UX: bình luận được duyệt hiện ở cuối luồng, đúng lúc người khác thấy nó; thời gian hiển thị là lúc duyệt. Kỹ thuật: thêm cột `published_at` cho `comments`, đổi keyset sang (`published_at`, `id`), giữ `created_at` cho tác giả và giới hạn R4; một migration và đổi hai truy vấn. Pháp lý, chi phí, lịch: không đáng kể. |
| Phương án và khuyến nghị | **A** (khuyến nghị): thêm `comments.published_at`, sắp luồng theo nó; người khác chỉ thấy thời điểm đăng; ID bình luận là UUID ngẫu nhiên như bài. **B**: giữ 12.6, chấp nhận rủi ro còn lại; Safety Lead theo dõi. *Đổi*: B không tốn gì nhưng để kênh suy ra tuổi mở với mọi người đọc luồng. |
| Trạng thái | Đề xuất – chưa duyệt |
| Người duyệt, APR | (PO điền) |
| Phiên bản nhận thay đổi | |
