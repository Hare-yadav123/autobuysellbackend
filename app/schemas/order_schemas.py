from pydantic import BaseModel,ConfigDict,Field
from decimal import Decimal
from datetime import datetime
from app.enum.order_enum import OrderSide,OrderType,OrderStatus


class OrderCreate(BaseModel):
    side : OrderSide
    symbol : str
    order_type : OrderType
    quantity : int
    price : Decimal


class OrderResponse(BaseModel):
    id : int
    broker_order_id : int
    symbol : str
    side : OrderSide
    order_type : OrderType
    price : Decimal
    quantity : int
    created_at : datetime
    updated_at : datetime
    model_config = ConfigDict(from_attributes=True) 


class OrderUpdateStatus(BaseModel):
    status : OrderStatus


class OrderFilter(BaseModel):
    symbol : str | None = None
    side : OrderSide | None = None
    status : OrderStatus | None = None



class OrderModify(BaseModel):
    quantity: int | None = Field(default=None, gt=0)
    price: float | None = Field(default=None, gt=0)
    order_type: str | None = None