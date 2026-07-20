# Data Dictionary

The datasets are synthetic and deterministic. They are designed to resemble source-style credit-risk, market-factor, limit, and lineage-control tables without representing any real institution, counterparty, trade book, or Goldman Sachs data.

## data/portfolio_exposures.csv

- `as_of_date`: Daily portfolio observation date.
- `counterparty_id`: Synthetic counterparty identifier.
- `desk`: Risk desk or business area.
- `sector`: Counterparty sector.
- `region`: Regional grouping.
- `rating`: Synthetic credit rating band.
- `ead_usd`: Exposure at default proxy in U.S. dollars.
- `pd_12m`: Twelve-month probability of default proxy.
- `lgd`: Loss given default proxy.
- `limit_usd`: Approved synthetic exposure limit.
- `source_system`: Source feed that contributed the record.
- `owner`: Accountable risk or engineering owner.
- `expected_loss_usd`: `ead_usd * pd_12m * lgd`.
- `limit_utilization`: `ead_usd / limit_usd`.

## data/market_risk_factors.csv

- `as_of_date`: Daily market observation date.
- `sector`: Sector aligned to portfolio exposures.
- `credit_spread_bps`: Synthetic sector spread level in basis points.
- `equity_volatility_index`: Synthetic volatility proxy.
- `liquidity_stress_score`: Synthetic liquidity stress score from 0 to 100.

## data/limit_breaches.csv

- `as_of_date`: Breach or watch date.
- `counterparty_id`: Synthetic counterparty identifier.
- `desk`, `sector`, `region`, `rating`: Portfolio dimensions used for triage.
- `ead_usd`: Exposure at default proxy.
- `limit_usd`: Approved synthetic limit.
- `limit_utilization`: Exposure divided by limit.
- `expected_loss_usd`: Expected-loss proxy at observed conditions.
- `severity`: `watch`, `breach`, or `critical`.
- `owner`: Accountable owner.
- `recommended_action`: Control or escalation action.

## data/data_lineage_controls.csv

- `as_of_date`: Daily control observation date.
- `flow_name`: Risk data pipeline/control flow.
- `source_system`: Source system for the flow.
- `data_owner`: Accountable team.
- `records_expected`: Expected source records.
- `records_received`: Records received by the reporting layer.
- `duplicate_rate`: Duplicate-record rate.
- `missing_rate`: Missing-record rate.
- `refresh_latency_minutes`: Refresh latency for the flow.
- `control_status`: Pass/fail flag based on missingness, duplicates, and latency.
