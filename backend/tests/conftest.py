"""Shared test setup (spec 03 §3.11 metrics).

An in-memory meter provider is installed before any app is built: ``configure_telemetry`` keeps an
SDK provider that already exists, so tests read the metrics through the ``metric_points`` fixture.
"""

from collections.abc import Callable
from typing import Any

import pytest
from opentelemetry import metrics
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import InMemoryMetricReader

READER = InMemoryMetricReader()
metrics.set_meter_provider(MeterProvider(metric_readers=[READER]))


def _metric_points(name: str) -> list[Any]:
    data = READER.get_metrics_data()
    if data is None:
        return []
    return [
        point
        for resource in data.resource_metrics
        for scope in resource.scope_metrics
        for metric in scope.metrics
        if metric.name == name
        for point in metric.data.data_points
    ]


@pytest.fixture
def metric_points() -> Callable[[str], list[Any]]:
    """Current data points of a metric, cumulative over the test session."""
    return _metric_points
