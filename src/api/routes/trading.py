from fastapi import APIRouter, HTTPException
from typing import List
from src.broker.order_models import Order
from src.execution.live_executor import LiveExecutor
from src.broker.alpaca_broker import AlpacaBroker
from src.risk.sizing import RiskChecks

# Global singleton for MVP (In production, use dependency injection)
# We need to initialize these somewhere common or use a dependency provider
# For this demo, we'll lazy-init or just init here (careful with reloading)

# Mock config
API_KEY = "PK_DUMMY"
SECRET_KEY = "SK_DUMMY"

broker = AlpacaBroker(API_KEY, SECRET_KEY, paper=True)
risk = RiskChecks()
executor = LiveExecutor(broker, risk)

# Start Exit Manager
from src.execution.exit_manager import ExitManager
exit_manager = ExitManager(broker)
exit_manager.start()

router = APIRouter()

@router.get("/pending", response_model=List[Order])
def get_pending_orders():
    print(f"DEBUG: GET /pending executor_id={id(executor)} orders={list(executor.pending_orders.keys())}")
    return executor.get_pending_orders()

@router.post("/approve/{order_id}")
def approve_order(order_id: str):
    print(f"DEBUG: POST /approve executor_id={id(executor)} order_id={order_id}")
    result = executor.approve_order(order_id)
    if not result:
        raise HTTPException(status_code=400, detail="Failed to approve order or order not found.")
    return {"status": "approved", "order": result}

@router.post("/reject/{order_id}")
def reject_order(order_id: str):
    executor.reject_order(order_id)
    return {"status": "rejected"}

@router.post("/signal")
def receive_signal(signal: dict):
    """Endpoint to receive signals from external strategies."""
    print(f"DEBUG: receive_signal executor id: {id(executor)}")
    order_id = executor.stage_signal(signal)
    if not order_id:
        raise HTTPException(status_code=400, detail="Invalid signal")
    return {"status": "staged", "order_id": order_id}
