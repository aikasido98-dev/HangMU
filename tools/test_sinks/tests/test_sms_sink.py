"""SMS sink behaviour the auth tests rely on (spec 30 §30.3: keep OTPs, read them back, simulate
errors, a down aggregator and failed delivery reports)."""

import pytest
from fastapi.testclient import TestClient

from hangmu_test_sinks.app import create_app

PHONE = "+84900000001"  # fictional; messages only ever reach the sink


@pytest.fixture
def sink() -> TestClient:
    return TestClient(create_app())


def send(sink: TestClient, provider: str, text: str, to: str = PHONE) -> str:
    response = sink.post(
        f"/sms/{provider}/messages", json={"to": to, "text": text, "client_ref": "challenge-1"}
    )
    assert response.status_code == 201
    return str(response.json()["message_id"])


def test_messages_are_kept_and_the_latest_code_is_readable(sink: TestClient) -> None:
    send(sink, "primary", "Ma xac thuc HangMU cua ban la 111111. Het han sau 5 phut.")
    message_id = send(sink, "backup", "Ma xac thuc HangMU cua ban la 222222. Het han sau 5 phut.")
    otp = sink.get("/test/sms/otp", params={"to": PHONE}).json()
    assert otp == {"code": "222222", "message_id": message_id}
    listed = sink.get("/test/sms/messages", params={"to": PHONE}).json()
    assert [m["provider"] for m in listed] == ["backup", "primary"]  # newest first
    assert sink.get("/test/sms/otp", params={"to": "+84900000002"}).status_code == 404


def test_delivery_reports_follow_the_provider_mode(sink: TestClient) -> None:
    delivered = send(sink, "primary", "Ma xac thuc 123456")
    assert sink.put("/test/sms/providers/primary", json={"mode": "dlr_failed"}).status_code == 204
    failed = send(sink, "primary", "Ma xac thuc 654321")
    status = {
        m: sink.get(f"/sms/primary/messages/{m}").json()["status"] for m in (delivered, failed)
    }
    assert status == {delivered: "delivered", failed: "failed"}
    assert sink.get(f"/sms/backup/messages/{delivered}").status_code == 404


def test_error_and_down_modes_refuse_messages(sink: TestClient) -> None:
    body = {"to": PHONE, "text": "Ma xac thuc 123456", "client_ref": "c"}
    sink.put("/test/sms/providers/primary", json={"mode": "error"})
    sink.put("/test/sms/providers/backup", json={"mode": "down"})
    assert sink.post("/sms/primary/messages", json=body).status_code == 500
    assert sink.post("/sms/backup/messages", json=body).status_code == 503
    assert sink.get("/test/sms/messages").json() == []
    assert sink.delete("/test/sms").status_code == 204  # modes are reset too
    assert sink.post("/sms/primary/messages", json=body).status_code == 201


def test_one_segment_messages_only(sink: TestClient) -> None:
    body = {"to": PHONE, "text": "x" * 161, "client_ref": "c"}
    assert sink.post("/sms/primary/messages", json=body).status_code == 422
    assert sink.post("/sms/other/messages", json={**body, "text": "x"}).status_code == 422
