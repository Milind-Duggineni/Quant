from typing import List, Dict, Optional
from pydantic import BaseModel
from src.broker.order_models import AssetType

class Asset(BaseModel):
    symbol: str
    asset_type: AssetType
    name: Optional[str] = None
    min_tick: float = 0.01
    multiplier: float = 1.0 # 100 for options, 1 for stocks
    
class Universe:
    """
    Manages the universe of assets to trade.
    """
    def __init__(self):
        self.assets: Dict[str, Asset] = {}
        
    def add_asset(self, symbol: str, asset_type: AssetType = AssetType.STOCK, **kwargs):
        asset = Asset(symbol=symbol, asset_type=asset_type, **kwargs)
        self.assets[symbol] = asset
        
    def get_assets(self, asset_type: Optional[AssetType] = None) -> List[Asset]:
        if asset_type:
            return [a for a in self.assets.values() if a.asset_type == asset_type]
        return list(self.assets.values())
        
    def load_defaults(self):
        """Load a default set of liquid assets."""
        # Stocks
        for s in ["AAPL", "MSFT", "GOOGL", "TSLA", "NVDA", "AMD", "SPY", "QQQ"]:
            self.add_asset(s, AssetType.STOCK)
            
        # Crypto
        for c in ["BTC/USD", "ETH/USD"]:
            self.add_asset(c, AssetType.CRYPTO)
            
        # Options (Mock examples)
        self.add_asset("SPY231215C450", AssetType.OPTION, multiplier=100)
