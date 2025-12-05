from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.api.routes import backtest, trading, orchestrator

app = FastAPI(title="QuantDev API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all for dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(backtest.router, prefix="/backtest", tags=["backtest"])
app.include_router(trading.router, prefix="/trading", tags=["trading"])
app.include_router(backtest.router, prefix="/backtest", tags=["backtest"])
app.include_router(trading.router, prefix="/trading", tags=["trading"])
app.include_router(orchestrator.router)

@app.on_event("startup")
async def startup_event():
    # Ensure services are started (if not already by import)
    # orchestrator.orchestrator.start_service() # Already started on import for MVP
    pass

@app.on_event("shutdown")
async def shutdown_event():
    print("Shutting down services...")
    orchestrator.orchestrator.stop_service()
    trading.exit_manager.stop()
    print("Services stopped.")

@app.get("/")
def read_root():
    return {"status": "ok", "message": "QuantDev API is running"}
