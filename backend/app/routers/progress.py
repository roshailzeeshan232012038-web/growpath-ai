from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import models
from app.auth import require_parent, require_student
from app.database import get_db
from app.progress import build_progress
from app.schemas import StudentProgress

router = APIRouter(prefix="/api", tags=["Progress"])


@router.get("/progress/me", response_model=StudentProgress)
def my_progress(db: Session = Depends(get_db), student: models.User = Depends(require_student)):
    return build_progress(db, student)


@router.get("/parent/children", response_model=list[StudentProgress])
def children_progress(db: Session = Depends(get_db), parent: models.User = Depends(require_parent)):
    # Only children linked to THIS parent are returned (privacy requirement).
    children = (
        db.query(models.User)
        .filter(models.User.parent_id == parent.id, models.User.role == "student")
        .order_by(models.User.full_name)
        .all()
    )
    return [build_progress(db, child) for child in children]
