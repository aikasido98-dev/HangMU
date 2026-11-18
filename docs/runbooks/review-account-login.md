# Tài khoản review store vừa đăng nhập

- Cảnh báo / ngưỡng: mỗi lần `hangmu.auth.review_account_logins` tăng (log `store review account signed in`, trường `alert = review_account_login`). Không có ngưỡng, lần nào cũng báo (02 DEC-046, 10 AC-AUTH-15).
- Ảnh hưởng tới người dùng: không. Người đăng nhập là người duyệt của Apple hoặc Google, hoặc là ai đó đã biết mã tĩnh.
- Chẩn đoán: hỏi Release Manager có bản nào đang chờ duyệt không; xem audit `auth.review_account_login` và `auth.review_code_rotated` ở ADM-08. IP và thiết bị nằm trong kho pháp lý, chỉ Compliance Officer xem.
- Giảm thiểu: nếu không có bản nào đang chờ duyệt thì coi như mã đã lộ. SA xoay mã (19 R5, `POST /admin/review-account/rotate-code`) và thu hồi các phiên của tài khoản review (lý do `admin`).
- Leo thang: Tech Lead; thêm Security Lead nếu mã đã lộ.
- Sau sự cố: ghi vào sổ sự cố; xoay mã trước lần nộp bản tiếp theo.
