from fastapi import APIRouter

from app.modules.assessments.routes import router as assessments_router
from app.modules.loans.routes import router as loans_router
from app.modules.profile.routes import router as profile_router

api_router = APIRouter()


@api_router.get("/health", tags=["System"])
def health_check():
    return {"status": "ok", "service": "BorrowWise AI"}


api_router.include_router(profile_router)
api_router.include_router(loans_router)
api_router.include_router(assessments_router)