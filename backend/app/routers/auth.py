from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.security import create_token, require_user, verify_password
from app.models import User
from app.schemas import LoginReq

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/login")
async def login(req: LoginReq, db: AsyncSession = Depends(get_db)):
    user = await db.scalar(select(User).where(User.email == req.email.lower()))
    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    return {
        "access_token": create_token(user.email, user.role),
        "token_type": "bearer",
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role,
    }


@router.get("/me")
async def me(user: User = Depends(require_user)):
    return {
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role,
    }
