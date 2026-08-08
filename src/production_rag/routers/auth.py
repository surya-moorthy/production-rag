from fastapi import APIRouter, Depends, HTTPException, status

from sqlalchemy import select
from sqlalchemy.orm import Session
from production_rag.schema.users import UserCreate, UserResponse, UserLoginRequest, Token
from production_rag.db import get_session
from production_rag.models.user import Users
from production_rag.security import hash_password, compare_password, jwt_encode


router = APIRouter(
    prefix="/auth",
    tags=["Auth"]
)

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def user_register(user : UserCreate, db : Session = Depends(get_session)):

    hashed_password = hash_password(user.password)

    find_user = db.execute(select(Users).where(Users.email == user.email)).scalar_one_or_none()

    if find_user:
        raise HTTPException(409,"User already exist")

    user_res : Users = Users(
       username=user.username,
       hashed_password=hashed_password,
       email=user.email
    )

    db.add(user_res)
    db.commit()
    db.refresh(user_res)

    return UserResponse(id=user_res.id, username=user_res.username,email=user_res.email)

@router.post("/login", response_model=Token, status_code=status.HTTP_200_OK)
def user_login(user : UserLoginRequest, db : Session = Depends(get_session)):
    find_user = db.execute(select(Users).where(Users.email == user.email)).scalar_one_or_none()

    if not find_user:
        raise HTTPException(404,"User not found.")

    check_pass = compare_password(find_user.hashed_password, user.password)

    if not check_pass:
        raise HTTPException(422, "Incorrect Password.")

    token = jwt_encode(find_user.id, find_user.email)

    return Token(access_token=token, token_type="Bearer")

@router.post("/forgot-password")
def forgot_password():
    pass

@router.post("/logout")
def user_logout():
    pass

@router.post("/refresh-token")
def refresh_token():
    pass