import streamlit as st
import pandas as pd
import plotly.express as px
import google.generativeai as genai
from dotenv import load_dotenv
import os

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-2.5-flash")
st.set_page_config(page_title="Ride-Ops Intelligence Dashboard", layout="wide")

st.title("🚗 Ride-Ops Intelligence Dashboard")
st.caption("Decision support for ride-sharing operations — demand forecasting & safety risk monitoring")

# Load data
risk_df = pd.read_csv("zone_risk_summary.csv")
demand_df = pd.read_csv("demand_by_zone_hour.csv")

# --- TOP METRICS ---
col1, col2, col3 = st.columns(3)
col1.metric("Total Zones Monitored", risk_df["pickup_zone"].nunique())
col2.metric("Avg Cancellation Rate", f"{risk_df['cancellation_rate'].mean():.1%}")
col3.metric("Avg Incident Rate", f"{risk_df['incident_rate'].mean():.2%}")

st.divider()

# --- SAFETY RISK RANKING ---
st.subheader("🔴 Zones Ranked by Safety Risk")
risk_sorted = risk_df.sort_values("incident_rate", ascending=False)
fig_risk = px.bar(risk_sorted, x="pickup_zone", y="incident_rate",
                   color="incident_rate", color_continuous_scale="Reds",
                   labels={"incident_rate": "Incident Rate", "pickup_zone": "Zone"})
st.plotly_chart(fig_risk, width='stretch')

st.dataframe(risk_sorted, width='stretch', hide_index=True)

st.divider()

# --- DEMAND HEATMAP ---
st.subheader("📊 Ride Demand by Zone & Hour")
pivot = demand_df.pivot(index="pickup_zone", columns="hour", values="ride_count").fillna(0)
fig_heat = px.imshow(pivot, aspect="auto", color_continuous_scale="Blues",
                      labels=dict(x="Hour of Day", y="Zone", color="Ride Count"))
st.plotly_chart(fig_heat, width='stretch')

st.divider()

# --- SIMPLE FORECAST ---
st.subheader("🔮 Tomorrow's Demand Forecast")
st.caption("Forecast based on historical hourly patterns per zone (baseline model)")

forecast_df = demand_df.groupby("pickup_zone")["ride_count"].mean().reset_index()
forecast_df.columns = ["pickup_zone", "predicted_avg_rides_per_hour"]
forecast_df["predicted_avg_rides_per_hour"] = forecast_df["predicted_avg_rides_per_hour"].round(1)
forecast_df = forecast_df.sort_values("predicted_avg_rides_per_hour", ascending=False)

fig_forecast = px.bar(forecast_df, x="pickup_zone", y="predicted_avg_rides_per_hour",
                       color="predicted_avg_rides_per_hour", color_continuous_scale="Greens",
                       labels={"predicted_avg_rides_per_hour": "Predicted Avg Rides/Hour"})
st.plotly_chart(fig_forecast, width='stretch')

st.divider()

# --- RECOMMENDATION SECTION ---
st.subheader("💡 Recommended Actions")
top_risk_zone = risk_sorted.iloc[0]["pickup_zone"]
top_risk_value = risk_sorted.iloc[0]["incident_rate"]
busiest = demand_df.loc[demand_df["ride_count"].idxmax()]

st.warning(f"**Safety Review Needed:** {top_risk_zone} shows the highest incident rate ({top_risk_value:.2%}) — recommend prioritizing additional Pink Mode / verified drivers here.")
st.info(f"**Staffing Alert:** Peak demand observed in {busiest['pickup_zone']} at hour {int(busiest['hour'])}:00 ({int(busiest['ride_count'])} rides) — recommend increasing driver availability during this window.")

st.divider()

# --- ASK THE DASHBOARD (GEMINI CHAT) ---
st.subheader("💬 Ask the Dashboard")
st.caption("Ask questions in plain English about this data")

user_question = st.text_input("Your question:", placeholder="e.g. Which zone needs the most safety attention?")

if user_question:
    context = f"""
    You are an assistant for a ride-sharing operations dashboard. Use ONLY this data to answer:

    Zone Risk Summary (cancellation rate, incident rate per zone):
    {risk_df.to_string(index=False)}

    Ride Demand by Zone and Hour (hour is 0-23, 12 = noon):
    {demand_df.to_string(index=False)}

    Forecasted Average Rides per Hour by Zone:
    {forecast_df.to_string(index=False)}

    Question: {user_question}

    Answer concisely in 2-3 sentences, citing specific zones/numbers from the data above.
    """
    with st.spinner("Thinking..."):
        response = model.generate_content(context)
        st.success(response.text)