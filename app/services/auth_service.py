from uuid import UUID
from datetime import timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException, status

from app.models.user import User
from app.schemas.user import UserRegister, TokenResponse
from app.utils.security import (
    hash_pin, verify_pin, create_access_token, create_refresh_token, decode_token
)
from app.config import settings


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def register(self, data: UserRegister) -> User:
        """새 사용자 등록"""
        user = User(
            pin_hash=hash_pin(data.pin),
            default_currency=data.default_currency
        )
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def login(self, user_id: UUID, pin: str) -> TokenResponse:
        """사용자 로그인 - JWT 토큰 발급"""
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        if not verify_pin(pin, user.pin_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid PIN"
            )

        access_token = create_access_token(
            user.id,
            expires_delta=timedelta(minutes=settings.access_token_expire_minutes)
        )
        refresh_token = create_refresh_token(
            user.id,
            expires_delta=timedelta(days=settings.refresh_token_expire_days)
        )

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token
        )

    async def refresh_token(self, refresh_token: str) -> TokenResponse:
        """토큰 갱신"""
        payload = decode_token(refresh_token)

        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type"
            )

        user_id = UUID(payload["sub"])

        # 사용자 존재 확인
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        new_access_token = create_access_token(
            user.id,
            expires_delta=timedelta(minutes=settings.access_token_expire_minutes)
        )
        new_refresh_token = create_refresh_token(
            user.id,
            expires_delta=timedelta(days=settings.refresh_token_expire_days)
        )

        return TokenResponse(
            access_token=new_access_token,
            refresh_token=new_refresh_token
        )

    async def change_pin(self, user_id: UUID, old_pin: str, new_pin: str) -> bool:
        """PIN 변경"""
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        if not verify_pin(old_pin, user.pin_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid current PIN"
            )

        user.pin_hash = hash_pin(new_pin)
        await self.db.commit()
        return True

    async def get_user(self, user_id: UUID) -> User:
        """사용자 조회"""
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        return user
