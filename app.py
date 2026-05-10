import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from pathlib import Path
import os
import time

# Initialize session state
if 'theme' not in st.session_state:
    st.session_state.theme = 'dark'
if 'auto_refresh' not in st.session_state:
    st.session_state.auto_refresh = False

# ─────────────────────────────────────────────
#  Page config
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="KPI Pipeline Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
#  CSS — Futuristic dark theme with neon accents
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', system-ui, sans-serif !important;
    transition: all 0.3s ease !important;
}
.stApp { 
    background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 50%, #16213e 100%) !important; 
    color: #ffffff !important;
    min-height: 100vh;
}

/* Hide Streamlit elements */
#MainMenu, footer, header { visibility: hidden; }
.block-container { 
    padding: 2rem 3rem !important; 
    max-width: 100% !important; 
    background: rgba(255,255,255,0.02) !important;
    border-radius: 20px !important;
    backdrop-filter: blur(10px) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    box-shadow: 0 8px 32px rgba(0,0,0,0.3) !important;
    margin: 1rem !important;
}

/* ── Sidebar shell ── */
[data-testid="stSidebar"] > div:first-child {
    background: rgba(255,255,255,0.05) !important;
    border-right: 1px solid rgba(255,255,255,0.1) !important;
    backdrop-filter: blur(15px) !important;
}
[data-testid="stSidebar"] .block-container { 
    padding: 1rem 1.5rem !important; 
}

/* Force all text white/high contrast */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] div,
[data-testid="stSidebar"] small,
[data-testid="stSidebar"] .stMarkdown,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
    color: #ffffff !important;
}

/* Radio buttons with neon */
[data-testid="stSidebar"] [role="radiogroup"] label,
[data-testid="stSidebar"] [role="radiogroup"] label span,
[data-testid="stSidebar"] [role="radiogroup"] label div,
[data-testid="stSidebar"] [role="radiogroup"] p {
    color: #ffffff !important;
    font-size: 14px !important;
    transition: all 0.2s ease !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    color: #00d4ff !important;
    text-shadow: 0 0 10px #00d4ff !important;
}

