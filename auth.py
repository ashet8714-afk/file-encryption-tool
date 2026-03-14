"""
Authentication: password hashing, registration, login.
No password recovery - lost password = lost access.
"""
import bcrypt

from database import init_db, create_user, get_user_by_username, set_user_access


def hash_password(password: str) -> str:
    """Hash a password for storage."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    """Verify a password against its hash."""
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))


def register(username: str, password: str) -> tuple[bool, str]:
    """
    Register a new user. Username must be unique.
    Returns (success, message).
    """
    username = username.strip()
    if not username:
        return False, "Username is required."
    if not password:
        return False, "Password is required."
    if len(username) < 3:
        return False, "Username must be at least 3 characters."
    if len(password) < 4:
        return False, "Password must be at least 4 characters."

    init_db()
    hashed = hash_password(password)
    return create_user(username, hashed, "user")


def login(username: str, password: str) -> tuple[bool, str, dict | None]:
    """
    Login user. Checks password and is_active.
    Returns (success, message, user_dict or None).
    """
    init_db()
    user = get_user_by_username(username.strip())
    if not user:
        return False, "Invalid username or password.", None
    if user["is_active"] != 1:
        return False, "Your access has been revoked. Contact admin.", None
    if not verify_password(password, user["password_hash"]):
        return False, "Invalid username or password.", None

    # Return user without password hash
    safe_user = {k: v for k, v in user.items() if k != "password_hash"}
    return True, "Login successful.", safe_user


def admin_set_access(target_user_id: int, grant: bool) -> tuple[bool, str]:
    """
    Admin only: grant or revoke access for a user.
    Caller must verify admin role before calling.
    Returns (success, message).
    """
    return set_user_access(target_user_id, 1 if grant else 0)
