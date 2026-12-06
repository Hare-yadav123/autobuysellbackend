from typing import Any

from pydantic import BaseModel


class DashboardResponse(BaseModel):

    broker: dict[str, Any]

    strategy: dict[str, Any]

    orders: dict[str, Any]

    risk: dict[str, Any]

    market: dict[str, Any]

    websocket: dict[str, Any]