import json
import asyncio
from app.marcket.test_data import market_data, generate_tick


class MarketSimulationService:

    def __init__(self, websocket_service):
        self.ws = websocket_service
        self.running = False
        self.task = None

    async def run(self):

        while self.running:

            for tick in market_data.values():

                if not self.running:
                    break

                updated_tick = generate_tick(tick)

                await self.ws.on_tick(json.dumps(updated_tick))

                await asyncio.sleep(1)


    async def start(self):

        if self.running:
            return

        self.running = True

        self.task = asyncio.create_task(self.run())

    async def stop(self):

        self.running = False

        if self.task:
            await self.task
            self.task = None