from fastapi import APIRouter

router = APIRouter(prefix="/profile", tags=["Profile"])


@router.get("/ping")
def ping():
    """Placeholder so we can check the module is wired up. Delete once real routes exist."""
    return {"module": "profile", "status": "ready"}