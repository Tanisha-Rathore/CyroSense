
import streamlit as st
import textwrap
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px

# ============================================================
# CYROSENSE
# ============================================================



# ============================================================
# CYROSENSE GLOBAL HTML RENDER FIX
# ============================================================

_original_st_markdown = st.markdown


def cyrosense_markdown_cleaner(body, *args, **kwargs):
    if isinstance(body, str) and kwargs.get("unsafe_allow_html", False):
        body = textwrap.dedent(body).strip()
        return st.html(body)
    return _original_st_markdown(body, *args, **kwargs)


st.markdown = cyrosense_markdown_cleaner


st.set_page_config(
    page_title="CyroSense",
    page_icon="🌡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ------------------------------------------------------------
# LOAD DATA
# ------------------------------------------------------------

DATA_PATH = "cyrosense_dashboard_master.csv"

df = pd.read_csv(DATA_PATH)

# Dashboard working copy
dashboard_df = df.copy()

# Raw time-series dataset used by analytics pages
raw_df = pd.read_parquet("cyrosense_processed.parquet")

# ============================================================
# CYROSENSE GLOBAL THERMAL LIMITS
# ============================================================
# Provisional/demo safe operating range used by the dashboard.
SAFE_MIN = 2.0
SAFE_MAX = 8.0


# ------------------------------------------------------------
# LOGO
# ------------------------------------------------------------

logo_base64 = "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAACXBIWXMAAAsTAAALEwEAmpwYAAAF5UlEQVR4nO2ae0xTVwDGL3ObZpm6R7Jk6pwCxQIi0PKw0AqMUkSn0SHRzQUzN40PJnFCFpTYRCcThYmPqDCNbuJjzYYu4KtIwQdqXIwuc0bdsiygSGZMjJqN/37LuZakNvei0qq3pL/kS3rP953vlNP23ktTSQoSJEiQIEGeOlF2Xh66kPKhC+kYVgBKGlrAjWEFrBZZqa/x7gJWj1gIj6mvpb5G6DxuhM2HsPmkqGYWYBYZkZX6GhHzQMhfuYAjci4oSS0n9TVi5oCS1HJSXyPuMxDyVy7gMM4GIX/lnjrrmsEXefclfwKeUltXzff383kkxw6CL/LuS5kFnlJbV8339/N55ljyQchfuYAj42MQ8lfumbOlCZ5E3vOtM8FTauuo+b6u7zNNDfAk8p6f/RF4Sm0dNd/X9Z87E2aAkL9yAcfk6SDkr9xzp6YJepJ3fmoeKEkt5+t6T52T9dCTvPPTpoGS1HK+rqc5ZnwAQv7KBRwzp4KQv3KaY5MLPOXt508Bod6MPU7/c6e5ATzl7c+eDEK9GXucfs0zZxII9WasTzBvIgj1ZqxPUDABhHozFvAU5jC9cDwIPTTew1hhDvl2Oy9IgcwiK8MX22j+IhuEFtv409PvHvccW5zNXx75c8VWdFIgUpSNqchGZ7ENirO4uSSLT+1pvOiZkT3bwxsgMkU28ouz+Ft4RTbuFNkYLwUSS60klGRyv8QKJZkcXZLFW0o52bcqf96/tDK4xMo+d0fXUivZUiCwzMY7pZl0lmZC6Xvs837VPZEzmT2d8AhZlkmVO3e3NBA+DvYMGuwZYE/HlZdHv0dkEeq5kZDl6fwgcssz+EXTJ8YVaUxZmQ4r07n1lYW3H5V3Zx95ybOn8eqKdNpEdkUG+ZJWWWXhdNk4WDWOQrXM+vH0LxvHojILZ0RWlnhsocAepf67gDILM93dV5EIkbRGuQVDuQXKzXSKP1Ixk8KQcgsX5ZyCVlu4oPbOceTRb7WF6yK3xkyqpDUqzCytNENlKpuVfHsaAyrMXHRn2iot5JanMFCoMpWplalcFV6FmQtqG1iRyhp5vlmDP6BYZ8JZlQLfmJio5FeZKBR+lYm2yrG84e2LsXUptMuZVAqUOkS3u6NZ0hobTPyx0QRVycqXqg1jOSf8jSnkiuO1LiaubeF6RQvta1vIEWMbTeSJzAYTZ5U6qlIZLneYaJe0xuZk7m9Jhh1pDOjJ35bCQHG820n7bicI1TppE2PrkxgkMluSuKfUUW3kFbf/r6Q1qhO5W5ME1UYGK/k1idwTfvcGNNXT7moAoaaGBxsg5sodidxVXMPt1yTRJWmN7UbatyfIGzBcyd+WwFnhb09kqjj+vY6cy/tpv1xH26WfHtzrb0sgV84YOa24RhJRsp9Ah6Q1dhho2WmE7wy8r+gb+Vz4Ow1c+VbhJCjGdhq55u5YoNQhuoUv1pK0Rm08q2oNsMtAuZJ/KJz+uwxcEJlaA+27jeTtSmKQ0Pfx5O4ycE324jnvULkhqjWw1Z3R3mVwXzzj9sbBnjiuVxt5SSnjiGXo3jguiJyS9sRxfk88QxTn5tFvbxydIrd7DGZJizhi+c0RC45YZqpmonjZEUuBYwynHbHckyUex7FA7ZV3d891d2vzVlhQF8Osuhioi6FjfyyvSX5CdNWN5h939yxJqyARciCalp9Hw4HR/GiXfP/XVbz1D0SzX+6M5ow4lrRMfSS6+mhuN0RDfTSbfN2E+mi2yl1R3DmoJ0IKBA5HYjkcyX9HIuGIngOHwhn0pB2Net4Uc+WOSLqO6rFJgYRTT5pTz61GPTSOoqNRT35zD1+PeV4uG/XMcuq57p57uzEiwL4U7eZ4BCNdEZxwRYBQk44OVwRrj4UzqTmcYSdjeF2oeRQjXOHkCq9Jx83uvEtHa2Oo8p1lwIBESLOOD1t0XDqug8dRSzi/toSThx9OoprihI7k1lDKWsNwngqjszWUrtZQ7rWGceVUGE2toZS2jiRRs9f5IEGCBAki9S3+B53GL84/OlhqAAAAAElFTkSuQmCC"

# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown("""
<style>

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

header {
    visibility: hidden;
}

/* Main background */

.stApp {
    background: #f6f7fb;
}

/* Sidebar */

section[data-testid="stSidebar"] {
    background: #ffffff;
    border-right: 1px solid #e9eaf0;
}

section[data-testid="stSidebar"] > div {
    padding-top: 1.5rem;
}

/* Main container */

.block-container {
    padding-top: 2rem;
    padding-left: 2.5rem;
    padding-right: 2.5rem;
    max-width: 1500px;
}

/* Remove dataframe border */

div[data-testid="stDataFrame"] {
    border-radius: 14px;
}

/* Buttons */

.stButton > button {
    border-radius: 10px;
}

/* Metric cards */

.metric-card {
    background: #ffffff;
    border: 1px solid #e8e9ef;
    border-radius: 16px;
    padding: 20px 22px;
    min-height: 125px;
    box-shadow: 0 2px 8px rgba(20, 20, 40, 0.03);
}

.metric-label {
    color: #85899a;
    font-size: 13px;
    font-weight: 500;
    margin-bottom: 10px;
}

.metric-value {
    color: #171725;
    font-size: 30px;
    font-weight: 750;
}

.metric-sub {
    color: #85899a;
    font-size: 12px;
    margin-top: 7px;
}

/* Section cards */

.section-card {
    background: #ffffff;
    border: 1px solid #e8e9ef;
    border-radius: 16px;
    padding: 22px;
    box-shadow: 0 2px 8px rgba(20, 20, 40, 0.03);
}

/* Shipment rows */

.shipment-row {
    background: #fafaff;
    border: 1px solid #ececf3;
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 9px;
}

/* Small text */

.muted {
    color: #85899a;
    font-size: 12px;
}



/* ============================================================
   CYROSENSE PREMIUM UI - STEP 48C
   ============================================================ */

html, body, [class*="css"] {
    font-family: Inter, "Segoe UI", Arial, sans-serif;
}

.stApp {
    background:
        radial-gradient(
            circle at top right,
            rgba(88, 101, 242, 0.07),
            transparent 28%
        ),
        #f6f7fb;
}

.block-container {
    padding-top: 2.2rem;
    padding-bottom: 3rem;
}

.metric-card {
    background: rgba(255, 255, 255, 0.96);
    border: 1px solid rgba(231, 233, 240, 0.9);
    border-radius: 20px;
    padding: 22px 24px;
    min-height: 132px;
    box-shadow:
        0 4px 14px rgba(20, 20, 40, 0.04),
        0 1px 2px rgba(20, 20, 40, 0.03);
    transition:
        transform 0.2s ease,
        box-shadow 0.2s ease;
}

.metric-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 10px 24px rgba(20, 20, 40, 0.08);
}

.metric-label {
    color: #8a8fa3;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.02em;
    text-transform: uppercase;
}

.metric-value {
    color: #171725;
    font-size: 32px;
    font-weight: 800;
    letter-spacing: -0.03em;
}

.metric-sub {
    color: #8a8fa3;
    font-size: 12px;
    font-weight: 500;
}

/* Native Streamlit metric styling */
div[data-testid="stMetric"] [data-testid="stMetricLabel"] {
    color: #6f7383 !important;
}

div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #171725 !important;
    font-weight: 750 !important;
}

div[data-testid="stMetric"] [data-testid="stMetricDelta"] {
    color: #6f7383 !important;
}

.section-card {
    background: rgba(255, 255, 255, 0.98);
    border: 1px solid #eceef4;
    border-radius: 20px;
    padding: 24px;
    box-shadow: 0 4px 16px rgba(20, 20, 40, 0.035);
}

.shipment-row {
    background: #ffffff;
    border: 1px solid #eceef4;
    border-radius: 16px;
    padding: 16px 18px;
    margin-bottom: 10px;
    transition:
        transform 0.18s ease,
        box-shadow 0.18s ease;
}

.shipment-row:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 18px rgba(20, 20, 40, 0.06);
}

.stButton > button {
    border: none;
    border-radius: 12px;
    padding: 0.55rem 1rem;
    font-weight: 600;
    transition:
        transform 0.18s ease,
        box-shadow 0.18s ease;
}

.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 14px rgba(20, 20, 40, 0.10);
}

h1, h2, h3 {
    color: #171725;
    letter-spacing: -0.025em;
}

h1 {
    font-weight: 800;
}

h2, h3 {
    font-weight: 700;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #eceef4;
    border-radius: 16px;
    overflow: hidden;
    box-shadow: 0 4px 14px rgba(20, 20, 40, 0.035);
}

div[data-baseweb="select"] > div {
    border-radius: 12px !important;
}

.streamlit-expanderHeader {
    border-radius: 12px;
    font-weight: 600;
}

hr {
    border: none;
    border-top: 1px solid #e9ebf1;
    margin: 1.5rem 0;
}

.muted {
    color: #8a8fa3;
}

::-webkit-scrollbar {
    width: 8px;
}

::-webkit-scrollbar-thumb {
    background: #d8dbe6;
    border-radius: 10px;
}




/* ============================================================
   CYROSENSE PREMIUM SIDEBAR - STEP 48D
   ============================================================ */

/* Sidebar */

section[data-testid="stSidebar"] {
    background: #ffffff;
    border-right: 1px solid #e9ebf2;
}

section[data-testid="stSidebar"] > div {
    padding-top: 1.2rem;
    padding-left: 0.7rem;
    padding-right: 0.7rem;
}

/* Sidebar text */

section[data-testid="stSidebar"] p {
    color: #5f6475;
}

/* Radio navigation container */

section[data-testid="stSidebar"] .stRadio {
    margin-top: 0.5rem;
}

/* Navigation items */

section[data-testid="stSidebar"] label {
    border-radius: 12px;
    padding: 9px 10px;
    margin-bottom: 4px;
    transition: background 0.18s ease;
}

section[data-testid="stSidebar"] label:hover {
    background: #f4f5fb;
}

/* Sidebar buttons */

section[data-testid="stSidebar"] button {
    border-radius: 12px;
}

/* Sidebar dividers */

section[data-testid="stSidebar"] hr {
    margin-top: 1rem;
    margin-bottom: 1rem;
}

/* Logo area */

.sidebar-logo {
    padding: 8px 4px 18px 4px;
}

/* Sidebar section title */

.sidebar-section-title {
    color: #a0a4b4;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-top: 18px;
    margin-bottom: 8px;
}

/* Sidebar bottom information */

.sidebar-bottom {
    background: #f7f8fc;
    border: 1px solid #eceef5;
    border-radius: 16px;
    padding: 14px;
    margin-top: 20px;
}




/* ============================================================
   CYROSENSE PREMIUM STATUS BADGES - STEP 48E
   ============================================================ */

.status-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 11px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.02em;
    white-space: nowrap;
}

/* Critical */

.badge-critical {
    background: #fff0f1;
    color: #d92d3a;
    border: 1px solid #ffd6da;
}

/* High risk */

.badge-high {
    background: #fff5eb;
    color: #d97706;
    border: 1px solid #fde2c1;
}

/* Moderate risk */

.badge-moderate {
    background: #fff9e8;
    color: #b7791f;
    border: 1px solid #f7e7ae;
}

/* Watch */

.badge-watch {
    background: #eef4ff;
    color: #356ae6;
    border: 1px solid #d8e5ff;
}

/* Safe / Low */

.badge-safe {
    background: #edf9f2;
    color: #208a55;
    border: 1px solid #ccefd9;
}

/* Information */

.badge-info {
    background: #f1f3f8;
    color: #667085;
    border: 1px solid #e2e5ec;
}

/* Status dot */

.status-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    display: inline-block;
    background: currentColor;
}


</style>
""", unsafe_allow_html=True)

# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        f"""
<div style="
    display:flex;
    align-items:center;
    gap:12px;
    padding:5px 5px 25px 5px;
">

    <img
        src="data:image/png;base64,{logo_base64}"
        width="44"
        style="object-fit:contain;"
    >

    <div>

        <div style="
            font-size:20px;
            font-weight:750;
            color:#171725;
            letter-spacing:-0.4px;
        ">
            CyroSense
        </div>

        <div style="
            font-size:10px;
            color:#85899a;
            margin-top:2px;
        ">
            COLD-CHAIN INTELLIGENCE
        </div>

    </div>

