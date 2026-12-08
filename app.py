import streamlit as st, pandas as pd, altair as alt, joblib, os, html

st.set_page_config(page_title="Where should I park?", page_icon="🅿️", layout="centered")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600&family=Barlow+Condensed:wght@600;700&display=swap');
html, body, .stApp { font-family: 'Barlow', sans-serif; }
.stApp { background: #F4F6F9; color: #101828; }
#MainMenu, footer { visibility: hidden; }
.block-container { max-width: 900px; padding-top: 2.2rem; padding-bottom: 3rem; }
[data-testid="stWidgetLabel"] p { color: #344054 !important; font-weight: 600; font-size: 0.95rem; }
.stTabs [data-baseweb="tab"] p { font-weight: 600; font-size: 1rem; }

.hero { display: flex; gap: 18px; align-items: center; margin-bottom: 1.4rem; }
.psign { flex: 0 0 auto; box-sizing: border-box; width: 64px; height: 64px; border: 3px solid #fff;
         box-shadow: 0 0 0 3px #0B5CAD; border-radius: 12px; background: #0B5CAD; color: #fff;
         font: 700 2.6rem/58px 'Barlow Condensed', sans-serif; text-align: center; margin: 3px; }
.hero h1 { margin: 0; padding: 0; font-size: 2.1rem; font-weight: 600; color: #101828; line-height: 1.15; }
.hero p { margin: 0.35rem 0 0; color: #475467; font-size: 1.02rem; max-width: 56ch; }

.tiles { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin: 0.6rem 0 1.2rem; }
.tile { background: #fff; border: 1px solid #E4E7EC; border-radius: 12px; padding: 14px 16px; }
.tile b { display: block; font: 700 2rem/1 'Barlow Condensed', sans-serif; color: #101828; }
.tile span { display: block; color: #667085; font-size: 0.86rem; margin-top: 5px; }

.board { display: flex; justify-content: space-between; align-items: center; gap: 24px;
         background: #0C1B2E; color: #fff; border-radius: 16px; padding: 26px 30px; margin: 0.8rem 0 1rem; }
.board-label { color: #9FB3C8; font-size: 0.95rem; margin-bottom: 6px; }
.board-name { font-size: 1.9rem; font-weight: 600; line-height: 1.1; }
.board-sub { color: #9FB3C8; margin-top: 8px; font-size: 0.98rem; }
.board-num { font: 700 5rem/1 'Barlow Condensed', sans-serif; text-align: right; letter-spacing: 0.02em; }
.board-unit { color: #9FB3C8; text-align: right; margin-top: 4px; }

.facts { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 0.4rem; }
.fact { background: #fff; border: 1px solid #E4E7EC; border-radius: 12px; padding: 12px 14px; }
.fact small { display: block; color: #667085; font-size: 0.82rem; }
.fact b { display: block; font-size: 1.25rem; font-weight: 600; margin-top: 3px; color: #101828; }
.fact span { display: block; color: #667085; font-size: 0.84rem; margin-top: 2px; }

.sec { font-size: 1.05rem; font-weight: 600; color: #101828; margin: 1.5rem 0 0.2rem; }
.sub { color: #667085; font-size: 0.88rem; margin-bottom: 0.6rem; }
.row { display: grid; grid-template-columns: 34px 1fr auto; gap: 14px; align-items: center;
       background: #fff; border: 1px solid #E4E7EC; border-radius: 12px; padding: 14px 18px; margin-bottom: 10px; }
.rank { width: 34px; height: 34px; border-radius: 50%; background: #EAF2FB; color: #0B5CAD;
        font: 700 1.2rem/34px 'Barlow Condensed', sans-serif; text-align: center; }
.rname { font-weight: 600; font-size: 1.08rem; }
.meter { height: 8px; border-radius: 99px; background: #EAECF0; margin-top: 8px; overflow: hidden; }
.fill { height: 100%; border-radius: 99px; }
.rmeta { color: #667085; font-size: 0.88rem; margin-top: 5px; }
.rfree { text-align: right; font: 700 1.9rem/1 'Barlow Condensed', sans-serif; color: #101828; }
.rfree span { font: 400 0.88rem 'Barlow', sans-serif; color: #667085; display: block; margin-top: 3px; }

.strip { display: grid; grid-template-columns: repeat(14, 1fr); gap: 5px; }
.cell { border-radius: 8px; padding: 7px 0; text-align: center; border: 2px solid transparent; }
.cell b { display: block; font-size: 0.8rem; font-weight: 600; }
.cell span { display: block; font-size: 0.74rem; margin-top: 2px; }
.cell.sel { border-color: #0B5CAD; }
.lv-ok { background: #DCFCE7; color: #166534; }
.lv-mid { background: #FEF3C7; color: #92400E; }
.lv-high { background: #FEE2E2; color: #991B1B; }
.legend { display: flex; flex-wrap: wrap; gap: 6px 18px; color: #667085; font-size: 0.84rem; margin-top: 10px; }
.dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 6px; }
.foot { color: #667085; font-size: 0.85rem; margin-top: 1.6rem; max-width: 76ch; }

@media (max-width: 700px) {
  .hero h1 { font-size: 1.6rem; }
  .tiles, .facts { grid-template-columns: repeat(2, 1fr); }
  .board { flex-direction: column; align-items: flex-start; }
  .board-num, .board-unit { text-align: left; }
  .board-num { font-size: 4rem; }
  .strip { grid-template-columns: repeat(7, 1fr); }
}
</style>
""", unsafe_allow_html=True)

# ---------- data and model ----------
DATA_FILE = "parking_pune.csv"
MODEL_FILE = "model_pune.pkl"
HOURS = list(range(8, 22))   # simulated data covers 8 AM to 9 PM

@st.cache_data
def load_data(path, stamp):
    return pd.read_csv(path)

@st.cache_resource
def load_model(path, stamp):
    return joblib.load(path) if os.path.exists(path) else None

df = load_data(DATA_FILE, os.path.getmtime(DATA_FILE))
model = load_model(MODEL_FILE, os.path.getmtime(MODEL_FILE) if os.path.exists(MODEL_FILE) else 0)
lots = df.groupby(["lot_id", "location"])[["total_slots"]].first().reset_index()
hist = (df.assign(r=df.occupied / df.total_slots).groupby(["lot_id", "hour"]).r.mean()
        .reset_index().rename(columns={"r": "pred"}))

def fmt(h):
    return f"{h % 12 or 12}:00 {'AM' if h < 12 else 'PM'}"

def short(h):
    return f"{h % 12 or 12}{'a' if h < 12 else 'p'}"

def level(p):
    return "ok" if p < 50 else ("mid" if p < 80 else "high")

BAR = {"ok": "#1E9E5A", "mid": "#E8A317", "high": "#D64545"}
LED = {"ok": "#4ADE80", "mid": "#FBBF24", "high": "#F87171"}

def predict_grid(lot_ids, hours, dow):
    g = pd.DataFrame([(l, h) for l in lot_ids for h in hours], columns=["lot_id", "hour"])
    if model is not None:
        X = g.assign(day_of_week=dow, is_weekend=int(dow >= 5))
        g["pred"] = model.predict(X[["lot_id", "hour", "day_of_week", "is_weekend"]])
    else:  # fallback: historical average for that lot and hour
        g = g.merge(hist, on=["lot_id", "hour"], how="left")
        g["pred"] = g["pred"].fillna(0.5)
    g["pred"] = g["pred"].clip(0, 1)
    return g

# ---------- header and inputs ----------
st.markdown(
    '<div class="hero"><div class="psign">P</div><div>'
    '<h1>Where should I park?</h1>'
    "<p>Choose when you're arriving. We predict how full each Pune car park will be and show the best options.</p>"
    '</div></div>', unsafe_allow_html=True)

c1, c2, c3 = st.columns(3)
date = c1.date_input("Date")
hour = c2.selectbox("Arrival time", HOURS, index=4, format_func=fmt)
min_free = c3.number_input("Min. free spaces", min_value=1, max_value=100, value=5, step=1,
                           help="Hide car parks that will have fewer free spaces than this.")
dow = date.weekday()

# ---------- predictions for every lot and hour ----------
grid = predict_grid(lots.lot_id, HOURS, dow).merge(lots, on="lot_id")
grid["pct"] = (grid.pred * 100).round(0).astype(int)
grid["free"] = ((1 - grid.pred) * grid.total_slots).round().astype(int)
cur = grid[grid.hour == hour]

# ---------- summary tiles ----------
total_free, total_slots = int(cur.free.sum()), int(cur.total_slots.sum())
overall = round((1 - total_free / total_slots) * 100)
nearly_full = int((cur.pct >= 90).sum())
st.markdown(
    '<div class="tiles">'
    f'<div class="tile"><b>{len(cur)}</b><span>car parks tracked</span></div>'
    f'<div class="tile"><b>{total_free:,}</b><span>free spaces at {fmt(hour)}</span></div>'
    f'<div class="tile"><b>{overall}%</b><span>overall fullness</span></div>'
    f'<div class="tile"><b>{nearly_full}</b><span>nearly full (90% or more)</span></div>'
    '</div>', unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["Recommendations", "All car parks", "About the data"])

# ================= TAB 1: recommendations =================
with tab1:
    eligible = cur[cur.free >= min_free].sort_values(["pred", "free"], ascending=[True, False]).reset_index(drop=True)
    if eligible.empty:
        st.warning(f"No car park has {min_free} or more free spaces at {fmt(hour)}. "
                   "Try another time or lower the minimum.")
    else:
        top = eligible.head(3)
        best = top.iloc[0]
        lv = level(best.pct)
        st.markdown(
            f'<div class="board"><div>'
            f'<div class="board-label">Best car park on {date.strftime("%a %d %b")} at {fmt(hour)}</div>'
            f'<div class="board-name">{html.escape(best.location)}</div>'
            f'<div class="board-sub">{best.pct}% full, {best.total_slots} spaces in total</div></div>'
            f'<div><div class="board-num" style="color:{LED[lv]}">{best.free}</div>'
            f'<div class="board-unit">spaces free</div></div></div>', unsafe_allow_html=True)

        # small but useful facts about the best car park
        prof = grid[grid.lot_id == best.lot_id].sort_values("hour").reset_index(drop=True)
        quiet, busy = prof.loc[prof.pred.idxmin()], prof.loc[prof.pred.idxmax()]
        over80 = prof[prof.pct >= 80]
        wd = predict_grid([best.lot_id], [hour], 2).pred.iloc[0]
        we = predict_grid([best.lot_id], [hour], 5).pred.iloc[0]
        diff = round((we - wd) * 100)
        if diff == 0:
            wk_val, wk_sub = "No difference", "weekend vs weekday at this time"
        else:
            wk_val = f"{abs(diff)} points {'busier' if diff > 0 else 'quieter'}"
            wk_sub = "on weekends, at this time"
        over_val = fmt(int(over80.hour.iloc[0])) if len(over80) else "Not today"
        over_sub = "first time it passes 80% full" if len(over80) else "stays under 80% full"
        st.markdown(
            '<div class="facts">'
            f'<div class="fact"><small>Quietest time</small><b>{fmt(int(quiet.hour))}</b><span>{quiet.pct}% full</span></div>'
            f'<div class="fact"><small>Busiest time</small><b>{fmt(int(busy.hour))}</b><span>{busy.pct}% full</span></div>'
            f'<div class="fact"><small>Gets very full</small><b>{over_val}</b><span>{over_sub}</span></div>'
            f'<div class="fact"><small>Weekends</small><b>{wk_val}</b><span>{wk_sub}</span></div>'
            '</div>', unsafe_allow_html=True)

        # other options
        if len(top) > 1:
            rows = ""
            for i, r in top.iloc[1:].iterrows():
                rows += (
                    f'<div class="row"><div class="rank">{i + 1}</div>'
                    f'<div><div class="rname">{html.escape(r.location)}</div>'
                    f'<div class="meter"><div class="fill" style="width:{min(r.pct, 100)}%;background:{BAR[level(r.pct)]}"></div></div>'
                    f'<div class="rmeta">{r.pct}% full</div></div>'
                    f'<div class="rfree">{r.free}<span>free of {r.total_slots}</span></div></div>')
            st.markdown('<div class="sec">Other good options</div>' + rows, unsafe_allow_html=True)

        # hour-by-hour strip for the best car park
        cells = "".join(
            f'<div class="cell lv-{level(r.pct)}{" sel" if r.hour == hour else ""}">'
            f'<b>{short(int(r.hour))}</b><span>{r.pct}%</span></div>' for r in prof.itertuples())
        st.markdown(
            f'<div class="sec">{html.escape(best.location)}: how full through the day</div>'
            f'<div class="sub">Predicted for {date.strftime("%A %d %b")}. Your arrival time is outlined in blue.</div>'
            f'<div class="strip">{cells}</div>'
            '<div class="legend">'
            f'<span><i class="dot" style="background:{BAR["ok"]}"></i>Under 50%: plenty of space</span>'
            f'<span><i class="dot" style="background:{BAR["mid"]}"></i>50 to 80%: filling up</span>'
            f'<span><i class="dot" style="background:{BAR["high"]}"></i>80% or more: hard to find a spot</span>'
            '</div>', unsafe_allow_html=True)

        # compare the top car parks across the day
        st.markdown('<div class="sec">Compare the top car parks</div>'
                    '<div class="sub">Predicted fullness through the day. The dashed line is your arrival time.</div>',
                    unsafe_allow_html=True)
        names = list(top.location)
        cdata = grid[grid.lot_id.isin(top.lot_id)][["location", "hour", "pct"]]
        lines = alt.Chart(cdata).mark_line(strokeWidth=3).encode(
            x=alt.X("hour:Q", scale=alt.Scale(domain=[8, 21]), title=None,
                    axis=alt.Axis(values=list(range(8, 22, 2)),
                                  labelExpr="datum.value == 12 ? '12 PM' : (datum.value > 12 ? (datum.value - 12) + ' PM' : datum.value + ' AM')")),
            y=alt.Y("pct:Q", scale=alt.Scale(domain=[0, 100]), title="Predicted fullness (%)"),
            color=alt.Color("location:N", scale=alt.Scale(domain=names, range=["#0B5CAD", "#7A5AF8", "#0E9384"]),
                            legend=alt.Legend(orient="bottom", title=None)))
        rule = alt.Chart(pd.DataFrame({"hour": [hour]})).mark_rule(
            color="#0B5CAD", strokeDash=[5, 4]).encode(x="hour:Q")
        st.altair_chart((lines + rule).properties(height=260), use_container_width=True)

# ================= TAB 2: all car parks =================
with tab2:
    q = st.text_input("Search car parks", placeholder="Type a name, for example Kharadi")
    peak = grid.loc[grid.groupby("lot_id").pred.idxmax()][["lot_id", "hour"]].rename(columns={"hour": "peak"})
    calm = grid.loc[grid.groupby("lot_id").pred.idxmin()][["lot_id", "hour"]].rename(columns={"hour": "calm"})
    t = cur.merge(peak, on="lot_id").merge(calm, on="lot_id").sort_values("pred").reset_index(drop=True)
    if q:
        t = t[t.location.str.contains(q, case=False, regex=False)]
    t = t.assign(Busiest=t.peak.map(fmt), Quietest=t.calm.map(fmt))[
        ["location", "pct", "free", "total_slots", "Quietest", "Busiest"]].rename(columns={
        "location": "Car park", "pct": "How full", "free": "Free spaces", "total_slots": "Total spaces"})
    st.caption(f"{len(t)} car parks, emptiest first, for {date.strftime('%a %d %b')} at {fmt(hour)}")
    st.dataframe(t, hide_index=True, use_container_width=True, column_config={
        "How full": st.column_config.ProgressColumn("How full", min_value=0, max_value=100, format="%d%%")})

# ================= TAB 3: about the data =================
with tab3:
    d_min, d_max = pd.to_datetime(df.date).min().strftime("%d %b %Y"), pd.to_datetime(df.date).max().strftime("%d %b %Y")
    st.markdown(f"""
**What the data is**
- Occupancy is **simulated**: {len(df):,} hourly records for {df.lot_id.nunique()} car parks, from {d_min} to {d_max}, between 8 AM and 9 PM.
- Car park names and 4-wheeler capacities are **real**, from the Pune Municipal Corporation (data.gov.in, "D58 Parking Lots").
- Usage patterns (rising through the day, evening peak around 6 to 7 PM) are based on published Indian parking studies, such as the Kolkata and Delhi case studies. Exact levels and the weekend effect are assumptions.

**How the prediction works**
- A Random Forest model learns fullness from the car park, hour, day of week and weekend flag.
- Fullness is predicted for every car park at your chosen date and time.

**How the ranking works**
- Car parks with fewer free spaces than your minimum are hidden.
- The rest are ranked emptiest first, using predicted percentage full.

**Limits**
- These are estimates, not live availability.
- Price and distance are not included because the source data does not have them.
""")

st.markdown(
    '<div class="foot">Predictions come from a Random Forest model trained on simulated Pune occupancy data. '
    'Lot names and capacities are real (Pune Municipal Corporation); usage patterns are based on published '
    'Indian parking studies. They are estimates, not live availability.</div>',
    unsafe_allow_html=True)