import time
import logging
from src.core.universe import Universe, AssetType
from src.execution.live_executor import LiveExecutor
from src.live_trading.orchestrator import Orchestrator
from src.broker.alpaca_broker import AlpacaBroker
from src.risk.sizing import RiskChecks
from src.execution.exit_manager import ExitManager

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("quantdev.full_demo")

def run_full_demo():
    print("--- Full Live Orchestration Demo ---")
    
    # 1. Setup Components
    api_key = "PK_DUMMY"
    secret_key = "SK_DUMMY"
    
    broker = AlpacaBroker(api_key, secret_key, paper=True)
    risk = RiskChecks(max_daily_loss_pct=0.02)
    executor = LiveExecutor(broker, risk)
    
    # 2. Setup Universe
    universe = Universe()
    universe.load_defaults() # Adds AAPL, SPY, etc.
    
    # 3. Setup Orchestrator (The Brain)
    orchestrator = Orchestrator(executor, universe)
    
    # 4. Setup Exit Manager (The Auto-Pilot)
    exit_manager = ExitManager(broker)
    
    # 5. Run a Cycle
    print("\n[1] Running Orchestrator Cycle...")
    orchestrator.run_cycle()
    
    # 6. Check Staged Orders
    pending = executor.get_pending_orders()
    print(f"\n[2] Pending Orders Staged: {len(pending)}")
    for o in pending:
        print(f" - {o.id}: {o.side} {o.qty} {o.symbol} (Score: High)")
        
    # 7. Simulate Approval
    if pending:
        order_id = pending[0].id
        print(f"\n[3] Approving Order {order_id}...")
        executor.approve_order(order_id)
        
    # 8. Run Exit Manager Check
    print("\n[4] Running Exit Manager Check...")
    exit_manager.run_checks()
    
    print("\nDemo Complete.")

if __name__ == "__main__":
    run_full_demo()
