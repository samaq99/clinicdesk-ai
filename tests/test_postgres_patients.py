import psycopg
import pytest
from app.config import Settings
from app.repositories.postgres_patients import PostgresPatientsRepository


TEST_DB_URL = Settings(postgres_db="clinicdesk_test").database_url


@pytest.fixture
def patients_repo():
    with psycopg.connect(TEST_DB_URL) as conn:
        conn.execute("truncate patients, bookings")
    return PostgresPatientsRepository(TEST_DB_URL)


def test_add_and_get(patients_repo):
    new_id = patients_repo.add_patient("Ali Khan","03001234567", "fakehash")
    assert patients_repo.get_by_phone("03001234567") == (new_id, "Ali Khan", "fakehash")


def test_same_phone_twice(patients_repo):
    patients_repo.add_patient("Ali Khan", "03001234567", "fakehash")
    with pytest.raises(ValueError, match="already registered"):
        patients_repo.add_patient("Sara Ahmed", "03001234567", "otherhash")


def test_unknown_phone(patients_repo):
    assert patients_repo.get_by_phone("03009999999") is None