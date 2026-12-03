from fastapi import APIRouter

router = APIRouter(prefix="/loans", tags=["Loans"])


@router.get("/ping")
def ping():
    """Placeholder so we can check the module is wired up. Delete once real routes exist."""
    return {"module": "loans", "status": "ready"}