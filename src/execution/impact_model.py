import numpy as np

class AlmgrenChrissModel:
    def __init__(self, eta=0.1, gamma=0.1, beta=0.6):
        """
        eta: Temporary impact coefficient
        gamma: Permanent impact coefficient
        beta: Impact exponent (usually 0.5 - 1.0)
        """
        self.eta = eta
        self.gamma = gamma
        self.beta = beta

    def calculate_cost(self, quantity, price, volatility, daily_volume):
        """
        Calculate expected execution cost (slippage).
        """
        # Normalize quantity by daily volume
        pct_vol = abs(quantity) / daily_volume if daily_volume > 0 else 0
        
        # Temporary Impact (Slippage)
        # I = eta * sigma * |n/V|^beta
        temp_impact = self.eta * volatility * price * (pct_vol ** self.beta)
        
        # Permanent Impact (Price Move)
        # J = gamma * sigma * n
        # Note: This affects the *next* price, but for single trade cost we often just consider half of it or assume it happens linearly
        perm_impact = self.gamma * volatility * price * pct_vol
        
        # Total cost per share (approximate)
        cost_per_share = temp_impact + (0.5 * perm_impact)
        
        total_cost = cost_per_share * abs(quantity)
        return total_cost
