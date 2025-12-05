import os

dirs = [
    ".github/workflows",
    "infra/k8s",
    "infra/terraform",
    "infra/monitoring",
    "scripts",
    "docs",
    "notebooks",
    "data",
    "src/api/routes",
    "src/core",
    "src/data_ingest/fetchers",
    "src/data_engine",
    "src/features",
    "src/signals",
    "src/strategies",
    "src/backtester",
    "src/risk",
    "src/portfolio",
    "src/execution/algo",
    "src/validation",
    "src/models",
    "src/ui",
    "src/tests/unit",
    "src/tests/integration",
    "ui/src/pages",
    "ui/src/components",
    "ui/src/styles",
    "ui/public"
]

for d in dirs:
    os.makedirs(d, exist_ok=True)
    print(f"Created {d}")
