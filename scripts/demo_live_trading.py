import time
import logging
from src.broker.alpaca_broker import AlpacaBroker
from src.market_data.alpaca_feed import AlpacaFeed
from src.execution.live_executor import LiveExecutor
from src.risk.sizing import RiskChecks

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("quantdev.live_demo")

def run_live_demo():
    print("--- Live Trading Infrastructure Demo ---")
    
    # 1. Setup Components
    # Using dummy keys for paper trading simulation
    api_key = "PK_DUMMY"
    secret_key = "SK_DUMMY"
    
    logger.info("Initializing Broker...")
    broker = AlpacaBroker(api_key, secret_key, paper=True)
    
    logger.info("Initializing Risk Checks...")
    risk = RiskChecks(max_daily_loss_pct=0.02)
    
    logger.info("Initializing Executor...")
    executor = LiveExecutor(broker, risk)
    
    logger.info("Initializing Data Feed...")
    feed = AlpacaFeed(api_key, secret_key)
    
    # 2. Define Strategy Logic (Callback)
    def on_tick(tick):
        print(f"Tick received: {tick['symbol']} @ {tick['price']:.2f}")
        
        # Simple Logic: Randomly buy if price ends in .00-.10 (just for demo)
        if tick['price'] % 1 < 0.10:
            logger.info(f"Signal generated for {tick['symbol']}")
            signal = {
                "symbol": tick['symbol'],
                "side": "BUY",
                "qty": 10
            }
            executor.execute_signal(signal)
            
    # 3. Connect and Run
    feed.subscribe(on_tick)
    feed.connect(["AAPL", "GOOGL"])
    
    try:
        # Run for 10 seconds
        time.sleep(10)
    except KeyboardInterrupt:
        pass
    finally:
        feed.disconnect()
        print("Demo complete.")

if __name__ == "__main__":
    run_live_demo()
