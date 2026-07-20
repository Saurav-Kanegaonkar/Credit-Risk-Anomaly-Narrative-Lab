# Analysis Plan

## Objective

Build a reproducible risk engineering lab that turns portfolio, market-factor, limit, and data-lineage inputs into anomaly triage, stress attribution, control-quality evidence, and executive-ready recommendations.

## Questions

- Which counterparty exposures deserve review because expected loss, limit utilization, or rating sensitivity is unusual versus desk baseline?
- Which desk/sector pockets show the largest expected-loss uplift under a market-stress enrichment?
- Which data flows create the highest reporting-control risk through missing records, duplicates, or refresh latency?
- What should a senior risk manager ask owners to remediate first?

## Method

- Generate deterministic synthetic source-style tables with documented assumptions.
- Calculate expected loss from exposure at default, probability of default, and loss given default.
- Score anomalies using desk-relative expected-loss z-scores, limit utilization, and rating sensitivity.
- Join market factors to portfolio records to estimate stressed expected-loss uplift.
- Score control risk across data lineage flows using failure rate, missingness, duplicates, and latency.
- Render evidence images for trend, anomaly, control, and stress narratives.

## EDA Coverage

- Row count and source coverage across four tables.
- Daily exposure and expected-loss trends.
- Desk, sector, region, rating, and source-system segmentation.
- Limit utilization and breach severity distribution.
- Outlier scoring against desk-level expected-loss baselines.
- Data-quality failure rates, missingness, duplicate pressure, and refresh latency.
- Stress scenario comparison by desk and sector.

## Outputs

- `analysis/outputs/anomaly_queue.csv`
- `analysis/outputs/daily_risk_summary.csv`
- `analysis/outputs/stress_scenario_summary.csv`
- `analysis/outputs/data_quality_summary.csv`
- `analysis/outputs/executive_metrics.csv`
- `analysis/executive_findings.md`
- `docs/images/*.png`
