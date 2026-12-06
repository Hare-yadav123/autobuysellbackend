from pydantic import BaseModel


class RiskSettings(BaseModel):
    auto_trading_enabled: bool
    max_positions: int
    max_daily_loss: float
    order_size: float
    max_position_size: float