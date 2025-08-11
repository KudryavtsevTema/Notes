from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
from app.database import engine
from app.models.models import Base
from app.routers import auth, notes

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(auth.router)
app.include_router(notes.router)

@app.get("/")
def root():
    return FileResponse(os.path.join("static", "index.html"))
