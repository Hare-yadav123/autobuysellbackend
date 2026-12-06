import logging
logger = logging.getLogger(__name__)
from decimal import Decimal
from app.db.database import SessionLocal  # Jahan aapka DB session setup hai
from app.schemas.order_schemas import OrderCreate # Aapka Pydantic schema
from app.db.models import Broker      # Aapka Broker database model

class StrategyService:
    """
    Simple momentum strategy.
    """

    def __init__(self,market_service,order_service):

        self.market_data_service = market_service
        self.order_service = order_service
        self.strategy_name = "Momentum"
        self.running = False
        self.last_signal = None
        self.total_signals = 0

    async def process_tick(self, tick):
        """
        Process incoming market tick.

        Returns:
            dict | None
        """

        await self.market_data_service.update_tick(tick)

        return await self.generate_signal(tick)

    #=============================================
    #generate signal
    #=============================================
    async def generate_signal(self, tick):

        if not self.running:
            return None
        
        print(f"Tick Received: {tick['symbol']} LTP={tick['ltp']}")

        signal = None

        # ltp = tick["ltp"]   


        if await self.buy(tick):
            print(f"✅ [CONDITION MET] 🟢 BUY Triggered for {tick['symbol']} at {tick['ltp']}")
            signal = {
                "type": "BUY",
                "symbol": tick["symbol"],
                "price": tick["ltp"],
                "quantity": tick["volume"],
                "timestamp": tick["timestamp"],
            }

        elif await self.sell(tick):
            print(f"🔴 [CONDITION MET] 🔻 SELL Triggered for {tick['symbol']} at {tick['ltp']}")
            signal = {
                "type": "SELL",
                "symbol": tick["symbol"],
                "price": tick["ltp"],
                "quantity": tick["volume"],
                "timestamp": tick["timestamp"],
            }

        if signal:
            self.last_signal = signal
            self.total_signals += 1
            logger.info(f"Signal Generated: {signal['type']} for {signal['symbol']} at {signal['price']}")

            # 1. Naya Database Session open karein
            db = SessionLocal()
            
            try:
                # 2. Dictionary ko Pydantic 'OrderCreate' object me convert karein
                # NOTE: Agar aapke schema me 'type' ki jagah 'side' ya 'order_type' hai, toh use change kar lena
                order_schema = OrderCreate(
                    side=signal["type"],                     # Enum string: "BUY" ya "SELL"
                    symbol=signal["symbol"],                 # e.g., "AAPL"
                    order_type="MARKET",                     # "MARKET" ya "LIMIT" (Aapke Enum k hisaab se)
                    quantity=int(signal["quantity"]),        # Ensure Integer
                    price=Decimal(str(signal["price"]))      # Safely convert Float to Decimal
                )

                # 3. Database se active Broker nikaalein (Apne logic ke hisaab se query adjust karein)
                broker = db.query(Broker).first() # Agar specific user ka chahiye to filter lagayein
                
                if not broker:
                    print("❌ [ORDER ERROR] Database me koi Broker nahi mila!")
                else:
                    # 4. Live order place karein teeno parameters ke sath
                    await self.order_service.place_order(db=db, broker=broker, order=order_schema)
                    print(f"✅ [ORDER SUCCESS] Live Order placed for {signal['symbol']}")
                    
            except Exception as e:
                print(f"❌ [ORDER ERROR] Failed to place order: {e}")
                logger.exception("Order placement failed") # Error ki detail log me dekhne ke liye
                
            finally:
                # 5. Database session close karna BOHOT zaroori hai
                db.close()

        return [signal]

    #=============================================
    #buy condition
    #=============================================
    async def buy(self, tick):
        """
        Buy condition.
        """

        ltp = tick["ltp"]

        # Example strategy
        return ltp <= 395.50

    #=============================================
    #sell condition
    #=============================================
    async def sell(self, tick):
        """
        Sell condition.
        """

        ltp = tick["ltp"]

        # Example strategy
        return ltp >= 420.30
    
    #==========================================
    # get running status
    #==========================================
    async def get_running_strategy(self):

        """
        Return strategy status for dashboard.
        """

        return {

            "strategy_name": self.strategy_name,

            "status": "Running" if self.running else "Stopped",

            "running": self.running,

            "total_signals": self.total_signals,

            "last_signal": self.last_signal,
        }

    async def start(self):
        self.running = True
        logger.info("Strategy started")

    async def stop(self):
        self.running = False
        logger.info("Strategy stopped")