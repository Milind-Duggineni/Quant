from abc import ABC, abstractmethod
from typing import List, Optional
from src.broker.order_models import Order, Position, Account

class BaseBroker(ABC):
    """
    Abstract base class for all broker implementations.
    """
    
    @abstractmethod
    def connect(self):
        """Connect to the broker API."""
        pass
        
    @abstractmethod
    def get_account(self) -> Account:
        """Get current account balance and equity."""
        pass
        
    @abstractmethod
    def get_positions(self) -> List[Position]:
        """Get all open positions."""
        pass
        
    @abstractmethod
    def place_order(self, order: Order) -> Order:
        """Submit an order to the broker."""
        pass
        
    @abstractmethod
    def cancel_order(self, order_id: str):
        """Cancel a pending order."""
        pass
        
    @abstractmethod
    def get_order_status(self, order_id: str) -> Order:
        """Get the latest status of an order."""
        pass
