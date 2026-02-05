from __future__ import annotations
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from fastapi import HTTPException, status

from app.models.category import Category, CategoryType
from app.schemas.category import CategoryCreate, CategoryUpdate


class CategoryService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, user_id: UUID, data: CategoryCreate) -> Category:
        """사용자 카테고리 추가"""
        category = Category(
            user_id=user_id,
            name=data.name,
            type=data.type,
            icon=data.icon,
            is_system=False
        )
        self.db.add(category)
        await self.db.commit()
        await self.db.refresh(category)
        return category

    async def get(self, category_id: UUID) -> Category:
        """카테고리 조회"""
        result = await self.db.execute(
            select(Category).where(Category.id == category_id)
        )
        category = result.scalar_one_or_none()

        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found"
            )

        return category

    async def list(self, user_id: UUID, type: CategoryType = None) -> list[Category]:
        """카테고리 목록 조회 (시스템 + 사용자)"""
        query = select(Category).where(
            or_(
                Category.is_system == True,
                Category.user_id == user_id
            )
        )

        if type:
            query = query.where(Category.type == type)

        result = await self.db.execute(query.order_by(Category.is_system.desc(), Category.name))
        return list(result.scalars().all())

    async def update(self, user_id: UUID, category_id: UUID, data: CategoryUpdate) -> Category:
        """카테고리 수정 (사용자 카테고리만)"""
        category = await self.get(category_id)

        if category.is_system:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot modify system category"
            )

        if category.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to modify this category"
            )

        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(category, field, value)

        await self.db.commit()
        await self.db.refresh(category)
        return category

    async def delete(self, user_id: UUID, category_id: UUID) -> bool:
        """카테고리 삭제 (사용자 카테고리만)"""
        category = await self.get(category_id)

        if category.is_system:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot delete system category"
            )

        if category.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to delete this category"
            )

        await self.db.delete(category)
        await self.db.commit()
        return True
