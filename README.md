# RAG-Driven Movie Recommendation Agent

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](#)
[![Aiogram](https://img.shields.io/badge/Aiogram-3.x-009688?logo=telegram&logoColor=white)](#)
[![Gemini](https://img.shields.io/badge/LLM-Gemini%202.5%20Flash-00BCD4?logo=google&logoColor=white)](#)

Асинхронный Telegram-бот — помошник в выборе фильмов, построенный на базе **RAG** архитектуры. Бот сочетает семантический поиск по векторной базе данных (настроение, сюжетные линии) со строгой фильтрацией метаданных через реляционную БД (исключение просмотренного контента).

---

## Архитектура системы и Пайплайн

Агент работает по гибридному принципу, разделяя хранение векторов и бизнес-логику пользователей:



1. **User Query** ➔ Текстовый запрос пользователя (например, *«что-то меланхоличное про космос, но не Интерстеллар»*).
2. **SQL Filter** ➔ Бот извлекает из PostgreSQL список ID фильмов, которые данный пользователь **уже отметил как просмотренные**.
3. **Vector Retrieval** ➔ Запрос векторизуется, и в `ChromaDB` происходит поиск топ-N релевантных кандидатов по эмбеддингам сюжетов с автоматическим исключением (ID exclusion) просмотренного контента.
4. **Prompt Engineering & LLM** ➔ Отфильтрованные кандидаты вместе с историей диалога и системным промптом передаются в **Gemini 2.5 Flash**.
5. **Response Generation** ➔ Модель формирует аргументированный ответ, объясняя, почему выбраны именно эти фильмы.

---

## Технический стек

* **LLM Orchestration:** `LangChain` 
* **Vector DB:** `ChromaDB` 
* **Relational DB & ORM:** `PostgreSQL` + `SQLAlchemy 2.0` + `Alembic`
* **Interface:** `Aiogram 3`
* **QA & Tools:** `Pandas`, `NumPy`, `Dotenv`

---

## Структура проекта

```text
├── data/                  # Датасет фильмов (CSV с описаниями сюжетов)
├── migrations/            # Миграции базы данных Alembic
├── src/
│   ├── bot/               # Логика Telegram-бота (handlers, middlewares, states)
│   ├── database/          # Реляционный слой (PostgreSQL, модели SQLAlchemy)
│   ├── vector_store/      # Векторный слой (скрипты индексации и поиска в ChromaDB)
│   ├── agent/             # Логика RAG и Prompt Engineering (цепочки LangChain)
│   ├── config.py          # Конфигурация проекта и валидация переменных окружения
│   └── main.py            # Точка входа для запуска асинхронного бота
├── .env                   # Шаблон для ключей (API, DB_URL, BOT_TOKEN)
├── requirements.txt       # Зависимости проекта
└── README.md              