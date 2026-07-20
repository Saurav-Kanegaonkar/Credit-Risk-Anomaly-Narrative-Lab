# Credit Risk Anomaly Narrative Lab

## Motivation

Risk teams do not only need a list of limit breaches. They need a controlled way to explain why exposure moved, whether a signal is a real credit concern or a feed-quality issue, who owns the next action, and how the story would stand up in a senior risk or regulator review.

## What this project is

This is a reproducible analytical risk engineering lab for synthetic credit-risk and control data. It creates source-style portfolio, market-factor, limit, and lineage-control tables; scores expected-loss anomalies; stress-enriches exposure movement; checks control quality; and turns the results into evidence images and executive findings.

## Why this problem matters

Credit-risk reporting can become noisy when exposure movement, market factors, limits, and source-system health are reviewed separately. A governed analysis path helps separate genuine counterparty risk from data-quality artifacts and gives owners a clear trail for corrective action.

## Data or evidence used

The project uses deterministic synthetic data only. The data is intentionally shaped around credit-risk concepts such as exposure at default, probability of default, loss given default, expected loss, limit utilization, sector spread movement, liquidity stress, refresh latency, missingness, and owner attribution. It does not use or claim access to Goldman Sachs systems, client data, trading data, or confidential risk models.

## How the project works

1. `scripts/build_risk_workbench.py` generates four source tables under `data/`.
2. The script calculates expected loss, limit utilization, desk-relative expected-loss outliers, stress expected-loss uplift, and data-flow control risk.
3. Generated outputs are saved under `analysis/outputs/`.
4. Evidence images are rendered under `docs/images/`.
5. `analysis/sql_checks.sql` documents the reconciliation and control checks a warehouse implementation should run.

## Outputs or views

![Portfolio exposure and expected loss trend](docs/images/exposure_expected_loss_trend.png)

The trend view shows whether expected loss is moving with exposure or diverging enough to require factor attribution.

![Highest priority anomaly queue](docs/images/anomaly_priority_queue.png)

The anomaly queue ranks counterparties by expected-loss outlier pressure, limit utilization, and rating sensitivity so owner review starts with the most material items.

![Data flow control heatmap](docs/images/data_flow_control_heatmap.png)

The control heatmap surfaces which data flows create the highest reporting risk through failed checks, missing records, duplicates, or refresh latency.

![Stress expected loss uplift](docs/images/stress_expected_loss_uplift.png)

The stress view identifies desk and sector pockets with the largest incremental expected-loss uplift after market-factor enrichment.

## What the analysis says

- The synthetic source layer contains more than 6,000 rows across portfolio exposure, market factors, limit-breach, and data-lineage controls.
- The top anomaly queue concentrates exposure into a small number of counterparty-owner reviews, which is better suited for triage than a broad metric-only report.
- Stress attribution highlights desk/sector pockets where spread and liquidity changes create the largest expected-loss uplift.
- Data-lineage checks show that control failures can create misleading risk narratives if they are not reviewed before senior reporting.

## Recommendations

- Route the top anomaly queue to named desk and control owners before senior-risk review.
- Separate expected-loss outliers from data-quality failures before explaining market trends.
- Prioritize remediation on the highest control-risk flow before adding new reporting views.
- Add a weekly stress-attribution checkpoint that pairs sector spread changes with counterparty exposure movement and documents owner sign-off.

## Repository structure

```text
.
├── README.md
├── STATUS.md
├── requirements.txt
├── data/
├── data_dictionary.md
├── analysis/
│   ├── analysis_plan.md
│   ├── executive_findings.md
│   ├── sql_checks.sql
│   └── outputs/
├── docs/images/
└── scripts/build_risk_workbench.py
```

## How to run or inspect

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/build_risk_workbench.py
```

The generated CSVs and images are already committed, so the repository can be inspected without running the script.

## Caveats and limitations

- The data is synthetic and intended for analytical workflow demonstration, not portfolio forecasting.
- The anomaly score is transparent and rules-based; it is not a validated credit-risk model.
- Stress uplift uses simplified spread and liquidity enrichment rather than a production stress-testing framework.
- SQL checks are portable examples and may need small syntax changes for a specific warehouse.
