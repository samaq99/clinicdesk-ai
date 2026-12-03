import pytest

from app.services.safety import emergency_reply


@pytest.mark.parametrize("message", [
    "I have chest pain",
    "My father has trouble breathing",
    "There is HEAVY BLEEDING",
    "She is unconscious",
    "I think it is a stroke",
    "I can't breathe",
    "He cannot breathe",
    "I can’t breathe",
    "I have chest    pain",
    "chest\npain since morning",
])
def test_emergency_words_say_call_1122(message):
    reply = emergency_reply(message)

    assert reply is not None
    assert "1122" in reply


def test_normal_message_gets_no_emergency_reply():
    assert emergency_reply("I want to book Monday morning") is None
