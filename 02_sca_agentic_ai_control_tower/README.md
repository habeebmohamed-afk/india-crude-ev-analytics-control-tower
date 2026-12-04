# Module 02: Agentic AI Supply Chain Control Tower (MBA542B — SCA)

**Title:** *Agentic AI Supply Chain Control Tower for Indian Fleet Electrification: Conventional (ICE/Diesel) vs. EV Transition Under Crude Oil Volatility*

---

## 1. Operational Problem & EFTSA Cross-Subject Bridge
Answering **Professor's Question 6**: *"What would be the supply chain impact if Indian transportation is converting from conventional (ICE/Diesel) to EV, or if it is NOT shifting?"*

We calibrate **32,065 operational shipments** (`11.62M fleet km`, avg. corridor `362.4 km`) from the [Kaggle Logistics & Supply Chain Dataset](https://www.kaggle.com/datasets/datasetengineer/logistics-and-supply-chain-dataset) to Indian commercial freight economics and wire our EFTSA Brent Crude trigger bands (`<$85` Normal, `$85–$110` Elevated, `>$110` Critical) directly into a **5-stage n8n Agentic AI Control Tower**.

![Live 5-Stage n8n Workflow Canvas](visuals/n8n_workflow_canvas.png)

---

## 2. Calibrated Fleet Economics & Well-to-Wheel CO₂ (`n = 32,065`)

| Brent Crude Regime | ICE Avg. (₹/km) | EV Avg. (₹/km) | Not Shifting — 100% ICE | Pragmatic EV (`≤280 km`) | Full Hub EV (100% EV) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Normal (`<$85` \| `$80/bbl`)** | ₹27.16 | ₹17.59 | ₹32.22 Cr | ₹30.38 Cr (`−5.72%`) | ₹20.44 Cr (`−36.56%`) |
| **Elevated (Current `$95.33/bbl`)** | ₹29.96 | ₹17.59 | ₹35.57 Cr | ₹33.17 Cr (`−6.74%`) | ₹20.44 Cr (`−42.53%`) |
| **Critical Shock (`>$110` \| `$115/bbl`)** | ₹33.69 | ₹17.59 | ₹40.04 Cr | ₹36.90 Cr (`−7.84%`) | ₹20.44 Cr (`−48.95%`) |

### Apples-to-Apples Well-to-Wheel (WTW) Carbon Emissions
- **100% Diesel ICE Baseline (`3.24 kg CO₂/L` WTW):** `8,227.15 tonnes CO₂`
- **Pragmatic EV Shift (`≤280 km` on CEA FY26 `0.675 kg/kWh` grid):** `7,878.11 t` (**−4.24%** / `−349.04 t`)
- **Full Hub-Enabled EV (100% Grid EV):** `5,764.51 t` (**−29.93%** / `−2,462.65 t`)
- **Full EV + 50% Solar PPA Charging Hubs:** `2,882.25 t` (**−64.97%** / `−5,344.90 t`) — cuts Scope 2 emissions for fleet operators and Scope 3 freight emissions for corporate shippers under SEBI BRSR.

---

## 3. Automated Executive HTML Alerts (Redacted for Public GitHub)

| Test A — CRITICAL (`IND-SHP-10007`, `CONVERT_TO_EV`) | Test B — ELEVATED (`IND-SHP-10005`, `RETAIN_ICE + 15%`) |
| :---: | :---: |
| ![Test A Alert](visuals/gmail_alert_test_A_critical_redacted.png) | ![Test B Alert](visuals/gmail_alert_test_B_elevated_redacted.png) |

*Note: Test C (`IND-SHP-10078`, Normal `$80`, Low Risk) routes through the FALSE branch (`LOGGED_NO_ALERT_REQUIRED`, `email_alert_sent: false`), proving zero routine alert fatigue.*

---

## 4. Import & Run the n8n Workflow Yourself
1. Open n8n Cloud or self-hosted n8n → **Workflows → Import from File** → select `n8n_workflow/sca_control_tower_n8n_workflow.json`.
2. Configure two credentials:
   - **Google Gemini (PaLM) API** on the `Google Gemini Chat Model` node (`models/gemini-3.5-flash-lite`).
   - **Gmail OAuth2** on `Stage 5a: Gmail Executive Alert` and replace `YOUR_ALERT_EMAIL@example.com` with your target email.
3. Toggle the workflow **Active** and copy your Production Webhook URL.
4. Run all three verified scenarios:
```bash
export N8N_WEBHOOK_URL="https://<your-n8n-instance>/webhook/sca-cia4-control-tower"
bash n8n_workflow/run_demo_tests.sh
```

See [`PROMPT_SHEET.md`](PROMPT_SHEET.md) for the complete anti-hallucination prompt architecture, verbatim System/User prompts, and Structured Output Parser JSON schema.
