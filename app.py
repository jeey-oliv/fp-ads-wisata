"""
Jelajah Yuk! - Tourism Dashboard (Bali, Malang, Yogyakarta)

Rooms:  Lobby  ->  Owner / Manager room  |  Visitor room  |  Kitchen (statistical analysis)
All numbers come from pre-computed CSV files in ./data (no model is trained at runtime).
"""
import html
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

from scene import scene_html

st.set_page_config(page_title="Jelajah Yuk!", page_icon="🌴", layout="wide")
DATA = Path(__file__).resolve().parent / "data"

# ----------------------------------------------------------------------------------------
# Theme: flat pastel yellow + pastel blue (no gradients)
# ----------------------------------------------------------------------------------------
BLUE, BLUE_L, BLUE_D, BLUE_X = "#7FB8E0", "#BFE0F5", "#3F7CAC", "#EAF4FB"
YEL, YEL_D, YEL_L, YEL_X = "#F2CD5C", "#D9A92B", "#FFF1B5", "#FFF8DC"
INK, MUTED, LINE = "#2B4257", "#5F7C93", "#DCE8F2"
COLORWAY = [BLUE, YEL, BLUE_D, "#E8C77A", BLUE_L, "#F3E19A", "#9CCBEA"]
CITY_COLORS = {"Bali": BLUE, "Yogyakarta": YEL, "Malang": BLUE_D}
RATING_COLORS = ["#A9B7C2", "#CBD5DC", BLUE_L, BLUE, YEL]          # 1 -> 5 stars
MODES = ["Solo", "Couples", "Family", "Friends", "Business"]
MODE_NICE = {"Solo": "Solo travelers", "Couples": "Couples", "Family": "Families", "Friends": "Friends", "Business": "Business travelers"}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
          "October", "November", "December"]
MON3 = [m[:3] for m in MONTHS]


def inject_css(page: str):
    bg = {"home": YEL_X, "visitor": YEL_X, "owner": BLUE_X, "kitchen": BLUE_X}[page]
    st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800;900&display=swap');
