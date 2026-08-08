import os
import bcrypt
import uuid

from jose import jwt, JWTError, ExpiredSignatureError
from dotenv import load_dotenv
from datetime import datetime, timezone, timedelta
from pydantic import BaseModel
from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends

load_dotenv()

secret = os.getenv("JWT_SECRET")

if not secret:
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

def jwt_encode(user_id : uuid.UUID, user_email : str, expires_in_min : int = 30) -> str:

    expiration = datetime.now(timezone.utc) + timedelta(minutes=expires_in_min)

    payload = {
        "id" : str(user_id),
        "email" : user_email,
        "exp" : expiration
    }

    token = jwt.encode(payload, secret, algorithm=algo)

    return token

def get_current_user(token : str = Depends(oauth2_scheme)) -> JWTPayload:
    try:
        payload = jwt.decode(token, secret, algorithms=[algo])
        return JWTPayload(id=payload["id"], email=payload["email"], exp=payload["exp"])

    except ExpiredSignatureError:
        raise ValueError("Token expired.")
    
    except JWTError:
        raise ValueError("Invalid token")

