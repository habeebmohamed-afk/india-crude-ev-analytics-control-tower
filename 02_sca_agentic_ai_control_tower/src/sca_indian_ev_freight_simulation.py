"""
MBA542B (SCA) — Indian Freight Electrification (ICE vs. EV) Simulation Engine
Calibrates the 32,065-shipment Kaggle Logistics & Supply Chain Dataset to Indian
corridor economics, EFTSA Brent Crude regimes (<$85, $85-$110, >$110), and
apples-to-apples Well-to-Wheel (WTW) CO2 emissions.

Usage:
    python sca_indian_ev_freight_simulation.py --input dynamic_supply_chain_logistics_dataset.csv
    python sca_indian_ev_freight_simulation.py --verify-test-payloads
"""

import argparse
import json
import os
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
WORKFLOW_DIR = os.path.join(BASE_DIR, "n8n_workflow")

# Verified Indian Calibration Parameters
EV_RANGE_CUTOFF_KM = 280.0
ICE_MAINT_INR_PER_KM = 8.50
EV_TARIFF_INR_PER_KWH = 10.50
EV_NON_ENERGY_INR_PER_KM = 8.00  # ₹4.50/km maintenance + ₹3.50/km charging hub opex
DIESEL_WTW_KG_PER_L = 3.24       # TERI / India GHG Program WTW diesel factor
CEA_FY26_GRID_KG_PER_KWH = 0.675 # CEA CO2 Baseline Database v22.0 (FY 2025-26)

BRENT_REGIMES = [
    ("Normal (<$85 | $80/bbl)", 80.00, 88.0, 0),
    ("Elevated ($85-$110 | $95.33)", 95.33, 101.2, 15),
    ("Critical (>$110 | $115/bbl)", 115.00, 118.8, 35),
]


def score_single_shipment(payload: dict) -> dict:
    """Exact deterministic Stage 2 equation mirrored inside the n8n JS Code node."""
    km = float(payload["corridor_km"])
    lph = float(payload["fuel_consumption_rate_lph"])
    traffic = float(payload["traffic_congestion_level"])
    brent = float(payload["brent_crude_usd"])

    if brent > 110.0:
        regime, diesel_price, surcharge_pct = "CRITICAL", 118.8, 35
    elif brent >= 85.0:
        regime, diesel_price, surcharge_pct = "ELEVATED", 101.2, 15
    else:
        regime, diesel_price, surcharge_pct = "NORMAL", 88.0, 0

    kmpl = max(3.2, min(5.2, 5.2 - (lph - 5.0) * (2.0 / 15.0)))
    liters = km / kmpl
    ice_cost = round(liters * diesel_price + km * ICE_MAINT_INR_PER_KM, 2)

    ev_kwh_per_km_opex = 0.85 * (1.0 + 0.15 * (traffic / 10.0))
    ev_cost = round(km * (ev_kwh_per_km_opex * EV_TARIFF_INR_PER_KWH + EV_NON_ENERGY_INR_PER_KM), 2)

    savings = round(ice_cost - ev_cost, 2)
    savings_pct = round((savings / ice_cost) * 100.0, 2)

    ice_wtw_co2 = round(liters * DIESEL_WTW_KG_PER_L, 2)
    ev_kwh_per_km_co2 = 0.70 * (1.0 + 0.01 * traffic)
    ev_grid_wtw_co2 = round(km * ev_kwh_per_km_co2 * CEA_FY26_GRID_KG_PER_KWH, 2)
    ev_solar_wtw_co2 = round(ev_grid_wtw_co2 * 0.50, 2)
    co2_saved = round(ice_wtw_co2 - ev_grid_wtw_co2, 2)

    ev_feasible = km <= EV_RANGE_CUTOFF_KM
    is_high_risk = str(payload.get("dataset_risk_class", "")).strip().lower() == "high risk"
    if regime == "CRITICAL":
        severity = "CRITICAL"
    elif regime == "ELEVATED" or is_high_risk:
        severity = "ELEVATED"
    else:
        severity = "NORMAL"

    return {
        "shipment_id": payload["shipment_id"],
        "brent_regime": regime,
        "diesel_surcharge_pct": surcharge_pct,
        "ev_feasible": ev_feasible,
        "severity_level": severity,
        "requires_email_alert": severity in ("CRITICAL", "ELEVATED"),
        "ice_cost_inr": ice_cost,
        "ev_cost_inr": ev_cost,
        "cost_savings_inr": savings,
        "cost_savings_pct": savings_pct,
        "ice_wtw_co2_kg": ice_wtw_co2,
        "ev_grid_wtw_co2_kg": ev_grid_wtw_co2,
        "ev_solar_wtw_co2_kg": ev_solar_wtw_co2,
        "co2_saved_grid_kg": co2_saved,
    }


