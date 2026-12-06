from app.schemas.order_schemas import OrderCreate
from decimal import Decimal

def validate_order(order: OrderCreate):
    
    if order.quantity <= 0:
        raise ValueError("Quantity must be greater than 0.")

    if not order.symbol or not order.symbol.strip():
        raise ValueError("Symbol is required.")

    order_type_str = order.order_type.value if hasattr(order.order_type, 'value') else order.order_type
    
    if order_type_str == "LIMIT":
        if order.price <= Decimal("0.0"):
            raise ValueError("Price must be greater than 0 for LIMIT orders.")

    # ✅ YAHAN SE MARKET WALA CHECK HATA DIYA GAYA HAI
    # Ab agar MARKET order me LTP aayega, toh wo error nahi dega