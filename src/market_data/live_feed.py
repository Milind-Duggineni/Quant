from abc import ABC, abstractmethod
from typing import Callable, Dict, Any

class LiveFeed(ABC):
    """
    Abstract base class for live market data feeds.
    """
    
    def __init__(self):
        self.callbacks: list[Callable[[Dict[str, Any]], None]] = []
        
    def subscribe(self, callback: Callable[[Dict[str, Any]], None]):
        """Subscribe a callback function to receive ticks."""
        self.callbacks.append(callback)
        
    def emit(self, tick: Dict[str, Any]):
        """Emit a tick to all subscribers."""
        for cb in self.callbacks:
            cb(tick)
            
    @abstractmethod
    def connect(self, symbols: list[str]):
        """Connect to the feed and subscribe to symbols."""
        pass
        
    @abstractmethod
    def disconnect(self):
        """Disconnect from the feed."""
        pass
