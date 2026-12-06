from passlib.context import CryptContext
from app.core.config import settings
from jose import jwt,JWTError
from datetime import datetime, timedelta,timezone
from app.schemas.userauth import UserLogin,TokenData

import secrets
import hashlib

# has password using bcrypt
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
    )

def hash_password(password:str):
    return pwd_context.hash(password)



def verify_password(plain_password:str, hashed_password:str):
    return pwd_context.verify(plain_password, hashed_password)



def create_access_token(data: dict):
    to_encode = data.copy()
    print("to encode",to_encode)
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp":expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def create_refresh_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp":expire})
    encode_jwt = jwt.encode(to_encode, settings.SECRET_KEY,algorithm=settings.ALGORITHM)
    return encode_jwt


def verify_token(token: str, credentials_exception):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
        token_data = TokenData(id=int(user_id))
    except JWTError:
        raise credentials_exception

    return token_data  


def hash_token(token:str):
    hash_token = hashlib.sha256(token.encode()).hexdigest()
    return hash_token