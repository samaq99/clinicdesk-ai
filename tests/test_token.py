from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.config import settings
from app.services.token import make_token, read_token


def test_read_token_gives_patient_id():
    token = make_token(7)
    assert read_token(token) == 7


def test_expired_token_is_refused():
    past = datetime.now(timezone.utc) - timedelta(minutes=1)
    token = jwt.encode({"sub": "7", "exp": past}, settings.jwt_secret, algorithm="HS256")
    with pytest.raises(ValueError, match="Invalid or expired"):
        read_token(token)


def test_wrong_secret_is_refused():
    token = jwt.encode({"sub": "7"}, "x" * 64, algorithm="HS256")
    with pytest.raises(ValueError, match="Invalid or expired"):
        read_token(token)