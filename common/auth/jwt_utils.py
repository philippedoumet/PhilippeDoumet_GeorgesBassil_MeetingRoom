from datetime import datetime, timedelta, timezone
from typing import Optional

from jose import jwt

# TODO: change this and move to env variable before deployment
SECRET_KEY = "pZtmO6J6FZw1nq3kVjN0-rn2aNwRV0Qnl3QqZ0Tj11V3Pl3NbqJZBffY9Zp6m7XH"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt



def decode_access_token(token: str) -> dict:
    """Decode a JWT and return the payload, or raise JWTError."""
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    return payload