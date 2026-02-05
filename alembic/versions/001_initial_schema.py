"""Initial schema

Revision ID: 001_initial
Revises:
Create Date: 2026-02-04

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
import uuid

revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    # currencies 테이블
    op.create_table('currencies',
        sa.Column('code', sa.String(3), primary_key=True),
        sa.Column('name', sa.String(50), nullable=False),
        sa.Column('symbol', sa.String(5), nullable=False),
        sa.Column('exchange_rate', sa.Numeric(10, 4), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
    )

    # users 테이블
    op.create_table('users',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('pin_hash', sa.String(255), nullable=False),
        sa.Column('default_currency', sa.String(3), nullable=True, default='KRW'),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
    )

    # categories 테이블
    op.create_table('categories',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id'), nullable=True),
        sa.Column('name', sa.String(50), nullable=False),
        sa.Column('type', sa.String(10), nullable=False),  # 'INCOME' or 'EXPENSE'
        sa.Column('is_system', sa.Boolean(), default=False),
        sa.Column('icon', sa.String(50), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
    )

    # transactions 테이블
    op.create_table('transactions',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('category_id', sa.String(36), sa.ForeignKey('categories.id'), nullable=False),
        sa.Column('type', sa.String(10), nullable=False),  # 'INCOME' or 'EXPENSE'
        sa.Column('amount', sa.Numeric(15, 2), nullable=False),
        sa.Column('currency_code', sa.String(3), sa.ForeignKey('currencies.code'), nullable=False),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('memo', sa.Text(), nullable=True),
        sa.Column('is_fixed', sa.Boolean(), default=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
    )

    # assets 테이블
    op.create_table('assets',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('type', sa.String(10), nullable=False),  # 'CASH', 'STOCK', 'OTHER'
        sa.Column('current_value', sa.Numeric(15, 2), nullable=False),
        sa.Column('currency_code', sa.String(3), sa.ForeignKey('currencies.code'), nullable=False),
        sa.Column('annual_rate', sa.Numeric(5, 2), default=0),
        sa.Column('memo', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
    )

    # budgets 테이블
    op.create_table('budgets',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('category_id', sa.String(36), sa.ForeignKey('categories.id'), nullable=True),
        sa.Column('year_month', sa.String(7), nullable=False),
        sa.Column('amount', sa.Numeric(15, 2), nullable=False),
        sa.Column('currency_code', sa.String(3), sa.ForeignKey('currencies.code'), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
    )

    # 인덱스 생성
    op.create_index('ix_transactions_user_date', 'transactions', ['user_id', 'date'])
    op.create_index('ix_transactions_user_type', 'transactions', ['user_id', 'type'])
    op.create_index('ix_budgets_user_month', 'budgets', ['user_id', 'year_month'])

    # 기본 통화 데이터 삽입
    op.execute("""
        INSERT INTO currencies (code, name, symbol, exchange_rate, updated_at) VALUES
        ('KRW', '대한민국 원', '₩', 1.0000, CURRENT_TIMESTAMP),
        ('USD', '미국 달러', '$', 1350.0000, CURRENT_TIMESTAMP),
        ('JPY', '일본 엔', '¥', 9.0000, CURRENT_TIMESTAMP),
        ('EUR', '유로', '€', 1450.0000, CURRENT_TIMESTAMP),
        ('CNY', '중국 위안', '¥', 185.0000, CURRENT_TIMESTAMP)
    """)

    # 기본 카테고리 데이터 삽입 (UUID는 Python에서 생성)
    categories = [
        ('급여', 'INCOME'),
        ('보너스', 'INCOME'),
        ('투자수익', 'INCOME'),
        ('기타수입', 'INCOME'),
        ('식비', 'EXPENSE'),
        ('교통비', 'EXPENSE'),
        ('주거비', 'EXPENSE'),
        ('통신비', 'EXPENSE'),
        ('의료비', 'EXPENSE'),
        ('교육비', 'EXPENSE'),
        ('여가', 'EXPENSE'),
        ('쇼핑', 'EXPENSE'),
        ('기타지출', 'EXPENSE'),
    ]

    for name, cat_type in categories:
        cat_id = str(uuid.uuid4())
        op.execute(
            f"INSERT INTO categories (id, name, type, is_system, created_at) VALUES ('{cat_id}', '{name}', '{cat_type}', 1, CURRENT_TIMESTAMP)"
        )

def downgrade() -> None:
    op.drop_index('ix_budgets_user_month')
    op.drop_index('ix_transactions_user_type')
    op.drop_index('ix_transactions_user_date')
    op.drop_table('budgets')
    op.drop_table('assets')
    op.drop_table('transactions')
    op.drop_table('categories')
    op.drop_table('users')
    op.drop_table('currencies')