</div>
""",
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="muted" style="margin:0 0 8px 5px;">WORKSPACE</div>',
        unsafe_allow_html=True
    )

    page = st.radio(
        "",
        [
            "Overview",
            "Live Shipments",
            "Thermal Analytics",
            "Predictive Risk",
            "Spatial Analysis",
            "Interventions",
            "Reports"
        ],
        label_visibility="collapsed"
    )

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown(
        """
<div style="
    background:#f7f5ff;
    border:1px solid #e9e3ff;
    border-radius:12px;
    padding:13px;
">
    <div style="
        font-size:11px;
        color:#85899a;
    ">
        DECISION ENGINE
    </div>

    <div style="
        font-size:13px;
        font-weight:650;
        color:#292638;
        margin-top:4px;
    ">
        ● System operational
    </div>
</div>
""",
        unsafe_allow_html=True
    )

# ============================================================
# PAGE HEADER
# ============================================================

st.markdown(
    f"""
<div style="
    display:flex;
    justify-content:space-between;
    align-items:flex-start;
    margin-bottom:28px;
">

    <div>

        <div style="
            font-size:30px;
            font-weight:780;
            color:#171725;
            letter-spacing:-1px;
        ">
            Good day, Operator
        </div>

        <div style="
            font-size:14px;
            color:#85899a;
            margin-top:5px;
        ">
            Here's your cold-chain intelligence overview.
        </div>

    </div>

    <div style="
        background:#ffffff;
        border:1px solid #e8e9ef;
        border-radius:12px;
        padding:10px 15px;
        font-size:12px;
        color:#626678;
    ">
        ● All systems operational
    </div>

</div>
""",
    unsafe_allow_html=True
)

# ============================================================
# KPI CALCULATIONS
# ============================================================

total_shipments = df["shipment_id"].nunique()

critical_shipments = (
    df["dashboard_status"]
    .astype(str)
    .str.upper()
    .eq("CRITICAL")
    .sum()
)

high_shipments = (
    df["dashboard_status"]
    .astype(str)
    .str.upper()
    .eq("HIGH RISK")
    .sum()
)

moderate_shipments = (
    df["dashboard_status"]
    .astype(str)
    .str.upper()
    .eq("MODERATE RISK")
    .sum()
)

avg_health = df["current_health_score"].mean()

validated_shipments = (
    df["predictive_validation_status"]
    .astype(str)
    .str.upper()
    .eq("VALIDATED TEST WINDOW")
    .sum()
)

predictive_alerts = (
    df["critical_predictive_events"]
    .fillna(0)
    .sum()
)

# ============================================================
# KPI CARDS
# ============================================================

k1, k2, k3, k4 = st.columns(4)

with k1:
    st.markdown(
        f"""
<div class="metric-card">
    <div class="metric-label">ACTIVE SHIPMENTS</div>
    <div class="metric-value">{total_shipments}</div>
    <div class="metric-sub">Currently monitored</div>
</div>
""",
        unsafe_allow_html=True
    )

with k2:
    st.markdown(
        f"""
<div class="metric-card">
    <div class="metric-label">CRITICAL SHIPMENTS</div>
    <div class="metric-value">{critical_shipments}</div>
    <div class="metric-sub">Immediate attention required</div>
</div>
""",
        unsafe_allow_html=True
    )

with k3:
    st.markdown(
        f"""
<div class="metric-card">
    <div class="metric-label">AVG HEALTH SCORE</div>
    <div class="metric-value">{avg_health:.1f}</div>
    <div class="metric-sub">
        {high_shipments} high · {moderate_shipments} moderate
    </div>
</div>
""",
        unsafe_allow_html=True
    )

with k4:
    st.markdown(
        f"""
<div class="metric-card">
    <div class="metric-label">PREDICTIVE EVENTS</div>
    <div class="metric-value">{int(predictive_alerts)}</div>
    <div class="metric-sub">
        {validated_shipments} shipment validated
    </div>
</div>
""",
        unsafe_allow_html=True
    )

st.markdown("<br>", unsafe_allow_html=True)

# ============================================================
# OVERVIEW CONTENT
# ============================================================

left, right = st.columns([1.55, 1])

# ------------------------------------------------------------

# ============================================================
# CYROSENSE — OVERVIEW VISUAL ANALYTICS V1
# ============================================================

st.markdown("""
<div style="
    margin-top:30px;
    margin-bottom:18px;
">
    <div style="
        font-size:22px;
        font-weight:750;
        color:#171725;
        letter-spacing:-0.5px;
    ">
        Operational Analytics
    </div>
    <div style="
        font-size:13px;
        color:#85899a;
        margin-top:4px;
    ">
        Visual intelligence across the currently monitored cold-chain shipments.
    </div>
</div>
""", unsafe_allow_html=True)

try:

    import plotly.express as px

    overview_visual_df = dashboard_df.copy()

    # --------------------------------------------------------
    # HEALTH DISTRIBUTION
    # --------------------------------------------------------

    health_order = [
        "HEALTHY",
        "LOW RISK",
        "MODERATE RISK",
        "HIGH RISK",
        "CRITICAL"
    ]

    health_counts = (
        overview_visual_df["current_health_class"]
        .fillna("UNKNOWN")
        .value_counts()
        .reindex(health_order, fill_value=0)
    )

    health_chart_df = pd.DataFrame({
        "Health Status": health_counts.index,
        "Shipments": health_counts.values
    })

    # --------------------------------------------------------
    # THERMAL STATE
    # --------------------------------------------------------

    thermal_counts = (
        overview_visual_df["current_thermal_state"]
        .fillna("UNKNOWN")
        .value_counts()
    )

    thermal_chart_df = pd.DataFrame({
        "Thermal State": thermal_counts.index,
        "Shipments": thermal_counts.values
    })

    chart_left, chart_right = st.columns(
        [1.15, 0.85],
        gap="large"
    )

    # --------------------------------------------------------
    # HEALTH BAR CHART
    # --------------------------------------------------------

    with chart_left:

        fig_health = px.bar(
            health_chart_df,
            x="Health Status",
            y="Shipments",
            text="Shipments"
        )

        fig_health.update_traces(
            marker_color="#6C63FF",
            textposition="outside",
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Shipments: %{y}"
                "<extra></extra>"
            )
        )

        fig_health.update_layout(
            title=dict(
                text="Shipment Health Distribution",
                font=dict(
                    size=17,
                    color="#171725"
                )
            ),
            xaxis_title=None,
            yaxis_title="Shipments",
            plot_bgcolor="white",
            paper_bgcolor="white",
            margin=dict(
                l=10,
                r=10,
                t=55,
                b=10
            ),
            height=330,
            showlegend=False
        )

        st.plotly_chart(
            fig_health,
            use_container_width=True,
            config={
                "displayModeBar": False
            }
        )

    # --------------------------------------------------------
    # THERMAL DONUT
    # --------------------------------------------------------

    with chart_right:

        fig_thermal = px.pie(
            thermal_chart_df,
            names="Thermal State",
            values="Shipments",
            hole=0.62
        )

        fig_thermal.update_traces(
            textposition="inside",
            textinfo="percent",
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Shipments: %{value}"
                "<extra></extra>"
            )
        )

        fig_thermal.update_layout(
            title=dict(
                text="Current Thermal State",
                font=dict(
                    size=17,
                    color="#171725"
                )
            ),
            plot_bgcolor="white",
            paper_bgcolor="white",
            margin=dict(
                l=10,
                r=10,
                t=55,
                b=10
            ),
            height=330,
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.15,
                xanchor="center",
                x=0.5
            )
        )

        st.plotly_chart(
            fig_thermal,
            use_container_width=True,
            config={
                "displayModeBar": False
            }
        )

except Exception as visual_error:

    st.warning(
        f"Overview visual analytics unavailable: {visual_error}"
    )

# ============================================================
# END OVERVIEW VISUAL ANALYTICS V1
# ============================================================



# ============================================================
# CYROSENSE — TEMPERATURE RISK MATRIX V1
# ============================================================

st.markdown("""
<div style="
    margin-top:18px;
    margin-bottom:18px;
">
    <div style="
        font-size:22px;
        font-weight:750;
        color:#171725;
        letter-spacing:-0.5px;
    ">
        Temperature Risk Matrix
    </div>
    <div style="
        font-size:13px;
        color:#85899a;
        margin-top:4px;
    ">
        Current thermal condition versus operational health across shipments.
    </div>
</div>
""", unsafe_allow_html=True)

try:

    import plotly.express as px

    risk_matrix_df = dashboard_df[
        [
            "shipment_id",
            "current_temperature",
            "current_health_score",
            "current_health_class",
            "current_thermal_state",
            "thermal_trend",
            "dashboard_action"
        ]
    ].copy()

    risk_matrix_df["current_temperature"] = pd.to_numeric(
        risk_matrix_df["current_temperature"],
        errors="coerce"
    )

    risk_matrix_df["current_health_score"] = pd.to_numeric(
        risk_matrix_df["current_health_score"],
        errors="coerce"
    )

    risk_matrix_df = risk_matrix_df.dropna(
        subset=[
            "current_temperature",
            "current_health_score"
        ]
    )

    fig_risk = px.scatter(
        risk_matrix_df,
        x="current_temperature",
        y="current_health_score",
        text="shipment_id",
        size="current_health_score",
        color="current_health_class",
        hover_name="shipment_id",
        hover_data={
            "current_temperature": ":.1f",
            "current_health_score": ":.1f",
            "current_health_class": True,
            "current_thermal_state": True,
            "thermal_trend": True,
            "dashboard_action": True
        }
    )

    fig_risk.add_vline(
        x=8,
        line_dash="dash",
        line_width=2,
        annotation_text="8°C upper boundary",
        annotation_position="top"
    )

    fig_risk.add_hline(
        y=75,
        line_dash="dash",
        line_width=1.5,
        annotation_text="High-risk threshold",
        annotation_position="top right"
    )

    fig_risk.update_traces(
        textposition="top center",
        marker=dict(
            size=16,
            line=dict(
                width=1
            )
        )
    )

    fig_risk.update_layout(
        height=430,
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(
            l=15,
            r=15,
            t=35,
            b=15
        ),
        xaxis=dict(
            title="Current Temperature (°C)",
            zeroline=False
        ),
        yaxis=dict(
            title="Health Score",
            range=[0, 105],
            zeroline=False
        ),
        legend=dict(
            title="Health Class"
        )
    )

    st.plotly_chart(
        fig_risk,
        use_container_width=True,
        config={
            "displayModeBar": False
        }
    )

except Exception as risk_error:

    st.warning(
        f"Temperature Risk Matrix unavailable: {risk_error}"
    )

# ============================================================
# END TEMPERATURE RISK MATRIX V1
# ============================================================


# SHIPMENT HEALTH
# ------------------------------------------------------------

with left:

    st.markdown(
        """
<div class="section-card">

    <div style="
        font-size:18px;
        font-weight:700;
        color:#171725;
    ">
        Shipment Health
    </div>

    <div class="muted" style="margin-top:4px;">
        Current operational state across monitored shipments
    </div>

</div>
""",
        unsafe_allow_html=True
    )

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    for _, row in df.iterrows():

        status = str(row["dashboard_status"])
        temp = row["current_temperature"]
        health = row["current_health_score"]
        shipment = row["shipment_id"]
        trend = str(row["thermal_trend"])

        if status == "CRITICAL":
            indicator = "🔴"
        elif status == "HIGH RISK":
            indicator = "🟠"
        else:
            indicator = "🟡"

        st.markdown(
            f"""
<div class="shipment-row">

    <div style="
        display:flex;
        justify-content:space-between;
        align-items:center;
    ">

        <div>

            <span style="
                font-weight:700;
                color:#242536;
                font-size:14px;
            ">
                {indicator} {shipment}
            </span>

            <span class="muted" style="margin-left:12px;">
                {trend}
            </span>

        </div>

        <div style="
            font-size:14px;
            font-weight:700;
            color:#242536;
        ">
            {temp:.1f} °C
        </div>

    </div>

    <div style="
        display:flex;
        justify-content:space-between;
        margin-top:9px;
    ">

        <span class="muted">
            Health score
        </span>

        <span style="
            font-size:12px;
            font-weight:650;
            color:#5d6070;
        ">
            {health:.1f} · {status}
        </span>

    </div>

</div>
""",
            unsafe_allow_html=True
        )

# ------------------------------------------------------------
# DECISION CENTER
# ------------------------------------------------------------

with right:

    st.markdown(
        """
<div class="section-card">

    <div style="
        font-size:18px;
        font-weight:700;
        color:#171725;
    ">
        Decision Center
    </div>

    <div class="muted" style="margin-top:4px;">
        Highest-priority operational signals
    </div>

</div>
""",
        unsafe_allow_html=True
    )

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    critical_rows = df[
        df["dashboard_status"].astype(str).str.upper() == "CRITICAL"
    ]

    if len(critical_rows) > 0:

        for _, row in critical_rows.head(4).iterrows():

            st.markdown(
                f"""
<div class="shipment-row">

    <div style="
        font-size:12px;
        font-weight:700;
        color:#171725;
    ">
        🔴 {row["shipment_id"]}
    </div>

    <div style="
        font-size:13px;
        font-weight:650;
        color:#303142;
        margin-top:5px;
    ">
        {row["dashboard_action"]}
    </div>

    <div class="muted" style="margin-top:6px;">
        Current temperature:
        {row["current_temperature"]:.1f} °C
    </div>

</div>
""",
                unsafe_allow_html=True
            )

    else:

        st.success("No critical shipments detected.")

    # Predictive validation notice

    st.markdown(
        f"""
<div style="
    background:#f7f5ff;
    border:1px solid #e7e0ff;
    border-radius:12px;
    padding:15px;
    margin-top:12px;
">

    <div style="
        font-size:11px;
        color:#85899a;
        font-weight:600;
    ">
        PREDICTIVE VALIDATION
    </div>

    <div style="
        font-size:14px;
        color:#302a43;
        font-weight:650;
        margin-top:5px;
    ">
        {validated_shipments} shipment in validated test window
    </div>

    <div class="muted" style="margin-top:5px;">
        Predictive metrics are shown only where validation coverage exists.
    </div>

