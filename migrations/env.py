import asyncio
import os
from logging.config import fileConfig

from dotenv import load_dotenv
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context

# 1. Загружаем переменные окружения из .env файла
load_dotenv()

# Это объект конфигурации Alembic, предоставляющий доступ к значениям в alembic.ini
import configparser
config = context.config
# Use BasicInterpolation to avoid % in passwords being interpreted as interpolation
config.file_config._interpolation = configparser.BasicInterpolation()

# Настраиваем логирование, если файл конфигурации существует
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# 2. ИМПОРТ ТВОИХ МОДЕЛЕЙ
# Подключаем объект Base из твоего проекта, чтобы работал автолейаут (autogenerate)
from src.database.models import Base
target_metadata = Base.metadata

# 3. ПОДСТАНОВКА DATABASE_URL ИЗ .ENV
# Вместо жестко прописанного URL в alembic.ini, берем актуальный URL из окружения
database_url = os.getenv("DATABASE_URL")
if database_url:
    # URL-encode the password to handle special chars like % in ConfigParser
    from urllib.parse import quote
    parts = database_url.split("://", 1)
    if len(parts) == 2:
        creds_host = parts[1]
        if "@" in creds_host:
            creds, host_part = creds_host.rsplit("@", 1)
            if ":" in creds:
                user, pwd = creds.split(":", 1)
                # Rebuild with URL-encoded password
                safe_url = f"{parts[0]}://{user}:{quote(pwd, safe='')}@{host_part}"
                database_url = safe_url
    config.set_main_option("sqlalchemy.url", database_url)


def run_migrations_offline() -> None:
    """Запуск миграций в 'offline' режиме (генерация SQL скриптов без подключения)."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection):
    context.configure(connection=connection, target_metadata=target_metadata)

    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    """Запуск миграций в 'online' режиме (с реальным подключением к БД)."""
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())