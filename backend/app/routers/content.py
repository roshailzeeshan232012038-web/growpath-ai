from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import models
from app.auth import get_current_user
from app.database import get_db
from app.schemas import QuizOut, SubjectOut, TopicDetail

router = APIRouter(prefix="/api", tags=["Learning content"])


def get_topic_or_404(db: Session, topic_id: int) -> models.Topic:
    topic = db.get(models.Topic, topic_id)
    if topic is None:
        raise HTTPException(status_code=404, detail="Topic not found.")
    return topic


@router.get("/subjects", response_model=list[SubjectOut])
def list_subjects(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    subjects = db.query(models.Subject).order_by(models.Subject.name).all()
    for subject in subjects:
        subject.topics.sort(key=lambda t: t.order_number)
    return subjects


@router.get("/topics/{topic_id}", response_model=TopicDetail)
def get_topic(topic_id: int, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    topic = get_topic_or_404(db, topic_id)
    return TopicDetail(
        id=topic.id,
        title=topic.title,
        lesson_content=topic.lesson_content,
        subject_id=topic.subject_id,
        subject_name=topic.subject.name,
    )


@router.get("/topics/{topic_id}/quiz", response_model=QuizOut)
def get_quiz(topic_id: int, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    topic = get_topic_or_404(db, topic_id)
    # QuestionOut/OptionOut have no "is_correct" field, so answers are never sent to the browser.
    return QuizOut(topic_id=topic.id, topic_title=topic.title, questions=topic.questions)