</div>
""",
        unsafe_allow_html=True
    )



# ============================================================
# OVERVIEW
# ============================================================

if page == "Overview":

    # ========================================================
    # PREMIUM OVERVIEW HEADER
    # ========================================================

    st.markdown(
        """
<div style="
    display:flex;
    justify-content:space-between;
    align-items:center;
    margin-bottom:30px;
">

    <div>

        <div style="
            font-size:13px;
            color:#7a7f91;
            font-weight:600;
            letter-spacing:0.5px;
            margin-bottom:8px;
        ">
            CYROSENSE INTELLIGENCE PLATFORM
        </div>

        <div style="
            font-size:36px;
            font-weight:750;
            color:#171725;
            line-height:1.2;
        ">
            Cold-Chain Command Center
        </div>

        <div style="
            color:#85899a;
            font-size:15px;
            margin-top:8px;
        ">
            Real-time thermal intelligence, predictive risk
            and operational decision support.
        </div>

    </div>

    <div style="
        background:#ffffff;
        border:1px solid #e8e9ef;
        border-radius:14px;
        padding:12px 18px;
        box-shadow:0 2px 8px rgba(20,20,40,0.04);
    ">

        <div style="
            color:#85899a;
            font-size:11px;
            font-weight:600;
            margin-bottom:5px;
        ">
            SYSTEM STATUS
        </div>

        <div style="
            font-size:14px;
            font-weight:700;
            color:#171725;
        ">
            ● AI ENGINE ACTIVE
        </div>

    </div>

</div>
""",
        unsafe_allow_html=True
    )


    # ========================================================
    # KPI CALCULATIONS
    # ========================================================

    total_shipments = len(dashboard_df)

    critical_shipments = len(
        dashboard_df[
            dashboard_df["dashboard_status"] == "CRITICAL"
        ]
    )

    high_risk_shipments = len(
        dashboard_df[
            dashboard_df["dashboard_status"] == "HIGH RISK"
        ]
    )

    moderate_shipments = len(
        dashboard_df[
            dashboard_df["dashboard_status"] == "MODERATE RISK"
        ]
    )

    avg_health = dashboard_df[
        "current_health_score"
    ].mean()


    # ========================================================
    # PREMIUM KPI CARDS
    # ========================================================

    st.markdown(
        """
<div style="
    font-size:17px;
    font-weight:700;
    color:#171725;
    margin-bottom:14px;
">
    Operational Snapshot
</div>
""",
        unsafe_allow_html=True
    )


    k1, k2, k3, k4 = st.columns(4)


    with k1:

        st.markdown(
            f"""
<div class="metric-card">

    <div class="metric-label">
        ACTIVE SHIPMENTS
    </div>

    <div class="metric-value">
        {total_shipments}
    </div>

    <div class="metric-sub">
        Multi-shipment monitoring
    </div>

</div>
""",
            unsafe_allow_html=True
        )


    with k2:

        st.markdown(
            f"""
<div class="metric-card">

    <div class="metric-label">
        CRITICAL ALERTS
    </div>

    <div class="metric-value">
        {critical_shipments}
    </div>

    <div class="metric-sub">
        Immediate intervention required
    </div>

</div>
""",
            unsafe_allow_html=True
        )


    with k3:

        st.markdown(
            f"""
<div class="metric-card">

    <div class="metric-label">
        HIGH RISK
    </div>

    <div class="metric-value">
        {high_risk_shipments}
    </div>

    <div class="metric-sub">
        Enhanced monitoring required
    </div>

</div>
""",
            unsafe_allow_html=True
        )


    with k4:

        st.markdown(
            f"""
<div class="metric-card">

    <div class="metric-label">
        AVG HEALTH RISK
    </div>

    <div class="metric-value">
        {avg_health:.1f}
    </div>

    <div class="metric-sub">
        Composite intelligence score
    </div>

</div>
""",
            unsafe_allow_html=True
        )


    st.markdown("<br>", unsafe_allow_html=True)


    # ========================================================
    # INTELLIGENCE SUMMARY
    # ========================================================

    left_col, right_col = st.columns([1.45, 1])


    # --------------------------------------------------------
    # SHIPMENT HEALTH OVERVIEW
    # --------------------------------------------------------

    with left_col:

        st.markdown(
            """
<div class="section-card">

    <div style="
        font-size:18px;
        font-weight:700;
        color:#171725;
        margin-bottom:5px;
    ">
        Shipment Health Overview
    </div>

    <div class="muted"
        style="margin-bottom:18px;">
        Current operational condition across all shipments
    </div>
""",
            unsafe_allow_html=True
        )


        display_df = dashboard_df[
            [
                "shipment_id",
                "current_temperature",
                "thermal_trend",
                "current_health_score",
                "dashboard_status"
            ]
        ].copy()


        display_df.columns = [
            "Shipment",
            "Temperature (°C)",
            "Trend",
            "Health Risk",
            "Status"
        ]


        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            height=280
        )


        st.markdown(
            "</div>",
            unsafe_allow_html=True
        )


    # --------------------------------------------------------
    # AI DECISION CENTER
    # --------------------------------------------------------

    with right_col:

        st.markdown(
            """
<div class="section-card">

    <div style="
        font-size:18px;
        font-weight:700;
        color:#171725;
        margin-bottom:5px;
    ">
        AI Decision Center
    </div>

    <div class="muted"
        style="margin-bottom:18px;">
        Operational intelligence summary
    </div>
""",
            unsafe_allow_html=True
        )


        if critical_shipments > 0:

            st.markdown(
                f"""
<div style="
    background:#fff5f5;
    border:1px solid #ffdada;
    border-radius:12px;
    padding:15px;
    margin-bottom:12px;
">

    <div style="
        font-size:12px;
        font-weight:700;
        color:#b42318;
        margin-bottom:6px;
    ">
        CRITICAL CONDITION
    </div>

    <div style="
        font-size:13px;
        color:#5c2020;
        line-height:1.5;
    ">
        {critical_shipments} shipment(s) require
        immediate cooling or inspection.
    </div>

</div>
""",
                unsafe_allow_html=True
            )


        if high_risk_shipments > 0:

            st.markdown(
                f"""
<div style="
    background:#fff8ed;
    border:1px solid #ffe1ad;
    border-radius:12px;
    padding:15px;
    margin-bottom:12px;
">

    <div style="
        font-size:12px;
        font-weight:700;
        color:#b54708;
        margin-bottom:6px;
    ">
        HIGH RISK MONITORING
    </div>

    <div style="
        font-size:13px;
        color:#6d4210;
        line-height:1.5;
    ">
        {high_risk_shipments} shipment(s) should
        remain under enhanced monitoring.
    </div>

</div>
""",
                unsafe_allow_html=True
            )


        st.markdown(
            f"""
<div style="
    background:#f7f8fc;
    border-radius:12px;
    padding:15px;
">

    <div style="
        font-size:12px;
        font-weight:700;
        color:#55596b;
        margin-bottom:6px;
    ">
        AI COVERAGE
    </div>

    <div style="
        font-size:13px;
        color:#85899a;
        line-height:1.5;
    ">
        {moderate_shipments} shipment(s) currently
        classified as moderate operational risk.
    </div>

</div>
""",
            unsafe_allow_html=True
        )


        st.markdown(
            "</div>",
            unsafe_allow_html=True
        )


    st.markdown("<br>", unsafe_allow_html=True)


    # ========================================================
    # CRITICAL SHIPMENT CENTER
    # ========================================================

    st.markdown(
        """
<div style="
    font-size:17px;
    font-weight:700;
    color:#171725;
    margin-bottom:14px;
">
    Priority Operational Alerts
</div>
""",
        unsafe_allow_html=True
    )


    critical_df = dashboard_df[
        dashboard_df["dashboard_status"].isin(
            ["CRITICAL", "HIGH RISK"]
        )
    ].copy()


    if len(critical_df) > 0:

        alert_cols = st.columns(
            min(len(critical_df), 3)
        )


        for i, (_, row) in enumerate(
            critical_df.iterrows()
        ):

            with alert_cols[i % len(alert_cols)]:

                status = row["dashboard_status"]

                if status == "CRITICAL":
                    status_class = "badge-critical"

                else:
                    status_class = "badge-high"


                st.markdown(
                    f"""
<div class="section-card"
    style="margin-bottom:12px;">

    <div style="
        display:flex;
        justify-content:space-between;
        align-items:center;
        margin-bottom:14px;
    ">

        <div style="
            font-size:18px;
            font-weight:700;
            color:#171725;
        ">
            {row["shipment_id"]}
        </div>

        <span class="{status_class}">
            {status}
        </span>

    </div>

    <div class="muted">
        CURRENT TEMPERATURE
    </div>

    <div style="
        font-size:25px;
        font-weight:700;
        color:#171725;
        margin-top:4px;
    ">
        {row["current_temperature"]:.1f}°C
    </div>

    <div style="
        margin-top:15px;
        font-size:12px;
        color:#85899a;
    ">
        {row["dashboard_action"]}
    </div>

</div>
""",
                    unsafe_allow_html=True
                )


    else:

        st.success(
            "All shipments are currently operating "
            "without critical or high-risk alerts."
        )


    # ========================================================
    # DASHBOARD INTELLIGENCE NOTICE
    # ========================================================

    st.markdown(
        """
<div style="
    margin-top:20px;
    background:#f4f6ff;
    border:1px solid #e1e6ff;
    border-radius:14px;
    padding:16px 20px;
">

    <div style="
        font-size:13px;
        font-weight:700;
        color:#3d4d9c;
        margin-bottom:5px;
    ">
        CYROSENSE INTELLIGENCE
    </div>

    <div style="
        font-size:13px;
        color:#667085;
        line-height:1.6;
    ">
        Operational status combines thermal condition,
        temperature trajectory, spatial intelligence,
        data quality and validated predictive risk where
        available.
    </div>

</div>
""",
        unsafe_allow_html=True
    )




elif page == "Live Shipments":

    # ========================================================
    # LIVE SHIPMENTS HEADER
    # ========================================================

    st.markdown(
        """
<div style="margin-bottom:28px;">

    <div style="
        font-size:13px;
        color:#7a7f91;
        font-weight:600;
        letter-spacing:0.5px;
        margin-bottom:8px;
    ">
        LIVE OPERATIONS
    </div>

    <div style="
        font-size:34px;
        font-weight:750;
        color:#171725;
    ">
        Live Shipment Intelligence
    </div>

    <div style="
        color:#85899a;
        font-size:15px;
        margin-top:8px;
    ">
        Current thermal condition and operational
        status across monitored shipments.
    </div>

</div>
""",
        unsafe_allow_html=True
    )


    # ========================================================
    # FILTERS
    # ========================================================

    filter_col1, filter_col2 = st.columns(
        [1, 2]
    )


    with filter_col1:

        status_options = [
            "ALL"
        ] + sorted(
            dashboard_df[
                "dashboard_status"
            ].dropna().unique().tolist()
        )

        selected_status = st.selectbox(
            "Filter by operational status",
            status_options
        )


    # --------------------------------------------------------
    # FILTER DATA
    # --------------------------------------------------------

    live_df = dashboard_df.copy()

    if selected_status != "ALL":

        live_df = live_df[
            live_df["dashboard_status"]
            == selected_status
        ]


    # ========================================================
    # LIVE KPI STRIP
    # ========================================================

    total_live = len(live_df)

    critical_live = len(
        live_df[
            live_df["dashboard_status"]
            == "CRITICAL"
        ]
    )

    avg_temp = live_df[
        "current_temperature"
    ].mean()

    avg_health_live = live_df[
        "current_health_score"
    ].mean()


    st.markdown("<br>", unsafe_allow_html=True)


    k1, k2, k3, k4 = st.columns(4)


    with k1:

        st.markdown(
            f"""
<div class="metric-card">

    <div class="metric-label">
        SHIPMENTS SHOWN
    </div>

    <div class="metric-value">
        {total_live}
    </div>

    <div class="metric-sub">
        Current filter selection
    </div>

</div>
""",
            unsafe_allow_html=True
        )


    with k2:

        st.markdown(
            f"""
<div class="metric-card">

    <div class="metric-label">
        CRITICAL
    </div>

    <div class="metric-value">
        {critical_live}
    </div>

    <div class="metric-sub">
        Immediate attention required
    </div>

</div>
""",
            unsafe_allow_html=True
        )


    with k3:

        st.markdown(
            f"""
<div class="metric-card">

    <div class="metric-label">
        AVG TEMPERATURE
    </div>

    <div class="metric-value">
        {avg_temp:.1f}°C
    </div>

    <div class="metric-sub">
        Current shipment average
    </div>

</div>
""",
            unsafe_allow_html=True
        )


    with k4:

        st.markdown(
            f"""
<div class="metric-card">

    <div class="metric-label">
        AVG HEALTH RISK
    </div>

    <div class="metric-value">
        {avg_health_live:.1f}
    </div>

    <div class="metric-sub">
        Composite intelligence score
    </div>

</div>
""",
            unsafe_allow_html=True
        )


    # ========================================================
    # SHIPMENT CARDS
    # ========================================================

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown(
        """
<div style="
    font-size:18px;
    font-weight:700;
    color:#171725;
    margin-bottom:16px;
">
    Shipment Command Feed
</div>
""",
        unsafe_allow_html=True
    )


    if len(live_df) == 0:

        st.info(
            "No shipments match the selected filter."
        )


    else:

        for start in range(
            0,
            len(live_df),
            2
        ):

            row_group = live_df.iloc[
                start:start + 2
            ]

            columns = st.columns(2)


            for col, (
                _,
                row
            ) in zip(
                columns,
                row_group.iterrows()
            ):

                with col:

                    status = (
                        row["dashboard_status"]
                    )


                    if status == "CRITICAL":

                        badge_class = (
                            "badge-critical"
                        )

                    elif status == "HIGH RISK":

                        badge_class = (
                            "badge-high"
                        )

                    elif status == "MODERATE RISK":

                        badge_class = (
                            "badge-moderate"
                        )

                    else:

                        badge_class = (
                            "badge-safe"
                        )


                    freshness = str(
                        row[
                            "spatial_freshness"
                        ]
                    )

                    trend = str(
                        row[
                            "thermal_trend"
                        ]
                    )

                    action = str(
                        row[
                            "dashboard_action"
                        ]
                    )

                    data_flag = str(
                        row[
                            "data_quality_flag"
                        ]
                    )


                    st.markdown(
                        f"""
