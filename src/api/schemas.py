from pydantic import BaseModel
from typing import List, Dict, Optional

class BacktestConfig(BaseModel):
    initial_capital: float = 100000.0
    start_date: str = "2023-01-01"
    end_date: str = "2023-12-31"
    strategy_params: Dict[str, float] = {"short_window": 20, "long_window": 50}
    slippage_bps: float = 5.0

class PnLPoint(BaseModel):
    date: str
    portfolio_value: float

class BacktestResult(BaseModel):
    run_id: str
    status: str
    total_return: Optional[float] = None
    max_drawdown: Optional[float] = None
    sharpe_ratio: Optional[float] = None
    pnl_history: List[PnLPoint] = []
