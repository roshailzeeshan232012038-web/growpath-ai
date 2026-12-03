"""Badges and streaks.

Badge rules (agreed with the supervisor):
  🎉 First Quiz    - finish any quiz
  🔢 Maths Star    - best score of 80% or more in EVERY Maths topic
  📖 English Star  - best score of 80% or more in EVERY English topic
  🔥 3-day streak  - at least one quiz on 3 Pakistan days in a row

A badge is earned once and kept forever (student_badges has one row per student per badge).
The streak is never stored: it is worked out from quiz_attempts each time.
"""
from datetime import date, timedelta

from sqlalchemy.orm import Session

from app import models
from app.timeutil import format_pakistan, pakistan_date, utc_now

STAR_FROM = 80  # percent
STREAK_DAYS = 3

# code, name, emoji, how to earn it, display order
BADGES = [
    ("first_quiz", "First Quiz", "🎉", "Finish your first quiz.", 1),
    ("maths_star", "Maths Star", "🔢", "Score 80% or more in every Maths topic.", 2),
    ("english_star", "English Star", "📖", "Score 80% or more in every English topic.", 3),
    ("streak_3", "3-day streak", "🔥", "Do at least one quiz on 3 days in a row.", 4),
]


def ensure_badges(db: Session) -> None:
    """Make sure the 4 badges exist in the badges table (safe to run many times)."""
    existing = {b.code: b for b in db.query(models.Badge).all()}
    for code, name, emoji, description, order in BADGES:
        badge = existing.get(code)
        if badge is None:
            db.add(models.Badge(code=code, name=name, emoji=emoji, description=description, sort_order=order))
        else:  # keep the wording up to date
            badge.name, badge.emoji, badge.description, badge.sort_order = name, emoji, description, order
    db.commit()


# ---------- Streak ----------

def quiz_days(db: Session, student_id: int) -> set[date]:
    """All the Pakistan calendar days on which the student finished at least one quiz."""
    times = db.query(models.QuizAttempt.created_at).filter(models.QuizAttempt.student_id == student_id).all()
    return {pakistan_date(t[0]) for t in times if t[0] is not None}


def streak_ending_on(days: set[date], last_day: date) -> int:
    """How many days in a row, counting back from last_day, have a quiz."""
    count = 0
    day = last_day
    while day in days:
        count += 1
        day -= timedelta(days=1)
    return count


def current_streak(db: Session, student_id: int) -> int:
    """The streak shown on the dashboard.

    It counts today if the student has done a quiz today. If not, a streak that reached
    yesterday is still alive (they still have the rest of today to keep it going).
    """
    days = quiz_days(db, student_id)
    today = pakistan_date(utc_now())
    if today in days:
        return streak_ending_on(days, today)
    return streak_ending_on(days, today - timedelta(days=1))


# ---------- Badge rules ----------

def _subject_star(db: Session, student_id: int, subject_name: str) -> bool:
    """True if the student's best score is at least 80% in every topic of this subject."""
    topics = (
        db.query(models.Topic).join(models.Subject).filter(models.Subject.name == subject_name).all()
    )
    if not topics:
        return False
    for topic in topics:
        attempts = db.query(models.QuizAttempt).filter_by(student_id=student_id, topic_id=topic.id).all()
        best = max((round(a.score * 100 / a.total) for a in attempts if a.total), default=None)
        if best is None or best < STAR_FROM:
            return False
    return True


def award_badges(db: Session, student: models.User, attempt: models.QuizAttempt) -> list[dict]:
    """Check the badge rules after a quiz attempt and save any NEW badges.

    Like award_coins, this does not commit: the attempt, its coins and its badges are saved together.
    Returns the badges that were unlocked by this attempt (usually none).
    """
    ensure_badges_in_session(db)
    owned = {
        row.badge.code
        for row in db.query(models.StudentBadge).filter_by(student_id=student.id).all()
    }

    earned_now = []
    rules = {
        "first_quiz": lambda: True,  # this attempt is a finished quiz
        "maths_star": lambda: _subject_star(db, student.id, "Maths"),
        "english_star": lambda: _subject_star(db, student.id, "English"),
        "streak_3": lambda: streak_ending_on(
            quiz_days(db, student.id), pakistan_date(attempt.created_at)
        ) >= STREAK_DAYS,
    }
    badges = {b.code: b for b in db.query(models.Badge).all()}
    for code, rule in rules.items():
        if code in owned or code not in badges:
            continue
        if rule():
            db.add(models.StudentBadge(student_id=student.id, badge_id=badges[code].id, earned_at=attempt.created_at))
            earned_now.append(badge_out(badges[code]))
    db.flush()
    return earned_now


def ensure_badges_in_session(db: Session) -> None:
    """Add any missing badge rows without committing (used inside the quiz transaction)."""
    if db.query(models.Badge).count() >= len(BADGES):
        return
    existing = {b.code for b in db.query(models.Badge).all()}
    for code, name, emoji, description, order in BADGES:
        if code not in existing:
            db.add(models.Badge(code=code, name=name, emoji=emoji, description=description, sort_order=order))
    db.flush()


def badge_out(badge: models.Badge, earned_at=None) -> dict:
    return {
        "code": badge.code,
        "name": badge.name,
        "emoji": badge.emoji,
        "description": badge.description,
        "earned": earned_at is not None,
        "earned_at": format_pakistan(earned_at) if earned_at else None,
    }


def badge_shelf(db: Session, student_id: int) -> list[dict]:
    """Every badge, in order, marked earned or locked, for the dashboard shelf."""
    earned = {
        row.badge_id: row.earned_at
        for row in db.query(models.StudentBadge).filter_by(student_id=student_id).all()
    }
    badges = db.query(models.Badge).order_by(models.Badge.sort_order).all()
    return [badge_out(b, earned.get(b.id)) for b in badges]