<div class="section-card"
    style="
        margin-bottom:16px;
        min-height:285px;
    ">

    <div style="
        display:flex;
        justify-content:
            space-between;
        align-items:center;
        margin-bottom:18px;
    ">

        <div>

            <div style="
                font-size:20px;
                font-weight:750;
                color:#171725;
            ">
                {row["shipment_id"]}
            </div>

            <div class="muted">
                Live monitored shipment
            </div>

        </div>

        <span class="{badge_class}">
            {status}
        </span>

    </div>


    <div style="
        display:flex;
        justify-content:
            space-between;
        margin-bottom:14px;
    ">

        <div>

            <div class="muted">
                TEMPERATURE
            </div>

            <div style="
                font-size:24px;
                font-weight:700;
                color:#171725;
                margin-top:4px;
            ">
                {row["current_temperature"]:.1f}°C
            </div>

        </div>


        <div>

            <div class="muted">
                HEALTH RISK
            </div>

            <div style="
                font-size:24px;
                font-weight:700;
                color:#171725;
                margin-top:4px;
            ">
                {row["current_health_score"]:.1f}
            </div>

        </div>

    </div>


    <div style="
        border-top:
            1px solid #eef0f5;
        padding-top:13px;
        margin-top:8px;
    ">

        <div style="
            font-size:12px;
            color:#85899a;
            margin-bottom:6px;
        ">
            THERMAL TREND
        </div>

        <div style="
            font-size:13px;
            font-weight:600;
            color:#55596b;
        ">
            {trend}
        </div>

    </div>


    <div style="
        margin-top:12px;
    ">

        <div style="
            font-size:12px;
            color:#85899a;
            margin-bottom:6px;
        ">
            SPATIAL DATA
        </div>

        <div style="
            font-size:13px;
            font-weight:600;
            color:#55596b;
        ">
            {freshness}
        </div>

    </div>


    <div style="
        margin-top:12px;
    ">

        <div style="
            font-size:12px;
            color:#85899a;
            margin-bottom:6px;
        ">
            RECOMMENDED ACTION
        </div>

        <div style="
            font-size:13px;
            font-weight:600;
            color:#55596b;
        ">
            {action}
        </div>

    </div>

</div>
""",
                        unsafe_allow_html=True
                    )


    # ========================================================
    # DATA QUALITY CENTER
    # ========================================================

    st.markdown("<br>", unsafe_allow_html=True)

    quality_counts = (
        live_df[
            "data_quality_flag"
        ]
        .value_counts()
    )


    st.markdown(
        """
<div class="section-card">

    <div style="
        font-size:17px;
        font-weight:700;
        color:#171725;
        margin-bottom:6px;
    ">
        Data Quality Monitor
    </div>

    <div class="muted"
        style="margin-bottom:16px;">
        Reliability of the latest available
        shipment intelligence.
    </div>
""",
        unsafe_allow_html=True
    )


    for quality, count in quality_counts.items():

        st.markdown(
            f"""
<div class="shipment-row">

    <div style="
        display:flex;
        justify-content:
            space-between;
        align-items:center;
    ">

        <div style="
            font-size:13px;
            font-weight:600;
            color:#55596b;
        ">
            {quality}
        </div>

        <div style="
            font-size:16px;
            font-weight:750;
            color:#171725;
        ">
            {count}
        </div>

    </div>

</div>
""",
            unsafe_allow_html=True
        )


    st.markdown(
        "</div>",
        unsafe_allow_html=True
    )



elif page == "Thermal Analytics":

    st.markdown(
        """
<div style="margin-bottom:24px;">

    <div style="
        font-size:28px;
        font-weight:780;
        color:#171725;
        letter-spacing:-0.8px;
    ">
        Thermal Analytics
    </div>

    <div style="
        font-size:14px;
        color:#85899a;
        margin-top:5px;
    ">
        Explore temperature behaviour, excursions and
        thermal stability across shipments.
    </div>

</div>
""",
        unsafe_allow_html=True
    )

    # --------------------------------------------------------
    # SHIPMENT SELECTOR
    # --------------------------------------------------------

    thermal_shipments = sorted(
        df["shipment_id"].dropna().unique()
    )

    selected_thermal_shipment = st.selectbox(
        "Select shipment",
        thermal_shipments,
        key="thermal_analytics_shipment"
    )

    shipment_history = raw_df[
        raw_df["shipment_id"] ==
        selected_thermal_shipment
    ].copy()

    shipment_history = shipment_history.sort_values(
        "Time"
    )

    # --------------------------------------------------------
    
    # ============================================================
    # CYROSENSE — THERMAL INTELLIGENCE TIMELINE V1
    # ============================================================

    st.markdown("""
    <div style="
        margin-top:28px;
        margin-bottom:16px;
    ">
        <div style="
            font-size:22px;
            font-weight:750;
            color:#171725;
            letter-spacing:-0.5px;
        ">
            Thermal Intelligence Timeline
        </div>
        <div style="
            font-size:13px;
            color:#85899a;
            margin-top:4px;
        ">
            Historical temperature behaviour with safe operating boundaries and excursion visibility.
        </div>
    </div>
    """, unsafe_allow_html=True)

    try:

        import plotly.graph_objects as go

        timeline_df = raw_df[
            raw_df["shipment_id"] ==
            selected_thermal_shipment
        ].copy()

        if "Time" not in timeline_df.columns:
            st.warning(
                "Thermal timeline unavailable: Time column is missing."
            )
        else:

            timeline_df["Time"] = pd.to_datetime(
                timeline_df["Time"],
                errors="coerce"
            )

            timeline_df["temperature_mean"] = pd.to_numeric(
                timeline_df["temperature_mean"],
                errors="coerce"
            )

            timeline_df = timeline_df.dropna(
                subset=["Time", "temperature_mean"]
            ).sort_values("Time")

            if len(timeline_df) > 0:

                fig_timeline = go.Figure()

                # ------------------------------------------------
                # SAFE OPERATING BAND
                # ------------------------------------------------

                fig_timeline.add_hrect(
                    y0=2,
                    y1=8,
                    fillcolor="rgba(108,99,255,0.08)",
                    line_width=0,
                    annotation_text="Provisional safe band",
                    annotation_position="top left"
                )

                # ------------------------------------------------
                # UPPER / LOWER BOUNDARIES
                # ------------------------------------------------

                fig_timeline.add_hline(
                    y=8,
                    line_dash="dash",
                    line_width=1.5,
                    annotation_text="8°C upper boundary",
                    annotation_position="top right"
                )

                fig_timeline.add_hline(
                    y=2,
                    line_dash="dash",
                    line_width=1.5,
                    annotation_text="2°C lower boundary",
                    annotation_position="bottom right"
                )

                # ------------------------------------------------
                # TEMPERATURE TRAJECTORY
                # ------------------------------------------------

                fig_timeline.add_trace(
                    go.Scatter(
                        x=timeline_df["Time"],
                        y=timeline_df["temperature_mean"],
                        mode="lines",
                        name="Temperature",
                        line=dict(
                            width=2.5
                        ),
                        hovertemplate=(
                            "<b>%{x|%d %b %Y %H:%M}</b><br>"
                            "Temperature: %{y:.1f} °C"
                            "<extra></extra>"
                        )
                    )
                )

                # ------------------------------------------------
                # EXCURSION POINTS
                # ------------------------------------------------

                excursion_mask = (
                    (timeline_df["temperature_mean"] < 2) |
                    (timeline_df["temperature_mean"] > 8)
                )

                excursion_df = timeline_df[
                    excursion_mask
                ]

                if len(excursion_df) > 0:

                    fig_timeline.add_trace(
                        go.Scatter(
                            x=excursion_df["Time"],
                            y=excursion_df["temperature_mean"],
                            mode="markers",
                            name="Excursion",
                            marker=dict(
                                size=6,
                                symbol="circle"
                            ),
                            hovertemplate=(
                                "<b>Thermal excursion</b><br>"
                                "%{x|%d %b %Y %H:%M}<br>"
                                "Temperature: %{y:.1f} °C"
                                "<extra></extra>"
                            )
                        )
                    )

                # ------------------------------------------------
                # CURRENT READING
                # ------------------------------------------------

                latest_point = timeline_df.iloc[-1]

                fig_timeline.add_trace(
                    go.Scatter(
                        x=[latest_point["Time"]],
                        y=[latest_point["temperature_mean"]],
                        mode="markers",
                        name="Latest reading",
                        marker=dict(
                            size=12,
                            symbol="diamond"
                        ),
                        hovertemplate=(
                            "<b>Latest reading</b><br>"
                            "%{x|%d %b %Y %H:%M}<br>"
                            "Temperature: %{y:.1f} °C"
                            "<extra></extra>"
                        )
                    )
                )

                fig_timeline.update_layout(
                    height=500,
                    plot_bgcolor="white",
                    paper_bgcolor="white",
                    margin=dict(
                        l=15,
                        r=20,
                        t=20,
                        b=20
                    ),
                    xaxis=dict(
                        title="Time",
                        showgrid=True
                    ),
                    yaxis=dict(
                        title="Temperature (°C)",
                        showgrid=True
                    ),
                    legend=dict(
                        orientation="h",
                        yanchor="bottom",
                        y=1.02,
                        xanchor="left",
                        x=0
                    ),
                    hovermode="x unified"
                )

                st.plotly_chart(
                    fig_timeline,
                    use_container_width=True,
                    config={
                        "displayModeBar": True,
                        "displaylogo": False
                    }
                )

            else:

                st.info(
                    "No valid temperature history is available for this shipment."
                )

    except Exception as timeline_error:

        st.warning(
            f"Thermal timeline unavailable: {timeline_error}"
        )

# ============================================================
# END THERMAL INTELLIGENCE TIMELINE V1
# ============================================================


# THERMAL METRICS
    # --------------------------------------------------------

    valid_temp = shipment_history[
        "temperature_mean"
    ].dropna()

    current_row = shipment_history[
        shipment_history["temperature_mean"].notna()
    ]

    if len(current_row) > 0:

        latest_row = current_row.iloc[-1]

        current_temperature = float(
            latest_row["temperature_mean"]
        )

        latest_time = latest_row["Time"]

    else:

        current_temperature = np.nan
        latest_time = None

    if len(valid_temp) > 0:

        minimum_temperature = float(
            valid_temp.min()
        )

        maximum_temperature = float(
            valid_temp.max()
        )

        average_temperature = float(
            valid_temp.mean()
        )

        median_temperature = float(
            valid_temp.median()
        )

        safe_percentage = float(
            (
                (valid_temp >= SAFE_MIN) &
                (valid_temp <= SAFE_MAX)
            ).mean() * 100
        )

        above_percentage = float(
            (valid_temp > SAFE_MAX).mean() * 100
        )

        below_percentage = float(
            (valid_temp < SAFE_MIN).mean() * 100
        )

    else:

        minimum_temperature = np.nan
        maximum_temperature = np.nan
        average_temperature = np.nan
        median_temperature = np.nan
        safe_percentage = np.nan
        above_percentage = np.nan
        below_percentage = np.nan

    # --------------------------------------------------------
    # KPI CARDS
    # --------------------------------------------------------

    k1, k2, k3, k4 = st.columns(4)

    with k1:

        st.metric(
            "CURRENT",
            (
                f"{current_temperature:.1f} °C"
                if not pd.isna(current_temperature)
                else "N/A"
            )
        )

    with k2:

        st.metric(
            "AVERAGE",
            (
                f"{average_temperature:.1f} °C"
                if not pd.isna(average_temperature)
                else "N/A"
            )
        )

    with k3:

        st.metric(
            "TEMPERATURE RANGE",
            (
                f"{minimum_temperature:.1f}–"
                f"{maximum_temperature:.1f} °C"
                if not pd.isna(minimum_temperature)
                else "N/A"
            )
        )

    with k4:

        st.metric(
            "TIME IN SAFE RANGE",
            (
                f"{safe_percentage:.1f}%"
                if not pd.isna(safe_percentage)
                else "N/A"
            )
        )

    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

    # --------------------------------------------------------
    # THERMAL STABILITY SUMMARY
    # --------------------------------------------------------

    if len(valid_temp) > 1:
        temperature_volatility = float(valid_temp.std())
    else:
        temperature_volatility = np.nan

    if not pd.isna(safe_percentage):
        excursion_percentage = (
            max(0.0, 100.0 - safe_percentage)
        )
    else:
        excursion_percentage = np.nan

    st.markdown(
        """
<div style="
    font-size:18px;
    font-weight:700;
    color:#171725;
    margin-top:4px;
    margin-bottom:4px;
">
    Thermal Stability Summary
</div>
<div style="
    font-size:13px;
    color:#85899a;
    margin-bottom:14px;
">
    Historical stability and operating-range distribution for the selected shipment.
</div>
""",
        unsafe_allow_html=True
    )

    s1, s2, s3, s4 = st.columns(4)

    with s1:
        st.metric(
            "TIME IN SAFE RANGE",
            (
                f"{safe_percentage:.1f}%"
                if not pd.isna(safe_percentage)
                else "N/A"
            )
        )

    with s2:
        st.metric(
            "EXCURSION RATE",
            (
                f"{excursion_percentage:.1f}%"
                if not pd.isna(excursion_percentage)
                else "N/A"
            )
        )

    with s3:
        st.metric(
            "TEMPERATURE VOLATILITY",
            (
                f"{temperature_volatility:.2f} °C"
                if not pd.isna(temperature_volatility)
                else "N/A"
            )
        )

    with s4:
        st.metric(
            "MEDIAN TEMPERATURE",
            (
                f"{median_temperature:.1f} °C"
                if not pd.isna(median_temperature)
                else "N/A"
            )
        )

    distribution_values = [
        below_percentage if not pd.isna(below_percentage) else 0,
        safe_percentage if not pd.isna(safe_percentage) else 0,
        above_percentage if not pd.isna(above_percentage) else 0
    ]

    fig_distribution = go.Figure(
        go.Bar(
            x=["Below Range", "Safe Range", "Above Range"],
            y=distribution_values,
            text=[f"{v:.1f}%" for v in distribution_values],
            textposition="auto"
        )
    )

    fig_distribution.update_layout(
        height=280,
        margin=dict(l=20, r=20, t=20, b=20),
        plot_bgcolor="white",
        paper_bgcolor="white",
        yaxis=dict(
            title="Percentage of readings",
            range=[0, 100]
        ),
        xaxis=dict(
            title=""
        ),
        showlegend=False
    )

    st.plotly_chart(
        fig_distribution,
        use_container_width=True,
        config={
            "displayModeBar": False,
            "displaylogo": False
        }
    )

    # --------------------------------------------------------
    # MAIN TEMPERATURE TRAJECTORY
    # --------------------------------------------------------

    st.markdown(
        """
