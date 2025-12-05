import logging
import threading
import time
from typing import List
from src.broker.base_broker import BaseBroker
from src.broker.order_models import Order, OrderSide, OrderType, OrderStatus, AssetType

logger = logging.getLogger("quantdev.exit_manager")

class ExitManager:
    """
    The 'Auto-Pilot' that manages open positions.
    Runs as a continuous background daemon.
    """
    
    def __init__(self, broker: BaseBroker):
        self.broker = broker
        self.stop_event = threading.Event()
        self.thread = None
        
    def start(self):
        if self.thread and self.thread.is_alive():
            return
        self.stop_event.clear()
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.thread.start()
        logger.info("ExitManager service started.")
        
    def stop(self):
        self.stop_event.set()
        if self.thread:
            self.thread.join()
        logger.info("ExitManager service stopped.")
        
    def _run_loop(self):
        while not self.stop_event.is_set():
            try:
                self.run_checks()
            except Exception as e:
                logger.error(f"Error in ExitManager loop: {e}")
            time.sleep(1) # Check every second
            
    def run_checks(self):
        """
        Iterate through all open positions to check exit conditions.
        """
        positions = self.broker.get_positions()
        for pos in positions:
            self._check_position_rules(pos)

    def _check_position_rules(self, pos):
        # 1. Fetch current price
        current_price = pos.current_price
        entry_price = pos.avg_entry_price
        if entry_price == 0: return
        
        pnl_pct = (current_price - entry_price) / entry_price
        
        # 2. Universal Rules (Hardcoded for demo, should be config-based)
        # Stop Loss (-2%)
        if pnl_pct < -0.02:
            logger.info(f"Stop Loss hit for {pos.symbol} ({pnl_pct:.2%}). Closing...")
            self._close_position(pos, "Stop Loss")
            return
            
        # Take Profit (+5%)
        if pnl_pct > 0.05:
            logger.info(f"Take Profit hit for {pos.symbol} ({pnl_pct:.2%}). Closing...")
            self._close_position(pos, "Take Profit")
            return
            
        # 3. Asset Specific Rules
        if pos.asset_type == AssetType.OPTION:
            self._check_option_rules(pos)
            
    def _check_option_rules(self, pos):
        # Check expiry, theta, etc.
        pass

    def _close_position(self, pos, reason: str):
        """
        Execute market sell to close position.
        """
        side = OrderSide.SELL if pos.qty > 0 else OrderSide.BUY
        qty = abs(pos.qty)
        
        order = Order(
            symbol=pos.symbol,
            qty=qty,
            side=side,
            order_type=OrderType.MARKET,
            asset_type=pos.asset_type
        )
        
        try:
            logger.info(f"Auto-closing {pos.symbol} due to {reason}")
            self.broker.place_order(order)
        except Exception as e:
            logger.error(f"Failed to auto-close {pos.symbol}: {e}")