def verify_test_payloads():
    test_path = os.path.join(WORKFLOW_DIR, "n8n_test_shipments.json")
    with open(test_path, "r", encoding="utf-8") as f:
        payloads = json.load(f)
    print("=== Deterministic Verification of n8n Test Payloads ===")
    for key, payload in payloads.items():
        res = score_single_shipment(payload)
        print(f"\n[{key}] {payload['corridor_name']} ({payload['corridor_km']} km)")
        print(json.dumps(res, indent=2))


def run_full_kaggle_simulation(csv_path: str):
    df = pd.read_csv(csv_path).drop_duplicates().reset_index(drop=True)
    print(f"Loaded Kaggle dataset: {len(df):,} rows x {df.shape[1]} columns")

    # Deterministic Indian corridor distance calibration (60 - 950 km)
    cost_norm = (df["shipping_costs"] - df["shipping_costs"].min()) / (df["shipping_costs"].max() - df["shipping_costs"].min())
    df["corridor_km"] = (60.0 + cost_norm * 890.0).round(1)
    df["ev_feasible"] = df["corridor_km"] <= EV_RANGE_CUTOFF_KM

    kmpl = np.clip(5.2 - (df["fuel_consumption_rate"] - 5.0) * (2.0 / 15.0), 3.2, 5.2)
    liters = df["corridor_km"] / kmpl
    ev_kwh_opex = 0.85 * (1.0 + 0.15 * (df["traffic_congestion_level"] / 10.0))
    ev_cost = df["corridor_km"] * (ev_kwh_opex * EV_TARIFF_INR_PER_KWH + EV_NON_ENERGY_INR_PER_KM)

    regime_rows = []
    for label, brent, diesel, _ in BRENT_REGIMES:
        ice_cost = liters * diesel + df["corridor_km"] * ICE_MAINT_INR_PER_KM
        pragmatic_cost = np.where(df["ev_feasible"], ev_cost, ice_cost)
        ice_cr = ice_cost.sum() / 1e7
        prag_cr = pragmatic_cost.sum() / 1e7
        ev_cr = ev_cost.sum() / 1e7
        regime_rows.append({
            "Brent_Regime": label,
            "Brent_USD_bbl": brent,
            "Diesel_INR_per_L": diesel,
            "ICE_Avg_INR_per_km": round(float((ice_cost / df["corridor_km"]).mean()), 2),
            "EV_Avg_INR_per_km": round(float((ev_cost / df["corridor_km"]).mean()), 2),
            "Not_Shifting_100pct_ICE_Cr": round(ice_cr, 2),
            "Pragmatic_EV_Shift_Cr": round(prag_cr, 2),
            "Pragmatic_Savings_Cr": round(ice_cr - prag_cr, 2),
            "Pragmatic_Savings_Pct": round((ice_cr - prag_cr) / ice_cr * 100.0, 2),
            "Full_EV_Hub_Network_Cr": round(ev_cr, 2),
            "Full_EV_Savings_Cr": round(ice_cr - ev_cr, 2),
            "Full_EV_Savings_Pct": round((ice_cr - ev_cr) / ice_cr * 100.0, 2),
        })

    print("\n=== Simulated Brent Regime Comparison ===")
    print(pd.DataFrame(regime_rows).to_string(index=False))


def main():
    parser = argparse.ArgumentParser(description="SCA Indian Fleet Electrification Simulation")
    parser.add_argument("--input", type=str, default=None, help="Path to raw Kaggle CSV (32,065 rows)")
    parser.add_argument("--verify-test-payloads", action="store_true", help="Verify Test A/B/C deterministic outputs")
    args = parser.parse_args()

    if args.input and os.path.exists(args.input):
        run_full_kaggle_simulation(args.input)
    else:
        verify_test_payloads()
        print("\nTip: Pass --input <kaggle_csv> to re-run the full 32,065-shipment calibration.")


if __name__ == "__main__":
    main()
