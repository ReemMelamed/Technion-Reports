from fastapi import APIRouter, Depends

from app.core.security import require_admin
from app.models import User

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("")
def admin_dashboard(_: User = Depends(require_admin)):
    # Skeleton; hook templates later if desired
    return {"message": "Admin dashboard (skeleton)", "features": ["review reports", "audit logs"]}
