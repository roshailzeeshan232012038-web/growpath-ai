from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import models
from app.auth import require_student
from app.badges import badge_shelf, current_streak
from app.database import get_db
from app.schemas import BadgeSummary

router = APIRouter(prefix="/api/badges", tags=["Badges"])


@router.get("/me", response_model=BadgeSummary)
def my_badges(db: Session = Depends(get_db), student: models.User = Depends(require_student)):
    """All badges (earned and locked) and the current streak, for the student dashboard."""
    return {"streak": current_streak(db, student.id), "badges": badge_shelf(db, student.id)}
