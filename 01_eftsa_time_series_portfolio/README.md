# Module 01: Economic & Financial Time Series Analysis (MBA543B — EFTSA)

**Title:** *Forecasting Crude Oil Volatility and Its Transmission to Indian Oil Marketing and Auto/EV Equities: A 10-Year Time Series Comparison of ARIMA, SARIMA, ARIMAX, and Prophet*

---

## 1. Research Scope & Data Pipeline
- **Window:** 10 years of weekly Friday adjusted closes (`2016-12-09` to `2026-12-04`, **522 observations**, 0 missing values) fetched via `yfinance` (`auto_adjust=True`).
- **Tickers:** `BPCL.NS` (Downstream OMC), `M&M.NS` (SUV / EV-transition automaker — selected over Tata Motors due to the Oct 24, 2025 `TATAMOTORS → TMPV` demerger break), `BZ=F` (Brent Crude), and `INR=X` (`USD/INR`).
- **Split:** First **496 weeks** (Training) vs. final **26 weeks** (`2026-06-12` to `2026-12-04`, Blind Holdout scored at **4W, 13W, and 26W**).
- **Stationarity (ADF):** All four series are confirmed $I(1)$ — non-stationary at Level (`p = 0.1352` to `0.9872`) and stationary at 1st Difference (`p < 0.0001`), locking `d = 1`.

![10-Year Price Trends](visuals/chart1_price_trends_10yr.jpg)

---

## 2. Empirical Model Leaderboard (26-Week Holdout)

| Asset | Model | Spec | RMSE | MAE | MAPE (%) | Dir. Acc. (%) | 4W MAPE | 13W MAPE |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`BPCL`** | **ARIMAX (Winner)** | `ARIMAX(0,1,2)` | **14.51** | **11.93** | **3.82%** | **76.92%** | **0.87%** | **4.32%** |
| `BPCL` | ARIMA | `ARIMA(0,1,2)` | 16.27 | 14.73 | 4.74% | 3.85% | 3.84% | 5.73% |
| `BPCL` | SARIMA | `SARIMA(0,1,2)×(1,0,1,52)` | 17.63 | 15.72 | 5.05% | 50.00% | 4.12% | 5.92% |
| `BPCL` | Prophet | `Prophet (Yearly)` | 50.38 | 48.22 | 15.89% | 53.85% | 12.04% | 11.59% |
| **`M&M`** | **ARIMAX (Winner)** | `ARIMAX(0,1,2)` | **246.34** | **201.47** | **6.14%** | **80.77%** | **1.46%** | **5.96%** |
| `M&M` | SARIMA | `SARIMA(0,1,2)×(0,0,1,52)` | 254.00 | 208.75 | 6.39% | 65.38% | 1.96% | 6.12% |
| `M&M` | ARIMA | `ARIMA(0,1,2)` | 266.18 | 218.81 | 6.68% | 7.69% | 2.18% | 6.44% |
| `M&M` | Prophet | `Prophet (Yearly)` | 676.34 | 637.31 | 20.62% | 46.15% | 19.35% | 15.76% |
| **`BRENT`** | **ARIMA (Winner)** | `ARIMA(2,1,2)` | **11.86** | **9.40** | **10.19%** | 50.00% | 20.90% | 11.08% |
| `BRENT` | SARIMA | `SARIMA(2,1,2)×(0,0,1,52)` | 11.92 | 9.46 | 10.26% | 57.69% | 21.13% | 11.18% |
| `BRENT` | ARIMAX | `ARIMAX(2,1,2)` | 11.95 | 9.73 | 10.47% | **61.54%** | 19.77% | **10.64%** |
| `BRENT` | Prophet | `Prophet (Yearly)` | 27.87 | 24.87 | 25.02% | 57.69% | **6.66%** | 16.61% |

*Methodological Note: Holdout ARIMAX is evaluated as an ex-post conditional forecast (supplying realized Brent and USD/INR) to isolate structural macro transmission; live investment decisions pair ARIMAX with scenario ranges (Normal `<$85`, Elevated `$85–$110`, Critical `>$110`).*

---

## 3. Quantified ARIMAX Macro Elasticity (Dec 4, 2026 Close)

| Target Stock | Exog Driver | Coef (β) | z-stat | p-value | Normalized % Impact |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **`BPCL.NS`** (`₹290.95`) | `BRENT` | `−0.4340` | `−5.7098` | `< 0.0001` | **−1.49%** per `+$10` Brent (`−₹4.34`) |
| **`BPCL.NS`** (`₹290.95`) | `USDINR` | `−2.8734` | `−4.4046` | `< 0.0001` | **−0.99%** per `+₹1` USD/INR (`−₹2.87`) |
| **`M&M.NS`** (`₹3,428.20`) | `BRENT` | `−1.9314` | `−2.4917` | `0.0127` | **−0.56%** per `+$10` Brent (`−₹19.31`) |
| **`M&M.NS`** (`₹3,428.20`) | `USDINR` | `−15.4813` | `−2.3643` | `0.0181` | **−0.45%** per `+₹1` USD/INR (`−₹15.48`) |
| **`BRENT`** (`$95.33`) | `USDINR` | `+0.9538` | `+3.6506` | `0.0003` | Confirms oil–Rupee macro co-movement |

**Key Ratio:** Normalizing by share price proves `BPCL.NS` is **2.65×** more sensitive to Brent Crude shocks and **2.19×** more sensitive to Rupee depreciation than `M&M.NS`.

---

## 4. Investment Verdict & Core-Satellite Portfolio Strategy
- **`BPCL.NS` (`₹290.95`) — DO NOT INVEST (Fresh Capital):** Wait for 3 consecutive weekly Brent closes `< $85/bbl`; hold existing positions with a `−10%` stop-loss (`~₹262`).
- **`M&M.NS` (`₹3,428.20`) — INVEST (Staggered SIP):** Supported by 2.65× lower crude sensitivity and India's `₹11,900 Cr` PM E-DRIVE EV policy through March 2028.
- **4-Sleeve Allocation:** `40%` Core Growth (`M&M.NS` / EV ecosystem) | `25%` Direct Crude Hedge (`ONGC.NS` / `OIL.NS`) | `20%` Currency Hedge (Large-cap IT / Export Pharma) | `15%` Tactical Liquid Dry Powder (rotate into `BPCL.NS` / `INDIGO.NS` only at Brent `< $85`).

![BPCL Forecast Comparison](visuals/chart4_forecast_BPCL.png)
