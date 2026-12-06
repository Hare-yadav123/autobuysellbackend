
class AutoTradeService:
    def __init__(self, websocket_service, strategy_service):
        # self.broker_service = BrokerService()
        self.websocket_service = websocket_service
        self.strategy_service = strategy_service
        self.running = False

    async def start_trading(self):

        if self.running:
            return {
                "message": "Trading already running",
                "running": True
            }

        self.running = True

        await self.websocket_service.connect()
        print("CONNECTED:", self.websocket_service.connected)
        await self.strategy_service.start()
        print("STRATEGY STARTED:", self.strategy_service.running)

        return {
            "message": "Trading Started",
            "running": self.running
        }


    async def stop_trading(self):

        if not self.running:
            return {
                "message": "Trading already stopped",
                "running": False
            }

        self.running = False

        await self.strategy_service.stop()
        await self.websocket_service.disconnect()

        return {
            "message": "Trading Stopped",
            "running": self.running
        }