from fastapi import APIRouter

router = APIRouter(prefix="/api/v1", tags=["Health Check"])

@router.get("/health")
async def health_check():
    """Check service availability."""
    return {"status": "ok"}
