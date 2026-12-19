import pandas as pd
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_core.documents import Document
from pathlib import Path
import time
from src.config import settings

load_dotenv()


def prepare_and_index():
    base_dir = Path(__file__).resolve().parent.parent.parent
    csv_path = base_dir / "data" / "movies.csv"

    chroma_path = settings.CHROMA_PATH
    api_key = settings.GEMINI_API_KEY

    if not csv_path.exists():
        raise FileNotFoundError(
            f"Файл {csv_path} не найден. Добавьте CSV со схемой из README."
        )

    print("Чтение датасета...")
    df = pd.read_csv(csv_path)
    required_columns = {
        "movie_id", "title", "genres", "keywords", "overview",
        "popularity", "poster_url",
    }
    missing_columns = required_columns.difference(df.columns)
    if missing_columns:
        raise ValueError(
            "В CSV отсутствуют колонки: " + ", ".join(sorted(missing_columns))
        )

    df = df.dropna(subset=['overview', 'movie_id', 'title'])
    df['popularity'] = pd.to_numeric(df['popularity'], errors='coerce').fillna(0)
    if df.empty:
        raise ValueError("После очистки в CSV не осталось фильмов для индексации.")

    # Снижаем до 500 фильмов для MVP, чтобы не упираться в жесткие лимиты Free Tier
    df = df.sort_values(by='popularity', ascending=False).head(settings.INDEX_MVP_LIMIT)
    print(f"Отобрано {len(df)} фильмов для быстрого MVP тестирования.")

    documents = []
    for _, row in df.iterrows():
        full_text = (
            f"Название: {row['title']}\n"
            f"Жанры: {row['genres']}\n"
            f"Ключевые слова: {row['keywords']}\n"
            f"Сюжет: {row['overview']}"
        )
        metadata = {
            "movie_id": int(row['movie_id']),
            "title": str(row['title']),
            "genre": str(row['genres']) if pd.notna(row['genres']) else "Неизвестно",
            "poster_url": str(row['poster_url']) if pd.notna(row['poster_url']) else ""
        }
        documents.append(Document(page_content=full_text, metadata=metadata))

    print("Инициализация эмбеддингов Google...")
    embeddings = GoogleGenerativeAIEmbeddings(
        model=settings.GEMINI_EMBEDDING_MODEL,
        google_api_key=api_key
    )

    print("Запись в ChromaDB...")
    batch_size = settings.INDEX_BATCH_SIZE
    total_docs = len(documents)

    # Инициализация базы первым батчем (с защитой)
    first_batch = documents[:batch_size]
    while True:
        try:
            db = Chroma.from_documents(first_batch, embeddings, persist_directory=chroma_path)
            print(f"Загружено: {len(first_batch)}/{total_docs}")
            break
        except Exception as e:
            if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                print(f"⏳ Превышен лимит запросов (429). Ждем 60 секунд для сброса квоты...")
                time.sleep(60)
            else:
                raise e

    # Дозапись всех остальных батчей
    for i in range(batch_size, total_docs, batch_size):
        batch = documents[i:i + batch_size]

        while True:
            try:
                time.sleep(2)
                db.add_documents(batch)
                print(f"Загружено: {min(i + batch_size, total_docs)}/{total_docs}")
                break  # Успешно записали, выходим из while и переходим к следующему батчу
            except Exception as e:
                if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                    print(f"Поймали 429 на отметке {i}. Спим 60 секунд...")
                    time.sleep(60)
                else:
                    raise e

    print(f"Успешно! База ChromaDB полностью создана из {total_docs} фильмов.")


if __name__ == "__main__":
    prepare_and_index()
