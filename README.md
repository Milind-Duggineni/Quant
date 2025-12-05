# QuantDev

A complete, production-ready QuantDev blueprint.

## Quickstart

1.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    # or if using pyproject.toml directly with a tool like pip-tools or poetry
    pip install .
    ```

2.  **Generate Sample Data**:
    ```bash
    python scripts/generate_sample_data.py
    ```

3.  **Run Demo Backtest**:
    ```bash
    python -m src.backtester.engine --config configs/backtest_demo.json
    ```
