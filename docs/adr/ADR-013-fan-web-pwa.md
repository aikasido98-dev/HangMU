# ADR-013 — Web cho fan: responsive, cài được như app (PWA), thay cho app Flutter

- Trạng thái: Accepted (APR-004; 01/12/2026, chi tiết do agent quyết theo APR-003 trong phạm vi CR-295). Thay ADR-008. Sửa ADR-007 ở chỗ trang công khai.
- Bối cảnh:
  - PO bỏ app iOS và Android khỏi MVP (APR-004). Người dùng dùng một bản web chạy tốt trên máy tính, laptop và trình duyệt điện thoại, và cài được ra màn hình chính điện thoại.
  - Backend, contract và admin web (ADR-007) đã có.
  - App Flutter (`mobile/`) đã có màn của slice 01, 02, 04. Cần quyết dựng web cho fan ở đâu, giữ phiên thế nào, làm PWA tới mức nào, và xử lý code Flutter ra sao.

## Quyết định

1. **Dự án riêng `fan-web/`.**
   - Next.js App Router, gói `@hangmu/fan-web` trong pnpm workspace. Cùng bộ công cụ với `web/` (ADR-007): TypeScript strict với `noUncheckedIndexedAccess`, TanStack Query, client và hook do Orval sinh (`@hangmu/api-client`), mọi lệnh gọi qua `@hangmu/api-fetch`, next-intl tiếng Việt, Vitest, Playwright.
   - `web/` vẫn là admin, deploy riêng sau VPN.
   - Trang công khai chuyển sang `fan-web/`, cùng tên miền với web cho fan: văn bản pháp lý, giới thiệu, yêu cầu xóa tài khoản. Phần này sửa DEC-067 mục 2.
2. **Phiên qua BFF, trình duyệt không cầm token.**
   - Route handler `/bff/api/v1/*` của `fan-web` giữ access token và refresh token trong cookie niêm phong `__Host-hm_s`: AES-256-GCM, HttpOnly, Secure, `SameSite=Lax`. Lax để link từ Zalo hay Facebook mở ra vẫn còn đăng nhập.
   - Lệnh ghi phải có CSRF token (double submit, `__Host-hm_csrf`) và `Origin` đúng tên miền, như admin.
   - BFF tự làm mới access token. Backend có sẵn cửa sổ ân hạn cho hai lần làm mới song song (AC-AUTH-12).
   - Mỗi trình duyệt có một `installation_id` ngẫu nhiên trong cookie HttpOnly dài hạn `__Host-hm_iid`. Đó là "thiết bị" của chương 10: phiên, giới hạn tần suất, danh sách thiết bị.
   - BFF gửi `X-Platform: web` và `X-App-Version` là phiên bản build.
   - Phiên hết hạn hay bị thu hồi thì BFF xóa cookie và trang về màn đăng nhập.
   - Lỗi mạng khi làm mới phiên không đăng xuất và không xóa dữ liệu trên máy. Đây là bài học từ review app Flutter.
3. **PWA tối thiểu, đủ để cài và dùng như app.**
   - Web App Manifest:
     - tên "Hang MU", `display: standalone`, `start_url: /`, `scope: /`;
     - màu chủ đề;
     - icon 192, 512 và maskable, thiết kế hư cấu, không logo CLB.
   - Service worker viết tay `fan-web/public/sw.js`, không thêm thư viện:
     - precache khung app và trang ngoại tuyến;
     - `/_next/static/*` ưu tiên cache;
     - điều hướng ưu tiên mạng, mất mạng thì hiện trang ngoại tuyến;
     - không bao giờ cache `/bff/*`: dữ liệu người dùng không nằm trong cache của service worker.
   - Có bản mới thì hiện "Đã có bản mới" kèm nút "Tải lại".
   - Cài app:
     - Android và Chrome dùng `beforeinstallprompt`, có nút "Cài Hang MU" ở menu tài khoản;
     - iOS Safari có trang hướng dẫn "Chia sẻ → Thêm vào MH chính".
     - Không bật hộp mời cài tự động.
   - Web Push (VAPID) làm ở slice 14. iOS chỉ nhận push khi đã cài ra màn hình chính, từ iOS 16.4.
