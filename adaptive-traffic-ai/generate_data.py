import random
import pandas as pd

random.seed(42)
rows = []

for _ in range(1000):
    hour = random.randint(0, 23)
    day_of_week = random.randint(0, 6)  # 0=Mon, 6=Sun
    is_weekend = 1 if day_of_week >= 5 else 0
    rain = 1 if random.random() < 0.2 else 0

    # Simulate peak rush hours (8-10 AM and 5-8 PM on weekdays)
    if not is_weekend and (8 <= hour <= 10 or 17 <= hour <= 20):
        density = random.uniform(0.65, 0.98)
    elif 11 <= hour <= 16:
        density = random.uniform(0.35, 0.65)
    else:
        density = random.uniform(0.10, 0.35)

    if rain:
        density = min(1.0, density + 0.12)

    # Speed drops as density rises (base speed 50 km/h)
    base_speed = 50.0
    speed = max(8.0, base_speed * (1 - 0.78 * density) + random.uniform(-2.5, 2.5))

    rows.append({
        "hour": hour,
        "day_of_week": day_of_week,
        "rain": rain,
        "density": round(density, 3),
        "speed_kmph": round(speed, 2)
    })

df = pd.DataFrame(rows)
df.to_csv("traffic_data.csv", index=False)
print("Saved traffic_data.csv with", len(df), "rows.")