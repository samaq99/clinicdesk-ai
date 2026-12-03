from langchain_core.tools import tool

from app.repositories.base import SlotRepository
from app.services.booking import book_slot


def make_tools(repo: SlotRepository, patient_id: int):
    @tool
    def list_slots() -> list[str]:
        """List the free appointment slots."""
        return repo.list_free()

    @tool
    def book(slot_id: str) -> str:
        """Book one free slot for the logged-in patient."""
        try:
            return book_slot(repo, slot_id, patient_id)
        except ValueError as e:
            return str(e)

    return [list_slots, book]