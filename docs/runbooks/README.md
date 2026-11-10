# Runbook

Mỗi cảnh báo trỏ tới đúng một runbook trong thư mục này (spec 03 §3.11).

Bắt buộc trước closed beta: sự cố DB; mất Redis; provider dữ liệu bóng đá lỗi; LLM lỗi hoặc vượt trần chi phí; SMS lỗi; S0/CSAM; yêu cầu khẩn của cơ quan có thẩm quyền (6 giờ/3 giờ); vi phạm dữ liệu cá nhân (72 giờ); restore từ backup.

## Mẫu

```markdown
# <Tên cảnh báo>

- Cảnh báo / ngưỡng (key registry):
- Ảnh hưởng tới người dùng:
- Chẩn đoán: dashboard, truy vấn, log (đã che PII)
- Giảm thiểu: flag hoặc kill switch cần tắt, lệnh, ai được làm
- Leo thang: Tech Lead / Safety Lead / Compliance Officer
- Sau sự cố: audit cần kiểm, báo cáo
```
