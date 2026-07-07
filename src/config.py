from pydantic_settings import BaseSettings
from pydantic import Field, ConfigDict


class Settings(BaseSettings):
    BOT_TOKEN: str = Field(..., description="Telegram bot token")
    GEMINI_API_KEY: str = Field(..., description="Google Gemini API key")
    DATABASE_URL: str = Field(..., description="PostgreSQL database URL")
    CHROMA_PATH: str = Field("./src/vector_store/chroma_db", description="ChromaDB persistence directory")
    TELEGRAM_PROXY: str | None = Field(None, description="Telegram proxy URL")
    GEMINI_MODEL: str = Field("models/gemini-2.5-flash", description="Gemini model name")
    GEMINI_EMBEDDING_MODEL: str = Field("models/gemini-embedding-001", description="Gemini embedding model name")

    MAX_RETRIES: int = Field(3, description="Maximum retries for API calls")
    API_TIMEOUT: float = Field(30.0, description="Timeout for API calls in seconds")
    MAX_MESSAGE_LENGTH: int = Field(4000, description="Maximum message length for Telegram")
    VECTOR_SEARCH_K: int = Field(10, description="Number of documents to retrieve from vector store")
    RECOMMENDATION_COUNT: int = Field(3, description="Number of movies to recommend")
    INDEX_BATCH_SIZE: int = Field(10, description="Batch size for indexing documents")
    INDEX_MVP_LIMIT: int = Field(500, description="Number of movies to index for MVP")

    DB_USER: str = Field("postgres", description="Database user")
    DB_PASSWORD: str = Field("postgres_pass", description="Database password")
    DB_NAME: str = Field("movie_agent", description="Database name")
    DB_HOST: str = Field("localhost", description="Database host")
    DB_PORT: int = Field(5433, description="Database port")

    model_config = ConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
