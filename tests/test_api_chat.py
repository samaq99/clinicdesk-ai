import httpx
import openai
import psycopg
import pytest
from conftest import TEST_DB_URL
from langchain_core.messages import AIMessage

from app.agent.llm import get_llm
from app.main import app
from app.services.safety import EMERGENCY_REPLY


class FakeModel:
    """Returns the given replies in order. An exception in the list is raised."""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.calls = 0

    def bind_tools(self, tools):
        return self

    def invoke(self, messages):
        reply = self.replies[self.calls]
        self.calls += 1
        if isinstance(reply, Exception):
            raise reply
        return reply


def use_model(*replies):
    model = FakeModel(*replies)
    app.dependency_overrides[get_llm] = lambda: model  # cleared by the client fixture
    return model


@pytest.fixture
def patient(client):
    body = {"full_name": "Ali Khan", "phone": "03001234567", "password": "secret123"}
    patient_id = client.post("/register", json=body).json()["patient_id"]
    login = client.post("/login", json={"phone": body["phone"], "password": body["password"]})
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    return {"id": patient_id, "headers": headers}


def chat(client, message, headers=None):
    return client.post("/chat", json={"message": message}, headers=headers)


def test_chat_needs_token(client):
    model = use_model()
    assert chat(client, "hi").status_code == 401
    assert model.calls == 0


def test_emergency_never_calls_the_model(client, patient):
    model = use_model()
    response = chat(client, "I have chest pain", patient["headers"])
    assert response.json() == {"reply": EMERGENCY_REPLY}
    assert model.calls == 0


def test_chat_books_for_the_logged_in_patient(client, patient):
    call = {"name": "book", "args": {"slot_id": "mon-09"}, "id": "c1"}
    use_model(AIMessage(content="", tool_calls=[call]), AIMessage(content="Booked."))
    response = chat(client, "book mon-09", patient["headers"])

    assert response.status_code == 200
    assert response.json() == {"reply": "Booked."}
    with psycopg.connect(TEST_DB_URL) as conn:
        rows = conn.execute("select slot_id, patient_id from bookings").fetchall()
    assert rows == [("mon-09", patient["id"])]


def test_model_failure_gives_503(client, patient):
    use_model(openai.APIConnectionError(request=httpx.Request("POST", "https://example.invalid")))
    assert chat(client, "hi", patient["headers"]).status_code == 503


@pytest.mark.parametrize("message", ["", "x" * 501])
def test_bad_message_length_is_422(client, patient, message):
    model = use_model()
    assert chat(client, message, patient["headers"]).status_code == 422
    assert model.calls == 0
