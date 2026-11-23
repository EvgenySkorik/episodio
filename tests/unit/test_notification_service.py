from unittest.mock import AsyncMock

import pytest

from app.services.notification import NotificationService


@pytest.mark.asyncio
async def test_send_notification_success(make_user):
    """Пользователь найден — VK-сообщение и hawk-событие отправлены."""
    mock_movie_repo = AsyncMock()
    mock_user_repo = AsyncMock()
    mock_vk_client = AsyncMock()
    mock_hawk = AsyncMock()

    user = make_user(id=1, id_vk=555)
    mock_user_repo.get_by_id.return_value = user

    service = NotificationService(
        movie_repository=mock_movie_repo,
        user_repository=mock_user_repo,
        vk_client=mock_vk_client,
        hawk=mock_hawk,
    )

    await service.send_notification(user_id=1, name="Игра престолов", new_episodes=3)

    mock_user_repo.get_by_id.assert_called_once_with(1)
    mock_vk_client.send_message.assert_called_once()
    args, _ = mock_vk_client.send_message.call_args
    assert args[0] == 555
    assert "Игра престолов" in args[1]
    assert "3" in args[1]
    mock_hawk.send_event.assert_called_once()


@pytest.mark.asyncio
async def test_send_notification_user_not_found():
    """Пользователь не найден — VK и hawk не вызываются."""
    mock_movie_repo = AsyncMock()
    mock_user_repo = AsyncMock()
    mock_vk_client = AsyncMock()
    mock_hawk = AsyncMock()

    mock_user_repo.get_by_id.return_value = None

    service = NotificationService(
        movie_repository=mock_movie_repo,
        user_repository=mock_user_repo,
        vk_client=mock_vk_client,
        hawk=mock_hawk,
    )

    await service.send_notification(user_id=999, name="Игра престолов", new_episodes=3)

    mock_user_repo.get_by_id.assert_called_once_with(999)
    mock_vk_client.send_message.assert_not_called()
    mock_hawk.send_event.assert_not_called()


@pytest.mark.asyncio
async def test_send_notification_vk_error(make_user):
    """VK API упал — исключение пробрасывается."""
    mock_movie_repo = AsyncMock()
    mock_user_repo = AsyncMock()
    mock_vk_client = AsyncMock()
    mock_hawk = AsyncMock()

    user = make_user(id=1, id_vk=555)
    mock_user_repo.get_by_id.return_value = user
    mock_vk_client.send_message.side_effect = Exception("VK API unavailable")

    service = NotificationService(
        movie_repository=mock_movie_repo,
        user_repository=mock_user_repo,
        vk_client=mock_vk_client,
        hawk=mock_hawk,
    )

    with pytest.raises(Exception, match="VK API unavailable"):
        await service.send_notification(user_id=1, name="Игра престолов", new_episodes=3)

    mock_vk_client.send_message.assert_called_once()
    mock_hawk.send_event.assert_not_called()