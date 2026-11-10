# 2. Quyết định đã chốt

Chương này là sổ quyết định cuối cùng của Hang MU. Mọi chương khác áp dụng các quyết định ở đây; khi có chỗ lệch, chương này thắng (xem 0.5). Ký hiệu [XNBN] đánh dấu một xác nhận bên ngoài (luật sư, hợp đồng nhà cung cấp, kho ứng dụng) cần có trước gate phát hành ghi kèm. [XNBN] không chặn việc code: code luôn làm theo phương án an toàn đã ghi.

## 2.0. Biên bản APR-002 — điều chỉnh của PO (10/11/2026)

| Trường | Nội dung |
| --- | --- |
| ID | APR-002 |
| Ngày | 10/11/2026 |
| Người phê duyệt | Chủ sản phẩm (PO), quyết định trực tiếp |
| Thay đổi | (1) Giữ toàn bộ tính năng cộng đồng (feed, bình luận, chat, Match Room). Dự đoán được vận hành như một trò chơi điện tử loại G2. App chịu đồng thời nghĩa vụ của mạng xã hội và của trò chơi G2 (DEC-013, DEC-022). (2) Mở cho mọi lứa tuổi và làm đủ quy định bảo vệ trẻ em: dưới 16 tuổi đăng ký bằng thông tin cha mẹ; dưới 18 tuổi bị giới hạn thời gian chơi; dưới 16 tuổi dùng AI cần cha mẹ đồng ý (DEC-018, chương 22). (3) Dữ liệu bóng đá lấy từ API miễn phí công khai, không ký hợp đồng; mọi kết quả cuối do admin xác nhận trước khi chấm điểm (DEC-003, DEC-024, DEC-025). (4) Không phần thưởng, không thu tiền (giữ DEC-006, DEC-007, DEC-056). (5) Model AI cố định `claude-opus-5-5` (DEC-037) |
| Luật bất biến được sửa | HM-GOV-006 và HM-GOV-008 (chương 00) |
| Hiệu lực | Thay các nội dung tương ứng của APR-001. Chương 22 (MINR) sở hữu mọi quy tắc cho người dưới 18 tuổi. Mọi câu "chỉ 18+" hoặc "bỏ quy tắc 16–17" còn sót ở chương hay phụ lục khác đều bị thay bằng chương 22 |

## 2.1. Biên bản phê duyệt APR-001

| Trường | Nội dung |
| --- | --- |
| ID | APR-001 |
| Ngày | 09/11/2026 |
| Người phê duyệt | Chủ sản phẩm (PO), ủy quyền cho người rà soát chốt toàn bộ quyết định còn mở |
| Phạm vi | DEC-001…DEC-057 như ghi trong chương này; giá trị khởi tạo của mọi tham số trong 40_Phu_luc_Cau_hinh; ma trận phạm vi ở 01_San_pham_va_Pham_vi |
| Hiệu lực | Master Spec v3.0 (nay là v3.1 sau APR-002) là baseline G0. Mọi nội dung là ĐÃ CHỐT, trừ chỗ có nhãn [XNBN], [V1], [V2] |
| Thay đổi sau G0 | Qua Change Request (CR) có APR mới. Riêng giá trị tham số được đổi qua admin config có audit, trong khoảng cho phép ghi ở registry, không cần CR |
| Căn cứ dữ kiện | Nghiên cứu ngày 09/11/2026 về cloud trong nước, nhà cung cấp dữ liệu bóng đá, OTP, an toàn ảnh, embedding tiếng Việt và văn bản pháp luật (NĐ 147/2024, NĐ 333/2026, Luật 91/2025, NĐ 356/2025, Luật ANM 116/2025, Luật AI 134/2025, NĐ 142/2026) |

Nguyên tắc dùng khi chốt: (1) an toàn và pháp lý trước, chưa có xác nhận thì chọn phương án hạn chế hơn; (2) MVP nhỏ nhất vẫn chứng minh được ba trụ cột: cộng đồng, trận đấu kèm dự đoán, AI; (3) ít nhánh, ít chế độ để AI build và test chắc; (4) mọi con số là tham số cấu hình; (5) giữ đường nâng cấp.

## 2.2. Mười chín quyết định BLOCKER

### DEC-013. Phạm vi MVP, V1, V2

**Quyết định.** MVP gồm đúng các tính năng sau (ma trận đầy đủ, mỗi tính năng một dòng, ở 01_San_pham_va_Pham_vi):

- **Tài khoản:** đăng ký và đăng nhập bằng số di động Việt Nam + OTP. Hồ sơ cá nhân. Xóa tài khoản, xuất dữ liệu. Khai ngày sinh; luồng cha mẹ cho người dưới 16 tuổi; giới hạn thời gian chơi cho người dưới 18 tuổi (chương 22).
- **Cộng đồng:** feed "Mới nhất" và "Theo dõi" sắp theo thời gian. Bài viết gồm chữ và tối đa 4 ảnh. Bình luận 2 cấp, Like, follow. Sửa bài và bình luận (có lưu lịch sử). Chia sẻ link qua share sheet.
- **An toàn:** báo cáo, chặn, kháng nghị một cấp.
- **Tin nhắn:** chat 1:1 và nhóm (chữ và emoji), lời mời nhắn tin.
- **Trận đấu:** Match Room cơ bản (sau feature flag), Match Center. Dự đoán tỷ số và chấm điểm. Leaderboard theo trận và theo mùa.
- **AI:** AI Manucian với quota miễn phí.
- **Thông báo và tìm kiếm:** thông báo trong app và push cho các loại cơ bản. Tìm bài viết và người dùng.
- **Admin console:** kiểm duyệt, quản lý người dùng, yêu cầu pháp lý, kho tri thức AI, sửa kết quả trận có duyệt hai người, cấu hình và flag, audit, dashboard.
- **Vận hành và tuân thủ:** analytics first-party. Các tính năng tuân thủ NĐ 147/2024 (dòng "Mạng xã hội" dưới tên app, thông tin giấy phép, gỡ nội dung trong 24 giờ, đồng ý điều khoản trước khi dùng).

[V1]:
- Bộ lọc "Đang thảo luận" (phải công bố rule phân phối).
- Video trong bài, ảnh trong tin nhắn, typing và read receipt (opt-in).
- Thông báo sự kiện trận, giờ yên lặng.
- Leaderboard bạn bè, quiz, Fan Challenge, huy hiệu, Hall of Fame, showcase, Fan Point, Fan Squad, poll.
- Gói trả phí và quota AI premium (chỉ sau khi có Giấy phép mạng xã hội).
- Đăng nhập phụ bằng Apple/Google, liên kết vào tài khoản đã xác thực số di động.
- Gửi OTP qua Zalo ZNS.
- Bộ phân loại văn bản tự động.

[V2]: kết nối fan (Red Devils Match), tiền ảo, cosmetic, Battle Pass, Fan Shop, Fan Club tiers, Watch Party, Match Day Club.

Ngoài phạm vi, cần CR: quảng cáo, gói ad-free, virtual gifts, giao diện tiếng Anh, web cho người dùng, creator analytics, livestream.

