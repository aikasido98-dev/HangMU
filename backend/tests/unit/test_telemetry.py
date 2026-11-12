"""Traces, metrics, log correlation and Sentry scrubbing (spec 03 §3.11, ADR-010)."""

import io
import json
import logging
from typing import Any

from fastapi import FastAPI
from fastapi.testclient import TestClient
from opentelemetry import trace
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import HistogramDataPoint, InMemoryMetricReader
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import SpanKind, StatusCode

from app.core.logging import JsonFormatter
from app.core.settings import Settings
from app.core.telemetry import (
    NATIVE_TELEMETRY_OFF,
    TelemetryMiddleware,
    hash_user_id,
    scrub_event,
)
from app.main import create_app

PHONE = "0912345678"
TRACEPARENT = "00-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331-01"


def instrumented() -> tuple[TestClient, InMemorySpanExporter, InMemoryMetricReader, io.StringIO]:
    spans, reader, logs = InMemorySpanExporter(), InMemoryMetricReader(), io.StringIO()
    tracer_provider = TracerProvider()
    tracer_provider.add_span_processor(SimpleSpanProcessor(spans))
    app = FastAPI(telemetry=NATIVE_TELEMETRY_OFF)  # as create_app does
    handler = logging.StreamHandler(logs)
    handler.setFormatter(JsonFormatter())
    log = logging.getLogger("test.telemetry")
    log.addHandler(handler)
    log.setLevel(logging.INFO)

    @app.get("/api/v1/things/{thing_id}")
    async def thing(thing_id: str) -> dict[str, int]:
        log.info("thing read")
        return {"length": len(thing_id)}

    @app.get("/api/v1/boom")
    async def boom() -> None:
        raise RuntimeError("boom")

    app.add_middleware(
        TelemetryMiddleware,
        tracer_provider=tracer_provider,
        meter_provider=MeterProvider(metric_readers=[reader]),
    )
    return TestClient(app, raise_server_exceptions=False), spans, reader, logs


def test_http_span_names_the_route_and_records_no_user_input() -> None:
    client, spans, reader, logs = instrumented()
    response = client.get(f"/api/v1/things/{PHONE}?q=secret", headers={"traceparent": TRACEPARENT})
    assert response.status_code == 200
    (span,) = spans.get_finished_spans()
    assert (span.name, span.kind) == ("GET /api/v1/things/{thing_id}", SpanKind.SERVER)
    assert dict(span.attributes or {}) == {
        "http.request.method": "GET",
        "http.route": "/api/v1/things/{thing_id}",
        "http.response.status_code": 200,
    }
    assert format(span.context.trace_id, "032x") == TRACEPARENT.split("-")[1]  # client's trace
    record = json.loads(logs.getvalue().splitlines()[-1])
    assert record["trace_id"] == TRACEPARENT.split("-")[1]
    assert record["span_id"] == format(span.context.span_id, "016x")
    data = reader.get_metrics_data()
    assert data is not None
    (metric,) = data.resource_metrics[0].scope_metrics[0].metrics
    (point,) = metric.data.data_points
    assert metric.name == "http.server.request.duration"
    assert isinstance(point, HistogramDataPoint)
    assert point.count == 1
    assert dict(point.attributes or {})["http.route"] == "/api/v1/things/{thing_id}"
    assert PHONE not in str(span.to_json()) and "secret" not in str(span.to_json())


def test_server_errors_mark_the_span() -> None:
    client, spans, _, _ = instrumented()
    assert client.get("/api/v1/boom").status_code == 500
    (span,) = spans.get_finished_spans()
    assert span.status.status_code == StatusCode.ERROR
    attributes = span.attributes or {}
    assert (attributes["http.response.status_code"], attributes["error.type"]) == (
        500,
        "RuntimeError",
    )
    assert not span.events  # no exception event: messages may quote user input
    assert client.get("/nowhere").status_code == 404
    assert spans.get_finished_spans()[-1].name == "GET unmatched"


def test_api_spans_carry_the_request_id() -> None:
    app = create_app(Settings(app_env="ci"))
    provider = trace.get_tracer_provider()
    assert isinstance(provider, TracerProvider)  # installed by create_app
    spans = InMemorySpanExporter()
    provider.add_span_processor(SimpleSpanProcessor(spans))
    response = TestClient(app).get("/api/v1/config")
    (span,) = spans.get_finished_spans()  # FastAPI's own telemetry, which records URLs, is off
    assert span.name == "GET /api/v1/config"
    assert (span.attributes or {})["hangmu.request_id"] == response.headers["X-Request-Id"]
    assert "url.path" not in (span.attributes or {})


def test_sentry_events_lose_request_data_and_pii() -> None:
    event: dict[str, Any] = {
        "request": {
            "method": "POST",
            "url": f"https://api.example/api/v1/auth/otp/start?phone={PHONE}",
            "headers": {"Authorization": "Bearer abcdefghijklmnop"},
            "cookies": "session=abc",
            "data": {"phone": PHONE},
            "query_string": f"phone={PHONE}",
        },
        "exception": {"values": [{"type": "ValueError", "value": f"bad phone {PHONE}"}]},
        "breadcrumbs": {"values": [{"message": "OTP sent to +84987654321"}]},
        "extra": {"otp": "123456"},
    }
    scrubbed = scrub_event(event, None)
    assert scrubbed["request"] == {
        "method": "POST",
        "url": "https://api.example/api/v1/auth/otp/start",
    }
    assert scrubbed["exception"]["values"][0]["value"] == "bad phone [PHONE]"
    assert scrubbed["breadcrumbs"]["values"][0]["message"] == "OTP sent to [PHONE]"
    assert scrubbed["extra"] == {"otp": "[REDACTED]"}
    text = json.dumps(scrubbed)
    assert PHONE not in text and "987654321" not in text and "abcdefghijklmnop" not in text


def test_user_ids_reach_sentry_only_hashed() -> None:
    user_id = "0193a5f0-7c1e-7d2a-9b8f-2f6c1e9a4b10"
    hashed = hash_user_id(user_id)
    assert hashed == hash_user_id(user_id) and len(hashed) == 64
    assert user_id not in hashed
