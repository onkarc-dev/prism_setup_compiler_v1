# PRISM Setup Compiler v1

## Overview
`prism_setup_compiler_v1` is a modular Python-based investment trading system designed to convert structured trading setup definitions into deterministic, auditable, production-grade backtest outputs.

The module accepts:
1. A setup definition in JSON format: `config/setup_submission.json`
2. Historical market data in CSV format: `data/sample_market_data.csv`

It produces a comprehensive set of logs and reports in the `outputs/` directory to evaluate setup performance and logic execution.

## Implemented Setup: Breakout Retest Acceptance
- **Setup Type:** Directional (Long)
- **Pod:** POD-1 Structural Expansion
- **Entry Logic:** Retest-based entry triggered by a previous 20-bar high breakout, with validation against VWAP, setup score thresholds, and liquidity requirements.
- **Risk Management:** Incorporates ATR-based stop loss (1.2 multiplier) combined with structural stop levels, and profit targets at 1.5R and 2.5R.
- **Adaptive Logic:** Includes TTL (5-bar entry expiry), 20-bar time-based exit, and allowed single re-entry if conditions are met.

## Project Structure
```text
prism_setup_compiler_v1/
├── config/              # Setup definition (JSON)
├── data/                # Input market data (CSV)
├── outputs/             # Backtest and audit logs
├── src/                 # Core logic modules
│   ├── main.py          # Entry point
│   ├── backtester.py
│   ├── entry_engine.py
│   ├── setup_scorer.py
│   └── ...
├── tests/               # Unit tests (pytest)
├── README.md            # Documentation
└── requirements.txt     # Dependency list
How to Run
Environment Setup
Ensure you are using a virtual environment.

Bash
# Create and activate (if not already done)
python -m venv venv
.\venv\Scripts\Activate.ps1
Install Dependencies
Bash
pip install -r requirements.txt
Execution
Bash
python src/main.py
Testing
Run the full suite of unit tests to verify system integrity:

Bash
pytest
Outputs Description
setup_validation_report.json: Validates configuration parameters and setup schemas.

setup_score_log.csv: Bar-by-bar breakdown of score components and final tier.

entry_intent_log.csv: Details on entry parameters, zone levels, and rejection/intent reason codes.

trade_log.csv: Lifecycle details for every trade, including entry/exit points, R-multiples, and exit reasons.

backtest_summary.json: Aggregated performance metrics including win rate, profit factor, and max drawdown.

audit_log.json: Full audit trail of trade events, including invalidations and status changes.

Assumptions & Design Choices
Scoring: Score component sub-models are deterministic approximations as defined by the weight distribution requirements.

Execution: Conservative logic is applied; if both stop loss and target are hit in the same bar, the stop loss is evaluated first.

Data: Synthetic data is used to demonstrate all required edge cases: accepted, rejected, invalidated, expired, and re-entry events.

Auditability: Every decision (acceptance/rejection/invalidation) is assigned a specific reason code to ensure full explainability.

Author
Onkar Chougule