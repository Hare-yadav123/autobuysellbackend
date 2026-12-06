# app/services/service_container.py

from app.services.broker_service import BrokerService
from app.services.marcket_service import MarketDataService
from app.services.strategy_service import StrategyService
from app.services.order_service import OrderService
from app.services.websocket_service import WebSocketService
from app.services.auto_trade import AutoTradeService
from app.services.risk_management_service import RiskManagementService
from app.marcket.marcket_data_simu import MarketSimulationService
# 1. Pehle independent (base) services banayein
broker_service = BrokerService()
market_service = MarketDataService()
risk_management_service = RiskManagementService()
order_service = OrderService(
    broker_service=broker_service, 
    risk_management_service=risk_management_service,
    market_service=market_service
    )

# 2. Order service ko broker service chahiye
strategy_service = StrategyService(
    order_service=order_service,
    market_service=market_service,
)


# 3. WebSocket service ko baaki charo services chahiye
websocket_service = WebSocketService(
    broker_service=broker_service,
    strategy_service=strategy_service,
    order_service=order_service,
    market_service=market_service,
)

# 4. Finally, Auto Trade service
auto_trade_service = AutoTradeService(
    websocket_service=websocket_service,
    strategy_service=strategy_service
)

market_simulation_service = MarketSimulationService(websocket_service)