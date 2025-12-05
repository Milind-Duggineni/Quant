import pytest
from src.risk.metrics import calculate_sharpe_ratio
import pandas as pd
import numpy as np

def test_sharpe_ratio():
    returns = pd.Series([0.01, 0.02, -0.01, 0.03, 0.01])
    sharpe = calculate_sharpe_ratio(returns)
    assert isinstance(sharpe, float)
    assert sharpe > 0

def test_sharpe_zero_vol():
    returns = pd.Series([0.01, 0.01, 0.01])
    sharpe = calculate_sharpe_ratio(returns)
    assert sharpe == 0.0