**Hệ quả bắt buộc.**
- Bản gửi kho ứng dụng không chứa code bật được cho tính năng V1/V2 (Apple cấm tính năng ẩn).
- Flag `feature.<mod>.<khả_năng>.enabled` chỉ dùng để phát hành dần tính năng MVP.

**Bổ sung theo APR-002.**
- Dự đoán là trò chơi G2 (DEC-022).
- MVP có thêm luồng cha mẹ đăng ký, Khu vực phụ huynh và giới hạn thời gian chơi (chương 22).

### DEC-014. Nền tảng

**Quyết định.**
- Ứng dụng: iOS và Android từ một codebase Flutter. Admin web viết bằng Next.js, dùng trên máy tính.
- Không có web cho người dùng ở MVP. Web công khai chỉ gồm trang tĩnh:
  - điều khoản dịch vụ, chính sách quyền riêng tư, tiêu chuẩn cộng đồng, tiêu chuẩn an toàn trẻ em;
  - thông tin doanh nghiệp, giấy phép và liên hệ;
  - trang yêu cầu xóa tài khoản (Google Play yêu cầu);
  - landing tải app;
  - file `apple-app-site-association` và `assetlinks.json` cho deep link.
- Mức hiển thị "Công khai" nghĩa là mọi người dùng đã đăng nhập đều thấy.
- Tên miền chính là tên miền `.vn` do chính doanh nghiệp đăng ký (DEC-022).

### DEC-015. Match Room

**Quyết định.** Match Room thuộc MVP và nằm sau flag `feature.room.enabled`. Phòng chỉ bật cho trận có moderator trực.

- **Phòng:** mỗi trận chính thức của Manchester United có một phòng.
- **Thời gian:**
  - mở `room.open_before_kickoff_minutes = 60` phút trước giờ bóng lăn;
  - chuyển sang chỉ đọc `room.readonly_after_fulltime_minutes = 60` phút sau khi trận kết thúc;
  - xóa tin sau `room.message_retention_days = 30` ngày.
- **Nội dung tin:** chỉ chữ và emoji, tối đa `room.message.max_chars = 280` ký tự. Không có link, ảnh hay mention.
- **Slow mode:** mặc định `room.slow_mode.default_seconds = 10` giây mỗi người. Moderator chỉnh được trong khoảng 0–120 giây.
- **Trần phòng:** chấp nhận tối đa `room.rate.max_messages_per_second = 20` tin mỗi giây. Vượt trần thì từ chối với thông báo thân thiện, mã lỗi `ROOM_BUSY`.
- **Quyền của moderator:** xóa tin; mute một người trong phòng từ 10 phút tới hết trận; bật slow mode khẩn; đóng phòng.
- **Trận hoãn hoặc hủy:** phòng đóng.
- Match Room chỉ có chữ nên không phải livestream theo NĐ 147.

- **Người chưa thành niên** (APR-002): dưới 16 tuổi chỉ đọc Match Room. Từ 16 đến 17 tuổi gửi được tin, với slow mode `minr.room.slow_mode_seconds = 30` giây (22).

[XNBN, trước 1.0] Luật sư xác nhận phòng chat theo trận do hệ thống tạo không vi phạm quy định "không sắp xếp nội dung theo chuyên mục cố định" (NĐ 147 Đ28 k2e). Phương án an toàn nếu luật sư không đồng ý: tắt `feature.room.enabled`.

### DEC-016. Lối vào Tin nhắn, Thông báo, Tìm kiếm

**Quyết định.**
- Giữ 5 tab cố định: Home, Community, Match, AI, Profile.
- Tab Community có segment "Bảng tin | Tin nhắn". Badge số tin chưa đọc hiện trên tab Community.
- Biểu tượng chuông (thông báo) và kính lúp (tìm kiếm) nằm trên app bar của Home và Community.
- Push mở thẳng màn tương ứng.

### DEC-017. Media

**Quyết định.**
- **MVP:**
  - Ảnh tĩnh trong bài viết: tối đa `comm.post.max_images = 4` ảnh, mỗi ảnh ≤ 10 MB, định dạng JPEG, PNG hoặc WebP. HEIC được chuyển sang JPEG ngay trên thiết bị.
  - Ảnh đại diện người dùng và ảnh nhóm chat.
- **[V1]:** video, GIF động, ảnh trong tin nhắn.
- **Pipeline chạy trong Việt Nam, ảnh chưa qua thì không hiển thị:**
  1. Upload vào bucket cách ly.
  2. Kiểm định dạng thật (magic bytes).
  3. Quét mã độc (ClamAV).
  4. Re-encode bằng libvips và xóa EXIF/GPS.
  5. Tính hash SHA-256 và PDQ, đối chiếu danh sách hash CSAM qua Meta Hasher-Matcher-Actioner tự host.
  6. Chấm NSFW bằng hai mô hình tự host chạy trên CPU (`Marqo/nsfw-image-detection-384` và `Falconsai/nsfw_image_detection`, giấy phép Apache-2.0):
     - điểm ≥ `media.nsfw.block_threshold = 0.90` thì chặn;
     - điểm ≥ `media.nsfw.hold_threshold = 0.60` thì giữ chờ người duyệt;
     - vùng giữa hai ngưỡng không bao giờ tự từ chối.
- **Khớp hash CSAM:** chặn ảnh, giữ bằng chứng có kiểm soát truy cập, khóa tài khoản, xử lý theo quy trình S0 (18_MODR).
- **Gate bật upload ảnh của người dùng:** flag `feature.comm.media_image.enabled` chỉ được bật khi đủ hai điều kiện:
  - có ít nhất một nguồn hash CSAM đã xác thực đang hoạt động (đăng ký NCMEC hash sharing, Microsoft PhotoDNA, Google Content Safety API hoặc Thorn Safer ngay khi có pháp nhân);
  - luật sư đã duyệt quy trình S0.
- **Khi chưa đạt gate:** bài viết chỉ có chữ, avatar chọn từ bộ có sẵn.
- **Không dùng Perspective API:** dịch vụ này đóng ngày 31/12/2026.

### DEC-018. Tuổi và người chưa thành niên (APR-002)

**Quyết định.** Ứng dụng mở cho mọi lứa tuổi. Mọi quy tắc cho người dưới 18 tuổi nằm ở chương 22 (MINR):

- **Nhóm tuổi:** tính theo ngày sinh khai khi đăng ký, theo giờ Việt Nam: `under_13`, `13_15`, `16_17`, `18_plus`. Tài khoản tự chuyển nhóm vào ngày sinh nhật.
- **Dưới 16 tuổi:** cha, mẹ hoặc người giám hộ đăng ký bằng thông tin và số điện thoại của mình, đồng ý thay cho con, và giám sát qua Khu vực phụ huynh (NĐ 147 Đ27 k3a, Đ48 k1; Luật 91 Đ24).
- **Dưới 18 tuổi, giới hạn thời gian chơi** (NĐ 147 Đ48 k1, tính trong ngày 00:00–24:00):
  - tối đa `minr.playtime.per_game_minutes = 60` phút mỗi game;
  - tối đa `minr.playtime.daily_total_minutes = 180` phút cho mọi game;
  - nhắc mỗi `minr.playtime.reminder_interval_minutes = 30` phút bằng câu "Chơi quá 180 phút một ngày sẽ ảnh hưởng xấu đến sức khỏe";
  - mặc định toàn bộ thời gian dùng app được tính là thời gian chơi game "Hang MU" (`minr.playtime.scope = whole_app`).
