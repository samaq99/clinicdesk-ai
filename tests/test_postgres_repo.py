import psycopg
import pytest
from app.config import Settings
from app.repositories.postgres_slots import PostgresSlotRepository
from app.repositories.postgres_patients import PostgresPatientsRepository
from app.services.booking import book_slot


TEST_DB_URL = Settings(postgres_db="clinicdesk_test").database_url


@pytest.fixture
def pg_repo():
    with psycopg.connect(TEST_DB_URL) as conn:
        conn.execute("truncate patients, bookings")
    return PostgresSlotRepository(TEST_DB_URL, ["mon-09", "mon-10"])


@pytest.fixture
def patient_id():
    return PostgresPatientsRepository(TEST_DB_URL).add_patient("Ali Khan", "03001234567", "hash")


def test_book_and_list(pg_repo, patient_id):
    assert book_slot(pg_repo, "mon-09", patient_id) == "Booked: Slot # mon-09"
    assert pg_repo.list_free() == ["mon-10"]


def test_race_gives_clear_error(pg_repo, patient_id):
    pg_repo.save_booking("mon-09", patient_id)
    with pytest.raises(ValueError, match="just booked"):
        pg_repo.save_booking("mon-09", patient_id)


def test_unknown_patient_is_refused(pg_repo):
    with pytest.raises(ValueError, match="Patient not found"):
        book_slot(pg_repo, "mon-09", 999999)


def test_cancelled_slot_is_free_again(pg_repo, patient_id):
    pg_repo.save_booking("mon-09", patient_id)
    with psycopg.connect(TEST_DB_URL) as conn:
        conn.execute("update bookings set status = 'cancelled'")
    assert pg_repo.is_free("mon-09")
    pg_repo.save_booking("mon-09", patient_id)
    assert pg_repo.list_free() == ["mon-10"]
