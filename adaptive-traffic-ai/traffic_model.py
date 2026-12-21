import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error

def train_model():
    df = pd.read_csv("traffic_data.csv")
    X = df[["hour", "day_of_week", "rain", "density"]]
    y = df["speed_kmph"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    mae = mean_absolute_error(y_test, preds)
    print(f"Model trained. Test MAE: {mae:.2f} km/h")
    return model, round(mae, 2)

def predict_speed(model, hour, day_of_week, rain, density):
    sample = pd.DataFrame([{
        "hour": hour,
        "day_of_week": day_of_week,
        "rain": rain,
        "density": density
    }])
    return max(8.0, float(model.predict(sample)[0]))
