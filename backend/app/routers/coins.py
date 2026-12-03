from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import models
from app.auth import require_student
from app.coins import DAILY_CAP, coin_balance, coins_earned_on
from app.database import get_db
from app.schemas import CoinSummary
from app.timeutil import format_pakistan, pakistan_date, utc_now

router = APIRouter(prefix="/api/coins", tags=["Coins"])


@router.get("/me", response_model=CoinSummary)
def my_coins(db: Session = Depends(get_db), student: models.User = Depends(require_student)):
    """The logged-in student's coin balance, today's progress towards the cap, and the last 10 coin events."""
    recent = (
        db.query(models.CoinTransaction)
        .filter(models.CoinTransaction.student_id == student.id)
        .order_by(models.CoinTransaction.created_at.desc(), models.CoinTransaction.id.desc())
        .limit(10)
        .all()
    )
    return {
        "balance": coin_balance(db, student.id),
        "earned_today": coins_earned_on(db, student.id, pakistan_date(utc_now())),
        "daily_cap": DAILY_CAP,
        "history": [
            {"amount": t.amount, "reason": t.reason, "created_at": format_pakistan(t.created_at)}
            for t in recent
        ],
    }
