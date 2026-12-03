from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import models
from app.auth import require_student
from app.database import get_db
from app.progress import percent
from app.recommendations import recommend_after_quiz
from app.routers.content import get_topic_or_404
from app.schemas import QuizResult, QuizSubmission

router = APIRouter(prefix="/api", tags=["Quiz"])


@router.post("/topics/{topic_id}/submit", response_model=QuizResult)
def submit_quiz(
    topic_id: int,
    submission: QuizSubmission,
    db: Session = Depends(get_db),
    student: models.User = Depends(require_student),
):
    topic = get_topic_or_404(db, topic_id)
    questions = {q.id: q for q in topic.questions}
    chosen = {a.question_id: a.option_id for a in submission.answers}

    if set(chosen) != set(questions):
        raise HTTPException(status_code=400, detail="Please answer every question before submitting.")

    attempt = models.QuizAttempt(student_id=student.id, topic_id=topic.id, score=0, total=len(questions))
    db.add(attempt)

    results = []
    score = 0
    for question in topic.questions:
        option_ids = {o.id for o in question.options}
        selected_id = chosen[question.id]
        if selected_id not in option_ids:
            raise HTTPException(status_code=400, detail="An answer does not belong to its question.")

        correct = next(o for o in question.options if o.is_correct)
        is_correct = selected_id == correct.id
        score += int(is_correct)

        attempt.answers.append(models.AttemptAnswer(
            question_id=question.id,
            selected_option_id=selected_id,
            is_correct=is_correct,
        ))
        results.append({
            "question_id": question.id,
            "question_text": question.text,
            "selected_option_id": selected_id,
            "correct_option_id": correct.id,
            "is_correct": is_correct,
            "explanation": question.explanation,
        })

    attempt.score = score
    db.commit()

    percentage = percent(score, len(questions))
    return {
        "attempt_id": attempt.id,
        "score": score,
        "total": len(questions),
        "percentage": percentage,
        "results": results,
        "recommendation": recommend_after_quiz(db, topic, percentage),
    }
