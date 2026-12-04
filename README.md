# India Crude Oil Volatility, Equity Forecasting & Agentic AI EV Freight Control Tower

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-1B365D?logo=python&logoColor=white)](https://www.python.org/)
[![Econometrics](https://img.shields.io/badge/Models-ARIMA%20%7C%20SARIMA%20%7C%20ARIMAX%20%7C%20Prophet-C5A059)]()
[![n8n Agentic AI](https://img.shields.io/badge/n8n-5--Stage%20Agentic%20Control%20Tower-EA4B71?logo=n8n&logoColor=white)](https://n8n.io/)
[![Gemini 3.5 Flash-Lite](https://img.shields.io/badge/LLM-Gemini%203.5%20Flash--Lite%20%2B%20LangChain-4285F4)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-1B7F5C.svg)](LICENSE)

An integrated two-part **MBA Business Analytics** capstone suite linking **10 years of Indian macroeconomic & equity time-series econometrics (MBA543B — EFTSA)** directly to a **32,065-shipment Indian freight electrification simulation and live 5-stage n8n Agentic AI Control Tower (MBA542B — SCA)**.

> **Core Thesis:** India imports **88.1%** of its crude oil (Apr–Oct 2026 provisional PPAC). Using 522 weeks of verified NSE & commodity market data (`2016-12-09` to `2026-12-04`), we first prove econometrically that downstream Oil Marketing Companies (`BPCL.NS`) carry **2.65× greater crude-oil risk** and **2.19× greater USD/INR risk** than EV-transition automakers (`M&M.NS`). We then wire those exact macro trigger bands (`<$85`, `$85–$110`, `>$110/bbl`) into an automated **n8n + LangChain + Gemini Control Tower** governing Indian ICE-to-EV fleet dispatch, dynamic diesel surcharges, and Well-to-Wheel (WTW) carbon savings.

---

## Executive Snapshot

| Module | Core Scope | Key Verified Findings |
| :--- | :--- | :--- |
| **[01 — EFTSA Time Series & Portfolio Strategy](01_eftsa_time_series_portfolio/)** | 10-year weekly study (`522 weeks`) of `BPCL.NS`, `M&M.NS`, Brent (`BZ=F`), and `USD/INR` (`INR=X`) across **ARIMA, SARIMA, ARIMAX, and Prophet** | • **ARIMAX(0,1,2)** wins both Indian equities: **3.82% MAPE** (76.92% Dir. Acc.) on `BPCL.NS` and **6.14% MAPE** (80.77% Dir. Acc.) on `M&M.NS` (4W MAPE: **0.87%** / **1.46%**).<br>• **Risk Asymmetry:** `BPCL.NS` (`−1.49%` per `+$10` Brent; `−0.99%` per `+₹1` INR) is **2.65× / 2.19×** more exposed than `M&M.NS` (`−0.56%` / `−0.45%`).<br>• **Verdict (Dec 2026 — Brent $95.33, INR ₹92.53):** Avoid fresh `BPCL.NS` above `$85`; accumulate `M&M.NS` (SIP) inside a 4-sleeve Core-Satellite portfolio (45% macro hedges). |
| **[02 — SCA Agentic AI Control Tower (n8n)](02_sca_agentic_ai_control_tower/)** | **32,065 Kaggle shipments** (`11.62M fleet km`) calibrated to Indian freight economics + live 5-stage **n8n LangChain + Gemini** workflow | • **Not Shifting (100% ICE):** Freight spend surges **+₹7.82 Cr (+24.3%)** from `₹32.22 Cr` (`$80`) to `₹40.04 Cr` (`$115`).<br>• **Two-Speed EV Transition:** Immediate `≤280 km` shift (43.8% of shipments) saves **₹2.40–₹3.14 Cr** today under PM E-DRIVE (`₹11,900 Cr`); Full Hub-Enabled EV holds flat at **₹20.44 Cr** (**−42.53% to −48.95%**).<br>• **WTW CO₂ Impact:** Cuts `8,227.15 t` baseline by **−29.93%** (`5,764.51 t`, CEA FY26 grid) and **−64.97%** (`2,882.25 t`, 50% Solar PPA). |

---

## Visual Highlights

### 1. EFTSA 26-Week Model Leaderboard (`ARIMAX` vs. `ARIMA`, `SARIMA`, `Prophet`)
![EFTSA 26-Week MAPE Leaderboard](01_eftsa_time_series_portfolio/visuals/chart5_leaderboard_mape.png)

### 2. Live 5-Stage n8n Agentic AI Supply Chain Control Tower
![Live 5-Stage n8n Workflow Canvas](02_sca_agentic_ai_control_tower/visuals/n8n_workflow_canvas.png)

### 3. Supply Chain Impact: Shifting to EV vs. Not Shifting (Cost & Well-to-Wheel CO₂)
| Fleet Spend Across EFTSA Crude Regimes | Well-to-Wheel (WTW) Carbon Reduction |
| :---: | :---: |
| ![Fleet Spend Comparison](02_sca_agentic_ai_control_tower/visuals/chart2_total_freight_spend_q6.png) | ![WTW Carbon Emissions Comparison](02_sca_agentic_ai_control_tower/visuals/chart4_carbon_emissions_comparison.png) |

---

## Verified Quantitative Results

### Module 1 — EFTSA 26-Week Holdout Leaderboard (`2026-06-12` to `2026-12-04`)
| Asset | Winning Model | 4W MAPE | 13W MAPE | 26W MAPE | 26W RMSE | Dir. Acc. (%) | Prophet 26W MAPE |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`BPCL.NS`** | **ARIMAX(0,1,2)** | **0.87%** | **4.32%** | **3.82%** | ₹14.51 | **76.92%** | 15.89% |
| **`M&M.NS`** | **ARIMAX(0,1,2)** | **1.46%** | **5.96%** | **6.14%** | ₹246.34 | **80.77%** | 20.62% |
| **`BRENT`** | **ARIMA(2,1,2)** | 20.90% | 11.08% | **10.19%** | $11.86 | 50.00% | 25.02% |

### Module 2 — Live n8n Control Tower Verification (`Test A / B / C`)
| Scenario | Corridor & Macro Regime | Verified Cost & WTW CO₂ | AI Decision & Routing Outcome |
| :--- | :--- | :--- | :--- |
| **Test A** (`IND-SHP-10007`) | Delhi NCR → Agra (210 km, EV-Eligible) \| Brent `$115` Critical | ICE `₹6,680.60` vs. EV `₹3,800.25` (**Saves ₹2,880.36 / 43.12%**) \| CO₂ `−25.61 kg` | `CONVERT_TO_EV` → **`ALERT_EMAIL_SENT`** (CRITICAL) |
| **Test B** (`IND-SHP-10005`) | Mumbai → Hyderabad (667.2 km, `>280 km`) \| Brent `$95.33` Elevated | ICE `₹18,655.94` vs. EV `₹12,006.93` (Potential `₹6,649.01 / 35.64%`) \| CO₂ `−75.24 kg` | `RETAIN_ICE_WITH_CONSOLIDATION_AND_SURCHARGE` (+15%) → **`ALERT_EMAIL_SENT`** (ELEVATED) |
| **Test C** (`IND-SHP-10078`) | Bengaluru → Mysuru (158.6 km, EV-Eligible) \| Brent `$80` Normal, Low Risk | ICE `₹4,383.95` vs. EV `₹2,768.17` (**Saves ₹1,615.77 / 36.86%**) \| CO₂ `−33.88 kg` (`−30.31%`) | `STANDARD_EV_DISPATCH` → **`LOGGED_NO_ALERT_REQUIRED`** (`email_alert_sent: false`) |

---

## Repository Structure

```text
india-crude-ev-analytics-control-tower/
├── README.md                                          # Portfolio overview & executive synthesis
├── LICENSE                                            # MIT License
├── .gitignore                                         # Excludes secrets, raw Kaggle dumps & temp files
├── requirements.txt                                   # Python dependencies
├── docs/                                              # Full academic reports (.docx) & slide decks (.pptx)
│   ├── EFTSA_CIA4_Report_Habeeb_Mohamed_25221015.docx
│   ├── EFTSA_CIA4_Presentation_Habeeb_Mohamed_25221015.pptx
│   ├── SCA_CIA4_Report_Habeeb_Mohamed_25221015.docx
│   └── SCA_CIA4_Presentation_Habeeb_Mohamed_25221015.pptx
├── 01_eftsa_time_series_portfolio/
│   ├── README.md                                      # Detailed EFTSA methodology & portfolio strategy
│   ├── src/eftsa_10yr_forecasting_pipeline.py         # End-to-end 10-year forecasting & leaderboard script
│   ├── data/                                          # Verified 522-week dataset & Stage 2 CSV outputs
│   └── visuals/                                       # 10 verified econometric & forecast charts
└── 02_sca_agentic_ai_control_tower/
    ├── README.md                                      # Detailed SCA architecture, n8n import & curl guide
    ├── PROMPT_SHEET.md                                # Complete anti-hallucination prompt engineering sheet
    ├── src/sca_indian_ev_freight_simulation.py        # 32,065-shipment calibration & WTW CO₂ simulator
    ├── n8n_workflow/
    │   ├── sca_control_tower_n8n_workflow.json        # Directly importable 5-stage n8n workflow (sanitized)
    │   ├── n8n_test_shipments.json                    # Verified Test A / B / C webhook payloads
    │   └── run_demo_tests.sh                          # Reusable curl test runner (reads N8N_WEBHOOK_URL)
    ├── data/                                          # Verified regime, WTW CO₂ & risk summary CSVs
    └── visuals/                                       # 5 patched charts, n8n canvas & redacted alert cards
```

---

## Quick Start

### 1. Clone & Install Python Dependencies
```bash
git clone https://github.com/habeebmohamed-afk/india-crude-ev-analytics-control-tower.git
cd india-crude-ev-analytics-control-tower
pip install -r requirements.txt
```

### 2. Run EFTSA Time-Series Pipeline (Uses Verified Local CSV or Live `yfinance`)
```bash
python 01_eftsa_time_series_portfolio/src/eftsa_10yr_forecasting_pipeline.py
```

### 3. Run SCA 32,065-Shipment Freight Simulation
Download the [Kaggle Logistics and Supply Chain Dataset](https://www.kaggle.com/datasets/datasetengineer/logistics-and-supply-chain-dataset) into `02_sca_agentic_ai_control_tower/data/` and execute:
```bash
python 02_sca_agentic_ai_control_tower/src/sca_indian_ev_freight_simulation.py --input path/to/dynamic_supply_chain_logistics_dataset.csv
```

### 4. Import & Test the Live 5-Stage n8n Control Tower
1. Import `02_sca_agentic_ai_control_tower/n8n_workflow/sca_control_tower_n8n_workflow.json` into n8n Cloud or self-hosted n8n.
2. Attach your **Google Gemini API** credential (`models/gemini-3.5-flash-lite`) and **Gmail OAuth2** credential (replace `YOUR_ALERT_EMAIL@example.com` in Stage 5a).
3. Activate the workflow and run all 3 live test scenarios:
```bash
export N8N_WEBHOOK_URL="https://<your-n8n-instance>/webhook/sca-cia4-control-tower"
bash 02_sca_agentic_ai_control_tower/n8n_workflow/run_demo_tests.sh
```

---

## Author

**Habeeb Mohamed**  
MBA – Business Analytics (Batch 2025–27) | School of Business and Management, CHRIST (Deemed to be University), Delhi NCR  
[![GitHub](https://img.shields.io/badge/GitHub-habeebmohamed--afk-181717?logo=github)](https://github.com/habeebmohamed-afk)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Habeeb%20Mohamed-0A66C2?logo=linkedin)](https://www.linkedin.com/in/habeeb-mohamed-8925a125b)
