from unittest.mock import AsyncMock

import pytest

from app.core.exceptions.exceptions import GigaChatError
from app.services.ai import AiService


@pytest.mark.asyncio
async def test_enhance_movie_description_success():
    """GigaChat вернул описание — возвращаем строку."""
    mock_client = AsyncMock()
    mock_client.generate.return_value = "Саркастичное описание"
    service = AiService(client=mock_client)

    result = await service.enhance_movie_description("Оригинальное описание")

    assert result == "Саркастичное описание"
    mock_client.generate.assert_called_once()
    # проверяем, что промпты содержат оригинал
    args, _ = mock_client.generate.call_args
    assert "Оригинальное описание" in args[1]


@pytest.mark.asyncio
async def test_enhance_movie_description_gigachat_error():
    """GigaChat упал — пробрасываем GigaChatError."""
    mock_client = AsyncMock()
    mock_client.generate.side_effect = GigaChatError("Rate limit")
    service = AiService(client=mock_client)

    with pytest.raises(GigaChatError):
        await service.enhance_movie_description("Оригинальное описание")