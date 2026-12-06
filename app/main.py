from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.api.auth_router import router as auth_router
from app.api.broker_router import router as broker_router
from app.api.order_router import router as order_router
from app.api.dashboard_router import router as dashboard_router
from app.api.websocket_router import router as websocket_router
from fastapi.middleware.cors import CORSMiddleware
from app.api.autotrade_router import router as autotrade_router
from app.api.risk_router import router as risk_router
from app.api.market_router import router as market_router
from app.api.strategy_router import router as strategy_router
from app.services.service_container import market_simulation_service,strategy_service   


semulation = market_simulation_service
app = FastAPI()
origins = ["http://localhost:3000",]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



'''@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- APP STARTUP ---
    print("🚀 Starting Market Simulation...")
    await semulation.start()
    await strategy_service.start()
    
    yield  # Yahan aapki FastAPI application run hogi
    
    # --- APP SHUTDOWN ---
    print("🛑 Stopping Market Simulation...")
    await semulation.stop()
    await strategy_service.stop()

# Lifespan ko FastAPI app me pass karein
app = FastAPI(lifespan=lifespan)'''



app.include_router(
    auth_router,
    prefix="/api",
    tags=["Authentication"]
)

app.include_router(
    broker_router,
    prefix="/api",
    tags=["Brokers"]
)

app.include_router(
    order_router,
    prefix="/api",
    tags=["Orders"]
)

app.include_router(
    dashboard_router,
    prefix="/api",
    tags=["Dashboard"]
)

# websocket router
app.include_router(
    websocket_router,
    prefix="/api",
    tags=["WebSocket"]
)

app.include_router(
    autotrade_router,
    prefix="/trade",
    tags=["AutoTrade"]
)

app.include_router(
    risk_router,
    prefix="/api",
    tags=["Risk"]
)


app.include_router(
    market_router,
    prefix="/api/market",
    tags=["Market"]
)


app.include_router(
    strategy_router,
    prefix = "/api",
    tags=["strategy"]
)