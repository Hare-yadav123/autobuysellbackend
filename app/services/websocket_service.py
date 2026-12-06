import json
import websockets
import threading
import logging 
import json

from app.marcket.test_data import market_data 
import asyncio
import threading
from datetime import datetime 
from app.core.config import settings

logger = logging.getLogger(__name__)


class WebSocketService:

    def __init__(self, broker_service, strategy_service, order_service, market_service) -> None:
        self.broker_service = broker_service
        self.strategy_service = strategy_service
        self.order_service = order_service
        self.market_service = market_service

        self.websocket_url = (f"wss://ws.finnhub.io?token={settings.FINNHUB_API_KEY}")


        self.stop_event = threading.Event()
        self.clients = []
        self.ws = None
        self.connected = False
        self.connected_at = None
        self.last_tick_time = None
        self.total_ticks = 0
        self.ws_thread = None
        self.subscribed_tokens = set()


    # ------------------------
    # marcket feed test data
    # ------------------------
    async def start_market_feed(self):
        while True:
            for tick in market_data.values():
                await self.on_tick(json.dumps(tick))
                await asyncio.sleep(1)

            await asyncio.sleep(1)

    # ------------------------
    # Connection
    # ------------------------
    async def connect(self):
        """
        Create websocket connection.
        """
        print("CONNECT OBJECT:", id(self))
        print("CONNECTED BEFORE:", self.connected)
        if self.connected:
            logger.info("WebSocket is already connected.")
            return

        try:
            self.ws = await websockets.connect(self.websocket_url)

            self.connected = True
            self.connected_at = datetime.utcnow()

            logger.info(
                "WebSocket connected successfully.", 
                self.connected_at,
                self.connected
                )

            # Start receiving messages
            asyncio.create_task(self.receive_messages())

        except Exception as e:
            logger.exception(f"Connection failed: {e}")
            
        print("CONNECTED after:", self.connected)

    #--------------------------------------
    # diconnect
    #--------------------------------------
    async def disconnect(self):
        """
        Close websocket connection.
        """

        if not self.ws:
            logger.info("WebSocket is not initialized.")
            return

        try:
            logger.info("Closing WebSocket connection...")

            await self.ws.close()

            # Wait for the websocket thread to exit
            if getattr(self, "ws_thread", None) is not None:
                if self.ws_thread.is_alive():
                    self.ws_thread.join(timeout=5)

        except Exception as e:
            logger.exception(f"Error while closing WebSocket: {e}")

        finally:
            self.connected_at = None
            await self.ws.close()
            self.connected = False
            self.stop_event.set()
            logger.info("WebSocket disconnected.")

    #--------------------------------------
    # recive message
    #--------------------------------------
    async def receive_messages(self):
        try:
            async for message in self.ws:
                print("Received message:", message)
                await self.on_tick(message)

        except Exception as e:
            print("RECEIVE ERROR:", e)
            self.connected = False
            logger.exception(f"Receive error: {e}")


    # ------------------------
    # Subscription
    # ------------------------
    async def subscribe(self, tokens):
        """
        Subscribe instrument tokens.

        Args:
            tokens (list[str]): List of instrument tokens.
        """
        print("SUBSCRIBE OBJECT:", id(self))
        print("Connected:", self.connected)

        if not self.connected:
            logger.warning("WebSocket is not connected.")
            return

        if not tokens:
            logger.warning("No tokens provided for subscription.")
            return

        # Remove already subscribed tokens
        new_tokens = list(set(tokens) - self.subscribed_tokens)

        if not new_tokens:
            logger.info("All tokens are already subscribed.")
            return


        for symbol in new_tokens:
            msg = {"type": "subscribe", "symbol": symbol}
            # print("Sending:", msg)
            await self.ws.send(json.dumps(msg))

        self.subscribed_tokens.update(new_tokens)

    #--------------------------------------
    # unsubscribe
    #--------------------------------------
    async def unsubscribe(self, tokens):
        """
        Unsubscribe instrument tokens.

        Args:
            tokens (list[str]): List of instrument tokens.
        """

        if not self.connected:
            logger.warning("WebSocket is not connected.")
            return

        if not tokens:
            logger.warning("No tokens provided for unsubscription.")
            return

        # Only unsubscribe tokens that are currently subscribed
        remove_tokens = list(set(tokens).intersection(self.subscribed_tokens))

        if not remove_tokens:
            logger.info("None of the tokens are currently subscribed.")
            return

        for symbol in remove_tokens:
            await self.ws.send(json.dumps({"type": "unsubscribe", "symbol": symbol}))

        self.subscribed_tokens.difference_update(remove_tokens)

    # ------------------------
    # Incoming Events
    # ------------------------

    async def on_connect(self):
        """
        Called after websocket connection.
        """

        self.connected = True
        self.connected_at = datetime.utcnow()

        logger.info("WebSocket connected successfully.")

        # Re-subscribe previously subscribed tokens
        if self.subscribed_tokens:
            self.subscribe(list(self.subscribed_tokens))

    #=====================================
        # tick
    #=====================================
    async def on_tick(self, message):

        # broker = self.broker_service.get_broker()
        # if broker is None:
        #     logger.warning("Broker not connected.")
        #     return

        print("Received Tick")
        print(message)

        data = json.loads(message)

        # Ignore ping messages
        if data.get("type") != "trade":
            return

        for tick in data["data"]:

            # print("Raw Tick:", tick)

            # Finnhub -> App Format
            app_tick = {
                "symbol": tick["s"],
                "ltp": tick["p"],
                "volume": tick["v"],
                "timestamp": tick["t"],
            }

            # print("App Tick:", app_tick)

            # Update market data
            await self.market_service.update_tick(app_tick)

            # Generate strategy signal
            signal = await self.strategy_service.generate_signal(app_tick)

            # Send to frontend
            for client in self.clients:
                asyncio.create_task(
                    client.send_signal(app_tick)
                )

            self.last_tick_time = datetime.utcnow().strftime("%H:%M:%S")
            self.total_ticks += 1

            logger.info(f"Tick Received: {app_tick}")
            logger.info(f"Signal Generated: {signal}")

    #=====================================
    # order update
    # ====================================     
    async def on_order_update(self, message):
        """
        Called whenever broker sends an order update.
        """

        try:
            # Convert JSON string to dictionary
            order_data = json.loads(message)

            logger.info(f"Order Update Received: {order_data}")

            # Update order status in database
            self.order_service.handle_order_update(order_data)

        except json.JSONDecodeError:
            logger.error("Failed to decode order update.")

        except Exception as e:
            logger.exception(f"Error processing order update: {e}")
            
    # --------------------------------
    #error
    # ---------------------------------
    async def on_error(self, error):
        """
        Called whenever a websocket error occurs.
        """

        self.connected = False

        logger.exception(f"WebSocket Error: {error}")

        logger.info("Waiting for automatic reconnect...")


    # --------------------------------
    # close
    # ---------------------------------
    async def on_close(self):
        """
        Called whenever the websocket connection is closed.
        """

        self.connected = False

        logger.warning("WebSocket connection closed.")

        # Reconnect only if the application is not shutting down
        if not self.stop_event.is_set():
            logger.info("Attempting to reconnect...")
            self.reconnect()

    # ------------------------
    # Reconnection
    # ------------------------

    async def reconnect(self):
        """
        Reconnect websocket.
        """

        # Don't reconnect if application is stopping
        if self.stop_event.is_set():
            logger.info("Reconnect cancelled. Shutdown in progress.")
            return

        # Already connected
        if self.connected:
            logger.info("WebSocket is already connected.")
            return

        logger.info("Reconnecting WebSocket in 5 seconds...")

        await asyncio.sleep(5)
        await self.connect()

        try:
            # Close existing connection if any
            if self.ws:
                await self.ws.close()

            await self.connect()

            logger.info("Reconnect initiated.")

        except Exception as e:
            logger.exception(f"Reconnect failed: {e}")

    
    # ---------------------------------
    # websocket status
    # --------------------------------
    async def get_status(self):
        """
        Dashboard websocket status.
        """

        uptime = 0

        if self.connected and self.connected_at:

            uptime = int(
                (datetime.utcnow() - self.connected_at).total_seconds()
            )

        return {

            "connected": self.connected,

            "connection_status":
                "Connected" if self.connected else "Disconnected",

            "market_feed":
                "Running" if self.connected else "Stopped",

            "subscribed_tokens":
                len(self.subscribed_tokens),

            "last_tick_time":
                self.last_tick_time,

            "total_ticks":
                self.total_ticks,

            "thread_alive":
                self.ws_thread.is_alive()
                if self.ws_thread
                else False,

            "uptime_seconds":
                uptime
        }