# Khóa bảo mật của nhân sự bị khóa đăng nhập lần thứ tư trong ngày

- Cảnh báo / ngưỡng: `hangmu.admin.login_lock_bursts` tăng (log `a staff security key was locked again today`, trường `alert = staff_login_lock_burst`, `locks_today`, `target`). Ngưỡng: quá 3 lần khóa trong một ngày giờ Việt Nam với cùng một khóa (19 S7, DEC-067 mục 17). Mỗi lần khóa kéo dài `adm.login.lock_minutes` sau `adm.login.max_failures` lần sai trong 15 phút.
- Ảnh hưởng tới người dùng: không có với fan. Nhân sự giữ khóa đó không đăng nhập được portal trong lúc bị khóa.
- Chẩn đoán:
  - xem audit `staff.login_failed` ở ADM-09, lọc theo `target_id` (nhân sự giữ khóa) và lý do trong `changes`: `invalid_assertion`, `account_not_active`, `unknown_key`, `unknown_challenge`;
  - bảng `staff_login_locks` cho biết các lần khóa và địa chỉ (IP là dữ liệu cá nhân của nhân sự, chỉ người trực xem);
  - hỏi chính nhân sự đó có đang đăng nhập không.
  Lý do `account_not_active` với khóa của tài khoản break-glass hay của người đã nghỉ là dấu hiệu có người dùng khóa không phải của mình.
- Giảm thiểu:
  - nếu không phải chính nhân sự đó: coi như khóa đã bị lấy. SA vô hiệu hóa nhân sự (thu hồi phiên và khóa, S8) và làm `mfa-reset` qua approval;
  - nếu là chính họ (khóa hỏng, quên PIN): hướng dẫn dùng khóa thứ hai; nếu chỉ có một khóa thì SA làm `mfa-reset` qua approval.
- Leo thang: Tech Lead và Security Lead; Compliance Officer nếu khóa của tài khoản break-glass bị thử.
- Sau sự cố: ghi vào sổ sự cố; rà soát quyền của nhân sự đó ở lần rà soát kế tiếp (S11).
