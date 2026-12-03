from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import models
from app.ai_tutor import ask_ai
from app.auth import require_student
from app.database import get_db
from app.schemas import TutorAnswer, TutorQuestion

router = APIRouter(prefix="/api/tutor", tags=["AI tutor"])

MAX_QUESTION_LENGTH = 500


@router.post("/ask", response_model=TutorAnswer)
def ask_tutor(
    data: TutorQuestion,
    db: Session = Depends(get_db),
    student: models.User = Depends(require_student),
):
    question = data.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Please type a question first.")
    if len(question) > MAX_QUESTION_LENGTH:
        raise HTTPException(status_code=400, detail="Your question is too long. Please make it shorter.")

    lesson = None
    if data.topic_id is not None:
        topic = db.get(models.Topic, data.topic_id)
        if topic:
            lesson = f"{topic.title}\n{topic.lesson_content}"

    answer, used_fallback = ask_ai(question, lesson)

    db.add(models.AIInteraction(
        student_id=student.id,
        topic_id=data.topic_id,
        question=question,
        answer=answer,
        used_fallback=used_fallback,
    ))
    db.commit()

    return {"answer": answer, "used_fallback": used_fallback}
