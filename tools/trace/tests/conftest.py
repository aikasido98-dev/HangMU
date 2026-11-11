from pathlib import Path

import pytest

CH02 = """# 2. Quyết định
## 2.2. BLOCKER
### DEC-013. Phạm vi MVP
**DEC-001. Đăng nhập**
- chỉ OTP
## 2.4. Bảng
| DEC | Nội dung |
| --- | --- |
| DEC-032 | Chấm lại tự động [V1] |
## 2.6. XNBN
| ID | Việc | Gate |
| --- | --- | --- |
| X-01 | Pháp nhân | Beta |
"""
CH10 = """# 10. Tài khoản (AUTH)
## 10.2. Yêu cầu
| ID | Yêu cầu | Nguồn |
| --- | --- | --- |
| HM-AUTH-001 | Đăng ký bằng OTP (DEC-001) | v2.0 |
| HM-AUTH-002 | [V1] Liên kết Apple | — |
## 10.5. Màn hình
| ID | Màn — mục tiêu |
| --- | --- |
| AUTH-01 | Đăng ký |
## 10.11. AC và TC
| AC | Given / When / Then |
| --- | --- |
| AC-AUTH-01 | Given số hợp lệ, Then gửi OTP |
| TC | Kiểm tra | AC/HM |
| --- | --- | --- |
| TC-AUTH-001 | gửi OTP | AC-AUTH-01, HM-AUTH-001 |
| TC-AUTH-002 | không trỏ | — |
Nhắc HM-AUTH-404 nhưng không định nghĩa; X-09 cũng vậy.
"""
PF = """# P-F
## Ghi đè v3.1
| Mục | Bị thay thế | Quy định v3.0 | Chương |
| --- | --- | --- | --- |
| F.1 HM-API-201 | cũ | mới | 03 |
#### F.1 Định dạng
| ID | Quy tắc |
| --- | --- |
| HM-API-201 | snake_case |
| HM-API-202 | null |
| HM-AUTH-001 | bản cũ trong phụ lục |
"""


@pytest.fixture
def spec_root(tmp_path: Path) -> Path:
    chuong = tmp_path / "docs/spec/v3/chuong"
    phu_luc = tmp_path / "docs/spec/v3/phu_luc"
    chuong.mkdir(parents=True)
    phu_luc.mkdir(parents=True)
    (chuong / "02_Quyet_dinh_da_chot.md").write_text(CH02, encoding="utf-8")
    (chuong / "10_AUTH_Tai_khoan.md").write_text(CH10, encoding="utf-8")
    (phu_luc / "P-F_F_API.md").write_text(PF, encoding="utf-8")
    return tmp_path
