import uuid

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    username : str
    email : EmailStr
    password : str

class UserResponse(BaseModel):
    id : uuid.UUID
    username : str
    email : EmailStr

class UserLoginRequest(BaseModel):
    email : EmailStr
    password : str

class Token(BaseModel):
    access_token : str
    token_type : str

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(min_length=8)