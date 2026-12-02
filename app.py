from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ------------------------------------------------------------------
# Konfigurasi halaman
# ------------------------------------------------------------------
st.set_page_config(
    page_title="Dashboard Fiskal & Kemiskinan Pekanbaru",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)

GOLD = "#D4AF37"
GOLD_SOFT = "#E8D08A"
TEAL = "#4FD1C5"
ROSE = "#E5738A"
INK = "#0B0F1A"
PANEL = "#121826"
MUTED = "#9AA3B5"
TEXT = "#F3EFE6"

# ------------------------------------------------------------------
# CSS: tema gelap mewah (hitam-navy + emas)
# ------------------------------------------------------------------
st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@500;600;700&family=Inter:wght@300;400;500;600&display=swap');

    html, body, [class*="css"] {{ font-family: 'Inter', sans-serif; color: {TEXT}; }}
    .stApp {{
        background:
            radial-gradient(1200px 600px at 85% -10%, rgba(212,175,55,0.10), transparent 60%),
            radial-gradient(900px 500px at -10% 10%, rgba(79,209,197,0.07), transparent 60%),
            {INK};
    }}
    header[data-testid="stHeader"] {{ background: transparent; }}
    .block-container {{ padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1300px; }}

    section[data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #0E1424 0%, #080B14 100%);
        border-right: 1px solid rgba(212,175,55,0.25);
    }}
    section[data-testid="stSidebar"] * {{ color: {TEXT}; }}

    .hero {{ text-align: left; margin-bottom: 0.4rem; }}
    .hero .eyebrow {{
        letter-spacing: 0.35em; font-size: 0.72rem; color: {GOLD};
        text-transform: uppercase; font-weight: 500;
    }}
    .hero h1 {{
        font-family: 'Playfair Display', serif; font-weight: 700;
        font-size: 2.7rem; line-height: 1.15; margin: 0.35rem 0 0.3rem 0;
        background: linear-gradient(90deg, {GOLD_SOFT}, {GOLD} 45%, #F7E7B0);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }}
    .hero p {{ color: {MUTED}; font-weight: 300; font-size: 1rem; margin: 0; }}
    .divider {{
        height: 1px; margin: 1.3rem 0 1.6rem 0;
        background: linear-gradient(90deg, {GOLD}, rgba(212,175,55,0.05) 70%);
    }}

    .kpi {{
        background: linear-gradient(145deg, rgba(24,32,52,0.9), rgba(14,19,33,0.9));
        border: 1px solid rgba(212,175,55,0.22);
        border-radius: 18px; padding: 1.25rem 1.4rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.35), inset 0 1px 0 rgba(255,255,255,0.04);
        transition: transform .25s ease, border-color .25s ease;
        height: 100%;
    }}
    .kpi:hover {{ transform: translateY(-4px); border-color: rgba(212,175,55,0.7); }}
    .kpi .label {{
        font-size: 0.72rem; letter-spacing: 0.18em; text-transform: uppercase; color: {MUTED};
    }}
    .kpi .value {{
        font-family: 'Playfair Display', serif; font-size: 2.1rem; font-weight: 600;
        color: {TEXT}; margin: 0.35rem 0 0.2rem 0;
    }}
    .kpi .sub {{ font-size: 0.82rem; color: {MUTED}; }}
    .kpi .up {{ color: {TEAL}; }}
    .kpi .down {{ color: {ROSE}; }}
    .kpi .bar {{ height: 3px; border-radius: 3px; margin-bottom: 0.9rem; }}

    .section-title {{
        font-family: 'Playfair Display', serif; font-size: 1.45rem; font-weight: 600;
        color: {TEXT}; margin: 2rem 0 0.2rem 0;
    }}
    .section-sub {{ color: {MUTED}; font-size: 0.88rem; margin-bottom: 0.8rem; font-weight: 300; }}

    .insight {{
        background: rgba(212,175,55,0.07); border-left: 3px solid {GOLD};
        border-radius: 10px; padding: 0.9rem 1.1rem; color: {TEXT};
        font-size: 0.92rem; line-height: 1.6;
    }}

    div[data-testid="stPlotlyChart"] {{
        background: linear-gradient(145deg, rgba(22,29,48,0.75), rgba(12,17,29,0.75));
        border: 1px solid rgba(212,175,55,0.15);
        border-radius: 18px; padding: 0.6rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
    }}
    div[data-testid="stDataFrame"] {{
        border: 1px solid rgba(212,175,55,0.2); border-radius: 14px; overflow: hidden;
    }}
    .stTabs [data-baseweb="tab-list"] {{ gap: 6px; }}
    .stTabs [data-baseweb="tab"] {{
        background: rgba(255,255,255,0.03); border-radius: 10px 10px 0 0;
        padding: 0.5rem 1.2rem; color: {MUTED};
    }}
    .stTabs [aria-selected="true"] {{ color: {GOLD} !important; background: rgba(212,175,55,0.1); }}
    .stDownloadButton button {{
        background: linear-gradient(90deg, {GOLD}, {GOLD_SOFT}); color: #1a1405;
        border: none; font-weight: 600; border-radius: 10px;
    }}
    .footer {{ text-align:center; color:{MUTED}; font-size:0.78rem; margin-top:3rem;
               letter-spacing:0.12em; }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ------------------------------------------------------------------
# Data
# ------------------------------------------------------------------
@st.cache_data
def load_data() -> pd.DataFrame:
    base = Path(__file__).parent
    candidates = [base / "Dataset Fiskal_Pekanbaru.csv", base / "Dataset_Fiskal_Pekanbaru.csv"]
    path = next((p for p in candidates if p.exists()), None)
    if path is None:
        st.error("File CSV tidak ditemukan. Letakkan 'Dataset Fiskal_Pekanbaru.csv' di folder yang sama dengan app.py.")
        st.stop()
    df = pd.read_csv(path)
    df["Tahun"] = df["Tahun"].astype(int)
    df["bm_total"] = df["bm_pendidikan"] + df["bm_ekonomi"]
    return df.sort_values("Tahun").reset_index(drop=True)


LABELS = {
    "bm_pendidikan": "Belanja Modal Pendidikan",
    "bm_ekonomi": "Belanja Modal Ekonomi",
    "bm_total": "Total Belanja Modal",
    "KEMISKINAN": "Kemiskinan",
}


def style_fig(fig: go.Figure, height: int = 400) -> go.Figure:
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color=TEXT, size=13),
        margin=dict(l=20, r=20, t=50, b=20),
        legend=dict(orientation="h", y=1.12, x=0, bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor=PANEL, bordercolor=GOLD, font_color=TEXT),
        title_font=dict(family="Playfair Display", size=18, color=TEXT),
    )
    fig.update_xaxes(showgrid=False, linecolor="rgba(212,175,55,0.3)", tickmode="linear", dtick=1)
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.06)", zeroline=False)
    return fig


def kpi(label, value, sub, color=GOLD):
    return f"""
    <div class="kpi">
        <div class="bar" style="background:linear-gradient(90deg,{color},transparent)"></div>
        <div class="label">{label}</div>
        <div class="value">{value}</div>
        <div class="sub">{sub}</div>
    </div>
    """


df_all = load_data()

# ------------------------------------------------------------------
# Sidebar
# ------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        f"<div style='font-family:Playfair Display;font-size:1.5rem;color:{GOLD};"
        f"margin-bottom:0.2rem'>◆ Filter</div>"
