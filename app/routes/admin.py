from fastapi import APIRouter, Depends
from app.core.deps import require_permission

router = APIRouter()

@router.get("/admin/insights")
def read_admin_insights(user = Depends(require_permission("view_insights"))):
    return {"message": f"Access granted. Hello {user.username} 👋"}
