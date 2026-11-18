# Lưu lượng SMS tăng vọt (nghi bơm SMS)

- Cảnh báo / ngưỡng: `hangmu.auth.sms_surge = 1` (log `SMS volume surge`, trường `alert = sms_volume_surge`). Điều kiện: số SMS trong giờ ≥ `auth.otp.sms_volume_alert_min_per_hour` và > `auth.otp.sms_volume_alert_multiplier` × trung bình cùng giờ 7 ngày trước (10 HM-AUTH-006, DEC-063).
- Ảnh hưởng tới người dùng: trong lúc tăng vọt, mỗi thiết bị gửi OTP liên tiếp phải đợi lâu dần; người đăng nhập bình thường gần như không thấy.
- Chẩn đoán: bảng `sms_hourly_volume` theo giờ; `otp_challenges` 24 giờ gần nhất gom theo `installation_id`, `ip_hash` và đầu số (không có số thô trong log); chi phí ở cổng aggregator.
- Giảm thiểu: chặn installation hoặc dải IP nghi vấn ở WAF; hạ tạm `ratelimit.auth.per_ip_device_per_hour` hoặc `auth.otp.max_sends_per_day` qua ADM-08 (duyệt hai người); báo aggregator khóa đầu số lạ.
- Leo thang: Tech Lead; Security Lead nếu tấn công kéo dài quá một giờ hoặc chi phí vượt ngân sách SMS tháng.
- Sau sự cố: ghi sổ sự cố với chi phí phát sinh; xem lại ngưỡng sàn và hệ số.
