"""
MBA543B (EFTSA) — 10-Year Time Series Analysis & Forecasting Pipeline
Assets: BPCL.NS, M&M.NS, Brent Crude (BZ=F), USD/INR (INR=X)
Models: ARIMA, SARIMA, ARIMAX, and Prophet (4W / 13W / 26W Holdout Leaderboard)

Usage:
    python eftsa_10yr_forecasting_pipeline.py                  # Uses verified local CSV
    python eftsa_10yr_forecasting_pipeline.py --refresh-live   # Re-fetches 10Y data via yfinance
"""

import argparse
import os
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from statsmodels.tsa.stattools import adfuller
from statsmodels.tsa.seasonal import seasonal_decompose
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf
from statsmodels.tsa.statespace.sarimax import SARIMAX
from prophet import Prophet

warnings.filterwarnings("ignore")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
VISUALS_DIR = os.path.join(BASE_DIR, "visuals")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(VISUALS_DIR, exist_ok=True)


def load_data(refresh_live: bool = False) -> pd.DataFrame:
    csv_path = os.path.join(DATA_DIR, "eftsa_weekly_data.csv")
    if not refresh_live and os.path.exists(csv_path):
        df = pd.read_csv(csv_path, parse_dates=["Date"]).set_index("Date")
        print(f"Loaded verified dataset: {csv_path} ({len(df)} weeks)")
        return df

    import yfinance as yf

    tickers = {"BPCL": "BPCL.NS", "MM": "M&M.NS", "BRENT": "BZ=F", "USDINR": "INR=X"}
    raw = {}
    for name, ticker in tickers.items():
        hist = yf.download(ticker, start="2016-12-01", end="2026-12-05", auto_adjust=True, progress=False)
        close = hist["Close"]
        if isinstance(close, pd.DataFrame):
            close = close.iloc[:, 0]
        raw[name] = close

    df = pd.DataFrame(raw).ffill().resample("W-FRI").last().dropna()
    df.index.name = "Date"
    df.to_csv(csv_path)
    print(f"Downloaded live dataset: {len(df)} weekly Friday observations")
    return df


