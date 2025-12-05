from src.broker.alpaca_broker import AlpacaBroker
from src.risk.sizing import RiskChecks
from src.execution.live_executor import LiveExecutor
import logging

# Setup logging to stdout
logging.basicConfig(level=logging.INFO)

def debug_stage():
    print("--- Debugging LiveExecutor.stage_signal ---")
    
    # Mock dependencies
    broker = AlpacaBroker("key", "secret", paper=True)
    risk = RiskChecks()
    executor = LiveExecutor(broker, risk)
    
    signal = {
        "symbol": "UI_TEST_TICKER",
        "side": "BUY",
        "qty": 777
    }
    
    print(f"Staging signal: {signal}")
    order_id = executor.stage_signal(signal)
    
    if order_id:
        print(f"Success! Order ID: {order_id}")
    else:
        print("Failed to stage order.")

if __name__ == "__main__":
    debug_stage()
