from fastapi import Request, HTTPException, Depends
from jose import JWTError
from sqlalchemy.orm import Session
from jose import jwt
from config import SECRET_KEY, ALGORITHM
from .utils import verify_password
from app.models.models import UserDB
from app.database import get_db
from app.auth.auth import oauth2_scheme


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token payload")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    
    user = db.query(UserDB).filter(UserDB.username == username).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user