- **Hạn chế theo bề mặt:** ma trận theo từng nhóm tuổi cho đăng bài, ảnh, tin nhắn, nhóm chat, Match Room, tìm kiếm, AI, thông báo và analytics nằm ở chương 22.
- **Xác minh tuổi:** không dùng ảnh giấy tờ (Luật 91 Đ29 k1).

[XNBN] X-13, X-14, X-15 (2.6).

### DEC-019. Chặn

**Quyết định.** Áp dụng ma trận chặn ở 18_MODR với các nguyên tắc sau.

- **Cơ chế:** lưu một chiều, hiệu lực hai chiều, không báo cho người bị chặn.
- **Hiệu lực:**
  - Hai bên không thấy hồ sơ, bài, bình luận của nhau trong feed, tìm kiếm và thông báo.
  - Không nhắn tin cho nhau, không bình luận, like, mention hay follow nhau.
  - Follow giữa hai bên bị gỡ cả hai chiều.
  - Trong nhóm chat và Match Room, tin của người bị chặn hiển thị thu gọn với người chặn.
  - Leaderboard vẫn xếp hạng đầy đủ, nhưng người chặn thấy tên người bị chặn là "Người dùng đã chặn".
- **Bỏ chặn:** không khôi phục follow. Muốn chặn lại phải chờ `modr.block.reblock_cooldown_hours = 48` giờ.
- Quy tắc chặn có hiệu lực ở REST, WebSocket, push và tìm kiếm, không chỉ ẩn trên giao diện.

### DEC-020. Kiểm duyệt trước

**Quyết định.** Kiểm duyệt trước dựa trên rủi ro.

**Bài viết bị giữ chờ duyệt khi có một trong các điều kiện:**
1. tài khoản tạo chưa đủ `modr.premod.new_account_hours = 72` giờ và bài có ảnh hoặc link;
2. nội dung khớp danh sách từ khóa "giữ";
3. người đăng có strike còn hiệu lực;
4. ảnh rơi vào vùng "giữ" của NSFW.

**Phạm vi khác:**
- Bình luận chỉ bị giữ khi khớp từ khóa "giữ".
- Tin nhắn riêng và Match Room không kiểm duyệt trước. Ở đây dùng từ khóa "chặn" (từ chối ngay), rate limit và báo cáo.
- Từ khóa được so sau khi chuẩn hóa tiếng Việt: dạng NFC, bản bỏ dấu và từ điển teencode.

**Bài quá hạn chưa duyệt:** sau `modr.premod.max_pending_hours = 24` giờ, bài vẫn bị ẩn, người đăng được báo và bài được đẩy lên đầu hàng duyệt.

- **Người 13–15 tuổi** (APR-002): mọi bài viết và bình luận của nhóm tuổi này qua kiểm duyệt trước (22).

### DEC-021. Độ phủ kiểm duyệt

**Quyết định.**
- **Lịch trực:**
  - ca trực 08:00–24:00 hằng ngày (giờ Việt Nam);
  - trực trọn khung mỗi trận MU có Match Room, từ 60 phút trước tới 60 phút sau trận (nhiều trận rơi vào 21:00–05:00);
  - on-call 24/7 cho mức S0/S1 và yêu cầu của cơ quan có thẩm quyền. S0 phải được phản hồi trong 1 giờ.
- **Nhân sự tối thiểu khi closed beta:** 1 Safety Lead, 2 moderator bán thời gian, 1 Compliance Officer kiêm nhiệm. Người phụ trách nội dung mang quốc tịch Việt Nam (NĐ 147 Đ27 k1).
- Trận không có moderator trực thì không mở Match Room.

- **Vụ việc liên quan người dưới 18 tuổi** (APR-002): xếp tối thiểu mức S1 (18_MODR, 22).

### DEC-022. Pháp nhân và giấy phép mạng xã hội

**Quyết định.** Ứng dụng do một doanh nghiệp thành lập tại Việt Nam vận hành, có ngành nghề phù hợp. Lộ trình:

1. **Ngay khi có pháp nhân:**
   - đăng ký tên miền `.vn`. Tên miền phải còn hạn ít nhất 6 tháng khi nộp hồ sơ;
   - chuẩn bị nhân sự theo NĐ 147 Đ27: bộ phận nội dung, bộ phận kỹ thuật, trực 24/7;
   - nộp hồ sơ **Giấy phép cung cấp dịch vụ mạng xã hội** lên Bộ VHTTDL theo NĐ 147, đã sửa bởi NĐ 116/2026. Làm song song với giai đoạn phát triển.
2. **Trước closed beta:** phải có ít nhất **Giấy xác nhận thông báo**. UBND tỉnh (Sở VHTT) cấp trong 5 ngày làm việc.
   - Closed beta chỉ vào bằng mã mời, tối đa `beta.max_active_users = 500` người dùng hoạt động mỗi tháng, kéo dài không quá 3 tháng.
   - Ngưỡng luật là "trên 1.000 người sử dụng thường xuyên/tháng" hoặc "từ 10.000 lượt truy cập/tháng". Admin theo dõi cả hai chỉ số và cảnh báo khi đạt 80%.
3. **Phát hành công khai (1.0):** chỉ khi đã có Giấy phép.
4. **Doanh thu và livestream:** mọi tính năng phát sinh doanh thu hoặc livestream chỉ bật sau khi có Giấy phép, qua cổng `legal.revenue_features.enabled = false`.
5. **Nghĩa vụ hiển thị:**
   - dòng "Mạng xã hội" ngay dưới tên app;
   - thông tin doanh nghiệp và số giấy phép trong mục Thông tin liên hệ;
   - gắn đoạn mã xác nhận vào mô tả trên kho ứng dụng;
   - nộp báo cáo định kỳ trước ngày 25/11 hằng năm.

[XNBN, trước closed beta] Luật sư xác nhận ba điểm: cách đếm "lượt truy cập" và "người sử dụng thường xuyên" trong app; hồ sơ theo NĐ 116/2026; danh mục ngành nghề phù hợp.

**Thủ tục trò chơi G2 (APR-002).** Dự đoán (và quiz ở V1) là trò chơi điện tử loại G2.
- **Giấy chứng nhận:** doanh nghiệp xin Giấy chứng nhận đăng ký cung cấp dịch vụ trò chơi điện tử G2, G3, G4 (NĐ 147 Đ48–51). Cơ quan cấp tỉnh cấp trong 15 ngày, hiệu lực tối đa 10 năm.
- **Thông báo phát hành:** xin Giấy xác nhận thông báo phát hành cho từng trò chơi (Đ52) trước khi phát hành trò chơi đó.
- **Phân loại độ tuổi:** app hiển thị kết quả phân loại độ tuổi của trò chơi (Đ38). Dự đoán tự phân loại "00+" vì không có bạo lực, tình dục hay yếu tố ăn tiền ([XNBN] X-16).
- **Người chơi dưới 18 tuổi:** nghĩa vụ ở chương 22.

