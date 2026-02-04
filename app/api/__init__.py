from fastapi import APIRouter
from app.api import auth, transactions, assets, budgets, categories, currencies, reports

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(transactions.router)
api_router.include_router(assets.router)
api_router.include_router(budgets.router)
api_router.include_router(categories.router)
api_router.include_router(currencies.router)
api_router.include_router(reports.router)
