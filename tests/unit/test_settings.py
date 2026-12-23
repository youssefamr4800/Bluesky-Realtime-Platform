import pytest
from pydantic import ValidationError

from bluesky_realtime_platform.config.settings import Settings


def test_settings_load_environment_variables(monkeypatch):
    monkeypatch.setenv("APP_ENV", "testing")
    monkeypatch.setenv("AWS_REGION", "us-east-1")
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")

    config = Settings(_env_file=None)

    assert config.app_env == "testing"
    assert config.aws_region == "us-east-1"
    assert config.log_level == "DEBUG"


def test_settings_reject_invalid_app_environment():
    with pytest.raises(ValidationError):
        Settings(app_env="invalid", _env_file=None)