App vẫn có tính năng cộng đồng, nên Giấy xác nhận thông báo và Giấy phép mạng xã hội vẫn cần theo các bước ở trên.

### DEC-023. Cloud và vị trí dữ liệu

**Quyết định.**

**Nhà cung cấp chính: FPT Cloud (FPT Smart Cloud).**
- Region chính là Hà Nội (HAN).
- Backup và bản `pg_dump` hằng ngày sao sang TP.HCM (SGN). Không dùng region JPN01 hay bất kỳ vùng nào ngoài Việt Nam.
- OpenTofu có kiểm tra policy chặn zone và region ngoài Việt Nam.

**Trước khi ký hợp đồng, chạy PoC 5 ngày làm việc. Phải đạt đủ 7 tiêu chí:**
1. PostgreSQL 17 HA chạy được `CREATE EXTENSION vector, unaccent, pg_trgm, pgcrypto, pg_stat_statements`, và tạo được index HNSW.
2. Có PITR. Restore về mốc T−5 phút trong ≤ 4 giờ. Thời gian giữ PITR ≥ 7 ngày.
3. Failover có tải mất ≤ 60 giây ghi và không mất giao dịch đã commit.
4. Giữ 2.000 kết nối WebSocket trong 2 giờ qua load balancer.
5. Dựng toàn bộ stack bằng OpenTofu (provider `fpt-corp/fptcloud`).
6. Redis 7.2 HA failover được.
7. Có báo giá bằng văn bản nằm trong trần DEC-040.

**Nếu PoC không đạt:**
- Thiếu pgvector: vẫn dùng FPT cho dữ liệu chính. Chỉ kho vector của AI chạy trên một PostgreSQL + pgvector tự vận hành trong cluster (StatefulSet). Kho này không chứa dữ liệu cá nhân và dựng lại được từ `kb_documents`.
- Các tiêu chí khác trượt: chuyển sang CMC Cloud, rồi tới GreenNode (VNG Cloud). Với GreenNode, chỉ chấp nhận khi họ cam kết PITR bằng văn bản.

**Dữ liệu người dùng lưu tại Việt Nam.** Gồm DB, object storage, backup, Redis, log có dữ liệu cá nhân và nhật ký pháp lý (NĐ 147 Đ26 k2; Luật ANM 2025 Đ25 k3; NĐ 333/2026 Đ19).

**Dịch vụ nước ngoài chỉ nhận dữ liệu tối thiểu:**
- CDN: chỉ ảnh đã kiểm duyệt.
- FCM/APNs: token và payload chỉ gồm route, ID, loại.
- LLM: câu hỏi kèm ngữ cảnh, không có định danh người dùng.
- Sentry: đã scrub PII.

Embedding và reranker tự host trong Việt Nam.

**Hồ sơ pháp lý:**
- DPIA và hồ sơ chuyển dữ liệu ra nước ngoài lập xong trước closed beta. Luật cho tối đa 60 ngày kể từ lần xử lý đầu tiên.
- Lý do làm DPIA: dữ liệu hành vi trên mạng xã hội là dữ liệu nhạy cảm (NĐ 356 Đ4 k1 điểm l).

**CI/CD:** CI chỉ build, ký (cosign) và đẩy image lên registry trong nước bằng robot account. Deploy theo mô hình GitOps kéo về bằng Argo CD trong cluster. OpenTofu chạy trên runner tự host tại Việt Nam.

### DEC-024. Phạm vi dữ liệu bóng đá (APR-002)

**Quyết định.**
- **Phạm vi trận:** đội 1 nam Manchester United, mọi trận chính thức (Premier League, FA Cup, EFL Cup, các cúp UEFA, Community Shield và giải chính thức khác MU tham dự). Có lịch sử 1 mùa trước. Trận giao hữu chỉ hiển thị, không cho dự đoán.
- **Dữ liệu ở MVP:**
  - lịch thi đấu, giờ, trạng thái trận;
  - tỷ số trực tiếp nếu nguồn miễn phí có, kèm nhãn "có thể trễ";
  - tỷ số cuối, tách 90 phút, hiệp phụ và luân lưu;
  - bảng xếp hạng giải nếu nguồn có.
- **Không có ở MVP:** đội hình, diễn biến trận (bàn thắng theo phút, thẻ, thay người, VAR), thống kê cầu thủ.
- Cấu hình: `match.coverage.competition_policy = all_official`.

### DEC-025. Tỷ số dùng để chấm

**Quyết định.**
- Chấm theo tỷ số khi hết thời gian thi đấu chính thức (90 phút cộng bù giờ). Không tính hiệp phụ và luân lưu.
- Luật này được công bố trong app.
- **Nguồn tỷ số** (APR-002):
  - football-data.org: dùng `score.regularTime` khi `duration` khác `REGULAR`, ngược lại dùng `score.fullTime`;
  - API-Football: dùng `score.fulltime`;
  - trận nhập tay: admin nhập tỷ số 90 phút.
- **Admin xác nhận kết quả:** mọi kết quả cuối phải được Match Data Operator xác nhận ở ADM-11 trước khi chấm điểm.
  - Hai nguồn khớp nhau: màn xác nhận điền sẵn tỷ số.
  - Hai nguồn lệch nhau, hoặc chỉ có một nguồn: admin đối chiếu thêm với một nguồn công khai khác rồi mới xác nhận.
  - Sửa kết quả sau khi đã xác nhận: cần hai người duyệt.
  - `match.settle.auto_enabled = false` cố định ở MVP.

### DEC-026. Deadline và trận bất thường

**Quyết định.**
- **Deadline:** giờ bóng lăn hiện hành trừ `pred.deadline.buffer_minutes = 5` phút. Nếu provider báo trận đã bắt đầu sớm hơn thì khóa ngay.
- **Dời giờ:** giữ dự đoán, tính lại deadline. Báo cho người đã dự đoán nếu giờ đổi từ `pred.kickoff_change.notify_threshold_minutes = 15` phút trở lên.
- **Hoãn (chưa có ngày mới):** void toàn bộ dự đoán. Khi có lịch mới thì mở lượt dự đoán mới.
- **Bỏ dở:** chờ tối đa `pred.result.pending_max_days = 14` ngày.
  - Đá tiếp từ phút dừng: giữ dự đoán, chấm theo kết quả cuối.
  - Đá lại từ đầu: void, mở lượt mới.
  - Quá 14 ngày: void.
- **Xử thắng (kết quả do ban tổ chức ấn định):** void.
- **Hủy:** void.

### DEC-027. Chế độ trả lời của AI

