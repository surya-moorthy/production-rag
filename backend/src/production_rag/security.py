import os
import bcrypt
import uuid

from jose import jwt, JWTError, ExpiredSignatureError
from dotenv import load_dotenv
from datetime import datetime, timezone, timedelta
from pydantic import BaseModel
from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends
from enum import Enum

load_dotenv()

access_secret = os.getenv("ACCESS_TOKEN_SECRET")
refresh_secret = os.getenv("REFRESH_TOKEN_SECRET")

if not access_secret or not refresh_secret:
    raise RuntimeError("JWT secret not configured.")

algo = os.getenv("ALGORITHM")

class JWTPayload(BaseModel):
    id : uuid.UUID
    email : str
    exp : datetime

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/users/login")

def gen_salt() -> bytes:
    return bcrypt.gensalt(12)

def hash_password(password : str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), gen_salt()).decode('utf-8')

def compare_password(hash_pw : str, password : str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hash_pw.encode('utf-8'))

class TokenType(str, Enum):
    ACCESS = "access"
    REFRESH = "refresh"
    BOTH = "both"


def jwt_encode(
    user_id: uuid.UUID,
    user_email: str,
    token_type: TokenType,
) -> dict[str, str]:
    """
    Generate an access token, refresh token, or both.

    The token type controls:
    - Which secret is used
    - Which expiration time is used
    - Which tokens are returned
    """

    now = datetime.now(timezone.utc)

    payload = {
        "id": str(user_id),
        "email": user_email,
    }

    tokens: dict[str, str] = {}

    # Generate a short-lived access token.
    if token_type in (TokenType.ACCESS, TokenType.BOTH):
        access_payload = {
            **payload,
            "exp": now + timedelta(minutes=15),
            "type": "access",
        }

        tokens["access_token"] = jwt.encode(
            access_payload,
            access_secret,
            algorithm=algo,
        )

    # Generate a long-lived refresh token.
    if token_type in (TokenType.REFRESH, TokenType.BOTH):
        refresh_payload = {
            **payload,
            "exp": now + timedelta(days=7),
            "type": "refresh",
        }

        tokens["refresh_token"] = jwt.encode(
            refresh_payload,
            refresh_secret,
            algorithm=algo,
        )

    return tokens

def decode_refresh_token(token : str):
    try:
        payload = jwt.decode(token, refresh_secret, algorithms=[algo])
        return JWTPayload(id=payload["id"], email=payload["email"], exp=payload["exp"])

    except ExpiredSignatureError:
        raise ValueError("Token expired.")
    
    except JWTError:
        raise ValueError("Invalid token")

def get_current_user(token : str = Depends(oauth2_scheme)) -> JWTPayload:
    try:
        payload = jwt.decode(token, access_secret, algorithms=[algo])
        return JWTPayload(id=payload["id"], email=payload["email"], exp=payload["exp"])

    except ExpiredSignatureError:
        raise ValueError("Token expired.")
    
    except JWTError:
        raise ValueError("Invalid token")

