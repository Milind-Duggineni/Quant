import numpy as np
import pandas as pd
from typing import Tuple, List, Dict

class MonteCarloSimulator:
    """
    Monte Carlo simulator for estimating the probability of future success
    based on Out-of-Sample (OOS) returns.
    
    Features:
    - Parametric simulation (Geometric Brownian Motion)
    - Bootstrap simulation (Resampling from historical returns)
    - Injection of execution costs and stress events
    """
    
    def __init__(self, returns: pd.Series):
        """
        :param returns: Series of daily log-returns (or simple returns) from OOS backtest.
        """
        self.returns = returns
        self.mean = returns.mean()
        self.std = returns.std()
        
    def simulate_parametric(self, 
                          n_sims: int = 1000, 
                          horizon_days: int = 252, 
                          initial_capital: float = 100000.0,
                          cost_bps: float = 5.0) -> Dict:
        """
        Run parametric Monte Carlo simulation assuming Normal distribution.
        """
        dt = 1/252
        # Drift and diffusion
        mu = self.mean * 252
        sigma = self.std * np.sqrt(252)
        
        # Costs per day (simplified approximation: assume 1 turnover per day or similar)
        # Better: subtract cost from drift
        # If cost_bps is per trade, and we trade daily:
        daily_cost = cost_bps / 10000
        mu_net = mu - (daily_cost * 252) 
        
        # Simulation
        # S_t = S_0 * exp((mu - 0.5*sigma^2)*t + sigma*W_t)
        
        final_values = []
        success_count = 0
        
        for _ in range(n_sims):
            # Brownian motion
            W = np.random.normal(0, np.sqrt(horizon_days/252), 1)[0]
            
            # Geometric Brownian Motion formula for T
            ret = (mu_net - 0.5 * sigma**2) * (horizon_days/252) + sigma * W
            final_val = initial_capital * np.exp(ret)
            
            final_values.append(final_val)
            if final_val > initial_capital:
                success_count += 1
                
        final_values = np.array(final_values)
        
        return {
            "p_success": success_count / n_sims,
            "mean_final_equity": np.mean(final_values),
            "median_final_equity": np.median(final_values),
            "var_95": np.percentile(final_values, 5), # Value at Risk (5th percentile)
            "max_equity": np.max(final_values),
            "min_equity": np.min(final_values)
        }

    def simulate_bootstrap(self, 
                         n_sims: int = 1000, 
                         horizon_days: int = 252, 
                         initial_capital: float = 100000.0,
                         cost_bps: float = 5.0,
                         stress_prob: float = 0.01,
                         stress_impact: float = -0.05) -> Dict:
        """
        Run Bootstrap simulation by resampling historical returns.
        Includes optional 'stress events' (e.g., 1% chance of a 5% drop).
        """
        daily_cost = cost_bps / 10000
        
        final_values = []
        success_count = 0
        
        returns_array = self.returns.values
        
        for _ in range(n_sims):
            # Resample returns with replacement
            sim_returns = np.random.choice(returns_array, size=horizon_days, replace=True)
            
            # Apply costs
            sim_returns = sim_returns - daily_cost
            
            # Inject stress events
            # Create a mask for stress days
            stress_mask = np.random.random(horizon_days) < stress_prob
            sim_returns[stress_mask] += stress_impact
            
            # Calculate cumulative return
            cum_ret = np.prod(1 + sim_returns)
            final_val = initial_capital * cum_ret
            
            final_values.append(final_val)
            if final_val > initial_capital:
                success_count += 1
                
        final_values = np.array(final_values)
        
        return {
            "p_success": success_count / n_sims,
            "mean_final_equity": np.mean(final_values),
            "median_final_equity": np.median(final_values),
            "var_95": np.percentile(final_values, 5),
            "max_equity": np.max(final_values),
            "min_equity": np.min(final_values)
        }