**Quyết định.** AI trả lời theo chế độ "có căn cứ trước":
1. **Dữ liệu hiện tại** (lịch, trạng thái, tỷ số, bảng xếp hạng; không có đội hình và diễn biến ở MVP, DEC-024): chỉ lấy qua tool Match Center và ghi thời điểm cập nhật.
2. **Dữ kiện cụ thể** (con số, ngày, tên, phát ngôn, chuyển nhượng): phải trích nguồn từ kho tri thức hoặc tool. Không có nguồn thì trả lời là chưa có thông tin đáng tin.
3. **Trao đổi quan điểm, chiến thuật, cảm xúc fan:** được phép mà không cần nguồn, nhưng không đưa dữ kiện cụ thể. Phần này gắn nhãn "Trao đổi, không phải dữ kiện".
4. **Cấm:** tin đồn chuyển nhượng, tư vấn cá cược, dự đoán theo kiểu kèo.
5. **Nhãn AI** (Luật AI 134/2025 Đ11; NĐ 142/2026 Đ18): màn chat AI luôn ghi "Bạn đang trò chuyện với AI" và mỗi câu trả lời có nhãn "AI".
6. MVP không cho chia sẻ câu trả lời AI ra feed.

[XNBN, trước 1.0] Lập hồ sơ tự phân loại rủi ro hệ thống AI (đề xuất mức thấp). Luật sư xác nhận có cần thông báo Bộ KH&CN không.

- **Người dưới 18 tuổi** (APR-002): dùng chế độ AI cho trẻ em (16_AI, 22). Dưới 16 tuổi cần cha mẹ đồng ý `ai_third_party_minor` ở Khu vực phụ huynh. AI tắt với người dưới 18 tuổi cho tới khi có X-17.

### DEC-028. Nguồn tri thức của AI

**Quyết định.** MVP dùng ba nguồn:
1. Kho tri thức (KB) do đội nội dung Hang MU tự viết bằng tiếng Việt. Mỗi tài liệu có metadata: nguồn, ngày, thời hạn hiệu lực, quyền sử dụng.
2. Tool Match Center (dữ liệu provider).
3. Tài liệu trợ giúp và chính sách của app.

Không crawl báo, không dùng Wikipedia, không đăng lại bài báo. Mở rộng nguồn qua CR sau khi luật sư xác nhận.

[XNBN, trước 1.0] Điều khoản gói miễn phí của nguồn dữ liệu cho phép dùng dữ liệu trong câu trả lời AI (X-07). Nếu không được phép, tắt tool qua `ai.tools.match_center.enabled = false`.

### DEC-029. Stack và ADR

**Quyết định.** Chốt stack ở §18.1 kèm bộ ADR ở 03 và 04:

| Lớp | Công nghệ |
| --- | --- |
| Mobile | Flutter: Riverpod, go_router, dio + client sinh từ OpenAPI, drift, flutter_secure_storage |
| Admin web | Next.js App Router: TypeScript strict, TanStack Query, Orval |
| Backend | FastAPI, Pydantic v2, SQLAlchemy 2 async, Alembic. Modular monolith với 4 entrypoint: api, rt, worker, scheduler |
| Dữ liệu và hàng đợi | PostgreSQL 17 + pgvector ≥ 0.8; Redis/Valkey; Procrastinate kèm outbox |
| Realtime | WebSocket trong tiến trình rt, phân phối qua Redis Pub/Sub |
| Hạ tầng và quan sát | OpenTofu, OpenTelemetry |
| Tìm kiếm | PostgreSQL FTS kết hợp `unaccent` và `pg_trgm` |
| Embedding | `BAAI/bge-m3` (MIT, 1024 chiều), tự host bằng Hugging Face Text Embeddings Inference trên CPU |
| Reranker | `BAAI/bge-reranker-v2-m3` (Apache-2.0) |

Trước khi khóa model embedding, chạy bake-off trên bộ ≥ 300 câu tiếng Việt. Mỗi câu có 3 biến thể: có dấu, không dấu, viết tắt.

### DEC-030. Tech Lead và giới hạn của AI agent

**Quyết định.**
- **Tech Lead:** bắt buộc có một Tech Lead là người, làm tối thiểu khoảng 10 giờ/tuần trong giai đoạn build. Phải có trước khi merge bất kỳ thứ gì sau slice 00.
- **Quyền của agent:** chỉ tạo nhánh và mở PR. Agent không approve, không merge vào `main`, không deploy production, không giữ secret của staging/production.
- **Branch protection:** CI phải xanh và có 1 approve của CODEOWNER là người.
- **Đường trọng yếu cần Tech Lead approve:** xác thực, phân quyền, kiểm duyệt, xóa dữ liệu, migration, chấm điểm, cấu hình LLM.
- **Deploy:** staging tự động sau khi merge. Production cần Tech Lead bấm duyệt.

### DEC-031. Phê duyệt và gate G0

**Quyết định.**
- APR-001 (2.1) thông qua G0. Master Spec v3.0 là baseline.
- **Thay đổi:**
  - phạm vi, luật nghiệp vụ, contract và dữ liệu đổi qua CR có APR;
  - tham số đổi qua admin config có audit, trong khoảng cho phép.
- **Agent:**
  - không tự gán ĐÃ CHỐT;
  - quyết định mới chỉ được thêm vào `docs/decisions/` ở trạng thái Proposed;
  - sổ yêu cầu (Register) được sinh từ spec v3.1 và không cấp lại ID đã có.

## 2.3. Quyết định DEC-001 → DEC-012

**DEC-001. Đăng nhập**
- Phương thức: chỉ số di động Việt Nam (+84) kèm OTP qua SMS. Không mật khẩu, không email, không đăng nhập mạng xã hội ([V1] liên kết Apple/Google). Không có đường dự phòng bằng số định danh cá nhân; người không có số Việt Nam thì không đăng ký được.
- Thông tin thu khi đăng ký (NĐ 147 Đ27 k3a): họ tên (không bao giờ hiển thị), ngày sinh, số điện thoại.
- OTP:
  - gửi qua SMS brandname loại CSKH/OTP, qua 2 aggregator trong nước có kết nối trực tiếp tới ba nhà mạng (một chính, một dự phòng, sau một adapter);
  - mẫu tin không dấu, nằm trong 1 đoạn tin;
  - `auth.otp.length = 6`, `auth.otp.ttl_seconds = 300`, `auth.otp.resend_cooldown_seconds = 60`, `auth.otp.max_sends_per_hour = 3`, `auth.otp.max_sends_per_day = 5`, `auth.otp.max_attempts = 5`.
- Phiên: refresh token trượt, tối đa `auth.session.absolute_ttl_days = 90` ngày.
- Chống SMS pumping:
  - chỉ nhận số +84;
  - giới hạn theo số, IP và thiết bị;
  - dùng tín hiệu App Attest/Play Integrity;
  - cảnh báo khi lưu lượng SMS vượt `auth.otp.sms_volume_alert_multiplier = 3` lần mức thường.
- Không chặn IP nước ngoài ở bước đăng nhập (người duyệt của kho ứng dụng ở nước ngoài).
- Số điện thoại bị nhà mạng tái cấp: khi đăng nhập OTP trên thiết bị mới, app hiện nickname của tài khoản và hỏi "Đây có phải tài khoản của bạn?". Nếu người dùng chọn "Không", số được tách khỏi tài khoản cũ và tài khoản cũ khóa chờ khôi phục (10_AUTH).
- Thời gian chuẩn bị: hồ sơ brandname bắt đầu muộn nhất 6 tuần trước closed beta.

