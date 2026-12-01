import psycopg
import pytest
from app.config import Settings
from app.repositories.postgres_patients import PostgresPatientsRepository
from app.services.auth import register, login


TEST_DB_URL = Settings(postgres_db="clinicdesk_test").database_url


@pytest.fixture
def patients_repo():
    with psycopg.connect(TEST_DB_URL) as conn:
        conn.execute("truncate patients, bookings")
    return PostgresPatientsRepository(TEST_DB_URL)


def test_register_then_login(patients_repo):
    new_id = register(patients_repo, "Ali Khan", "03001234567", "secret123")
    assert login(patients_repo, "03001234567", "secret123") == new_id


def test_password_is_not_stored(patients_repo):
    register(patients_repo, "Ali Khan", "03001234567", "secret123")
    stored = patients_repo.get_by_phone("03001234567")[2]
    assert stored != "secret123"
    assert stored.startswith("$argon2")


def test_wrong_password(patients_repo):
    register(patients_repo, "Ali Khan", "03001234567", "secret123")
    with pytest.raises(ValueError, match="Wrong phone or password"):
        login(patients_repo, "03001234567", "wrong-pass")


def test_unknown_phone(patients_repo):
    with pytest.raises(ValueError, match="Wrong phone or password"):
        login(patients_repo, "03009999999", "secret123")


def test_short_password(patients_repo):
    with pytest.raises(ValueError, match="at least 8"):
        register(patients_repo, "Ali Khan", "03001234567", "short")