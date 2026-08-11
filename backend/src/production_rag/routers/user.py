from fastapi import APIRouter, Depends
from production_rag.security import JWTPayload, get_current_user

router = APIRouter(
    prefix="/users",
    tags=["User"]
)

@router.get("/protected")
def protected_route(user : JWTPayload = Depends(get_current_user)):
    return user