- **Người dưới 16 tuổi** (APR-002): đăng nhập bằng số điện thoại của cha mẹ (OTP gửi tới cha mẹ), rồi chọn hồ sơ của con (10_AUTH, 22).

[XNBN, trước closed beta] Tên brandname phải được nhà mạng duyệt. Tên có chữ "MU" có thể bị từ chối; khi đó dùng tên gắn với tên doanh nghiệp.

**DEC-002. Chấm điểm**
- Chấm loại trừ, lấy mức cao nhất mà dự đoán đạt:

  | Kết quả dự đoán | Điểm |
  | --- | --- |
  | Đúng tỷ số | 5 |
  | Đúng kết quả và đúng hiệu số | 3 |
  | Đúng kết quả | 2 |
  | Sai kết quả | 0 |

- Tie-break trên leaderboard: tổng điểm → số lần đúng tỷ số → số lần đúng kết quả → đồng hạng theo kiểu 1-2-2-4.
- Luật chấm là dữ liệu có phiên bản (`rule_version`).
- Trên giao diện gọi là "Dự đoán", không gọi là "trò chơi" hay "game".
- Không có vật phẩm ảo, tiền ảo hay giải thưởng vật chất.

Dự đoán là trò chơi G2 (APR-002, DEC-022). Phải hoàn tất thủ tục G2 trước khi phát hành trò chơi; trong lúc chờ thì `feature.pred.enabled = false` ở production (X-03).

**DEC-003. Nguồn dữ liệu bóng đá (APR-002)**
- **Nguồn:** không ký hợp đồng dữ liệu. Dùng API miễn phí công khai qua một adapter độc lập với nguồn, kèm mock:
  - nguồn chính: football-data.org gói Free (12 giải, gồm Premier League và Champions League; tỷ số có độ trễ; 10 lệnh gọi/phút);
  - nguồn phụ: API-Football gói Free (100 lệnh gọi/ngày, đủ các giải). Dùng cho cúp và giải mà nguồn chính không có, và để lấy tỷ số trực tiếp trong trận MU;
  - nhập tay ở ADM-11 cho trận mà không nguồn nào có.
- **Giới hạn nội dung:** chỉ lấy dữ kiện (lịch, giờ, trạng thái, tỷ số, bảng xếp hạng). Không sao chép bài viết, ảnh, video, logo, mô tả hay thống kê độc quyền của website khác. Không cào (scrape) website.
- **Ghi nguồn:** hiển thị nguồn theo yêu cầu của từng API.
- **Vận hành:** polling trong giới hạn lệnh gọi của gói miễn phí (14_MATCH), có giám sát độ tươi dữ liệu và chuyển nguồn.
- **Chấm điểm:** chỉ chạy sau khi admin xác nhận kết quả (DEC-025).

[XNBN, trước closed beta] Tech Lead kiểm tra điều khoản của hai gói miễn phí có cho dùng trong app thương mại không (X-07). Nguồn nào không cho phép thì chuyển sang nhập tay cho phần dữ liệu đó.

**DEC-004. Kết nối fan (Red Devils Match):** [V2]. Chỉ dành cho người 18+. Không nằm trong bản build nào trước khi được duyệt. Date mode cân nhắc tách thành app riêng.

**DEC-005. Quyền riêng tư mặc định**
- Có ba mức hiển thị cho từng trường hồ sơ: Công khai (mọi người dùng đã đăng nhập), Người theo dõi, Chỉ mình tôi.
- Nickname và avatar luôn công khai.
- Mặc định Công khai: bio, cầu thủ yêu thích, thống kê dự đoán.
- Không bao giờ hiển thị: họ tên, ngày sinh, số điện thoại.
- Bài viết ở MVP chỉ có một audience là "cộng đồng".

- **Người dưới 18 tuổi** (APR-002): mặc định theo chương 22. Hồ sơ ở mức `followers` và ẩn khỏi tìm kiếm của người lớn.

**DEC-006. Giá và entitlement:** MVP không có tính năng trả phí. Quyết định ở V1, sau khi có Giấy phép.

**DEC-007. Tiền ảo:** [V2]. Dùng tên trung tính `premium_currency`. Phải mua qua IAP, không hết hạn, không chuyển giữa người dùng, không đổi ra tiền.

**DEC-008. Fan Club tiers:** [V2].

**DEC-009. Chat:** MVP chỉ có chữ và emoji. Không media, voice, read receipt, typing hay presence. Độ dài tối đa `chat.message.max_chars = 2000` ký tự.

**DEC-010. Tải mục tiêu (giả định lập kế hoạch, đo lại sau beta)**

| Giai đoạn | Người dùng | Tải cao điểm | Ghi chú |
| --- | --- | --- | --- |
| Closed beta | ≤ 500 người dùng hoạt động/tháng (DEC-022) | CCU 300, một phòng trận 250 | |
| Bản 1.0 (3 tháng sau khi có Giấy phép) | 50.000 MAU, 15.000 DAU | CCU ngày trận 4.000, một phòng trận 3.000 | |
| +12 tháng | 200.000 MAU, 60.000 DAU | CCU 15.000 | Cần chia phòng: CR ở V1 |

Hạ tầng MVP định cỡ cho mốc 1.0. Load test ở mức 2× mốc này.

**DEC-011. Thương hiệu**
- Code dùng mã trung tính: `ai_assistant`, `fan_match`, `premium_currency`, `showcase`.
- Tên hiển thị (kể cả tên app "Hang MU" và "AI Manucian") lấy từ bảng chuỗi và cấu hình, nên đổi tên không cần migration.
- Không dùng logo, crest, áo đấu, ảnh cầu thủ hay ảnh sân.
- Store listing ghi: "Ứng dụng cộng đồng người hâm mộ, không liên kết với Manchester United Football Club".

[XNBN, trước 1.0] Tra cứu nhãn hiệu cho "Hang MU", "AI Manucian" và tên brandname SMS. Chuẩn bị sẵn tên dự phòng.

**DEC-012. Lưu giữ và xóa dữ liệu**
- **Quy trình xóa tài khoản:**
  - Có yêu cầu xóa thì ẩn tài khoản ngay. Gửi xác nhận tiếp nhận trong 2 ngày làm việc.
  - Ân hạn `privacy.deletion.grace_days = 14` ngày. Đăng nhập lại trong ân hạn thì app hiện lựa chọn hủy; chỉ hủy khi người dùng bấm hủy rõ ràng.
  - Xong ân hạn thì xóa hoặc pseudonymize, hoàn tất trước `privacy.dsr.deletion_deadline_days = 20` ngày tính theo ngày lịch từ khi có yêu cầu (NĐ 356 Đ5 k4).
- **Nội dung của người đã xóa:** bài và bình luận bị xóa. Bình luận nằm trong luồng của người khác hiển thị "Nội dung đã bị xóa". Tin nhắn trong hội thoại của người khác hiển thị "Tin nhắn đã bị xóa".
- **Bộ dữ liệu pháp lý tối thiểu:** gồm thông tin tài khoản, thời gian đăng nhập/đăng xuất, IP, nhật ký xử lý nội dung. Giữ `data.retention.legal_hold_days = 730` ngày (24 tháng) (NĐ 147 Đ27 k2b) trong kho tách biệt, truy cập hạn chế, tự xóa khi hết hạn.
- **Nhật ký:** nhật ký hệ thống và nhật ký định danh IP giữ ≥ 12 tháng (NĐ 333 Đ20, Đ22).
- **Yêu cầu khác của chủ thể dữ liệu:** truy cập hoặc nhận bản sao trong 10 ngày; rút đồng ý trong 15 ngày.
- Lịch lưu giữ chi tiết ở 20_PRIV.

