import asyncio
import logging
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession
from dotenv import load_dotenv

load_dotenv()

from src.bot.handlers import router
from src.bot.middlewares import DbSessionMiddleware, RecommenderMiddleware
from src.services.movie_recommender import MovieRecommenderService
from src.config import settings

logging.basicConfig(level=logging.INFO)


async def main():
    bot_token = settings.BOT_TOKEN
    proxy_url = settings.TELEGRAM_PROXY

    if proxy_url:
        session = AiohttpSession(
            proxy=proxy_url,
            timeout=30.0
        )
    else:
        session = None
    
    bot = Bot(token=bot_token, session=session)
    dp = Dispatcher()

    recommender_service = MovieRecommenderService()

    dp.update.middleware(DbSessionMiddleware())
    dp.update.middleware(RecommenderMiddleware(recommender_service))
    dp.include_router(router)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())