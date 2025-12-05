import threading
import time
import random
from typing import List
from src.market_data.live_feed import LiveFeed

class AlpacaFeed(LiveFeed):
    """
    Live feed implementation for Alpaca.
    For this blueprint, we simulate a WebSocket connection with a thread
    generating random ticks, to avoid needing a real API key for the demo.
    """
    
    def __init__(self, api_key: str, secret_key: str, paper: bool = True):
        super().__init__()
        self.api_key = api_key
        self.secret_key = secret_key
        self.running = False
        self.thread = None
        self.symbols = []
        
    def connect(self, symbols: List[str]):
        self.symbols = symbols
        self.running = True
        self.thread = threading.Thread(target=self._run_loop)
        self.thread.daemon = True
        self.thread.start()
        print(f"Connected to Alpaca Feed for {symbols}")
        
    def disconnect(self):
        self.running = False
        if self.thread:
            self.thread.join()
            
    def _run_loop(self):
        """Simulate incoming ticks."""
        while self.running:
            for symbol in self.symbols:
                # Simulate a tick
                price = 100.0 + random.uniform(-1, 1)
                tick = {
                    "symbol": symbol,
                    "price": price,
                    "size": random.randint(1, 100),
                    "timestamp": time.time()
                }
                self.emit(tick)
            time.sleep(1) # 1 tick per second per symbol
