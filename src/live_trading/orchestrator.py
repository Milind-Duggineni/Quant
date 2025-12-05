import time
import logging
import threading
from enum import Enum
from typing import List, Optional
from src.core.universe import Universe
from src.market_data.scanner import MarketScanner
from src.execution.live_executor import LiveExecutor
from src.live_trading.ranking import TradeRanking

logger = logging.getLogger("quantdev.orchestrator")

class OrchestratorState(str, Enum):
    IDLE = "IDLE"
    SCANNING = "SCANNING"
    ANALYZING = "ANALYZING"
    RANKING = "RANKING"
    WAITING_FOR_APPROVAL = "WAITING_FOR_APPROVAL"
    EXECUTING = "EXECUTING"

class Orchestrator:
    """
    Service-based Orchestrator with State Machine.
    Controlled via API.
    """
    
    def __init__(self, executor: LiveExecutor, universe: Universe):
        self.executor = executor
        self.universe = universe
        self.scanner = MarketScanner(universe)
        self.ranking = TradeRanking()
        
        self.state = OrchestratorState.IDLE
        self.stop_event = threading.Event()
        self.thread: Optional[threading.Thread] = None
        
    def start_service(self):
        """Start the background service loop."""
        if self.thread and self.thread.is_alive():
            return
            
        self.stop_event.clear()
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.thread.start()
        logger.info("Orchestrator service started.")
        
    def stop_service(self):
        self.stop_event.set()
        if self.thread:
            self.thread.join()
        logger.info("Orchestrator service stopped.")

    def trigger_run(self):
        """User triggers 'Run Program'."""
        if self.state == OrchestratorState.IDLE:
            logger.info("User triggered Run Program.")
            self.state = OrchestratorState.SCANNING
        else:
            logger.warning(f"Cannot trigger run, current state: {self.state}")

    def _run_loop(self):
        while not self.stop_event.is_set():
            try:
                if self.state == OrchestratorState.IDLE:
                    time.sleep(1)
                    continue
                    
                elif self.state == OrchestratorState.SCANNING:
                    self._do_scanning()
                    
                elif self.state == OrchestratorState.ANALYZING:
                    self._do_analyzing()
                    
                elif self.state == OrchestratorState.RANKING:
                    self._do_ranking()
                    
                elif self.state == OrchestratorState.WAITING_FOR_APPROVAL:
                    self._check_approval_status()
                    
                elif self.state == OrchestratorState.EXECUTING:
                    self._do_execution()
                    
            except Exception as e:
                logger.error(f"Error in orchestrator loop: {e}")
                print(f"DEBUG: Orchestrator Crash: {e}")
                import traceback
                traceback.print_exc()
                self.state = OrchestratorState.IDLE
                
            time.sleep(0.5)

    def _do_scanning(self):
        logger.info("State: SCANNING")
        # Simulate scanning delay
        time.sleep(1)
        self.data_map = self.scanner.scan()
        if not self.data_map:
            logger.warning("No data found. Retrying scan...")
            time.sleep(2)
            return # Stay in SCANNING
        self.state = OrchestratorState.ANALYZING

    def _do_analyzing(self):
        logger.info("State: ANALYZING")
        # Simulate strategy analysis
        self.raw_signals = self._generate_mock_signals(self.data_map)
        self.state = OrchestratorState.RANKING

    def _do_ranking(self):
        logger.info("State: RANKING")
        self.top_signals = self.ranking.rank_trades(self.raw_signals, max_trades=1)
        
        if not self.top_signals:
            logger.info("No high-quality trades found. Returning to SCANNING.")
            self.state = OrchestratorState.SCANNING
            return
            
        # Stage the best trade
        for sig in self.top_signals:
            self.executor.stage_signal(sig)
            
        logger.info(f"Staged {len(self.top_signals)} trades. Waiting for approval.")
        self.state = OrchestratorState.WAITING_FOR_APPROVAL

    def _check_approval_status(self):
        # Check if pending orders are cleared (approved or rejected)
        pending = self.executor.get_pending_orders()
        if len(pending) == 0:
            logger.info("All pending orders processed. Moving to EXECUTING (Cleanup).")
            self.state = OrchestratorState.EXECUTING
        else:
            # Still waiting
            time.sleep(1)

    def _do_execution(self):
        logger.info("State: EXECUTING")
        # In this flow, 'Approve' in UI already triggers execution via API.
        # This state is mostly for cleanup or post-trade logic.
        logger.info("Execution cycle complete. Returning to IDLE.")
        self.state = OrchestratorState.IDLE

    def _generate_mock_signals(self, data_map) -> List[dict]:
        """Mock strategy logic."""
        signals = []
        for symbol, df in data_map.items():
            last_bar = df.iloc[-1]
            if last_bar['close'] > last_bar['open']:
                vol = df['close'].pct_change().std()
                signals.append({
                    "symbol": symbol,
                    "side": "BUY",
                    "qty": 10,
                    "expectancy": 0.02,
                    "volatility": vol,
                    "win_rate": 0.60
                })
        return signals