<div style="
    background:#ffffff;
    border:1px solid #e7e8ef;
    border-radius:18px;
    padding:20px 22px 10px 22px;
    margin-bottom:18px;
">

    <div style="
        font-size:18px;
        font-weight:700;
        color:#171725;
    ">
        Temperature Trajectory
    </div>

    <div style="
        font-size:13px;
        color:#85899a;
        margin-top:4px;
    ">
        Historical thermal behaviour with the provisional
        safe operating band.
    </div>

</div>
""",
        unsafe_allow_html=True
    )

    chart_df = shipment_history[
        ["Time", "temperature_mean"]
    ].dropna().copy()

    if len(chart_df) > 0:

        fig = go.Figure()

        # Safe lower boundary
        fig.add_trace(
            go.Scatter(
                x=chart_df["Time"],
                y=[SAFE_MIN] * len(chart_df),
                mode="lines",
                name="Safe minimum",
                line=dict(
                    width=1,
                    dash="dash"
                )
            )
        )

        # Safe upper boundary
        fig.add_trace(
            go.Scatter(
                x=chart_df["Time"],
                y=[SAFE_MAX] * len(chart_df),
                mode="lines",
                name="Safe maximum",
                line=dict(
                    width=1,
                    dash="dash"
                ),
                fill="tonexty",
                fillcolor="rgba(100,100,200,0.07)"
            )
        )

        # Actual temperature
        fig.add_trace(
            go.Scatter(
                x=chart_df["Time"],
                y=chart_df["temperature_mean"],
                mode="lines",
                name="Temperature",
                line=dict(
                    width=2.5
                ),
                hovertemplate=
                    "%{x}<br>"
                    "Temperature: %{y:.2f} °C"
                    "<extra></extra>"
            )
        )

        # Current reading
        if not pd.isna(current_temperature):

            fig.add_trace(
                go.Scatter(
                    x=[latest_time],
                    y=[current_temperature],
                    mode="markers",
                    name="Current reading",
                    marker=dict(
                        size=10
                    ),
                    hovertemplate=
                        "Current<br>"
                        "%{y:.2f} °C"
                        "<extra></extra>"
                )
            )

        fig.update_layout(
            height=440,
            margin=dict(
                l=10,
                r=10,
                t=20,
                b=10
            ),
            xaxis_title=None,
            yaxis_title="Temperature (°C)",
            hovermode="x unified",
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0
            ),
            plot_bgcolor="white",
            paper_bgcolor="white"
        )

        fig.update_xaxes(
            showgrid=False
        )

        fig.update_yaxes(
            gridcolor="#eeeeF3"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.info(
            "No valid temperature history is available "
            "for this shipment."
        )

    # --------------------------------------------------------
    # EXCURSION BREAKDOWN
    # --------------------------------------------------------

    e1, e2, e3 = st.columns(3)

    with e1:

        st.metric(
            "ABOVE SAFE LIMIT",
            f"{above_percentage:.1f}%"
        )

    with e2:

        st.metric(
            "BELOW SAFE LIMIT",
            f"{below_percentage:.1f}%"
        )

    with e3:

        st.metric(
            "MEDIAN TEMPERATURE",
            (
                f"{median_temperature:.1f} °C"
                if not pd.isna(median_temperature)
                else "N/A"
            )
        )

    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

    # --------------------------------------------------------
    # SENSOR-LEVEL THERMAL PROFILE
    # --------------------------------------------------------

    sensor_cols = [
        "Front_Top",
        "Front_Middle",
        "Front_Bottom",
        "Middle_Top",
        "Middle_Middle",
        "Middle_Bottom",
        "Rear_Top",
        "Rear_Middle",
        "Rear_Bottom"
    ]

    available_sensors = [
        c for c in sensor_cols
        if c in shipment_history.columns
    ]

    if available_sensors:

        latest_sensor_rows = shipment_history[
            available_sensors
        ].dropna(how="all")

        if len(latest_sensor_rows) > 0:

            latest_sensor = (
                latest_sensor_rows.iloc[-1]
            )

            sensor_values = pd.to_numeric(
                latest_sensor,
                errors="coerce"
            ).dropna()

            if len(sensor_values) > 0:

                hottest_sensor = sensor_values.idxmax()
                coldest_sensor = sensor_values.idxmin()

                hottest_value = float(
                    sensor_values.max()
                )

                coldest_value = float(
                    sensor_values.min()
                )

                sensor_spread = (
                    hottest_value -
                    coldest_value
                )

                st.markdown(
                    """
<div style="
    font-size:19px;
    font-weight:700;
    color:#171725;
    margin-bottom:12px;
">
    Sensor Thermal Profile
</div>
""",
                    unsafe_allow_html=True
                )

                s1, s2, s3 = st.columns(3)

                with s1:

                    st.metric(
                        "HOTTEST SENSOR",
                        hottest_sensor,
                        f"{hottest_value:.1f} °C"
                    )

                with s2:

                    st.metric(
                        "COLDEST SENSOR",
                        coldest_sensor,
                        f"{coldest_value:.1f} °C"
                    )

                with s3:

                    st.metric(
                        "THERMAL SPREAD",
                        f"{sensor_spread:.1f} °C"
                    )

                sensor_plot = pd.DataFrame(
                    {
                        "Sensor": sensor_values.index,
                        "Temperature": sensor_values.values
                    }
                )

                sensor_fig = go.Figure(
                    go.Bar(
                        x=sensor_plot["Sensor"],
                        y=sensor_plot["Temperature"],
                        hovertemplate=
                            "%{x}<br>"
                            "Temperature: %{y:.2f} °C"
                            "<extra></extra>"
                    )
                )

                sensor_fig.add_hline(
                    y=SAFE_MIN,
                    line_dash="dash"
                )

                sensor_fig.add_hline(
                    y=SAFE_MAX,
                    line_dash="dash"
                )

                sensor_fig.update_layout(
                    height=340,
                    margin=dict(
                        l=10,
                        r=10,
                        t=20,
                        b=10
                    ),
                    yaxis_title="Temperature (°C)",
                    xaxis_title=None,
                    plot_bgcolor="white",
                    paper_bgcolor="white"
                )

                sensor_fig.update_xaxes(
                    showgrid=False
                )

                sensor_fig.update_yaxes(
                    gridcolor="#eeeeF3"
                )

                st.plotly_chart(
                    sensor_fig,
                    use_container_width=True
                )

    # --------------------------------------------------------
    # INTERPRETATION
    # --------------------------------------------------------

    if not pd.isna(current_temperature):

        if current_temperature > SAFE_MAX:

            interpretation = (
                "The current thermal state is above the "
                "provisional safe range. Cooling and inspection "
                "should be considered."
            )

        elif current_temperature < SAFE_MIN:

            interpretation = (
                "The current thermal state is below the "
                "provisional safe range. Warming and inspection "
                "should be considered."
            )

        else:

            interpretation = (
                "The current thermal state is within the "
                "provisional safe range."
            )

        st.markdown(
            f"""
<div style="
    background:#f7f5ff;
    border:1px solid #e6e0ff;
    border-radius:14px;
    padding:17px 20px;
    margin-top:4px;
">

    <div style="
        font-size:11px;
        color:#77718c;
        font-weight:700;
        letter-spacing:.4px;
    ">
        THERMAL INTERPRETATION
    </div>

    <div style="
        font-size:13px;
        color:#555263;
        line-height:1.55;
        margin-top:6px;
    ">
        {interpretation}
    </div>

</div>
""",
            unsafe_allow_html=True
        )

    # --------------------------------------------------------
    # SAFE RANGE DISCLAIMER
    # --------------------------------------------------------

    st.caption(
        "Note: the 2–8 °C operating range is provisional/demo "
        "logic used by the current CyroSense prototype and should "
        "be replaced by the validated temperature specification "
        "for the actual shipment/product."
    )


# ============================================================
# PREDICTIVE RISK INTELLIGENCE
# ============================================================

elif page == "Predictive Risk":

    st.markdown(
        """
<div style="margin-bottom:24px;">

    <div style="
        font-size:28px;
        font-weight:780;
        color:#171725;
        letter-spacing:-0.8px;
    ">
        Predictive Risk Intelligence
    </div>

    <div style="
        font-size:14px;
        color:#85899a;
        margin-top:5px;
    ">
        Identify future thermal boundary crossings before
        they become operational excursions.
    </div>

</div>
""",
        unsafe_allow_html=True
    )

    # --------------------------------------------------------
    # VALIDATED PREDICTIVE DATA
    # --------------------------------------------------------

    predictive_df = df.copy()

    # The current prototype has validated predictive results
    # only for the chronological test-window shipment coverage.

    if "predictive_validation_status" in predictive_df.columns:

        validated_df = predictive_df[
            predictive_df[
                "predictive_validation_status"
            ] == "VALIDATED TEST WINDOW"
        ].copy()

    else:

        validated_df = pd.DataFrame()

    # --------------------------------------------------------
    # HEADER INFORMATION
    # --------------------------------------------------------

    if len(validated_df) > 0:

        validated_shipments = sorted(
            validated_df["shipment_id"]
            .dropna()
            .unique()
        )

        selected_predictive_shipment = st.selectbox(
            "Validated shipment",
            validated_shipments,
            key="predictive_shipment"
        )

        selected_predictive = validated_df[
            validated_df["shipment_id"] ==
            selected_predictive_shipment
        ].iloc[0]

        max_predictive_risk = float(
            selected_predictive[
                "max_predictive_risk"
            ]
        )

        critical_events = int(
            selected_predictive[
                "critical_predictive_events"
            ]
        )

        lower_crossings = int(
            selected_predictive[
                "predicted_lower_crossings"
            ]
        )

        upper_crossings = int(
            selected_predictive[
                "predicted_upper_crossings"
            ]
        )

    else:

        selected_predictive_shipment = None
        max_predictive_risk = np.nan
        critical_events = 0
        lower_crossings = 0
        upper_crossings = 0

    # --------------------------------------------------------
    # VALIDATION NOTICE
    # --------------------------------------------------------

    if len(validated_df) > 0:

        st.success(
            "Predictive metrics shown below come from the "
            "currently validated chronological test window."
        )

    else:

        st.info(
            "No validated predictive test-window coverage is "
            "available for the current dashboard data."
        )

    # --------------------------------------------------------
    # KPI CARDS
    # --------------------------------------------------------

    k1, k2, k3, k4 = st.columns(4)

    with k1:

        st.metric(
            "MAX PREDICTIVE RISK",
            (
                f"{max_predictive_risk:.0f}/100"
                if not pd.isna(max_predictive_risk)
                else "N/A"
            )
        )

    with k2:

        st.metric(
            "CRITICAL EVENTS",
            critical_events
        )

    with k3:

        st.metric(
            "LOWER CROSSINGS",
            lower_crossings
        )

    with k4:

        st.metric(
            "UPPER CROSSINGS",
            upper_crossings
        )

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    # --------------------------------------------------------
    # PREDICTIVE RISK PROFILE
    # --------------------------------------------------------

    if len(validated_df) > 0:

        selected_test_rows = validated_df[
            validated_df["shipment_id"] ==
            selected_predictive_shipment
        ].copy()

        # Reconstruct the trajectory-based predictive signal
        # from the processed dataset.

        predictive_history = raw_df[
            raw_df["shipment_id"] ==
            selected_predictive_shipment
        ].copy()

        predictive_history = predictive_history.sort_values(
            "Time"
        )

        # ----------------------------------------------------
        # PREDICTIVE RISK FUNCTION
        # ----------------------------------------------------

        def predictive_risk_score(temp, rate):

            if pd.isna(temp) or pd.isna(rate):

                return np.nan

            if rate > 0:

                distance = SAFE_MAX - temp
                projected_change = rate * 6

                if projected_change <= 0:

                    return 0.0

                crossing_amount = (
                    projected_change -
                    distance
                )

                if crossing_amount <= 0:

                    proximity = (
                        1 -
                        distance /
                        (SAFE_MAX - SAFE_MIN)
                    )

                    return float(
                        np.clip(
                            proximity * 60,
                            0,
                            60
                        )
                    )

                severity = (
                    crossing_amount /
                    (SAFE_MAX - SAFE_MIN)
                )

                return float(
                    np.clip(
                        60 + severity * 40,
                        0,
                        100
                    )
                )

            elif rate < 0:

                distance = temp - SAFE_MIN
                projected_change = abs(rate) * 6

                if projected_change <= 0:

                    return 0.0

                crossing_amount = (
                    projected_change -
                    distance
                )

                if crossing_amount <= 0:

                    proximity = (
                        1 -
                        distance /
                        (SAFE_MAX - SAFE_MIN)
                    )

                    return float(
                        np.clip(
                            proximity * 60,
                            0,
                            60
                        )
                    )

                severity = (
                    crossing_amount /
                    (SAFE_MAX - SAFE_MIN)
                )

                return float(
                    np.clip(
                        60 + severity * 40,
                        0,
                        100
                    )
                )

            return 0.0

        predictive_history[
            "predictive_risk"
        ] = predictive_history.apply(
            lambda row:
                predictive_risk_score(
                    row["temperature_mean"],
                    row["temp_rate_60m"]
                ),
            axis=1
        )

        predictive_history[
            "projected_temp_60m"
        ] = (
            predictive_history[
                "temperature_mean"
            ]
            +
            predictive_history[
                "temp_rate_60m"
            ] * 6
        )

        # ----------------------------------------------------
        # RISK LEVEL
        # ----------------------------------------------------

        def risk_level(score):

            if pd.isna(score):

                return "UNKNOWN"

            if score >= 75:

                return "CRITICAL"

            if score >= 50:

                return "HIGH"

            if score >= 25:

                return "WATCH"

            return "LOW"

        predictive_history[
            "risk_level"
        ] = predictive_history[
            "predictive_risk"
        ].apply(
            risk_level
        )

        # ----------------------------------------------------
        # DIRECTION
        # ----------------------------------------------------

        def crossing_direction(row):

            temp = row["temperature_mean"]
            rate = row["temp_rate_60m"]

            if pd.isna(temp) or pd.isna(rate):

                return "NO SIGNAL"

            projected = (
                temp + rate * 6
            )

            if projected > SAFE_MAX:

                return "UPPER BOUNDARY"

            if projected < SAFE_MIN:

                return "LOWER BOUNDARY"

            return "NO CROSSING"

        predictive_history[
            "crossing_direction"
        ] = predictive_history.apply(
            crossing_direction,
            axis=1
        )

        # ----------------------------------------------------
        # CURRENT PREDICTIVE STATE
        # ----------------------------------------------------

        valid_predictive = predictive_history[
            predictive_history[
                "predictive_risk"
            ].notna()
        ]

        if len(valid_predictive) > 0:

            highest_risk_row = valid_predictive.loc[
                valid_predictive[
                    "predictive_risk"
                ].idxmax()
            ]

            current_predictive_risk = float(
                highest_risk_row[
                    "predictive_risk"
                ]
            )

            current_risk_level = str(
                highest_risk_row[
                    "risk_level"
                ]
            )

            projected_temperature = float(
                highest_risk_row[
                    "projected_temp_60m"
                ]
            )

            direction = str(
                highest_risk_row[
                    "crossing_direction"
                ]
            )

        else:

            current_predictive_risk = np.nan
            current_risk_level = "UNKNOWN"
            projected_temperature = np.nan
            direction = "NO SIGNAL"

        # ----------------------------------------------------
        # RISK SUMMARY CARD
        # ----------------------------------------------------

        if current_risk_level == "CRITICAL":

            risk_icon = "🔴"

        elif current_risk_level == "HIGH":

            risk_icon = "🟠"

        elif current_risk_level == "WATCH":

            risk_icon = "🟡"

        else:

            risk_icon = "🟢"

        st.markdown(
            f"""
