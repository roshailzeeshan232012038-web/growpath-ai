from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Index, Integer, String, Text, UniqueConstraint, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.timeutil import utc_now


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(100))
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20))  # "student" or "parent"
    parent_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)


class Subject(Base):
    __tablename__ = "subjects"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)

    topics: Mapped[list["Topic"]] = relationship(back_populates="subject")


class Topic(Base):
    __tablename__ = "topics"

    id: Mapped[int] = mapped_column(primary_key=True)
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"))
    title: Mapped[str] = mapped_column(String(100))
    lesson_content: Mapped[str] = mapped_column(Text)
    order_number: Mapped[int] = mapped_column(Integer, default=1)

    subject: Mapped["Subject"] = relationship(back_populates="topics")
    questions: Mapped[list["Question"]] = relationship(back_populates="topic")


class Question(Base):
    __tablename__ = "questions"

    id: Mapped[int] = mapped_column(primary_key=True)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id"))
    text: Mapped[str] = mapped_column(Text)
    explanation: Mapped[str] = mapped_column(Text)

    topic: Mapped["Topic"] = relationship(back_populates="questions")
    options: Mapped[list["Option"]] = relationship(back_populates="question")


class Option(Base):
    __tablename__ = "options"

    id: Mapped[int] = mapped_column(primary_key=True)
    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id"))
    text: Mapped[str] = mapped_column(String(255))
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False)

    question: Mapped["Question"] = relationship(back_populates="options")


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id"))
    score: Mapped[int] = mapped_column(Integer)
    total: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now, server_default=func.now())

    answers: Mapped[list["AttemptAnswer"]] = relationship(back_populates="attempt")


class AttemptAnswer(Base):
    __tablename__ = "attempt_answers"

    id: Mapped[int] = mapped_column(primary_key=True)
    attempt_id: Mapped[int] = mapped_column(ForeignKey("quiz_attempts.id"))
    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id"))
    selected_option_id: Mapped[int] = mapped_column(ForeignKey("options.id"))
    is_correct: Mapped[bool] = mapped_column(Boolean)

    attempt: Mapped["QuizAttempt"] = relationship(back_populates="answers")


class AIInteraction(Base):
    __tablename__ = "ai_interactions"

    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    topic_id: Mapped[int | None] = mapped_column(ForeignKey("topics.id"), nullable=True)
    question: Mapped[str] = mapped_column(Text)
    answer: Mapped[str] = mapped_column(Text)
    used_fallback: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class CoinTransaction(Base):
    """One coin event. Positive = coins earned, negative = coins spent (rewards, later).

    The student's balance is the SUM of their amounts. It is never stored as a single number,
    so it can always be explained and can never drift out of step with the history.
    """
    __tablename__ = "coin_transactions"

    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    amount: Mapped[int] = mapped_column(Integer)
    kind: Mapped[str] = mapped_column(String(30))   # "first_completion", "great_score", "improvement"
    reason: Mapped[str] = mapped_column(String(150))  # text shown to the student
    topic_id: Mapped[int | None] = mapped_column(ForeignKey("topics.id"), nullable=True)
    attempt_id: Mapped[int | None] = mapped_column(ForeignKey("quiz_attempts.id"), nullable=True)
    award_day: Mapped[date] = mapped_column(Date)    # the day in Pakistan time
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)

    # Safety net in the database itself: the same bonus can never be saved twice.
    __table_args__ = (
        # first-completion and great-score bonuses: once per student per topic, ever
        Index("uq_coin_first_completion", "student_id", "topic_id", unique=True,
              postgresql_where=text("kind = 'first_completion'"), sqlite_where=text("kind = 'first_completion'")),
        Index("uq_coin_great_score", "student_id", "topic_id", unique=True,
              postgresql_where=text("kind = 'great_score'"), sqlite_where=text("kind = 'great_score'")),
        # improvement bonus: once per student per topic per Pakistan day
        Index("uq_coin_improvement_day", "student_id", "topic_id", "award_day", unique=True,
              postgresql_where=text("kind = 'improvement'"), sqlite_where=text("kind = 'improvement'")),
    )


class Badge(Base):
    """A badge that can be earned (the 4 rows are created automatically at startup)."""
    __tablename__ = "badges"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(30), unique=True)  # e.g. "maths_star", used by the rules
    name: Mapped[str] = mapped_column(String(50))
    emoji: Mapped[str] = mapped_column(String(10))
    description: Mapped[str] = mapped_column(String(150))       # how to earn it
    sort_order: Mapped[int] = mapped_column(Integer, default=1)


class StudentBadge(Base):
    """A badge a student has earned. One row per student per badge."""
    __tablename__ = "student_badges"

    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    badge_id: Mapped[int] = mapped_column(ForeignKey("badges.id"))
    earned_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)

    badge: Mapped["Badge"] = relationship()

    # The database itself refuses to give the same badge twice
    __table_args__ = (UniqueConstraint("student_id", "badge_id", name="uq_student_badge"),)


class Reward(Base):
    """A prize a parent sets up, e.g. "🍕 Pizza night" for 300 coins. No real money is involved."""
    __tablename__ = "rewards"

    id: Mapped[int] = mapped_column(primary_key=True)
    parent_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    title: Mapped[str] = mapped_column(String(60))
    emoji: Mapped[str] = mapped_column(String(10), default="🎁")
    coin_cost: Mapped[int] = mapped_column(Integer)
    active: Mapped[bool] = mapped_column(Boolean, default=True)  # False = removed by the parent
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)


class Redemption(Base):
    """A child's request to swap coins for a reward. Status: pending, approved or rejected."""
    __tablename__ = "redemptions"

    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    reward_id: Mapped[int] = mapped_column(ForeignKey("rewards.id"))
    status: Mapped[str] = mapped_column(String(20), default="pending")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    # The negative coin transaction created when the parent approved
    coin_transaction_id: Mapped[int | None] = mapped_column(ForeignKey("coin_transactions.id"), nullable=True)

    student: Mapped["User"] = relationship()
    reward: Mapped["Reward"] = relationship()
