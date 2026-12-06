from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import User
from app.dashboard.auth import get_current_user
from app.dashboard.dashboard import DashboardService

router = APIRouter()

dashboard_service = DashboardService()


@router.get("/dashboard")
async def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return await dashboard_service.get_dashboard(
        db=db,
        user_id=current_user.id
    )