def run_adf_diagnostics(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for col in df.columns:
        p_lvl = adfuller(df[col].dropna())[1]
        p_diff = adfuller(df[col].diff().dropna())[1]
        rows.append({
            "Series": col,
            "ADF_p_Level": round(p_lvl, 4),
            "ADF_p_1stDiff": round(p_diff, 6),
            "Order": "I(1)" if (p_lvl > 0.05 and p_diff < 0.05) else "Check",
        })
    res = pd.DataFrame(rows)
    print("\n=== ADF Stationarity Diagnostics ===")
    print(res.to_string(index=False))
    return res


def calc_metrics(actual: np.ndarray, pred: np.ndarray) -> dict:
    actual = np.asarray(actual, dtype=float)
    pred = np.asarray(pred, dtype=float)
    rmse = float(np.sqrt(np.mean((actual - pred) ** 2)))
    mae = float(np.mean(np.abs(actual - pred)))
    mape = float(np.mean(np.abs((actual - pred) / actual)) * 100.0)
    if len(actual) > 1:
        da = float(np.mean(np.sign(np.diff(actual)) == np.sign(np.diff(pred))) * 100.0)
    else:
        da = np.nan
    return {"RMSE": round(rmse, 2), "MAE": round(mae, 2), "MAPE_%": round(mape, 2), "Dir_Acc_%": round(da, 2)}


def fit_best_arima(train_y: pd.Series, exog_train=None):
    best_aic, best_order, best_res = np.inf, (0, 1, 2), None
    for p in range(3):
        for q in range(3):
            try:
                mod = SARIMAX(
                    train_y,
                    exog=exog_train,
                    order=(p, 1, q),
                    enforce_stationarity=False,
                    enforce_invertibility=False,
                )
                res = mod.fit(disp=False)
                if res.aic < best_aic:
                    best_aic, best_order, best_res = res.aic, (p, 1, q), res
            except Exception:
                continue
    return best_order, best_res


def run_benchmark(df: pd.DataFrame, holdout_weeks: int = 26):
    train = df.iloc[:-holdout_weeks]
    test = df.iloc[-holdout_weeks:]

    exog_map = {
        "BPCL": ["BRENT", "USDINR"],
        "MM": ["BRENT", "USDINR"],
        "BRENT": ["USDINR"],
    }
    sarima_seasonal_map = {
        "BPCL": (1, 0, 1, 52),
        "MM": (0, 0, 1, 52),
        "BRENT": (0, 0, 1, 52),
    }

    lb_26w, lb_horizons, coeff_rows = [], [], []
    forecasts = {}

    for target in ["BPCL", "MM", "BRENT"]:
        y_tr, y_te = train[target], test[target]
        ex_cols = exog_map[target]
        X_tr, X_te = train[ex_cols], test[ex_cols]

        # 1. ARIMA
        order, arima_res = fit_best_arima(y_tr)
        f_arima = arima_res.forecast(steps=holdout_weeks).values

        # 2. SARIMA
        s_order = sarima_seasonal_map[target]
        sarima_res = SARIMAX(
            y_tr,
            order=order,
            seasonal_order=s_order,
            enforce_stationarity=False,
            enforce_invertibility=False,
        ).fit(disp=False)
        f_sarima = sarima_res.forecast(steps=holdout_weeks).values

        # 3. ARIMAX (ex-post conditional evaluation)
        arimax_res = SARIMAX(
            y_tr,
            exog=X_tr,
            order=order,
            enforce_stationarity=False,
            enforce_invertibility=False,
        ).fit(disp=False)
        f_arimax = arimax_res.forecast(steps=holdout_weeks, exog=X_te).values

        for col in ex_cols:
            coeff_rows.append({
                "Target": target,
                "Exog_Variable": col,
                "Coef (Beta)": round(float(arimax_res.params[col]), 4),
                "Std_Err": round(float(arimax_res.bse[col]), 4),
                "z_stat": round(float(arimax_res.zvalues[col]), 4),
                "p_value": round(float(arimax_res.pvalues[col]), 4),
                "Significant_5pct": "Yes" if float(arimax_res.pvalues[col]) < 0.05 else "No",
            })

        # 4. Prophet
        p_df = pd.DataFrame({"ds": y_tr.index, "y": y_tr.values})
        m_prophet = Prophet(yearly_seasonality=True, weekly_seasonality=False, daily_seasonality=False, changepoint_prior_scale=0.05)
        m_prophet.fit(p_df)
        f_prophet = m_prophet.predict(pd.DataFrame({"ds": y_te.index}))["yhat"].values

        model_preds = {
            "ARIMA": (f"ARIMA{order}", f_arima, arima_res.aic, arima_res.bic),
            "SARIMA": (f"SARIMA{order}x{s_order}", f_sarima, sarima_res.aic, sarima_res.bic),
            "ARIMAX": (f"ARIMAX{order}", f_arimax, arimax_res.aic, arimax_res.bic),
            "Prophet": ("Prophet (Yearly)", f_prophet, np.nan, np.nan),
        }
        forecasts[target] = {k: v[1] for k, v in model_preds.items()}

        for mname, (spec, preds, aic, bic) in model_preds.items():
            m26 = calc_metrics(y_te.values, preds)
            m13 = calc_metrics(y_te.values[:13], preds[:13])
            m4 = calc_metrics(y_te.values[:4], preds[:4])
            lb_26w.append({
                "Asset": target,
                "Model": mname,
                "Spec": spec,
                **m26,
                "AIC": round(aic, 2) if pd.notna(aic) else np.nan,
                "BIC": round(bic, 2) if pd.notna(bic) else np.nan,
            })
            lb_horizons.append({
                "Asset": target,
                "Model": mname,
                "RMSE_4W": m4["RMSE"],
                "MAPE_4W_%": m4["MAPE_%"],
                "RMSE_13W": m13["RMSE"],
                "MAPE_13W_%": m13["MAPE_%"],
                "RMSE_26W": m26["RMSE"],
                "MAPE_26W_%": m26["MAPE_%"],
            })

    df_26w = pd.DataFrame(lb_26w)
    df_hor = pd.DataFrame(lb_horizons)
    df_coef = pd.DataFrame(coeff_rows)

    print("\n=== 26-Week Model Leaderboard ===")
    print(df_26w.to_string(index=False))
    print("\n=== ARIMAX Exogenous Coefficients ===")
    print(df_coef.to_string(index=False))
    return df_26w, df_hor, df_coef, forecasts


def main():
    parser = argparse.ArgumentParser(description="EFTSA 10-Year Time Series Benchmark")
    parser.add_argument("--refresh-live", action="store_true", help="Download fresh data from Yahoo Finance")
    parser.add_argument("--save-outputs", action="store_true", help="Overwrite CSV outputs in data/")
    args = parser.parse_args()

    df = load_data(refresh_live=args.refresh_live)
    run_adf_diagnostics(df)
    df_26w, df_hor, df_coef, _ = run_benchmark(df)

    if args.save_outputs:
        df_26w.to_csv(os.path.join(DATA_DIR, "stage2_leaderboard_26w.csv"), index=False)
        df_hor.to_csv(os.path.join(DATA_DIR, "stage2_leaderboard_horizons.csv"), index=False)
        df_coef.to_csv(os.path.join(DATA_DIR, "stage2_arimax_coeffs.csv"), index=False)
        print("\nSaved refreshed CSV leaderboards to data/")


if __name__ == "__main__":
    main()
