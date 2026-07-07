from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from google import genai
from sqlalchemy.ext.asyncio import AsyncSession
from src.database.repository import DBRepository
from src.config import settings
import asyncio
import hashlib


class MovieRecommenderService:
    def __init__(self):
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model=settings.GEMINI_EMBEDDING_MODEL,
            google_api_key=settings.GEMINI_API_KEY
        )
        self.db = Chroma(persist_directory=settings.CHROMA_PATH, embedding_function=self.embeddings)
        self.genai_client = genai.Client(api_key=settings.GEMINI_API_KEY)
        self.model = settings.GEMINI_MODEL
        self.cache = {}

    def _get_cache_key(self, user_query: str, telegram_id: int) -> str:
        query_hash = hashlib.md5(user_query.encode()).hexdigest()
        return f"{telegram_id}:{query_hash}"

    async def get_recommendation(self, db_session: AsyncSession, telegram_id: int, user_query: str) -> tuple[str, list[dict]]:
        cache_key = self._get_cache_key(user_query, telegram_id)
        
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        repo = DBRepository(db_session)
        watched_movie_ids = await repo.get_user_history(telegram_id)

        search_results = None
        for attempt in range(settings.MAX_RETRIES):
            try:
                search_results = await asyncio.wait_for(
                    asyncio.to_thread(self.db.similarity_search, user_query, k=settings.VECTOR_SEARCH_K),
                    timeout=settings.API_TIMEOUT
                )
                break
            except Exception as e:
                if attempt == settings.MAX_RETRIES - 1:
                    raise
                await asyncio.sleep(2)

        filtered_movies = []
        for doc in search_results:
            movie_id = int(doc.metadata.get("movie_id"))
            if movie_id not in watched_movie_ids:
                filtered_movies.append({
                    "id": movie_id,
                    "title": doc.metadata.get("title", "Без названия"),
                    "description": doc.page_content,
                    "genre": doc.metadata.get("genre", "Неизвестно")
                })

        final_movies = filtered_movies[:settings.RECOMMENDATION_COUNT]

        if not final_movies:
            return "Извини, не удалось найти новые фильмы по твоему запросу. Попробуй изменить описание!", []

        # Формируем контекст для LLM Gemini
        movies_context = ""
        for idx, m in enumerate(final_movies, 1):
            movies_context += f"{idx}. {m['title']} (Жанр: {m['genre']})\nОписание: {m['description']}\n\n"

        # 6. Просим Gemini составить крутой персонализированный ответ
        prompt = f"""
                Ты — продвинутый ИИ-агент по подбору кино. К тебе обратился пользователь с запросом: "{user_query}"

                На основе его запроса база данных подобрала следующие фильмы:
                {movies_context}

                Твоя задача: красиво, увлекательно и аргументированно порекомендовать эти фильмы пользователю. Объясни, почему именно эти картины подходят под его запрос. Общайся дружелюбно, но как эксперт в кино. Не используй сухие технические данные (ID фильмов выводить не нужно).
                
                ВАЖНО: Твой ответ должен быть кратким и ёмким - не более 1000 символов. Пиши только самое важное, без лишних вступлений и длинных описаний.
                """

        for attempt in range(settings.MAX_RETRIES):
            try:
                llm_response = await asyncio.wait_for(
                    asyncio.to_thread(
                        self.genai_client.models.generate_content,
                        model=self.model,
                        contents=prompt
                    ),
                    timeout=settings.API_TIMEOUT
                )
                break
            except asyncio.TimeoutError:
                if attempt == settings.MAX_RETRIES - 1:
                    raise TimeoutError(f"Gemini API timeout after {settings.API_TIMEOUT} seconds")
                await asyncio.sleep(2)
            except Exception as e:
                if attempt == settings.MAX_RETRIES - 1:
                    raise
                await asyncio.sleep(2)

        result = (llm_response.text, final_movies)
        self.cache[cache_key] = result
        return result