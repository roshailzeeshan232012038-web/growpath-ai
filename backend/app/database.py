import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Find backend/.env based on where THIS file is, so it works from any folder
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(ENV_FILE)

# Read the database address from .env
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is missing. Check your backend/.env file.")

# The engine manages connections to the database (created once)
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# A factory that creates a new session (one conversation with the database)
SessionLocal = sessionmaker(bind=engine, autoflush=False)


# Parent class for all our table classes (used in Part D)
class Base(DeclarativeBase):
    pass


# Gives each request its own session and always closes it afterwards
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()