"""Rewards (prizes) that parents set up and children spend coins on.

How it works:
  1. A parent creates a reward, e.g. "🍕 Pizza night = 300 coins".
  2. Their child sees it and presses "Request" (only if they have enough coins).
  3. The parent approves or rejects the request.
  4. Coins are taken ONLY when the parent approves: a negative coin_transaction is added.

"Available" coins = balance minus the cost of requests still waiting for approval,
so a child can't request two prizes with the same coins.
No real money, vouchers or shops are involved: a reward is a promise between parent and child.
"""
from sqlalchemy import func
from sqlalchemy.orm import Session

from app import models
from app.coins import coin_balance
from app.timeutil import format_pakistan, pakistan_date, utc_now

MIN_COST = 10
MAX_COST = 5000
EMOJI_CHOICES = ["🎁", "🍕", "🍦", "🎮", "📚", "🎨", "🏞️", "⚽", "🎬", "🧸"]


def pending_cost(db: Session, student_id: int) -> int:
    """Total coin cost of this student's requests that are still waiting for the parent."""
    total = (
        db.query(func.coalesce(func.sum(models.Reward.coin_cost), 0))
        .join(models.Redemption, models.Redemption.reward_id == models.Reward.id)
        .filter(models.Redemption.student_id == student_id, models.Redemption.status == "pending")
        .scalar()
    )
    return int(total)


def available_coins(db: Session, student_id: int) -> int:
    return coin_balance(db, student_id) - pending_cost(db, student_id)


def lock_user(db: Session, user_id: int) -> None:
    """Lock this user's row until commit, so two requests for the same child can't overlap."""
    db.query(models.User).filter(models.User.id == user_id).with_for_update().one()


def reward_out(reward: models.Reward, available: int | None = None) -> dict:
    data = {
        "id": reward.id,
        "title": reward.title,
        "emoji": reward.emoji,
        "coin_cost": reward.coin_cost,
    }
    if available is not None:
        data["can_afford"] = available >= reward.coin_cost
    return data


def redemption_out(r: models.Redemption) -> dict:
    return {
        "id": r.id,
        "student_name": r.student.full_name,
        "reward_title": r.reward.title,
        "reward_emoji": r.reward.emoji,
        "coin_cost": r.reward.coin_cost,
        "status": r.status,
        "created_at": format_pakistan(r.created_at),
        "decided_at": format_pakistan(r.decided_at) if r.decided_at else None,
    }


def approve(db: Session, redemption: models.Redemption) -> None:
    """Approve a request: take the coins (negative transaction) and mark it approved. Caller commits."""
    lock_user(db, redemption.student_id)
    cost = redemption.reward.coin_cost
    if coin_balance(db, redemption.student_id) < cost:
        raise ValueError(f"{redemption.student.full_name} doesn't have enough coins for this reward any more.")
    now = utc_now()
    spend = models.CoinTransaction(
        student_id=redemption.student_id,
        amount=-cost,
        kind="reward",
        reason=f"Reward: {redemption.reward.emoji} {redemption.reward.title}",
        award_day=pakistan_date(now),
        created_at=now,
    )
    db.add(spend)
    db.flush()
    redemption.status = "approved"
    redemption.decided_at = now
    redemption.coin_transaction_id = spend.id
