from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "analysis" / "outputs"
IMAGE_DIR = ROOT / "docs" / "images"


def ensure_dirs() -> None:
    for path in (DATA_DIR, OUTPUT_DIR, IMAGE_DIR):
        path.mkdir(parents=True, exist_ok=True)


def currency(value: float) -> str:
    return f"${value:,.0f}"


def build_source_tables(seed: int = 777858) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2025-01-01", "2025-06-30", freq="D")
    desks = ["Rates", "Credit", "Equities", "Commodities", "Treasury"]
    sectors = ["Sovereign", "Financials", "Energy", "Consumer", "Technology", "Industrials"]
    ratings = ["AAA", "AA", "A", "BBB", "BB", "B"]
    regions = ["Americas", "EMEA", "APAC"]
    counterparties = [f"CP-{i:04d}" for i in range(1, 361)]

    rows = []
    for date in dates:
        market_stress = 1 + 0.09 * np.sin(date.dayofyear / 13) + rng.normal(0, 0.03)
        for _ in range(26):
            desk = rng.choice(desks, p=[0.21, 0.29, 0.18, 0.12, 0.20])
            sector = rng.choice(sectors, p=[0.18, 0.24, 0.12, 0.16, 0.14, 0.16])
            rating = rng.choice(ratings, p=[0.08, 0.15, 0.26, 0.27, 0.15, 0.09])
            region = rng.choice(regions, p=[0.48, 0.33, 0.19])
            ead = rng.lognormal(mean=15.05, sigma=0.62) * market_stress
            pd_base = {"AAA": 0.001, "AA": 0.002, "A": 0.004, "BBB": 0.010, "BB": 0.028, "B": 0.062}[rating]
            sector_mult = {"Sovereign": 0.82, "Financials": 1.05, "Energy": 1.32, "Consumer": 1.13, "Technology": 0.92, "Industrials": 1.00}[sector]
            pd_12m = np.clip(pd_base * sector_mult * rng.lognormal(0, 0.23), 0.0004, 0.18)
            lgd = np.clip(rng.normal(0.43, 0.12) + (0.07 if rating in {"BB", "B"} else 0), 0.12, 0.82)
            limit = rng.choice([35_000_000, 50_000_000, 75_000_000, 100_000_000], p=[0.36, 0.32, 0.22, 0.10])
            rows.append(
                {
                    "as_of_date": date.date().isoformat(),
                    "counterparty_id": rng.choice(counterparties),
                    "desk": desk,
                    "sector": sector,
                    "region": region,
                    "rating": rating,
                    "ead_usd": round(ead, 2),
                    "pd_12m": round(float(pd_12m), 5),
                    "lgd": round(float(lgd), 4),
                    "limit_usd": limit,
                    "source_system": rng.choice(["risk_mart", "credit_lake", "limits_hub"], p=[0.55, 0.30, 0.15]),
                    "owner": rng.choice(["Credit Risk", "Market Risk", "Treasury Risk", "Risk Engineering"], p=[0.45, 0.18, 0.18, 0.19]),
                }
            )
    exposures = pd.DataFrame(rows)

    shock_idx = exposures.sample(55, random_state=seed).index
    exposures.loc[shock_idx, "ead_usd"] *= rng.uniform(2.0, 3.7, len(shock_idx))
    exposures.loc[shock_idx, "pd_12m"] *= rng.uniform(1.4, 2.6, len(shock_idx))
    exposures["ead_usd"] = exposures["ead_usd"].round(2)
    exposures["pd_12m"] = exposures["pd_12m"].clip(0.0004, 0.22).round(5)
    exposures["expected_loss_usd"] = (exposures["ead_usd"] * exposures["pd_12m"] * exposures["lgd"]).round(2)
    exposures["limit_utilization"] = (exposures["ead_usd"] / exposures["limit_usd"]).round(4)

    market_rows = []
    for date in dates:
        macro_stress = 1 + 0.16 * np.sin(date.dayofyear / 19) + rng.normal(0, 0.025)
        for sector in sectors:
            sector_beta = {"Sovereign": 0.65, "Financials": 1.18, "Energy": 1.34, "Consumer": 0.92, "Technology": 1.05, "Industrials": 0.98}[sector]
            market_rows.append(
                {
                    "as_of_date": date.date().isoformat(),
                    "sector": sector,
                    "credit_spread_bps": round(92 * macro_stress * sector_beta + rng.normal(0, 8), 2),
                    "equity_volatility_index": round(17 * macro_stress + rng.normal(0, 1.4), 2),
                    "liquidity_stress_score": round(np.clip(42 * macro_stress * sector_beta + rng.normal(0, 4), 0, 100), 2),
                }
            )
    market = pd.DataFrame(market_rows)

    breach_candidates = exposures[exposures["limit_utilization"] > 0.35].copy()
    breach_candidates["severity"] = pd.cut(
        breach_candidates["limit_utilization"],
        bins=[0, 0.55, 0.80, 99],
        labels=["watch", "breach", "critical"],
    )
    limit_breaches = breach_candidates[
        [
            "as_of_date",
            "counterparty_id",
            "desk",
            "sector",
            "region",
            "rating",
            "ead_usd",
            "limit_usd",
            "limit_utilization",
            "expected_loss_usd",
            "severity",
            "owner",
        ]
    ].copy()
    limit_breaches["recommended_action"] = np.where(
        limit_breaches["severity"].astype(str).eq("critical"),
        "Escalate exposure owner and refresh counterparty limit",
        "Review driver attribution and confirm source completeness",
    )

    controls = []
    pipelines = [
        ("risk_mart_to_reporting", "risk_mart", "Risk Engineering"),
        ("credit_lake_pd_lgd_feed", "credit_lake", "Credit Risk"),
        ("limits_hub_utilization", "limits_hub", "Risk Engineering"),
        ("market_factor_enrichment", "market_vendor", "Market Risk"),
    ]
    for date in dates:
        for flow_name, system, owner in pipelines:
            records_expected = int(rng.integers(950, 1450))
            missing_rate = max(0, rng.normal(0.006, 0.004))
            duplicate_rate = max(0, rng.normal(0.003, 0.003))
            latency = max(8, rng.normal(28, 8))
            if rng.random() < 0.045:
                missing_rate += rng.uniform(0.025, 0.075)
                latency += rng.uniform(28, 75)
            controls.append(
                {
                    "as_of_date": date.date().isoformat(),
                    "flow_name": flow_name,
                    "source_system": system,
                    "data_owner": owner,
                    "records_expected": records_expected,
                    "records_received": int(records_expected * (1 - missing_rate)),
                    "duplicate_rate": round(float(duplicate_rate), 4),
                    "missing_rate": round(float(missing_rate), 4),
                    "refresh_latency_minutes": round(float(latency), 1),
                    "control_status": "fail" if missing_rate > 0.025 or duplicate_rate > 0.018 or latency > 60 else "pass",
                }
            )
    control_checks = pd.DataFrame(controls)

    return exposures, market, limit_breaches, control_checks


