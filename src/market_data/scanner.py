import pandas as pd
import numpy as np
from typing import List, Dict, Any
from datetime import datetime, timedelta
from src.core.universe import Universe, Asset, AssetType

class MarketScanner:
    """
    Scans the market universe for opportunities.
    Fetches batch data and calculates indicators.
    """
    
    def __init__(self, universe: Universe):
        self.universe = universe
        
    def scan(self) -> Dict[str, pd.DataFrame]:
        """
        Main scan method. Fetches data for all assets in universe.
        Returns a dictionary of DataFrames {symbol: ohlcv_df}.
        """
        results = {}
        assets = self.universe.get_assets()
        
        print(f"Scanning {len(assets)} assets...")
        
        for asset in assets:
            try:
                # In a real system, this would call a data provider (Polygon, Alpaca, etc.)
                # For now, we generate synthetic data or use the mock fetcher
                df = self._fetch_data(asset)
                if df is not None and not df.empty:
                    results[asset.symbol] = df
            except Exception as e:
                print(f"Failed to fetch data for {asset.symbol}: {e}")
                
        return results
        
    def _fetch_data(self, asset: Asset) -> pd.DataFrame:
        """
        Mock data fetcher. Replace with real API call.
        """
        # Generate 100 days of random OHLCV
        dates = pd.date_range(end=datetime.now(), periods=100, freq='D')
        
        # Random walk
        price = 100 + np.cumsum(np.random.randn(100))
        
        df = pd.DataFrame({
            'open': price + np.random.randn(100)*0.5,
            'high': price + np.random.randn(100)*1.0,
            'low': price - np.random.randn(100)*1.0,
            'close': price,
            'volume': np.random.randint(1000, 100000, 100)
        }, index=dates)
        
        return df

    def get_option_chain(self, underlying_symbol: str) -> List[Dict[str, Any]]:
        """
        Fetch option chain for an underlying.
        """
        # Mock option chain
        expiry = datetime.now() + timedelta(days=30)
        strikes = [100, 105, 110, 115, 120]
        chain = []
        
        for k in strikes:
            chain.append({
                "symbol": f"{underlying_symbol}{expiry.strftime('%y%m%d')}C{k}",
                "type": "call",
                "strike": k,
                "expiry": expiry,
                "bid": np.random.uniform(1, 5),
                "ask": np.random.uniform(1.1, 5.1),
                "iv": np.random.uniform(0.2, 0.4),
                "delta": np.random.uniform(0.3, 0.7)
            })
            
        return chain