html, body, [class*="css"] {{font-family:'Nunito',sans-serif}}
.stApp {{background:{bg};color:{INK}}}
.block-container {{padding-top:1.2rem;max-width:1250px}}
h1,h2,h3,h4 {{color:{INK};font-weight:900}}
header[data-testid="stHeader"] {{background:transparent}}
.card {{background:#fff;border:1.5px solid {LINE};border-radius:20px;padding:18px 20px;height:100%}}
.card.blue {{background:{BLUE_X};border-color:{BLUE_L}}}
.card.yel {{background:{YEL_X};border-color:#F4E3A2}}
.card h3 {{margin:.1rem 0 .4rem}}
.card p {{color:{MUTED};margin:0}}
.tile {{background:#fff;border:1.5px solid {LINE};border-radius:18px;padding:14px 18px}}
.tile .l {{color:{MUTED};font-weight:700;font-size:.88rem}}
.tile .v {{font-size:1.9rem;font-weight:900;line-height:1.15;color:{INK}}}
.tile .s {{color:{MUTED};font-size:.88rem}}
.tile.y {{background:{YEL_L};border-color:#F4E3A2}} .tile.b {{background:{BLUE_X};border-color:{BLUE_L}}}
.howto {{background:{YEL_L};border-radius:14px;padding:10px 16px;margin:4px 0 14px;color:#5B4A12;font-size:.95rem}}
.say {{background:#fff;border-left:6px solid {BLUE};border-radius:12px;padding:10px 16px;margin:6px 0;color:{INK}}}
.chip {{display:inline-block;background:{BLUE_X};color:{BLUE_D};border-radius:99px;padding:3px 12px;margin:2px 5px 2px 0;font-size:.82rem;font-weight:800}}
.chip.y {{background:{YEL_L};color:#8A6B00}}
.tag {{display:inline-block;border-radius:8px;padding:2px 10px;font-size:.76rem;font-weight:900;margin-right:8px;color:{INK}}}
.vcard {{background:#fff;border-radius:22px;overflow:hidden;border:1.5px solid {LINE};margin-bottom:10px}}
.vcard .top {{padding:12px 18px;font-weight:900;font-size:1.08rem;color:{INK}}}
.vcard .body {{padding:12px 18px 16px}}
.bar {{height:12px;background:#EEF3F7;border-radius:99px;overflow:hidden;margin:6px 0 2px}}
.bar > div {{height:100%;border-radius:99px;background:{YEL}}}
.big {{font-size:1.7rem;font-weight:900;line-height:1}}
.stars {{color:{YEL_D};letter-spacing:2px;font-size:1.05rem}}
.month {{border-radius:14px;padding:10px 4px;text-align:center;font-weight:800;color:{INK};border:1.5px solid {LINE}}}
.month small {{display:block;font-weight:700;color:{MUTED};font-size:.72rem}}
div.stButton>button, div.stDownloadButton>button {{border:0;border-radius:14px;background:{BLUE};color:{INK};font-weight:900;min-height:2.7rem}}
div.stButton>button:hover, div.stDownloadButton>button:hover {{background:{BLUE_L};color:{INK}}}
button[data-baseweb="tab"] {{font-weight:800}}
div[data-baseweb="tab-highlight"] {{background-color:{YEL}!important}}
span[data-baseweb="tag"] {{background:{BLUE_L}!important;color:{INK}!important}}
div[data-testid="stMetric"] {{background:#fff;border:1.5px solid {LINE};padding:12px 16px;border-radius:16px}}
.footer {{color:{MUTED};text-align:center;padding:22px 0 4px;font-size:.85rem}}
</style>""", unsafe_allow_html=True)


# ----------------------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------------------
def header(title, sub, size=54):
    try:
        components.html(scene_html(title, sub, size), height=258)
    except Exception:
        st.title(title); st.caption(sub)


def plot(fig, key=None):
    try:
        st.plotly_chart(fig, width="stretch", key=key)
    except TypeError:
        st.plotly_chart(fig, use_container_width=True, key=key)


def button(label, key=None, **kw):
    try:
        return st.button(label, key=key, width="stretch", **kw)
    except TypeError:
        return st.button(label, key=key, use_container_width=True, **kw)


def table(df, **kw):
    try:
        st.dataframe(df, width="stretch", hide_index=True, **kw)
    except TypeError:
        st.dataframe(df, use_container_width=True, hide_index=True, **kw)


def style(fig, h=340, legend=True, title=None):
    fig.update_layout(height=h, title=title, colorway=COLORWAY, paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(255,255,255,.7)", font=dict(family="Nunito, sans-serif", color=INK),
                      margin=dict(t=48 if title else 14, b=10, l=10, r=10), showlegend=legend,
                      legend=dict(orientation="h", y=-0.2, title_text=""))
    fig.update_xaxes(gridcolor="#EAF0F5", zeroline=False)
    fig.update_yaxes(gridcolor="#EAF0F5", zeroline=False)
    return fig


def howto(text):
    st.markdown(f"<div class='howto'>{text}</div>", unsafe_allow_html=True)


def say(text):
    st.markdown(f"<div class='say'>{text}</div>", unsafe_allow_html=True)


def tile(label, value, sub="", kind=""):
    return f"<div class='tile {kind}'><div class='l'>{label}</div><div class='v'>{value}</div><div class='s'>{sub}</div></div>"


def tiles(items):
    cols = st.columns(len(items))
    for c, it in zip(cols, items):
        c.markdown(tile(*it), unsafe_allow_html=True)


def pct(x, d=0):
    return f"{x:.{d}%}"


def stars(x):
    n = int(round(x))
    return "★" * n + "☆" * (5 - n)


def rank_pct(series, value):
    """Share of places (0-1) that are below `value`."""
    return float((series < value).mean())


def of10(x):
    return f"{round(x * 10):d} in 10"


def effect_label(name, v):
    if name.startswith("epsilon"):
        return "negligible" if v < .01 else "small" if v < .08 else "moderate" if v < .26 else "strong"
    return "negligible" if v < .1 else "small" if v < .3 else "moderate" if v < .5 else "strong"


def p_text(p):
    return "p < 0.001" if p < .001 else f"p = {p:.3f}"


# ----------------------------------------------------------------------------------------
# Data
# ----------------------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def read_csv(name):
    p = DATA / name
    return pd.read_csv(p) if p.exists() else pd.DataFrame()


REQUIRED = ["cluster_atraksi.csv", "rekomendasi_bayesian.csv", "kpi_dashboard.csv"]
missing = [f for f in REQUIRED if not (DATA / f).exists()]
if missing:
    st.error(f"Missing data files: {', '.join(missing)}. Put the notebook exports in the `data/` folder (see README).")
    st.stop()

A = read_csv("cluster_atraksi.csv")
KPI = read_csv("kpi_dashboard.csv")
BAYES = read_csv("rekomendasi_bayesian.csv")
RATING_DIST = read_csv("rating_dist.csv")
RATING_GRP = read_csv("rating_group_dist.csv")
YEAR_CITY = read_csv("year_city.csv")
MONTH_CITY = read_csv("month_city.csv")
MODE_CITY = read_csv("mode_city.csv")
ORIGIN_CITY = read_csv("origin_city.csv")
COUNTRY = read_csv("country.csv")
ATTR_MONTH = read_csv("attraction_month.csv")
TESTS = read_csv("hypothesis_tests.csv")
DUNN_CITY = read_csv("dunn_city.csv")
DUNN_MODE = read_csv("dunn_VisitMode.csv")
RES_MT = read_csv("residual_mode_type.csv")
CA = read_csv("correspondence.csv")
OR = read_csv("odds_ratios.csv")
IRR = read_csv("irr_month.csv")
TYPE_MODE = read_csv("type_mode_satisfaction.csv")
PRED = read_csv("pred_satisfaction.csv")
PRED_META = read_csv("pred_satisfaction_meta.csv")
RULES = read_csv("association_rules.csv")
GAP = read_csv("gap_analysis.csv")

NUM = ["jumlah_kunjungan", "rata_rating", "median_rating", "persen_rating5", "persen_mancanegara", "cv_kunjungan_bulanan"]
A[NUM] = A[NUM].apply(pd.to_numeric, errors="coerce")
BAYES[["R", "v", "peluang_puas", "bayesian_rating"]] = BAYES[["R", "v", "peluang_puas", "bayesian_rating"]].apply(pd.to_numeric, errors="coerce")
MODE_COLS = [c for c in A.columns if c.startswith("prop_mode_")]
CONT_COLS = [c for c in A.columns if c.startswith("prop_benua_")]
mode_name = lambda c: c.replace("prop_mode_", "")
cont_name = lambda c: c.replace("prop_benua_", "").replace("_", " ")


def get_kpi(name, default):
    x = KPI.loc[KPI.indikator.eq(name), "nilai"]
    return float(x.iloc[0]) if len(x) else default


TOTAL = int(get_kpi("Total transaksi ulasan", A.jumlah_kunjungan.sum()))
N_PLACES = int(get_kpi("Jumlah tempat wisata", len(A)))
AVG_RATING = get_kpi("Rata-rata rating", np.average(A.rata_rating, weights=A.jumlah_kunjungan))
N_COUNTRY = int(get_kpi("Jumlah negara asal", COUNTRY.shape[0] if not COUNTRY.empty else 0))
PCT5 = get_kpi("Persentase rating 5", np.average(A.persen_rating5, weights=A.jumlah_kunjungan) * 100) / 100
YEARS = f"{int(YEAR_CITY.VisitYear.min())}–{int(YEAR_CITY.VisitYear.max())}" if not YEAR_CITY.empty else ""


def name_clusters(df):
    prof = df.groupby("cluster_kprototypes").agg(v=("jumlah_kunjungan", "mean"), r=("rata_rating", "mean"))
    med_v, avg_r = df.jumlah_kunjungan.median(), df.rata_rating.mean()
    names = {}
    for k, row in prof.iterrows():
        if row.v >= med_v:
            names[k] = "Crowd Magnets" if row.r >= avg_r - 0.1 else "Busy but Bittersweet"
        else:
            names[k] = "Hidden Gems" if row.r >= avg_r else "Quiet Corners"
    seen = {}
    for k in list(names):
        seen[names[k]] = seen.get(names[k], 0) + 1
        if seen[names[k]] > 1:
            names[k] = f"{names[k]} {k}"
    return names


CLUSTER_NAME = name_clusters(A)
A["cluster_name"] = A.cluster_kprototypes.map(CLUSTER_NAME)
if not GAP.empty and "rata_cluster_acuan" in GAP.columns:
    _ref = GAP.rata_cluster_acuan[GAP.fitur.eq("rata_rating")].iloc[0]
    REF_CLUSTER = int((A.groupby("cluster_kprototypes").rata_rating.mean() - _ref).abs().idxmin())
else:
    REF_CLUSTER = int(A.groupby("cluster_kprototypes").jumlah_kunjungan.mean().idxmax())
MED_V, MED_R = A.jumlah_kunjungan.median(), A.rata_rating.median()
MED_CV = A.cv_kunjungan_bulanan.median()


def position(r):
    hv, hr = r.jumlah_kunjungan >= MED_V, r.rata_rating >= MED_R
    return ("Star attraction" if hv and hr else "Busy, could delight more" if hv else "Hidden gem" if hr else "Growing spot")


POSITION_TEXT = {
    "Star attraction": "Lots of visitors and happy ones. Keep the quality up and protect the experience at peak times.",
    "Busy, could delight more": "Plenty of visitors, but ratings are below most places. The biggest win is a better experience.",
    "Hidden gem": "Visitors love it but few people know it. The biggest win is being easier to find.",
    "Growing spot": "Still small. Build visibility and reviews step by step while keeping visitors happy.",
}
A["position"] = A.apply(position, axis=1)


def month_index(aid=None, ids=None):
    """Calendar-month visit index (100 = average month)."""
    d = ATTR_MONTH[ATTR_MONTH.AttractionId.eq(aid)] if aid is not None else ATTR_MONTH[ATTR_MONTH.AttractionId.isin(ids)]
    s = d.groupby("VisitMonth")["count"].sum().reindex(range(1, 13), fill_value=0)
    return (s / s.mean() * 100) if s.sum() else s


def seg_table(aid):
    return BAYES[BAYES.AttractionId.eq(aid)][["VisitMode", "R", "v", "peluang_puas"]].copy()


def sat_prob(aids, mode, origin, month):
    if PRED.empty:
        return pd.Series(dtype=float)
    p = PRED[PRED.VisitMode.eq(mode) & PRED.origin.eq(origin) & PRED.AttractionId.isin(aids)]
    if month:
        p = p[p.VisitMonth.eq(month)]
    return p.groupby("AttractionId").p_satisfied.mean()


# ----------------------------------------------------------------------------------------
# Navigation
# ----------------------------------------------------------------------------------------
if "page" not in st.session_state:
    st.session_state.page = "home"


def go_to(p):
    st.session_state.page = p


def back_button(key):
    if button("Back to lobby", key=key):
        go_to("home")
        st.rerun()


# ========================================================================================
# LOBBY
# ========================================================================================
def home():
    header("Jelajah Yuk!", "Plan the perfect trip. Grow the perfect place.")
    st.markdown("### Who are you today?")
    a, b, c = st.columns([1, 1, .8], gap="large")
    with a:
        st.markdown("<div class='card blue'><h3>Attraction Owner / Manager</h3>"
                    "<p>See who visits your place, what makes them happy, when to run promotions "
                    "and get a simple action plan.</p></div>", unsafe_allow_html=True)
        if button("Enter the Owner room", key="go_owner"):
            go_to("owner"); st.rerun()
    with b:
        st.markdown("<div class='card yel'><h3>Visitor</h3>"
                    "<p>Tell us how you travel and we will suggest places that travelers like you loved, "
                    "plus what to visit next.</p></div>", unsafe_allow_html=True)
        if button("Enter the Visitor room", key="go_visitor"):
            go_to("visitor"); st.rerun()
    with c:
        st.markdown("<div class='card'><h3>The Kitchen</h3>"
                    "<p>For our analysts: all statistical tests, models and calculations behind the dashboard.</p></div>",
                    unsafe_allow_html=True)
        if button("Open the Kitchen", key="go_kitchen"):
            go_to("kitchen"); st.rerun()

    st.markdown("### The data at a glance")
    st.caption(f"Based on {TOTAL:,} TripAdvisor reviews written between {YEARS}. Numbers count reviews, not every visitor.")
    tiles([("Reviews", f"{TOTAL:,}", "from travelers", "b"), ("Places", f"{N_PLACES}", "in Bali, Malang, Yogyakarta", "y"),
           ("Average rating", f"{AVG_RATING:.1f} / 5", f"{pct(PCT5)} gave 5 stars", "b"),
           ("Home countries", f"{N_COUNTRY}", "where reviewers come from", "y")])
    l, r = st.columns(2)
    city = A.groupby("kota", as_index=False).jumlah_kunjungan.sum().sort_values("jumlah_kunjungan", ascending=False)
    f = px.bar(city, x="kota", y="jumlah_kunjungan", color="kota", text_auto=".3s", color_discrete_map=CITY_COLORS)
    style(f, 320, False, "Reviews per city").update_layout(xaxis_title="", yaxis_title="Reviews")
    with l: plot(f)
    top = A.nlargest(8, "jumlah_kunjungan").sort_values("jumlah_kunjungan")
    f = px.bar(top, x="jumlah_kunjungan", y="Attraction", color="kota", orientation="h", color_discrete_map=CITY_COLORS)
    style(f, 320, True, "Most reviewed places").update_layout(xaxis_title="Reviews", yaxis_title="")
    with r: plot(f)
    st.markdown("<div class='footer'>Jelajah Yuk! · Tourism insights for happier holidays</div>", unsafe_allow_html=True)


# ========================================================================================
# KITCHEN  (all statistics)
# ========================================================================================
def kitchen():
    h, b = st.columns([5, 1])
    with b: back_button("back_k")
    header("The Kitchen", "Where the statistics are cooked.", 50)
    st.caption("Statistical analysis room for the project team. Each tab follows a stage of the project blueprint.")
    tabs = st.tabs(["Descriptive statistics", "Hypothesis tests", "Regression models", "Clustering",
                    "Recommendation models", "Data & methods"])

    # ---------------- descriptive
    with tabs[0]:
        tiles([("Review transactions", f"{TOTAL:,}", YEARS, "b"), ("Attractions", N_PLACES, "", "y"),
               ("Mean rating", f"{AVG_RATING:.2f}", "", "b"), ("5-star share", pct(PCT5, 1), "", "y"),
               ("Origin countries", N_COUNTRY, "", "b")])
        l, r = st.columns(2)
        ty = A.groupby("jenis", as_index=False).jumlah_kunjungan.sum().sort_values("jumlah_kunjungan")
        f = px.bar(ty, x="jumlah_kunjungan", y="jenis", orientation="h", color_discrete_sequence=[BLUE])
        style(f, 420, False, "Reviews by attraction type").update_layout(xaxis_title="Reviews", yaxis_title="")
        with l: plot(f)
        if not RATING_DIST.empty:
            f = px.bar(RATING_DIST, x="rating", y="count", text=RATING_DIST.pct.map(lambda z: f"{z:.1%}"), color_discrete_sequence=[YEL])
            style(f, 420, False, "Rating distribution").update_layout(xaxis_title="Rating", yaxis_title="Reviews")
            with r: plot(f)
        l, r = st.columns(2)
        if not MODE_CITY.empty:
            m = MODE_CITY.copy(); m["pct"] = m["count"] / m.groupby("city")["count"].transform("sum")
            f = px.bar(m, x="city", y="pct", color="VisitMode", text=m.pct.map(lambda z: f"{z:.0%}"), category_orders={"VisitMode": MODES})
            style(f, 340, True, "Visit mode mix by city (100%)").update_layout(yaxis_tickformat=".0%", xaxis_title="", yaxis_title="Share")
            with l: plot(f)
        if not ORIGIN_CITY.empty:
            o = ORIGIN_CITY.groupby("origin", as_index=False)["count"].sum()
            f = px.pie(o, names="origin", values="count", hole=.55, color_discrete_sequence=[BLUE, YEL])
            style(f, 340, True, "Domestic vs international reviewers")
            with r: plot(f)
        l, r = st.columns(2)
        if not COUNTRY.empty:
            t10 = COUNTRY.head(10).sort_values("count")
            f = px.bar(t10, x="count", y="UserCountry", orientation="h", color_discrete_sequence=[BLUE_D])
            style(f, 380, False, "Top 10 origin countries").update_layout(xaxis_title="Reviews", yaxis_title="")
            with l: plot(f)
            cc = COUNTRY.assign(log_reviews=np.log10(COUNTRY["count"]))
            f = px.choropleth(cc, locations="UserCountry", locationmode="country names", color="log_reviews", hover_name="UserCountry",
                              hover_data={"count": True, "log_reviews": False}, color_continuous_scale=["#EAF4FB", BLUE, BLUE_D])
            style(f, 380, False, "Origin countries (log10 reviews)").update_layout(margin=dict(t=48, b=0, l=0, r=0), coloraxis_colorbar=dict(thickness=10, title=""))
            f.update_geos(showframe=False, showcountries=True, countrycolor="#ffffff", bgcolor="rgba(0,0,0,0)")
            with r: plot(f)
        l, r = st.columns(2)
        if not YEAR_CITY.empty:
            f = px.line(YEAR_CITY, x="VisitYear", y="count", color="city", markers=True, color_discrete_map=CITY_COLORS)
            style(f, 340, True, "Reviews per year and city").update_layout(xaxis_title="", yaxis_title="Reviews")
            with l: plot(f)
        if not MONTH_CITY.empty:
            f = px.line(MONTH_CITY, x="VisitMonth", y="count", color="city", markers=True, color_discrete_map=CITY_COLORS)
            style(f, 340, True, "Reviews by calendar month (years pooled)").update_layout(
                xaxis=dict(tickmode="array", tickvals=list(range(1, 13)), ticktext=MON3, title=""), yaxis_title="Reviews")
            with r: plot(f)
        if not RATING_GRP.empty:
            g = RATING_GRP[RATING_GRP.group_by.eq("Visit mode")].assign(Rating=lambda x: x.Rating.astype(str))
            f = px.bar(g, x="group", y="pct_within", color="Rating", color_discrete_sequence=RATING_COLORS,
                       category_orders={"Rating": ["1", "2", "3", "4", "5"]})
            style(f, 340, True, "Rating mix by visit mode (100%)").update_layout(yaxis_tickformat=".0%", xaxis_title="", yaxis_title="Share")
            plot(f)
        st.caption("Review volume drops in 2020–2021 (pandemic). Ratings pile up at 4–5, so the 5-star share is used as the satisfaction signal.")

    # ---------------- tests
    with tabs[1]:
        st.markdown("##### Stage 3 — Hypothesis tests (alpha = 0.05, effect sizes reported)")
        if not TESTS.empty:
            tt = TESTS.copy()
            tt["p-value"] = tt.p_value.map(lambda p: "< 0.001" if p < .001 else f"{p:.3f}")
            tt["effect"] = tt.apply(lambda z: f"{z.effect_size_name} = {z.effect_size:.3f} ({effect_label(z.effect_size_name, z.effect_size)})", axis=1)
            table(tt[["test", "method", "statistic", "p-value", "effect"]].assign(statistic=lambda x: x.statistic.round(1)))
        st.caption("With 50,000+ reviews even tiny differences are significant, so effect size matters more than the p-value: "
                   "differences in rating by city, visit mode and origin are real but small.")
        l, r = st.columns(2)
        with l:
            st.markdown("**Dunn post-hoc, rating by city** (Bonferroni)")
            if not DUNN_CITY.empty: table(DUNN_CITY.drop(columns="test").round(4))
        with r:
            st.markdown("**Dunn post-hoc, rating by visit mode** (Bonferroni)")
            if not DUNN_MODE.empty: table(DUNN_MODE.drop(columns="test").round(4))
        if not RES_MT.empty:
            pv = RES_MT.pivot(index="row", columns="col", values="residual")
            f = go.Figure(go.Heatmap(z=pv.values, x=pv.columns, y=pv.index, zmid=0, text=np.round(pv.values, 1), texttemplate="%{text}",
                                     colorscale=[[0, BLUE], [.5, "#FFFFFF"], [1, YEL]], zmin=-15, zmax=15, colorbar=dict(title="Residual")))
            style(f, 340, False, "Standardized residuals: visit mode × attraction type").update_xaxes(tickangle=-40)
            plot(f)
            st.caption("Residual > +2: more often than expected under independence; < −2: less often.")
        if not CA.empty:
            f = px.scatter(CA, x="dim1", y="dim2", text="label", color="kind", color_discrete_sequence=[BLUE_D, YEL_D])
            f.update_traces(textposition="top center", marker=dict(size=11))
            f.add_hline(y=0, line_color="#C8D5D8"); f.add_vline(x=0, line_color="#C8D5D8")
            style(f, 460, True, f"Correspondence analysis: dim 1 ({CA.inertia_dim1.iloc[0]:.0%}), dim 2 ({CA.inertia_dim2.iloc[0]:.0%})")
            plot(f)

    # ---------------- regression
    with tabs[2]:
        st.markdown("##### Stage 4a — Logistic regression: 5-star vs. other ratings")
        if not OR.empty:
            o = OR.copy()
            o["label"] = o.group + ": " + o.level + " (vs " + o.reference + ")"
            o = o.sort_values("odds_ratio")
            colors = [BLUE_D if lo > 1 else YEL_D if hi < 1 else "#B9C7CB" for lo, hi in zip(o.ci_low, o.ci_high)]
            f = go.Figure(go.Scatter(x=o.odds_ratio, y=o.label, mode="markers", marker=dict(size=10, color=colors),
                                     error_x=dict(type="data", symmetric=False, array=o.ci_high - o.odds_ratio, arrayminus=o.odds_ratio - o.ci_low, color="#9FB3B8")))
            f.add_vline(x=1, line_dash="dash", line_color=INK)
            style(f, max(380, 24 * len(o) + 80), False, "Odds ratios (95% CI)").update_xaxes(type="log", title="Odds ratio (log scale)")
            plot(f)
            table(OR.round(3))
            st.caption("Blue = higher odds of 5 stars than the reference, yellow = lower, grey = interval crosses 1. "
                       "Fallback model from the blueprint; the ordinal logit is in the notebook.")
        st.markdown("##### Stage 4b — Poisson regression: review counts by calendar month (incidence rate ratios vs. January)")
        if not IRR.empty:
            scope = st.selectbox("Scope", list(IRR.scope.unique()), key="k_irr")
            g = IRR[IRR.scope.eq(scope)].copy(); g["month_name"] = g.month.map(lambda i: MON3[i - 1])
            f = px.bar(g, x="month_name", y="irr", error_y=g.ci_high - g.irr, error_y_minus=g.irr - g.ci_low,
                       color_discrete_sequence=[BLUE], category_orders={"month_name": MON3})
            f.add_hline(y=1, line_dash="dash", line_color=INK)
            style(f, 340, False, f"IRR by month · {scope}").update_layout(xaxis_title="", yaxis_title="IRR (95% CI)")
            plot(f)
            st.caption(f"Attraction fixed effects included; overdispersion found (Pearson chi2/df = {g.dispersion.iloc[0]:.1f}), so standard errors are scaled (quasi-Poisson).")
            table(g[["month", "irr", "ci_low", "ci_high", "p_value"]].round(3))

    # ---------------- clustering
    with tabs[3]:
        st.markdown("##### Stage 5 — Clustering (K-Prototypes labels from the notebook) and gap analysis")
        st.caption(f"Cluster names: {CLUSTER_NAME}. Reference cluster for gap analysis: {CLUSTER_NAME.get(REF_CLUSTER, REF_CLUSTER)}. Only {len(A)} attractions, so this is a descriptive segmentation.")
        f = px.scatter(A, x="PC1", y="PC2", color="cluster_name", hover_name="Attraction", hover_data=["kota", "jenis"], color_discrete_sequence=[BLUE_D, YEL_D, BLUE, YEL])
        f.update_traces(marker=dict(size=13))
        style(f, 420, True, "PCA (2 components) coloured by cluster")
        plot(f)
        prof = A.groupby("cluster_name").agg(places=("Attraction", "count"), visits=("jumlah_kunjungan", "mean"), rating=("rata_rating", "mean"),
                                             five_star=("persen_rating5", "mean"), international=("persen_mancanegara", "mean"), cv=("cv_kunjungan_bulanan", "mean")).round(3).reset_index()
        table(prof)
        if not GAP.empty:
            st.markdown("**Exported gap analysis table**"); table(GAP)
        table(A[["Attraction", "kota", "jenis", "cluster_name", "jumlah_kunjungan", "rata_rating", "persen_rating5", "persen_mancanegara", "cv_kunjungan_bulanan"]].round(3))

    # ---------------- recommenders
    with tabs[4]:
        st.markdown("##### Stage 6 — Recommendation models")
        st.markdown("**A. Bayesian average** by visit mode: WR = v/(v+m) · R + m/(v+m) · C, with R = mean rating of the segment, v = its reviews, "
                    "m = median review count, C = overall mean rating.")
        st.markdown("**C. Satisfaction probability:** logistic regression on visit mode, origin, month and attraction (target: rating = 5).")
        if len(PRED_META): table(PRED_META)
        st.markdown("**D. Association rules** (pairs, lift > 1, min. 20 shared travelers)")
        if not RULES.empty: table(RULES.round(3))
        st.caption("Collaborative filtering (SVD / KNN, optional component B) is not included.")

    # ---------------- methods
    with tabs[5]:
        st.markdown(f"- **Source:** TripAdvisor review transactions for {N_PLACES} attractions in Bali, Malang and Yogyakarta, {YEARS}; {TOTAL:,} reviews after cleaning.\n"
                    "- **Available:** visitor origin, visit mode, attraction / city / type, year-month, rating (1–5).\n"
                    "- **Not available:** ticket price, facilities, review text, transport, age/gender, spending, revenue or marketing cost.\n"
                    "- **Coverage:** only travelers who wrote a TripAdvisor review.\n"
                    "- Month patterns pool several years (including the pandemic drop), so they are patterns within the observation period, not a fixed annual season.")
        table(pd.DataFrame({
            "Stage": ["2 Descriptive", "3 Tests", "4 Regression", "5 Clustering", "6 Recommendation"],
            "Methods": ["Frequencies, shares, trends, distributions",
                        "Kruskal-Wallis + Dunn, Mann-Whitney U, Chi-square, Cramér's V, standardized residuals, correspondence analysis",
                        "Logistic regression (odds ratios), Poisson regression with attraction effects (IRR)",
                        "K-Prototypes / K-Means / Hierarchical, PCA, gap analysis",
                        "Bayesian average, satisfaction-probability model, association rules"],
            "Shown in": ["Lobby, Kitchen", "Kitchen", "Kitchen (translated into plain advice in the Owner room)",
                         "Kitchen (translated into advice in the Owner room)", "Visitor room"]}))
    st.markdown("<div class='footer'>Jelajah Yuk! · The Kitchen</div>", unsafe_allow_html=True)


# ========================================================================================
# OWNER ROOM (plain language)
# ========================================================================================
PRIO = {"High": ("Do first", YEL), "Medium": ("Do next", BLUE_L), "Low": ("Nice to have", "#E6EDF2")}


def advise(r):
    """Gap-analysis rules from the blueprint, written for non-statisticians."""
    ref = A[(A.cluster_kprototypes == REF_CLUSTER) & (A.AttractionId != r.AttractionId)]
    if ref.empty:
        ref = A[A.AttractionId != r.AttractionId]
    out = []
    seg = seg_table(r.AttractionId).set_index("VisitMode")
    if r.rata_rating >= MED_R and r.jumlah_kunjungan < MED_V:
        out.append(dict(p="High", title="Visitors love you, but not enough people know about you",
                        ev=f"Your rating is {r.rata_rating:.1f} out of 5, which is better than most places, but only {int(r.jumlah_kunjungan):,} travelers reviewed you.",
                        do=["Make your TripAdvisor and Google Maps pages shine: fresh photos, opening hours, short videos.",
                            "Invite happy visitors to leave a review (a QR code at the exit works well).",
                            "Team up with a bigger nearby attraction or hotel for a combined itinerary or ticket."]))
    gap_intl = r.persen_mancanegara - ref.persen_mancanegara.mean()
    if gap_intl < -0.10:
        gaps = sorted(((r[c] - ref[c].mean(), cont_name(c)) for c in CONT_COLS if ref[c].mean() > .05))
        best = [n for _, n in gaps[:2]]
        out.append(dict(p="High", title="Visitors from abroad are an open opportunity",
                        ev=f"About {of10(r.persen_mancanegara)} of your reviewers come from abroad, versus {of10(ref.persen_mancanegara.mean())} at the busiest places.",
                        do=[f"Aim your promotion at travelers from {' and '.join(best)}, where you trail the busiest places the most." if best else "Aim your promotion at the regions that the busiest places attract.",
                            "Offer information in English (and other main languages) and make booking easy online.",
                            "Ask tour operators and hotels in your city to include you in their packages."]))
    elif gap_intl > 0.10:
        out.append(dict(p="Low", title="Your international appeal is a strength",
                        ev=f"About {of10(r.persen_mancanegara)} of your reviewers come from abroad, more than at the busiest places ({of10(ref.persen_mancanegara.mean())}).",
                        do=["Keep multilingual information up to date.",
                            "Bring in more domestic visitors during quiet months to balance things out."]))
    for m in MODE_COLS:
        k = mode_name(m)
        if k in seg.index and seg.loc[k, "v"] >= 30:
            share, ref_share = r[m], ref[m].mean()
            if share < ref_share * 0.7 and ref_share - share > 0.04 and seg.loc[k, "R"] >= r.rata_rating:
                out.append(dict(p="Medium", title=f"Attract more {MODE_NICE[k].lower()}",
                                ev=f"{MODE_NICE[k]} are only {pct(share)} of your reviewers (about {pct(ref_share)} at the busiest places), yet they rate you {seg.loc[k, 'R']:.1f}, higher than your overall {r.rata_rating:.1f}.",
                                do=[f"Create a package or promotion made for {MODE_NICE[k].lower()} and feature it on your listing.",
                                    "Promote where this group looks for ideas (social media, travel blogs, partner hotels)."]))
    for k in seg.index:
        if seg.loc[k, "v"] >= 30 and seg.loc[k, "R"] <= r.rata_rating - 0.3:
            out.append(dict(p="Medium", title=f"{MODE_NICE[k]} are less happy with you",
                            ev=f"{MODE_NICE[k]} rate you {seg.loc[k, 'R']:.1f}, which is {r.rata_rating - seg.loc[k, 'R']:.1f} points below your average of {r.rata_rating:.1f}.",
                            do=["Ask this group directly what could be better (a 3-question exit survey is enough).",
                                "Try one small change at a time, for example guidance, queues or options that suit this group, and see if ratings improve."]))
    if ref.rata_rating.mean() - r.rata_rating >= 0.2 and r.jumlah_kunjungan >= MED_V:
        out.append(dict(p="High", title="You are busy, but visitors are not as delighted as they could be",
                        ev=f"Your rating is {r.rata_rating:.1f} and {pct(r.persen_rating5)} of reviewers gave 5 stars. At comparable busy places it is {ref.rata_rating.mean():.1f} and {pct(ref.persen_rating5.mean())}.",
                        do=["Walk through a visit as a guest: arrival, queues, crowd flow, signs, staff help.",
                            "Reply politely to low-rated reviews and let visitors see what you improved."]))
    idx = month_index(aid=r.AttractionId)
    if r.cv_kunjungan_bulanan > MED_CV and r.jumlah_kunjungan >= 100 and idx.sum() > 0:
        quiet = [MONTHS[i - 1] for i in idx.index if idx[i] < 85]
        busy = [MONTHS[i - 1] for i in idx.index if idx[i] > 115]
        out.append(dict(p="Medium", title="Your visitor numbers swing a lot through the year",
                        ev=(f"Quietest months: {', '.join(quiet)}. " if quiet else "") + (f"Busiest months: {', '.join(busy)}." if busy else ""),
                        do=[f"Run promotions and special offers in {', '.join(quiet[:3])}." if quiet else "Run promotions in your quietest months (see the 'When to promote' tab).",
                            "Offer off-peak deals or events to even things out, and add staff in the busy months."]))
    if not out:
        out.append(dict(p="Low", title="Keep doing what works",
                        ev="You are in line with the busiest places on visibility, visitor mix, ratings and timing.",
                        do=["Keep your current approach and check these pages again every quarter.",
                            "Test small ideas, such as a new package for one visitor group, to keep growing."]))
    order = {"High": 0, "Medium": 1, "Low": 2}
    return sorted(out, key=lambda d: order[d["p"]])


def owner():
    h, b = st.columns([5, 1])
    with b: back_button("back_o")
    header("Owner Room", "Know your visitors. Grow your place.")
    with st.container(border=True):
        st.markdown("**Choose your place**")
        c1, c2 = st.columns(2)
        city = c1.selectbox("City", sorted(A.kota.unique()), key="o_city")
        name = c2.selectbox("Attraction", sorted(A[A.kota.eq(city)].Attraction), key="o_place")
    r = A[A.Attraction.eq(name)].iloc[0]

    tabs = st.tabs(["Who visits?", "My place", "Who is happiest?", "When to promote", "How do I compare?", "Action plan"])

    # ------------------------------------------------------------ 1. who visits
    with tabs[0]:
        howto("Pick a city and a kind of attraction to see who travels there, where they come from and which months are busy.")
        c1, c2 = st.columns(2)
        fc = c1.selectbox("City", ["All cities"] + sorted(A.kota.unique()), key="o1_city")
        ft = c2.selectbox("Kind of attraction", ["All kinds"] + sorted(A.jenis.unique()), key="o1_type")
        mask = pd.Series(True, index=A.index)
        if fc != "All cities": mask &= A.kota.eq(fc)
        if ft != "All kinds": mask &= A.jenis.eq(ft)
        S = A[mask]
        if S.empty:
            st.warning("No places match this choice. Try another combination.")
        else:
            w = S.jumlah_kunjungan
            intl = np.average(S.persen_mancanegara, weights=w)
            modes = pd.Series({mode_name(m): np.average(S[m], weights=w) for m in MODE_COLS}).sort_values(ascending=False)
            conts = pd.Series({cont_name(c): np.average(S[c], weights=w) for c in CONT_COLS}).sort_values(ascending=False)
            idx = month_index(ids=S.AttractionId)
            tiles([("Traveler reviews", f"{int(w.sum()):,}", f"across {len(S)} place(s)", "b"),
                   ("Average rating", f"{np.average(S.rata_rating, weights=w):.1f} / 5", stars(np.average(S.rata_rating, weights=w)), "y"),
                   ("From abroad", of10(intl), "of reviewers", "b"),
                   ("Busiest month", MONTHS[int(idx.idxmax()) - 1] if idx.sum() else "-", "most reviews", "y")])
            say(f"Most visitors travel as <b>{MODE_NICE[modes.index[0]].lower()}</b> ({pct(modes.iloc[0])}), followed by {MODE_NICE[modes.index[1]].lower()} ({pct(modes.iloc[1])}).")
            say(f"The biggest group of visitors comes from <b>{conts.index[0]}</b> ({pct(conts.iloc[0])}). About {of10(intl)} reviewers live outside Indonesia.")
            l, r_ = st.columns(2)
            md = modes.rename_axis("Mode").reset_index(name="share"); md["label"] = md.Mode.map(MODE_NICE)
            f = px.bar(md.sort_values("share"), x="share", y="label", orientation="h", text=md.sort_values("share").share.map(lambda z: f"{z:.0%}"), color_discrete_sequence=[BLUE])
            style(f, 320, False, "How visitors travel").update_layout(xaxis_tickformat=".0%", xaxis_title="", yaxis_title="")
            with l: plot(f)
            cd = conts.rename_axis("Region").reset_index(name="share").sort_values("share")
            f = px.bar(cd, x="share", y="Region", orientation="h", text=cd.share.map(lambda z: f"{z:.0%}"), color_discrete_sequence=[YEL])
            style(f, 320, False, "Where visitors come from").update_layout(xaxis_tickformat=".0%", xaxis_title="", yaxis_title="")
            with r_: plot(f)
            d = pd.DataFrame({"Month": MON3, "Index": idx.values})
            d["Level"] = np.where(d.Index >= 115, "Busy", np.where(d.Index <= 85, "Quiet", "Average"))
            f = px.bar(d, x="Month", y="Index", color="Level", category_orders={"Month": MON3},
                       color_discrete_map={"Busy": YEL, "Quiet": BLUE, "Average": "#D6E2EA"})
            f.add_hline(y=100, line_dash="dot", line_color=MUTED, annotation_text="average month")
            style(f, 300, True, "Which months are busy?").update_layout(xaxis_title="", yaxis_title="Compared with an average month (100)")
            plot(f)

    # ------------------------------------------------------------ 2. my place
    with tabs[1]:
        howto(f"A quick report card for <b>{name}</b> compared with the other {len(A) - 1} places in this dashboard.")
        peers = A[A.Attraction.ne(name)]
        pop = rank_pct(A.jumlah_kunjungan, r.jumlah_kunjungan)
        hap = rank_pct(A.rata_rating, r.rata_rating)
        abr = rank_pct(A.persen_mancanegara, r.persen_mancanegara)
        st.markdown(f"<div class='card blue'><h3>{html.escape(name)}</h3><span class='chip'>{r.kota}</span><span class='chip y'>{r.jenis}</span>"
                    f"<span class='chip'>{r.position}</span><p style='margin-top:8px'>{POSITION_TEXT[r.position]}</p></div>", unsafe_allow_html=True)
        st.write("")
        tiles([("Popularity", f"{int(r.jumlah_kunjungan):,} reviews", f"More reviews than {pct(pop)} of places", "b"),
               ("Happiness", f"{stars(r.rata_rating)} {r.rata_rating:.1f}", f"Rated higher than {pct(hap)} of places · {pct(r.persen_rating5)} gave 5 stars", "y"),
               ("Visitors from abroad", of10(r.persen_mancanegara), f"More international than {pct(abr)} of places", "b")])
        st.write("")
        l, r_ = st.columns(2)
        md = pd.DataFrame({"Mode": [MODE_NICE[mode_name(c)] for c in MODE_COLS], "share": [r[c] for c in MODE_COLS]}).sort_values("share")
        f = px.bar(md, x="share", y="Mode", orientation="h", text=md.share.map(lambda z: f"{z:.0%}"), color_discrete_sequence=[BLUE])
        style(f, 300, False, "Who visits you").update_layout(xaxis_tickformat=".0%", xaxis_title="", yaxis_title="")
        with l: plot(f)
        seg = seg_table(r.AttractionId)
        if len(seg):
            seg = seg.assign(Group=seg.VisitMode.map(MODE_NICE), Reliable=np.where(seg.v >= 30, "Enough reviews", "Few reviews (take with care)"))
            f = px.bar(seg.sort_values("R"), x="R", y="Group", orientation="h", color="Reliable", text=seg.sort_values("R").apply(lambda z: f"{z.R:.1f} ({int(z.v)} reviews)", axis=1),
                       color_discrete_map={"Enough reviews": YEL, "Few reviews (take with care)": "#E6EDF2"})
            f.add_vline(x=r.rata_rating, line_dash="dot", line_color=MUTED, annotation_text="your average")
            style(f, 300, True, "Who rates you best").update_layout(xaxis=dict(range=[0, 5.4], title="Average rating"), yaxis_title="")
            with r_: plot(f)
        top_seg = seg[seg.v >= 30].sort_values("R", ascending=False) if len(seg) else seg
        if len(top_seg):
            say(f"<b>{MODE_NICE[top_seg.iloc[0].VisitMode]}</b> give you the best ratings ({top_seg.iloc[0].R:.1f}).")

    # ------------------------------------------------------------ 3. who is happiest
    with tabs[2]:
        howto("A 5-star review is the clearest sign of a delighted visitor. See which groups give 5 stars most often, and which groups are missing from your type of attraction.")
        by = st.radio("Show 5-star reviews by", ["How people travel", "Where they come from", "City"], horizontal=True, key="o3_by")
        gb = {"How people travel": "Visit mode", "Where they come from": "Origin", "City": "City"}[by]
        g = RATING_GRP[RATING_GRP.group_by.eq(gb) & RATING_GRP.Rating.eq(5)].copy()
        if len(g):
            g["label"] = g.group.map(lambda x: MODE_NICE.get(x, x))
            g = g.sort_values("pct_within")
            g["Highlight"] = np.where(g.pct_within == g.pct_within.max(), "Happiest", "Others")
            f = px.bar(g, x="pct_within", y="label", orientation="h", color="Highlight", text=g.pct_within.map(lambda z: f"{z:.0%}"),
                       color_discrete_map={"Happiest": YEL, "Others": BLUE_L})
            style(f, 300, False, "Share of reviews that give 5 stars").update_layout(xaxis_tickformat=".0%", xaxis_title="", yaxis_title="")
            plot(f)
            hi, lo = g.iloc[-1], g.iloc[0]
            say(f"<b>{hi.label}</b> are the most likely to give 5 stars ({pct(hi.pct_within)}); <b>{lo.label}</b> the least ({pct(lo.pct_within)}).")
        st.markdown("#### Find your untapped visitors")
        tsel = st.selectbox("Kind of attraction", sorted(A.jenis.unique()), index=sorted(A.jenis.unique()).index(r.jenis), key="o3_type")
        if not RES_MT.empty:
            rr = RES_MT[RES_MT.col.eq(tsel)].sort_values("residual")
            fans = rr[rr.residual > 2].sort_values("residual", ascending=False)
            rare = rr[rr.residual < -2]
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("<div class='card yel'><h3>Already love this</h3><p>Visitor groups that choose this kind of place more often than usual.</p></div>", unsafe_allow_html=True)
                st.write(", ".join(MODE_NICE[x] for x in fans.row) if len(fans) else "No group stands out.")
            with c2:
                st.markdown("<div class='card blue'><h3>Room to grow</h3><p>Visitor groups that choose this kind of place less often than usual.</p></div>", unsafe_allow_html=True)
                st.write(", ".join(MODE_NICE[x] for x in rare.row) if len(rare) else "No group stands out.")
        tm = TYPE_MODE[(TYPE_MODE.AttractionType.eq(tsel)) & (TYPE_MODE["count"] >= 30)]
        if len(tm):
            b = tm.sort_values("pct5").iloc[-1]
            say(f"For this kind of attraction, <b>{MODE_NICE[b.VisitMode]}</b> are the happiest group: {pct(b.pct5)} of them give 5 stars.")
        else:
            st.caption("Too few reviews to name a happiest group for this kind of attraction.")

    # ------------------------------------------------------------ 4. when to promote
    with tabs[3]:
        howto("Each tile is a month. Blue months are quiet, a good time for promotions. Yellow months are busy, so prepare extra staff and capacity. Based on reviews from several past years.")
        c1, c2 = st.columns(2)
        ids_choice = c1.radio("Look at", ["My place", "All places in my city", "All places of my kind in my city"], key="o4_scope")
        n_promo = c2.slider("How many promotion months do you want to plan?", 1, 4, 3, key="o4_n")
        if ids_choice == "My place":
            idx = month_index(aid=r.AttractionId)
        elif ids_choice == "All places in my city":
            idx = month_index(ids=A[A.kota.eq(r.kota)].AttractionId)
        else:
            sub = A[A.kota.eq(r.kota) & A.jenis.eq(r.jenis)]
            idx = month_index(ids=sub.AttractionId)
        if idx.sum() == 0:
            st.warning("Not enough data for this choice.")
        else:
            cols = st.columns(6)
            for i in range(12):
                v = idx.iloc[i]
                bg, lab = ((YEL, "Busy") if v >= 115 else (YEL_L, "Above average") if v >= 105 else (BLUE, "Quiet") if v <= 85 else (BLUE_X, "Below average") if v <= 95 else ("#FFFFFF", "Average"))
                cols[i % 6].markdown(f"<div class='month' style='background:{bg}'>{MON3[i]}<small>{lab}</small></div>", unsafe_allow_html=True)
                if i == 5:
                    cols = st.columns(6)
            quiet = [MONTHS[int(m) - 1] for m in idx.sort_values().index[:n_promo]]
            busy = [MONTHS[int(m) - 1] for m in idx.sort_values(ascending=False).index[:2]]
            st.write("")
            say(f"Best months for <b>promotions</b>: <b>{', '.join(quiet)}</b>.")
            say(f"Prepare for crowds in: <b>{', '.join(busy)}</b>.")
            if idx.min() > 85 and idx.max() < 115:
                st.caption("Visits are fairly even through the year, so timing matters less than visibility and experience.")
            st.caption("The data covers several years, including the pandemic drop, so use this as a guide, not a calendar guarantee.")

    # ------------------------------------------------------------ 5. compare
    with tabs[4]:
        howto("Each dot is an attraction. The further right, the more reviews. The higher up, the happier the visitors. Your place is the big yellow dot.")
        d = A.copy(); d["is_me"] = np.where(d.Attraction.eq(name), "Your place", "Other places")
        f = px.scatter(d, x="jumlah_kunjungan", y="rata_rating", color="is_me", hover_name="Attraction", log_x=True,
                       hover_data={"kota": True, "jenis": True, "is_me": False}, size=np.where(d.is_me.eq("Your place"), 22, 11),
                       color_discrete_map={"Your place": YEL_D, "Other places": BLUE})
        f.add_vline(x=MED_V, line_dash="dot", line_color=MUTED); f.add_hline(y=MED_R, line_dash="dot", line_color=MUTED)
        for tx, ty_, txt in [(.97, .97, "Stars"), (.03, .97, "Hidden gems"), (.97, .03, "Busy, could delight more"), (.03, .03, "Growing")]:
            f.add_annotation(xref="paper", yref="paper", x=tx, y=ty_, text=txt, showarrow=False, font=dict(color=MUTED, size=13),
                             xanchor="right" if tx > .5 else "left", yanchor="top" if ty_ > .5 else "bottom")
        style(f, 430, False).update_layout(xaxis_title="Number of reviews (more = right)", yaxis_title="Average rating (happier = up)")
        plot(f)
        say(f"<b>{name}</b> is a <b>{r.position.lower()}</b>.")
        st.markdown("#### Places like yours")
        dist = np.sqrt((A.PC1 - r.PC1) ** 2 + (A.PC2 - r.PC2) ** 2)
        like = A.assign(dist=dist)[A.Attraction.ne(name)].nsmallest(3, "dist")
        cols = st.columns(3)
        for c, (_, q) in zip(cols, like.iterrows()):
            diff = q.rata_rating - r.rata_rating
            note = (f"Rated {abs(diff):.1f} higher than you." if diff > .05 else f"Rated {abs(diff):.1f} lower than you." if diff < -.05 else "Rated about the same as you.")
            c.markdown(f"<div class='card'><b>{html.escape(q.Attraction)}</b><br><span class='chip'>{q.kota}</span><span class='chip y'>{q.jenis}</span>"
                       f"<p style='margin-top:6px'>{stars(q.rata_rating)} {q.rata_rating:.1f} · {int(q.jumlah_kunjungan):,} reviews</p><p>{note}</p></div>", unsafe_allow_html=True)
        st.markdown("#### Learn from the best")
        best = A[(A.jumlah_kunjungan >= MED_V) & A.Attraction.ne(name)].nlargest(3, "rata_rating")
        cols = st.columns(3)
        for c, (_, q) in zip(cols, best.iterrows()):
            c.markdown(f"<div class='card yel'><b>{html.escape(q.Attraction)}</b><br><span class='chip'>{q.kota}</span>"
                       f"<p style='margin-top:6px'>{stars(q.rata_rating)} {q.rata_rating:.1f} · {int(q.jumlah_kunjungan):,} reviews · {pct(q.persen_rating5)} 5-star</p>"
                       f"<p>Busy and loved: a good benchmark.</p></div>", unsafe_allow_html=True)

    # ------------------------------------------------------------ 6. action plan
    with tabs[5]:
        howto(f"Ideas to bring more visitors to <b>{name}</b>, built from the data. Tick the ones you want to do and download your plan.")
        items = advise(r)
        chosen = []
        for i, it in enumerate(items):
            lab, col = PRIO[it["p"]]
            with st.container(border=True):
                st.markdown(f"<span class='tag' style='background:{col}'>{lab}</span><b>{it['title']}</b>", unsafe_allow_html=True)
                st.write(it["ev"])
                st.markdown("**What you can do**\n" + "\n".join(f"- {a}" for a in it["do"]))
                if st.checkbox("Add to my plan", key=f"plan_{name}_{i}"):
                    chosen.append(it)
        if not RULES.empty:
            nxt = RULES[RULES.if_visited.eq(name)].sort_values("lift", ascending=False).head(3)
            if len(nxt):
                with st.container(border=True):
                    st.markdown("**Partner ideas**")
                    for _, q in nxt.iterrows():
                        st.markdown(f"- Out of 100 travelers who reviewed {name} and another place, about {round(q.confidence * 100)} also reviewed **{q.then_also}**. Consider a joint itinerary or combo ticket.")
        text = f"ACTION PLAN - {name} ({r.kota})\n\n" + "\n\n".join(
            f"{i + 1}. {it['title']}\n   Why: {it['ev']}\n" + "\n".join(f"   - {a}" for a in it["do"]) for i, it in enumerate(chosen)) if chosen else "Tick the ideas you want to include."
        st.download_button("Download my action plan", data=text, file_name="action_plan.txt", mime="text/plain", disabled=not chosen)
        st.caption("This dashboard has no price, cost or revenue data, so the ideas focus on visitors, timing and experience.")
    st.markdown("<div class='footer'>Jelajah Yuk! · Owner Room</div>", unsafe_allow_html=True)


# ========================================================================================
# VISITOR ROOM
# ========================================================================================
def card_html(rank, r, mode, month):
    band = [BLUE_L, YEL_L][(rank - 1) % 2]
    chips = [f"<span class='chip'>{html.escape(r.AttractionCity)}</span>", f"<span class='chip y'>{html.escape(r.AttractionType)}</span>"]
    if month and ATTR_MONTH[ATTR_MONTH.AttractionId.eq(r.AttractionId)]["count"].sum() >= 100:
        idx = month_index(aid=r.AttractionId)
        if idx[month] >= 112: chips.append(f"<span class='chip y'>Busier than usual in {MON3[month - 1]}</span>")
        elif idx[month] <= 88: chips.append(f"<span class='chip'>Quieter than usual in {MON3[month - 1]}</span>")
    if r.v < 30:
        chips.append("<span class='chip y'>Only a few reviews</span>")
    p = r.get("p_sat", np.nan)
    pbar = ""
    if not np.isnan(p):
        pbar = (f"<div style='margin-top:10px'><span class='big'>{p:.0%}</span> <b>chance you'll love it</b>"
                f"<div class='bar'><div style='width:{min(p, 1) * 100:.0f}%'></div></div></div>")
    who = MODE_NICE[mode].lower()
    why = (f"<span class='stars'>{stars(r.bayesian_rating)}</span> <b>{r.bayesian_rating:.1f}</b> traveler score · "
           f"{int(r.v):,} reviews from {who}")
    return (f"<div class='vcard'><div class='top' style='background:{band}'>{rank}. {html.escape(r.Attraction)}</div>"
            f"<div class='body'>{''.join(chips)}<div style='margin-top:8px'>{why}</div>{pbar}</div></div>")


def visitor():
    h, b = st.columns([5, 1])
    with b: back_button("back_v")
    header("Visitor Room", "Tell us how you travel. We'll find your place in the sun.")
    tabs = st.tabs(["Find my place", "Where next?", "Compare places"])
    modes = [m for m in MODES if m in set(BAYES.VisitMode)]
    cities = sorted(BAYES.AttractionCity.unique())
    types = sorted(BAYES.AttractionType.unique())

    with tabs[0]:
        howto("Fill in your trip and press the button. Each card shows how happy travelers like you were, and your own chance of loving the place.")
        with st.container(border=True):
            st.markdown("### About your trip")
            x, y = st.columns(2)
            with x:
                mode = st.selectbox("Who are you traveling with?", modes, format_func=lambda z: {"Solo": "Just me", "Couples": "My partner", "Family": "My family", "Friends": "My friends", "Business": "Work trip"}[z], key="v_mode")
                dest = st.multiselect("Where do you want to go? (empty = anywhere)", cities, key="v_city")
                kinds = st.multiselect("What do you enjoy? (empty = anything)", types, key="v_types")
            with y:
                month_name = st.selectbox("When are you going?", ["Not sure yet"] + MONTHS, key="v_month")
                origin_label = st.selectbox("Where are you from?", ["Indonesia", "Outside Indonesia"], key="v_origin")
                sort_by = st.radio("Show me first", ["Places travelers like me rate best", "Places I'm most likely to love"], key="v_sort")
                topn = st.slider("How many ideas?", 3, 10, 6, key="v_n")
            c1, c2 = st.columns([3, 1])
            with c1: go_btn = button("Recommend places for me", key="v_go")
            with c2: surprise = button("Surprise me", key="v_surprise")
        if go_btn or surprise:
            month = MONTHS.index(month_name) + 1 if month_name != "Not sure yet" else None
            origin = "Domestic" if origin_label == "Indonesia" else "International"
            res = BAYES[BAYES.VisitMode.eq(mode) & (BAYES.v >= 5)].copy()
            if dest: res = res[res.AttractionCity.isin(dest)]
            if kinds: res = res[res.AttractionType.isin(kinds)]
            res["p_sat"] = res.AttractionId.map(sat_prob(res.AttractionId.unique(), mode, origin, month))
            key = ["bayesian_rating", "v"] if sort_by.startswith("Places travelers") else ["p_sat", "bayesian_rating"]
            res = res.sort_values(key, ascending=False).drop_duplicates("AttractionId")
            res = res.head(10).sample(1, random_state=int(np.random.randint(0, 10_000))) if (surprise and len(res)) else res.head(topn)
            st.session_state.v_result = res
            st.session_state.v_ctx = dict(mode=mode, month=month, origin=origin_label, city=dest, kinds=kinds, surprise=bool(surprise))
        if "v_result" in st.session_state:
            res, ctx = st.session_state.v_result, st.session_state.v_ctx
            st.markdown("### " + ("Your surprise pick" if ctx["surprise"] else "Your shortlist"))
            st.caption(f"For {MODE_NICE[ctx['mode']].lower()} · {', '.join(ctx['city']) or 'anywhere'} · "
                       f"{', '.join(ctx['kinds']) or 'any activity'} · {MONTHS[ctx['month'] - 1] if ctx['month'] else 'any month'} · from {ctx['origin']}")
            if res.empty:
                st.warning("No match yet. Try adding more cities or activities.")
            else:
                cols = st.columns(2)
                for i, (_, r) in enumerate(res.iterrows()):
                    with cols[i % 2]:
                        st.markdown(card_html(i + 1, r, ctx["mode"], ctx["month"]), unsafe_allow_html=True)
            with st.expander("How do we pick these places?"):
                st.markdown("- The **traveler score** only counts reviews from people who travel like you (for example families or couples).\n"
                            "- Places with very few reviews are pulled toward the average, so one lucky 5-star review cannot beat a place that hundreds of people rated highly.\n"
                            "- **Chance you'll love it** estimates how likely a traveler like you is to give 5 stars, using your travel style, home region, month and the place itself. It is a rough guide, not a promise.")
        st.markdown("<div class='footer'>Have a sunny trip!</div>", unsafe_allow_html=True)

    with tabs[1]:
        howto("Pick a place you have visited or love. We show where other travelers went as well.")
        if RULES.empty:
            st.info("Not enough travelers with several visits to suggest next stops.")
        else:
            p0 = st.selectbox("I just visited…", sorted(set(RULES.if_visited)), key="v_next")
            sub = RULES[RULES.if_visited.eq(p0)].sort_values(["lift", "confidence"], ascending=False).head(5)
            st.markdown(f"### After {p0}, travelers also went to")
            for i, (_, q) in enumerate(sub.iterrows(), 1):
                info = A[A.Attraction.eq(q.then_also)]
                tag = f"{info.jenis.iloc[0]} · {info.kota.iloc[0]}" if len(info) else ""
                with st.container(border=True):
                    st.markdown(f"**{i}. {q.then_also}**  \n{tag}")
                    st.progress(float(min(q.confidence, 1)), text=f"About {round(q.confidence * 100)} out of every 100 travelers who reviewed {p0} (and another place) also reviewed it")
            st.caption("Based on travelers who reviewed at least two different places.")

    with tabs[2]:
        howto("Pick 2 or 3 places and see them side by side.")
        names = st.multiselect("Choose 2–3 places", sorted(A.Attraction), max_selections=3, key="v_cmp")
        c1, c2, c3 = st.columns(3)
        mode = c1.selectbox("I travel with", modes, format_func=lambda z: MODE_NICE[z], key="v_cmp_mode")
        month_name = c2.selectbox("Month", ["Not sure yet"] + MONTHS, key="v_cmp_month")
        origin_label = c3.selectbox("I am from", ["Indonesia", "Outside Indonesia"], key="v_cmp_origin")
        if len(names) >= 2:
            month = MONTHS.index(month_name) + 1 if month_name != "Not sure yet" else None
            origin = "Domestic" if origin_label == "Indonesia" else "International"
            sub = A[A.Attraction.isin(names)].set_index("Attraction")
            ps = sat_prob(sub.AttractionId.tolist(), mode, origin, month)
            cols = st.columns(len(names))
            for col, n in zip(cols, names):
                r = sub.loc[n]
                seg = BAYES[(BAYES.AttractionId.eq(r.AttractionId)) & BAYES.VisitMode.eq(mode)]
                chance = pct(ps.get(r.AttractionId, np.nan)) if r.AttractionId in ps.index else "n/a"
                score = f"{stars(seg.bayesian_rating.iloc[0])} {seg.bayesian_rating.iloc[0]:.1f}" if len(seg) else "n/a"
                with col:
                    st.markdown(f"<div class='card'><h3>{html.escape(n)}</h3><span class='chip'>{r.kota}</span><span class='chip y'>{r.jenis}</span></div>", unsafe_allow_html=True)
                    st.markdown(tile("Score from travelers like you", score, f"{int(seg.v.iloc[0]):,} reviews" if len(seg) else "", "b"), unsafe_allow_html=True)
                    st.markdown(tile("Chance you'll love it", chance, "", "y"), unsafe_allow_html=True)
                    st.markdown(tile("Overall rating", f"{r.rata_rating:.1f} / 5", f"{int(r.jumlah_kunjungan):,} reviews · {pct(r.persen_rating5)} gave 5 stars", "b"), unsafe_allow_html=True)
                    st.markdown(tile("Visitors from abroad", of10(r.persen_mancanegara), "", "y"), unsafe_allow_html=True)
        else:
            st.info("Pick at least two places to compare.")
    st.markdown("<div class='footer'>Jelajah Yuk! · Visitor Room</div>", unsafe_allow_html=True)


# ----------------------------------------------------------------------------------------
page = st.session_state.page
if page not in ("home", "owner", "visitor", "kitchen"):
    page = st.session_state.page = "home"
inject_css(page)
{"home": home, "owner": owner, "visitor": visitor, "kitchen": kitchen}[page]()
