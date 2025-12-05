import pandas as pd
import argparse
import json
import os
from datetime import datetime
from src.strategies.multi_factor_strategy import MultiFactorStrategy
from src.backtester.cost_model import CostModel
from src.core.logging_config import logger

class BacktestEngine:
    def __init__(self, config_path):
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        
        self.initial_capital = self.config.get('initial_capital', 100000.0)
        self.start_date = self.config.get('start_date')
        self.end_date = self.config.get('end_date')
        self.data_path = self.config.get('data_path', 'data/sample_bars.csv')
        self.output_dir = self.config.get('output_dir', 'outputs/backtest_demo')
        
        self.strategy = MultiFactorStrategy(params=self.config.get('strategy_params', {}))
        self.cost_model = CostModel(
            slippage_bps=self.config.get('slippage_bps', 5),
            commission_rate=self.config.get('commission_rate', 0.0)
        )
        
    def load_data(self):
        logger.info(f"Loading data from {self.data_path}")
        df = pd.read_csv(self.data_path)
        df['date'] = pd.to_datetime(df['date'])
        if self.start_date:
            df = df[df['date'] >= self.start_date]
        if self.end_date:
            df = df[df['date'] <= self.end_date]
        return df

    def run(self):
        logger.info("Starting backtest...")
        market_data = self.load_data()
        
        # 1. Generate Signals
        logger.info("Generating signals...")
        signals = self.strategy.generate_signals(market_data)
        
        # Merge signals with market data for simulation
        # In a real engine, this would be an event-driven loop
        # Here we do a vectorized simplification for the MVP
        
        sim_data = pd.merge(market_data, signals, on=['date', 'symbol'], how='left').fillna(0)
        
        # 2. Simulate Portfolio
        logger.info("Simulating portfolio...")
        portfolio = {
            'cash': self.initial_capital,
            'holdings': {}, # symbol -> quantity
            'history': []
        }
        
        # Group by date to simulate day-by-day
        dates = sorted(sim_data['date'].unique())
        
        for date in dates:
            daily_data = sim_data[sim_data['date'] == date]
            
            # Mark-to-market value
            current_value = portfolio['cash']
            for sym, qty in portfolio['holdings'].items():
                price = daily_data[daily_data['symbol'] == sym]['close'].values[0] if not daily_data[daily_data['symbol'] == sym].empty else 0
                current_value += qty * price
            
            # Rebalance based on signals
            # Simple logic: Equal weight allocation to active signals
            active_signals = daily_data[daily_data['signal'] != 0]
            
            if not active_signals.empty:
                target_allocation = 1.0 / len(active_signals) # Split capital equally among active signals
                
                for _, row in active_signals.iterrows():
                    sym = row['symbol']
                    signal = row['signal']
                    price = row['close']
                    
                    if price <= 0: continue
                    
                    # Target value for this position
                    target_pos_value = current_value * target_allocation * signal # signal is 1 or -1
                    
                    current_qty = portfolio['holdings'].get(sym, 0)
                    current_pos_value = current_qty * price
                    
                    diff_value = target_pos_value - current_pos_value
                    qty_to_trade = int(diff_value / price)
                    
                    if qty_to_trade != 0:
                        cost = self.cost_model.calculate_cost(price, qty_to_trade)
                        portfolio['cash'] -= (qty_to_trade * price + cost)
                        portfolio['holdings'][sym] = current_qty + qty_to_trade
            
            # Record daily stats
            portfolio['history'].append({
                'date': date,
                'portfolio_value': current_value,
                'cash': portfolio['cash']
            })
            
        # Save results
        self.save_results(portfolio)

    def save_results(self, portfolio):
        os.makedirs(self.output_dir, exist_ok=True)
        history_df = pd.DataFrame(portfolio['history'])
        history_df.to_csv(os.path.join(self.output_dir, 'pnl.csv'), index=False)
        
        # Calculate simple metrics
        total_return = (history_df.iloc[-1]['portfolio_value'] - self.initial_capital) / self.initial_capital
        logger.info(f"Backtest complete. Total Return: {total_return:.2%}")
        logger.info(f"Results saved to {self.output_dir}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', type=str, required=True, help='Path to config json')
    args = parser.parse_args()
    
    engine = BacktestEngine(args.config)
    engine.run()
