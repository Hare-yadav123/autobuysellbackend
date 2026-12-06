from datetime import datetime, timezone
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.db.models import Broker
import time
import uuid
import logging
logger = logging.getLogger(__name__)

from app.repositories.broker_repo import (
    create_broker,
    get_broker_by_user_id,
    update_connection_status,
    update_tokens,
)
from app.schemas.broker_schemas import BrokerCreate


class BrokerService:
    # _simulated_orders: dict = {}
    def __init__(self):
         # Local demo/testing only; not persistent.
        self._simulated_orders = {}
    

    async def connect_broker(
        self,
        db: Session,
        user_id: int,
        broker_data: BrokerCreate,
    ):
        """
        Connect broker account.
        """

        broker = get_broker_by_user_id(db, user_id)

        if broker is None:

            broker = Broker(
                **broker_data.model_dump(exclude={"request_token"}),
                user_id=user_id,
                broker_name=broker_data.broker_name,
                access_token=broker_data.access_token,
                refresh_token=broker_data.refresh_token,
                token_expiry=broker_data.token_expiry,
            )

            return create_broker(db, broker)

        update_connection_status(
            db=db,
            broker=broker,
            is_active=True,
        )

        update_tokens(
            db=db,
            broker=broker,
            access_token=broker_data.access_token,
            refresh_token=broker_data.refresh_token,
            token_expiry=broker_data.token_expiry,
        )

        return broker

    async def disconnect_broker(
        self,
        db: Session,
        broker: Broker,
    ):
        """
        Disconnect broker.
        """

        update_connection_status(
            db=db,
            broker=broker,
            is_active=False,
        )

        return broker



    async def get_active_broker(self,db: Session,user_id: int):
        """
        Return active broker.
        """

        broker = get_broker_by_user_id(db, user_id)

        if broker is None or not broker.is_active:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Active broker not found.",
            )

        return broker

    async def validate_credentials(self,db: Session,broker: Broker):
        """
        Validate broker session.
        """

        if not broker.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Broker is not connected.",
            )

        if (
            broker.token_expiry
            and broker.token_expiry <= datetime.now(timezone.utc)
        ):
            broker =await self.refresh_access_token(
                db=db,
                broker=broker,
            )

        return broker

    async def refresh_access_token(self,db: Session,broker: Broker,):
        """
        Refresh access token.
        """

        # TODO:
        # Call broker refresh-token API here.
        #
        # Example:
        #
        # token = broker_api.refresh_token(
        #     broker.refresh_token
        # )

        access_token = broker.access_token
        refresh_token = broker.refresh_token
        token_expiry = broker.token_expiry

        update_tokens(
            db=db,
            broker=broker,
            access_token=access_token,
            refresh_token=refresh_token,
            token_expiry=token_expiry,
        )

        return broker

    async def get_margin(self,broker: Broker,):
        """
        Return available margin.
        """

        # TODO:
        # Call broker API

        return 100000

    async def get_positions(self,broker: Broker,):
        """
        Return open positions.
        """

        # TODO:
        # Call broker API

        return []

    async def get_required_margin(self,order,):
        """
        Calculate required margin.
        """

        if order.price is None:
            return 10000

        return order.quantity * order.price
    

    # get user broker
    async def get_broker(self, db: Session, user_id: int):
        return get_broker_by_user_id(db=db, user_id=user_id)
    
    # get broker status
    async def get_broker_status(self,db: Session,user_id: int):
        """
        Return broker status for dashboard.
        """

        broker = get_broker_by_user_id(db, user_id)

        if broker is None:
            return {
                "connected": False,
                "broker_name": None,
                "client_id": None,
                "status": "Disconnected",
                "token_valid": False,
                "available_margin": 0,
                "open_positions": 0,
            }

        token_valid = True

        if (
            broker.token_expiry
            and broker.token_expiry <= datetime.now(timezone.utc)
        ):
            token_valid = False

        available_margin = (
            await self.get_margin(broker)
            if broker.is_active and token_valid
            else 0
        )

        positions = (
            await self.get_positions(broker)
            if broker.is_active and token_valid
            else []
        )

        return {

            "connected": broker.is_active,

            "broker_name": broker.broker_name,

            "client_id": broker.client_id,

            "status":
                "Connected"
                if broker.is_active
                else "Disconnected",

            "token_valid": token_valid,

            "available_margin": available_margin,

            "open_positions": len(positions),

            "last_connected_at": broker.last_connected_at,
        }

    # ======================================
    # place order
    # ======================================
    async def place_order(self, broker: Broker, order):
        
        simulated_order_id = f"sim_{uuid.uuid4().hex}"

        simulated_order = {
            "order_id": simulated_order_id,
            "status": "OPEN",
            "symbol": order.symbol,
            "side": str(order.side),
            "quantity": order.quantity,
            "price": float(order.price) if order.price is not None else None,
            "order_type": str(order.order_type),
            "filled_quantity": 0,
            "pending_quantity": order.quantity,
            "average_price": 0.0,
            "message": "Simulated order created; no real trade was sent.",
        }

        self._simulated_orders[simulated_order_id] = simulated_order

        logger.info("Simulated order created: %s", simulated_order_id)

        return dict(simulated_order)

    
    # ======================================
    # modify order
    # ======================================
    
    async def broker_modify_order(
        self,
        broker: Broker,
        order_id: str,
        order,
    ):
        order_id = str(order_id)
        existing = self._simulated_orders.get(order_id)

        if existing is None:
            raise HTTPException(
                status_code=404,
                detail="Simulated broker order not found.",
            )

        if existing["status"] not in ("OPEN", "PENDING"):
            raise HTTPException(
                status_code=409,
                detail="Only open or pending orders can be modified.",
            )

        quantity = getattr(order, "quantity", None)
        price = getattr(order, "price", None)
        order_type = getattr(order, "order_type", None)

        if quantity is not None:
            if quantity <= existing["filled_quantity"]:
                raise HTTPException(
                    status_code=400,
                    detail="Quantity must exceed filled quantity.",
                )

            existing["quantity"] = quantity
            existing["pending_quantity"] = (
                quantity - existing["filled_quantity"]
            )

        if price is not None:
            if price <= 0:
                raise HTTPException(
                    status_code=400,
                    detail="Price must be greater than zero.",
                )

            existing["price"] = float(price)

        if order_type is not None:
            existing["order_type"] = getattr(
                order_type, "value", str(order_type)
            )

        existing["message"] = "Simulated order modified successfully."

        logger.info("Simulated order modified: %s", order_id)

        return dict(existing)


    async def broker_cancel_order(
        self,
        broker: Broker,
        order_id: str,
    ):
        order_id = str(order_id)
        existing = self._simulated_orders.get(order_id)

        if existing is None:
            raise HTTPException(
                status_code=404,
                detail="Simulated broker order not found.",
            )

        if existing["status"] not in ("OPEN", "PENDING"):
            raise HTTPException(
                status_code=409,
                detail="Only open or pending orders can be cancelled.",
            )

        existing["status"] = "CANCELLED"
        existing["pending_quantity"] = 0
        existing["message"] = "Simulated order cancelled successfully."

        logger.info("Simulated order cancelled: %s", order_id)

        return dict(existing)


    # ======================================
    # cancel order
    # ======================================
    async def broker_cancel_order(
        self,
        broker: Broker,
        order_id: str,
    ):
        existing = self._simulated_orders.get(str(order_id))


        if existing is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Simulated broker order not found.",
            )

        if existing["status"] not in ("OPEN", "PENDING"):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Only open or pending orders can be cancelled.",
            )

        existing["status"] = "CANCELLED"
        existing["pending_quantity"] = 0
        existing["message"] = "Simulated order cancelled successfully."

        logger.info("Simulated order cancelled: %s", order_id)

        return dict(existing)


    # ======================================
    # get order status
    # ======================================
    '''async def get_order_status(self, broker: Broker, order_id: str):
        """
        Return the status of a specific order.
        """
        logger.info(f"Fetching status for order_id: {order_id}")

        # TODO:
        # Call broker API to get the actual order status
        # Example:
        # response = broker_api.get_order_history(order_id)
        # return response

        # Simulated response (जब तक असली API इंटीग्रेट नहीं होता)
        return {
            "order_id": order_id,
            "status": "COMPLETED",  # PENDING, REJECTED, CANCELLED, SIMULATED
            "average_price": 0.0,
            "filled_quantity": 0,
            "pending_quantity": 0,
            "message": "Simulated order status fetched successfully.",
        }'''

    
    async def get_order_status(
    self,
    broker: Broker,
    order_id: str,
    ):
        order_id = str(order_id)

        logger.info(
            "Fetching order status: %s | stored IDs: %s",
            order_id,
            list(self._simulated_orders.keys()),
        )

        existing = self._simulated_orders.get(order_id)

        if existing is None:
            raise HTTPException(
                status_code=404,
                detail=f"Simulated order not found: {order_id}",
            )

        return dict(existing)