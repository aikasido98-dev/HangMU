"""Traces, metrics and error reports (spec 03 §3.11, ADR-010).

OpenTelemetry SDK → OTLP/HTTP → Collector (scrubs PII) → Prometheus, Loki, Tempo, Grafana, all
self-hosted in Viet Nam. Spans always exist, so logs carry ``trace_id``; nothing leaves the process
without ``OTEL_EXPORTER_OTLP_ENDPOINT``. HTTP spans and metrics name the route template only: no
URL, query string, header or body, so user input never reaches traces.

Sentry (SaaS outside Viet Nam, ASM-036; 20_PRIV keeps it off real data until the DPIA) starts only
with ``SENTRY_DSN``: events are scrubbed like logs, without request body, query string or local
variables, and the user ID is sent hashed.
"""

from __future__ import annotations

import hashlib
import time
from typing import Any

import sentry_sdk
from fastapi.telemetry import TelemetryConfig
from opentelemetry import metrics, propagate, trace
from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.metrics import CallbackOptions, Observation
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import MetricReader, PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.trace import SpanKind, Status, StatusCode
from starlette.datastructures import Headers
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from .db import Database
from .logging import scrub_value
from .request_context import request_id_var
from .settings import Settings

_configured = False

# FastAPI's own spans record url.path and url.query; TelemetryMiddleware records routes only.
NATIVE_TELEMETRY_OFF: TelemetryConfig = {
    "tracing": False,
    "metrics": False,
    "logs": False,
    "operation_spans": False,
}


def configure_telemetry(settings: Settings, component: str) -> None:
    """Install the tracer and meter providers and Sentry, once per process.

    ``component`` is ``api``, ``worker`` or ``scheduler``; it names the service unless
    ``OTEL_SERVICE_NAME`` is set. SDK providers installed earlier (tests, auto-instrumentation)
    are kept.
    """
    global _configured  # noqa: PLW0603 - OpenTelemetry providers are process-wide
    if _configured:
        return
    _configured = True
    resource = Resource.create(
        {
            "service.name": settings.otel_service_name or f"hangmu-{component}",
            "deployment.environment.name": settings.app_env,
        }
    )
    tracer_provider = TracerProvider(resource=resource)
    readers: list[MetricReader] = []
    if endpoint := settings.otel_exporter_otlp_endpoint:
        base = endpoint.rstrip("/")
        exporter = OTLPSpanExporter(endpoint=f"{base}/v1/traces")
        tracer_provider.add_span_processor(BatchSpanProcessor(exporter))
        metric_exporter = OTLPMetricExporter(endpoint=f"{base}/v1/metrics")
        readers.append(PeriodicExportingMetricReader(metric_exporter))
    if not isinstance(trace.get_tracer_provider(), TracerProvider):
        trace.set_tracer_provider(tracer_provider)
    if not isinstance(metrics.get_meter_provider(), MeterProvider):
        metrics.set_meter_provider(MeterProvider(resource=resource, metric_readers=readers))
    if settings.sentry_dsn is not None:
        sentry_sdk.init(
            dsn=settings.sentry_dsn.get_secret_value(),
            environment=settings.app_env,
            send_default_pii=False,
            include_local_variables=False,
            max_request_body_size="never",
            traces_sample_rate=None,  # tracing goes through OpenTelemetry
            before_send=scrub_event,
        )


def observe_database(db: Database) -> None:
    """Export the pool usage of the process's database (spec 03 §3.11 "DB pool ≥ 95%")."""

    def usage(_options: CallbackOptions) -> list[Observation]:
        return [Observation(db.pool_usage())]

    metrics.get_meter("hangmu.db").create_observable_gauge(
        "hangmu.db.pool.usage", callbacks=[usage], unit="1", description="Pool connections in use"
    )


def hash_user_id(user_id: object) -> str:
    """The only form of a user ID sent to Sentry (spec 03 §3.11)."""
    return hashlib.sha256(str(user_id).encode()).hexdigest()


def scrub_event(event: Any, _hint: Any) -> Any:
    """Sentry ``before_send``: drop request data that may hold user input, scrub everything else."""
    request = event.get("request")
    if isinstance(request, dict):
        url = str(request.get("url") or "").split("?", 1)[0]
        event["request"] = {"method": request.get("method"), "url": url}
    return scrub_value("event", event)


class TelemetryMiddleware:
    """One server span and one duration sample per HTTP request, named by the route template.

    The providers default to the process-wide ones; tests pass in-memory providers.
    """

    def __init__(
        self,
        app: ASGIApp,
        *,
        tracer_provider: trace.TracerProvider | None = None,
        meter_provider: metrics.MeterProvider | None = None,
    ) -> None:
        self.app = app
        self._tracer = trace.get_tracer("hangmu.http", tracer_provider=tracer_provider)
        meter = metrics.get_meter("hangmu.http", meter_provider=meter_provider)
        self._duration = meter.create_histogram(
            "http.server.request.duration", unit="s", description="HTTP request latency"
        )

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        method = scope["method"]
        parent = propagate.extract(Headers(scope=scope))  # W3C traceparent from clients
        status = 500
        started = time.perf_counter()

        async def send_with_status(message: Message) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
            await send(message)

        error_type: str | None = None
        # Exception messages may quote user input: record the type only.
        with self._tracer.start_as_current_span(
            method, parent, SpanKind.SERVER, record_exception=False, set_status_on_exception=False
        ) as span:
            try:
                await self.app(scope, receive, send_with_status)
            except Exception as exc:
                error_type = type(exc).__qualname__
                raise
            finally:
                route = getattr(scope.get("route"), "path", None) or "unmatched"
                attributes = {
                    "http.request.method": method,
                    "http.route": route,
                    "http.response.status_code": status,
                }
                span.update_name(f"{method} {route}")
                span.set_attributes(attributes)
                if request_id := request_id_var.get():
                    span.set_attribute("hangmu.request_id", request_id)
                if error_type is not None:
                    span.set_attribute("error.type", error_type)
                if status >= 500 or error_type is not None:
                    span.set_status(Status(StatusCode.ERROR))
                self._duration.record(time.perf_counter() - started, attributes)
