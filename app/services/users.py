from sqlalchemy.orm import Session
from app.models.models import UserDB
from app.auth.utils import hash_password, verify_password


def create_user(db: Session, username: str, password: str):
    if db.query(UserDB).filter(UserDB.username == username).first():
        return None
    new_user = UserDB(username = username, hashed_password=hash_password(password))
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

def authenticate_user(db: Session, username: str, password: str):
    user = db.query(UserDB).filter(UserDB.username == username).first()
    if user and verify_password(password, user.hashed_password):
        return user
    return None