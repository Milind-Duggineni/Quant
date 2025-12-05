from pydantic import BaseModel
from typing import Optional
from enum import Enum
from datetime import datetime

class AssetType(str, Enum):
    STOCK = "STOCK"
    OPTION = "OPTION"
    FUTURE = "FUTURE"
    CRYPTO = "CRYPTO"

class OrderSide(str, Enum):
    BUY = "BUY"
    SELL = "SELL"

class OrderType(str, Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP = "STOP"

class OrderStatus(str, Enum):
    PENDING = "PENDING"
    SUBMITTED = "SUBMITTED"
    FILLED = "FILLED"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"

class Order(BaseModel):
    """
    Standardized Order object for all brokers.
    """
    id: Optional[str] = None
    symbol: str
    asset_type: AssetType = AssetType.STOCK
    qty: float
    side: OrderSide
    order_type: OrderType = OrderType.MARKET
    limit_price: Optional[float] = None
    stop_price: Optional[float] = None
    status: OrderStatus = OrderStatus.PENDING
    filled_qty: float = 0.0
    avg_fill_price: Optional[float] = None
    created_at: datetime = datetime.now()
    updated_at: datetime = datetime.now()
    broker_order_id: Optional[str] = None
    
    # Exit Parameters (Automated Management)
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    time_exit: Optional[datetime] = None
    expiry: Optional[datetime] = None # For Options/Futures

class Position(BaseModel):
    symbol: str
    qty: float
    avg_entry_price: float
    current_price: float
    market_value: float
    unrealized_pnl: float
    asset_type: AssetType = AssetType.STOCK

class Account(BaseModel):
    id: str
    cash: float
    equity: float
    buying_power: float
    currency: str = "USD"
