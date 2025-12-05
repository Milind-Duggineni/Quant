import pandas as pd
import numpy as np
from .base_signal import BaseSignal

class MeanReversionSignal(BaseSignal):
    def transform(self, market_data: pd.DataFrame) -> pd.Series:
        """
        Calculates a mean reversion signal (e.g., -1 * Z-Score of price vs moving average).
        Positive value indicates price is below mean (buy signal).
        """
        window = self.params.get('window', 20)
        
        rolling_mean = market_data['close'].rolling(window=window).mean()
        rolling_std = market_data['close'].rolling(window=window).std()
        
        z_score = (market_data['close'] - rolling_mean) / rolling_std
        
        # Mean reversion: if z-score is high (price > mean), signal should be negative (sell)
        signal = -1 * z_score
        
        return signal.fillna(0)
