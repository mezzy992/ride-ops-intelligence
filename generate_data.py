import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

np.random.seed(42)
random.seed(42)

NUM_RIDES = 200_000

zones = [f"Zone {i}" for i in range(1, 11)]
zone_risk_weight = {z: np.random.uniform(0.5, 1.5) for z in zones}
zone_demand_weight = {z: np.random.uniform(0.5, 2.5) for z in zones}

start_date = datetime(2025, 1, 1)

records = []
for i in range(NUM_RIDES):
    day_offset = random.randint(0, 180)  # 6 months of data
    ride_date = start_date + timedelta(days=day_offset)
    
    # Realistic hour distribution: peaks at 8-10am and 6-9pm
    hour_choices = list(range(24))
    hour_weights = [1]*7 + [5,6,5,3,2,2,2,2,2,3,6,7,6,3,2,1,1]
    hour = random.choices(hour_choices, weights=hour_weights, k=1)[0]
    
    minute = random.randint(0, 59)
    ride_datetime = ride_date.replace(hour=hour, minute=minute)
    
    pickup_zone = random.choice(zones)
    drop_zone = random.choice(zones)
    
    rider_gender = random.choice(["M", "F"])
    

    base_cancel_prob = 0.08
    cancel_prob = base_cancel_prob * zone_demand_weight[pickup_zone]
    if hour in [8,9,18,19,20]:
        cancel_prob *= 1.4
    is_cancelled = random.random() < min(cancel_prob, 0.5)
    
    # Incident flag more likely in risky zones, late night, female riders (reflecting real safety data patterns)
    base_incident_prob = 0.01
    incident_prob = base_incident_prob * zone_risk_weight[pickup_zone]
    if hour >= 22 or hour <= 4:
        incident_prob *= 2.0
    if rider_gender == "F":
        incident_prob *= 1.3
    has_incident = random.random() < min(incident_prob, 0.15)
    
    driver_rating = round(np.random.normal(4.3, 0.5), 1)
    driver_rating = max(1.0, min(5.0, driver_rating))
    
    fare = round(np.random.uniform(50, 400), 2)
    
    records.append({
        "ride_id": i,
        "datetime": ride_datetime,
        "pickup_zone": pickup_zone,
        "drop_zone": drop_zone,
        "hour": hour,
        "rider_gender": rider_gender,
        "is_cancelled": is_cancelled,
        "has_incident": has_incident,
        "driver_rating": driver_rating,
        "fare": fare
    })

df = pd.DataFrame(records)
df.to_csv("rides_raw.csv", index=False)
print(f"Generated {len(df)} rides")
print(df.head())
print(f"\nCancellation rate: {df['is_cancelled'].mean():.2%}")
print(f"Incident rate: {df['has_incident'].mean():.2%}")