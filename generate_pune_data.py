import numpy as np, pandas as pd
np.random.seed(42)

# Real Pune lots and 4-wheeler capacities (Pune Municipal Corporation, data.gov.in "D58 Parking Lots")
LOTS = [
    ("Minarva, Misal", 246), ("Laxmi Road 709/710", 4), ("Hamalwada", 257), ("Peshve Park", 18),
    ("Haribhau Sane", 183), ("Navloba Temple", 15), ("Aryan, Babu Genu", 300), ("Shinde Tukaram (Pune Station)", 377),
    ("Dudhbhatti, Rasta Peth", 42), ("M. Gandhi (Bund Garden)", 29), ("Alpana Theatre, Ganesh Peth", 8),
    ("Shahu Udyan", 3), ("Bhavani Peth, Nagzari Nala", 20), ("P.L. Desh. Udyan", 90), ("Saibaba Temple", 24),
    ("Rajiv Gandi Udyan", 30), ("Katraj PMT, Old Octroi Naka", 12), ("Katraj Milk Dairy, PMPML", 5),
    ("Dhanakavdi, Truck Terminal", 69), ("S.Nagar FP 576", 44), ("S.Nagar, F.C. Shirole Road", 22),
    ("S.Nagar, Millenium Plaza", 40), ("S.Nagar, FP660, J.M. Road", 45), ("Sambhaji garden Mech. J.M. Road", 80),
    ("Punya nagari, Vadgaon Sheri", 48), ("Kharadi S.No. 72, Amenity Space", 177), ("Iscon Temple", 172),
]

# Usage profile per lot (ASSUMPTION): transit, leisure, or commercial (default)
def profile(name):
    n = name.lower()
    if "station" in n:
        return "transit"
    if any(k in n for k in ["udyan", "garden", "temple", "park", "bund"]):
        return "leisure"
    return "commercial"

PROFILES = {   # base level, peak height, peak hour, peak width (hours), weekend change
    "commercial": (0.20, 0.55, 18.5, 2.5, +0.05),   # rises from 8 am, peaks about 6-7 PM
    "transit":    (0.45, 0.30, 18.0, 3.0, -0.05),   # busy all day, evening peak
    "leisure":    (0.10, 0.50, 18.0, 2.5, +0.15),   # quiet on weekdays, busy evenings and weekends
}

rows = []
for lot_id, (name, cap) in enumerate(LOTS, start=1):
    base, amp, peak, width, wk = PROFILES[profile(name)]
    offset = np.random.normal(0, 0.05)              # each lot is a bit busier or quieter than the average
    for d in pd.date_range("2026-01-01", periods=90):
        weekend = d.weekday() >= 5
        for h in range(8, 22):
            rate = base + amp * np.exp(-((h - peak) ** 2) / (2 * width ** 2))
            rate += 0.01 * (h - 8) + (wk if weekend else 0) + offset + np.random.normal(0, 0.07)
            rate = float(np.clip(rate, 0, 1))        # demand above capacity is capped at full
            rows.append([lot_id, name, d.date(), h, cap, int(round(rate * cap))])

df = pd.DataFrame(rows, columns=["lot_id", "location", "date", "hour", "total_slots", "occupied"])
df.to_csv("parking_pune.csv", index=False)
print(df.shape, "rows saved to parking_pune.csv")