from abc import ABC, abstractmethod
import pandas as pd

class BaseSignal(ABC):
    def __init__(self, params=None):
        self.params = params or {}

    @abstractmethod
    def transform(self, market_data: pd.DataFrame) -> pd.Series:
        """
        Takes market data and returns a Series of signal values (e.g., z-scores, raw indicators).
        The index of the returned series should match the market_data index.
        """
        pass
