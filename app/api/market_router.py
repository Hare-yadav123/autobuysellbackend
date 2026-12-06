from fastapi import APIRouter, Depends, HTTPException

from app.services.service_container import market_service

router = APIRouter()


@router.get("/overview")
async def market_overview():
    return await market_service.get_market_status()


@router.get("/ticks")
async def all_market_ticks():
    return await market_service.get_all_ticks()


@router.get("/ticks/{symbol}")
async def market_tick(symbol: str,):
    tick = await market_service.get_market_data(symbol.upper())

    if tick is None:
        raise HTTPException(
            status_code=404,
            detail="Market data not found",
        )

    return tick
