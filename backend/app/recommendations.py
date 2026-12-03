"""Rule-based recommendation engine.

Turns quiz scores into simple, explainable next steps for the student.
"""
from sqlalchemy.orm import Session

from app import models

REVISE_BELOW = 50    # under 50%  -> revise the lesson
MASTERED_FROM = 80   # 80% or more -> topic mastered


def status_for(percentage: int | None) -> str:
    """Turn a best score into a simple status label."""
    if percentage is None:
        return "not_started"
    if percentage < REVISE_BELOW:
        return "needs_revision"
    if percentage < MASTERED_FROM:
        return "practising"
    return "mastered"


def next_topic_after(db: Session, topic: models.Topic) -> models.Topic | None:
    """The next topic in the same subject, by order number."""
    return (
        db.query(models.Topic)
        .filter(
            models.Topic.subject_id == topic.subject_id,
            models.Topic.order_number > topic.order_number,
        )
        .order_by(models.Topic.order_number)
        .first()
    )


def recommend_after_quiz(db: Session, topic: models.Topic, percentage: int) -> dict:
    """The recommendation shown straight after a quiz."""
    if percentage < REVISE_BELOW:
        return {
            "type": "revise",
            "message": f"Let's read the {topic.title} lesson again, then try the quiz once more. You can do it!",
            "topic_id": topic.id,
            "topic_title": topic.title,
        }
    if percentage < MASTERED_FROM:
        return {
            "type": "practise",
            "message": f"Good effort! Look at the explanations below and practise {topic.title} again to get even better.",
            "topic_id": topic.id,
            "topic_title": topic.title,
        }

    following = next_topic_after(db, topic)
    if following:
        return {
            "type": "next_topic",
            "message": f"Excellent work! You are ready for the next topic: {following.title}.",
            "topic_id": following.id,
            "topic_title": following.title,
        }
    return {
        "type": "all_done",
        "message": f"Amazing! You have finished all {topic.subject.name} topics. Try another subject!",
        "topic_id": None,
        "topic_title": None,
    }


def recommend_overall(topic_progress: list[dict]) -> list[dict]:
    """Up to three next steps for the dashboard, most urgent first."""
    priority = {"needs_revision": 0, "practising": 1, "not_started": 2}
    messages = {
        "needs_revision": "Revise {title}: read the lesson again and retry the quiz.",
        "practising": "Practise {title} again to reach 80% and master it.",
        "not_started": "Start a new topic: {title}.",
    }
    types = {"needs_revision": "revise", "practising": "practise", "not_started": "start"}

    pending = [t for t in topic_progress if t["status"] in priority]
    pending.sort(key=lambda t: priority[t["status"]])

    recommendations = [
        {
            "type": types[t["status"]],
            "message": messages[t["status"]].format(title=t["topic_title"]),
            "topic_id": t["topic_id"],
            "topic_title": t["topic_title"],
        }
        for t in pending[:3]
    ]
    if not recommendations:
        recommendations.append({
            "type": "all_done",
            "message": "You have mastered every topic. Fantastic work!",
            "topic_id": None,
            "topic_title": None,
        })
    return recommendations
