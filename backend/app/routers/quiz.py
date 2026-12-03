from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models
from app.auth import require_student
from app.badges import award_badges, current_streak
from app.coins import award_coins
from app.database import get_db
from app.progress import build_progress, percent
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
    db.flush()  # gives the attempt its id and time, but nothing is final until commit

    # Coins are worked out and saved in the SAME database transaction as the attempt:
    # either the attempt and its coins are both saved, or neither is.
    try:
        coins = award_coins(db, student, attempt)
        new_badges = award_badges(db, student, attempt)
        db.commit()
    except IntegrityError:
        # The database refused a duplicate bonus (e.g. the same quiz submitted twice at once)
        db.rollback()
        raise HTTPException(status_code=409, detail="This quiz was already submitted. Please go back and try again.")

    percentage = percent(score, len(questions))

    # Smart feedback: look at the student's whole history (including this attempt)
    # and sort the topics they have tried into "strong" and "needs practice".
    progress = build_progress(db, student)
    tried = [t for t in progress["topics"] if t["best_percentage"] is not None]
    strong = [t for t in tried if t["status"] == "mastered"]
    weak = sorted(
        (t for t in tried if t["status"] in ("needs_revision", "practising")),
        key=lambda t: t["best_percentage"],  # weakest first
    )

    return {
        "attempt_id": attempt.id,
        "score": score,
        "total": len(questions),
        "percentage": percentage,
        "results": results,
        "recommendation": recommend_after_quiz(db, topic, percentage),
        "strong_topics": strong,
        "weak_topics": weak,
        "practice": progress["recommendations"],
        **coins,  # coins_earned, coin_reasons, new_balance, coin_message
        "new_badges": new_badges,
        "streak": current_streak(db, student.id),
    }
