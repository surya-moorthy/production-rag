import hashlib
import secrets


def generate_reset_token() -> str:
    """
    Generate a cryptographically secure random token.

    This raw token is sent to the user's email.
    """
    return secrets.token_urlsafe(32)


def hash_reset_token(token: str) -> str:
    """
    Hash the token before storing it in the database.

    The raw token should never be stored in the database.
    """
    return hashlib.sha256(token.encode("utf-8")).hexdigest()