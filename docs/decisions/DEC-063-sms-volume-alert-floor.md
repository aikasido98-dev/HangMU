# DEC-063 — Ngưỡng tối thiểu cho cảnh báo lưu lượng SMS

| Trường | Nội dung |
| --- | --- |
| ID | DEC-063 |
| Trạng thái | Decided (18/11/2026, theo APR-003) |
| Câu hỏi | HM-AUTH-006: lưu lượng SMS vượt `auth.otp.sms_volume_alert_multiplier = 3` lần trung bình 7 ngày cùng giờ thì cảnh báo on-call và tự bật challenge bổ sung. Khi lưu lượng nền gần 0 (đầu beta, ban đêm), vài SMS đã vượt 3 lần. Có cần sàn tối thiểu không, và đặt ở đâu? |
| Bối cảnh | (1) Closed beta tối đa `beta.max_active_users = 500` người; nhiều giờ trong ngày có 0–5 SMS. (2) Challenge bổ sung làm chậm cả người dùng thật, nên bật sai có hại. (3) AGENTS.md cấm hard-code ngưỡng; registry chưa có khóa nào cho sàn. |
| Phương án | **A.** Thêm khóa `auth.otp.sms_volume_alert_min_per_hour` (mặc định 30, sửa ở ADM-08): chỉ coi là tăng vọt khi SMS trong giờ ≥ sàn **và** > hệ số × trung bình. **B.** Không có sàn. *Đổi*: cảnh báo và làm chậm liên tục ở giờ thấp điểm. **C.** Lấy trung bình tối thiểu là 1. *Đổi*: 4 SMS trong một giờ vẫn bị coi là tấn công |
| Khuyến nghị mặc định | A |
| BLOCKER / NON-BLOCKER | NON-BLOCKER |
| Chặn gì | HM-AUTH-006, TC-AUTH-010 |
| Owner | Tech Lead, on-call |
| Hạn | Slice 01 |
| Quyết định · Ngày · Người quyết định · APR | Phương án A, 18/11/2026, agent theo APR-003. Giá trị 30 SMS/giờ là khoảng 6 lần lưu lượng giờ cao điểm ước tính của beta 500 người; vận hành chỉnh theo số liệu thật qua ADM-08. Trung bình tính trên 7 ngày trước, ngày không có SMS tính là 0. |
