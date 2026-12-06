from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.schemas.order_schemas import OrderFilter,OrderUpdateStatus
from app.db.models import Broker,Order
from app.enum.order_enum import OrderStatus

from app.repositories.order_repo import (
    order_created,
    get_order,
    update_order_status,
    list_orders,
)
from app.enum.order_enum import OrderSide, OrderType, OrderStatus
from app.schemas.order_schemas import OrderCreate
from app.services.validate_order_data import validate_order
import logging

logger = logging.getLogger(__name__)

class OrderService:

    def __init__(self, broker_service, risk_management_service, market_service):
        self.broker_service = broker_service
        self.risk_management_service = risk_management_service
        self.market_service = market_service

    async def execute(self, db: Session, broker: Broker, signal: dict):
        """
        Execute strategy signal.
        """

        order = OrderCreate(
            symbol=signal["symbol"],
            side=OrderSide(signal["action"]),
            order_type=OrderType.MARKET,
            quantity=signal["quantity"],
            price=signal.get("price", 0),
            status=OrderStatus.PENDING,
        )

        return await self.place_order(
            db=db,
            broker=broker,
            order=order,
        )

    # ==============================
    # place order
    # ==============================
    async def place_order(self,db: Session,broker: Broker,order: OrderCreate):
        """
        Validate and place order.
        """

        self.market_service.get_market_data(token=order.symbol)

        validate_order(order)

        broker = await self.broker_service.validate_credentials(
            db=db,
            broker=broker,
        )

        available_margin = await self.broker_service.get_margin(broker)
        current_positions = await self.broker_service.get_positions(broker)
        required_margin = await self.broker_service.get_required_margin(order)

        await self.risk_management_service.validate_risk(
            available_margin=available_margin,
            required_margin=required_margin,
            current_positions=current_positions,
            daily_loss=0,
        )

        broker_response = await self.broker_service.place_order(
            broker=broker,
            order=order,
        )

        return order_created(
            db=db,
            broker=broker,
            order=order,
            broker_response=broker_response,
        )

    # ==============================
    # place paper order
    # ==============================
    async def place_paper_order(self, order_data: dict):
        """
        Simulation aur Testing ke liye Paper Trading Order
        """
        print(f"📄 [PAPER TRADE EXECUTED] {order_data['type']} order for {order_data['symbol']} at {order_data['price']}")
        
        # Yahan aap chahein toh is fake order ko list me save kar sakte hain 
        # taaki Dashboard par "Last Trade" me dikhe.
        fake_response = {
            "status": "SUCCESS",
            "order_id": f"sim_{order_data['timestamp']}",
            "symbol": order_data['symbol'],
            "side": order_data['type'],
            "price": order_data['price']
        }
        
        return fake_response


     # ==============================
    # order status
    # ==============================
    async def sync_order_status(
        self,
        db: Session,
        broker: Broker,
        order_id: int,
    ):
        """
        Synchronize order status from broker.
        """

        db_order = get_order(db, order_id)

        if db_order is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found",
            )

        # Fetch actual status from broker
        broker_status = await self.broker_service.get_order_status(
            broker=broker,
            order_id=db_order.broker_order_id,
        )

        # Convert broker response into the expected schema
        broker_status_value = broker_status["status"].upper()

        status_mapping = {
            "COMPLETED": OrderStatus.COMPLETE,
            "COMPLETE": OrderStatus.COMPLETE,
            "PENDING": OrderStatus.PENDING,
            "OPEN": OrderStatus.OPEN,
            "CANCELLED": OrderStatus.CANCELLED,
            "REJECTED": OrderStatus.REJECTED,
        }

        normalized_status = status_mapping.get(broker_status_value)

        if normalized_status is None:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Unsupported broker status: {broker_status_value}",
            )

        status_update = OrderUpdateStatus(
            status=normalized_status
        )

        return update_order_status(
            db=db,
            order_id=db_order.id,
            status=status_update,
        )

    # ==============================
    # modify order
    # ==============================
    
    
    async def modify_order(
        self,
        db: Session,
        broker: Broker,
        order_id: int,
        order: OrderCreate,
        mode: str = "PAPER",
    ):
        mode = mode.upper()

        if mode not in ("PAPER", "REAL"):
            raise HTTPException(
                status_code=400,
                detail="Invalid mode. Use PAPER or REAL.",
            )

        db_order = get_order(db, order_id)

        if db_order is None:
            raise HTTPException(
                status_code=404,
                detail="Order not found.",
            )

        # Prevent modifying another broker's order.
        if db_order.broker_id != broker.id:
            raise HTTPException(
                status_code=403,
                detail="Order does not belong to this broker.",
            )

        broker_order_id = db_order.broker_order_id

        if not broker_order_id:
            raise HTTPException(
                status_code=400,
                detail="Broker order ID is missing.",
            )

        if db_order.status not in (
            OrderStatus.OPEN,
            OrderStatus.PENDING,
        ):
            raise HTTPException(
                status_code=409,
                detail="Only open or pending orders can be modified.",
            )

        if mode == "PAPER":
            broker_response = await self.broker_service.broker_modify_order(
                broker=broker,
                order_id=str(broker_order_id),
                order=order,
            )

        else:
            # Do not simulate a REAL broker modification.
            # Replace this branch only after implementing
            # your actual broker's modify-order API.
            raise HTTPException(
                status_code=501,
                detail="Real broker modification is not configured.",
            )

        # Update the database only after successful paper modification.
        db_order.quantity = broker_response["quantity"]
        db_order.price = broker_response["price"]
        db_order.order_type = broker_response["order_type"]

        try:
            db.commit()
            db.refresh(db_order)
        except Exception:
            db.rollback()
            raise

        return {
            "message": "Order modified successfully.",
            "mode": mode,
            "order": {
                "order_id": db_order.id,
                "broker_order_id": db_order.broker_order_id,
                "symbol": db_order.symbol,
                "quantity": db_order.quantity,
                "price": db_order.price,
                "order_type": (
                    db_order.order_type.value
                    if hasattr(db_order.order_type, "value")
                    else db_order.order_type
                ),
                "status": db_order.status.value,
            },
        }

    # ==============================
    # cancel order
    # ==============================
    async def cancel_order(
        self,
        db: Session,
        broker: Broker,
        order_id: int,
        mode: str = "PAPER",
    ):
        mode = mode.upper()

        if mode not in ("PAPER", "REAL"):
            raise HTTPException(
                status_code=400,
                detail="Invalid mode. Use PAPER or REAL.",
            )

        db_order = get_order(db, order_id)

        if db_order is None:
            raise HTTPException(
                status_code=404,
                detail="Order not found.",
            )

        if db_order.broker_id != broker.id:
            raise HTTPException(
                status_code=403,
                detail="Order does not belong to this broker.",
            )

        broker_order_id = db_order.broker_order_id

        if not broker_order_id:
            raise HTTPException(
                status_code=400,
                detail="Broker order ID is missing.",
            )

        if db_order.status not in (
            OrderStatus.OPEN,
            OrderStatus.PENDING,
        ):
            raise HTTPException(
                status_code=409,
                detail="Only open or pending orders can be cancelled.",
            )

        if mode == "PAPER":
            broker_response = (
                await self.broker_service.broker_cancel_order(
                    broker=broker,
                    order_id=str(broker_order_id),
                )
            )

        else:
            # REAL mode must call the actual trading broker API.
            raise HTTPException(
                status_code=501,
                detail="Real broker cancellation is not configured.",
            )

        if broker_response.get("status") != "CANCELLED":
            raise HTTPException(
                status_code=502,
                detail="Broker did not confirm cancellation.",
            )

        try:
            result = update_order_status(
                db=db,
                order_id=db_order.id,
                status=OrderUpdateStatus(status="CANCELLED"),
            )
            return result
        except Exception:
            db.rollback()
            raise

    # ==============================
    # get dashboard status
    # ==============================
    async def get_dashboard_status(self,db: Session,user_id: int,order_filter:OrderFilter):
        """
        Return order summary for dashboard.
        """

        orders = list_orders(
            db=db,
            user_id=user_id,
            order_filter=order_filter
        )

        total_orders = len(orders)

        completed = sum(
            1 for order in orders
            if order.status == OrderStatus.COMPLETE
        )

        pending = sum(
            1 for order in orders
            if order.status == OrderStatus.PENDING
        )

        open_orders = sum(
            1 for order in orders
            if order.status == OrderStatus.OPEN
        )

        cancelled = sum(
            1 for order in orders
            if order.status == OrderStatus.CANCELLED
        )

        rejected = sum(
            1 for order in orders
            if order.status == OrderStatus.REJECTED
        )

        active_orders = pending + open_orders

        return {
            "total_orders": total_orders,
            "active_orders": active_orders,
            "completed_orders": completed,
            "pending_orders": pending,
            "cancelled_orders": cancelled,
            "rejected_orders": rejected,
        }

    
    # get recent orders service
    async def get_recent_orders(
    self,
    db: Session,
    user_id: int,
    limit: int = 5,
    order_filter: OrderFilter = OrderFilter(),):
        """
        Return recent orders for dashboard.
        """

        orders = list_orders(
            db=db,
            user_id=user_id,
             order_filter=order_filter
        )

        # newest first
        orders = sorted(
            orders,
            key=lambda o: o.created_at,
            reverse=True,
        )

        orders = orders[:limit]

        return [
            {
                "order_id": order.id,
                "symbol": order.symbol,
                "side": order.side.value,
                "quantity": order.quantity,
                "price": order.price,
                "status": order.status.value,
                "created_at": order.created_at,
            }
            for order in orders
        ]