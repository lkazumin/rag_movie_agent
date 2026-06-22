from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    BOT_TOKEN: str = Field(..., description="Telegram bot token")
    GEMINI_API_KEY: str = Field(..., description="Google Gemini API key")
    DATABASE_URL: str = Field(..., description="PostgreSQL database URL")
    CHROMA_PERSIST_DIR: str = Field("./chroma_db", description="ChromaDB persistence directory")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