/* Selectbox futuristic */
[data-testid="stSelectbox"] > div > div {
    background: rgba(255,255,255,0.1) !important;
    border: 1px solid rgba(255,255,255,0.2) !important;
    border-radius: 12px !important;
    color: #ffffff !important;
    backdrop-filter: blur(5px) !important;
    transition: all 0.3s ease !important;
}
[data-testid="stSelectbox"] > div > div:hover {
    border-color: #00d4ff !important;
    box-shadow: 0 0 15px rgba(0,212,255,0.3) !important;
}
[data-testid="stSelectbox"] span { color: #ffffff !important; }
[data-testid="stSidebar"] [data-testid="stSelectbox"] span,
[data-testid="stSidebar"] [data-testid="stSelectbox"] div { color: #ffffff !important; }

/* ── Metric cards ── */
[data-testid="stMetric"] {
    background: rgba(255,255,255,0.05) !important;
    border-radius: 16px !important;
    padding: 1.5rem 1.75rem !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    box-shadow: 0 4px 20px rgba(0,0,0,0.2) !important;
    backdrop-filter: blur(10px) !important;
    transition: all 0.3s ease !important;
}
[data-testid="stMetric"]:hover {
    transform: translateY(-5px) !important;
    box-shadow: 0 8px 30px rgba(0,212,255,0.2) !important;
    border-color: rgba(0,212,255,0.3) !important;
}
[data-testid="stMetricLabel"] > div {
    font-size: 12px !important;
    text-transform: uppercase !important;
    letter-spacing: 0.1em !important;
    color: #00d4ff !important;
    font-weight: 600 !important;
}
[data-testid="stMetricValue"] > div {
    font-size: 32px !important;
    font-weight: 700 !important;
    color: #ffffff !important;
    text-shadow: 0 0 10px rgba(255,255,255,0.5) !important;
}
[data-testid="stMetricDelta"] > div { 
    font-size: 14px !important; 
    color: #00ff88 !important;
}

/* ── Chart wrapper ── */
[data-testid="stPlotlyChart"] {
    background: rgba(255,255,255,0.03) !important;
    border-radius: 16px !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    padding: 1.5rem !important;
    box-shadow: 0 4px 20px rgba(0,0,0,0.2) !important;
    backdrop-filter: blur(10px) !important;
    transition: all 0.3s ease !important;
}
[data-testid="stPlotlyChart"]:hover {
    border-color: rgba(0,212,255,0.3) !important;
    box-shadow: 0 8px 30px rgba(0,212,255,0.2) !important;
}

/* ── Dataframe ── */
[data-testid="stDataFrame"] {
    border-radius: 12px !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    overflow: hidden !important;
    background: rgba(255,255,255,0.02) !important;
    backdrop-filter: blur(5px) !important;
}

/* ── Buttons ── */
.stButton > button {
    border-radius: 12px !important;
    font-size: 14px !important;
    font-weight: 500 !important;
    color: #ffffff !important;
    border: 1px solid rgba(255,255,255,0.2) !important;
    background: rgba(255,255,255,0.1) !important;
    backdrop-filter: blur(5px) !important;
    transition: all 0.3s ease !important;
}
.stButton > button:hover {
    background: rgba(0,212,255,0.2) !important;
    border-color: #00d4ff !important;
    box-shadow: 0 0 20px rgba(0,212,255,0.4) !important;
    transform: translateY(-2px) !important;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #00d4ff 0%, #0099cc 100%) !important;
    border-color: #00d4ff !important;
    color: #ffffff !important;
    font-weight: 600 !important;
    box-shadow: 0 4px 15px rgba(0,212,255,0.3) !important;
}
.stButton > button[kind="primary"]:hover { 
    background: linear-gradient(135deg, #00aaff 0%, #0077aa 100%) !important;
    box-shadow: 0 6px 20px rgba(0,212,255,0.5) !important;
    transform: translateY(-3px) !important;
}

/* ── Tabs ── */
[data-testid="stTabs"] [role="tablist"] {
    background: rgba(255,255,255,0.05) !important;
    border-radius: 12px !important;
    padding: 4px !important;
    border-bottom: none !important;
    backdrop-filter: blur(5px) !important;
}
[data-testid="stTabs"] [role="tab"] {
    color: #cccccc !important;
    border-radius: 8px !important;
    font-size: 14px !important;
    font-weight: 500 !important;
    transition: all 0.3s ease !important;
}
[data-testid="stTabs"] [role="tab"]:hover {
    color: #00d4ff !important;
    background: rgba(0,212,255,0.1) !important;
}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
    background: rgba(0,212,255,0.2) !important;
    color: #ffffff !important;
    box-shadow: 0 2px 10px rgba(0,212,255,0.3) !important;
}

/* ── Text input ── */
[data-testid="stTextInput"] input {
    background: rgba(255,255,255,0.1) !important;
    border: 1px solid rgba(255,255,255,0.2) !important;
    border-radius: 12px !important;
    color: #ffffff !important;
    font-size: 14px !important;
    backdrop-filter: blur(5px) !important;
    transition: all 0.3s ease !important;
}
[data-testid="stTextInput"] input:focus {
    border-color: #00d4ff !important;
    box-shadow: 0 0 15px rgba(0,212,255,0.3) !important;
}

/* ── Expander ── */
[data-testid="stExpander"] {
    background: rgba(255,255,255,0.03) !important;
    border-radius: 12px !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    backdrop-filter: blur(5px) !important;
    transition: all 0.3s ease !important;
}
[data-testid="stExpander"]:hover {
    border-color: rgba(0,212,255,0.2) !important;
}
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary span { 
    color: #ffffff !important; 
    font-weight: 600 !important; 
}

/* ── Divider ── */
hr { 
    border-color: rgba(0,212,255,0.3) !important; 
    margin: 1rem 0 !important; 
    box-shadow: 0 0 10px rgba(0,212,255,0.2) !important;
}

/* ── Alerts ── */
[data-testid="stAlert"] { 
    border-radius: 12px !important; 
    font-size: 14px !important; 
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    backdrop-filter: blur(5px) !important;
}

/* Section heading helper */
.section-heading {
    font-size: 12px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #00d4ff !important;
    margin-bottom: 8px;
    display: block;
    text-shadow: 0 0 10px rgba(0,212,255,0.5) !important;
}

/* Animations */
@keyframes glow {
    0%, 100% { box-shadow: 0 0 20px rgba(0,212,255,0.3); }
    50% { box-shadow: 0 0 30px rgba(0,212,255,0.6); }
}
@keyframes fadeIn {
    from { opacity: 0; transform: translateY(20px); }
    to { opacity: 1; transform: translateY(0); }
}
.stApp > div > div > div > div { animation: fadeIn 0.5s ease-out; }

/* Custom scrollbar */
::-webkit-scrollbar {
    width: 8px;
}
::-webkit-scrollbar-track {
    background: rgba(255,255,255,0.1);
    border-radius: 4px;
}
::-webkit-scrollbar-thumb {
    background: rgba(0,212,255,0.5);
    border-radius: 4px;
}
::-webkit-scrollbar-thumb:hover {
    background: rgba(0,212,255,0.8);
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  Plotly base layout
# ─────────────────────────────────────────────
PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(255,255,255,0.02)",
    plot_bgcolor="rgba(255,255,255,0.02)",
    font=dict(family="Inter, system-ui, sans-serif", color="#ffffff", size=12),
    margin=dict(l=10, r=10, t=20, b=10),
    xaxis=dict(showgrid=False, zeroline=False,
               tickfont=dict(size=11, color="#cccccc"), tickformat="%b %Y"),
    yaxis=dict(gridcolor="rgba(255,255,255,0.1)", zeroline=False,
               tickfont=dict(size=11, color="#cccccc")),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0,
                font=dict(size=12, color="#00d4ff")),
    hoverlabel=dict(bgcolor="rgba(0,212,255,0.8)", font_color="#ffffff", font_size=12, bordercolor="#00d4ff"),
)

COLORS = {
    "teal":   "#00d4ff",
    "blue":   "#00ff88",
    "amber":  "#ff6b6b",
    "coral":  "#ff4081",
    "purple": "#9c27b0",
    "gray":   "#666666",
}


def hex_to_rgba(hex_color: str, alpha: float = 0.10) -> str:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"


# ─────────────────────────────────────────────
#  Date parsing — tries many formats so real
#  CSV dates are never silently dropped
# ─────────────────────────────────────────────
DATE_FORMATS = [
    "%Y-%m-%d", "%d-%m-%Y", "%m-%d-%Y",
    "%Y/%m/%d", "%d/%m/%Y", "%m/%d/%Y",
    "%d %b %Y", "%b %d, %Y", "%B %d, %Y",
    "%Y-%m",    "%b %Y",     "%B %Y",
    "%d-%b-%Y", "%d/%b/%Y",
    "%d-%b-%y", "%d/%m/%y",  "%m/%d/%y",
]


def parse_dates_robustly(series: pd.Series) -> pd.Series:
    # Try pandas infer first
    try:
        parsed = pd.to_datetime(series, infer_datetime_format=True, errors="coerce")
        if parsed.notna().sum() >= len(series) * 0.7:
            return parsed
    except Exception:
        pass
    # Try explicit formats
    for fmt in DATE_FORMATS:
        try:
            parsed = pd.to_datetime(series, format=fmt, errors="coerce")
            if parsed.notna().sum() >= len(series) * 0.7:
                return parsed
        except Exception:
            continue
    return pd.to_datetime(series, dayfirst=True, errors="coerce")


def _clean(df: pd.DataFrame) -> pd.DataFrame:
    # Normalise column names
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    # Find date column
    date_candidates = [c for c in df.columns
                       if any(k in c for k in ["date", "period", "month", "week", "time"])]
    if date_candidates and "report_date" not in df.columns:
        df = df.rename(columns={date_candidates[0]: "report_date"})
    if "report_date" not in df.columns:
        df["report_date"] = pd.date_range(end=pd.Timestamp.today(), periods=len(df), freq="MS")

    df["report_date"] = parse_dates_robustly(df["report_date"])
    df = df.dropna(subset=["report_date"])
    df = df.sort_values("report_date").reset_index(drop=True)

    # Coerce numeric columns
    for col in ["revenue_usd", "churn_rate_pct", "nps_score", "active_users"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


# ─────────────────────────────────────────────
#  Fallback demo data
# ─────────────────────────────────────────────
FALLBACK_DATA = [
    {"report_date": "2024-05-01", "source": "Q1 PDF",      "revenue_usd": 182000, "churn_rate_pct": 3.2, "nps_score": 41},
    {"report_date": "2024-06-01", "source": "Q2 PDF",      "revenue_usd": 195000, "churn_rate_pct": 2.9, "nps_score": 44},
    {"report_date": "2024-07-01", "source": "Q2 PDF",      "revenue_usd": 201000, "churn_rate_pct": 3.1, "nps_score": 46},
    {"report_date": "2024-08-01", "source": "Q3 Report",   "revenue_usd": 189000, "churn_rate_pct": 3.5, "nps_score": 43},
    {"report_date": "2024-09-01", "source": "Q3 Report",   "revenue_usd": 210000, "churn_rate_pct": 2.8, "nps_score": 48},
    {"report_date": "2024-10-01", "source": "Q3 Report",   "revenue_usd": 224000, "churn_rate_pct": 2.6, "nps_score": 51},
    {"report_date": "2024-11-01", "source": "Q4 Draft",    "revenue_usd": 238000, "churn_rate_pct": 2.4, "nps_score": 54},
    {"report_date": "2024-12-01", "source": "Q4 Draft",    "revenue_usd": 251000, "churn_rate_pct": 2.2, "nps_score": 56},
    {"report_date": "2025-01-01", "source": "Q4 Final",    "revenue_usd": 245000, "churn_rate_pct": 2.5, "nps_score": 55},
    {"report_date": "2025-02-01", "source": "Q1-25 PDF",   "revenue_usd": 258000, "churn_rate_pct": 2.1, "nps_score": 58},
    {"report_date": "2025-03-01", "source": "Q1-25 PDF",   "revenue_usd": 270000, "churn_rate_pct": 2.0, "nps_score": 60},
    {"report_date": "2025-04-01", "source": "Q1-25 Final", "revenue_usd": 283000, "churn_rate_pct": 1.9, "nps_score": 63},
]


@st.cache_data(ttl=60)
def load_data() -> tuple:
    db_path  = Path("data/kpi_metrics.db")
    csv_path = Path("data/processed/kpi_dashboard.csv")

    if db_path.exists():
        try:
            from src.storage import query_latest_kpis
            records = query_latest_kpis()
            if records:
                return _clean(pd.DataFrame(records)), "SQLite DB"
        except Exception:
            pass

    if csv_path.exists():
        try:
            raw = pd.read_csv(csv_path)
            return _clean(raw), f"CSV ({len(raw)} rows)"
        except Exception as e:
            st.warning(f"Could not read CSV: {e}")

    return _clean(pd.DataFrame(FALLBACK_DATA)), "Demo data"


def filter_by_range(df: pd.DataFrame, months: int) -> pd.DataFrame:
    if months == 0 or df.empty:
        return df
    cutoff = df["report_date"].max() - pd.DateOffset(months=months)
    result = df[df["report_date"] >= cutoff].reset_index(drop=True)
    return result if not result.empty else df


# ─────────────────────────────────────────────
#  Sidebar
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="display:flex;align-items:center;gap:10px;padding:0.5rem 0 1.25rem 0;">
      <span style="font-size:24px;">�</span>
      <span style="font-size:15px;font-weight:700;color:#ffffff;letter-spacing:-0.01em;">KPI Pipeline</span>
    </div>
    """, unsafe_allow_html=True)

    # Theme toggle
    col_theme, col_refresh = st.columns(2)
    with col_theme:
        if st.button("🌙 Dark" if st.session_state.theme == 'light' else "☀️ Light", width='stretch'):
            st.session_state.theme = 'light' if st.session_state.theme == 'dark' else 'dark'
            st.rerun()
    with col_refresh:
        auto_refresh = st.checkbox("Auto-refresh", value=st.session_state.auto_refresh, label_visibility="collapsed")
        if auto_refresh != st.session_state.auto_refresh:
            st.session_state.auto_refresh = auto_refresh

    st.markdown('<span class="section-heading">Navigation</span>', unsafe_allow_html=True)
    page = st.radio(
        "nav",
        ["🏠  Overview", "💰  Revenue", "📉  Churn", "⭐  NPS"],
        label_visibility="collapsed",
    )

    st.divider()
    st.markdown('<span class="section-heading">Interactive Filters</span>', unsafe_allow_html=True)

    # Interactive date range slider
    df_full_check, _ = load_data()
    if not df_full_check.empty:
        min_date = df_full_check["report_date"].min()
        max_date = df_full_check["report_date"].max()
        
        if min_date == max_date:
            # If all data is for the same date, show a message instead of slider
            st.info(f"All data is from {min_date.strftime('%B %Y')}")
            date_range = (min_date.to_pydatetime(), max_date.to_pydatetime())
        else:
            date_range = st.slider(
                "Date Range",
                min_value=min_date.to_pydatetime(),
                max_value=max_date.to_pydatetime(),
                value=(min_date.to_pydatetime(), max_date.to_pydatetime()),
                format="MMM YYYY"
            )
        selected_range = 0  # Custom range
    else:
        date_range = None
        selected_range = 12  # Default

    st.divider()
    st.markdown('<span class="section-heading">Pipeline Control</span>', unsafe_allow_html=True)

    if st.button("🚀 Run Local Pipeline", type="primary", width='stretch'):
        with st.spinner("Running pipeline…"):
            result = os.system("python scripts/run_pipeline.py")
        if result == 0:
            st.success("✅ Pipeline finished!")
            st.cache_data.clear()
            st.rerun()
        else:
            st.warning("⚠️ Script not found — data unchanged.")

    st.markdown("""
    <div style="margin-top:1.5rem;display:flex;align-items:center;gap:7px;">
      <span style="width:7px;height:7px;border-radius:50%;background:#00d4ff;
                   display:inline-block;animation:pulse 2s ease-in-out infinite;flex-shrink:0;"></span>
      <span style="font-size:12px;color:#cccccc;">Live Dashboard</span>
    </div>
    <style>@keyframes pulse{0%,100%{opacity:1}50%{opacity:0.25}}</style>
    <div style="margin-top:1rem;">
      <a href="https://github.com/Nirrmitt/automated-kpi-pipeline" target="_blank"
         style="font-size:12px;color:#00d4ff;text-decoration:none;">[Link] View Source Code</a>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  Load + filter data
# ─────────────────────────────────────────────
df_full, data_source = load_data()

# Apply date range filter
if 'date_range' in locals() and df_full is not None and not df_full.empty:
    start_date, end_date = date_range
    df = df_full[(df_full["report_date"] >= pd.Timestamp(start_date)) & 
                 (df_full["report_date"] <= pd.Timestamp(end_date))].reset_index(drop=True)
else:
    df = df_full

# Show data source below live dot
st.sidebar.markdown(
    f'<div style="font-size:11px;color:#cccccc;margin-top:3px;padding-left:14px;">{data_source}</div>',
    unsafe_allow_html=True,
)

if df.empty:
    st.error("No data for selected range. Try adjusting the date range slider.")
    st.stop()

# Column flags
HAS_ACTIVE_USERS = "active_users"    in df.columns and df["active_users"].notna().any()
HAS_NPS          = "nps_score"       in df.columns and df["nps_score"].notna().any()
HAS_CHURN        = "churn_rate_pct"  in df.columns and df["churn_rate_pct"].notna().any()
HAS_SOURCE       = "source"          in df.columns

# Auto-refresh functionality
if st.session_state.auto_refresh:
    time.sleep(30)  # Refresh every 30 seconds
    st.cache_data.clear()
    st.rerun()


# ─────────────────────────────────────────────
#  Page header
# ─────────────────────────────────────────────
col_title, col_export = st.columns([5, 1])
with col_title:
    page_label = page.split("  ", 1)[-1]
    # Create date range label
    if 'date_range' in locals() and date_range is not None:
        start_date, end_date = date_range
        if start_date == end_date:
            date_range_label = start_date.strftime('%b %Y')
        else:
            date_range_label = f"{start_date.strftime('%b %Y')} - {end_date.strftime('%b %Y')}"
    else:
        date_range_label = "All time"
    
    st.markdown(f"""
    <h1 style="font-size:24px;font-weight:700;color:#ffffff;margin-bottom:6px;letter-spacing:-0.02em;text-shadow: 0 0 20px rgba(0,212,255,0.5);">
       Automated KPI Dashboard
    </h1>
    <p style="font-size:14px;color:#cccccc;margin:0;">
      End-to-end: Raw Reports -> Structured Extraction -> Live Analytics
      &nbsp;|&nbsp; <b style="color:#00d4ff;">{page_label}</b>
      &nbsp;|&nbsp; {date_range_label}
      &nbsp;|&nbsp; <span style="color:#00ff88;font-weight:500;">{data_source}</span>
    </p>
    """, unsafe_allow_html=True)
with col_export:
    st.download_button(
        label="[Download] Export CSV",
        data=df.to_csv(index=False).encode(),
        file_name="kpi_dashboard.csv",
        mime="text/csv",
        width='stretch',
    )

st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  Delta helper
# ─────────────────────────────────────────────
def compute_delta(series: pd.Series, higher_is_good: bool = True):
    clean = series.dropna()
    if len(clean) < 2:
        return None, "off"
    delta = float(clean.iloc[-1]) - float(clean.iloc[-2])
    pct   = (delta / abs(float(clean.iloc[-2]))) * 100 if float(clean.iloc[-2]) != 0 else 0
    good  = (delta > 0) == higher_is_good
    arrow = "↑" if delta > 0 else "↓"
    sign  = "+" if pct > 0 else ""
    return f"{arrow} {sign}{pct:.1f}% vs prev", ("normal" if good else "inverse")


# ─────────────────────────────────────────────
#  Metric cards
# ─────────────────────────────────────────────
st.markdown("#### 🚀 Key Metrics")
metric_cols = st.columns(4 if HAS_ACTIVE_USERS else 3)

with metric_cols[0]:
    rev_d, rev_c = compute_delta(df["revenue_usd"], True)
    st.metric("💰 Latest Revenue", f"${df['revenue_usd'].iloc[-1]:,.0f}",
              delta=rev_d, delta_color=rev_c)
    # Revenue progress bar
    max_rev = df["revenue_usd"].max()
    current_rev = df["revenue_usd"].iloc[-1]
    st.progress(min(current_rev / max_rev, 1.0), text=f"Progress to peak: {current_rev/max_rev:.1%}")

with metric_cols[1]:
    if HAS_CHURN:
        ch_d, ch_c = compute_delta(df["churn_rate_pct"], False)
        st.metric("📉 Avg Churn Rate", f"{df['churn_rate_pct'].mean():.1f}%",
                  delta=ch_d, delta_color=ch_c)
        # Churn progress bar (inverse - lower is better)
        avg_churn = df["churn_rate_pct"].mean()
        st.progress(max(0, 1 - avg_churn/10), text=f"Retention health: {(1 - avg_churn/10):.1%}")
    else:
        st.metric("📉 Churn Rate", "N/A")

with metric_cols[2]:
    if HAS_NPS:
        nps_d, nps_c = compute_delta(df["nps_score"], True)
        st.metric("⭐ Avg NPS Score", f"{df['nps_score'].mean():.1f}",
                  delta=nps_d, delta_color=nps_c)
        # NPS progress bar
        avg_nps = df["nps_score"].mean()
        nps_progress = (avg_nps + 100) / 200  # NPS ranges from -100 to 100
        st.progress(nps_progress, text=f"Satisfaction level: {avg_nps:.1f}")
    else:
        st.metric("⭐ NPS Score", "N/A")

if HAS_ACTIVE_USERS and len(metric_cols) > 3:
    with metric_cols[3]:
        ud = (f"↑ {df['active_users'].iloc[-1] - df['active_users'].iloc[0]:,.0f} new"
              if len(df) > 1 else None)
        st.metric("👥 Active Users", f"{df['active_users'].iloc[-1]:,.0f}",
                  delta=ud, delta_color="normal")
        # User growth progress bar
        if len(df) > 1:
            growth = (df['active_users'].iloc[-1] - df['active_users'].iloc[0]) / df['active_users'].iloc[0]
            st.progress(min(growth + 0.5, 1.0), text=f"Growth rate: {growth:.1%}")

st.markdown("<div style='height:0.75rem'></div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  Line chart helper
# ─────────────────────────────────────────────
def make_line_fig(x, y, name, color, y_prefix="", y_suffix=""):
    valid  = y.notna()
    x_plot = x[valid]
    y_plot = y[valid]
    fig    = go.Figure()
    fig.add_trace(go.Scatter(
        x=x_plot, y=y_plot, name=name,
        mode="lines+markers",
        line=dict(color=color, width=2.5),
        marker=dict(size=6, color=color, line=dict(width=1.5, color="#ffffff")),
        fill="tozeroy",
        fillcolor=hex_to_rgba(color, 0.10),
        hovertemplate=f"<b>%{{x|%b %Y}}</b><br>{name}: {y_prefix}%{{y:,.2f}}{y_suffix}<extra></extra>",
    ))
    y_axis = dict(gridcolor="#000000", zeroline=False, tickfont=dict(size=11, color="#888780"))
    if y_prefix == "$":
        y_axis.update(tickprefix="$", tickformat=",.0f")
    elif y_suffix == "%":
        y_axis.update(ticksuffix="%")
    fig.update_layout(**{
        **PLOTLY_LAYOUT, "height": 280, "yaxis": y_axis,
        "xaxis": dict(showgrid=False, zeroline=False,
                      tickfont=dict(size=11, color="#888780"), tickformat="%b %Y"),
    })
    return fig


# ─────────────────────────────────────────────
#  Trend tabs
# ─────────────────────────────────────────────
st.markdown("#### Trend Analysis")

tab_names = ["📈 Revenue"]
if HAS_NPS:              tab_names.append("⭐ NPS Score")
if HAS_CHURN:            tab_names.append("📉 Churn Rate")
if HAS_NPS or HAS_CHURN: tab_names.append("🔀 Combined")

tabs  = st.tabs(tab_names)
x_val = df["report_date"]
tidx  = 0

with tabs[tidx]:
    st.plotly_chart(make_line_fig(x_val, df["revenue_usd"], "Revenue (USD)",
                                  COLORS["teal"], y_prefix="$"),
                    width='stretch', config={"displayModeBar": False})
tidx += 1

if HAS_NPS:
    with tabs[tidx]:
        st.plotly_chart(make_line_fig(x_val, df["nps_score"], "NPS Score",
                                      COLORS["blue"]),
                        width='stretch', config={"displayModeBar": False})
    tidx += 1

if HAS_CHURN:
    with tabs[tidx]:
        st.plotly_chart(make_line_fig(x_val, df["churn_rate_pct"], "Churn Rate",
                                      COLORS["amber"], y_suffix="%"),
                        width='stretch', config={"displayModeBar": False})
    tidx += 1

if HAS_NPS or HAS_CHURN:
    with tabs[tidx]:
        combo = go.Figure()
        combo.add_trace(go.Scatter(
            x=x_val, y=df["revenue_usd"], name="Revenue", yaxis="y1",
            mode="lines+markers",
            line=dict(color=COLORS["teal"], width=2.5),
            marker=dict(size=5, color=COLORS["teal"]),
            hovertemplate="Revenue: $%{y:,.0f}<extra></extra>",
        ))
        if HAS_NPS:
            combo.add_trace(go.Scatter(
                x=x_val, y=df["nps_score"], name="NPS Score", yaxis="y2",
                mode="lines+markers",
                line=dict(color=COLORS["blue"], width=2, dash="dot"),
                marker=dict(size=5, color=COLORS["blue"]),
                hovertemplate="NPS: %{y:.1f}<extra></extra>",
            ))
        if HAS_CHURN:
            combo.add_trace(go.Bar(
                x=x_val, y=df["churn_rate_pct"], name="Churn %", yaxis="y2",
                marker_color=COLORS["amber"], opacity=0.30,
                hovertemplate="Churn: %{y:.1f}%<extra></extra>",
            ))
        combo.update_layout(**{
            **PLOTLY_LAYOUT, "height": 300, "barmode": "overlay",
            "xaxis": dict(showgrid=False, zeroline=False,
                          tickfont=dict(size=11, color="#888780"), tickformat="%b %Y"),
            "yaxis":  dict(title="Revenue (USD)", tickprefix="$", tickformat=",.0f",
                           gridcolor="#f0efe9", zeroline=False, tickfont=dict(size=11, color="#888780")),
            "yaxis2": dict(title="NPS / Churn %", overlaying="y", side="right",
                           zeroline=False, tickfont=dict(size=11, color="#888780")),
        })
        st.plotly_chart(combo, width='stretch', config={"displayModeBar": False})

st.markdown("<div style='height:0.75rem'></div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  Donut + Bar row
# ─────────────────────────────────────────────
col_donut, col_bar = st.columns([1, 2])

with col_donut:
    st.markdown("#### Retention Split")
    if HAS_CHURN:
        avg_churn = float(df["churn_rate_pct"].mean())
        avg_ret   = 100.0 - avg_churn
        donut = go.Figure(go.Pie(
            labels=["Retained", "Churned"],
            values=[round(avg_ret, 2), round(avg_churn, 2)],
            hole=0.68,
            marker=dict(colors=[COLORS["teal"], COLORS["amber"]], line=dict(width=0)),
            textinfo="none",
            hovertemplate="%{label}: %{value:.1f}%<extra></extra>",
        ))
        donut.add_annotation(
            text=f"<b>{avg_ret:.1f}%</b><br>retained",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=15, color="#1a1a18"), align="center",
        )
        donut.update_layout(**{
            **PLOTLY_LAYOUT, "height": 260,
            "showlegend": True,
            "legend": dict(font=dict(size=12, color="#1a1a18")),
        })
        st.plotly_chart(donut, width='stretch', config={"displayModeBar": False})
    else:
        st.info("Churn data not available.")

with col_bar:
    bar_fig = go.Figure()
    if HAS_ACTIVE_USERS:
        st.markdown("#### Active Users & Revenue by Period")
        bar_fig.add_trace(go.Bar(
            x=x_val, y=df["active_users"],
            name="Active Users", marker_color=COLORS["blue"], opacity=0.80,
            hovertemplate="%{x|%b %Y}<br>Users: %{y:,}<extra></extra>",
        ))
        bar_fig.add_trace(go.Scatter(
            x=x_val, y=df["revenue_usd"], name="Revenue", yaxis="y2",
            mode="lines+markers",
            line=dict(color=COLORS["teal"], width=2.5),
            marker=dict(size=5, color=COLORS["teal"]),
            hovertemplate="Revenue: $%{y:,.0f}<extra></extra>",
        ))
        bar_fig.update_layout(**{
            **PLOTLY_LAYOUT, "height": 260, "barmode": "group",
            "xaxis": dict(showgrid=False, zeroline=False,
                          tickfont=dict(size=11, color="#888780"), tickformat="%b %Y"),
            "yaxis":  dict(title="Active Users", tickformat=",",
                           gridcolor="#f0efe9", zeroline=False, tickfont=dict(size=11, color="#888780")),
            "yaxis2": dict(title="Revenue (USD)", overlaying="y", side="right",
                           tickprefix="$", tickformat=",.0f", zeroline=False,
                           tickfont=dict(size=11, color="#888780")),
        })
    else:
        st.markdown("#### Revenue by Period")
        bar_fig.add_trace(go.Bar(
            x=x_val, y=df["revenue_usd"],
            name="Revenue (USD)", marker_color=COLORS["teal"], opacity=0.85,
            hovertemplate="%{x|%b %Y}<br>Revenue: $%{y:,.0f}<extra></extra>",
        ))
        bar_fig.update_layout(**{
            **PLOTLY_LAYOUT, "height": 260,
            "xaxis": dict(showgrid=False, zeroline=False,
                          tickfont=dict(size=11, color="#888780"), tickformat="%b %Y"),
            "yaxis": dict(title="Revenue (USD)", tickprefix="$", tickformat=",.0f",
                          gridcolor="#f0efe9", zeroline=False, tickfont=dict(size=11, color="#888780")),
        })
    st.plotly_chart(bar_fig, width='stretch', config={"displayModeBar": False})

st.markdown("<div style='height:0.75rem'></div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  KPI Records Table
# ─────────────────────────────────────────────
st.markdown("#### Extracted KPI Records")

SORT_OPTIONS = {
    "report_date":    "Date",
    "revenue_usd":    "Revenue",
    "churn_rate_pct": "Churn Rate",
    "nps_score":      "NPS Score",
    "active_users":   "Active Users",
}
available_sort = {k: v for k, v in SORT_OPTIONS.items() if k in df.columns}

sc1, sc2, _ = st.columns([2, 2, 4])
with sc1:
    search_query = st.text_input("Search", placeholder="🔍 Filter records…",
                                 label_visibility="collapsed")
with sc2:
    sort_key = st.selectbox(
        "Sort by", list(available_sort.keys()),
        format_func=lambda x: available_sort[x],
        label_visibility="collapsed",
    )

display_df = df.copy()
display_df["report_date"] = display_df["report_date"].dt.strftime("%b %Y")

if search_query:
    mask = display_df.apply(
        lambda row: row.astype(str).str.lower().str.contains(search_query.lower()).any(), axis=1
    )
    display_df = display_df[mask]

ascending = sort_key == "report_date"
display_df = display_df.sort_values(sort_key, ascending=ascending).reset_index(drop=True)

rename_map = {
    "report_date":    "Date",
    "source":         "Source",
    "revenue_usd":    "Revenue (USD)",
    "churn_rate_pct": "Churn Rate (%)",
    "nps_score":      "NPS Score",
    "active_users":   "Active Users",
}
display_df = display_df.rename(columns={k: v for k, v in rename_map.items() if k in display_df.columns})

col_cfg: dict = {}
if "Revenue (USD)"  in display_df.columns:
    col_cfg["Revenue (USD)"]  = st.column_config.NumberColumn("Revenue (USD)", format="$%,.0f")
if "Churn Rate (%)" in display_df.columns:
    col_cfg["Churn Rate (%)"] = st.column_config.ProgressColumn(
        "Churn Rate (%)", min_value=0, max_value=10, format="%.1f%%")
if "NPS Score"      in display_df.columns:
    col_cfg["NPS Score"]      = st.column_config.NumberColumn("NPS Score")
if "Active Users"   in display_df.columns:
    col_cfg["Active Users"]   = st.column_config.NumberColumn("Active Users", format="%,d")

st.dataframe(
    display_df, width='stretch', hide_index=True, column_config=col_cfg,
    height=min(420, max(80, (len(display_df) + 1) * 35 + 38)),
)
if display_df.empty:
    st.info("No records match your search query.")


# ─────────────────────────────────────────────
#  Period Summary
# ─────────────────────────────────────────────
st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
with st.expander("[Summary] Period Summary Statistics"):
    s1, s2, s3 = st.columns(3)
    with s1:
        st.markdown("**Revenue**")
        st.markdown(f"- Total: `${df['revenue_usd'].sum():,.0f}`")
        st.markdown(f"- Average: `${df['revenue_usd'].mean():,.0f}`")
        pidx = df['revenue_usd'].idxmax()
        st.markdown(f"- Peak: `${df['revenue_usd'].max():,.0f}` "
                    f"({df.loc[pidx, 'report_date'].strftime('%b %Y')})")
        if len(df) > 1 and df['revenue_usd'].iloc[0] != 0:
            g = ((df['revenue_usd'].iloc[-1] / df['revenue_usd'].iloc[0]) - 1) * 100
            st.markdown(f"- Growth: `{g:+.1f}%`")
    with s2:
        st.markdown("**Churn**")
        if HAS_CHURN:
            st.markdown(f"- Average: `{df['churn_rate_pct'].mean():.2f}%`")
            bi = df['churn_rate_pct'].idxmin()
            wi = df['churn_rate_pct'].idxmax()
            st.markdown(f"- Best: `{df['churn_rate_pct'].min():.2f}%` "
                        f"({df.loc[bi, 'report_date'].strftime('%b %Y')})")
            st.markdown(f"- Worst: `{df['churn_rate_pct'].max():.2f}%` "
                        f"({df.loc[wi, 'report_date'].strftime('%b %Y')})")
            if len(df) > 1:
                imp = df['churn_rate_pct'].iloc[0] - df['churn_rate_pct'].iloc[-1]
                st.markdown(f"- Improvement: `{imp:+.2f}pp`")
        else:
            st.markdown("_Not available_")
    with s3:
        st.markdown("**NPS**")
        if HAS_NPS:
            avg_nps = df['nps_score'].mean()
            ni = df['nps_score'].idxmax()
            st.markdown(f"- Average: `{avg_nps:.1f}`")
            st.markdown(f"- Peak: `{df['nps_score'].max():.0f}` "
                        f"({df.loc[ni, 'report_date'].strftime('%b %Y')})")
            if len(df) > 1:
                gain = df['nps_score'].iloc[-1] - df['nps_score'].iloc[0]
                st.markdown(f"- Gain: `{gain:+.0f} pts`")
            cat = ("🟢 Excellent" if avg_nps >= 50
                   else "🟡 Good" if avg_nps >= 30 else "🔴 Needs work")
            st.markdown(f"- Status: **{cat}**")
        else:
            st.markdown("_Not available_")


# ─────────────────────────────────────────────
#  Debug panel — open this first if charts look wrong
# ─────────────────────────────────────────────
with st.expander("[Debug] Data Debug Info"):
    st.markdown(
        f"**Source:** {data_source} &nbsp;|&nbsp; "
        f"**Total rows:** {len(df_full)} &nbsp;|&nbsp; "
        f"**Filtered rows:** {len(df)}"
    )
    st.markdown(f"**Columns found:** `{'`, `'.join(df.columns.tolist())}`")
    if not df.empty:
        st.markdown(
            f"**Date range in data:** "
            f"{df['report_date'].min().strftime('%d %b %Y')} to "
            f"{df['report_date'].max().strftime('%d %b %Y')}"
        )
    st.dataframe(df.head(5), width='stretch', hide_index=True)


# ─────────────────────────────────────────────
#  Footer
# ─────────────────────────────────────────────
footer_html = '''
<div style="margin-top:3rem;padding-top:1.5rem;border-top:1px solid rgba(0,212,255,0.3);display:flex;align-items:center;justify-content:space-between;font-size:13px;color:#cccccc;background: rgba(255,255,255,0.02);padding: 1rem 2rem;border-radius: 12px;backdrop-filter: blur(5px);">
  <div style="display:flex;align-items:center;gap:10px;">
    <span style="color:#00d4ff;font-weight:600;">[Rocket]</span>
    <span>Automated KPI Pipeline | Built with Streamlit & Plotly</span>
  </div>
  <div style="display:flex;align-items:center;gap:15px;">
    <span style="color:#00ff88;font-size:11px;">v2.0 Futuristic Edition</span>
    <a href="https://github.com/Nirrmitt/automated-kpi-pipeline" target="_blank" style="color:#00d4ff;text-decoration:none;font-weight:500;padding: 4px 8px;border-radius: 6px;border: 1px solid rgba(0,212,255,0.3);transition: all 0.3s ease;">[Link] GitHub</a>
  </div>
</div>
'''
st.markdown(footer_html, unsafe_allow_html=True)