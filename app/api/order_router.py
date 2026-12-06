from fastapi import APIRouter, Depends,status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.services.service_container import market_simulation_service, strategy_service,order_service
from app.dashboard.auth import get_current_user
from app.schemas.order_schemas import OrderFilter,OrderCreate,OrderModify
from app.db.models import User,Broker
from app.repositories.current_broker import get_current_broker
semulation = market_simulation_service
router = APIRouter()


@router.post("/run")
async def run():
    await semulation.start()
    await strategy_service.start()
    return {"message": "Simulation aur Auto Buy/Sell both started!"}


@router.post("/stop")
async def stop():
    await semulation.stop()
    await strategy_service.stop()
    return {"message": "Both Simulation aur Auto Buy/Sell stoped."}


# 1. Get Recent Orders
@router.get('/recentorder')
async def get_recent_order(
    limit: int = 5,
    order_filter: OrderFilter = Depends(),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return await order_service.get_recent_orders(
        db=db, 
        user_id=current_user.id, 
        limit=limit, 
        order_filter=order_filter
    )

# 2. Get Order History
@router.get('/orderhistory')
async def get_order_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return await order_service.get_order_history(
        db=db, 
        user_id=current_user.id
    )

# 3. Get Dashboard Status
@router.get('/dashboardstatus')
async def get_dashboard_status(
    order_filter: OrderFilter = Depends(),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return await order_service.get_dashboard_status(
        db=db, 
        user_id=current_user.id, 
        order_filter=order_filter
    )

# 4. Place New Order (Should be POST)
@router.post('/placeorder')
async def place_order(
    order: OrderCreate,
    db: Session = Depends(get_db),
    broker: Broker = Depends(get_current_user) # Broker info current user se aayegi
):
    return await order_service.place_order(
        db=db, 
        broker=broker, 
        order=order
    )

# 5. Place Paper Order (Should be POST)
@router.post('/placepaperorder')
async def place_paper_order(
    order_data: dict, # Isko actual schema/pydantic model mein change karein agar possible ho
):
    return await order_service.place_paper_order(
        order_data=order_data
    )

# 6. Sync Order Status (Specific order_id chahiye)
@router.get('/syncorder/{order_id}')
async def sync_order(
    order_id: int,
    db: Session = Depends(get_db),
    broker: Broker = Depends(get_current_user)
):
    return await order_service.sync_order_status(
        db=db, 
        broker=broker, 
        order_id=order_id
    )

# 7. Modify Order (Should be PUT)
@router.put('/modifyorder/{order_id}')
async def modify_order(
    order_id: int,
    order: OrderModify,
    db: Session = Depends(get_db),
    broker: Broker = Depends(get_current_user)
):
    return await order_service.modify_order(
        db=db, 
        broker=broker, 
        order_id=order_id, 
        order=order
    )

# 8. Cancel Order (Should be DELETE ya POST)
@router.delete('/cancelorder/{order_id}')
async def cancel_order(
    order_id: int,
    db: Session = Depends(get_db),
    broker: Broker = Depends(get_current_user)
):
    return await order_service.cancel_order(
        db=db, 
        broker=broker, 
        order_id=order_id
    )