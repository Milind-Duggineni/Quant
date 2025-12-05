import pandas as pd
import numpy as np
import sys
import os

sys.path.append(os.getcwd())

from src.portfolio.hrp import HRPPortfolio
from src.execution.impact_model import AlmgrenChrissModel
from src.execution.orderbook_simulator import OrderBookSimulator

def run_demo():
    print("--- Phase D Verification Demo ---")
    
    # 1. HRP Portfolio
    print("\n1. Testing HRP Portfolio Optimization...")
    # Generate correlated returns
    np.random.seed(42)
    n_obs = 1000
    n_assets = 5
    returns = pd.DataFrame(np.random.randn(n_obs, n_assets), columns=[f'Asset_{i}' for i in range(n_assets)])
    # Induce correlation
    returns['Asset_1'] = returns['Asset_0'] * 0.8 + np.random.normal(0, 0.2, n_obs)
    
    hrp = HRPPortfolio(returns)
    weights = hrp.optimize()
    print("HRP Weights:")
    print(weights)
    print(f"Sum of weights: {weights.sum():.4f}")
    
    # 2. Almgren-Chriss Impact
    print("\n2. Testing Almgren-Chriss Impact Model...")
    ac = AlmgrenChrissModel(eta=0.1, gamma=0.1)
    cost = ac.calculate_cost(quantity=1000, price=100, volatility=0.02, daily_volume=100000)
    print(f"Estimated Impact Cost for 1000 shares: ${cost:.2f}")
    
    # 3. Order Book Simulator
    print("\n3. Testing Order Book Simulator...")
    lob = OrderBookSimulator()
    
    # Build a book
    print("Building LOB...")
    lob.add_limit_order('sell', 100.05, 500)
    lob.add_limit_order('sell', 100.10, 500)
    lob.add_limit_order('sell', 100.15, 1000)
    
    lob.add_limit_order('buy', 99.95, 500)
    lob.add_limit_order('buy', 99.90, 500)
    
    print(f"Best Bid: {lob.get_best_bid()}, Best Ask: {lob.get_best_ask()}")
    
    # Execute Market Buy
    qty_to_buy = 800
    print(f"Executing Market Buy for {qty_to_buy} shares...")
    avg_price, filled = lob.execute_market_order('buy', qty_to_buy)
    
    print(f"Filled: {filled}, Avg Price: {avg_price:.4f}")
    print(f"Remaining Best Ask: {lob.get_best_ask()}")
    
    # Verify slippage
    # We bought 500 @ 100.05 and 300 @ 100.10
    expected_avg = (500 * 100.05 + 300 * 100.10) / 800
    print(f"Expected Avg Price: {expected_avg:.4f}")
    
    print("\n--- Demo Complete ---")

if __name__ == "__main__":
    run_demo()
