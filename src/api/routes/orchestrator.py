from fastapi import APIRouter, HTTPException
from src.live_trading.orchestrator import Orchestrator, OrchestratorState
from src.api.routes.trading import executor # Reuse the singleton executor
from src.core.universe import Universe

router = APIRouter(prefix="/orchestrator", tags=["orchestrator"])

# Singleton Orchestrator (MVP)
universe = Universe()
universe.load_defaults()
orchestrator = Orchestrator(executor, universe)
orchestrator.start_service()

@router.post("/run")
def run_program():
    """Trigger the 'Run Program' sequence."""
    if orchestrator.state != OrchestratorState.IDLE:
        raise HTTPException(status_code=400, detail=f"Orchestrator is busy: {orchestrator.state}")
    
    orchestrator.trigger_run()
    return {"status": "started", "state": orchestrator.state}

@router.get("/status")
def get_status():
    """Get current orchestrator state."""
    return {
        "state": orchestrator.state,
        "pending_orders": len(executor.get_pending_orders())
    }
