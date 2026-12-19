# RAG Movie Agent

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](#)
[![Aiogram](https://img.shields.io/badge/Aiogram-3.x-009688?logo=telegram&logoColor=white)](#)
[![Gemini](https://img.shields.io/badge/LLM-Gemini%202.5%20Flash-00BCD4?logo=google&logoColor=white)](#)

Telegram-бот для подбора фильмов на основе RAG. Семантический поиск по ChromaDB учитывает историю просмотров в PostgreSQL, а Gemini формирует аргументированные рекомендации. Пользователь может сохранять фильмы в планы и отмечать их как просмотренные.

**English summary:** Telegram movie recommendation bot with RAG, Gemini, ChromaDB, PostgreSQL and Aiogram.

## Возможности

- Поиск фильмов по описанию настроения или сюжета.
- Исключение уже просмотренных фильмов из рекомендаций.
- Watchlist и история просмотров.
- Персонализированные ответы Gemini.
- Хранение векторов в ChromaDB и пользовательского состояния в PostgreSQL.

## Архитектура

1. **User Query** — текстовый запрос пользователя.
2. **SQL Filter** — получение ID просмотренных фильмов из PostgreSQL.
3. **Vector Retrieval** — поиск релевантных фильмов в ChromaDB с исключением просмотренных.
4. **LLM Generation** — формирование рекомендаций через Gemini.

## Технический стек

Python, Aiogram 3, LangChain, Google Gemini, ChromaDB, PostgreSQL, SQLAlchemy 2, Alembic, Docker Compose, pytest.

## Быстрый локальный запуск

### 1. Установка

```bash
git clone https://github.com/lkazumin/rag_movie_agent.git
cd rag_movie_agent
python -m venv .venv
# Linux / macOS:
source .venv/bin/activate
# Windows PowerShell:
# .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 2. Конфигурация

```bash
cp .env.example .env  # Windows: copy .env.example .env
```

Заполните `BOT_TOKEN` и `GEMINI_API_KEY`. Для локального запуска с PostgreSQL из Compose конфигурация по умолчанию:

```env
BOT_TOKEN=your_telegram_bot_token
GEMINI_API_KEY=your_gemini_api_key
DATABASE_URL=postgresql+asyncpg://postgres:postgres_pass@localhost:5433/movie_agent
CHROMA_PATH=./src/vector_store/chroma_db
DB_USER=postgres
DB_PASSWORD=postgres_pass
DB_NAME=movie_agent
DB_PORT=5433
```

### 3. База данных и миграции

```bash
docker compose up -d db
alembic upgrade head
```

### 4. Данные и индексация

В репозиторий включён `data/movies.csv` — небольшой демонстрационный набор из 10 фильмов для проверки пайплайна. Его описания подготовлены для демо, а `movie_id` являются локальными идентификаторами, а не внешними ID TMDB.

Обязательные колонки для собственного набора:

```text
movie_id,title,genres,keywords,overview,popularity,poster_url
```

`overview`, `movie_id` и `title` не должны быть пустыми. Для полноценной базы замените демофайл собственным CSV с той же схемой. Полные внешние датасеты в Git не включаются.

```bash
python -m src.vector_store.index_data
```

Индексация вызывает Google Embeddings API и требует действующий `GEMINI_API_KEY`; также применяются квоты API. Параметры `INDEX_MVP_LIMIT` и `INDEX_BATCH_SIZE` управляют размером индексируемой выборки и батча.

### 5. Запуск

```bash
python -m src.main
```

Команды бота: `/start` — приветствие и инструкции, `/profile` — планы и история просмотров.

## Запуск полностью в Docker

После заполнения `.env`:

```bash
docker compose build bot
docker compose up -d db
docker compose run --rm bot alembic upgrade head
docker compose run --rm bot python -m src.vector_store.index_data
docker compose up -d bot
```

Внутри Compose `DATABASE_URL` автоматически заменяется на адрес сервиса `db`. Индексацию нужно выполнить отдельно: она не запускается при каждом старте контейнера.

Остановка:

```bash
docker compose down
```

## Тесты

Тесты используют SQLite in-memory и не требуют Telegram, Gemini или PostgreSQL:

```bash
python -m pytest -q
```

Покрываются настройки и операции репозитория: создание пользователя, история, watchlist и перенос фильма между списками. Демо-CSV можно дополнительно проверить без внешних API по обязательным колонкам.

## Структура проекта

```text
.
├── data/movies.csv          # Демоданные для воспроизводимого запуска
├── migrations/              # Миграции Alembic
├── src/
│   ├── bot/                 # Хендлеры и middleware
│   ├── database/            # Модели и репозиторий
│   ├── vector_store/        # Индексация и ChromaDB
│   ├── services/            # Рекомендательный сервис
│   ├── config.py            # Настройки через переменные окружения
│   └── main.py              # Точка входа
├── tests/                   # Тесты на SQLite in-memory
├── docker-compose.yml
└── requirements.txt
```

## Ограничения

- Для генерации эмбеддингов и ответов нужен платный или доступный по квоте Gemini API.
- Демонстрационный CSV предназначен для smoke-теста, а не для оценки качества рекомендаций.
- Секреты и локальная ChromaDB исключены из Git.
