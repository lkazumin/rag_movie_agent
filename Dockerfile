FROM cr.yandex/mirror/library/python:3.12-slim

# Устанавливаем рабочую директорию внутри контейнера
WORKDIR /app

# Копируем файл зависимостей
COPY requirements.txt .

# Обновляем pip и ставим пакеты (они поставятся из готовых wheel-сборок)
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Копируем исходный код проекта
COPY src/ ./src/
COPY data/ ./data/
COPY alembic.ini .
COPY migrations/ ./migrations/

# Отключаем буферизацию логов Python
ENV PYTHONUNBUFFERED=1

# Запускаем миграции и затем бота
CMD ["sh", "-c", "alembic upgrade head && python -m src.main"]