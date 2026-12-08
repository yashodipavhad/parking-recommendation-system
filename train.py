import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
import joblib

df = pd.read_csv("parking_pune.csv", parse_dates=["date"]).drop_duplicates().dropna()
df["day_of_week"] = df["date"].dt.dayofweek
df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)
df["occ_rate"] = df["occupied"] / df["total_slots"]

X = df[["lot_id", "hour", "day_of_week", "is_weekend"]]
y = df["occ_rate"]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42)

for name, m in [("Linear", LinearRegression()),
                ("RandomForest", RandomForestRegressor(n_estimators=100, random_state=42))]:
    m.fit(Xtr, ytr)
    p = m.predict(Xte)
    print(name, "MAE:", mean_absolute_error(yte, p), "R2:", r2_score(yte, p))

joblib.dump(m, "model_pune.pkl")   # m = RandomForest (last in loop)