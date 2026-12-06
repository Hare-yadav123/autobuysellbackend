from sqlalchemy.orm import Session
from app.services.order_service import OrderService
from app.schemas.order_schemas import OrderFilter
from app.db.models import User
from app.services.service_container import auto_trade_service
from app.services.service_container import broker_service
from app.services.service_container import order_service
from app.services.service_container import strategy_service
from app.services.service_container import market_service
from app.services.service_container import websocket_service
from app.services.service_container import risk_management_service

class DashboardService:

    def __init__(self):

        self.broker_service = broker_service
        self.order_service = order_service
        self.strategy_service = strategy_service
        self.market_service = market_service
        self.order_filter = OrderFilter()
        self.websocket_service = websocket_service
        self.auto_trade_service = auto_trade_service
        self.risk_management_service = risk_management_service

    async def get_dashboard(self,db: Session,user_id: int):

        broker = await self.broker_service.get_broker_status(db, user_id)

        strategy = await self.strategy_service.get_running_strategy()

        orders = await self.order_service.get_dashboard_status(db, user_id, self.order_filter)

        recent_orders = await self.order_service.get_recent_orders(db, user_id)

        risk = await self.risk_management_service.get_dashboard_status(user_id)

        market = await self.market_service.get_market_status()

        # user login
        user = db.query(User).filter(User.id == user_id).first()
        response =  {
            "trading_running": self.auto_trade_service.running,
           "user":{
               "id": user.id,
               "username": user.username
           },
            "broker": broker,
            "strategy": strategy,
            "orders": orders,
            "recent_orders": recent_orders,
            "risk": risk,
            "market": market,
            "websocket" : {
                "connected" : self.websocket_service.connected
            }
        }

        return response
        
    