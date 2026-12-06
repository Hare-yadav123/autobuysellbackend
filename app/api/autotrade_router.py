from app.services.service_container import auto_trade_service
from fastapi import APIRouter

router = APIRouter()
auto_trade =  auto_trade_service

@router.get("/start")
async def start():
    return await auto_trade.start_trading()

@router.get("/stop")
async def stop():
    return await auto_trade.stop_trading()