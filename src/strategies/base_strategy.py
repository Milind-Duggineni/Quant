from abc import ABC, abstractmethod
import pandas as pd

class BaseStrategy(ABC):
    def __init__(self, params=None):
        self.params = params or {}

    @abstractmethod
    def generate_signals(self, market_data: pd.DataFrame) -> pd.DataFrame:
        """
        Takes market data (multi-index or similar) and returns a DataFrame of target weights or signals.
        """
        pass
