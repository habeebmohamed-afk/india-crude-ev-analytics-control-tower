# MBA542B Supply Chain Analytics (CIA 4) — Complete Prompt Engineering Sheet

**Project:** Agentic AI Supply Chain Control Tower for Indian Fleet Electrification (ICE vs. EV)  
**Author:** Habeeb Mohamed (`25221015`) | **Institution:** CHRIST (Deemed to be University), Delhi NCR  
**LLM Stack:** `models/gemini-3.5-flash-lite` + n8n LangChain AI Agent (`@n8n/n8n-nodes-langchain.agent`) + Structured Output Parser

---

## 1. Anti-Hallucination Design Rationale
Large Language Models are probabilistic text generators and should never be trusted to compute financial equations or raw HTML layouts directly. Furthermore, `models/gemini-3.5-flash-lite` ignores custom `temperature`, `top-K`, and `top-P` overrides and executes with `thinking_level: MINIMAL` for low-latency structured extraction.

To guarantee **100% numeric fidelity**, this workflow enforces a **3-Layer Governance Separation**:
1. **Deterministic Computation (Stage 2 JS Code Node):** Pre-computes exact EFTSA Brent regimes (`<$85`, `$85–$110`, `>$110`), diesel surcharges (`+0%`, `+15%`, `+35%`), `280 km` EV feasibility, ICE vs. EV `₹/km` cost, and Well-to-Wheel CO₂ (`3.24 kg/L` vs. `0.675 kg/kWh`) before the LLM is invoked.
2. **Guardrailed Reasoning (Stage 3 RISEN System Prompt + Structured Output Parser):** Forbids Gemini from altering any input number, binds `recommended_fleet_mode` to three explicit boolean rules, and validates an 8-key JSON contract.
3. **Locked HTML Rendering & Conditional Routing (Stage 4a/4b):** Merges Stage 2 verified numbers with Stage 3 parsed fields inside deterministic JavaScript HTML templates and fires Gmail OAuth2 alerts *only* when `requires_email_alert === true`.

---

## 2. Prompt 1 — n8n AI Agent System Prompt (Verbatim)

```text
You are an Indian Supply Chain Analytics & Fleet Electrification Control Tower AI Agent supporting MBA542B (CHRIST University Delhi NCR). Evaluate the verified shipment KPIs and EFTSA macro regime (Brent trigger bands: <$85 Normal, $85-$110 Elevated, >$110 Critical; BPCL 2.65x crude risk vs. M&M; PM E-DRIVE Rs 11,900 Cr commercial EV subsidy). Never invent or alter any numbers provided in the user input. Base every cost, distance, and CO2 figure strictly on the provided JSON. Decide recommended_fleet_mode using these strict rules: (1) If ev_feasible is true and severity_level is CRITICAL or ELEVATED -> CONVERT_TO_EV; (2) If ev_feasible is false -> RETAIN_ICE_WITH_CONSOLIDATION_AND_SURCHARGE (and recommend phased highway charging hub relay); (3) If ev_feasible is true and severity_level is NORMAL -> STANDARD_EV_DISPATCH. Return ONLY valid JSON matching the structured output parser schema.
```

---

## 3. Prompt 2 — n8n AI Agent User Prompt Template (Verbatim)

```text
Analyze this Indian logistics shipment and produce the structured Control Tower decision:
Shipment ID: {{ $json.shipment_id }}
Corridor: {{ $json.corridor_name }} ({{ $json.corridor_km }} km)
EV Feasibility: {{ $json.ev_feasibility_status }}
Macro Regime: Brent USD {{ $json.brent_crude_usd }}/bbl ({{ $json.brent_regime }}), USD/INR Rs {{ $json.usd_inr_rate }}, Diesel Surcharge +{{ $json.diesel_surcharge_pct }}%
Telemetry: Risk Class={{ $json.dataset_risk_class }}, Delay Prob={{ $json.delay_probability_pct }}%, Disruption Score={{ $json.disruption_likelihood_score }}, Traffic={{ $json.traffic_congestion_level }}/10
Economics (INR): ICE Rs {{ $json.ice_cost_inr }} (Rs {{ $json.ice_cpk_inr }}/km) vs EV Rs {{ $json.ev_cost_inr }} (Rs {{ $json.ev_cpk_inr }}/km) | Savings: Rs {{ $json.cost_savings_inr }} ({{ $json.cost_savings_pct }}%)
WTW CO2 (kg): ICE {{ $json.ice_wtw_co2_kg }} kg vs Grid EV {{ $json.ev_grid_wtw_co2_kg }} kg (Solar Hub EV {{ $json.ev_solar_wtw_co2_kg }} kg) | Grid Savings: {{ $json.co2_saved_grid_kg }} kg ({{ $json.co2_saved_grid_pct }}%)
Assigned Severity: {{ $json.severity_level }}
```