<div style="
    background:#ffffff;
    border:1px solid #e7e8ef;
    border-radius:18px;
    padding:22px;
    margin-bottom:18px;
">

    <div style="
        font-size:11px;
        color:#85899a;
        font-weight:700;
        letter-spacing:.5px;
    ">
        HIGHEST OBSERVED PREDICTIVE SIGNAL
    </div>

    <div style="
        display:flex;
        align-items:center;
        gap:10px;
        margin-top:8px;
    ">

        <div style="
            font-size:28px;
            font-weight:760;
            color:#171725;
        ">
            {risk_icon}
            {current_predictive_risk:.0f}/100
        </div>

        <div style="
            font-size:13px;
            font-weight:700;
            color:#646678;
        ">
            {current_risk_level}
        </div>

    </div>

    <div style="
        font-size:13px;
        color:#85899a;
        margin-top:8px;
    ">
        Boundary signal:
        <b>{direction}</b>
    </div>

</div>
""",
            unsafe_allow_html=True
        )

        # ----------------------------------------------------
        # RISK TRAJECTORY CHART
        # ----------------------------------------------------

        risk_chart = valid_predictive[
            [
                "Time",
                "predictive_risk"
            ]
        ].copy()

        if len(risk_chart) > 0:

            fig = go.Figure()

            fig.add_trace(
                go.Scatter(
                    x=risk_chart["Time"],
                    y=risk_chart["predictive_risk"],
                    mode="lines",
                    name="Predictive risk",
                    line=dict(
                        width=2.5
                    ),
                    hovertemplate=
                        "%{x}<br>"
                        "Risk: %{y:.1f}/100"
                        "<extra></extra>"
                )
            )

            fig.add_hline(
                y=25,
                line_dash="dash",
                annotation_text="Watch"
            )

            fig.add_hline(
                y=50,
                line_dash="dash",
                annotation_text="High"
            )

            fig.add_hline(
                y=75,
                line_dash="dash",
                annotation_text="Critical"
            )

            fig.update_layout(
                height=400,
                margin=dict(
                    l=10,
                    r=10,
                    t=20,
                    b=10
                ),
                xaxis_title=None,
                yaxis_title="Predictive risk",
                yaxis_range=[0, 100],
                hovermode="x unified",
                plot_bgcolor="white",
                paper_bgcolor="white",
                showlegend=False
            )

            fig.update_xaxes(
                showgrid=False
            )

            fig.update_yaxes(
                gridcolor="#eeeeF3"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        # ----------------------------------------------------
        # PROJECTED TRAJECTORY
        # ----------------------------------------------------

        trajectory_chart = predictive_history[
            [
                "Time",
                "temperature_mean",
                "projected_temp_60m"
            ]
        ].dropna().copy()

        if len(trajectory_chart) > 0:

            fig2 = go.Figure()

            fig2.add_trace(
                go.Scatter(
                    x=trajectory_chart["Time"],
                    y=trajectory_chart[
                        "temperature_mean"
                    ],
                    mode="lines",
                    name="Current trajectory",
                    line=dict(
                        width=2.5
                    ),
                    hovertemplate=
                        "%{x}<br>"
                        "Temperature: %{y:.2f} °C"
                        "<extra></extra>"
                )
            )

            fig2.add_trace(
                go.Scatter(
                    x=trajectory_chart["Time"],
                    y=trajectory_chart[
                        "projected_temp_60m"
                    ],
                    mode="lines",
                    name="60-min directional projection",
                    line=dict(
                        width=2,
                        dash="dot"
                    ),
                    hovertemplate=
                        "%{x}<br>"
                        "Directional projection: %{y:.2f} °C"
                        "<extra></extra>"
                )
            )

            fig2.add_hline(
                y=SAFE_MIN,
                line_dash="dash"
            )

            fig2.add_hline(
                y=SAFE_MAX,
                line_dash="dash"
            )

            fig2.update_layout(
                height=400,
                margin=dict(
                    l=10,
                    r=10,
                    t=20,
                    b=10
                ),
                xaxis_title=None,
                yaxis_title="Temperature (°C)",
                hovermode="x unified",
                plot_bgcolor="white",
                paper_bgcolor="white"
            )

            fig2.update_xaxes(
                showgrid=False
            )

            fig2.update_yaxes(
                gridcolor="#eeeeF3"
            )

            st.plotly_chart(
                fig2,
                use_container_width=True
            )

        # ----------------------------------------------------
        # DECISION
        # ----------------------------------------------------

        if direction == "UPPER BOUNDARY":

            predictive_action = (
                "PRE-COOLING / INSPECTION"
            )

            predictive_reason = (
                "The trajectory indicates a potential upper "
                "safe-boundary crossing within the predictive "
                "horizon."
            )

        elif direction == "LOWER BOUNDARY":

            predictive_action = (
                "REDUCE COOLING / INSPECTION"
            )

            predictive_reason = (
                "The trajectory indicates a potential lower "
                "safe-boundary crossing within the predictive "
                "horizon."
            )

        elif current_predictive_risk >= 50:

            predictive_action = (
                "MONITOR CLOSELY"
            )

            predictive_reason = (
                "The trajectory is approaching a higher-risk "
                "thermal condition."
            )

        else:

            predictive_action = (
                "CONTINUE MONITORING"
            )

            predictive_reason = (
                "No projected safe-boundary crossing is "
                "currently indicated by the trajectory signal."
            )

        st.markdown(
            f"""
<div style="
    background:#f7f5ff;
    border:1px solid #e5ddff;
    border-radius:16px;
    padding:20px;
    margin-top:3px;
">

    <div style="
        font-size:11px;
        color:#77718c;
        font-weight:700;
        letter-spacing:.5px;
    ">
        PREDICTIVE DECISION
    </div>

    <div style="
        font-size:19px;
        font-weight:730;
        color:#242333;
        margin-top:7px;
    ">
        {predictive_action}
    </div>

    <div style="
        font-size:13px;
        color:#555263;
        line-height:1.55;
        margin-top:7px;
    ">
        {predictive_reason}
    </div>

</div>
""",
            unsafe_allow_html=True
        )

        # ----------------------------------------------------
        # METHODOLOGY
        # ----------------------------------------------------

        st.markdown(
            """
<div style="
    margin-top:18px;
    background:#ffffff;
    border:1px solid #e7e8ef;
    border-radius:16px;
    padding:19px 20px;
">

    <div style="
        font-size:17px;
        font-weight:700;
        color:#171725;
    ">
        How predictive risk works
    </div>

    <div style="
        font-size:13px;
        color:#666978;
        line-height:1.6;
        margin-top:8px;
    ">
        CyroSense uses the recent thermal rate of
        change to estimate whether the current
        trajectory is moving toward a safe-range
        boundary. The resulting score is used as an
        early-warning signal rather than a literal
        physical temperature forecast.
    </div>

</div>
""",
            unsafe_allow_html=True
        )

    else:

        st.markdown(
            """
<div style="
    background:#ffffff;
    border:1px solid #e7e8ef;
    border-radius:18px;
    padding:28px;
    text-align:center;
">

    <div style="
        font-size:18px;
        font-weight:700;
        color:#292a3a;
    ">
        Predictive validation coverage unavailable
    </div>

    <div style="
        font-size:13px;
        color:#85899a;
        margin-top:7px;
    ">
        CyroSense will not display predictive metrics
        as validated when the shipment is outside the
        current chronological test window.
    </div>

</div>
""",
            unsafe_allow_html=True
        )

    # --------------------------------------------------------
    # DISCLAIMER
    # --------------------------------------------------------

    st.caption(
        "Predictive risk is a prototype early-warning signal. "
        "The current validated test window contains limited "
        "positive early-warning events, so these results should "
        "not be interpreted as general production performance."
    )

    st.caption(
        "Directional temperature projections are analytical "
        "signals and should not be interpreted as literal "
        "future temperature measurements."
    )


elif page == "Spatial Analysis":

    st.markdown(
        """
<div style="margin-bottom:24px;">

    <div style="
        font-size:28px;
        font-weight:780;
        color:#171725;
        letter-spacing:-0.8px;
    ">
        Spatial Analysis
    </div>

    <div style="
        font-size:14px;
        color:#85899a;
        margin-top:5px;
    ">
        Understand how temperature is distributed across
        the cold-chain container.
    </div>

</div>
""",
        unsafe_allow_html=True
    )

    # --------------------------------------------------------
    # SHIPMENT SELECTOR
    # --------------------------------------------------------

    spatial_shipments = sorted(
        df["shipment_id"].dropna().unique()
    )

    selected_spatial_shipment = st.selectbox(
        "Select shipment",
        spatial_shipments,
        key="spatial_analysis_shipment"
    )

    spatial_history = raw_df[
        raw_df["shipment_id"] ==
        selected_spatial_shipment
    ].copy()

    spatial_history = spatial_history.sort_values("Time")

    # --------------------------------------------------------
    # SENSOR DEFINITIONS
    # --------------------------------------------------------

    sensor_cols = [
        "Front_Top",
        "Front_Middle",
        "Front_Bottom",
        "Middle_Top",
        "Middle_Middle",
        "Middle_Bottom",
        "Rear_Top",
        "Rear_Middle",
        "Rear_Bottom"
    ]

    available_sensors = [
        c for c in sensor_cols
        if c in spatial_history.columns
    ]

    # --------------------------------------------------------
    # LATEST SENSOR PROFILE
    # --------------------------------------------------------

    sensor_history = spatial_history[
        available_sensors
    ].dropna(how="all")

    if len(sensor_history) > 0:

        latest_sensor_values = (
            sensor_history.iloc[-1]
        )

        latest_sensor_values = pd.to_numeric(
            latest_sensor_values,
            errors="coerce"
        ).dropna()

    else:

        latest_sensor_values = pd.Series(
            dtype=float
        )

    if len(latest_sensor_values) > 0:

        hottest_sensor = (
            latest_sensor_values.idxmax()
        )

        coldest_sensor = (
            latest_sensor_values.idxmin()
        )

        hottest_temperature = float(
            latest_sensor_values.max()
        )

        coldest_temperature = float(
            latest_sensor_values.min()
        )

        spatial_spread = (
            hottest_temperature -
            coldest_temperature
        )

        sensors_above = int(
            (
                latest_sensor_values >
                SAFE_MAX
            ).sum()
        )

        sensors_below = int(
            (
                latest_sensor_values <
                SAFE_MIN
            ).sum()
        )

        sensors_safe = int(
            (
                (latest_sensor_values >= SAFE_MIN) &
                (latest_sensor_values <= SAFE_MAX)
            ).sum()
        )

    else:

        hottest_sensor = "N/A"
        coldest_sensor = "N/A"
        hottest_temperature = np.nan
        coldest_temperature = np.nan
        spatial_spread = np.nan
        sensors_above = 0
        sensors_below = 0
        sensors_safe = 0

    # --------------------------------------------------------
    # CURRENT SPATIAL CONFIDENCE
    # --------------------------------------------------------

    dashboard_row = df[
        df["shipment_id"] ==
        selected_spatial_shipment
    ].iloc[0]

    spatial_confidence = float(
        dashboard_row["spatial_confidence"]
    )

    spatial_freshness = str(
        dashboard_row["spatial_freshness"]
    )

    spatial_status = str(
        dashboard_row["spatial_status"]
    )

    # --------------------------------------------------------
    # TOP KPI CARDS
    # --------------------------------------------------------

    k1, k2, k3, k4 = st.columns(4)

    with k1:

        st.metric(
            "SPATIAL CONFIDENCE",
            f"{spatial_confidence:.1f}%"
        )

    with k2:

        st.metric(
            "THERMAL SPREAD",
            (
                f"{spatial_spread:.1f} °C"
                if not pd.isna(spatial_spread)
                else "N/A"
            )
        )

    with k3:

        st.metric(
            "HOTTEST SENSOR",
            (
                f"{hottest_temperature:.1f} °C"
                if not pd.isna(hottest_temperature)
                else "N/A"
            ),
            hottest_sensor
        )

    with k4:

        st.metric(
            "COLDEST SENSOR",
            (
                f"{coldest_temperature:.1f} °C"
                if not pd.isna(coldest_temperature)
                else "N/A"
            ),
            coldest_sensor
        )

    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

    # --------------------------------------------------------
    # SPATIAL STATUS
    # --------------------------------------------------------

    if spatial_confidence >= 75:

        spatial_message = (
            "Sensor coverage is relatively fresh and "
            "spatial interpretation has higher confidence."
        )

    elif spatial_confidence >= 40:

        spatial_message = (
            "Spatial information is usable but should be "
            "interpreted with moderate confidence."
        )

    else:

        spatial_message = (
            "Spatial information is stale or low-confidence. "
            "Use the profile as contextual evidence rather "
            "than a simultaneous live container state."
        )

    st.markdown(
        f"""
