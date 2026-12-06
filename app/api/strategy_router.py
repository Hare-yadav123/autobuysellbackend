from app.services.service_container import strategy_service
from fastapi import APIRouter, Depends, HTTPException


router = APIRouter()

@router.get('/strategy_status')
async def strategy_status():
    return await strategy_service.get_running_strategy()