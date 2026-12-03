EMERGENCY_WORDS = [
    "chest pain",
    "trouble breathing",
    "heavy bleeding",
    "unconscious",
    "stroke",
    "can't breathe",
    "cannot breathe",
]

EMERGENCY_REPLY = "This may be an emergency. Please call 1122 now."

def normalize(message: str) -> str:
    txt = message.lower().replace("’", "'")
    return " ".join(txt.split())

def emergency_reply(message:str | None) -> str | None:
    if not message:
        return None
    txt = normalize(message)
    if any(word in txt for word in EMERGENCY_WORDS):
        return EMERGENCY_REPLY
    return None
