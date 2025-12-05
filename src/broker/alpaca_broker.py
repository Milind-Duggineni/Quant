import os
from typing import List, Optional
from datetime import datetime
from src.broker.base_broker import BaseBroker
from src.broker.order_models import Order, Position, Account, OrderStatus, OrderSide, OrderType, AssetType

# You would typically install alpaca-py: pip install alpaca-py
# For this blueprint, we will mock the calls or use requests if the lib isn't there.
# Let's assume we use the official library structure but wrap it.
# To avoid dependency hell right now, I'll implement a REST wrapper using requests.

import requests

class AlpacaBroker(BaseBroker):
    def __init__(self, api_key: str, secret_key: str, paper: bool = True):
        self.api_key = api_key
        self.secret_key = secret_key
        self.base_url = "https://paper-api.alpaca.markets" if paper else "https://api.alpaca.markets"
        self.headers = {
            "APCA-API-KEY-ID": self.api_key,
            "APCA-API-SECRET-KEY": self.secret_key
        }
        
    def connect(self):
        # Test connection
        try:
            self.get_account()
            print("Connected to Alpaca Broker.")
        except Exception as e:
            print(f"Failed to connect to Alpaca: {e}")
            raise

    def get_account(self) -> Account:
        if self.api_key == "PK_DUMMY":
            return Account(
                id="ACC_DUMMY",
                cash=100000.0,
                equity=100000.0,
                buying_power=200000.0,
                currency="USD"
            )

        url = f"{self.base_url}/v2/account"
        r = requests.get(url, headers=self.headers)
        r.raise_for_status()
        data = r.json()
        
        return Account(
            id=data['id'],
            cash=float(data['cash']),
            equity=float(data['equity']),
            buying_power=float(data['buying_power']),
            currency=data['currency']
        )

    def get_positions(self) -> List[Position]:
        if self.api_key == "PK_DUMMY":
            # Return empty list or mock positions for testing
            return []

        url = f"{self.base_url}/v2/positions"
        r = requests.get(url, headers=self.headers)
        r.raise_for_status()
        data = r.json()
        
        positions = []
        for p in data:
            positions.append(Position(
                symbol=p['symbol'],
                qty=float(p['qty']),
                avg_entry_price=float(p['avg_entry_price']),
                current_price=float(p['current_price']),
                market_value=float(p['market_value']),
                unrealized_pnl=float(p['unrealized_pl']),
                asset_type=AssetType.STOCK # Alpaca is mostly stock/crypto
            ))
        return positions

    def place_order(self, order: Order) -> Order:
        if self.api_key == "PK_DUMMY":
            import uuid
            order.broker_order_id = str(uuid.uuid4())
            order.status = OrderStatus.SUBMITTED
            print(f"MOCK BROKER: Placed order {order.symbol} {order.side} {order.qty}")
            return order

        url = f"{self.base_url}/v2/orders"
        payload = {
            "symbol": order.symbol,
            "qty": order.qty,
            "side": order.side.lower(),
            "type": order.order_type.lower(),
            "time_in_force": "day"
        }
        if order.order_type == OrderType.LIMIT:
            payload["limit_price"] = order.limit_price
            
        r = requests.post(url, json=payload, headers=self.headers)
        r.raise_for_status()
        data = r.json()
        
        # Update order with broker ID and status
        order.broker_order_id = data['id']
        order.status = OrderStatus.SUBMITTED
        return order

    def cancel_order(self, order_id: str):
        if self.api_key == "PK_DUMMY":
            print(f"MOCK BROKER: Cancelled order {order_id}")
            return

        # Note: this expects broker_order_id
        url = f"{self.base_url}/v2/orders/{order_id}"
        requests.delete(url, headers=self.headers)

    def get_order_status(self, order_id: str) -> Order:
        if self.api_key == "PK_DUMMY":
            # Mock status check
            return Order(
                symbol="MOCK",
                qty=0,
                side=OrderSide.BUY,
                status=OrderStatus.FILLED
            )

        url = f"{self.base_url}/v2/orders/{order_id}"
        r = requests.get(url, headers=self.headers)
        r.raise_for_status()
        data = r.json()
        
        # Map status
        status_map = {
            "new": OrderStatus.SUBMITTED,
            "filled": OrderStatus.FILLED,
            "partially_filled": OrderStatus.PARTIALLY_FILLED,
            "canceled": OrderStatus.CANCELLED,
            "rejected": OrderStatus.REJECTED
        }
        
        # Return a partial order object or update existing
        # For now, just return a dummy with status
        o = Order(
            symbol=data['symbol'],
            qty=float(data['qty']),
            side=OrderSide[data['side'].upper()],
            status=status_map.get(data['status'], OrderStatus.PENDING)
        )
        return o
