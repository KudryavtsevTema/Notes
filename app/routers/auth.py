from fastapi import APIRouter, Depends, HTTPException, Response, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.schemas.user import User
from app.models.models import UserDB
from app.database import get_db
from app.auth.utils import create_access_token, create_refresh_token, decode_refresh_token
from config import ALGORITHM, REFRESH_TOKEN_EXPIRE_SECOND, SECRET_KEY
from app.services import users

router = APIRouter()

@router.post("/user")
def create_user(user_data: User, db: Session = Depends(get_db)):
    user = users.create_user(db, user_data.username, user_data.password)
    if not user:
        return HTTPException(status_code=400, detail="User already exists")
    return {"username": user.username}

@router.post("/login")  
def login(response:Response, form_data:  OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = users.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    access_token = create_access_token({"sub": user.username})
    refresh_token = create_refresh_token({"sub": user.username})
    response.set_cookie(
        key="refresh_token",
        value=refresh_token, 
        httponly=True, 
        secure=True, 
        max_age=REFRESH_TOKEN_EXPIRE_SECOND)

    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/refresh")
def refresh_token(response: Response, request: Request):
    refresh_token = request.cookies.get("refresh_token")
    if not refresh_token:
        raise HTTPException(status_code=401, detail="Missing refresh token")
    username = decode_refresh_token(refresh_token, SECRET_KEY, ALGORITHM)
    access_token = create_access_token({"sub": username})
    return {"access_token": access_token}
    

