from sqlalchemy.orm import Session
from app.db.models import Order, Broker
from app.schemas.order_schemas import OrderCreate,OrderUpdateStatus,OrderFilter
from app.enum.order_enum import OrderStatus

# create_order()

def order_created(
    db: Session,
    broker: Broker,
    order: OrderCreate,
    broker_response: dict,
):
    db_order = Order(
        user_id=broker.user_id,  # Adjust if user relation differs
        broker_id=broker.id,
        broker_order_id=broker_response["order_id"],
        symbol=order.symbol,
        side=order.side,
        order_type=order.order_type,
        quantity=order.quantity,
        price=order.price,
        status=OrderStatus.PENDING,
    )

    try:
        db.add(db_order)
        db.commit()
        db.refresh(db_order)
        return db_order

    except Exception:
        db.rollback()
        raise


# get_order()
def get_order(db:Session,order_id:int):

    return db.query(Order).filter(
        Order.id == order_id
        ).first()

# update_order_status()
def update_order_status(
    db: Session,
    order_id: int,
    status: OrderUpdateStatus,
):
    order = get_order(db, order_id)

    if order is None:
        raise ValueError(f"Order {order_id} not found")

    order.status = status.status

    db.commit()
    db.refresh(order)

    return order

# list_orders()
def list_orders(db:Session,user_id:int,order_filter:OrderFilter):

    query= db.query(Order).filter(
        Order.user_id == user_id
        ).all()

    if order_filter.symbol:
        query = db.query(Order.symbol).filter(order_filter.symbol)
    
    if order_filter.side:
        query = db.query(Order.side).filter(order_filter.side)

    if order_filter.status:
        query = db.query(Order.status).filter(order_filter.status)

    return query
# delete_order()

def delete_order(db:Session,order_id:int):

    order = get_order(db,order_id)
    db.delete(order)
    db.commit()