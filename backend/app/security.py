import bcrypt

# bcrypt can only use the first 72 bytes of a password.
# Longer passwords make bcrypt raise an error, so we check the length first.
MAX_PASSWORD_BYTES = 72


def password_too_long(plain_password: str) -> bool:
    """True if the password is longer than bcrypt can handle."""
    return len(plain_password.encode("utf-8")) > MAX_PASSWORD_BYTES


def hash_password(plain_password: str) -> str:
    """Turn a password into a one-way hash before storing it."""
    hashed = bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt())
    return hashed.decode("utf-8")


def verify_password(plain_password: str, stored_hash: str) -> bool:
    """Check a typed password against the stored hash."""
    if password_too_long(plain_password):
        return False  # no stored password can be this long, so it's simply wrong
    return bcrypt.checkpw(plain_password.encode("utf-8"), stored_hash.encode("utf-8"))
