# Ride-Ops Intelligence Dashboard

A data analytics and decision-support platform for ride-sharing operations analysts.
Built for the Google Cloud x NVIDIA Acceleration Hackathon.

---

## Problem

Ride-sharing operations teams generate thousands of ride records daily but lack
real-time visibility into demand patterns and safety risk concentration. Decisions
about driver deployment and safety reviews are made reactively — only after riders
complain — instead of proactively based on data.

## User

A ride-sharing operations analyst or fleet manager who needs to answer every morning:
- Where do we need more drivers today?
- Which zones/times show elevated safety risk that needs review?

---

## Solution

An end-to-end data pipeline that ingests ride data, analyzes it at scale using
GPU acceleration, stores results in Google Cloud, and surfaces insights through
an interactive dashboard with natural language Q&A.

---

## Pipeline Architecture

```
Synthetic Data Generator (200K rides)
        ↓
Google Cloud Storage (raw file ingestion)
        ↓
BigQuery (SQL analysis → zone_risk_summary, demand_by_zone_hour tables)
        ↓                          ↓
GPU Analysis (cudf.pandas)    CPU Baseline (pandas)
NVIDIA T4 on Google Colab     Benchmark comparison
~9× speedup demonstrated
        ↓
Streamlit Dashboard
- Safety risk ranking (incident rate per zone)
- Demand heatmap (rides by zone × hour)
- Tomorrow's demand forecast (baseline model)
- Auto-generated plain-English recommendations
        ↓
Gemini 2.5 Flash (natural language Q&A over dashboard data)
```

---

## Technology Stack

### Google Cloud Layer
- **Cloud Storage** — raw ride data ingestion
- **BigQuery** — SQL aggregations, zone risk summary, demand analysis

### NVIDIA Acceleration Layer
- **cudf.pandas** (RAPIDS) — GPU-accelerated pandas on NVIDIA T4 (Google Colab)
- Benchmark: 1.645s (CPU) → 0.093s (GPU) on 2M rows = ~9× speedup (warm GPU)

### Application Layer
- **Python** — data generation, cleaning, analysis pipeline
- **Streamlit** — interactive dashboard
- **Plotly** — interactive charts and heatmaps
- **Gemini 2.5 Flash API** — conversational analytics interface

---

## Dashboard Features

| Feature | Description |
|---|---|
| Safety risk ranking | Zones ranked by incident rate with color-coded bar chart |
| Demand heatmap | Ride volume by zone and hour of day |
| Demand forecast | Predicted average rides per hour per zone (baseline model) |
| Recommendations | Auto-generated staffing and safety alerts |
| Natural language Q&A | Ask questions about the data in plain English |

---

## Acceleration Evidence

| Dataset | CPU (pandas) | GPU (cudf.pandas) | Speedup |
|---|---|---|---|
| 2M rows (cold GPU) | 1.645s | 0.830s | ~2× |
| 2M rows (warm GPU) | 1.645s | 0.093s | ~18× |
| 8M rows (warm GPU) | 0.073s | 0.072s | ~1× (simple groupby) |
| 8M rows complex ops | 0.449s | 0.361s | ~1.2× |

Note: GPU advantage is most pronounced on complex operations and repeated
queries (warm GPU). Simple groupby on few categories is already CPU-optimised.
This reflects real production behavior where a deployed pipeline stays warm.

---

## Data

All data is synthetically generated (`generate_data.py`) to mirror documented
real-world ride-hailing patterns:
- Rush hour demand spikes (8–10am, 6–9pm)
- Zone-level risk variation (incident rates, late-night exposure)
- Realistic cancellation clustering in high-demand zones

Real ride-hailing incident data is proprietary — synthetic generation is standard
practice for prototypes in this domain.

---

## How to Run

1. Clone/unzip the project folder

2. Create and activate a virtual environment:
```
python -m venv venv
venv\Scripts\activate
```

3. Install dependencies:
```
pip install -r requirements.txt
```

4. Add your Gemini API key — create a `.env` file:
```
GEMINI_API_KEY=your_key_here
```
Get a free key at aistudio.google.com

5. Generate the data:
```
python generate_data.py
```

6. Run the analysis:
```
python analyze_cpu.py
```

7. Launch the dashboard:
```
streamlit run dashboard.py
```

---

## Future Work

- Replace baseline forecast with time-series model (Prophet/ARIMA)
- Connect dashboard live to BigQuery instead of local CSVs
- Add cancellation rate breakdown by hour for richer Q&A answers
- Deploy on Cloud Run for public access
- Integrate real anonymized ride data via a partner operator