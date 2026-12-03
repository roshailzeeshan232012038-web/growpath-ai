from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app import models
from app.auth import require_parent, require_student
from app.coins import coin_balance
from app.database import get_db
from app.rewards import (
    EMOJI_CHOICES, MAX_COST, MIN_COST, approve, available_coins, lock_user, pending_cost,
    redemption_out, reward_out,
)
from app.schemas import ParentRewardsOut, RedemptionOut, RewardOut, StudentRewardsOut
from app.timeutil import utc_now

router = APIRouter(prefix="/api", tags=["Rewards"])


class RewardIn(BaseModel):
    title: str
    emoji: str = "🎁"
    coin_cost: int


def bad_request(message: str):
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)


def my_children_ids(db: Session, parent: models.User) -> list[int]:
    return [c.id for c in db.query(models.User).filter_by(parent_id=parent.id, role="student")]


# ---------------- Parent ----------------

@router.get("/parent/rewards", response_model=ParentRewardsOut)
def parent_rewards(db: Session = Depends(get_db), parent: models.User = Depends(require_parent)):
    """This parent's rewards and all requests from their children (waiting ones first)."""
    rewards = (
        db.query(models.Reward).filter_by(parent_id=parent.id, active=True)
        .order_by(models.Reward.coin_cost).all()
    )
    requests = (
        db.query(models.Redemption)
        .filter(models.Redemption.student_id.in_(my_children_ids(db, parent)))
        .order_by((models.Redemption.status != "pending"), models.Redemption.created_at.desc())
        .limit(20).all()
    )
    return {
        "rewards": [reward_out(r) for r in rewards],
        "requests": [redemption_out(r) for r in requests],
        "emoji_choices": EMOJI_CHOICES,
    }


@router.post("/parent/rewards", response_model=RewardOut, status_code=201)
def create_reward(data: RewardIn, db: Session = Depends(get_db), parent: models.User = Depends(require_parent)):
    title = data.title.strip()
    if len(title) < 2:
        bad_request("Please give the reward a name.")
    if len(title) > 60:
        bad_request("Please keep the reward name under 60 characters.")
    if data.emoji not in EMOJI_CHOICES:
        bad_request("Please choose one of the emojis.")
    if not MIN_COST <= data.coin_cost <= MAX_COST:
        bad_request(f"The coin cost must be between {MIN_COST} and {MAX_COST}.")
    reward = models.Reward(parent_id=parent.id, title=title, emoji=data.emoji, coin_cost=data.coin_cost)
    db.add(reward)
    db.commit()
    return reward_out(reward)


@router.delete("/parent/rewards/{reward_id}", status_code=204)
def remove_reward(reward_id: int, db: Session = Depends(get_db), parent: models.User = Depends(require_parent)):
    """Hide a reward. It is kept in the database so old requests still make sense."""
    reward = db.get(models.Reward, reward_id)
    if reward is None or reward.parent_id != parent.id:
        raise HTTPException(status_code=404, detail="Reward not found.")
    pending = db.query(models.Redemption).filter_by(reward_id=reward.id, status="pending").count()
    if pending:
        bad_request("Please approve or reject the waiting request for this reward first.")
    reward.active = False
    db.commit()


def get_child_request(db: Session, parent: models.User, redemption_id: int) -> models.Redemption:
    redemption = db.get(models.Redemption, redemption_id)
    # A parent can only decide on requests from THEIR OWN children
    if redemption is None or redemption.student.parent_id != parent.id:
        raise HTTPException(status_code=404, detail="Request not found.")
    if redemption.status != "pending":
        bad_request("This request has already been answered.")
    return redemption


@router.post("/parent/redemptions/{redemption_id}/approve", response_model=RedemptionOut)
def approve_request(redemption_id: int, db: Session = Depends(get_db), parent: models.User = Depends(require_parent)):
    redemption = get_child_request(db, parent, redemption_id)
    try:
        approve(db, redemption)
    except ValueError as error:
        db.rollback()
        bad_request(str(error))
    db.commit()
    return redemption_out(redemption)


@router.post("/parent/redemptions/{redemption_id}/reject", response_model=RedemptionOut)
def reject_request(redemption_id: int, db: Session = Depends(get_db), parent: models.User = Depends(require_parent)):
    redemption = get_child_request(db, parent, redemption_id)
    redemption.status = "rejected"
    redemption.decided_at = utc_now()
    db.commit()
    return redemption_out(redemption)


# ---------------- Student ----------------

@router.get("/rewards", response_model=StudentRewardsOut)
def student_rewards(db: Session = Depends(get_db), student: models.User = Depends(require_student)):
    """The rewards the student's parent has set up, and the student's own requests."""
    available = available_coins(db, student.id)
    rewards = (
        db.query(models.Reward).filter_by(parent_id=student.parent_id, active=True)
        .order_by(models.Reward.coin_cost).all()
    ) if student.parent_id else []
    requests = (
        db.query(models.Redemption).filter_by(student_id=student.id)
        .order_by(models.Redemption.created_at.desc()).limit(10).all()
    )
    return {
        "balance": coin_balance(db, student.id),
        "waiting": pending_cost(db, student.id),
        "available": available,
        "rewards": [reward_out(r, available) for r in rewards],
        "requests": [redemption_out(r) for r in requests],
    }


@router.post("/rewards/{reward_id}/request", response_model=RedemptionOut, status_code=201)
def request_reward(reward_id: int, db: Session = Depends(get_db), student: models.User = Depends(require_student)):
    reward = db.get(models.Reward, reward_id)
    if reward is None or not reward.active or reward.parent_id != student.parent_id:
        raise HTTPException(status_code=404, detail="Reward not found.")
    lock_user(db, student.id)  # stops two quick clicks from both getting through
    if available_coins(db, student.id) < reward.coin_cost:
        bad_request("You don't have enough coins for this reward yet. Keep doing quizzes! 💪")
    redemption = models.Redemption(student_id=student.id, reward_id=reward.id, status="pending")
    db.add(redemption)
    db.commit()
    return redemption_out(redemption)
