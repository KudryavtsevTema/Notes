import hashlib
import time
from fastapi import HTTPException
from jose import JWTError, jwt
from config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_SECOND, REFRESH_TOKEN_EXPIRE_SECOND
import bcrypt


def hash_password(password):
    return bcrypt.hashpw(password, bcrypt.gensalt())

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password, hashed_password)

def create_access_token(data: dict, expire_delta: int = ACCESS_TOKEN_EXPIRE_SECOND):
    to_encode = data.copy()
    expire = int(time.time() + expire_delta)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def create_refresh_token(data: dict, expire_delta: int = REFRESH_TOKEN_EXPIRE_SECOND):
    to_encode = data.copy()
    expire = int(time.time() + expire_delta)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def decode_refresh_token(token: str, secret_key: str, algorithm: str):
    try:
        payload = jwt.decode(token, secret_key, algorithms=[algorithm])
        username = payload.get("sub")
        if not username:
            raise HTTPException(status_code=401, detail="Invalid refresh token")
        return username
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid refresh token")