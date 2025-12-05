import pandas as pd
import numpy as np
import sys
import os

# Add src to path
sys.path.append(os.getcwd())

from src.signals.momentum import MomentumSignal
from src.signals.mean_reversion import MeanReversionSignal
from src.validation.purged_kfold import PurgedKFold
from src.risk.metrics import calculate_sharpe_ratio, calculate_max_drawdown

def run_demo():
    print("--- Phase B & C Verification Demo ---")
    
    # 1. Load Data
    print("\n1. Loading Sample Data...")
    try:
        df = pd.read_csv('data/sample_bars.csv')
        df['date'] = pd.to_datetime(df['date'])
        print(f"Loaded {len(df)} rows.")
    except FileNotFoundError:
        print("Error: data/sample_bars.csv not found. Run scripts/generate_sample_data.py first.")
        return

    # 2. Test Signals
    print("\n2. Testing Signals...")
    mom = MomentumSignal(params={'window': 20, 'zscore': True})
    mr = MeanReversionSignal(params={'window': 20})
    
    # Filter for one symbol for clarity
    symbol_df = df[df['symbol'] == 'AAPL'].copy().sort_values('date')
    
    mom_vals = mom.transform(symbol_df)
    mr_vals = mr.transform(symbol_df)
    
    print(f"Momentum Signal Head:\n{mom_vals.tail(3)}")
    print(f"Mean Reversion Signal Head:\n{mr_vals.tail(3)}")
    
    # 3. Test Risk Metrics
    print("\n3. Testing Risk Metrics...")
    returns = symbol_df['close'].pct_change().dropna()
    sharpe = calculate_sharpe_ratio(returns)
    mdd = calculate_max_drawdown(symbol_df['close'])
    print(f"Sharpe Ratio: {sharpe:.2f}")
    print(f"Max Drawdown: {mdd:.2%}")
    
    # 4. Test Purged K-Fold
    print("\n4. Testing Purged K-Fold...")
    pkf = PurgedKFold(n_splits=3, pct_embargo=0.01)
    X = np.arange(len(symbol_df))
    
    for i, (train_idx, test_idx) in enumerate(pkf.split(X)):
        print(f"Fold {i+1}: Train Size={len(train_idx)}, Test Size={len(test_idx)}")
        # Verify no overlap
        overlap = np.intersect1d(train_idx, test_idx)
        if len(overlap) > 0:
            print(f"  WARNING: Overlap detected! {len(overlap)} indices.")
        else:
            print("  No overlap detected (Purging successful).")
            
    print("\n--- Demo Complete ---")

if __name__ == "__main__":
    run_demo()
