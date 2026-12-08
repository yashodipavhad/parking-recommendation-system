import pandas as pd

raw = pd.read_csv("dataset.csv").dropna()
raw["LastUpdated"] = pd.to_datetime(raw["LastUpdated"])

df = pd.DataFrame({
    "location": raw["SystemCodeNumber"],
    "date": raw["LastUpdated"].dt.date,
    "hour": raw["LastUpdated"].dt.hour,
    "total_slots": raw["Capacity"],
    "occupied": raw["Occupancy"],
})
df["lot_id"] = df["location"].astype("category").cat.codes + 1

# average the readings within each hour
df = df.groupby(["lot_id", "location", "date", "hour"], as_index=False).agg(
    total_slots=("total_slots", "first"), occupied=("occupied", "mean"))
df["occupied"] = df["occupied"].round().astype(int).clip(upper=df["total_slots"])

df = df[["lot_id", "location", "date", "hour", "total_slots", "occupied"]]
df.to_csv("parking.csv", index=False)
print(df.shape, "rows saved")
