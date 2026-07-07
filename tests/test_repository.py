import pytest
from src.database.repository import DBRepository
from src.database.models import User, History, Watchlist


@pytest.mark.asyncio
async def test_get_or_create_user_new(test_db):
    repo = DBRepository(test_db)
    user = await repo.get_or_create_user(telegram_id=12345, username="testuser")
    
    assert user.id == 12345
    assert user.username == "testuser"


@pytest.mark.asyncio
async def test_get_or_create_user_existing(test_db):
    repo = DBRepository(test_db)
    
    await repo.get_or_create_user(telegram_id=12345, username="testuser")
    user = await repo.get_or_create_user(telegram_id=12345, username="newusername")
    
    assert user.id == 12345
    assert user.username == "newusername"


@pytest.mark.asyncio
async def test_add_to_history(test_db):
    repo = DBRepository(test_db)
    await repo.add_to_history(telegram_id=12345, movie_id=100)
    
    history = await repo.get_user_history(12345)
    assert 100 in history


@pytest.mark.asyncio
async def test_get_user_history(test_db):
    repo = DBRepository(test_db)
    await repo.add_to_history(telegram_id=12345, movie_id=100)
    await repo.add_to_history(telegram_id=12345, movie_id=200)
    
    history = await repo.get_user_history(12345)
    assert len(history) == 2
    assert 100 in history
    assert 200 in history


@pytest.mark.asyncio
async def test_add_to_watchlist(test_db):
    repo = DBRepository(test_db)
    await repo.add_to_watchlist(
        telegram_id=12345,
        movie_id=100,
        movie_title="Test Movie",
        movie_genre="Action"
    )
    
    watchlist = await repo.get_user_watchlist(12345)
    assert len(watchlist) == 1
    assert watchlist[0].movie_title == "Test Movie"


@pytest.mark.asyncio
async def test_remove_from_watchlist(test_db):
    repo = DBRepository(test_db)
    await repo.add_to_watchlist(
        telegram_id=12345,
        movie_id=100,
        movie_title="Test Movie",
        movie_genre="Action"
    )
    
    await repo.remove_from_watchlist(telegram_id=12345, movie_id=100)
    watchlist = await repo.get_user_watchlist(12345)
    assert len(watchlist) == 0


@pytest.mark.asyncio
async def test_move_to_history(test_db):
    repo = DBRepository(test_db)
    await repo.add_to_watchlist(
        telegram_id=12345,
        movie_id=100,
        movie_title="Test Movie",
        movie_genre="Action"
    )
    
    await repo.move_to_history(telegram_id=12345, movie_id=100)
    
    watchlist = await repo.get_user_watchlist(12345)
    history = await repo.get_user_history(12345)
    
    assert len(watchlist) == 0
    assert 100 in history
