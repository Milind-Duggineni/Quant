import pandas as pd
import numpy as np
from .base_strategy import BaseStrategy
from src.signals.momentum import MomentumSignal
from src.signals.mean_reversion import MeanReversionSignal

class MultiFactorStrategy(BaseStrategy):
    def generate_signals(self, market_data: pd.DataFrame) -> pd.DataFrame:
        """
        Combines Momentum and Mean Reversion signals.
        """
        signals_list = []
        
        # Initialize signals
        mom_signal = MomentumSignal(params={'window': self.params.get('mom_window', 20), 'zscore': True})
        mr_signal = MeanReversionSignal(params={'window': self.params.get('mr_window', 20)})
        
        for symbol, group in market_data.groupby('symbol'):
            df = group.copy().sort_values('date')
            
            s1 = mom_signal.transform(df)
            s2 = mr_signal.transform(df)
            
            # Combine signals (simple average for now)
            # In production, this would use weights from an optimizer or ML model
            combined_raw = (s1 + s2) / 2.0
            
            # Discretize to 1, -1, 0
            df['signal'] = 0.0
            df.loc[combined_raw > 0.5, 'signal'] = 1.0
            df.loc[combined_raw < -0.5, 'signal'] = -1.0
            
            signals_list.append(df[['date', 'symbol', 'signal']])
            
        return pd.concat(signals_list)
