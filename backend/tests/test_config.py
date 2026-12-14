"""Security checks on settings."""
import pytest

from app.config import Settings


@pytest.mark.parametrize("key", [
    "change-this-to-a-strong-secret-key-in-production",
    "change-this-to-a-strong-secret-in-production",
    "change-this-placeholder-but-long-enough-to-pass-the-length-check",
    "short",
])
def test_production_rejects_placeholder_keys(key):
    s = Settings(ENVIRONMENT="production", SECRET_KEY=key)
    with pytest.raises(ValueError):
        s.validate_security()


def test_production_accepts_a_random_key():
    Settings(ENVIRONMENT="production", SECRET_KEY="9f2c" * 16).validate_security()
