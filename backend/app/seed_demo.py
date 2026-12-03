"""Create a demo parent + demo student with about a week of quiz history.

Use this for the demo video, so the dashboards already show real progress.

Run from the backend folder (with the venv active):
    python -m app.seed_demo            -> creates the demo accounts (skips if they exist)
    python -m app.seed_demo --reset    -> deletes ONLY the demo student's history and rebuilds it

Run `python -m app.seed` first, so the subjects, topics and questions exist.
"""
import sys
from datetime import datetime, timedelta, timezone

from app import models
from app.database import Base, SessionLocal, engine
from app.security import hash_password

PARENT = {"username": "demo_parent", "full_name": "Mrs. Ayesha Malik", "password": "parent123"}
STUDENT = {"username": "demo_student", "full_name": "Zara Malik", "password": "student123"}

# The story the dashboards will tell: (days ago, topic title, how many correct out of 5)
#   Fractions: 40% -> 60% -> 100%   (improving, now mastered)
#   Nouns:     80%                  (mastered)
#   Decimals:  60%                  (practising)
#   Adjectives: 40%                 (needs revision)
HISTORY = [
    (6, "Fractions", 2),
    (5, "Nouns", 4),
    (4, "Fractions", 3),
    (3, "Decimals", 3),
    (2, "Adjectives", 2),
    (1, "Fractions", 5),
]


def utc_now_naive() -> datetime:
    """Current UTC time without timezone info (same style the database uses)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def get_or_create_user(db, data: dict, role: str, parent_id: int | None = None) -> models.User:
    user = db.query(models.User).filter(models.User.username == data["username"]).first()
    if user:
        return user
    user = models.User(
        full_name=data["full_name"],
        username=data["username"],
        password_hash=hash_password(data["password"]),
        role=role,
        parent_id=parent_id,
    )
    db.add(user)
    db.flush()  # gives the user an id
    return user


def delete_history(db, student: models.User) -> None:
    """Remove this student's attempts (and their answers) and AI chats. Nobody else's."""
    attempts = db.query(models.QuizAttempt).filter(models.QuizAttempt.student_id == student.id).all()
    for attempt in attempts:
        db.query(models.AttemptAnswer).filter(models.AttemptAnswer.attempt_id == attempt.id).delete()
        db.delete(attempt)
    db.query(models.AIInteraction).filter(models.AIInteraction.student_id == student.id).delete()
    db.flush()


def add_attempt(db, student: models.User, topic: models.Topic, correct_count: int, when: datetime) -> None:
    """Save one quiz attempt where the first `correct_count` questions are answered correctly."""
    questions = sorted(topic.questions, key=lambda q: q.id)
    attempt = models.QuizAttempt(
        student_id=student.id,
        topic_id=topic.id,
        score=correct_count,
        total=len(questions),
        created_at=when,
    )
    for index, question in enumerate(questions):
        should_be_correct = index < correct_count
        option = next(o for o in question.options if o.is_correct == should_be_correct)
        attempt.answers.append(models.AttemptAnswer(
            question_id=question.id,
            selected_option_id=option.id,
            is_correct=should_be_correct,
        ))
    db.add(attempt)


def seed_demo(reset: bool = False) -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        topics = {t.title: t for t in db.query(models.Topic).all()}
        missing = {title for _, title, _ in HISTORY} - set(topics)
        if missing:
            print(f"Topics not found: {', '.join(sorted(missing))}. Run `python -m app.seed` first.")
            return

        parent = get_or_create_user(db, PARENT, "parent")
        student = get_or_create_user(db, STUDENT, "student", parent_id=parent.id)

        has_history = db.query(models.QuizAttempt).filter(
            models.QuizAttempt.student_id == student.id
        ).first() is not None

        if has_history and not reset:
            print("Demo accounts already have history. Nothing to do. (Use --reset to rebuild it.)")
            db.commit()
            return

        if has_history:
            delete_history(db, student)

        now = utc_now_naive()
        for days_ago, title, correct in HISTORY:
            when = now - timedelta(days=days_ago, hours=1)
            add_attempt(db, student, topics[title], correct, when)

        db.commit()
        print("Done! Demo accounts ready:")
        print(f"  Parent : {PARENT['username']} / {PARENT['password']}  ({PARENT['full_name']})")
        print(f"  Student: {STUDENT['username']} / {STUDENT['password']}  ({STUDENT['full_name']})")
        print(f"  Added {len(HISTORY)} quiz attempts over the last {HISTORY[0][0]} days.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_demo(reset="--reset" in sys.argv)
