from typing import List, Dict
import numpy as np
from src.risk.sizing import RiskSizing

class TradeRanking:
    """
    Ranks potential trades based on expectancy, volatility, and Kelly score.
    Selects the 'Best of the Best'.
    """
    
    @staticmethod
    def rank_trades(signals: List[Dict], max_trades: int = 5) -> List[Dict]:
        """
        Rank signals and return top N.
        Signal expected format: 
        {
            "symbol": "AAPL", 
            "side": "BUY", 
            "expectancy": 0.05, 
            "win_rate": 0.55, 
            "volatility": 0.02
        }
        """
        scored_signals = []
        
        for sig in signals:
            # 1. Calculate Kelly Score
            win_rate = sig.get("win_rate", 0.5)
            # Estimate win/loss ratio from expectancy if not provided
            # Expectancy = (WinRate * AvgWin) - (LossRate * AvgLoss)
            # Simplified scoring: Score = Expectancy / Volatility (Sharpe-like)
            
            expectancy = sig.get("expectancy", 0.0)
            volatility = sig.get("volatility", 0.01)
            
            if volatility == 0:
                score = 0
            else:
                score = expectancy / volatility
                
            # Boost score if Kelly suggests high size
            # (This is a heuristic)
            
            sig["rank_score"] = score
            scored_signals.append(sig)
            
        # Sort by score descending
        scored_signals.sort(key=lambda x: x["rank_score"], reverse=True)
        
        # Return top N
        return scored_signals[:max_trades]
