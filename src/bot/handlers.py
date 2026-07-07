from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
from sqlalchemy.ext.asyncio import AsyncSession
from src.database.repository import DBRepository
from src.config import settings
import asyncio

router = Router()


async def safe_send_message(message, *args, **kwargs):
    for attempt in range(settings.MAX_RETRIES):
        try:
            return await message.answer(*args, **kwargs)
        except Exception as e:
            if attempt == settings.MAX_RETRIES - 1:
                raise
            await asyncio.sleep(1)


@router.message(CommandStart())
async def cmd_start(message: Message):
    await safe_send_message(
        message,
        f"Привет, {message.from_user.full_name}! \n\n"
        "Опиши, какое кино хочешь посмотреть, и я подберу варианты, учитывая то, что ты уже видел."
    )


@router.message(Command("profile"))
async def cmd_profile(message: Message, db_session: AsyncSession):
    repo = DBRepository(db_session)

    watchlist = await repo.get_user_watchlist(message.from_user.id)
    history_ids = await repo.get_user_history(message.from_user.id)

    profile_text = f"👤 @{message.from_user.username or 'без username'}\n\n"

    if watchlist:
        profile_text += "В планах:\n"
        keyboard = InlineKeyboardBuilder()
        for item in watchlist:
            profile_text += f"• {item.movie_title}\n"
            keyboard.button(
                text=f"✅ {item.movie_title}",
                callback_data=f"move_to_history:{item.movie_id}"
            )
            keyboard.button(
                text=f"🗑",
                callback_data=f"remove_from_watchlist:{item.movie_id}"
            )
            keyboard.adjust(2)

        await message.answer(profile_text, reply_markup=keyboard.as_markup())
    else:
        profile_text += "В планах: пусто\n"
        await message.answer(profile_text)

    profile_text += f"\n🎬 Просмотрено: {len(history_ids)}"


@router.message(F.text)
async def handle_recommendation_request(message: Message, db_session: AsyncSession, recommender):
    if message.text.startswith('/'):
        return
    await message.bot.send_chat_action(chat_id=message.chat.id, action="typing")

    waiting_msg = await safe_send_message(message, "Ищу лучшие фильмы...")

    try:
        recommendation, movies = await recommender.get_recommendation(
            db_session=db_session,
            telegram_id=message.from_user.id,
            user_query=message.text
        )

        await waiting_msg.delete()

        keyboard = InlineKeyboardBuilder()
        for movie in movies:
            keyboard.button(
                text=f"➕ {movie['title'][:30]}",
                callback_data=f"add_to_watchlist:{movie['id']}:{movie['title']}:{movie['genre']}"
            )

        if len(recommendation) > settings.MAX_MESSAGE_LENGTH:
            recommendation = recommendation[:settings.MAX_MESSAGE_LENGTH] + "..."
        
        await safe_send_message(message, recommendation, reply_markup=keyboard.as_markup())

    except Exception as e:
        try:
            await waiting_msg.edit_text(
                "Произошла ошибка при подключении к API. Попробуй еще раз!"
            )
        except:
            pass


@router.callback_query(F.data.startswith("add_to_watchlist:"))
async def add_to_watchlist_callback(callback: CallbackQuery, db_session: AsyncSession):
    _, movie_id, movie_title, movie_genre = callback.data.split(":", 3)
    movie_id = int(movie_id)

    repo = DBRepository(db_session)

    await repo.add_to_watchlist(
        telegram_id=callback.from_user.id,
        movie_id=movie_id,
        movie_title=movie_title,
        movie_genre=movie_genre
    )
    await db_session.commit()

    await callback.answer("Добавлено в планы")
    await callback.message.edit_reply_markup(reply_markup=None)


@router.callback_query(F.data.startswith("move_to_history:"))
async def move_to_history_callback(callback: CallbackQuery, db_session: AsyncSession):
    _, movie_id = callback.data.split(":", 1)
    movie_id = int(movie_id)

    repo = DBRepository(db_session)

    await repo.move_to_history(
        telegram_id=callback.from_user.id,
        movie_id=movie_id
    )
    await db_session.commit()

    await callback.answer("Перенесено в просмотренные")
    await callback.message.edit_reply_markup(reply_markup=None)


@router.callback_query(F.data.startswith("remove_from_watchlist:"))
async def remove_from_watchlist_callback(callback: CallbackQuery, db_session: AsyncSession):
    _, movie_id = callback.data.split(":", 1)
    movie_id = int(movie_id)

    repo = DBRepository(db_session)

    await repo.remove_from_watchlist(
        telegram_id=callback.from_user.id,
        movie_id=movie_id
    )
    await db_session.commit()

    await callback.answer("Удалено")
    await callback.message.edit_reply_markup(reply_markup=None)