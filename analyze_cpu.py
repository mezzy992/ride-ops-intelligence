import pandas as pd
import time

start_time = time.time()

# Load data
df = pd.read_csv("rides_raw.csv", parse_dates=["datetime"])

# --- CLEANING ---
# Drop any rows with missing critical fields
df = df.dropna(subset=["pickup_zone", "datetime", "fare"])
# Remove impossible fares (data quality check)
df = df[(df["fare"] > 0) & (df["fare"] < 1000)]
# Remove impossible ratings
df = df[(df["driver_rating"] >= 1) & (df["driver_rating"] <= 5)]

# --- ANALYSIS 1: Demand by zone and hour ---
demand_by_zone_hour = df.groupby(["pickup_zone", "hour"]).size().reset_index(name="ride_count")

# --- ANALYSIS 2: Cancellation rate by zone ---
cancellation_by_zone = df.groupby("pickup_zone")["is_cancelled"].mean().reset_index(name="cancellation_rate")
cancellation_by_zone = cancellation_by_zone.sort_values("cancellation_rate", ascending=False)

# --- ANALYSIS 3: Safety risk score by zone ---
# Risk score = weighted combo of incident rate + late-night ride share
incident_by_zone = df.groupby("pickup_zone")["has_incident"].mean().reset_index(name="incident_rate")
late_night = df[(df["hour"] >= 22) | (df["hour"] <= 4)]
late_night_share = late_night.groupby("pickup_zone").size() / df.groupby("pickup_zone").size()
late_night_share = late_night_share.reset_index(name="late_night_share").rename(columns={0: "late_night_share"})

risk_df = incident_by_zone.merge(late_night_share, on="pickup_zone")
risk_df["risk_score"] = (risk_df["incident_rate"] * 70 + risk_df["late_night_share"] * 30).round(2)
risk_df = risk_df.sort_values("risk_score", ascending=False)

elapsed = time.time() - start_time

print(f"\n--- CPU (pandas) processing time: {elapsed:.3f} seconds ---\n")
print("Top 5 zones by cancellation rate:")
print(cancellation_by_zone.head())
print("\nTop 5 zones by safety risk score:")
print(risk_df.head())

# Save outputs for the dashboard later
demand_by_zone_hour.to_csv("demand_by_zone_hour.csv", index=False)
cancellation_by_zone.to_csv("cancellation_by_zone.csv", index=False)
risk_df.to_csv("risk_by_zone.csv", index=False)

print("\nSaved: demand_by_zone_hour.csv, cancellation_by_zone.csv, risk_by_zone.csv")