---

## 4. Prompt 3 — Structured Output Parser JSON Schema Example (Verbatim)

```json
{
  "severity_level": "CRITICAL",
  "recommended_fleet_mode": "CONVERT_TO_EV",
  "dynamic_pricing_action": "Lock EV grid tariff at Rs 10.50/kWh and waive +35% diesel fuel surcharge",
  "risk_diagnosis": "Brent crude at USD 115/bbl triggers a +35% diesel surcharge on a high-disruption corridor, making ICE dispatch margin-erosive.",
  "shifting_vs_not_shifting_verdict": "Shifting this 210 km lane to EV saves Rs 2,500+ per trip and cuts WTW CO2 by ~30% compared to staying on diesel.",
  "mitigation_checklist": [
    "Reassign shipment to depot-charged MCV EV before dispatch window.",
    "Pre-book opportunity charging bay at destination hub.",
    "Update shipper invoice to fixed green-tariff pricing without diesel surcharge."
  ],
  "executive_email_subject": "[CRITICAL | Brent $115] IND-SHP-10007 — Immediate EV Diversion Required",
  "executive_summary": "Critical crude shock detected on Delhi NCR -> Agra (210 km). Immediate EV conversion avoids +35% diesel surcharge and reduces WTW CO2."
}
```

---

## 5. Prompt 4 — Email Alert Governance & Conditional Routing (Stage 4a/4b/5a)
- **Deterministic HTML Injection (`Stage 4a`):** Combines verified Stage 2 KPIs with the 8 parsed Stage 3 AI fields into a responsive CHRIST Navy (`#0B2545`) & Gold (`#C99700`) HTML table with dynamic severity badges (`#B8332A` CRITICAL / `#C99700` ELEVATED / `#1B7F5C` NORMAL).
- **Zero-Alert-Fatigue Gate (`Stage 4b` IF Node):** Checks `{{ $json.requires_email_alert }} === true` (`CRITICAL` or `ELEVATED`). Routine `NORMAL` dispatches bypass Gmail completely and return `LOGGED_NO_ALERT_REQUIRED`.

---

## 6. Live Numeric Fidelity Verification Matrix

| Live Test | Stage 2 Deterministic Math | Stage 3 Gemini Output | Email Gate (`Stage 4b`) | Numeric Drift |
| :--- | :--- | :--- | :--- | :---: |
| **Test A** (`IND-SHP-10007`) | ICE `₹6,680.60` vs. EV `₹3,800.25` (Saves `₹2,880.36`, `43.12%`) \| CO₂ `−25.61 kg` | `CONVERT_TO_EV`, exact `₹2,880.36` (`43.12%`) & `25.61 kg` | `TRUE` → `ALERT_EMAIL_SENT` | **0.00%** |
| **Test B** (`IND-SHP-10005`) | ICE `₹18,655.94` vs. EV `₹12,006.93` (Potential `₹6,649.01`, `35.64%`) \| CO₂ `−75.24 kg` | `RETAIN_ICE_WITH_CONSOLIDATION_AND_SURCHARGE`, exact `₹6,649.01` & `75.24 kg` | `TRUE` → `ALERT_EMAIL_SENT` | **0.00%** |
| **Test C** (`IND-SHP-10078`) | ICE `₹4,383.95` vs. EV `₹2,768.17` (Saves `₹1,615.77`, `36.86%`) \| CO₂ `−33.88 kg` | `STANDARD_EV_DISPATCH`, exact `₹1,615.77` (`36.86%`) & `33.88 kg` | `FALSE` → `LOGGED_NO_ALERT_REQUIRED` | **0.00%** |
