import threading
import logging
from datetime import datetime,time 
from zoneinfo import ZoneInfo
from app.marcket.test_data import market_data, generate_tick
logger = logging.getLogger(__name__)


class MarketDataService:

    """
    Stores the latest market data received from the websocket.
    """

    def __init__(self):
        self.prices = {}
        self.lock = threading.Lock()


    #=======================Update tick====================================
    async def update_tick(self, tick: dict):
        """
        Store latest market tick.
        Live WebSocket tick ko prices me save karta hai.
        """

        symbol = tick.get("symbol")

        if not symbol:
            logger.warning("Tick received without symbol.")
            return

        with self.lock:
            self.prices[symbol] = tick

        logger.info(
            f"Market tick updated: {symbol} @ {tick.get('ltp')}"
        )


    #================================================
    #get ltt
    #================================================
    async def get_ltp(self, token: str):

        if token not in market_data:
            return None

        market_data[token] = generate_tick(market_data[token])

        return market_data[token]


    #=======================Get market data========
    async def get_market_data(self, token: str):

        # 1. First try live data
        with self.lock:
            live_data = self.prices.get(token)

        if live_data is not None:
            return live_data

        # 2. Live data unavailable → test data
        test_data = market_data.get(token)
        logger.info(f"Test data: {test_data}")

        if test_data is not None:
            return test_data

        return None

    
    #=========================================
    #get retun best price
    #=======================================
    async def get_bid(self, token):
        """
        Return best bid price.
        """

        with self.lock:
            tick = self.prices.get(token)

        if not tick:
            return None

        return tick.get("bid")

    #=====================================
    #get return best ask price
    #=====================================
    async def get_ask(self, token):
        """
        Return best ask price.
        """

        with self.lock:
            tick = self.prices.get(token)

        if not tick:
            return None

        return tick.get("ask")

    #=========================================
    #complete tick
    #=========================================
    async def get_tick(self, token):
        """
        Return complete tick.
        """

        with self.lock:
            return self.prices.get(token)

    #=====================Has token==================
    async def has_token(self, token):
        """
        Check whether market data exists.
        """

        with self.lock:
            return token in self.prices


    #==================Remove token===================
    async def remove_token(self, token):
        """
        Remove cached market data.
        """

        with self.lock:
            self.prices.pop(token, None)

    #=======================clear market data================
    async def clear(self):
        """
        Clear all cached market data.
        """

        with self.lock:
            self.prices.clear()

    #===========================================
    #get all ticks
    #=======================================
    async def get_all_ticks(self):
        """
        Return snapshot of all market data.
        """

        with self.lock:
            return self.prices.copy()

    # ================================
    # check market open or closr
    # ================================
    async def check_is_market_open(self):
        # US Market time zone
        ny_time = datetime.now(ZoneInfo("America/New_York"))
        
        # marcket closed on saturday and sunday
        if ny_time.weekday() >= 5:
            return False
            
        # time check (9 am to 4 EST)
        current_time = ny_time.time()
        market_start = time(9, 30)
        market_end = time(16, 0)
        
        if market_start <= current_time <= market_end:
            return True
        
        return False

    # ===============================
    # get market status
    # ================================

    async def get_market_status(self):

        """
        Return market overview for dashboard.
        """
        # print(self.prices)
        
        with self.lock:
            total_symbols = len(self.prices)

            all_ticks = list(self.prices.values())

        market_open = await self.check_is_market_open()

        gainers = 0
        losers = 0
        unchanged = 0

        watchlist = []

        for tick in all_ticks:

            ltp = tick.get("p", 0)
            open_price = tick.get("open", ltp)

            if ltp > open_price:
                gainers += 1

            elif ltp < open_price:
                losers += 1

            else:
                unchanged += 1

            watchlist.append(
                {
                    "symbol": tick.get("s"),
                    "ltp": ltp,
                    "change": round(ltp - open_price, 2),
                    "change_percent": round(
                        ((ltp - open_price) / open_price) * 100,
                        2
                    ) if open_price else 0
                }
            )


        # Test data (when market is closed)
        if not watchlist or not market_open:
            watchlist.append({
                "symbol": "AAPL",
                "ltp": 212.45,
                "change": 2.35,
                "change_percent": 1.12,
                "direction": "up"
            })

            watchlist.append({
                "symbol": "MSFT",
                "ltp": 525.80,
                "change": -3.15,
                "change_percent": -0.60,
                "direction": "down"
            })

            watchlist.append({
                "symbol": "NVDA",
                "ltp": 178.20,
                "change": 5.80,
                "change_percent": 3.36,
                "direction": "up"
            })
            # logger.warning("🚨 Market is Closed or No Live Data. Loaded Dummy Watchlist:", watchlist)

        return {

            "market_open": market_open,

            "market_status":
                "OPEN" if market_open else "CLOSED",

            "tracked_symbols": total_symbols,

            "gainers": gainers,

            "losers": losers,

            "unchanged": unchanged,

            "watchlist": watchlist,

            "last_updated": datetime.now(
                ZoneInfo("Asia/Kolkata")
            ).strftime("%H:%M:%S")
        }