def analyze(exposures: pd.DataFrame, market: pd.DataFrame, limit_breaches: pd.DataFrame, control_checks: pd.DataFrame) -> dict[str, pd.DataFrame]:
    exposures["as_of_date"] = pd.to_datetime(exposures["as_of_date"])
    market["as_of_date"] = pd.to_datetime(market["as_of_date"])
    limit_breaches["as_of_date"] = pd.to_datetime(limit_breaches["as_of_date"])
    control_checks["as_of_date"] = pd.to_datetime(control_checks["as_of_date"])

    desk_stats = exposures.groupby("desk")["expected_loss_usd"].agg(["mean", "std"]).rename(columns={"mean": "desk_el_mean", "std": "desk_el_std"})
    scored = exposures.join(desk_stats, on="desk")
    scored["expected_loss_zscore"] = ((scored["expected_loss_usd"] - scored["desk_el_mean"]) / scored["desk_el_std"]).replace([np.inf, -np.inf], 0).fillna(0)
    scored["anomaly_score"] = (
        scored["expected_loss_zscore"].clip(lower=0) * 0.55
        + (scored["limit_utilization"] * 2.1)
        + np.where(scored["rating"].isin(["BB", "B"]), 0.55, 0)
    ).round(3)
    scored["narrative_driver"] = np.select(
        [
            scored["limit_utilization"] > 1,
            scored["expected_loss_zscore"] > 3,
            scored["rating"].isin(["BB", "B"]),
        ],
        [
            "limit utilization above approved threshold",
            "expected loss outlier versus desk baseline",
            "sub-investment-grade counterparty sensitivity",
        ],
        default="portfolio trend watch",
    )
    anomaly_queue = scored.sort_values("anomaly_score", ascending=False).head(30)[
        [
            "as_of_date",
            "counterparty_id",
            "desk",
            "sector",
            "region",
            "rating",
            "ead_usd",
            "expected_loss_usd",
            "limit_utilization",
            "anomaly_score",
            "narrative_driver",
            "owner",
        ]
    ]

    daily = exposures.groupby("as_of_date", as_index=False).agg(
        exposure_usd=("ead_usd", "sum"),
        expected_loss_usd=("expected_loss_usd", "sum"),
        avg_pd_12m=("pd_12m", "mean"),
        avg_limit_utilization=("limit_utilization", "mean"),
    )
    stress = exposures.merge(market[["as_of_date", "sector", "credit_spread_bps", "liquidity_stress_score"]], on=["as_of_date", "sector"], how="left")
    stress["stress_pd_12m"] = (stress["pd_12m"] * (1 + stress["credit_spread_bps"] / 420) * (1 + stress["liquidity_stress_score"] / 310)).clip(0, 0.45)
    stress["stress_expected_loss_usd"] = stress["ead_usd"] * stress["stress_pd_12m"] * stress["lgd"]
    stress_summary = stress.groupby(["desk", "sector"], as_index=False).agg(
        base_expected_loss_usd=("expected_loss_usd", "sum"),
        stress_expected_loss_usd=("stress_expected_loss_usd", "sum"),
        exposure_usd=("ead_usd", "sum"),
    )
    stress_summary["stress_elift_usd"] = (stress_summary["stress_expected_loss_usd"] - stress_summary["base_expected_loss_usd"]).round(2)
    stress_summary["stress_elift_pct"] = (stress_summary["stress_elift_usd"] / stress_summary["base_expected_loss_usd"]).replace([np.inf, -np.inf], 0).fillna(0).round(3)
    stress_summary = stress_summary.sort_values("stress_elift_usd", ascending=False)

    quality = control_checks.groupby(["flow_name", "data_owner"], as_index=False).agg(
        check_days=("as_of_date", "count"),
        failed_days=("control_status", lambda s: int((s == "fail").sum())),
        avg_missing_rate=("missing_rate", "mean"),
        max_latency_minutes=("refresh_latency_minutes", "max"),
        avg_duplicate_rate=("duplicate_rate", "mean"),
    )
    quality["failure_rate"] = (quality["failed_days"] / quality["check_days"]).round(3)
    quality["control_risk_score"] = (
        quality["failure_rate"] * 100
        + quality["avg_missing_rate"] * 900
        + quality["avg_duplicate_rate"] * 600
        + np.maximum(0, quality["max_latency_minutes"] - 45) * 0.7
    ).round(1)
    quality = quality.sort_values("control_risk_score", ascending=False)

    summary = pd.DataFrame(
        [
            {"metric": "total_source_rows", "value": len(exposures) + len(market) + len(limit_breaches) + len(control_checks)},
            {"metric": "portfolio_exposure_usd", "value": exposures["ead_usd"].sum()},
            {"metric": "expected_loss_usd", "value": exposures["expected_loss_usd"].sum()},
            {"metric": "critical_or_breach_items", "value": int(limit_breaches["severity"].astype(str).isin(["breach", "critical"]).sum())},
            {"metric": "top_30_anomaly_exposure_usd", "value": anomaly_queue["ead_usd"].sum()},
            {"metric": "failed_control_days", "value": int((control_checks["control_status"] == "fail").sum())},
            {"metric": "highest_stress_lift_usd", "value": stress_summary["stress_elift_usd"].max()},
        ]
    )
    return {
        "daily_risk_summary": daily,
        "anomaly_queue": anomaly_queue,
        "stress_scenario_summary": stress_summary,
        "data_quality_summary": quality,
        "executive_metrics": summary,
    }


