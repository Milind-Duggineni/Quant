import numpy as np

class RiskSizing:
    """
    Modules for position sizing and risk limits.
    """
    
    @staticmethod
    def kelly_criterion(win_rate: float, win_loss_ratio: float) -> float:
        """
        Calculate Kelly Fraction f* = p - q/b
        :param win_rate: Probability of winning (p)
        :param win_loss_ratio: Avg Win / Avg Loss (b)
        :return: Optimal fraction of capital to bet
        """
        if win_loss_ratio <= 0:
            return 0.0
        
        p = win_rate
        q = 1 - p
        b = win_loss_ratio
        
        f_star = p - (q / b)
        return max(0.0, f_star)
    
    @staticmethod
    def fractional_kelly(win_rate: float, win_loss_ratio: float, fraction: float = 0.5) -> float:
        """
        Calculate Fractional Kelly (safer).
        """
        return fraction * RiskSizing.kelly_criterion(win_rate, win_loss_ratio)
    
    @staticmethod
    def volatility_sizing(target_vol: float, current_vol: float, capital: float) -> float:
        """
        Calculate position size to target a specific volatility.
        Size = (Target Vol / Current Vol) * Capital
        """
        if current_vol == 0:
            return 0.0
        return (target_vol / current_vol) * capital

class RiskChecks:
    """
    Pre-trade risk checks.
    """
    
    def __init__(self, max_daily_loss_pct: float = 0.02, max_drawdown_pct: float = 0.10):
        self.max_daily_loss_pct = max_daily_loss_pct
        self.max_drawdown_pct = max_drawdown_pct
        self.daily_pnl = 0.0
        self.peak_equity = 0.0
        self.current_equity = 0.0
        self.kill_switch_active = False
        
    def update_pnl(self, pnl: float, equity: float):
        self.daily_pnl += pnl
        self.current_equity = equity
        self.peak_equity = max(self.peak_equity, equity)
        
        # Check triggers
        self.check_daily_loss()
        self.check_drawdown()
        
    def check_daily_loss(self):
        loss_pct = -self.daily_pnl / self.current_equity if self.current_equity > 0 else 0
        if loss_pct > self.max_daily_loss_pct:
            self.kill_switch_active = True
            print(f"RISK ALERT: Daily loss limit hit ({loss_pct:.2%}). Kill switch ACTIVATED.")
            
    def check_drawdown(self):
        dd = (self.peak_equity - self.current_equity) / self.peak_equity if self.peak_equity > 0 else 0
        if dd > self.max_drawdown_pct:
            self.kill_switch_active = True
            print(f"RISK ALERT: Max drawdown limit hit ({dd:.2%}). Kill switch ACTIVATED.")
            
    def can_trade(self) -> bool:
        return not self.kill_switch_active
