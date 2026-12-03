from app.agent.tools import make_tools
from app.repositories.slots import InMemorySlotRepository


def setup_tools():
    repo = InMemorySlotRepository(["mon-09", "mon-10"])
    list_slots, book = make_tools(repo, patient_id=7)
    return repo, list_slots, book


def test_list_slots_shows_free_times():
    _, list_slots, _ = setup_tools()

    assert list_slots.invoke({}) == ["mon-09", "mon-10"]


def test_model_cannot_choose_the_patient():
    repo, _, book = setup_tools()

    assert list(book.args) == ["slot_id"]
    book.invoke({"slot_id": "mon-09", "patient_id": 999})
    assert repo.bookings == {"mon-09": 7}


def test_taken_slot_returns_the_reason():
    _, _, book = setup_tools()
    book.invoke({"slot_id": "mon-09"})

    assert "not free" in book.invoke({"slot_id": "mon-09"})