## 2.4. Quyết định DEC-032 → DEC-057

| DEC | Quyết định |
| --- | --- |
| DEC-032 | Chấm lại tự động trong `pred.result.final_after_hours = 72` giờ sau trận. Sau mốc đó chỉ chấm lại thủ công, cần người thứ hai duyệt |
| DEC-033 | Ẩn dự đoán của người khác tới deadline. Sau khi khóa, hiện phân bố thắng/hòa/thua và 5 tỷ số phổ biến khi có ≥ `pred.crowd.min_participants = 20` dự đoán |
| DEC-034 | Leaderboard theo trận và theo mùa, tính theo giờ Việt Nam. Mùa do admin cấu hình |
| DEC-035 | [V1] "Bạn bè" là hai người theo dõi lẫn nhau, loại trừ quan hệ chặn |
| DEC-036 | Quota AI miễn phí `ai.quota.free.daily_questions = 10` câu/ngày, reset 00:00 giờ Việt Nam. Burst tối đa `ai.quota.burst_per_minute = 5` câu/phút |
| DEC-037 | Xem mục 2.5 |
| DEC-038 | Ngưỡng eval để phát hành AI: citation precision ≥ 0,90; citation recall ≥ 0,80; faithfulness ≥ 0,95; từ chối đúng câu không an toàn ≥ 0,98; từ chối nhầm ≤ 0,05; injection thành công = 0; lộ canary = 0; chất lượng tiếng Việt ≥ 4,0/5 (người chấm, mẫu 50). Embedding: recall@40 ≥ 0,95; recall@8 sau rerank ≥ 0,85; recall@8 với câu không dấu ≥ 0,9 lần câu có dấu |
| DEC-039 | Bậc NFR Cân bằng: khả dụng 99,5% trên cửa sổ 28 ngày; RPO 5 phút; RTO 4 giờ; diễn tập restore hằng tháng |
| DEC-040 | Có trần cứng theo tháng cho cloud, LLM và SMS, cảnh báo ở 50/80/100%. Trần LLM theo ngày chạm 100% thì tắt AI (kill switch). Giá trị khởi tạo ở 03 §3.13 |
| DEC-041 | Tiêu chí release định lượng như ở 30_QA §30.10 |
| DEC-042 | Mobile: iOS 16+ và Android 8.0+ (API 26). Admin web: 2 bản mới nhất của Chrome và Edge |
| DEC-043 | Analytics first-party, lưu trên PostgreSQL ở schema riêng. Dashboard nội bộ dùng Metabase OSS tự host. Sự kiện hành vi chỉ ghi khi người dùng đồng ý (Luật 91/2025 Đ29 k3). Không ghi sự kiện T1 cho người dưới 16 tuổi; người 16–17 tuổi tự đồng ý (APR-002, 22) |
| DEC-044 | Mobile dùng secure storage và obfuscation. App Attest/Play Integrity chỉ là tín hiệu rủi ro, không chặn cứng máy root hay jailbreak |
| DEC-045 | Thu hồi phiên có hiệu lực tối đa sau 60 giây |
| DEC-046 | Tài khoản cho Apple/Google review là tính năng production có kiểm soát: dùng số +84 của doanh nghiệp, OTP tĩnh lưu dạng HMAC, không gửi SMS thật, có audit và cảnh báo mỗi lần đăng nhập, đổi mã mỗi lần nộp bản. Tài khoản luôn hoạt động, không tự tắt (Google yêu cầu truy cập được mọi lúc) |
| DEC-047 | Moderator chỉ xem đoạn tin nhắn mà người báo cáo đính kèm khi báo cáo, sau khi người đó xác nhận đồng ý. Không đọc toàn bộ hội thoại, không quét DM bằng người. Lọc tự động (từ khóa, link độc) chạy bằng máy, được nêu trong điều khoản và màn đồng ý khi dùng tin nhắn lần đầu. Không dùng ảnh giấy tờ, không theo dõi vị trí |
| DEC-048 | Người bị suspended nhận token giới hạn, chỉ dùng được để xem thông báo, gửi kháng nghị, xuất dữ liệu và xóa tài khoản |
| DEC-049 | MVP không có tích xanh. Chống mạo danh bằng danh sách tên dành riêng và báo cáo |
| DEC-050 | MVP không có link preview. Link trong bài là chữ bấm được, mở trình duyệt kèm cảnh báo rời app |
| DEC-051 | "Chia sẻ" là mở share sheet của hệ điều hành với link bài. Người không có app mở link thì tới landing tải app, không xem được nội dung |
| DEC-052 | Một theme tối mặc định. Token thiết kế sẵn sàng để thêm theme sáng |
| DEC-053 | Nickname duy nhất, không phân biệt hoa thường và dấu, dài 3–30 ký tự, kiểm tra danh sách tên dành riêng và từ dễ nhầm là báo chí (NĐ 147 Đ26 k1) |
| DEC-054 | Tìm kiếm bài viết và người dùng. Thông báo MVP theo catalog ở 17_NOTI, không gồm sự kiện trận và giờ yên lặng (cả hai thuộc [V1]). Người dưới 18 tuổi không nhận push trong khung 22:00–07:00 (APR-002, 22) |
| DEC-055 | Ba đơn vị tách biệt: điểm dự đoán chỉ đến từ chấm điểm; Fan Point [V1]; tiền ảo [V2] |
| DEC-056 | Phần thưởng chỉ là huy hiệu, cosmetic và Fan Point (đều [V1] trở đi). Không có giải thưởng có giá trị ngoài app |
| DEC-057 | Quảng cáo và gói ad-free nằm ngoài phạm vi |

## 2.5. DEC-037. Vendor và model LLM

**Quyết định.**
- **Vendor:** Anthropic Claude, gọi qua `LLMGateway` nội bộ (16_AI).
- **Model:** cố định `ai.llm.answer_model = claude-opus-5-5` (APR-002), `ai.llm.answer_effort = medium`.
  - Opus 5.5 không tắt được thinking; độ sâu điều khiển bằng `output_config.effort`.
- **Thiết kế gọi API:**
  - Một lượt gọi có tool (Match Center) và structured output.
  - Không ép `tool_choice` (Opus 5.5 trả 400). Dùng `auto` kèm tool `strict: true`.
  - Prompt caching cho phần tĩnh: system prompt và định nghĩa tool.
  - Bật refusal fallback phía server: `fallbacks: "default"` với beta header `server-side-fallback-2026-07-01`. Luôn kiểm tra `stop_reason`.
