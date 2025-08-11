from sqlalchemy.orm import Session
from app.models.models import NoteDB, UserDB
from app.services.semantic_service import SemanticNoteSearch
from datetime import date

semantic_searcher = SemanticNoteSearch()

def get_note_by_date(db: Session, user_id: int, date: date) -> str:
    note = db.query(NoteDB).filter(NoteDB.user_id == user_id, NoteDB.date == date).first()
    return note.content if note else ""

def save_or_update_note(db: Session, user_id: int, date: date, content: str) -> None:
    note = db.query(NoteDB).filter(NoteDB.user_id == user_id, NoteDB.date == date).first()
    if note:
        if content.strip() == "" :
            db.delete(note)
        else:
            note.content = content
    else:
        new_note = NoteDB(user_id=user_id, date=date, content=content)
        db.add(new_note)
    db.commit()

def search_similar_notes(db: Session, user_id: int, query: str, top_k: int = 3):
    """Выполняет семантический поиск по заметкам пользователя"""
    notes = db.query(NoteDB).filter(NoteDB.user_id == user_id).all()
    if not notes:
        return []

    contents = [note.content for note in notes]
    semantic_searcher.build_index(contents)
    results = semantic_searcher.search(query, top_k)

    # Возвращаем заметки с метаинформацией
    enriched = []
    for text, score in results:
        matched = next((n for n in notes if n.content == text), None)
        if matched:
            enriched.append({
                "id": matched.id,
                "date": str(matched.date),
                "content": matched.content,
                "similarity": round(float(score), 3)
            })
    return enriched


