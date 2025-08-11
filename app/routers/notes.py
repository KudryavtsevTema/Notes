from fastapi import APIRouter, Depends, Body
from fastapi.responses import JSONResponse, FileResponse
from app.auth.dependencies import get_current_user
from app.database import get_db
from app.models.models import NoteDB, UserDB
from app.services import notes
from sqlalchemy.orm import Session
from datetime import date

router = APIRouter()

@router.get("/welcome")
def welcome(user: UserDB = Depends(get_current_user)):
    return JSONResponse({"username": user.username})

@router.get("/welcome-page")
def welcome_page():
    return FileResponse("static/welcome.html")

@router.get("/notes/search")
def semantic_note_search(query: str, db: Session = Depends(get_db), user = Depends(get_current_user)):
    return notes.search_similar_notes(db=db, user_id=user.id, query=query)

@router.get("/notes/{date}")
def get_note(date: date, user: UserDB = Depends(get_current_user), db: Session = Depends(get_db)):
    date_str = date.isoformat()
    content = notes.get_note_by_date(db, user.id, date)
    return {"note": content}   

@router.post("/notes/{date}")
def save_note(date: date, note_data: dict = Body(...), user: UserDB = Depends(get_current_user), db: Session = Depends(get_db)):
    notes.save_or_update_note(db, user.id, date, note_data.get("note", ""))
    return {"status": "ok"}

