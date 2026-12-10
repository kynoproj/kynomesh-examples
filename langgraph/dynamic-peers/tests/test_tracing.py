from unittest.mock import patch

import pytest
from a2a import plugins

from travel import tracing


@pytest.fixture(autouse=True)
def _reset_global_plugins():
    yield
    plugins.set_global(plugins.sequential())


def test_disabled_without_an_otlp_endpoint(monkeypatch):
    monkeypatch.delenv("OTEL_EXPORTER_OTLP_ENDPOINT", raising=False)

    with patch.object(tracing.plugins, "set_global") as set_global:
        assert tracing.setup_tracing() is False

    set_global.assert_not_called()


def test_enabled_installs_the_otel_plugin_globally(monkeypatch):
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4318")

    with (
        patch.object(tracing.trace, "set_tracer_provider") as set_provider,
        patch.object(tracing.plugins, "set_global") as set_global,
    ):
        assert tracing.setup_tracing() is True

    set_provider.assert_called_once()
    set_global.assert_called_once()
