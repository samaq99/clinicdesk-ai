import psycopg
import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.dependencies import get_patients_repo
from app.main import app
from app.repositories.postgres_patients import PostgresPatientsRepository

TEST_DB_URL = Settings(postgres_db="clinicdesk_test").database_url


@pytest.fixture
def client():
    with psycopg.connect(TEST_DB_URL) as conn:
        conn.execute("truncate patients, bookings")
    app.dependency_overrides[get_patients_repo] = lambda: PostgresPatientsRepository(TEST_DB_URL)
    yield TestClient(app)
    app.dependency_overrides.clear()
