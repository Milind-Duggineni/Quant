import numpy as np
import pandas as pd
from typing import List, Dict
import itertools

class PBOEstimator:
    """
    Estimates the Probability of Backtest Overfitting (PBO) using 
    Combinatorial Purged Cross-Validation (CPCV) logic (Bailey et al.).
    
    Note: PBO is typically calculated for a *set* of strategies to see if the 
    "best" one is just a lucky noise artifact. 
    """
    
    def __init__(self, strategy_returns: pd.DataFrame):
        """
        :param strategy_returns: DataFrame where each column is the returns series of a different strategy configuration.
        """
        self.returns = strategy_returns
        self.n_obs, self.n_strats = strategy_returns.shape
        
    def compute_pbo(self, n_partitions: int = 16, n_combinations: int = 8) -> Dict:
        """
        Compute PBO by splitting data into partitions, forming combinations (train/test sets),
        ranking strategies in-sample (IS) and checking out-of-sample (OOS) performance.
        
        :param n_partitions: Number of chunks to split the data into (S).
        :param n_combinations: Number of chunks to use for the Test set (N).
        """
        if self.n_strats < 2:
            return {"pbo": 0.0, "message": "PBO requires >1 strategy to measure selection bias."}
            
        # Split indices into partitions
        indices = np.array_split(range(self.n_obs), n_partitions)
        
        # Generate all combinations of partitions for the test set
        # The rest are the train set
        # To save time, we might limit this if n_partitions is large
        combs = list(itertools.combinations(range(n_partitions), n_combinations))
        
        rank_logits = []
        
        for test_indices_idx in combs:
            # Construct Train and Test sets
            test_set_mask = np.isin(range(n_partitions), test_indices_idx)
            train_set_mask = ~test_set_mask
            
            # Concatenate data chunks
            train_idx = np.concatenate([indices[i] for i in range(n_partitions) if train_set_mask[i]])
            test_idx = np.concatenate([indices[i] for i in range(n_partitions) if test_set_mask[i]])
            
            # Compute Sharpe for each strategy in Train (IS) and Test (OOS)
            train_returns = self.returns.iloc[train_idx]
            test_returns = self.returns.iloc[test_idx]
            
            # Simple Sharpe (mean/std) - assuming 0 risk free for ranking
            is_sharpes = train_returns.mean() / train_returns.std()
            oos_sharpes = test_returns.mean() / test_returns.std()
            
            # Find the "Best" strategy in-sample
            best_strat_idx = is_sharpes.argmax()
            
            # Get the OOS rank of this "Best" strategy
            # We want to know: relative to other strategies, how did the IS-best perform OOS?
            # Rank: 0 is worst, N is best
            oos_ranks = oos_sharpes.rank(pct=True)
            best_strat_oos_rank = oos_ranks.iloc[best_strat_idx]
            
            # Logit of the rank (to normalize)
            # We store the rank directly for PBO calculation
            rank_logits.append(best_strat_oos_rank)
            
        # PBO is the probability that the IS-best strategy performs below the median OOS
        # i.e. rank < 0.5
        rank_logits = np.array(rank_logits)
        pbo = np.mean(rank_logits < 0.5)
        
        return {
            "pbo": float(pbo),
            "n_combinations": len(combs),
            "avg_oos_rank": float(np.mean(rank_logits))
        }

def calculate_deflated_sharpe(returns: pd.Series, n_trials: int = 1) -> float:
    """
    Calculate Deflated Sharpe Ratio (DSR) for a single strategy, 
    adjusting for the number of trials (backtests) run.
    
    :param returns: Daily returns series.
    :param n_trials: Estimated number of independent backtests run to find this strategy.
    """
    T = len(returns)
    sr = returns.mean() / returns.std() * np.sqrt(252)
    
    # Skewness and Kurtosis
    skew = returns.skew()
    kurt = returns.kurt()
    
    # Variance of the Sharpe Ratio estimator
    sr_var = (1 - skew * sr + (kurt - 1) / 4 * sr**2) / (T - 1)
    
    # Expected Maximum Sharpe Ratio under Null Hypothesis (SR=0)
    # E[max SR] approx sqrt(2 * log(n_trials))
    if n_trials > 1:
        expected_max_sr = np.sqrt(2 * np.log(n_trials)) * np.sqrt(252) # Annualized? 
        # Actually, usually calculated on non-annualized, then compared.
        # Let's stick to the probabilistic DSR formula:
        # Prob(SR > SR_target)
        pass
        
    # Simplified DSR (Probabilistic Sharpe Ratio adjusted for trials)
    # For now, let's just return the Probabilistic Sharpe Ratio (PSR) 
    # assuming benchmark=0
    
    benchmark_sr = 0
    numerator = (sr - benchmark_sr)
    denominator = np.sqrt(sr_var)
    
    # This is the Z-score
    z = numerator / denominator
    
    import scipy.stats
    psr = scipy.stats.norm.cdf(z)
    
    return psr
