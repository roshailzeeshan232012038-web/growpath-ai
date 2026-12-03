"""Builds a student's progress summary (used by both student and parent views)."""
from sqlalchemy.orm import Session

from app import models
from app.badges import badge_shelf, current_streak
from app.coins import coin_balance
from app.recommendations import recommend_overall, status_for
from app.timeutil import format_pakistan


def percent(score: int, total: int) -> int:
    return round(score * 100 / total) if total else 0


def build_progress(db: Session, student: models.User) -> dict:
    topics = (
        db.query(models.Topic)
        .join(models.Subject)
        .order_by(models.Subject.name, models.Topic.order_number)
        .all()
    )
    attempts = (
        db.query(models.QuizAttempt)
        .filter(models.QuizAttempt.student_id == student.id)
        .order_by(models.QuizAttempt.created_at.desc(), models.QuizAttempt.id.desc())
        .all()
    )

    topic_rows = []
    for topic in topics:
        topic_attempts = [a for a in attempts if a.topic_id == topic.id]
        scores = [percent(a.score, a.total) for a in topic_attempts]
        best = max(scores) if scores else None
        topic_rows.append({
            "topic_id": topic.id,
            "topic_title": topic.title,
            "subject_name": topic.subject.name,
            "attempts": len(topic_attempts),
            "best_percentage": best,
            "last_percentage": scores[0] if scores else None,  # newest first
            "status": status_for(best),
        })

    topics_by_id = {t.id: t for t in topics}
    recent = []
    for a in attempts[:5]:
        topic = topics_by_id.get(a.topic_id)
        recent.append({
            "topic_title": topic.title if topic else "Unknown",
            "subject_name": topic.subject.name if topic else "",
            "score": a.score,
            "total": a.total,
            "percentage": percent(a.score, a.total),
            "created_at": format_pakistan(a.created_at),  # shown in Pakistan time
        })

    all_scores = [percent(a.score, a.total) for a in attempts]
    return {
        "student_id": student.id,
        "student_name": student.full_name,
        "average_percentage": round(sum(all_scores) / len(all_scores)) if all_scores else None,
        "topics_mastered": sum(1 for t in topic_rows if t["status"] == "mastered"),
        "topics_total": len(topic_rows),
        "topics": topic_rows,
        "recent_attempts": recent,
        "recommendations": recommend_overall(topic_rows),
        "coin_balance": coin_balance(db, student.id),
        "streak": current_streak(db, student.id),
        "earned_badges": [b for b in badge_shelf(db, student.id) if b["earned"]],
    }
