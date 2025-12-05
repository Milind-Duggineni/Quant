import pandas as pd
import numpy as np
from .base_signal import BaseSignal

class MomentumSignal(BaseSignal):
    def transform(self, market_data: pd.DataFrame) -> pd.Series:
        """
        Calculates momentum based on returns over a lookback window.
        """
        window = self.params.get('window', 20)
        
        # Calculate returns
        returns = market_data['close'].pct_change(window)
        
        # Optional: Z-score normalization
        if self.params.get('zscore', False):
            rolling_mean = returns.rolling(window=252).mean()
            rolling_std = returns.rolling(window=252).std()
            z_score = (returns - rolling_mean) / rolling_std
            return z_score.fillna(0)
            
        return returns.fillna(0)