4. **Responsive theo ba khoảng.**
   - Điện thoại, dưới 768 px: thanh 5 tab ở đáy như khung P-E. Màn rộng hết chiều ngang. Vùng chạm tối thiểu 44 px. Tôn trọng `safe-area-inset` khi chạy standalone.
   - Máy tính bảng và laptop nhỏ, 768–1199 px: thanh điều hướng dọc bên trái thu gọn.
   - Máy tính, từ 1200 px: điều hướng trái, cột nội dung chính tối đa 680 px, cột phụ bên phải cho khối Home và Match Center.
   - Mã màn của P-E giữ nguyên. Mỗi màn có bố cục theo khoảng.
   - Bàn phím dùng được và có focus rõ trên máy tính.
5. **Dữ liệu trên máy.**
   - Bản nháp (HM-COMM-109) lưu ở IndexedDB theo user id, gồm chữ, người được nhắc tên, khóa gửi và nội dung đã gửi.
   - Đăng xuất, phiên bị thu hồi hay đổi tài khoản thì xóa bản nháp (DEC-065 mục 15).
   - Không lưu token hay dữ liệu cá nhân ở localStorage.
6. **Trình duyệt hỗ trợ.**
   - Hai phiên bản lớn gần nhất của Chrome, Edge, Firefox, Safari.
   - Safari iOS từ 16.4; Chrome Android.
   - Test E2E chạy Chromium khổ máy tính và khổ điện thoại, cộng WebKit khổ điện thoại.
7. **Lưu trữ app Flutter.**
   - Tag `archive/flutter-mobile` đánh dấu commit cuối còn `mobile/` và `packages/api_client_dart/`. Sau đó hai thư mục rời khỏi cây.
   - `just check` bỏ bước mobile. `hangmu-dev gen` bỏ client Dart, nên bỏ luôn Java và openapi-generator.
   - Muốn lấy lại app: `git checkout archive/flutter-mobile -- mobile packages/api_client_dart`.
8. **Backend.**
   - `X-Platform` thêm giá trị `web`.
   - Chính sách phiên bản (HM-API-207, DEC-062) áp cho bản web qua `app.min_supported_version.web` và `app.latest_version.web`. Bản cài ra màn hình chính có thể chạy bản cũ do service worker giữ: gặp 426 thì trang tải lại bản mới.
   - Phần còn lại theo bảng ánh xạ của CR-295.

## Phương án bị loại

- **Một dự án Next.js chung cho admin và fan, deploy hai lần.** Code admin nằm trong bản build công khai. Chung một CSP, phạm vi service worker và mô hình phiên nên dễ lẫn.
- **SPA không có server (Vite) gọi API thẳng.** Token phải nằm trong JavaScript (XSS lấy được) và không có BFF cùng tên miền.
- **Workbox hay Serwist cho service worker.** Phạm vi cần nhỏ: precache, ưu tiên mạng, trang ngoại tuyến, báo bản mới. Viết tay ít phụ thuộc hơn và kiểm soát được việc không cache dữ liệu người dùng.
- **Giữ app Flutter song song.** Trái với chỉ đạo của PO. Còn tốn thời gian gate (Flutter, sqlite3) và phải sinh client Dart theo mọi thay đổi contract.

## Hệ quả

- Màn của slice 01, 02, 04 làm lại trên `fan-web`. Backend và contract của các slice đó giữ nguyên, trừ thay đổi ở mục 8.
- Bài học từ review app Flutter áp vào web:
  - nháp giữ người được nhắc tên;
  - lỗi mạng khi làm mới phiên không xóa nháp;
  - không tự thử lại lỗi 4xx;
  - làm mới số bài và khối Home sau khi ghi;
  - tải hết người đã thích theo trang.
- Không còn khóa ký app, tài khoản store hay quy trình duyệt của store.

## Điều kiện xem xét lại

- PO muốn có app trên store. Khi đó cân nhắc bọc PWA (TWA cho Android) trước khi quay lại Flutter.
- Web Push trên iOS không đủ cho thông báo trận đấu.
