from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models
from app.database import get_db
from app.security import hash_password, password_too_long

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


class RegisterRequest(BaseModel):
    full_name: str
    username: str
    password: str
    role: Literal["student", "parent"]
    parent_username: str | None = None  # only needed for students


def bad_request(message: str):
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    """Create a new parent or student account. Students must link to a parent."""
    full_name = data.full_name.strip()
    username = data.username.strip()

    # 1. Check the basic fields
    if len(full_name) < 2:
        bad_request("Please enter your full name.")
    if len(username) < 3:
        bad_request("Username must be at least 3 characters.")
    if len(data.password) < 6:
        bad_request("Password must be at least 6 characters.")
    if password_too_long(data.password):
        bad_request("Password is too long. Please use 72 characters or fewer.")

    # 2. Username must not be taken
    taken = db.scalar(select(models.User).where(models.User.username == username))
    if taken:
        bad_request("That username is already taken. Please choose another.")

    # 3. Students must link to an existing parent account
    parent_id = None
    if data.role == "student":
        parent_username = (data.parent_username or "").strip()
        if not parent_username:
            bad_request("Please enter your parent's username.")
        parent = db.scalar(
            select(models.User).where(
                models.User.username == parent_username,
                models.User.role == "parent",
            )
        )
        if parent is None:
            bad_request("No parent account found with that username. Ask your parent to register first.")
        parent_id = parent.id

    # 4. Save the new user with a hashed password
    user = models.User(
        full_name=full_name,
        username=username,
        password_hash=hash_password(data.password),
        role=data.role,
        parent_id=parent_id,
    )
    db.add(user)
    db.commit()

    return {"message": "Account created! Taking you to the login page...", "username": username, "role": data.role}
