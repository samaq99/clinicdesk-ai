import psycopg
import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.dependencies import get_patients_repo, get_slots_repo
from app.main import app
from app.repositories.postgres_patients import PostgresPatientsRepository
from app.repositories.postgres_slots import PostgresSlotRepository
from app.services.timetable import SLOTS

TEST_DB_URL = Settings(postgres_db="clinicdesk_test").database_url


@pytest.fixture
def client():
    with psycopg.connect(TEST_DB_URL) as conn:
        conn.execute("truncate patients, bookings")
    app.dependency_overrides[get_patients_repo] = lambda: PostgresPatientsRepository(TEST_DB_URL)
    app.dependency_overrides[get_slots_repo] = lambda: PostgresSlotRepository(TEST_DB_URL, SLOTS)
    yield TestClient(app)
    app.dependency_overrides.clear()
