from fastapi import APIRouter, HTTPException, status

from app.api.dependencies import CurrentUserVkIdDep, ServiceUserDep
from app.schemas.movie_schemas import (
    MovieWithUserRatingResponse,
    RatingSchema,
    TrackingSchema,
)
from app.schemas.user_schemas import UserCreate, UserResponse, UserUpdate

users_rout = APIRouter(prefix="/users", tags=["users"])


@users_rout.post(
    "/",
    summary="Создать пользователя",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_user(
    user_data: UserCreate,
    service: ServiceUserDep,
):
    """Создание пользователя"""
    return await service.create_user(user_data)


@users_rout.get(
    "/me",
    summary="Получить текущего пользователя по VK ID",
    response_model=UserResponse,
)
async def get_me(
    service: ServiceUserDep,
    vk_id: CurrentUserVkIdDep,
):
    """Получение текущего пользователя"""
    return await service.get_or_create_user(vk_id)


@users_rout.get(
    "/me/movies",
    summary="Получить фильмы пользователя по VK ID",
    response_model=list[MovieWithUserRatingResponse],
)
async def get_my_movies(
    vk_id: CurrentUserVkIdDep,
    service: ServiceUserDep,
):
    """Получить фильмы/сериалы по VK ID"""
    return await service.get_user_movies_with_rating(vk_id)


@users_rout.post(
    "/me/movies/{movie_id}",
    summary="Добавить фильм в коллекцию",
    status_code=status.HTTP_201_CREATED,
)
async def add_movie_to_collection(
    service: ServiceUserDep,
    vk_id: CurrentUserVkIdDep,
    movie_id: int,
):
    """Добавление фильма/сериала в коллекцию"""
    return await service.add_movie_to_collection(vk_id, movie_id)


@users_rout.delete(
    "/me/movies/{movie_id}", summary="Удалить фильм из коллекции", status_code=204
)
async def delete_movie_from_collection(
    vk_id: CurrentUserVkIdDep,
    movie_id: int,
    service: ServiceUserDep,
):
    """Удаление фильма/сериала в коллекцию"""
    await service.delete_movie_from_collection(vk_id, movie_id)


@users_rout.put("/me/movies/{movie_id}/rating", summary="Оценить фильм")
async def rate_movie(
    vk_id: CurrentUserVkIdDep,
    movie_id: int,
    rating_data: RatingSchema,
    service: ServiceUserDep,
):
    """Оценить фильм/сериал"""
    return await service.rate_movie(vk_id, movie_id, rating_data.rating)


@users_rout.put("/me/movies/{movie_id}/track", summary="Отслеживание сериала")
async def toggle_tracking(
    vk_id: CurrentUserVkIdDep,
    movie_id: int,
    track_data: TrackingSchema,
    service: ServiceUserDep,
):
    """Отслеживание сериала"""
    return await service.toggle_movie_tracking(vk_id, movie_id, track_data.is_tracking)


@users_rout.get("/{user_id}", summary="Получить по ID", response_model=UserResponse)
async def get_user(
    user_id: int,
    service: ServiceUserDep,
    vk_id: CurrentUserVkIdDep,
):
    """Получить пользователя по ID"""
    target = await service.get_user_by_id(user_id)
    if target.id_vk != vk_id:
        raise HTTPException(403, "Not authorized")
    return target


@users_rout.put(
    "/{user_id}", summary="Обновить пользователя", response_model=UserResponse
)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    service: ServiceUserDep,
    vk_id: CurrentUserVkIdDep,
):
    """Обновить пользователя по ID"""
    target = await service.get_user_by_id(user_id)
    if target.id_vk != vk_id:
        raise HTTPException(403, "Not authorized")
    return await service.update_user(user_id, user_data)


@users_rout.delete(
    "/{user_id}", summary="Удалить пользователя", status_code=status.HTTP_204_NO_CONTENT
)
async def delete_user(
    user_id: int,
    service: ServiceUserDep,
    vk_id: CurrentUserVkIdDep,
):
    """Удалить пользователя по ID"""
    target = await service.get_user_by_id(user_id)
    if target.id_vk != vk_id:
        raise HTTPException(403, "Not authorized")
    await service.delete_user(user_id)
