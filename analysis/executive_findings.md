# Executive Findings

## What the analysis says

- The synthetic portfolio contains 6,555 source rows and $19,781,002,794 of monitored exposure.
- The top 30 anomaly queue concentrates $360,786,958 of exposure, led by CP-0018 in Rates with a 14.6 score.
- Stress enrichment identifies Credit / Financials as the largest expected-loss uplift pocket at $4,339,565.
- The highest control risk is limits_hub_utilization, with 8 failed days and a 4.4% failure rate.

## Recommendations

- Route the top anomaly queue to named desk and control owners before senior-risk review so limit breaches have accountable next actions.
- Separate expected-loss outliers from data-quality failures before explaining market trends; this prevents false narratives driven by incomplete feeds.
- Prioritize remediation on the highest control-risk flow before adding new views, because missing inputs can distort exposure and expected-loss movement.
- Add a weekly stress-attribution checkpoint that pairs sector spread changes with counterparty exposure movement and documents regulator-ready explanations.

## Measurement after action

- Track closed anomaly items, repeat breaches by owner, control-failure days, refresh latency, and variance between base and stressed expected loss.
