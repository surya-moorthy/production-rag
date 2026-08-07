from fastapi import APIRouter, Depends

from sqlalchemy.orm import Session
from production_rag.schema.users import UserCreate, UserResponse
from production_rag.db import get_session
from production_rag.models.user import Users

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

@router.post("/", response_model=UserResponse)
def create_user(user : UserCreate, db : Session = Depends(get_session)):
    user_res : Users = Users(
       username=user.username,
       hashed_password=user.password,
       email=user.email
    )

    db.add(user_res)
    db.commit()
    db.refresh(user_res)


    return UserResponse(id=user_res.id, username=user_res.username,email=user_res.email)

