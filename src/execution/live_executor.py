import logging
from typing import Optional, List, Dict
from src.broker.base_broker import BaseBroker
from src.broker.order_models import Order, OrderSide, OrderType, AssetType, OrderStatus
from src.risk.sizing import RiskChecks

logger = logging.getLogger("quantdev.execution")

class LiveExecutor:
    """
    Handles order execution for live trading.
    - Receives signals
    - Checks risk limits
    - Routes orders to broker
    """
    
    def __init__(self, broker: BaseBroker, risk_checks: RiskChecks):
        self.broker = broker
        self.risk_checks = risk_checks
        self.pending_orders: Dict[str, Order] = {}
        
    def stage_signal(self, signal: dict) -> Optional[str]:
        """
        Stage a signal as a pending order for human approval.
        Returns the internal ID of the staged order.
        """
        symbol = signal.get("symbol")
        side_str = signal.get("side")
        qty = signal.get("qty")
        
        if not (symbol and side_str and qty):
            logger.error(f"Invalid signal: {signal}")
            return None
            
        try:
            side = OrderSide[side_str.upper()]
            # Create a temporary ID for the pending order
            import uuid
            order_id = str(uuid.uuid4())
            
            order = Order(
                id=order_id,
                symbol=symbol,
                qty=float(qty),
                side=side,
                order_type=OrderType.MARKET,
                asset_type=AssetType.STOCK,
                status=OrderStatus.PENDING
            )
            
            self.pending_orders[order_id] = order
            logger.info(f"Order staged for approval: {order_id} - {side} {qty} {symbol}")
            return order_id
            
        except Exception as e:
            logger.error(f"Failed to stage order: {e}")
            print(f"DEBUG: Failed to stage order: {e}")
            import traceback
            traceback.print_exc()
            return None

    def get_pending_orders(self) -> List[Order]:
        return list(self.pending_orders.values())

    def approve_order(self, order_id: str) -> Optional[Order]:
        """Approve and execute a pending order."""
        print(f"DEBUG: Attempting to approve order {order_id}")
        print(f"DEBUG: Current pending orders: {list(self.pending_orders.keys())}")
        
        order = self.pending_orders.get(order_id)
        if not order:
            logger.error(f"Order {order_id} not found.")
            print(f"DEBUG: Order {order_id} not found in pending list.")
            return None
            
        # 1. Risk Checks
        if not self.risk_checks.can_trade():
            logger.warning("Risk checks failed. Kill switch active. Order rejected.")
            print("DEBUG: Risk checks failed.")
            return None
            
        # 2. Place Order
        try:
            logger.info(f"Placing approved order: {order}")
            submitted_order = self.broker.place_order(order)
            logger.info(f"Order submitted: {submitted_order.broker_order_id}")
            
            # Remove from pending
            del self.pending_orders[order_id]
            return submitted_order
        except Exception as e:
            logger.error(f"Failed to submit order to broker: {e}")
            return None

    def reject_order(self, order_id: str):
        """Reject and delete a pending order."""
        if order_id in self.pending_orders:
            del self.pending_orders[order_id]
            logger.info(f"Order rejected: {order_id}")

    def execute_signal(self, signal: dict) -> Optional[Order]:
        """
        Direct execution (bypass approval) - kept for backward compatibility/auto-mode.
        """
        # ... (reuse logic or call stage+approve)
        # For now, let's just stage and immediately approve for "auto" mode
        order_id = self.stage_signal(signal)
        if order_id:
            return self.approve_order(order_id)
        return None
