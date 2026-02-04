from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.user import (
    UserRegister, UserLogin, UserResponse, TokenResponse, TokenRefresh, PinChange
)
from app.services.auth_service import AuthService
from app.utils.security import get_current_user_id
from uuid import UUID

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(data: UserRegister, db: AsyncSession = Depends(get_db)):
    """사용자 등록 (PIN 설정)"""
    service = AuthService(db)
    user = await service.register(data)
    return user


@router.post("/login", response_model=TokenResponse)
async def login(data: UserLogin, db: AsyncSession = Depends(get_db)):
    """로그인 (JWT 발급)"""
    service = AuthService(db)
    return await service.login(data.user_id, data.pin)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(data: TokenRefresh, db: AsyncSession = Depends(get_db)):
    """토큰 갱신"""
    service = AuthService(db)
    return await service.refresh_token(data.refresh_token)


@router.put("/pin")
async def change_pin(
    data: PinChange,
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """PIN 변경"""
    service = AuthService(db)
    await service.change_pin(user_id, data.old_pin, data.new_pin)
    return {"message": "PIN changed successfully"}


@router.get("/me", response_model=UserResponse)
async def get_current_user(
    user_id: UUID = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """현재 사용자 정보 조회"""
    service = AuthService(db)
    return await service.get_user(user_id)
