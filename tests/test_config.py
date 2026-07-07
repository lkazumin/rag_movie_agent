import pytest
from src.config import Settings


def test_settings_validation():
    settings = Settings(
        BOT_TOKEN="test_token",
        GEMINI_API_KEY="test_key",
        DATABASE_URL="postgresql+asyncpg://user:pass@localhost/db"
    )
    
    assert settings.BOT_TOKEN == "test_token"
    assert settings.GEMINI_API_KEY == "test_key"
    assert settings.MAX_RETRIES == 3
    assert settings.API_TIMEOUT == 30.0
    assert settings.MAX_MESSAGE_LENGTH == 4000
    assert settings.VECTOR_SEARCH_K == 10
    assert settings.RECOMMENDATION_COUNT == 3