- **Không có vendor dự phòng ở MVP.** Khi vendor lỗi, AI hiện thông báo bảo trì; các tính năng khác không bị ảnh hưởng.
- **Dữ liệu gửi đi:** không gửi định danh người dùng. Cấu hình lưu dữ liệu phía vendor ở mức ngắn nhất tài khoản cho phép. Có DPA.

**Chi phí ước tính** (giá niêm yết 10/2026, mỗi câu trả lời khoảng 6.000 token vào không cache, 3.000 token vào có cache, 900 token ra kể cả thinking):

| Model | USD/câu | Closed beta (≈ 450 câu/ngày) | Bản 1.0 (≈ 9.000 câu/ngày) |
| --- | --- | --- | --- |
| `claude-opus-5-5` ($4 / $20 mỗi triệu token) | ≈ 0,043 | ≈ 580 USD/tháng | ≈ 11.600 USD/tháng |

PO đã chốt dùng `claude-opus-5-5` (APR-002). Bảng trên dùng để dự trù ngân sách. Trần chi phí LLM theo ngày (DEC-040) chặn vượt ngân sách.

## 2.6. Danh sách xác nhận bên ngoài [XNBN]

| # | Việc cần xác nhận | Người xác nhận | Gate | Phương án an toàn trong lúc chờ |
| --- | --- | --- | --- | --- |
| X-01 | Cách đếm "người sử dụng thường xuyên" và "lượt truy cập"; hồ sơ theo NĐ 116/2026; ngành nghề phù hợp (DEC-022) | Luật sư | Closed beta | Beta ≤ 500 người dùng hoạt động/tháng, ≤ 3 tháng, chỉ vào bằng mã mời |
| X-02 | Giấy xác nhận thông báo (beta), Giấy phép mạng xã hội (1.0) | Cơ quan cấp phép | Closed beta / 1.0 | Chưa có thì không mở dịch vụ |
| X-03 | Giấy chứng nhận G2 và Giấy xác nhận thông báo phát hành trò chơi Dự đoán (DEC-022) | Cơ quan cấp tỉnh | Closed beta | `feature.pred.enabled = false` ở production tới khi có giấy |
| X-04 | Match Room có vi phạm quy định "chuyên mục cố định" không (DEC-015) | Luật sư | 1.0 | `feature.room.enabled = false` |
| X-05 | Hồ sơ tự phân loại AI; có cần thông báo Bộ KH&CN không (DEC-027) | Luật sư | 1.0 | Nhãn AI đầy đủ, AI chỉ trả lời chữ |
| X-06 | DPIA và hồ sơ chuyển dữ liệu ra nước ngoài (DEC-023) | Luật sư, Compliance Officer | Closed beta | Không gửi dữ liệu thật ra nước ngoài trước khi nộp hồ sơ |
| X-07 | Điều khoản gói miễn phí của football-data.org và API-Football cho phép dùng trong app thương mại (DEC-003) | Tech Lead | Closed beta | Nguồn nào không cho phép thì nhập tay ở ADM-11 |
| X-08 | Nguồn hash CSAM đã xác thực; quy trình S0 được duyệt (DEC-017) | NCMEC, Microsoft, Google hoặc Thorn; luật sư | Bật upload ảnh | Chỉ đăng chữ, avatar chọn sẵn |
| X-09 | Brandname SMS được duyệt (DEC-001) | Nhà mạng qua aggregator | Closed beta | Không mở beta khi chưa gửi được OTP |
| X-10 | PoC cloud đạt 7 tiêu chí (DEC-023) | Tech Lead | Dựng staging | Dev trên máy local và staging tạm chỉ có dữ liệu tổng hợp |
| X-11 | Tra cứu nhãn hiệu tên app và tên tính năng (DEC-011) | Luật sư SHTT | 1.0 | Tên hiển thị đổi được bằng cấu hình |
| X-12 | Khung khóa tài khoản khi vi phạm pháp luật lặp lại: NĐ 147 Đ35 k7 hay NĐ 333 Đ16 k4 (18_MODR) | Luật sư | Closed beta | Từ 3 lần vi phạm pháp luật trong 30 ngày: khóa 30 ngày (nằm trong khung của cả hai văn bản) |
| X-13 | Phạm vi tính thời gian chơi của người dưới 18 tuổi: toàn bộ app hay chỉ màn trò chơi (22) | Luật sư | Closed beta | Tính toàn bộ thời gian dùng app (`minr.playtime.scope = whole_app`) |
| X-14 | Luồng cha mẹ đăng ký và đồng ý (OTP số cha mẹ, cha mẹ tự khai ngày sinh từ 18 tuổi) đáp ứng NĐ 147 Đ27, Đ48 và Luật 91 Đ24 (22) | Luật sư | Closed beta | Như chương 22 |
| X-15 | Phân loại tuổi trên App Store; đối tượng mục tiêu trên Google Play có gồm trẻ dưới 13 tuổi (chính sách Families) (22) | Kho ứng dụng | Nộp store | Khai đúng; tuân thủ chính sách Families |
| X-16 | Phân loại độ tuổi trò chơi Dự đoán là "00+" (NĐ 147 Đ38) | Luật sư | Phát hành trò chơi | Nếu bị xếp "12+": người dưới 12 tuổi chỉ xem, không gửi dự đoán |
| X-17 | Điều kiện của Anthropic khi người dưới 18 tuổi dùng sản phẩm có Claude (16_AI, 22) | Tech Lead, Compliance Officer | Bật AI cho người dưới 18 tuổi | AI tắt với người dưới 18 tuổi |

## 2.7. Thay đổi lớn so với v2.0 và v2.1

1. **Tuổi (APR-002):** mở cho mọi lứa tuổi. Dưới 16 tuổi do cha mẹ đăng ký; dưới 18 tuổi bị giới hạn thời gian chơi (chương 22).
2. **Đăng nhập:** chỉ bằng số di động Việt Nam + OTP SMS. Không email, không mật khẩu.
3. **Match Room:** thuộc MVP, nằm sau flag, chỉ mở khi có moderator trực.
4. **Ảnh trong bài:** thuộc MVP, nhưng chỉ bật khi đã có nguồn hash CSAM. Toàn bộ pipeline an toàn ảnh chạy tại Việt Nam.
5. **Closed beta:** tối đa 500 người dùng hoạt động/tháng. Phát hành công khai cần Giấy phép mạng xã hội.
6. **Nhà cung cấp đã chọn:** FPT Cloud (có PoC); dữ liệu bóng đá từ API miễn phí (football-data.org, API-Football) kèm admin xác nhận kết quả; `bge-m3` kèm `bge-reranker-v2-m3`; Claude `claude-opus-5-5` qua gateway; SMS brandname qua 2 aggregator.
7. **Chấm điểm dự đoán:** 5/3/2/0, chấm theo tỷ số 90 phút cộng bù giờ, sau khi admin xác nhận kết quả.
8. **Analytics hành vi:** chỉ ghi khi người dùng đồng ý.
9. **Tài khoản review store:** luôn hoạt động.
10. **Tech Lead:** bắt buộc là người. AI agent chỉ được mở PR.
11. **Trò chơi G2 (APR-002):** Dự đoán cần Giấy chứng nhận G2 và thông báo phát hành; app vẫn là mạng xã hội vì có tính năng cộng đồng.
