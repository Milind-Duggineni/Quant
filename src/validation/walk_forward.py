import pandas as pd
import numpy as np
from src.core.logging_config import logger

class WalkForwardOptimizer:
    def __init__(self, strategy_cls, param_grid, train_window_size, test_window_size):
        self.strategy_cls = strategy_cls
        self.param_grid = param_grid
        self.train_window_size = train_window_size
        self.test_window_size = test_window_size

    def run(self, market_data):
        """
        Rolling walk-forward optimization.
        """
        dates = sorted(market_data['date'].unique())
        n_days = len(dates)
        
        results = []
        
        # Simple grid search loop
        # In production, use sklearn GridSearchCV with PurgedKFold inside the train window
        
        current_idx = self.train_window_size
        
        while current_idx < n_days:
            train_start_idx = current_idx - self.train_window_size
            train_end_idx = current_idx
            test_end_idx = min(current_idx + self.test_window_size, n_days)
            
            train_dates = dates[train_start_idx:train_end_idx]
            test_dates = dates[train_end_idx:test_end_idx]
            
            train_data = market_data[market_data['date'].isin(train_dates)]
            test_data = market_data[market_data['date'].isin(test_dates)]
            
            if test_data.empty:
                break
                
            logger.info(f"Walk-Forward: Train {train_dates[0]}->{train_dates[-1]}, Test {test_dates[0]}->{test_dates[-1]}")
            
            # 1. Optimize on Train
            best_params = self.optimize(train_data)
            
            # 2. Test on Out-of-Sample
            strategy = self.strategy_cls(params=best_params)
            signals = strategy.generate_signals(test_data)
            
            # Store results
            results.append({
                'test_start': test_dates[0],
                'test_end': test_dates[-1],
                'best_params': best_params,
                'signals': signals
            })
            
            current_idx += self.test_window_size
            
        return results

    def optimize(self, train_data):
        # Placeholder for grid search
        # For now, return the first param set
        return self.param_grid[0]
