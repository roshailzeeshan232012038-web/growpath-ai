from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import models
from app.database import Base, engine, get_db
from app.badges import ensure_badges
from app.database import SessionLocal
from app.routers import auth, badges, coins, content, progress, quiz, rewards, tutor, register

# Create any tables that don't exist yet
Base.metadata.create_all(bind=engine)

# Make sure the 4 badges exist
with SessionLocal() as _db:
    ensure_badges(_db)

app = FastAPI(title="GrowPath AI API", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(content.router)
app.include_router(quiz.router)
app.include_router(progress.router)
app.include_router(tutor.router)
app.include_router(register.router)
app.include_router(coins.router)
app.include_router(badges.router)
app.include_router(rewards.router)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "message": "Hello from GrowPath AI backend!"}


@app.get("/api/db-check")
def db_check(db: Session = Depends(get_db)):
    version = db.execute(text("SELECT version()")).scalar()
    return {"database": "connected", "version": version}