<div style="
    background:#ffffff;
    border:1px solid #e7e8ef;
    border-radius:18px;
    padding:21px 22px;
    margin-bottom:18px;
">

    <div style="
        font-size:11px;
        color:#85899a;
        font-weight:700;
        letter-spacing:.5px;
    ">
        SPATIAL STATUS
    </div>

    <div style="
        font-size:19px;
        font-weight:720;
        color:#171725;
        margin-top:7px;
    ">
        {spatial_status}
    </div>

    <div style="
        font-size:13px;
        color:#777a8a;
        margin-top:7px;
        line-height:1.5;
    ">
        Freshness: <b>{spatial_freshness}</b>
        &nbsp; · &nbsp;
        Confidence: <b>{spatial_confidence:.1f}%</b>
    </div>

    <div style="
        font-size:13px;
        color:#555867;
        margin-top:10px;
        line-height:1.55;
    ">
        {spatial_message}
    </div>

</div>
""",
        unsafe_allow_html=True
    )

    # --------------------------------------------------------
    # SENSOR POSITION MAP
    # --------------------------------------------------------

    st.markdown(
        """
<div style="
    font-size:19px;
    font-weight:700;
    color:#171725;
    margin-bottom:12px;
">
    Container Sensor Map
</div>
""",
        unsafe_allow_html=True
    )

    # Create a simple visual representation of the
    # 3 x 3 sensor arrangement.

    sensor_layout = [
        ["Front_Top", "Middle_Top", "Rear_Top"],
        ["Front_Middle", "Middle_Middle", "Rear_Middle"],
        ["Front_Bottom", "Middle_Bottom", "Rear_Bottom"]
    ]

    map_cols = st.columns(3)

    for position, sensor_name in enumerate(
        sensor_layout[0]
    ):

        with map_cols[position]:

            if sensor_name in latest_sensor_values.index:

                value = float(
                    latest_sensor_values[sensor_name]
                )

                st.metric(
                    sensor_name.replace("_", " "),
                    f"{value:.1f} °C"
                )

            else:

                st.metric(
                    sensor_name.replace("_", " "),
                    "N/A"
                )

    map_cols = st.columns(3)

    for position, sensor_name in enumerate(
        sensor_layout[1]
    ):

        with map_cols[position]:

            if sensor_name in latest_sensor_values.index:

                value = float(
                    latest_sensor_values[sensor_name]
                )

                st.metric(
                    sensor_name.replace("_", " "),
                    f"{value:.1f} °C"
                )

            else:

                st.metric(
                    sensor_name.replace("_", " "),
                    "N/A"
                )

    map_cols = st.columns(3)

    for position, sensor_name in enumerate(
        sensor_layout[2]
    ):

        with map_cols[position]:

            if sensor_name in latest_sensor_values.index:

                value = float(
                    latest_sensor_values[sensor_name]
                )

                st.metric(
                    sensor_name.replace("_", " "),
                    f"{value:.1f} °C"
                )

            else:

                st.metric(
                    sensor_name.replace("_", " "),
                    "N/A"
                )

    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

    # --------------------------------------------------------
    # SENSOR DISTRIBUTION CHART
    # --------------------------------------------------------

    if len(latest_sensor_values) > 0:

        sensor_plot_df = pd.DataFrame(
            {
                "Sensor": latest_sensor_values.index,
                "Temperature":
                    latest_sensor_values.values
            }
        )

        sensor_fig = go.Figure()

        sensor_fig.add_trace(
            go.Bar(
                x=sensor_plot_df["Sensor"],
                y=sensor_plot_df["Temperature"],
                name="Sensor temperature",
                hovertemplate=
                    "%{x}<br>"
                    "Temperature: %{y:.2f} °C"
                    "<extra></extra>"
            )
        )

        sensor_fig.add_hline(
            y=SAFE_MIN,
            line_dash="dash",
            annotation_text="Safe minimum"
        )

        sensor_fig.add_hline(
            y=SAFE_MAX,
            line_dash="dash",
            annotation_text="Safe maximum"
        )

        sensor_fig.update_layout(
            height=390,
            margin=dict(
                l=10,
                r=10,
                t=20,
                b=10
            ),
            yaxis_title="Temperature (°C)",
            xaxis_title=None,
            plot_bgcolor="white",
            paper_bgcolor="white",
            showlegend=False
        )

        sensor_fig.update_xaxes(
            showgrid=False
        )

        sensor_fig.update_yaxes(
            gridcolor="#eeeeF3"
        )

        st.plotly_chart(
            sensor_fig,
            use_container_width=True
        )

    # --------------------------------------------------------
    # SENSOR STATE COUNTS
    # --------------------------------------------------------

    c1, c2, c3 = st.columns(3)

    with c1:

        st.metric(
            "SENSORS ABOVE LIMIT",
            sensors_above
        )

    with c2:

        st.metric(
            "SENSORS WITHIN RANGE",
            sensors_safe
        )

    with c3:

        st.metric(
            "SENSORS BELOW LIMIT",
            sensors_below
        )

    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

    # --------------------------------------------------------
    # FRONT / MIDDLE / REAR AGGREGATION
    # --------------------------------------------------------

    zone_groups = {
        "Front": [
            "Front_Top",
            "Front_Middle",
            "Front_Bottom"
        ],
        "Middle": [
            "Middle_Top",
            "Middle_Middle",
            "Middle_Bottom"
        ],
        "Rear": [
            "Rear_Top",
            "Rear_Middle",
            "Rear_Bottom"
        ]
    }

    zone_rows = []

    for zone, sensors in zone_groups.items():

        existing = [
            s for s in sensors
            if s in latest_sensor_values.index
        ]

        if existing:

            zone_value = float(
                latest_sensor_values[
                    existing
                ].mean()
            )

            zone_rows.append(
                {
                    "Zone": zone,
                    "Temperature": zone_value
                }
            )

    if zone_rows:

        zone_df = pd.DataFrame(zone_rows)

        zone_fig = go.Figure(
            go.Bar(
                x=zone_df["Zone"],
                y=zone_df["Temperature"],
                hovertemplate=
                    "%{x}<br>"
                    "Average: %{y:.2f} °C"
                    "<extra></extra>"
            )
        )

        zone_fig.add_hline(
            y=SAFE_MIN,
            line_dash="dash"
        )

        zone_fig.add_hline(
            y=SAFE_MAX,
            line_dash="dash"
        )

        zone_fig.update_layout(
            height=320,
            margin=dict(
                l=10,
                r=10,
                t=20,
                b=10
            ),
            yaxis_title="Average temperature (°C)",
            xaxis_title=None,
            plot_bgcolor="white",
            paper_bgcolor="white",
            showlegend=False
        )

        zone_fig.update_xaxes(
            showgrid=False
        )

        zone_fig.update_yaxes(
            gridcolor="#eeeeF3"
        )

        st.markdown(
            """
<div style="
    font-size:19px;
    font-weight:700;
    color:#171725;
    margin-bottom:8px;
">
    Container Zone Profile
</div>
""",
            unsafe_allow_html=True
        )

        st.plotly_chart(
            zone_fig,
            use_container_width=True
        )

    # --------------------------------------------------------
    # INTERPRETATION
    # --------------------------------------------------------

    if len(latest_sensor_values) > 0:

        if sensors_above >= 3:

            spatial_interpretation = (
                "Multiple sensor locations are above the "
                "provisional upper limit, indicating a broad "
                "thermal excursion rather than an isolated "
                "hotspot."
            )

        elif sensors_above > 0:

            spatial_interpretation = (
                "One or more sensor locations are above the "
                "provisional upper limit. This may indicate "
                "localized thermal imbalance."
            )

        elif sensors_below > 0:

            spatial_interpretation = (
                "One or more sensor locations are below the "
                "provisional lower limit. Review cooling "
                "distribution and shipment conditions."
            )

        else:

            spatial_interpretation = (
                "All available sensor locations are within "
                "the provisional operating range."
            )

        st.markdown(
            f"""
<div style="
    background:#f7f5ff;
    border:1px solid #e6e0ff;
    border-radius:14px;
    padding:17px 20px;
    margin-top:3px;
">

    <div style="
        font-size:11px;
        color:#77718c;
        font-weight:700;
        letter-spacing:.4px;
    ">
        SPATIAL INTERPRETATION
    </div>

    <div style="
        font-size:13px;
        color:#555263;
        line-height:1.55;
        margin-top:6px;
    ">
        {spatial_interpretation}
    </div>

</div>
""",
            unsafe_allow_html=True
        )

    # --------------------------------------------------------
    # DATA FRESHNESS DISCLAIMER
    # --------------------------------------------------------

    st.caption(
        "Spatial profiles use the latest available multi-sensor "
        "information. When freshness is low, the profile should "
        "not be interpreted as a simultaneous live container "
        "snapshot."
    )

    st.caption(
        "Note: the 2–8 °C operating range is provisional/demo "
        "logic used by the current CyroSense prototype."
    )



# ============================================================
# INTERVENTION INTELLIGENCE
# ============================================================

elif page == "Interventions":

    st.markdown(
        """
<div style="margin-bottom:24px;">

    <div style="
        font-size:28px;
        font-weight:780;
        color:#171725;
        letter-spacing:-0.8px;
    ">
        Intervention Intelligence
    </div>

    <div style="
        font-size:14px;
        color:#85899a;
        margin-top:5px;
    ">
        Compare bounded intervention scenarios and identify
        the most promising response to thermal imbalance.
    </div>

</div>
""",
        unsafe_allow_html=True
    )

    # --------------------------------------------------------
    # SHIPMENT SELECTOR
    # --------------------------------------------------------

    intervention_shipments = sorted(
        df["shipment_id"].dropna().unique()
    )

    selected_intervention_shipment = st.selectbox(
        "Select shipment",
        intervention_shipments,
        key="intervention_shipment"
    )

    intervention_history = raw_df[
        raw_df["shipment_id"] ==
        selected_intervention_shipment
    ].copy()

    intervention_history = intervention_history.sort_values(
        "Time"
    )

    # --------------------------------------------------------
    # SENSOR COLUMNS
    # --------------------------------------------------------

    sensor_cols = [
        "Front_Top",
        "Front_Middle",
        "Front_Bottom",
        "Middle_Top",
        "Middle_Middle",
        "Middle_Bottom",
        "Rear_Top",
        "Rear_Middle",
        "Rear_Bottom"
    ]

    available_sensors = [
        c for c in sensor_cols
        if c in intervention_history.columns
    ]

    sensor_history = intervention_history[
        available_sensors
    ].dropna(how="all")

    if len(sensor_history) > 0:

        current_sensors = (
            pd.to_numeric(
                sensor_history.iloc[-1],
                errors="coerce"
            )
            .dropna()
        )

    else:

        current_sensors = pd.Series(
            dtype=float
        )

    # --------------------------------------------------------
    # CURRENT CONDITION
    # --------------------------------------------------------

    if len(current_sensors) > 0:

        original_mean = float(
            current_sensors.mean()
        )

        original_min = float(
            current_sensors.min()
        )

        original_max = float(
            current_sensors.max()
        )

        original_spread = (
            original_max -
            original_min
        )

        original_safe_count = int(
            (
                (current_sensors >= SAFE_MIN) &
                (current_sensors <= SAFE_MAX)
            ).sum()
        )

        sensor_count = len(current_sensors)

    else:

        original_mean = np.nan
        original_min = np.nan
        original_max = np.nan
        original_spread = np.nan
        original_safe_count = 0
        sensor_count = 0

    # --------------------------------------------------------
    # BOUNDED INTERVENTION SIMULATIONS
    # --------------------------------------------------------

    MAX_CORRECTION = 6.0
    SAFE_TARGET = SAFE_MAX

    def simulate_uniform_cooling(values):

        simulated = values.copy()

        simulated = simulated.apply(
            lambda x:
                x - min(
                    max(x - SAFE_TARGET, 0),
                    MAX_CORRECTION
                )
        )

        return simulated

    def simulate_targeted_cooling(values):

        simulated = values.copy()

        for sensor in simulated.index:

            if simulated[sensor] > SAFE_MAX:

                correction = min(
                    simulated[sensor] - SAFE_TARGET,
                    MAX_CORRECTION
                )

                simulated[sensor] -= correction

        return simulated

    def simulate_balancing(values):

        simulated = values.copy()

        if len(simulated) == 0:
            return simulated

        target = min(
            float(simulated.median()),
            SAFE_MAX
        )

        for sensor in simulated.index:

            difference = (
                simulated[sensor] -
                target
            )

            correction = np.clip(
                difference,
                -MAX_CORRECTION,
                MAX_CORRECTION
            )

            simulated[sensor] -= correction

        return simulated

    scenarios = {}

    if len(current_sensors) > 0:

        scenarios["Uniform Cooling"] = (
            simulate_uniform_cooling(
                current_sensors
            )
        )

        scenarios["Targeted Hotspot Cooling"] = (
            simulate_targeted_cooling(
                current_sensors
            )
        )

        scenarios["Thermal Balancing"] = (
            simulate_balancing(
                current_sensors
            )
        )

    # --------------------------------------------------------
    # SCENARIO SUMMARY
    # --------------------------------------------------------

    scenario_rows = []

    for name, simulated in scenarios.items():

        simulated_mean = float(
            simulated.mean()
        )

        simulated_min = float(
            simulated.min()
        )

        simulated_max = float(
            simulated.max()
        )

        simulated_spread = (
            simulated_max -
            simulated_min
        )

        simulated_safe_count = int(
            (
                (simulated >= SAFE_MIN) &
                (simulated <= SAFE_MAX)
            ).sum()
        )

        mean_reduction = (
            original_mean -
            simulated_mean
        )

        spread_reduction = (
            original_spread -
            simulated_spread
        )

        if abs(original_mean) > 1e-9:

            mean_improvement = (
                mean_reduction /
                abs(original_mean)
            ) * 100

        else:

            mean_improvement = 0.0

        scenario_rows.append(
            {
                "Strategy": name,
                "Simulated Mean": simulated_mean,
                "Simulated Spread": simulated_spread,
                "Safe Sensors": simulated_safe_count,
                "Mean Reduction": mean_reduction,
                "Mean Improvement": mean_improvement,
                "Spread Reduction": spread_reduction
            }
        )

    scenario_df = pd.DataFrame(
        scenario_rows
    )

    # --------------------------------------------------------
    # CURRENT STATE KPI
    # --------------------------------------------------------

    st.markdown(
        """
