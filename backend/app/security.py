import bcrypt


def hash_password(plain_password: str) -> str:
    """Turn a password into a one-way hash before storing it."""
    hashed = bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt())
    return hashed.decode("utf-8")


def verify_password(plain_password: str, stored_hash: str) -> bool:
    """Check a typed password against the stored hash."""
    return bcrypt.checkpw(plain_password.encode("utf-8"), stored_hash.encode("utf-8"))