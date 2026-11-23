import time
from urllib.parse import urlencode
import base64
import hashlib
import hmac
import jwt as pyjwt

import pytest

from app.core.exceptions.exceptions import InvalidTokenError, SecurityError, TokenExpiredError
from app.infrastructure.security import (
    create_jwt,
    decode_jwt,
    get_current_user_impl,
    verify_vk_sign,
)


def _make_vk_params(vk_id: int, secret: str, ts: int | None = None) -> dict:
    """Создаёт валидные VK launch params с подписью."""
    if ts is None:
        ts = int(time.time())
    params = {
        "vk_user_id": str(vk_id),
        "vk_app_id": "54667446",
        "vk_ts": str(ts),
    }
    sorted_params = dict(sorted(params.items()))
    query_string = urlencode(sorted_params, doseq=True)
    hmac_hash = hmac.new(secret.encode(), query_string.encode(), hashlib.sha256).digest()
    sign = base64.urlsafe_b64encode(hmac_hash).decode().rstrip("=")
    params["sign"] = sign
    return params


def test_verify_vk_sign_valid():
    """Валидная подпись — возвращает vk_id."""
    secret = "test_secret"
    params = _make_vk_params(123456, secret)
    assert verify_vk_sign(params, secret) == 123456


def test_verify_vk_sign_invalid():
    """Невалидная подпись — SecurityError."""
    params = _make_vk_params(123456, "correct_secret")
    with pytest.raises(SecurityError, match="Invalid VK sign"):
        verify_vk_sign(params, "wrong_secret")


def test_verify_vk_sign_missing_sign():
    """Нет sign — SecurityError."""
    with pytest.raises(SecurityError, match="Missing sign"):
        verify_vk_sign({"vk_user_id": "123"}, "secret")


def test_verify_vk_sign_missing_ts():
    """Нет vk_ts — SecurityError."""
    secret = "test_secret"
    params = {
        "vk_user_id": "123456",
        "vk_app_id": "54667446",
    }
    sorted_params = dict(sorted(params.items()))
    query_string = urlencode(sorted_params, doseq=True)
    hmac_hash = hmac.new(secret.encode(), query_string.encode(), hashlib.sha256).digest()
    params["sign"] = base64.urlsafe_b64encode(hmac_hash).decode().rstrip("=")
    with pytest.raises(SecurityError, match="Missing vk_ts"):
        verify_vk_sign(params, secret)


def test_verify_vk_sign_expired():
    """Протухший vk_ts — SecurityError."""
    secret = "test_secret"
    old_ts = int(time.time()) - 7200  # 2 часа назад
    params = _make_vk_params(123456, secret, ts=old_ts)
    with pytest.raises(SecurityError, match="expired"):
        verify_vk_sign(params, secret)


def test_create_and_decode_jwt():
    """JWT создаётся и декодируется — vk_id совпадает."""
    token = create_jwt(123456)
    assert decode_jwt(token) == 123456


def test_decode_jwt_invalid():
    """Невалидный JWT — DecodeError."""
    with pytest.raises(pyjwt.exceptions.InvalidTokenError):
        decode_jwt("invalid.token.here")


def test_get_current_user_impl_expired(monkeypatch):
    """Протухший JWT — TokenExpiredError."""
    import jwt as pyjwt
    from datetime import datetime, UTC, timedelta
    from app.core.config import settings

    expired_token = pyjwt.encode(
        {"vk_id": 123, "exp": datetime.now(UTC) - timedelta(hours=1)},
        settings.secret_jwt_key,
        algorithm="HS256",
    )
    with pytest.raises(TokenExpiredError):
        get_current_user_impl(expired_token)
