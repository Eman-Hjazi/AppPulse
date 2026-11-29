import html
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st
from PIL import Image
from apppulse.gemini_report import generate_executive_report
from apppulse.google_play import search_apps, fetch_reviews
from markdown_it import MarkdownIt
from apppulse.data_processing import (
    create_reviews_dataframe,
    clean_reviews_dataframe,
)

from apppulse.feature_engineering import (
    add_comment_length,
    add_exclamation_count,
    add_critical_keyword_count,
    add_review_hour,
    add_critical_label,
)

from apppulse.modeling import benchmark_models

from apppulse.analytics import create_competitor_summary


# --------------------------------------------------
# 1. Page Configuration & Design Tokens
# --------------------------------------------------

FAVICON_PATH = Path(__file__).parent / "assets" / "favicon.png"

st.set_page_config(
    page_title="AppPulse | Review Intelligence",
    page_icon=Image.open(FAVICON_PATH) if FAVICON_PATH.exists() else "📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

DEEP = "#2C4540"
FOREST = "#3E5A55"
GOLD = "#D4A81E"
TEAL = "#1BB3A3"
BLUE = "#1B90B8"
SAGE = "#8FB0A8"
MUTED = "#6F8581"
GRID = "#E3ECEA"
CRITICAL = "#C8553D"
HEALTHY = "#1B9A8C"
PALETTE = [FOREST, GOLD, TEAL, BLUE, SAGE]

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600&family=IBM+Plex+Sans+Arabic:wght@400;500;600&display=swap');

:root {
  --mint: #DDE9E6;
  --mint-2: #CFE0DC;
  --tint: #F1F6F4;
  --forest: #3E5A55;
  --forest-2: #36504B;
  --deep: #2C4540;
  --gold: #D4A81E;
  --muted: #6F8581;
  --line: #E3ECEA;
  --critical: #C8553D;
  --healthy: #1B9A8C;
}

html, body, .stApp, [data-testid="stAppViewContainer"] { background: var(--mint); }

.stApp, .stApp p, .stApp label, .stApp li, input, textarea, button,
[data-testid="stMarkdownContainer"], [data-testid="stCaptionContainer"],
[data-testid="stMetricLabel"], [data-testid="stMetricValue"],
.stApp h1, .stApp h2, .stApp h3, .stApp h4 {
  font-family: 'Poppins', 'IBM Plex Sans Arabic', system-ui, -apple-system, 'Segoe UI', sans-serif;
  color: var(--deep);
}
[data-testid="stCaptionContainer"] { color: var(--muted); }
.stApp h3 { font-size: 1.15rem; font-weight: 600; margin-top: 1.6rem; }
.stApp h4 { font-size: 1rem; font-weight: 600; }

header[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }
[data-testid="stAppDeployButton"], .stDeployButton { display: none; }
.block-container {
  max-width: 1180px; padding-top: 1.8rem; padding-bottom: 4rem;
  position: relative; z-index: 1;
}
.stApp::after {
  content: ""; position: fixed; right: -180px; bottom: -220px;
  width: 560px; height: 560px; border-radius: 50%;
  background: var(--mint-2); z-index: 0; pointer-events: none;
}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] { background: var(--forest); border-radius: 0 28px 28px 0; min-width: 280px; }
[data-testid="stSidebarHeader"] { padding: 0.6rem 1rem 0; height: auto; }
[data-testid="stSidebarCollapseButton"] button { color: #fff; }
[data-testid="stSidebarUserContent"] { padding: 0.4rem 0 1.5rem 0; }

.sb-profile { text-align: center; padding: 0.4rem 1.4rem 1.6rem; }
.sb-avatar {
  width: 76px; height: 76px; border-radius: 50%; margin: 0 auto 0.9rem;
  display: grid; place-items: center; overflow: hidden;
  background: var(--forest-2); border: 3px solid var(--gold);
  box-shadow: 0 0 0 5px rgba(212,168,30,0.18);
  color: #fff; font-weight: 600; font-size: 1.3rem;
}
.sb-avatar img { width: 100%; height: 100%; object-fit: cover; }
.sb-name { color: #fff; font-weight: 600; font-size: 1.02rem; line-height: 1.3; }
.sb-sub { color: #B9CCC7; font-size: .78rem; margin-top: .25rem; }

.sb-nav { margin-top: .6rem; }
.sb-item {
  display: flex; align-items: center; gap: .9rem;
  padding: .85rem 1.4rem; color: #D8E4E1; font-size: .92rem; font-weight: 500;
}
.sb-item svg { flex: none; width: 19px; height: 19px; stroke: currentColor; fill: none;
  stroke-width: 1.6; stroke-linecap: round; stroke-linejoin: round; }
.sb-item .sb-state { margin-left: auto; margin-right: 1.4rem; font-size: .8rem; color: var(--gold); }
.sb-item.current {
  background: var(--mint); color: var(--deep); font-weight: 600;
  border-radius: 28px 0 0 28px; padding-top: 1.05rem; padding-bottom: 1.05rem;
}
.sb-item.current .sb-state { margin-right: 1.8rem; }

.sb-apps { padding: 1.4rem 1.4rem 0; }
.sb-apps-title { color: var(--gold); font-size: .78rem; font-weight: 500; margin-bottom: .7rem; }
.sb-faces { display: flex; align-items: center; }
.sb-face {
  width: 34px; height: 34px; border-radius: 50%; margin-left: -9px;
  border: 2px solid var(--forest); overflow: hidden; background: var(--sage, #8FB0A8);
  display: grid; place-items: center; color: var(--deep); font-size: .75rem; font-weight: 600;
}
.sb-face:first-child { margin-left: 0; }
.sb-face img { width: 100%; height: 100%; object-fit: cover; }
.sb-more { background: var(--gold); color: var(--deep); }
.sb-deco { display: block; width: 100%; height: 120px; margin-top: 1.2rem; opacity: .95; }

/* ---------- Page header ---------- */
.ap-page-title { font-weight: 600; font-size: clamp(1.5rem, 3vw, 2rem); letter-spacing: -0.01em; color: var(--deep); }
.ap-page-sub { margin-top: .35rem; max-width: 640px; color: var(--muted); font-size: .95rem; line-height: 1.6; }

/* ---------- KPI band ---------- */
.kpi-row { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; margin: 1.3rem 0 .4rem; }
.kpi {
  position: relative; overflow: hidden; border-radius: 22px;
  padding: 1.25rem 1.5rem; min-height: 118px; color: #fff; background: var(--forest);
}
.kpi.gold { background: var(--gold); color: var(--deep); }
.kpi-lab { font-size: .85rem; font-weight: 400; opacity: .92; position: relative; }
.kpi-val { font-size: 2rem; font-weight: 600; line-height: 1.2; margin-top: .25rem; position: relative; }
.kpi-sub { font-size: .78rem; opacity: .85; margin-top: .2rem; position: relative; }
.kpi-deco { position: absolute; right: 0; top: 0; height: 100%; width: 58%; pointer-events: none; }
.kpi-deco .ecg { stroke: var(--gold); stroke-dasharray: 1; stroke-dashoffset: 0; animation: ap-draw 2.4s ease-out 1; }
@keyframes ap-draw { from { stroke-dashoffset: 1; } to { stroke-dashoffset: 0; } }
@media (prefers-reduced-motion: reduce) { .kpi-deco .ecg { animation: none; } }

/* ---------- Panels & cards ---------- */
[class*="st-key-panel"] {
  background: #fff; border-radius: 24px; padding: 1.5rem 1.7rem 1.7rem; margin-top: 1.1rem;
}
[class*="st-key-card"] {
  background: var(--tint); border-radius: 16px; padding: 1rem 1.1rem;
}

.ap-sec { display: flex; align-items: center; gap: .9rem; margin-bottom: 1.1rem; }
.ap-sec-n {
  flex: none; width: 32px; height: 32px; border-radius: 50%;
  display: grid; place-items: center;
  background: var(--gold); color: var(--deep); font-weight: 600; font-size: .9rem;
}
.ap-sec-t { font-weight: 600; font-size: 1.3rem; letter-spacing: -0.01em; color: var(--deep); line-height: 1.25; }
.ap-sec-d { margin-top: .1rem; color: var(--muted); font-size: .85rem; }

.ap-card {
  background: var(--tint); border-radius: 16px; padding: 1.05rem 1.2rem; height: 100%;
}
.ap-card.primary { box-shadow: inset 4px 0 0 var(--gold); }
.ap-card-name { display: flex; justify-content: space-between; gap: .6rem; font-weight: 600; margin-bottom: .8rem; font-size: .95rem; }
.ap-tag { font-size: .75rem; font-weight: 600; color: var(--deep); background: var(--gold); border-radius: 20px; padding: .1rem .6rem; white-space: nowrap; align-self: flex-start; }
.ap-lab { color: var(--muted); font-size: .8rem; }
.ap-big { font-size: 1.6rem; font-weight: 600; line-height: 1.25; color: var(--deep); }
.ap-bar { height: 6px; border-radius: 3px; background: #DCE7E4; margin: .4rem 0 .5rem; overflow: hidden; }
.ap-bar > i { display: block; height: 100%; background: var(--gold); border-radius: 3px; }
.ap-gap { height: .8rem; }

.ap-insight {
  background: var(--tint); border-left: 4px solid var(--muted);
  border-radius: 0 14px 14px 0; padding: .9rem 1.2rem; margin: .3rem 0 1.2rem;
  font-size: .95rem; line-height: 1.55;
}
.ap-insight.bad { border-left-color: var(--critical); }
.ap-insight.good { border-left-color: var(--healthy); }

.ap-risk-track { height: 10px; border-radius: 5px; background: #DCE7E4; overflow: hidden; margin: .5rem 0 1rem; }
.ap-risk-fill { height: 100%; border-radius: 5px; }

.ap-report {
  direction: rtl; text-align: right; line-height: 1.95;
  font-family: 'IBM Plex Sans Arabic', 'Poppins', Tahoma, Arial, sans-serif;
  background: var(--tint); border-radius: 18px; padding: 1.8rem 2.2rem; margin: .6rem 0 1.4rem;
}
.ap-report h1, .ap-report h2, .ap-report h3 {
  font-family: 'IBM Plex Sans Arabic', 'Poppins', Tahoma, sans-serif; color: var(--deep); margin-top: 1.5em;
}
.ap-report h1:first-child, .ap-report h2:first-child, .ap-report h3:first-child { margin-top: 0; }
.ap-report table { width: 100%; border-collapse: collapse; margin: 1rem 0; background: #fff; }
.ap-report th { background: #E4EEEB; font-weight: 600; }
.ap-report th, .ap-report td { border: 1px solid var(--line); padding: .55rem .8rem; }

.ap-foot { margin-top: 2.5rem; text-align: center; color: var(--muted); font-size: .82rem; }

/* ---------- Native widgets ---------- */
.stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] > button {
  border-radius: 12px; font-weight: 500; padding: .6rem 1rem; border: 1px solid var(--line);
}
[data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"] {
  background: var(--forest); border-color: var(--forest); color: #fff;
}
[data-testid="stBaseButton-primary"]:hover, [data-testid="stBaseButton-primaryFormSubmit"]:hover {
  background: var(--deep); border-color: var(--deep); color: #fff;
}
[data-testid="stBaseButton-primary"] *, [data-testid="stBaseButton-primaryFormSubmit"] *,
[data-testid="stBaseButton-primary"] p, [data-testid="stBaseButton-primaryFormSubmit"] p {
  color: #FFFFFF !important;
}
[data-testid="stBaseButton-primary"]:disabled, [data-testid="stBaseButton-primaryFormSubmit"]:disabled {
  background: var(--forest); opacity: .55;
}
[data-testid="stBaseButton-secondary"] *, [data-testid="stBaseButton-secondary"] p {
  color: var(--deep) !important;
}
[data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="select"] > div {
  border-radius: 12px; border-color: transparent;
}
[data-testid="stMetric"] { background: var(--tint); border-radius: 16px; padding: .9rem 1.1rem; }
[data-testid="stAlert"] { border-radius: 14px; }
[data-testid="stExpander"] { border-radius: 14px; background: var(--tint); border-color: transparent; }
[data-testid="stProgress"] > div > div > div > div { background-color: var(--gold); }
:focus-visible { outline: 2px solid var(--gold); outline-offset: 2px; }

/* Keep widgets light when the visitor's browser is in dark mode and no theme is forced */
:root, .stApp { color-scheme: light; }
@media (prefers-color-scheme: dark) {
  [data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="textarea"],
  [data-baseweb="select"] > div { background: #EEF4F2 !important; border-color: transparent !important; }
  input, textarea { color: #2C4540 !important; -webkit-text-fill-color: #2C4540 !important; }
  input::placeholder, textarea::placeholder { color: #8DA19D !important; -webkit-text-fill-color: #8DA19D !important; opacity: 1; }
  [data-baseweb="select"] * { color: #2C4540 !important; }
  [data-testid="stBaseButton-secondary"], .stDownloadButton button { background: #FFFFFF !important; border-color: #E3ECEA !important; }
  [data-testid="stAlert"] { background: #EEF4F2 !important; }
  [data-testid="stAlert"] * { color: #2C4540 !important; }
  [data-testid="stExpander"], [data-testid="stExpander"] details { background: #F1F6F4 !important; }
  [data-testid="stExpander"] * { color: #2C4540 !important; }
}

@media (max-width: 760px) {
  .kpi-row { grid-template-columns: 1fr; }
  [class*="st-key-panel"] { padding: 1.2rem 1.1rem 1.4rem; }
}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)


# --------------------------------------------------
# 2. UI Helpers
# --------------------------------------------------

def esc(value):
    return html.escape(str(value))


def section(number, title, description):
    st.html(
        f"""
        <div class="ap-sec">
          <div class="ap-sec-n">{number}</div>
          <div>
            <div class="ap-sec-t">{esc(title)}</div>
            <div class="ap-sec-d">{esc(description)}</div>
          </div>
        </div>
        """
    )


NAV_ICONS = {
    "Choose apps": '<svg viewBox="0 0 24 24"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg>',
    "Collect reviews": '<svg viewBox="0 0 24 24"><path d="M12 3v12"/><path d="M7 11l5 5 5-5"/><path d="M4 20h16"/></svg>',
    "Compare models": '<svg viewBox="0 0 24 24"><path d="M4 20V10"/><path d="M10 20V4"/><path d="M16 20v-7"/><path d="M22 20H2"/></svg>',
    "Executive report": '<svg viewBox="0 0 24 24"><path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5"/><path d="M9 13h7"/><path d="M9 17h7"/></svg>',
}

SIDEBAR_DECO = """
<svg class="sb-deco" viewBox="0 0 260 120" fill="none" aria-hidden="true">
  <defs>
    <pattern id="dots" width="9" height="9" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1.6" fill="rgba(255,255,255,0.22)"/>
    </pattern>
  </defs>
  <rect x="20" y="8" width="220" height="104" rx="10" fill="url(#dots)"/>
  <path d="M40 90 Q90 8 150 60" stroke="#D4A81E" stroke-width="2" stroke-linecap="round"/>
  <path d="M90 100 Q150 20 215 52" stroke="#D4A81E" stroke-width="2" stroke-linecap="round"/>
  <circle cx="40" cy="90" r="3.5" fill="#D4A81E"/>
  <circle cx="150" cy="60" r="3.5" fill="#D4A81E"/>
  <circle cx="215" cy="52" r="3.5" fill="#D4A81E"/>
</svg>
"""


def avatar_html(app, css_class):
    icon = app.get("icon")
    if icon:
        return f'<div class="{css_class}"><img src="{esc(icon)}" alt=""></div>'
    initial = esc((app.get("title") or "?")[:1].upper())
    return f'<div class="{css_class}">{initial}</div>'


def render_sidebar(flags):
    primary = st.session_state["primary_app"]
    competitors = st.session_state["competitor_apps"]

    if primary:
        avatar = avatar_html(primary, "sb-avatar")
        name = esc(primary["title"])
        sub = esc(primary["developer"])
    else:
        avatar = '<div class="sb-avatar">AP</div>'
        name = "AppPulse"
        sub = "Review intelligence"

    current = next((i for i, done in enumerate(flags) if not done), None)
    nav_items = []
    for i, label in enumerate(NAV_ICONS):
        state_class = "current" if i == current else ""
        state_mark = "✓" if flags[i] else ""
        nav_items.append(
            f'<div class="sb-item {state_class}">{NAV_ICONS[label]}'
            f'<span>{label}</span><span class="sb-state">{state_mark}</span></div>'
        )

    faces = ""
    tracked = ([primary] if primary else []) + competitors
    for app in tracked[:4]:
        faces += avatar_html(app, "sb-face")
    if len(tracked) > 4:
        faces += f'<div class="sb-face sb-more">+{len(tracked) - 4}</div>'

    apps_block = ""
    if tracked:
        apps_block = (
            '<div class="sb-apps"><div class="sb-apps-title">Apps in analysis</div>'
            f'<div class="sb-faces">{faces}</div></div>'
        )

    with st.sidebar:
        st.html(
            f"""
            <div class="sb-profile">
              {avatar}
              <div class="sb-name">{name}</div>
              <div class="sb-sub">{sub}</div>
            </div>
            <div class="sb-nav">{''.join(nav_items)}</div>
            {apps_block}
            {SIDEBAR_DECO}
            """
        )


KPI_CONTOURS = """
<svg class="kpi-deco" viewBox="0 0 240 118" preserveAspectRatio="xMaxYMid slice" fill="none" aria-hidden="true">
  <g stroke="rgba(255,255,255,0.5)" stroke-width="1.4">
    <path d="M0 40 C50 8 90 74 140 42 S210 12 240 38"/>
    <path d="M0 62 C50 30 90 96 140 64 S210 34 240 60"/>
    <path d="M0 84 C50 52 90 118 140 86 S210 56 240 82"/>
  </g>
</svg>
"""

KPI_ECG = """
<svg class="kpi-deco" viewBox="0 0 240 118" preserveAspectRatio="xMaxYMid slice" fill="none"
     stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
  <path d="M0 64 H240" stroke="rgba(255,255,255,0.16)"/>
  <path class="ecg" pathLength="1" d="M0 64 H70 L84 64 L96 40 L110 90 L122 64 H150 L164 64 L176 22 L192 104 L206 64 H240"/>
</svg>
"""

KPI_MAP = """
<svg class="kpi-deco" viewBox="0 0 240 118" preserveAspectRatio="xMaxYMid slice" fill="none" aria-hidden="true">
  <defs>
    <pattern id="kdots" width="9" height="9" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1.5" fill="rgba(255,255,255,0.22)"/>
    </pattern>
  </defs>
  <rect x="20" y="14" width="210" height="90" rx="8" fill="url(#kdots)"/>
  <path d="M50 88 Q100 10 150 56" stroke="#D4A81E" stroke-width="2" stroke-linecap="round"/>
  <path d="M96 94 Q160 20 208 48" stroke="#D4A81E" stroke-width="2" stroke-linecap="round"/>
  <circle cx="50" cy="88" r="3.2" fill="#D4A81E"/>
  <circle cx="150" cy="56" r="3.2" fill="#D4A81E"/>
  <circle cx="208" cy="48" r="3.2" fill="#D4A81E"/>
</svg>
"""


def render_kpis():
    df = st.session_state["collected_reviews_df"]
    primary = st.session_state["primary_app"]
    competitors = st.session_state["competitor_apps"]

    review_total = 0 if df is None else len(df)

    rate_text = "—"
    rate_sub = "Collect reviews to compare"

    if df is not None and primary:
        try:
            summary = create_competitor_summary(df)
            own = summary[summary["app_name"] == primary["title"]]
            others = summary[summary["app_name"] != primary["title"]]
            if not own.empty:
                rate_text = f"{float(own['critical_review_rate'].iloc[0]):.1f}%"
                if not others.empty:
                    rate_sub = (
                        f"Competitors average "
                        f"{float(others['critical_review_rate'].mean()):.1f}%"
                    )
                else:
                    rate_sub = "Share of critical reviews"
        except Exception:
            pass

    primary_name = esc(primary["title"]) if primary else "No app selected"
    apps_total = len(competitors) + (1 if primary else 0)
    apps_label = f"{apps_total} app analyzed" if apps_total == 1 else f"{apps_total} apps analyzed"

    st.html(
        f"""
        <div class="kpi-row">
          <div class="kpi gold">
            {KPI_CONTOURS}
            <div class="kpi-lab">Reviews collected</div>
            <div class="kpi-val">{review_total:,}</div>
            <div class="kpi-sub">{apps_label}</div>
          </div>
          <div class="kpi">
            {KPI_ECG}
            <div class="kpi-lab">Your app critical rate</div>
            <div class="kpi-val">{rate_text}</div>
            <div class="kpi-sub">{rate_sub}</div>
          </div>
          <div class="kpi">
            {KPI_MAP}
            <div class="kpi-lab">Competitors tracked</div>
            <div class="kpi-val">{len(competitors)} / 4</div>
            <div class="kpi-sub">{primary_name}</div>
          </div>
        </div>
        """
    )


def app_header(app, icon_width, show_stats=False):
    image_col, info_col = st.columns([1, 3])

    with image_col:
        if app.get("icon"):
            st.image(app["icon"], width=icon_width)
        else:
            st.write("📱")

    with info_col:
        st.markdown(f"**{app.get('title') or 'Unknown Application'}**")
        st.caption(app.get("developer") or "Unknown Developer")
        if show_stats:
            st.caption(f"Category: {app.get('genre') or 'Unknown'}")
            st.caption(f"Rating: {app.get('score') or 'N/A'} / 5")
            st.caption(f"Installs: {app.get('installs') or 'N/A'}")
        else:
            st.caption(f"Rating: {app.get('score') or 'N/A'} / 5")


def format_option(results_list):
    def formatter(index):
        app = results_list[index]
        title = app.get("title") or "Unknown Application"
        developer = app.get("developer") or "Unknown Developer"
        score = app.get("score")
        rating = (
            f"{score:.2f}/5"
            if isinstance(score, (int, float))
            else "No rating"
        )
        return f"{title}  ·  {developer}  ·  {rating}"

    return formatter


def ranked_bar_chart(df, value_col, label, primary_name, fmt, suffix="", domain=None):
    data = df[["app_name", value_col]].copy()
    data["role"] = data["app_name"].apply(
        lambda name: "Your app" if name == primary_name else "Competitor"
    )

    x_scale = alt.Scale(domain=domain) if domain else alt.Scale(zero=True)

    base = alt.Chart(data).encode(
        y=alt.Y(
            "app_name:N",
            sort="-x",
            title=None,
            axis=alt.Axis(
                labelLimit=240, labelFontSize=12, labelColor=DEEP,
                ticks=False, domain=False,
            ),
        ),
        x=alt.X(
            f"{value_col}:Q",
            title=None,
            scale=x_scale,
            axis=alt.Axis(
                grid=True, gridColor=GRID, gridDash=[3, 3], domain=False,
                ticks=False, labelColor=MUTED,
            ),
        ),
    )

    bars = base.mark_bar(cornerRadiusEnd=8, size=16).encode(
        color=alt.Color(
            "role:N",
            scale=alt.Scale(
                domain=["Your app", "Competitor"],
                range=[GOLD, FOREST],
            ),
            legend=None,
        ),
        tooltip=[
            alt.Tooltip("app_name:N", title="App"),
            alt.Tooltip(f"{value_col}:Q", title=label, format=fmt),
        ],
    )

    labels = (
        base.transform_calculate(
            lbl=f"format(datum['{value_col}'], '{fmt}') + '{suffix}'"
        )
        .mark_text(align="left", dx=8, fontSize=12, fontWeight=600, color=DEEP)
        .encode(text="lbl:N")
    )

    return (
        (bars + labels)
        .properties(
            height=max(120, 46 * len(data)),
            padding={"left": 0, "right": 56, "top": 4, "bottom": 4},
        )
        .configure_view(stroke=None)
    )


def share_donut(counts_df):
    base = alt.Chart(counts_df).encode(
        theta=alt.Theta("Collected Reviews:Q", stack=True),
        color=alt.Color(
            "Application:N",
            scale=alt.Scale(range=PALETTE),
            legend=alt.Legend(
                orient="bottom", title=None, labelLimit=220,
                labelFontSize=12, labelColor=DEEP, symbolType="circle",
                columns=1,
            ),
        ),
        tooltip=[
            alt.Tooltip("Application:N"),
            alt.Tooltip("Collected Reviews:Q", title="Reviews"),
        ],
    )

    return (
        base.mark_arc(innerRadius=58, outerRadius=98, cornerRadius=5, padAngle=0.02)
        .properties(height=300)
        .configure_view(stroke=None)
    )


def hourly_profile_chart(df, primary_name):
    data = df[["app_name", "review_hour", "is_critical"]].copy()
    data["review_hour"] = pd.to_numeric(data["review_hour"], errors="coerce")
    data["is_critical"] = pd.to_numeric(data["is_critical"], errors="coerce")
    data = data.dropna()

    if data.empty:
        return None

    data["bucket"] = (data["review_hour"] // 3 * 3).astype(int).clip(0, 21)
    data["series"] = data["app_name"].apply(
        lambda name: "Your app" if name == primary_name else "Competitors"
    )

    profile = (
        data.groupby(["bucket", "series"])["is_critical"]
        .mean()
        .mul(100)
        .reset_index(name="rate")
    )
    profile["slot"] = profile["bucket"].apply(lambda hour: f"{int(hour):02d}:00")

    slots = [f"{hour:02d}:00" for hour in range(0, 24, 3)]

    def fade(color):
        return alt.Gradient(
            gradient="linear",
            stops=[
                alt.GradientStop(color="rgba(255,255,255,0)", offset=0),
                alt.GradientStop(color=color, offset=1),
            ],
            x1=1, x2=1, y1=1, y2=0,
        )

    base = alt.Chart(profile).encode(
        x=alt.X(
            "slot:N", sort=slots, title=None,
            axis=alt.Axis(labelAngle=0, ticks=False, domain=False, labelColor=MUTED),
        ),
        y=alt.Y(
            "rate:Q", title=None,
            axis=alt.Axis(
                grid=True, gridColor=GRID, gridDash=[3, 3],
                domain=False, ticks=False, labelColor=MUTED, format=".0f",
            ),
        ),
    )

    area_you = (
        base.transform_filter(alt.datum.series == "Your app")
        .mark_area(interpolate="monotone", color=fade("rgba(212,168,30,0.32)"))
    )
    area_comp = (
        base.transform_filter(alt.datum.series == "Competitors")
        .mark_area(interpolate="monotone", color=fade("rgba(62,90,85,0.22)"))
    )

    colors = alt.Color(
        "series:N",
        scale=alt.Scale(domain=["Your app", "Competitors"], range=[GOLD, FOREST]),
        legend=alt.Legend(
            orient="top", title=None, labelFontSize=12,
            labelColor=DEEP, symbolType="circle",
        ),
    )

    lines = base.mark_line(interpolate="monotone", strokeWidth=2.5).encode(color=colors)

    points = base.mark_circle(size=70, opacity=1).encode(
        color=colors,
        tooltip=[
            alt.Tooltip("series:N", title="Group"),
            alt.Tooltip("slot:N", title="Time of day"),
            alt.Tooltip("rate:Q", title="Critical rate (%)", format=".1f"),
        ],
    )

    return (
        (area_comp + area_you + lines + points)
        .properties(height=270)
        .configure_view(stroke=None)
    )


def confusion_heatmap(matrix):
    names = ["Non-critical", "Critical"]
    rows = [
        {
            "Actual": names[i],
            "Predicted": names[j],
            "Count": int(matrix[i][j]),
        }
        for i in range(2)
        for j in range(2)
    ]
    data = pd.DataFrame(rows)
    peak = max(int(data["Count"].max()), 1)

    base = alt.Chart(data).encode(
        x=alt.X(
            "Predicted:N", sort=names, title="Predicted",
            axis=alt.Axis(labelAngle=0, ticks=False, domain=False, labelColor=DEEP, labelPadding=8, titlePadding=10),
        ),
        y=alt.Y(
            "Actual:N", sort=names, title="Actual",
            axis=alt.Axis(ticks=False, domain=False, labelColor=DEEP, labelPadding=12, titlePadding=10),
        ),
    )

    cells = base.mark_rect(cornerRadius=8, stroke="#FFFFFF", strokeWidth=3).encode(
        color=alt.Color(
            "Count:Q",
            scale=alt.Scale(domain=[0, peak], range=["#EAF1EF", FOREST]),
            legend=None,
        ),
        tooltip=["Actual:N", "Predicted:N", "Count:Q"],
    )

    text = base.mark_text(fontSize=20, fontWeight=600).encode(
        text="Count:Q",
        color=alt.condition(
            alt.datum.Count > peak * 0.5,
            alt.value("#FFFFFF"),
            alt.value(DEEP),
        ),
    )

    return (cells + text).properties(height=210).configure_view(stroke=None)


# --------------------------------------------------
# 3. Initialize Session State
# --------------------------------------------------

SESSION_DEFAULTS = {
    "search_results": [],
    "primary_app": None,
    "competitor_search_results": [],
    "competitor_apps": [],
    "primary_review_count": 100,
    "collected_reviews_df": None,
    "collection_errors": [],
    "collection_config": None,
    "model_benchmark_results": None,
    "executive_report": None,
}

for state_key, default_value in SESSION_DEFAULTS.items():
    if state_key not in st.session_state:
        st.session_state[state_key] = default_value


# --------------------------------------------------
# 4. Page Header
# --------------------------------------------------

st.html(
    """
    <div class="ap-page-title">Mobile app review intelligence</div>
    <div class="ap-page-sub">
      Compare Google Play reviews across competitors, flag the complaints that
      need attention, and generate an executive brief in Arabic.
    </div>
    """
)

# Filled at the end of the script so it always reflects the latest state
kpi_slot = st.container()


# ==================================================
# STEP 1: CHOOSE APPS
# ==================================================

with st.container(key="panel_choose"):

    section(
        1,
        "Choose your apps",
        "Pick the app you want to analyze, then add 2 to 4 competitors to compare it against.",
    )

    primary_col, competitor_col = st.columns(2, gap="large")

    # ----------------------------------------------
    # Left column: primary application
    # ----------------------------------------------

    with primary_col:

        st.markdown("#### Your app")

        query = st.text_input(
            "Search for your application",
            placeholder="Example: WhatsApp, Telegram, Talabat...",
            key="primary_query",
        )

        if st.button(
            "Search Google Play",
            type="primary",
            key="search_primary_button",
            width="stretch",
        ):

            if not query.strip():

                st.warning("Enter an application name to search.")

            else:

                try:
                    with st.spinner("Searching Google Play..."):

                        results = search_apps(
                            query=query,
                            lang="en",
                            country="us",
                            limit=10,
                        )

                    st.session_state["search_results"] = results

                    st.session_state.pop(
                        "selected_app_index",
                        None,
                    )

                    if results:
                        st.success(
                            f"Found {len(results)} applications."
                        )
                    else:
                        st.info("No applications found. Try a different name.")

                except Exception as error:

                    st.error("The search did not complete. Check your connection and try again.")

                    with st.expander("Technical details"):
                        st.code(f"{type(error).__name__}: {error}")

        results = st.session_state["search_results"]

        if results:

            selected_index = st.selectbox(
                "Choose your primary application",
                options=list(range(len(results))),
                format_func=format_option(results),
                key="selected_app_index",
            )

            selected_app = results[selected_index]

            selected_app_id = selected_app.get("appId")

            primary_changed = (
                st.session_state["primary_app"] is None
                or st.session_state["primary_app"]["app_id"]
                != selected_app_id
            )

            if primary_changed:

                st.session_state["primary_review_count"] = 100

                st.session_state["competitor_apps"] = []

                st.session_state["competitor_search_results"] = []

                st.session_state.pop(
                    "selected_competitor_index",
                    None,
                )

            st.session_state["primary_app"] = {
                "app_id": selected_app_id,
                "title": selected_app.get("title") or "Unknown Application",
                "developer": selected_app.get("developer") or "Unknown Developer",
                "icon": selected_app.get("icon"),
                "score": selected_app.get("score"),
                "genre": selected_app.get("genre"),
                "installs": selected_app.get("installs"),
                "review_count": st.session_state["primary_review_count"],
            }

        primary_app = st.session_state["primary_app"]

        if primary_app:

            with st.container(key="card_primary"):

                app_header(primary_app, icon_width=90, show_stats=True)

                st.caption("Application ID")

                st.code(primary_app["app_id"])

                primary_review_count = st.number_input(
                    "Number of reviews",
                    min_value=1,
                    step=10,
                    key="primary_review_count",
                )

                primary_app["review_count"] = primary_review_count

        else:

            st.info("Search for your app, then choose it from the list.")

    # ----------------------------------------------
    # Right column: competitor search
    # ----------------------------------------------

    with competitor_col:

        st.markdown("#### Competitors")

        competitor_query = st.text_input(
            "Search for competitor applications",
            placeholder="Example: Wolt, Uber Eats, DoorDash...",
            key="competitor_query",
        )

        if st.button(
            "Search competitors",
            key="search_competitors_button",
            width="stretch",
        ):

            if not competitor_query.strip():

                st.warning("Enter a competitor name to search.")

            else:

                try:
                    with st.spinner("Searching Google Play..."):

                        competitor_results = search_apps(
                            query=competitor_query,
                            lang="en",
                            country="us",
                            limit=10,
                        )

                    st.session_state["competitor_search_results"] = (
                        competitor_results
                    )

                    st.session_state.pop(
                        "selected_competitor_index",
                        None,
                    )

                    if competitor_results:
                        st.success(
                            f"Found {len(competitor_results)} applications."
                        )
                    else:
                        st.info("No competitors found. Try a different name.")

                except Exception as error:

                    st.error("The competitor search did not complete. Check your connection and try again.")

                    with st.expander("Technical details"):
                        st.code(f"{type(error).__name__}: {error}")

        competitor_results = st.session_state[
            "competitor_search_results"
        ]

        if competitor_results:

            selected_competitor_index = st.selectbox(
                "Choose a competitor",
                options=list(range(len(competitor_results))),
                format_func=format_option(competitor_results),
                key="selected_competitor_index",
            )

            selected_competitor = competitor_results[
                selected_competitor_index
            ]

            with st.container(key="card_competitor_preview"):

                app_header(selected_competitor, icon_width=80)

                st.caption("Application ID")

                st.code(selected_competitor.get("appId", "N/A"))

            if st.button(
                "Add competitor",
                key="add_competitor_button",
                width="stretch",
            ):

                competitor_app_id = selected_competitor.get("appId")

                if st.session_state["primary_app"] is None:

                    st.warning("Choose your primary application first.")

                elif not competitor_app_id:

                    st.warning("This application has no valid App ID.")

                elif competitor_app_id == st.session_state[
                    "primary_app"
                ]["app_id"]:

                    st.warning(
                        "Your primary application can't be its own competitor."
                    )

                elif any(
                    app["app_id"] == competitor_app_id
                    for app in st.session_state["competitor_apps"]
                ):

                    st.warning("This competitor is already added.")

                elif len(st.session_state["competitor_apps"]) >= 4:

                    st.warning("You can add up to 4 competitors.")

                else:

                    st.session_state["competitor_apps"].append(
                        {
                            "app_id": competitor_app_id,
                            "title": selected_competitor.get("title"),
                            "developer": selected_competitor.get("developer"),
                            "icon": selected_competitor.get("icon"),
                            "score": selected_competitor.get("score"),
                            "genre": selected_competitor.get("genre"),
                            "review_count": 100,
                        }
                    )

                    st.success("Competitor added.")

        else:

            st.info("Search for an app to add it as a competitor.")

    # ----------------------------------------------
    # Selected competitors
    # ----------------------------------------------

    st.markdown("### Selected competitors")

    competitors = st.session_state["competitor_apps"]

    if competitors:

        competitor_columns = st.columns(2, gap="medium")

        for index, competitor in enumerate(competitors):

            with competitor_columns[index % 2]:

                with st.container(key=f"card_competitor_{index}"):

                    app_id = competitor["app_id"]

                    review_widget_key = (
                        f"competitor_review_count_{app_id}"
                    )

                    if review_widget_key not in st.session_state:

                        st.session_state[review_widget_key] = (
                            competitor["review_count"]
                        )

                    header_col, remove_col = st.columns([4, 1])

                    with header_col:

                        st.markdown(f"**{competitor['title']}**")

                    with remove_col:

                        remove_clicked = st.button(
                            "Remove",
                            key=f"remove_competitor_{app_id}",
                            help="Remove this competitor",
                        )

                    if remove_clicked:

                        st.session_state["competitor_apps"] = [
                            app
                            for app in st.session_state["competitor_apps"]
                            if app["app_id"] != app_id
                        ]

                        st.session_state.pop(
                            review_widget_key,
                            None,
                        )

                        st.rerun()

                    image_col, info_col = st.columns([1, 3])

                    with image_col:

                        if competitor.get("icon"):

                            st.image(
                                competitor["icon"],
                                width=65,
                            )

                        else:

                            st.write("📱")

                    with info_col:

                        st.caption(competitor["developer"])

                        st.caption(f"App ID: {app_id}")

                    competitor_review_count = st.number_input(
                        "Number of reviews",
                        min_value=1,
                        step=10,
                        key=review_widget_key,
                    )

                    competitor["review_count"] = competitor_review_count

        st.write("")

        total_reviews = (
            st.session_state["primary_app"]["review_count"]
            + sum(
                app["review_count"]
                for app in st.session_state["competitor_apps"]
            )
            if st.session_state["primary_app"]
            else 0
        )

        summary_col1, summary_col2 = st.columns(2)

        summary_col1.metric(
            "Selected competitors",
            f"{len(competitors)} / 4",
        )

        summary_col2.metric(
            "Total requested reviews",
            total_reviews,
        )

    else:

        st.info("No competitors yet. Add at least 2 to continue.")

    if len(st.session_state["competitor_apps"]) < 2:

        st.warning(
            "Add at least 2 competitors to continue."
        )


# ==================================================
# STEP 2: COLLECT REVIEWS
# ==================================================

with st.container(key="panel_collect"):

    section(
        2,
        "Collect reviews",
        "Download recent reviews for every selected app and prepare them for analysis.",
    )

    primary_app = st.session_state["primary_app"]

    selected_competitors = st.session_state["competitor_apps"]

    can_collect = (
        primary_app is not None
        and 2 <= len(selected_competitors) <= 4
    )

    current_collection_config = None

    if can_collect:

        current_collection_config = tuple(
            [
                (
                    primary_app["app_id"],
                    primary_app["review_count"],
                )
            ]
            + [
                (
                    app["app_id"],
                    app["review_count"],
                )
                for app in selected_competitors
            ]
        )

    # Clear old results when application selections or counts change

    if (
        st.session_state["collection_config"]
        != current_collection_config
    ):

        st.session_state["collected_reviews_df"] = None
        st.session_state["collection_errors"] = []
        st.session_state["model_benchmark_results"] = None
        st.session_state["executive_report"] = None

        st.session_state["collection_config"] = (
            current_collection_config
        )

    if not can_collect:

        st.info(
            "Choose one primary application and 2 to 4 competitors "
            "to enable review collection."
        )

    if st.button(
        "Collect reviews",
        type="primary",
        width="stretch",
        disabled=not can_collect,
        key="collect_reviews_button",
    ):
        st.session_state["collected_reviews_df"] = None
        st.session_state["collection_errors"] = []
        st.session_state["model_benchmark_results"] = None
        st.session_state["executive_report"] = None

        apps_to_collect = [
            primary_app,
            *selected_competitors,
        ]

        review_frames = []
        collection_errors = []

        progress_bar = st.progress(
            0,
            text="Preparing review collection...",
        )

        for index, app in enumerate(apps_to_collect, start=1):

            app_name = app["title"]

            try:

                with st.spinner(
                    f"Collecting reviews for {app_name}..."
                ):

                    reviews_data = fetch_reviews(
                        app_id=app["app_id"],
                        lang="en",
                        country="us",
                        count=app["review_count"],
                    )

                if not reviews_data:

                    collection_errors.append(
                        f"{app_name}: No reviews were returned."
                    )

                else:

                    app_reviews_df = create_reviews_dataframe(
                        reviews_data,
                        app_name,
                    )

                    review_frames.append(app_reviews_df)

            except Exception as error:

                collection_errors.append(
                    f"{app_name}: {type(error).__name__}: {error}"
                )

            progress_bar.progress(
                index / len(apps_to_collect),
                text=f"Processed {app_name}",
            )

        if review_frames:

            review_frames_for_concat = [
                frame.dropna(axis=1, how="all")
                for frame in review_frames
            ]

            combined_reviews_df = pd.concat(
                review_frames_for_concat,
                ignore_index=True,
            )

            cleaned_reviews_df = clean_reviews_dataframe(
                combined_reviews_df
            )

            featured_reviews_df = add_comment_length(
                cleaned_reviews_df
            )

            featured_reviews_df = add_exclamation_count(
                featured_reviews_df
            )

            featured_reviews_df = add_critical_keyword_count(
                featured_reviews_df
            )

            featured_reviews_df = add_review_hour(
                featured_reviews_df
            )

            featured_reviews_df = add_critical_label(
                featured_reviews_df
            )

            st.session_state["collected_reviews_df"] = (
                featured_reviews_df
            )

            st.session_state["collection_errors"] = (
                collection_errors
            )

        else:

            st.session_state["collected_reviews_df"] = None

            st.session_state["collection_errors"] = (
                collection_errors
            )

        progress_bar.empty()

    # ----------------------------------------------
    # Collection results
    # ----------------------------------------------

    collected_reviews_df = st.session_state[
        "collected_reviews_df"
    ]

    if collected_reviews_df is not None:

        st.success(
            f"Collected {len(collected_reviews_df)} reviews."
        )

        actual_review_counts = (
            collected_reviews_df["app_name"]
            .value_counts()
            .rename_axis("Application")
            .reset_index(name="Collected Reviews")
        )

        count_col, preview_col = st.columns([1, 2], gap="large")

        with count_col:

            st.markdown("#### Reviews per app")

            st.dataframe(
                actual_review_counts,
                width="stretch",
                hide_index=True,
            )

        with preview_col:

            st.markdown("#### Cleaned data")

            with st.expander("Preview cleaned reviews", expanded=False):
                st.dataframe(
                    collected_reviews_df[
                        [
                            "app_name",
                            "content",
                            "content_clean",
                            "comment_length",
                            "exclamation_count",
                            "thumbsUpCount",
                            "critical_keyword_count",
                            "review_hour",
                            "score",
                            "is_critical",
                        ]
                    ],
                    width="stretch",
                    hide_index=True,
                )

    for error in st.session_state["collection_errors"]:

        st.warning(error)


# --------------------------------------------------
# Competitor dashboard
# --------------------------------------------------

with st.container(key="panel_dashboard"):

    st.html(
        """
        <div class="ap-sec">
          <div>
            <div class="ap-sec-t">Competitor dashboard</div>
            <div class="ap-sec-d">Overview of the reviews you just collected</div>
          </div>
        </div>
        """
    )

    collected_reviews_df = st.session_state["collected_reviews_df"]

    if collected_reviews_df is None:

        st.info(
            "Collect reviews to see how your app compares."
        )

    else:

        try:

            competitor_summary_df = create_competitor_summary(
                collected_reviews_df
            )

            primary_name = (
                st.session_state["primary_app"]["title"]
                if st.session_state["primary_app"]
                else None
            )

            # --------------------------------------
            # Headline insight
            # --------------------------------------

            own_row = competitor_summary_df[
                competitor_summary_df["app_name"] == primary_name
            ]
            other_rows = competitor_summary_df[
                competitor_summary_df["app_name"] != primary_name
            ]

            if not own_row.empty and not other_rows.empty:

                own_rate = float(own_row["critical_review_rate"].iloc[0])
                other_rate = float(other_rows["critical_review_rate"].mean())
                gap = own_rate - other_rate

                if abs(gap) < 0.5:
                    tone = ""
                    message = (
                        f"{esc(primary_name)} is in line with its competitors: "
                        f"{own_rate:.1f}% critical reviews against a "
                        f"{other_rate:.1f}% competitor average."
                    )
                elif gap > 0:
                    tone = "bad"
                    message = (
                        f"{esc(primary_name)} receives {gap:.1f} points more critical "
                        f"reviews than the competitor average "
                        f"({own_rate:.1f}% vs {other_rate:.1f}%)."
                    )
                else:
                    tone = "good"
                    message = (
                        f"{esc(primary_name)} receives {abs(gap):.1f} points fewer critical "
                        f"reviews than the competitor average "
                        f"({own_rate:.1f}% vs {other_rate:.1f}%)."
                    )

                st.html(f'<div class="ap-insight {tone}">{message}</div>')

            # --------------------------------------
            # Performance cards
            # --------------------------------------

            for start_index in range(
                0,
                len(competitor_summary_df),
                3,
            ):

                metric_columns = st.columns(3)

                current_apps = competitor_summary_df.iloc[
                    start_index:start_index + 3
                ]

                for metric_column, (_, app_row) in zip(
                    metric_columns,
                    current_apps.iterrows(),
                ):

                    is_primary = app_row["app_name"] == primary_name
                    rate = float(app_row["critical_review_rate"])
                    bar_width = max(0.0, min(rate, 100.0))

                    with metric_column:

                        st.html(
                            f"""
                            <div class="ap-card {'primary' if is_primary else ''}">
                              <div class="ap-card-name">
                                <span>{esc(app_row['app_name'])}</span>
                                {'<span class="ap-tag">Your app</span>' if is_primary else ''}
                              </div>
                              <div class="ap-lab">Average rating</div>
                              <div class="ap-big">{app_row['average_rating']:.2f} / 5</div>
                              <div class="ap-gap"></div>
                              <div class="ap-lab">Critical review rate</div>
                              <div class="ap-big">{rate:.1f}%</div>
                              <div class="ap-bar"><i style="width:{bar_width:.1f}%"></i></div>
                              <div class="ap-lab">{int(app_row['review_count'])} reviews analyzed</div>
                            </div>
                            """
                        )

                st.write("")

            # --------------------------------------
            # Comparison charts
            # --------------------------------------

            rating_col, critical_col, share_col = st.columns(
                [1.15, 1.15, 1], gap="large"
            )

            with rating_col:

                st.markdown("#### Average rating")

                st.altair_chart(
                    ranked_bar_chart(
                        competitor_summary_df,
                        "average_rating",
                        "Average rating",
                        primary_name,
                        fmt=".2f",
                        domain=[0, 5],
                    ),
                    width="stretch",
                    theme=None,
                )

            with critical_col:

                st.markdown("#### Critical review rate")

                st.altair_chart(
                    ranked_bar_chart(
                        competitor_summary_df,
                        "critical_review_rate",
                        "Critical review rate (%)",
                        primary_name,
                        fmt=".1f",
                        suffix="%",
                    ),
                    width="stretch",
                    theme=None,
                )

            with share_col:

                st.markdown("#### Reviews share")

                share_counts = (
                    collected_reviews_df["app_name"]
                    .value_counts()
                    .rename_axis("Application")
                    .reset_index(name="Collected Reviews")
                )

                st.altair_chart(
                    share_donut(share_counts),
                    width="stretch",
                    theme=None,
                )

            # --------------------------------------
            # Critical rate across the day
            # --------------------------------------

            try:

                hourly_chart = hourly_profile_chart(
                    collected_reviews_df,
                    primary_name,
                )

            except Exception:

                hourly_chart = None

            if hourly_chart is not None:

                st.markdown("#### Critical review rate through the day")

                st.caption(
                    "Share of critical reviews by time of day, "
                    "your app against the combined competitors."
                )

                st.altair_chart(
                    hourly_chart,
                    width="stretch",
                    theme=None,
                )

        except ValueError as error:

            st.warning(str(error))


# ==================================================
# STEP 3: COMPARE MODELS
# ==================================================

with st.container(key="panel_models"):

    section(
        3,
        "Compare models",
        "Train classifiers that detect critical reviews and keep the one with the best recall.",
    )

    collected_reviews_df = st.session_state[
        "collected_reviews_df"
    ]

    if collected_reviews_df is None:

        st.info(
            "Collect reviews before training the models."
        )

    else:

        if st.button(
            "Train and compare models",
            type="primary",
            width="stretch",
            key="train_models_button",
        ):
            st.session_state["model_benchmark_results"] = None
            try:

                with st.spinner(
                    "Training and evaluating classification models..."
                ):

                    results = benchmark_models(
                        collected_reviews_df
                    )

                st.session_state["model_benchmark_results"] = results

                st.success("Model benchmarking completed.")

            except ValueError as error:

                st.warning(str(error))

            except Exception as error:

                st.error("Model benchmarking did not complete.")

                with st.expander("Technical details"):
                    st.code(f"{type(error).__name__}: {error}")

        benchmark_results = st.session_state[
            "model_benchmark_results"
        ]

        if benchmark_results is not None:

            best_name = benchmark_results["best_model_name"]

            winner_col1, winner_col2 = st.columns(2)

            winner_col1.metric(
                "Best model",
                best_name,
            )

            winner_col2.metric(
                "Best recall",
                f"{benchmark_results['best_recall']:.2%}",
            )

            st.markdown("### Model comparison")

            comparison_rows = []

            for model_name, metrics in benchmark_results[
                "model_results"
            ].items():

                comparison_rows.append({
                    "Model": model_name,
                    "Accuracy": metrics["accuracy"] * 100,
                    "Precision": metrics["precision"] * 100,
                    "Recall": metrics["recall"] * 100,
                    "Selected": "✓" if model_name == best_name else "",
                })

            comparison_df = pd.DataFrame(comparison_rows)

            def progress_column(column):
                options = dict(min_value=0, max_value=100, format="%.1f%%")
                try:
                    return st.column_config.ProgressColumn(
                        column, color=FOREST, **options
                    )
                except TypeError:
                    # Older Streamlit versions have no color option
                    return st.column_config.ProgressColumn(column, **options)

            metric_config = {
                column: progress_column(column)
                for column in ["Accuracy", "Precision", "Recall"]
            }

            st.dataframe(
                comparison_df,
                column_config=metric_config,
                width="stretch",
                hide_index=True,
            )

            st.markdown("### Confusion matrices")

            model_items = list(
                benchmark_results["model_results"].items()
            )

            matrix_columns = st.columns(len(model_items), gap="medium")

            for matrix_column, (model_name, metrics) in zip(
                matrix_columns,
                model_items,
            ):

                with matrix_column:

                    st.markdown(f"**{model_name}**")

                    st.altair_chart(
                        confusion_heatmap(metrics["confusion_matrix"]),
                        width="stretch",
                        theme=None,
                    )

        # ------------------------------------------
        # Live triage
        # ------------------------------------------

        st.markdown("### Live triage")

        benchmark_results = st.session_state[
            "model_benchmark_results"
        ]

        if benchmark_results is None:

            st.info(
                "Train and compare the models to test a new review."
            )

        else:

            best_model = benchmark_results["best_model"]

            st.write(
                f"Paste a new review and **{benchmark_results['best_model_name']}** "
                "will estimate how likely it is to be a critical complaint."
            )

            with st.form("live_triage_form"):

                new_comment = st.text_area(
                    "New application review",
                    placeholder=(
                        "Example: The app crashes every time "
                        "I try to log in!"
                    ),
                    height=120,
                )

                submitted = st.form_submit_button(
                    "Analyze review",
                    type="primary",
                    width="stretch",
                )

            if submitted:

                if not new_comment.strip():

                    st.warning("Enter a review to analyze.")

                else:

                    try:

                        new_review_df = pd.DataFrame({
                            "content": [new_comment],
                            "thumbsUpCount": [0],
                            "at": [pd.Timestamp.now()],
                        })

                        new_review_df = clean_reviews_dataframe(
                            new_review_df
                        )

                        new_review_df = add_comment_length(
                            new_review_df
                        )

                        new_review_df = add_exclamation_count(
                            new_review_df
                        )

                        new_review_df = add_critical_keyword_count(
                            new_review_df
                        )

                        new_review_df = add_review_hour(
                            new_review_df
                        )

                        keyword_count = int(
                            new_review_df["critical_keyword_count"].iloc[0]
                        )

                        model_features = benchmark_results["feature_columns"]

                        prediction_input = new_review_df[
                            model_features
                        ]

                        prediction = best_model.predict(
                            prediction_input
                        )[0]

                        probabilities = best_model.predict_proba(
                            prediction_input
                        )[0]

                        critical_class_index = list(
                            best_model.classes_
                        ).index(1)

                        critical_probability = probabilities[
                            critical_class_index
                        ]

                        result_col1, result_col2, result_col3 = st.columns(3)

                        result_col1.metric(
                            "Critical risk",
                            f"{critical_probability:.1%}",
                        )

                        result_col2.metric(
                            "Predicted class",
                            "Critical" if prediction == 1 else "Non-critical",
                        )

                        result_col3.metric(
                            "Critical keywords",
                            keyword_count,
                        )

                        fill_color = CRITICAL if prediction == 1 else HEALTHY

                        st.html(
                            f"""
                            <div class="ap-risk-track">
                              <div class="ap-risk-fill"
                                   style="width:{float(critical_probability) * 100:.1f}%;
                                          background:{fill_color}"></div>
                            </div>
                            """
                        )

                        if prediction == 1:

                            st.error(
                                "This review looks like a critical complaint."
                            )

                        else:

                            st.success(
                                "This review does not look like a critical complaint."
                            )

                    except Exception as error:

                        st.error("This review could not be analyzed.")

                        with st.expander("Technical details"):
                            st.code(
                                f"{type(error).__name__}: {error}"
                            )


# ==================================================
# STEP 4: EXECUTIVE REPORT & EXPORT
# ==================================================

with st.container(key="panel_report"):

    section(
        4,
        "Executive report",
        "Generate an Arabic comparison brief from the collected reviews and export your data.",
    )

    collected_reviews_df = st.session_state[
        "collected_reviews_df"
    ]

    if collected_reviews_df is None:

        st.info(
            "Collect reviews before generating the report."
        )

    else:

        if st.button(
            "Generate executive report",
            type="primary",
            width="stretch",
            key="generate_executive_report",
        ):
            st.session_state["executive_report"] = None

            try:

                api_key = st.secrets["GEMINI_API_KEY"]
                model = st.secrets["GEMINI_MODEL"]

                competitor_summary_df = create_competitor_summary(
                    collected_reviews_df
                )

                primary_app_name = st.session_state[
                    "primary_app"
                ]["title"]

                with st.spinner(
                    "Gemini is analyzing application reviews..."
                ):

                    report = generate_executive_report(
                        api_key=api_key,
                        model=model,
                        primary_app_name=primary_app_name,
                        competitor_summary_df=competitor_summary_df,
                        reviews_df=collected_reviews_df,
                    )

                st.session_state["executive_report"] = report

                st.success(
                    "Executive report generated."
                )

            except KeyError:

                st.error(
                    "Gemini API credentials are missing "
                    "from Streamlit secrets."
                )

            except Exception as error:

                st.error(
                    "The executive report could not be generated."
                )

                with st.expander("Technical details"):

                    st.code(
                        f"{type(error).__name__}: {error}"
                    )

        executive_report = st.session_state[
            "executive_report"
        ]

        if executive_report:

            markdown_parser = MarkdownIt("commonmark").enable("table")

            report_html = markdown_parser.render(
                executive_report
            )

            st.html(f'<div class="ap-report" dir="rtl">{report_html}</div>')

            download_col1, download_col2 = st.columns(2)

            with download_col1:

                st.download_button(
                    label="Download report (TXT)",
                    data=executive_report.encode("utf-8"),
                    file_name="apppulse_executive_report.txt",
                    mime="text/plain",
                    width="stretch",
                )

            with download_col2:

                csv_data = collected_reviews_df.to_csv(
                    index=False
                ).encode("utf-8-sig")

                st.download_button(
                    label="Download cleaned reviews (CSV)",
                    data=csv_data,
                    file_name="apppulse_reviews.csv",
                    mime="text/csv",
                    width="stretch",
                )


# --------------------------------------------------
# Footer
# --------------------------------------------------

st.html(
    '<div class="ap-foot">Reviews come from the Google Play US storefront, in English.</div>'
)


# --------------------------------------------------
# Sidebar and KPI band (rendered last so they reflect this run)
# --------------------------------------------------

progress_flags = [
    st.session_state["primary_app"] is not None
    and 2 <= len(st.session_state["competitor_apps"]) <= 4,
    st.session_state["collected_reviews_df"] is not None,
    st.session_state["model_benchmark_results"] is not None,
    bool(st.session_state["executive_report"]),
]

render_sidebar(progress_flags)

with kpi_slot:
    render_kpis()