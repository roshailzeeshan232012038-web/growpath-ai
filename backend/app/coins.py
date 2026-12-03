"""Coin rules: how many coins a student earns for a quiz attempt.

Rules (agreed with the supervisor):
  * First completion of a topic:        +10 coins
  * ...and a score of 80% or more then:  +5 bonus
  * A retake that beats your best score: +5 improvement bonus, once per topic per day
  * At most 50 coins can be earned per day (Pakistan time)

The balance is never stored as a number. It is always the SUM of the student's
coin_transactions, so it can never get out of step with the history.
"""
from sqlalchemy import func
from sqlalchemy.orm import Session

from app import models
from app.timeutil import pakistan_date, pakistan_day_bounds_utc

FIRST_COMPLETION_COINS = 10
GREAT_SCORE_COINS = 5
GREAT_SCORE_FROM = 80  # percent
IMPROVEMENT_COINS = 5
DAILY_CAP = 50

CAP_MESSAGE = "You've reached today's 50-coin limit. Come back tomorrow for more coins! 🌙"


def coin_balance(db: Session, student_id: int) -> int:
    total = db.query(func.coalesce(func.sum(models.CoinTransaction.amount), 0)).filter(
        models.CoinTransaction.student_id == student_id
    ).scalar()
    return int(total)


def coins_earned_on(db: Session, student_id: int, day) -> int:
    """Coins EARNED (positive amounts only) on one Pakistan calendar day."""
    start, end = pakistan_day_bounds_utc(day)
    total = db.query(func.coalesce(func.sum(models.CoinTransaction.amount), 0)).filter(
        models.CoinTransaction.student_id == student_id,
        models.CoinTransaction.amount > 0,
        models.CoinTransaction.created_at >= start,
        models.CoinTransaction.created_at < end,
    ).scalar()
    return int(total)


def _percent(attempt: models.QuizAttempt) -> int:
    return round(attempt.score * 100 / attempt.total) if attempt.total else 0


def award_coins(db: Session, student: models.User, attempt: models.QuizAttempt) -> dict:
    """Work out and save the coins for one quiz attempt.

    The attempt must already be added and flushed (so it has an id and created_at).
    This function does NOT commit: the caller commits the attempt and the coins together,
    so either both are saved or neither is.
    """
    # Lock this student's row until the commit. If two submits arrive at the same moment
    # (e.g. a double-click), the second one waits for the first to finish, then sees its coins.
    db.query(models.User).filter(models.User.id == student.id).with_for_update().one()

    day = pakistan_date(attempt.created_at)
    percentage = _percent(attempt)

    earlier = (
        db.query(models.QuizAttempt)
        .filter(
            models.QuizAttempt.student_id == student.id,
            models.QuizAttempt.topic_id == attempt.topic_id,
            models.QuizAttempt.id != attempt.id,
            models.QuizAttempt.created_at <= attempt.created_at,
        )
        .all()
    )

    # 1. Which coins has the student deserved, before the daily cap?
    deserved = []  # (kind, amount, label)
    if not earlier:
        deserved.append(("first_completion", FIRST_COMPLETION_COINS, "First completion"))
        if percentage >= GREAT_SCORE_FROM:
            deserved.append(("great_score", GREAT_SCORE_COINS, "Great score (80% or more)"))
    else:
        best_before = max(_percent(a) for a in earlier)
        if percentage > best_before:
            start, end = pakistan_day_bounds_utc(day)
            already_today = db.query(models.CoinTransaction).filter(
                models.CoinTransaction.student_id == student.id,
                models.CoinTransaction.topic_id == attempt.topic_id,
                models.CoinTransaction.kind == "improvement",
                models.CoinTransaction.created_at >= start,
                models.CoinTransaction.created_at < end,
            ).first()
            if not already_today:
                deserved.append(("improvement", IMPROVEMENT_COINS, "Beat your best score"))

    # 2. Apply the daily cap
    room = max(DAILY_CAP - coins_earned_on(db, student.id, day), 0)
    reasons = []
    cap_reached = False
    for kind, amount, label in deserved:
        given = min(amount, room)
        if given < amount:
            cap_reached = True
        if given <= 0:
            continue
        room -= given
        db.add(models.CoinTransaction(
            student_id=student.id,
            amount=given,
            kind=kind,
            reason=f"{label} · {attempt_topic_title(db, attempt)}",
            topic_id=attempt.topic_id,
            attempt_id=attempt.id,
            award_day=day,
            created_at=attempt.created_at,
        ))
        reasons.append({"amount": given, "label": label})

    db.flush()  # so the new balance below includes these coins
    return {
        "coins_earned": sum(r["amount"] for r in reasons),
        "coin_reasons": reasons,
        "new_balance": coin_balance(db, student.id),
        "coin_message": CAP_MESSAGE if cap_reached else None,
    }


def attempt_topic_title(db: Session, attempt: models.QuizAttempt) -> str:
    topic = db.get(models.Topic, attempt.topic_id)
    return topic.title if topic else "quiz"
