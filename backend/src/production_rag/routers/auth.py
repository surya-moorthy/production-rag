import uuid
from fastapi import APIRouter, Depends, HTTPException, status, Response, Request

from sqlalchemy import delete, select
from sqlalchemy.orm import Session
from production_rag.utils.token import generate_reset_token, hash_reset_token
from production_rag.schema.users import ForgotPasswordRequest, ResetPasswordRequest, UserCreate, UserResponse, UserLoginRequest, Token
from production_rag.db import get_session
from production_rag.models.user import PasswordResetToken, User
from production_rag.security import hash_password, compare_password, jwt_encode, TokenType, decode_refresh_token
from datetime import date, datetime, timedelta, timezone

router = APIRouter(
    prefix="/auth",
    tags=["Auth"]
)

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def user_register(user : UserCreate, db : Session = Depends(get_session)):

    hashed_password = hash_password(user.password)

    find_user = db.execute(select(User).where(User.email == user.email)).scalar_one_or_none()

    if find_user:
        raise HTTPException(409,"User already exist")

    user_res : User = User(
       username=user.username,
       hashed_password=hashed_password,
       email=user.email
    )

    db.add(user_res)
    db.commit()
    db.refresh(user_res)

    return UserResponse(id=user_res.id, username=user_res.username,email=user_res.email)

@router.post("/login", response_model=Token, status_code=status.HTTP_200_OK)
def user_login(res : Response ,user : UserLoginRequest, db : Session = Depends(get_session)):
    find_user = db.execute(select(User).where(User.email == user.email)).scalar_one_or_none()

    if not find_user:
        raise HTTPException(404,"User not found.")

    check_pass = compare_password(find_user.hashed_password, user.password)

    if not check_pass:
        raise HTTPException(422, "Incorrect Password.")

    tokens = jwt_encode(find_user.id, find_user.email, token_type=TokenType.BOTH)

    res.set_cookie(
        key="refresh_token",
        value=tokens["refresh_token"],
        httponly=True, secure=True,
        expires= date.today() + timedelta(days=30)
    )

    return Token(access_token=tokens["access_token"], token_type="Bearer")


@router.post("/forgot-password")
def forgot_password(
    data: ForgotPasswordRequest,
    db: Session = Depends(get_session),
):
    # Find the user by email.
    user = db.scalar(
        select(User).where(User.email == data.email)
    )

    # Don't reveal whether an email exists in your database.
    if not user:
        return {
            "message": "If an account exists with this email, "
                       "a password reset link has been sent."
        }

    # Remove existing unused reset tokens for this user.
    db.execute(
        delete(PasswordResetToken).where(
            PasswordResetToken.user_id == user.id,
            PasswordResetToken.used == False,
        )
    )

    # Generate a secure random token.
    raw_token = generate_reset_token()

    # Store only the hash of the token.
    token_hash = hash_reset_token(raw_token)

    reset_token = PasswordResetToken(
        token_hash=token_hash,
        user_id=user.id,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=15),
    )

    db.add(reset_token)
    db.commit()

    # The raw token goes into the email.
    reset_link = (
        f"http://localhost:5173/reset-password"
        f"?token={raw_token}"
    )

    # TODO: Send this link using your email service.
    print(f"Password reset link: {reset_link}")

    return {
        "message": "If an account exists with this email, "
                   "a password reset link has been sent."
    }


@router.post("/reset-password")
def reset_password(
    data: ResetPasswordRequest,
    db: Session = Depends(get_session),
):
    # Hash the token received from the frontend.
    token_hash = hash_reset_token(data.token)

    # Find the corresponding reset token.
    reset_token = db.scalar(
        select(PasswordResetToken).where(
            PasswordResetToken.token_hash == token_hash,
            PasswordResetToken.used == False,
        )
    )

    # Invalid token.
    if not reset_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token",
        )

    # Check expiration.
    if reset_token.expires_at < datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token",
        )

    # Get the associated user.
    user = db.scalar(
        select(User).where(User.id == reset_token.user_id)
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid reset token",
        )

    # Hash and update the new password.
    user.hashed_password = hash_password(data.new_password)

    # Mark token as used.
    reset_token.used = True

    db.commit()

    return {
        "message": "Password has been reset successfully."
    }

@router.post("/logout", status_code=status.HTTP_200_OK)
def user_logout(res : Response):

    res.delete_cookie(key="refresh_token")

    return {"message" : "Logout successfully."}

@router.post("/refresh-token")
def refresh_token(req: Request):

    refresh_token = req.cookies.get("refresh_token")

    if not refresh_token:
        raise HTTPException(
            status_code=401,
            detail="Refresh token is missing.",
        )

    try:
        # Verify the refresh token using the refresh-token secret.
        payload = decode_refresh_token(refresh_token)

        # Make sure this token is actually a refresh token.
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=401,
                detail="Invalid token type.",
            )

        # Extract the user information from the verified JWT.
        user_id = payload.id
        user_email = payload.email

        if not user_id or not user_email:
            raise HTTPException(
                status_code=401,
                detail="Invalid refresh token.",
            )

        # Generate ONLY a new access token.
        tokens = jwt_encode(
            user_id=uuid.UUID(user_id),
            user_email=user_email,
            token_type=TokenType.ACCESS,
        )

        return {
            "access_token": tokens["access_token"]
        }
    except ValueError as e:
        raise HTTPException(
            status_code=401,
            detail= str(e)
        )