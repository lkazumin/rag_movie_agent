from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    BOT_TOKEN: str = Field(..., description="Telegram bot token")
    GEMINI_API_KEY: str = Field(..., description="Google Gemini API key")
    DATABASE_URL: str = Field(..., description="PostgreSQL database URL")
    CHROMA_PATH: str = Field("./src/vector_store/chroma_db", description="ChromaDB persistence directory")
    TELEGRAM_PROXY: str | None = Field(None, description="Telegram proxy URL")
    GEMINI_MODEL: str = Field("models/gemini-2.5-flash", description="Gemini model name")
    GEMINI_EMBEDDING_MODEL: str = Field("models/gemini-embedding-001", description="Gemini embedding model name")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
