"""Audit 2026-12-02: production mode did not forbid the mock provider when a config allowed it."""

import pytest

from metis.config import ModelSlot, ProviderKind, RuntimeConfig
from metis.models.provider import create_provider

SLOT = ModelSlot(name="base", provider=ProviderKind.MOCK, model="mock")


def _clear(monkeypatch):
    for name in ("METIS_PRODUCTION", "SUPERBRAIN_PRODUCTION", "COGNITIVE_PRODUCTION", "AIFACTORY_PROD",
                 "AIFACTORY_PRODUCTION", "AIFACTORY_ENV"):
        monkeypatch.delenv(name, raising=False)


def test_a_test_config_still_gets_the_mock(monkeypatch):
    _clear(monkeypatch)
    assert create_provider(SLOT, RuntimeConfig(allow_test_provider=True)) is not None


@pytest.mark.parametrize("env", [{"METIS_PRODUCTION": "1"}, {"AIFACTORY_PROD": "true"}, {"AIFACTORY_ENV": "production"}])
def test_production_refuses_the_mock_whatever_the_config_allows(monkeypatch, env):
    _clear(monkeypatch)
    config = RuntimeConfig(allow_test_provider=True)
    for name, value in env.items():
        monkeypatch.setenv(name, value)
    with pytest.raises(RuntimeError, match="production"):
        create_provider(SLOT, config)


def test_a_config_marked_production_refuses_it_too(monkeypatch):
    _clear(monkeypatch)
    with pytest.raises(RuntimeError, match="production"):
        create_provider(SLOT, RuntimeConfig(allow_test_provider=True, production=True))
