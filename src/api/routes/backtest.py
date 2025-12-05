from fastapi import APIRouter, HTTPException
from src.api.schemas import BacktestConfig, BacktestResult
from src.backtester.engine import BacktestEngine
import uuid
import os
import json
import pandas as pd
from src.risk.metrics import calculate_sharpe_ratio, calculate_max_drawdown

router = APIRouter()

@router.post("/run", response_model=BacktestResult)
async def run_backtest(config: BacktestConfig):
    run_id = str(uuid.uuid4())
    output_dir = f"outputs/{run_id}"
    os.makedirs(output_dir, exist_ok=True)
    
    # Save config
    config_path = f"{output_dir}/config.json"
    with open(config_path, 'w') as f:
        json.dump(config.dict(), f)
        
    # Run Backtest (Synchronous for MVP)
    # In production, this should be offloaded to Celery/Redis
    try:
        engine = BacktestEngine(config_path)
        # Override output dir in engine to match run_id
        engine.output_dir = output_dir
        engine.run()
        
        # Load results
        pnl_df = pd.read_csv(f"{output_dir}/pnl.csv")
        pnl_df['date'] = pd.to_datetime(pnl_df['date'])
        
        # Calculate metrics
        returns = pnl_df['portfolio_value'].pct_change().dropna()
        total_return = (pnl_df.iloc[-1]['portfolio_value'] - config.initial_capital) / config.initial_capital
        
        sharpe = calculate_sharpe_ratio(returns)
        mdd = calculate_max_drawdown(pnl_df['portfolio_value'])
        
        # Handle NaNs for JSON serialization
        import math
        if math.isnan(sharpe): sharpe = 0.0
        if math.isnan(mdd): mdd = 0.0
        if math.isnan(total_return): total_return = 0.0
        
        # Format history for chart
        history = pnl_df[['date', 'portfolio_value']].to_dict(orient='records')
        # Convert timestamps to string for JSON and handle NaNs in history
        cleaned_history = []
        for h in history:
            val = h['portfolio_value']
            if math.isnan(val): val = 0.0
            cleaned_history.append({
                'date': h['date'].strftime('%Y-%m-%d'),
                'portfolio_value': val
            })
            
        return BacktestResult(
            run_id=run_id,
            status="completed",
            total_return=total_return,
            sharpe_ratio=sharpe,
            max_drawdown=mdd,
            pnl_history=cleaned_history
        )
        
    except Exception as e:
        import traceback
        traceback.print_exc() # Print stack trace to logs
        raise HTTPException(status_code=500, detail=str(e))
