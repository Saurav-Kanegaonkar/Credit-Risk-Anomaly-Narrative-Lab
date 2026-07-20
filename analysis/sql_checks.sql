-- SQL checks for the synthetic risk engineering lab.
-- The syntax is intentionally portable and can be adapted to DuckDB, BigQuery, Snowflake, or Postgres.

-- 1. Expected-loss formula reconciliation.
SELECT
  COUNT(*) AS mismatched_expected_loss_rows
FROM portfolio_exposures
WHERE ABS(expected_loss_usd - (ead_usd * pd_12m * lgd)) > 1.00;

-- 2. Limit utilization reconciliation.
SELECT
  COUNT(*) AS mismatched_limit_utilization_rows
FROM portfolio_exposures
WHERE ABS(limit_utilization - (ead_usd / NULLIF(limit_usd, 0))) > 0.0002;

-- 3. Critical limit breaches requiring owner escalation.
SELECT
  desk,
  owner,
  COUNT(*) AS critical_items,
  SUM(ead_usd) AS critical_exposure_usd
FROM limit_breaches
WHERE severity = 'critical'
GROUP BY desk, owner
ORDER BY critical_exposure_usd DESC;

-- 4. Daily source-control failure rate by accountable owner.
SELECT
  data_owner,
  COUNT(*) AS check_days,
  SUM(CASE WHEN control_status = 'fail' THEN 1 ELSE 0 END) AS failed_days,
  AVG(missing_rate) AS avg_missing_rate,
  MAX(refresh_latency_minutes) AS max_latency_minutes
FROM data_lineage_controls
GROUP BY data_owner
ORDER BY failed_days DESC, avg_missing_rate DESC;

-- 5. Sector market enrichment coverage.
SELECT
  p.sector,
  COUNT(*) AS exposure_rows,
  SUM(CASE WHEN m.credit_spread_bps IS NULL THEN 1 ELSE 0 END) AS missing_market_factor_rows
FROM portfolio_exposures p
LEFT JOIN market_risk_factors m
  ON p.as_of_date = m.as_of_date
 AND p.sector = m.sector
GROUP BY p.sector
ORDER BY missing_market_factor_rows DESC, exposure_rows DESC;
