from app.services.timetable import SLOTS


def test_slots_shows_all_free_times_without_login(client):
    response = client.get("/slots")

    assert response.status_code == 200
    assert response.json() == {"slots": SLOTS}
