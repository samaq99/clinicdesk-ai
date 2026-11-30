import psycopg
import pytest
from app.config import Settings
from app.repositories.postgres_slots import PostgresSlotRepository
from app.services.booking import book_slot


TEST_DB_URL = Settings(postgres_db="clinicdesk_test").database_url


@pytest.fixture
def pg_repo():
    with psycopg.connect(TEST_DB_URL) as conn:
        conn.execute("truncate bookings")
    return PostgresSlotRepository(TEST_DB_URL, ["mon-09", "mon-10"])

    
def test_book_and_list(pg_repo):
    assert book_slot(pg_repo, "mon-09", "p1") == "Booked: Slot # mon-09"
    assert pg_repo.list_free() == ["mon-10"]


def test_race_gives_clear_error(pg_repo):
    pg_repo.save_booking("mon-09", "p1")
    with pytest.raises(ValueError, match="just booked"):
        pg_repo.save_booking("mon-09", "p2")