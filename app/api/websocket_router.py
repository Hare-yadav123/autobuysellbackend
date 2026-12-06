from fastapi import APIRouter
from app.services.service_container import websocket_service

router = APIRouter()

ws = websocket_service

@router.get("/connect")
async def connect():
    await ws.connect()
    return {"message": "Connected"}


@router.get("/subscribe/{symbol}")
async def subscribe(symbol: str):
    await ws.subscribe([symbol])
    return {"message": f"Subscribed to {symbol}"}


@router.get("/disconnect")
async def disconnect():
    await ws.disconnect()
    return {"message": "Disconnected"}



@router.get("/unsubscribe/{symbol}")
async def unsubscribe(symbol: str):
    await ws.unsubscribe([symbol])
    return {"message": f"Unsubscribed from {symbol}"}


@router.get("/status")
async def status():
    await ws.get_status()
    return {"message": "Status"}


@router.get("/marketfeed")
async def start_market_feed():
    await ws.start_market_feed()
    return {"message": "Market feed started"}