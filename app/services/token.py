from datetime import datetime, timedelta, timezone
import jwt
from app.config import settings


def make_token(patient_id: int) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(patient_id),
        "iat": now,
        "exp": now + timedelta(minutes=settings.token_minutes),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")


def read_token(token: str) -> int:
    try:
        data = jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])
    except jwt.InvalidTokenError as e:
        raise ValueError("Invalid or expired token") from e
    return int(data["sub"])