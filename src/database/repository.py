from sqlalchemy import select, delete
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from src.database.models import User, History, Watchlist


class DBRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_or_create_user(self, telegram_id: int, username: str | None = None) -> User:
        """Получает пользователя из базы или создает нового, если его нет."""
        result = await self.session.execute(
            select(User).where(User.id == telegram_id)
        )
        user = result.scalar_one_or_none()

        if user:
            if user.username != username:
                user.username = username
            return user

        stmt = insert(User).values(
            id=telegram_id,
            username=username
        ).on_conflict_do_update(
            index_elements=['id'],
            set_=dict(username=username)
        ).returning(User)

        result = await self.session.execute(stmt)
        user = result.scalar_one()
        return user

    async def add_to_history(self, telegram_id: int, movie_id: int):
        """Добавляет фильм в историю просмотров пользователя."""
        # Гарантируем, что юзер существует
        await self.get_or_create_user(telegram_id)

        # Добавляем запись в историю
        history_entry = History(user_id=telegram_id, movie_id=movie_id)
        self.session.add(history_entry)

    async def get_user_history(self, telegram_id: int) -> list[int]:
        """Возвращает список ID всех фильмов, которые пользователь уже видел."""
        result = await self.session.execute(
            select(History.movie_id).where(History.user_id == telegram_id)
        )
        return list(result.scalars().all())

    async def add_to_watchlist(self, telegram_id: int, movie_id: int, movie_title: str, movie_genre: str):
        """Добавляет фильм в список планов пользователя."""
        await self.get_or_create_user(telegram_id)

        stmt = insert(Watchlist).values(
            user_id=telegram_id,
            movie_id=movie_id,
            movie_title=movie_title,
            movie_genre=movie_genre
        ).on_conflict_do_nothing(index_elements=['user_id', 'movie_id'])

        await self.session.execute(stmt)

    async def get_user_watchlist(self, telegram_id: int) -> list[Watchlist]:
        """Возвращает список всех фильмов в планах пользователя."""
        result = await self.session.execute(
            select(Watchlist).where(Watchlist.user_id == telegram_id).order_by(Watchlist.added_at.desc())
        )
        return list(result.scalars().all())

    async def remove_from_watchlist(self, telegram_id: int, movie_id: int):
        """Удаляет фильм из списка планов."""
        await self.session.execute(
            delete(Watchlist).where(Watchlist.user_id == telegram_id, Watchlist.movie_id == movie_id)
        )

    async def move_to_history(self, telegram_id: int, movie_id: int):
        """Переносит фильм из планов в просмотренные."""
        await self.remove_from_watchlist(telegram_id, movie_id)
        await self.add_to_history(telegram_id, movie_id)