from unittest.mock import patch

import pytest
from fastapi import HTTPException

from app.api.dependencies import get_admin_vk_id


@pytest.mark.asyncio
async def test_get_admin_vk_id_allowed(monkeypatch):
    """vk_id в whitelist — возвращает vk_id."""
    from app.core.config import settings
    monkeypatch.setattr(settings, "admin_vk_ids", [123, 456])
    result = get_admin_vk_id(123)
    assert result == 123


@pytest.mark.asyncio
async def test_get_admin_vk_id_forbidden(monkeypatch):
    """vk_id не в whitelist — 403."""
    from app.core.config import settings
    monkeypatch.setattr(settings, "admin_vk_ids", [123])
    with pytest.raises(HTTPException) as exc:
        get_admin_vk_id(999)
    assert exc.value.status_code == 403