<div style="
    font-size:19px;
    font-weight:700;
    color:#171725;
    margin-bottom:12px;
">
    Current Thermal Condition
</div>
""",
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        st.metric(
            "CURRENT MEAN",
            (
                f"{original_mean:.1f} °C"
                if not pd.isna(original_mean)
                else "N/A"
            )
        )

    with c2:

        st.metric(
            "THERMAL SPREAD",
            (
                f"{original_spread:.1f} °C"
                if not pd.isna(original_spread)
                else "N/A"
            )
        )

    with c3:

        st.metric(
            "SAFE SENSORS",
            f"{original_safe_count}/{sensor_count}"
        )

    with c4:

        st.metric(
            "HOTTEST SENSOR",
            (
                f"{original_max:.1f} °C"
                if not pd.isna(original_max)
                else "N/A"
            )
        )

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    # --------------------------------------------------------
    # SCENARIO COMPARISON
    # --------------------------------------------------------

    st.markdown(
        """
<div style="
    background:#ffffff;
    border:1px solid #e7e8ef;
    border-radius:18px;
    padding:21px 22px;
    margin-bottom:16px;
">

    <div style="
        font-size:19px;
        font-weight:700;
        color:#171725;
    ">
        Intervention Scenarios
    </div>

    <div style="
        font-size:13px;
        color:#85899a;
        margin-top:4px;
    ">
        Bounded analytical simulations using the current
        sensor profile.
    </div>

</div>
""",
        unsafe_allow_html=True
    )

    if not scenario_df.empty:

        chart_df = scenario_df[
            [
                "Strategy",
                "Simulated Mean",
                "Simulated Spread"
            ]
        ].copy()

        chart_long = chart_df.melt(
            id_vars="Strategy",
            var_name="Metric",
            value_name="Value"
        )

        fig = px.bar(
            chart_long,
            x="Strategy",
            y="Value",
            color="Metric",
            barmode="group",
            height=390
        )

        fig.update_layout(
            margin=dict(
                l=10,
                r=10,
                t=20,
                b=10
            ),
            plot_bgcolor="white",
            paper_bgcolor="white",
            xaxis_title=None,
            yaxis_title="Temperature (°C)",
            legend_title=None
        )

        fig.update_xaxes(
            showgrid=False
        )

        fig.update_yaxes(
            gridcolor="#eeeeF3"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # --------------------------------------------------------
    # RESULTS TABLE
    # --------------------------------------------------------

    if not scenario_df.empty:

        display_df = scenario_df.copy()

        display_df[
            "Simulated Mean"
        ] = display_df[
            "Simulated Mean"
        ].round(2)

        display_df[
            "Simulated Spread"
        ] = display_df[
            "Simulated Spread"
        ].round(2)

        display_df[
            "Mean Improvement"
        ] = display_df[
            "Mean Improvement"
        ].round(1).astype(str) + "%"

        display_df[
            "Mean Reduction"
        ] = display_df[
            "Mean Reduction"
        ].round(2)

        display_df[
            "Spread Reduction"
        ] = display_df[
            "Spread Reduction"
        ].round(2)

        display_df = display_df[
            [
                "Strategy",
                "Simulated Mean",
                "Simulated Spread",
                "Safe Sensors",
                "Mean Reduction",
                "Mean Improvement",
                "Spread Reduction"
            ]
        ]

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )

    # --------------------------------------------------------
    # RECOMMENDATION ENGINE
    # --------------------------------------------------------

    if not scenario_df.empty:

        ranked = scenario_df.copy()

        # Prioritize safe sensors first, then thermal spread,
        # then mean improvement.

        ranked = ranked.sort_values(
            [
                "Safe Sensors",
                "Spread Reduction",
                "Mean Improvement"
            ],
            ascending=False
        )

        best_strategy = str(
            ranked.iloc[0]["Strategy"]
        )

        best_safe_count = int(
            ranked.iloc[0]["Safe Sensors"]
        )

        best_spread_reduction = float(
            ranked.iloc[0]["Spread Reduction"]
        )

        if (
            best_safe_count > original_safe_count
            or best_spread_reduction > 0
        ):

            recommendation = (
                f"{best_strategy} shows the strongest "
                "analytical improvement under the bounded "
                "simulation."
            )

        else:

            recommendation = (
                "No simulated intervention provides a clear "
                "thermal benefit. Physical system inspection "
                "should be prioritized."
            )

        st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

        st.markdown(
            f"""
<div style="
    background:#f7f5ff;
    border:1px solid #e4ddff;
    border-radius:16px;
    padding:20px;
">

    <div style="
        font-size:11px;
        color:#77718c;
        font-weight:700;
        letter-spacing:.5px;
    ">
        CYROSENSE RECOMMENDATION
    </div>

    <div style="
        font-size:18px;
        font-weight:720;
        color:#242333;
        margin-top:7px;
    ">
        {best_strategy}
    </div>

    <div style="
        font-size:13px;
        color:#555263;
        line-height:1.55;
        margin-top:7px;
    ">
        {recommendation}
    </div>

</div>
""",
            unsafe_allow_html=True
        )

    # --------------------------------------------------------
    # SAFETY / SIMULATION DISCLAIMER
    # --------------------------------------------------------

    st.markdown(
        "<div style='height:12px'></div>",
        unsafe_allow_html=True
    )

    st.warning(
        "These intervention results are bounded analytical "
        "simulations, not physical control commands. Actual "
        "cooling, warming or equipment actions require validated "
        "hardware constraints, operating procedures and human "
        "authorization."
    )

    st.caption(
        "The current prototype limits simulated correction to "
        f"{MAX_CORRECTION:.1f} °C per sensor."
    )




# ============================================================
# REPORTS & INTELLIGENCE CENTER
# ============================================================

elif page == "Reports":

    st.markdown(
        """
<div style="margin-bottom:28px;">

    <div style="
        font-size:30px;
        font-weight:780;
        color:#171725;
        letter-spacing:-0.8px;
    ">
        Reports & Intelligence Center
    </div>

    <div style="
        font-size:14px;
        color:#85899a;
        margin-top:6px;
    ">
        Executive shipment intelligence, operational findings,
        and export-ready decision reports.
    </div>

</div>
""",
        unsafe_allow_html=True
    )


    # --------------------------------------------------------
    # EXECUTIVE KPI CALCULATIONS
    # --------------------------------------------------------

    total_shipments = len(dashboard_df)

    critical_shipments = int(
        (dashboard_df["dashboard_status"] == "CRITICAL").sum()
    )

    high_risk_shipments = int(
        (dashboard_df["dashboard_status"] == "HIGH RISK").sum()
    )

    moderate_shipments = int(
        (dashboard_df["dashboard_status"] == "MODERATE RISK").sum()
    )

    data_quality_issues = int(
        (
            dashboard_df["data_quality_flag"]
            != "GOOD"
        ).sum()
    )


    # --------------------------------------------------------
    # EXECUTIVE OVERVIEW
    # --------------------------------------------------------

    st.markdown(
        """
<div style="
    font-size:19px;
    font-weight:700;
    color:#171725;
    margin-bottom:12px;
">
    Executive Overview
</div>
""",
        unsafe_allow_html=True
    )

    k1, k2, k3, k4 = st.columns(4)

    with k1:
        st.metric(
            "TOTAL SHIPMENTS",
            total_shipments
        )

    with k2:
        st.metric(
            "CRITICAL",
            critical_shipments
        )

    with k3:
        st.metric(
            "HIGH RISK",
            high_risk_shipments
        )

    with k4:
        st.metric(
            "DATA ISSUES",
            data_quality_issues
        )


    st.markdown("<br>", unsafe_allow_html=True)


    # --------------------------------------------------------
    # KEY OPERATIONAL FINDINGS
    # --------------------------------------------------------

    st.markdown(
        """
<div style="
    font-size:19px;
    font-weight:700;
    color:#171725;
    margin-bottom:12px;
">
    Key Operational Findings
</div>
""",
        unsafe_allow_html=True
    )

    findings = []

    if critical_shipments > 0:

        findings.append(
            f"🔴 {critical_shipments} shipment(s) currently "
            f"require immediate operational attention."
        )

    if high_risk_shipments > 0:

        findings.append(
            f"🟠 {high_risk_shipments} shipment(s) are "
            f"classified as high risk and should be monitored closely."
        )

    if moderate_shipments > 0:

        findings.append(
            f"🟡 {moderate_shipments} shipment(s) show "
            f"moderate operational risk."
        )

    if data_quality_issues > 0:

        findings.append(
            f"📡 {data_quality_issues} shipment(s) contain "
            f"stale or invalid latest readings."
        )

    if "predictive_validation_status" in dashboard_df.columns:

        validated_count = int(
            (
                dashboard_df[
                    "predictive_validation_status"
                ] == "VALIDATED TEST WINDOW"
            ).sum()
        )

        if validated_count > 0:

            findings.append(
                f"🔮 Predictive validation is currently available "
                f"for {validated_count} shipment(s) in the test window."
            )


    for finding in findings:

        st.markdown(
            f"""
<div style="
    background:#ffffff;
    border:1px solid #ececf3;
    border-radius:14px;
    padding:15px 18px;
    margin-bottom:10px;
    font-size:14px;
    color:#4a4d5c;
    box-shadow:0 2px 8px rgba(20,20,40,0.03);
">
    {finding}
</div>
""",
            unsafe_allow_html=True
        )


    st.markdown("<br>", unsafe_allow_html=True)


    # --------------------------------------------------------
    # SHIPMENT INTELLIGENCE TABLE
    # --------------------------------------------------------

    st.markdown(
        """
<div style="
    font-size:19px;
    font-weight:700;
    color:#171725;
    margin-bottom:12px;
">
    Shipment Intelligence Report
</div>
""",
        unsafe_allow_html=True
    )


    report_columns = [
        "shipment_id",
        "current_temperature",
        "current_thermal_state",
        "thermal_trend",
        "current_health_score",
        "spatial_confidence",
        "dashboard_status",
        "dashboard_action",
        "data_quality_flag"
    ]


    if "predictive_validation_status" in dashboard_df.columns:

        report_columns.append(
            "predictive_validation_status"
        )


    available_report_columns = [

        col for col in report_columns

        if col in dashboard_df.columns
    ]


    report_df = dashboard_df[
        available_report_columns
    ].copy()


    rename_columns = {

        "shipment_id":
            "Shipment",

        "current_temperature":
            "Temperature (°C)",

        "current_thermal_state":
            "Thermal State",

        "thermal_trend":
            "Trend",

        "current_health_score":
            "Health Score",

        "spatial_confidence":
            "Spatial Confidence",

        "dashboard_status":
            "Status",

        "dashboard_action":
            "Recommended Action",

        "data_quality_flag":
            "Data Quality",

        "predictive_validation_status":
            "Predictive Coverage"
    }


    report_df = report_df.rename(
        columns=rename_columns
    )


    st.dataframe(
        report_df,
        use_container_width=True,
        hide_index=True
    )


    st.markdown("<br>", unsafe_allow_html=True)


    # --------------------------------------------------------
    # PREDICTIVE INTELLIGENCE
    # --------------------------------------------------------

    st.markdown(
        """
<div style="
    font-size:19px;
    font-weight:700;
    color:#171725;
    margin-bottom:12px;
">
    Predictive Intelligence Coverage
</div>
""",
        unsafe_allow_html=True
    )


    predictive_columns = [

        "shipment_id",

        "max_predictive_risk",

        "critical_predictive_events",

        "predicted_lower_crossings",

        "predicted_upper_crossings",

        "predictive_validation_status"
    ]


    available_predictive_columns = [

        col for col in predictive_columns

        if col in dashboard_df.columns
    ]


    if len(available_predictive_columns) > 1:

        predictive_report = dashboard_df[
            available_predictive_columns
        ].copy()


        predictive_report = predictive_report.rename(
            columns={

                "shipment_id":
                    "Shipment",

                "max_predictive_risk":
                    "Maximum Risk",

                "critical_predictive_events":
                    "Critical Events",

                "predicted_lower_crossings":
                    "Lower Crossings",

                "predicted_upper_crossings":
                    "Upper Crossings",

                "predictive_validation_status":
                    "Validation Coverage"
            }
        )


        st.dataframe(
            predictive_report,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "Predictive validation data is not available "
            "for the current dashboard dataset."
        )


    st.markdown("<br>", unsafe_allow_html=True)


    # --------------------------------------------------------
    # EXPORT REPORT
    # --------------------------------------------------------

    st.markdown(
        """
<div style="
    font-size:19px;
    font-weight:700;
    color:#171725;
    margin-bottom:12px;
">
    Export Intelligence Report
</div>
""",
        unsafe_allow_html=True
    )


    st.caption(
        "Download the current CyroSense shipment intelligence "
        "report for operational review."
    )


    export_csv = report_df.to_csv(
        index=False
    ).encode("utf-8")


    st.download_button(

        label="⬇ Download Shipment Intelligence Report (CSV)",

        data=export_csv,

        file_name="cyrosense_shipment_intelligence_report.csv",

        mime="text/csv",

        use_container_width=True
    )


    st.markdown("<br>", unsafe_allow_html=True)


    # --------------------------------------------------------
    # REPORT DISCLAIMER
    # --------------------------------------------------------

    st.info(
        "CyroSense is a prototype decision-support system. "
        "Risk classifications, projections, and intervention "
        "recommendations should support—not replace—"
        "operational and domain-expert decisions."
    )



# ============================================================
# FOOTER
# ============================================================

st.markdown("<br><br>", unsafe_allow_html=True)

st.markdown(
    """
<div style="
    text-align:center;
    color:#a0a2af;
    font-size:11px;
    padding:15px;
">
    CyroSense · Predictive Cold-Chain Decision Intelligence
</div>
""",
    unsafe_allow_html=True
)