"""Create the demo parent and student, with about a week of quiz history.

Run from the backend folder (with the venv active):

    python -m app.seed_demo            # create the demo accounts (skips if they already exist)
    python -m app.seed_demo --reset    # delete the demo accounts and create them again, fresh

Run "python -m app.seed" first: this script needs the subjects, topics and questions.
Only the two demo accounts are ever touched. Other users are never changed.
"""
import sys
from datetime import datetime, timedelta, timezone

from app import models
from app.badges import award_badges, ensure_badges
from app.coins import award_coins, coin_balance
from app.database import Base, SessionLocal, engine
from app.security import hash_password

PARENT = {"username": "demo_parent", "full_name": "Mrs. Fatima Raza", "password": "parent123"}
STUDENT = {"username": "sara", "full_name": "Sara Raza", "password": "sara123"}

# The quiz history to create: (days ago, topic title, number of correct answers out of 5).
# It tells a story for the demo:
#   Fractions: 3/5, then improves to 5/5 -> mastered (shows improvement)
#   Nouns: 4/5 -> mastered
#   Adjectives: 3/5 -> still practising
#   Decimals: 2/5 -> needs revision (so the dashboard has something to recommend)
# The last three days in a row also give a 3-day streak once streaks are built.
# Rewards the demo parent has set up. Sara starts with 50 coins:
# she can afford the storybook straight away, and has to keep going for the others.
REWARDS = [
    ("📚", "New storybook", 40),
    ("🏞️", "Trip to the park", 100),
    ("🍕", "Pizza night", 300),
]

HISTORY = [
    (6, "Fractions", 3),
    (4, "Nouns", 4),
    (2, "Adjectives", 3),
    (1, "Decimals", 2),
    (0, "Fractions", 5),
]

# Pakistan is UTC+5. 17:00 in Pakistan (after school) = 12:00 UTC.
# The database stores times in UTC, so we save 12:00 UTC.
AFTER_SCHOOL_UTC_HOUR = 12


def utc_time(days_ago: int, minute: int) -> datetime:
    today_utc = datetime.now(timezone.utc).replace(tzinfo=None)
    day = today_utc - timedelta(days=days_ago)
    when = day.replace(hour=AFTER_SCHOOL_UTC_HOUR, minute=minute, second=0, microsecond=0)
    # If the script is run before 17:00 Pakistan time, "today's" quiz would be in the future,
    # so use a time a few minutes ago instead.
    if when > today_utc:
        when = today_utc - timedelta(minutes=5)
    return when


def delete_demo_accounts(db) -> None:
    """Remove the two demo users and everything that belongs to them."""
    student = db.query(models.User).filter_by(username=STUDENT["username"]).first()
    if student:
        # Delete child rows first: redemptions -> coin transactions -> answers -> attempts
        db.query(models.Redemption).filter_by(student_id=student.id).delete()
        db.query(models.CoinTransaction).filter_by(student_id=student.id).delete()
        attempt_ids = [a.id for a in db.query(models.QuizAttempt).filter_by(student_id=student.id)]
        if attempt_ids:
            db.query(models.AttemptAnswer).filter(models.AttemptAnswer.attempt_id.in_(attempt_ids)).delete()
        db.query(models.QuizAttempt).filter_by(student_id=student.id).delete()
        db.query(models.StudentBadge).filter_by(student_id=student.id).delete()
        db.query(models.AIInteraction).filter_by(student_id=student.id).delete()
        db.delete(student)
        db.flush()
    parent = db.query(models.User).filter_by(username=PARENT["username"]).first()
    if parent:
        # Safety: never delete a parent who still has other children linked
        if db.query(models.User).filter_by(parent_id=parent.id).count() == 0:
            reward_ids = [r.id for r in db.query(models.Reward).filter_by(parent_id=parent.id)]
            if reward_ids:
                db.query(models.Redemption).filter(models.Redemption.reward_id.in_(reward_ids)).delete()
            db.query(models.Reward).filter_by(parent_id=parent.id).delete()
            db.delete(parent)
        else:
            print(f"Note: '{PARENT['username']}' still has other children linked, so it was kept.")
    db.commit()


def add_attempt(db, student: models.User, topic: models.Topic, correct_count: int, when: datetime) -> models.QuizAttempt:
    """Save one quiz attempt where the first `correct_count` questions are answered correctly."""
    questions = sorted(topic.questions, key=lambda q: q.id)
    attempt = models.QuizAttempt(
        student_id=student.id,
        topic_id=topic.id,
        score=correct_count,
        total=len(questions),
        created_at=when,
    )
    db.add(attempt)
    for i, question in enumerate(questions):
        right = next(o for o in question.options if o.is_correct)
        wrong = next(o for o in question.options if not o.is_correct)
        chosen = right if i < correct_count else wrong
        attempt.answers.append(models.AttemptAnswer(
            question_id=question.id,
            selected_option_id=chosen.id,
            is_correct=chosen.is_correct,
        ))
    db.flush()
    return attempt


def seed_demo(reset: bool = False) -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if not db.query(models.Topic).first():
            print("No lessons found. Run 'python -m app.seed' first.")
            return

        ensure_badges(db)

        if reset:
            delete_demo_accounts(db)
            print("Old demo accounts removed.")

        taken = db.query(models.User).filter(
            models.User.username.in_([PARENT["username"], STUDENT["username"]])
        ).all()
        if taken:
            names = ", ".join(u.username for u in taken)
            print(f"Demo accounts already exist ({names}). Nothing to do.")
            print("To start fresh, run:  python -m app.seed_demo --reset")
            return

        parent = models.User(
            full_name=PARENT["full_name"],
            username=PARENT["username"],
            password_hash=hash_password(PARENT["password"]),
            role="parent",
        )
        db.add(parent)
        db.flush()  # gives the parent an id

        student = models.User(
            full_name=STUDENT["full_name"],
            username=STUDENT["username"],
            password_hash=hash_password(STUDENT["password"]),
            role="student",
            parent_id=parent.id,
        )
        db.add(student)
        db.flush()

        for emoji, title, cost in REWARDS:
            db.add(models.Reward(parent_id=parent.id, title=title, emoji=emoji, coin_cost=cost))

        topics = {t.title: t for t in db.query(models.Topic).all()}
        for n, (days_ago, title, correct) in enumerate(HISTORY):
            attempt = add_attempt(db, student, topics[title], correct, utc_time(days_ago, minute=n))
            award_coins(db, student, attempt)    # the same coin rules the real app uses
            award_badges(db, student, attempt)   # the same badge rules too

        db.commit()
        print("Done! Demo accounts created:")
        print(f"  Parent : {PARENT['username']} / {PARENT['password']}")
        print(f"  Student: {STUDENT['username']} / {STUDENT['password']}  ({len(HISTORY)} quizzes of history, "
              f"{coin_balance(db, student.id)} coins, "
              f"{db.query(models.StudentBadge).filter_by(student_id=student.id).count()} badges)")
    finally:
        db.close()


if __name__ == "__main__":
    seed_demo(reset="--reset" in sys.argv)
