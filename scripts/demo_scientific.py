import pandas as pd
import numpy as np
from src.validation.monte_carlo import MonteCarloSimulator
from src.risk.sizing import RiskSizing, RiskChecks
from src.validation.pbo import PBOEstimator

def run_demo():
    print("--- Scientific Validation Demo ---")
    
    # 1. Load sample backtest results (or generate synthetic)
    # Generating synthetic OOS returns for demo
    np.random.seed(42)
    n_days = 252
    # Strategy with slight edge: 0.05% daily mean, 1% daily vol
    returns = np.random.normal(0.0005, 0.01, n_days)
    returns_series = pd.Series(returns)
    
    print(f"Synthetic Strategy Stats: Mean={returns.mean():.4f}, Std={returns.std():.4f}")
    
    # 2. Monte Carlo Simulation
    print("\n[1] Running Monte Carlo Simulation...")
    mc = MonteCarloSimulator(returns_series)
    
    # Parametric
    res_param = mc.simulate_parametric(n_sims=1000, cost_bps=5.0)
    print(f"Parametric P(success): {res_param['p_success']:.2%}")
    print(f"Expected Final Equity: ${res_param['mean_final_equity']:,.2f}")
    
    # Bootstrap with Stress
    res_boot = mc.simulate_bootstrap(n_sims=1000, stress_prob=0.01, stress_impact=-0.05)
    print(f"Bootstrap (w/ Stress) P(success): {res_boot['p_success']:.2%}")
    print(f"VaR (95%): ${res_boot['var_95']:,.2f}")
    
    # 3. Kelly Sizing
    print("\n[2] Calculating Kelly Sizing...")
    # Estimate win rate and win/loss from data
    wins = returns[returns > 0]
    losses = returns[returns < 0]
    win_rate = len(wins) / len(returns)
    avg_win = wins.mean()
    avg_loss = abs(losses.mean())
    win_loss_ratio = avg_win / avg_loss
    
    print(f"Win Rate: {win_rate:.2%}")
    print(f"Win/Loss Ratio: {win_loss_ratio:.2f}")
    
    kelly = RiskSizing.kelly_criterion(win_rate, win_loss_ratio)
    half_kelly = RiskSizing.fractional_kelly(win_rate, win_loss_ratio, 0.5)
    
    print(f"Full Kelly Fraction: {kelly:.2%}")
    print(f"Half Kelly Fraction: {half_kelly:.2%}")
    
    # 4. Risk Checks
    print("\n[3] Testing Risk Checks...")
    risk = RiskChecks(max_daily_loss_pct=0.02)
    risk.update_pnl(-1500, 100000) # -1.5%
    print(f"Can trade? {risk.can_trade()}")
    
    risk.update_pnl(-1000, 98500) # Another -1%, total -2.5%
    print(f"Can trade? {risk.can_trade()}")
    
    # 5. PBO (Requires multiple strategies, simulating here)
    print("\n[4] Estimating PBO (Synthetic Multi-Strategy)...")
    # Generate 10 random strategies
    data = {}
    for i in range(10):
        # Random noise strategies
        data[f"strat_{i}"] = np.random.normal(0, 0.01, 500)
    
    df_strats = pd.DataFrame(data)
    pbo_est = PBOEstimator(df_strats)
    res_pbo = pbo_est.compute_pbo(n_partitions=10, n_combinations=5)
    print(f"PBO Estimate: {res_pbo['pbo']:.2%}")
    print("Note: High PBO means the 'best' strategy is likely just lucky.")

if __name__ == "__main__":
    run_demo()
