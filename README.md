# RAG Movie Agent

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](#)
[![Aiogram](https://img.shields.io/badge/Aiogram-3.x-009688?logo=telegram&logoColor=white)](#)
[![Gemini](https://img.shields.io/badge/LLM-Gemini%202.5%20Flash-00BCD4?logo=google&logoColor=white)](#)

Telegram-бот для подбора фильмов на основе RAG-архитектуры. Бот использует семантический поиск по векторной базе данных и учитывает просмотренные пользователем фильмы.

## Возможности

- Семантический поиск фильмов по описанию настроения и сюжета
- Учет просмотренного контента (фильтрация рекомендаций)
- Список планов для сохранения интересных фильмов
- История просмотров
- Персонализированные рекомендации от Gemini 2.5 Flash

## Архитектура

1. **User Query** — текстовый запрос пользователя
2. **SQL Filter** — извлечение ID просмотренных фильмов из PostgreSQL
3. **Vector Retrieval** — поиск релевантных фильмов в ChromaDB с исключением просмотренного
4. **LLM Generation** — формирование аргументированных рекомендаций через Gemini 2.5 Flash

## Технический стек

- **LLM:** Google Gemini 2.5 Flash
- **Vector DB:** ChromaDB
- **Relational DB:** PostgreSQL + SQLAlchemy 2.0 + Alembic
- **Bot Framework:** Aiogram 3
- **Orchestration:** LangChain

## Установка

```bash
git clone https://github.com/lkazumin/rag_movie_agent.git
cd rag_movie_agent
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Настройка

Создайте файл `.env` в корне проекта:

```env
BOT_TOKEN=your_telegram_bot_token
GEMINI_API_KEY=your_gemini_api_key
DATABASE_URL=postgresql+asyncpg://user:password@localhost/dbname
TELEGRAM_PROXY=optional_proxy_url
```

## Индексация данных

```bash
python src/vector_store/index_data.py
```

## Запуск бота

```bash
python src/main.py
```

## Команды бота

- `/start` — приветствие и инструкции
- `/profile` — просмотр планов и истории просмотров

## Структура проекта

```
├── data/                  # Датасет фильмов
├── migrations/            # Миграции Alembic
├── src/
│   ├── bot/               # Хендлеры и мидлвари
│   ├── database/          # Модели и репозиторий
│   ├── vector_store/      # Векторная база ChromaDB
│   ├── services/          # Сервис рекомендаций
│   ├── config.py          # Конфигурация
│   └── main.py            # Точка входа
├── requirements.txt
└── README.md
```
