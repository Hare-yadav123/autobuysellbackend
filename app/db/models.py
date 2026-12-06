from sqlalchemy import Column, Integer, String, DateTime,ForeignKey, Boolean, UniqueConstraint,Numeric,Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.database import Base
from app.enum.order_enum import OrderSide,OrderType,OrderStatus
# user model
class User(Base):

    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    
    username = Column(
        String(100),
        unique = True,
        nullable = False
        )
    
    email = Column(
        String(100), 
        unique=True, 
        index=True
        )
    
    password = Column(
        String(255),
        nullable=False
        )
    
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        server_onupdate=func.now(),
        nullable=False
    )

    password_reset_tokens = relationship(
        "PasswordResetToken",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    brokers = relationship(
        "Broker",
        back_populates="user",
        cascade="all, delete-orphan"
    )


class PasswordResetToken(Base):

    __tablename__ = "password_reset_tokens"

    id = Column(Integer, primary_key=True)
    token_hash = Column(
        String(64), 
        nullable=False,
          index=True
        )
    user_id = Column(
        Integer, 
        ForeignKey("users.id",ondelete="CASCADE"),
        nullable=False,
        index=True
        )  
    expires_at = Column(
        DateTime(timezone=True),
        nullable=False
    )
    created_at = Column(
        DateTime(timezone=True),
          server_default=func.now(),
            nullable=False
        )
    user = relationship(
        "User",
        back_populates="password_reset_tokens"
        )
    

# Broker account Model
class Broker(Base):

    __tablename__ = "brokers"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    __table_args__ = (UniqueConstraint("user_id", "broker_name"),)
    broker_name = Column(String(50), nullable=False)
    broker_user_id = Column(String(50), nullable=False)
    client_id = Column(String(255), nullable=False)
    access_token = Column(String(255), nullable=False)
    refresh_token = Column(String(255), nullable=True)
    token_expiry = Column(DateTime(timezone=True), nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)
    last_connected_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), server_onupdate=func.now(), nullable=False)
    user = relationship("User", back_populates="brokers")
    orders = relationship("Order", back_populates="broker")


# Order model
class Order(Base):

    __tablename__ = "orders"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"),index=True, nullable=False)
    broker_id = Column(Integer, ForeignKey("brokers.id",ondelete="CASCADE"),index=True, nullable=False)
    broker_order_id = Column(String(50),unique=True,nullable=False)
    symbol = Column(String(50), nullable=False)
    side  = Column(Enum(OrderSide), nullable=False)
    order_type = Column(Enum(OrderType), nullable=False)
    quantity = Column(Integer, nullable=False)
    price = Column(Numeric(10,2), nullable=False)
    status = Column(Enum(OrderStatus),index=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), server_onupdate=func.now(), nullable=False)
    broker = relationship("Broker", back_populates="orders")