def write_tables(exposures: pd.DataFrame, market: pd.DataFrame, limit_breaches: pd.DataFrame, control_checks: pd.DataFrame, outputs: dict[str, pd.DataFrame]) -> None:
    exposures.assign(as_of_date=exposures["as_of_date"].dt.date.astype(str)).to_csv(DATA_DIR / "portfolio_exposures.csv", index=False)
    market.assign(as_of_date=market["as_of_date"].dt.date.astype(str)).to_csv(DATA_DIR / "market_risk_factors.csv", index=False)
    limit_breaches.assign(as_of_date=limit_breaches["as_of_date"].dt.date.astype(str)).to_csv(DATA_DIR / "limit_breaches.csv", index=False)
    control_checks.assign(as_of_date=control_checks["as_of_date"].dt.date.astype(str)).to_csv(DATA_DIR / "data_lineage_controls.csv", index=False)

    for name, frame in outputs.items():
        out = frame.copy()
        for column in out.columns:
            if pd.api.types.is_datetime64_any_dtype(out[column]):
                out[column] = out[column].dt.date.astype(str)
        out.to_csv(OUTPUT_DIR / f"{name}.csv", index=False)


def render_images(outputs: dict[str, pd.DataFrame], exposures: pd.DataFrame, control_checks: pd.DataFrame) -> None:
    plt.style.use("seaborn-v0_8-whitegrid")

    daily = outputs["daily_risk_summary"].copy()
    daily["as_of_date"] = pd.to_datetime(daily["as_of_date"])
    fig, ax1 = plt.subplots(figsize=(11, 6))
    ax1.plot(daily["as_of_date"], daily["exposure_usd"] / 1_000_000_000, color="#174A7E", linewidth=2.4, label="Exposure")
    ax1.set_ylabel("Exposure, USD billions")
    ax2 = ax1.twinx()
    ax2.plot(daily["as_of_date"], daily["expected_loss_usd"] / 1_000_000, color="#B24537", linewidth=2.0, label="Expected loss")
    ax2.set_ylabel("Expected loss, USD millions")
    ax1.set_title("Portfolio Exposure and Expected Loss Trend")
    fig.tight_layout()
    fig.savefig(IMAGE_DIR / "exposure_expected_loss_trend.png", dpi=180)
    plt.close(fig)

    anomaly = outputs["anomaly_queue"].head(12).copy().sort_values("anomaly_score")
    labels = anomaly["counterparty_id"] + " | " + anomaly["desk"]
    fig, ax = plt.subplots(figsize=(11, 6.5))
    ax.barh(labels, anomaly["anomaly_score"], color="#8F2F3B")
    ax.set_xlabel("Composite anomaly score")
    ax.set_title("Highest Priority Anomaly Queue")
    for idx, value in enumerate(anomaly["anomaly_score"]):
        ax.text(value + 0.04, idx, f"{value:.1f}", va="center", fontsize=8)
    fig.tight_layout()
    fig.savefig(IMAGE_DIR / "anomaly_priority_queue.png", dpi=180)
    plt.close(fig)

    quality = outputs["data_quality_summary"].copy().set_index("flow_name")
    matrix = quality[["failure_rate", "avg_missing_rate", "avg_duplicate_rate", "max_latency_minutes"]].copy()
    matrix["max_latency_minutes"] = matrix["max_latency_minutes"] / 100
    fig, ax = plt.subplots(figsize=(10, 5.4))
    im = ax.imshow(matrix.values, cmap="YlOrRd", aspect="auto")
    ax.set_xticks(np.arange(len(matrix.columns)), labels=["Fail rate", "Missing", "Duplicate", "Latency/100"], rotation=25, ha="right")
    ax.set_yticks(np.arange(len(matrix.index)), labels=matrix.index)
    ax.set_title("Data Flow Control Risk Heatmap")
    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            ax.text(j, i, f"{matrix.values[i, j]:.2f}", ha="center", va="center", fontsize=8)
    fig.colorbar(im, ax=ax, fraction=0.036, pad=0.04)
    fig.tight_layout()
    fig.savefig(IMAGE_DIR / "data_flow_control_heatmap.png", dpi=180)
    plt.close(fig)

    stress = outputs["stress_scenario_summary"].head(10).copy().sort_values("stress_elift_usd")
    stress["label"] = stress["desk"] + " / " + stress["sector"]
    fig, ax = plt.subplots(figsize=(11, 6.2))
    ax.barh(stress["label"], stress["stress_elift_usd"] / 1_000_000, color="#3E6B48")
    ax.set_xlabel("Incremental expected loss under stress, USD millions")
    ax.set_title("Stress Scenario: Largest Expected Loss Uplifts")
    fig.tight_layout()
    fig.savefig(IMAGE_DIR / "stress_expected_loss_uplift.png", dpi=180)
    plt.close(fig)


