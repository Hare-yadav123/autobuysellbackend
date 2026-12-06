from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends
from app.db.database import get_db
from app.services.service_container import risk_management_service
from app.schemas.risk_schemas import RiskSettings

router = APIRouter()

risk_management = risk_management_service

@router.get('/getrisk')

async def get_risk(user_id:int,db:Session=Depends(get_db)):
                   
    return await risk_management.get_risk(db=db,user_id=user_id)


@router.put('/setrisk')
async def update_risk_settings(risk_data: RiskSettings):

    return await risk_management_service.update_risk_settings(
        auto_trading_enabled=risk_data.auto_trading_enabled,
        max_positions=risk_data.max_positions,
        max_daily_loss=risk_data.max_daily_loss,
        order_size=risk_data.order_size,
        max_position_size=risk_data.max_position_size,
    )