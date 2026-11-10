# Hang MU — Giải pháp tổng thể v3.1 (bản chốt để giao AI)

Ngày 10/11/2026. Bộ tài liệu này thay thế v3.0 (09/11/2026), Master Specification v2.0 (PDF), gói phụ lục v2.1 và mọi decision log trước đó. Mọi quyết định đã chốt theo hai biên bản:
- **APR-001:** chủ sản phẩm ủy quyền chốt.
- **APR-002:** chủ sản phẩm quyết định trực tiếp ngày 10/11/2026.

## Thay đổi của v3.1 so với v3.0 (APR-002)

1. **Loại dịch vụ:** giữ toàn bộ tính năng cộng đồng, và Dự đoán được vận hành như trò chơi điện tử G2. App phải làm thủ tục cả mạng xã hội lẫn trò chơi G2 (chương 02, DEC-022).
2. **Độ tuổi:** mở cho mọi lứa tuổi và làm đủ quy định bảo vệ trẻ em. Toàn bộ nằm ở chương mới 22:
   - dưới 16 tuổi: cha mẹ đăng ký và đồng ý, có Khu vực phụ huynh;
   - dưới 18 tuổi: chơi tối đa 60 phút mỗi game và 180 phút mỗi ngày, app nhắc mỗi 30 phút;
   - hạn chế theo nhóm tuổi trên từng bề mặt.
3. **Dữ liệu bóng đá:** lấy từ API miễn phí công khai, không ký hợp đồng. Nguồn chính là football-data.org, nguồn phụ là API-Football; trận không nguồn nào có thì admin nhập tay. Mọi kết quả cuối do admin xác nhận trước khi chấm điểm. MVP không có đội hình và diễn biến trận.
4. **Phần thưởng:** không có phần thưởng, không thu tiền.
5. **AI:** model cố định `claude-opus-5-5`.

## Nên mở tệp nào

| Tệp | Dùng khi |
| --- | --- |
| `HangMU_Master_Spec_v3.1.md` | Tệp tổng hợp duy nhất của giải pháp. Gửi tệp này cho AI hoặc đội phát triển |
| `chuong/` | Cùng nội dung, tách theo chương. AI nạp từng phần theo chương 00 §0.2 |
| `phu_luc/` | 19 phụ lục chi tiết. Đầu mỗi phụ lục có bảng "Ghi đè v3.1" |
| `AGENTS.md` | Đặt ở gốc repo |
| `config/registry.yaml` | Tham số và flag dạng máy đọc. Đặt ở `docs/config/registry.yaml` |

## Cách giao cho AI

1. Tạo repo trống.
2. Chép thư mục này vào `docs/spec/v3/`, chép `AGENTS.md` ra gốc repo, chép `config/registry.yaml` vào `docs/config/`.
3. Giao slice 00 theo chương 31 §31.6.
4. Duyệt Register ở gate G1, rồi giao lần lượt slice 01 → 18. Mỗi slice cần Tech Lead (là người) duyệt trước khi merge.

## Việc của bạn, chạy song song từ tuần đầu

| # | Việc | Ghi chú |
| --- | --- | --- |
| 1 | Thuê hoặc chỉ định Tech Lead là người (DEC-030) | Bắt buộc trước slice 01 |
| 2 | Lập pháp nhân, đăng ký tên miền `.vn`, nộp hồ sơ Giấy xác nhận thông báo và Giấy phép mạng xã hội (X-01, X-02) | App có tính năng cộng đồng nên vẫn là mạng xã hội |
| 3 | Xin Giấy chứng nhận đăng ký cung cấp trò chơi G2 và Giấy xác nhận thông báo phát hành trò chơi Dự đoán (X-03) | Cơ quan cấp tỉnh xử lý khoảng 15 ngày. Chưa có giấy thì tắt Dự đoán |
| 4 | Đăng ký brandname SMS qua 2 aggregator (X-09) | Mất khoảng 6 tuần |
| 5 | Kiểm tra điều khoản gói miễn phí của football-data.org và API-Football (X-07) | Nguồn nào không cho dùng thương mại thì nhập tay |
| 6 | Đăng ký nguồn hash CSAM (X-08) | Chưa có thì không bật đăng ảnh |
| 7 | Chạy thử FPT Cloud 5 ngày theo 7 tiêu chí (X-10) | Cần trước khi dựng staging |
| 8 | Thuê luật sư: DPIA có dữ liệu trẻ em (X-06), luồng phụ huynh và cách tính thời gian chơi (X-13, X-14), phân loại tuổi của trò chơi (X-16), các câu X-04, X-05, X-11, X-12 | Danh sách ở chương 02 §2.6 |
| 9 | Khai phân loại tuổi trên App Store và đối tượng Families trên Google Play (X-15) | Vì app cho cả trẻ dưới 13 tuổi |
| 10 | Kiểm tra điều kiện của Anthropic khi có người dùng dưới 18 tuổi (X-17) | Chưa có thì AI tắt với người dưới 18 tuổi |

Chi phí AI với `claude-opus-5-5`: khoảng 580 USD/tháng ở closed beta, khoảng 11.600 USD/tháng ở bản 1.0. Trần chi phí theo ngày và theo tháng nằm ở chương 03 §3.13.

## Lưu ý về độ tin cậy

- **Phạm vi pháp lý:** các quyết định dựa trên văn bản pháp luật tra ngày 09–10/11/2026, không thay ý kiến luật sư. Mục nào cần xác nhận đều gắn [XNBN] và có sẵn phương án an toàn trong lúc chờ.
- **Kiểm tra:** các chương do agent viết hoặc sửa đã được rà chéo những điểm chính, nhưng chưa được đọc soát từng dòng. Nếu hai chương mâu thuẫn, AI phải dừng và hỏi (chương 00 §0.5–0.6).
- **Bản cũ:** thư mục `HangMU_Giai_phap_v3.0` đã bị thay thế. Không gửi thư mục đó cho AI nữa.