def write_executive_findings(outputs: dict[str, pd.DataFrame]) -> None:
    metrics = outputs["executive_metrics"].set_index("metric")["value"].to_dict()
    anomaly = outputs["anomaly_queue"]
    stress = outputs["stress_scenario_summary"]
    quality = outputs["data_quality_summary"]
    top_anomaly = anomaly.iloc[0]
    top_stress = stress.iloc[0]
    top_quality = quality.iloc[0]
    lines = [
        "# Executive Findings",
        "",
        "## What the analysis says",
        "",
        f"- The synthetic portfolio contains {int(metrics['total_source_rows']):,} source rows and {currency(metrics['portfolio_exposure_usd'])} of monitored exposure.",
        f"- The top 30 anomaly queue concentrates {currency(metrics['top_30_anomaly_exposure_usd'])} of exposure, led by {top_anomaly['counterparty_id']} in {top_anomaly['desk']} with a {top_anomaly['anomaly_score']:.1f} score.",
        f"- Stress enrichment identifies {top_stress['desk']} / {top_stress['sector']} as the largest expected-loss uplift pocket at {currency(top_stress['stress_elift_usd'])}.",
        f"- The highest control risk is {top_quality['flow_name']}, with {int(top_quality['failed_days'])} failed days and a {top_quality['failure_rate']:.1%} failure rate.",
        "",
        "## Recommendations",
        "",
        "- Route the top anomaly queue to named desk and control owners before senior-risk review so limit breaches have accountable next actions.",
        "- Separate expected-loss outliers from data-quality failures before explaining market trends; this prevents false narratives driven by incomplete feeds.",
        "- Prioritize remediation on the highest control-risk flow before adding new views, because missing inputs can distort exposure and expected-loss movement.",
        "- Add a weekly stress-attribution checkpoint that pairs sector spread changes with counterparty exposure movement and documents regulator-ready explanations.",
        "",
        "## Measurement after action",
        "",
        "- Track closed anomaly items, repeat breaches by owner, control-failure days, refresh latency, and variance between base and stressed expected loss.",
    ]
    (ROOT / "analysis" / "executive_findings.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    ensure_dirs()
    exposures, market, limit_breaches, control_checks = build_source_tables()
    outputs = analyze(exposures, market, limit_breaches, control_checks)
    write_tables(exposures, market, limit_breaches, control_checks, outputs)
    render_images(outputs, exposures, control_checks)
    write_executive_findings(outputs)
    print(f"Wrote synthetic risk workbench to {ROOT}")
    print(f"Source rows: {sum(len(frame) for frame in [exposures, market, limit_breaches, control_checks]):,}")
    print(f"Evidence images: {len(list(IMAGE_DIR.glob('*.png')))}")


if __name__ == "__main__":
    main()
