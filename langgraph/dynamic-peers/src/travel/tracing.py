"""Opt-in OpenTelemetry tracing for the server and the peer clients.

Kynomesh's broker sidecar starts the parent span. The a2a-sdk OpenTelemetryPlugin
continues it from the incoming `traceparent`, and carries it on outgoing peer calls.
Tracing turns on only when OTEL_EXPORTER_OTLP_ENDPOINT is set (the manifest sets it
on the agent container), so a worker run locally stays quiet.

Call setup_tracing() once at startup, before server.start() and the first
client.peer_client() call.
"""

from __future__ import annotations

import logging
import os

from a2a import plugins
from a2a.plugins.otel import OpenTelemetryPlugin
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

ENDPOINT_ENV = "OTEL_EXPORTER_OTLP_ENDPOINT"

_logger = logging.getLogger(__name__)


def setup_tracing() -> bool:
    """Install the tracer provider and the global a2a plugin. Return whether tracing is on."""
    if not os.getenv(ENDPOINT_ENV):
        _logger.info("tracing disabled: %s is not set", ENDPOINT_ENV)
        return False

    # The exporter reads the OTEL_* env vars set on the container.
    provider = TracerProvider()
    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
    trace.set_tracer_provider(provider)

    plugins.set_global(plugins.sequential(OpenTelemetryPlugin()))
    _logger.info("tracing enabled")
    return True
