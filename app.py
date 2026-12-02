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
        f"<div style='color:{MUTED};font-size:0.8rem;margin-bottom:1.2rem'>"
        f"Atur periode dan indikator analisis</div>",
        unsafe_allow_html=True,
    )
    y_min, y_max = int(df_all["Tahun"].min()), int(df_all["Tahun"].max())
    yr = st.slider("Rentang Tahun", y_min, y_max, (y_min, y_max))
    show_ma = st.toggle("Tampilkan rata-rata bergerak (3 tahun)", value=False)
    show_trend = st.toggle("Garis tren pada scatter", value=True)
    st.markdown("---")
    st.markdown(
        f"<div style='color:{MUTED};font-size:0.78rem;line-height:1.6'>"
        f"Sumber: Dataset Fiskal Kota Pekanbaru<br>Periode {y_min}–{y_max}</div>",
        unsafe_allow_html=True,
    )

df = df_all[(df_all["Tahun"] >= yr[0]) & (df_all["Tahun"] <= yr[1])].copy()
if df.empty:
    st.warning("Tidak ada data pada rentang tahun yang dipilih.")
    st.stop()

# ------------------------------------------------------------------
# Header
# ------------------------------------------------------------------
st.markdown(
    f"""
    <div class="hero">
        <div class="eyebrow">Fiscal Intelligence · Kota Pekanbaru</div>
        <h1>Belanja Modal & Kemiskinan</h1>
        <p>Menelusuri hubungan alokasi belanja modal sektor pendidikan dan ekonomi
        terhadap tingkat kemiskinan, {yr[0]}–{yr[1]}.</p>
    </div>
    <div class="divider"></div>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# KPI
# ------------------------------------------------------------------
first, last = df.iloc[0], df.iloc[-1]
delta_pov = last["KEMISKINAN"] - first["KEMISKINAN"]
cls = "down" if delta_pov > 0 else "up"
arrow = "▲" if delta_pov > 0 else "▼"
best = df.loc[df["KEMISKINAN"].idxmin()]

c1, c2, c3, c4 = st.columns(4)
c1.markdown(
    kpi("Rata-rata BM Pendidikan", f"{df['bm_pendidikan'].mean():,.1f}",
        f"Tertinggi {df['bm_pendidikan'].max():,.1f} · {int(df.loc[df['bm_pendidikan'].idxmax(), 'Tahun'])}",
        GOLD),
    unsafe_allow_html=True,
)
c2.markdown(
    kpi("Rata-rata BM Ekonomi", f"{df['bm_ekonomi'].mean():,.1f}",
        f"Tertinggi {df['bm_ekonomi'].max():,.1f} · {int(df.loc[df['bm_ekonomi'].idxmax(), 'Tahun'])}",
        TEAL),
    unsafe_allow_html=True,
)
c3.markdown(
    kpi("Rata-rata Kemiskinan", f"{df['KEMISKINAN'].mean():,.2f}",
        f"Terendah {best['KEMISKINAN']:.2f} pada {int(best['Tahun'])}", ROSE),
    unsafe_allow_html=True,
)
c4.markdown(
    kpi("Perubahan Kemiskinan", f"<span class='{cls}'>{arrow} {abs(delta_pov):.2f}</span>",
        f"{int(first['Tahun'])} → {int(last['Tahun'])}", GOLD_SOFT),
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# Tren
# ------------------------------------------------------------------
st.markdown("<div class='section-title'>Tren Sepanjang Waktu</div>"
            "<div class='section-sub'>Pergerakan belanja modal dan kemiskinan per tahun</div>",
            unsafe_allow_html=True)

left, right = st.columns([3, 2])

with left:
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df["Tahun"], y=df["bm_pendidikan"], name="BM Pendidikan",
        marker=dict(color=GOLD, line=dict(width=0)), opacity=0.9,
    ))
    fig.add_trace(go.Bar(
        x=df["Tahun"], y=df["bm_ekonomi"], name="BM Ekonomi",
        marker=dict(color=TEAL, line=dict(width=0)), opacity=0.85,
    ))
    if show_ma and len(df) >= 3:
        ma = df["bm_total"].rolling(3).mean()
        fig.add_trace(go.Scatter(x=df["Tahun"], y=ma, name="MA-3 Total BM",
                                 mode="lines", line=dict(color="#FFFFFF", width=2, dash="dot")))
    fig.update_layout(barmode="group", title="Belanja Modal per Sektor", bargap=0.25)
    st.plotly_chart(style_fig(fig, 400), use_container_width=True)

with right:
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["Tahun"], y=df["KEMISKINAN"], mode="lines+markers", name="Kemiskinan",
        line=dict(color=ROSE, width=3, shape="spline"),
        marker=dict(size=9, color=INK, line=dict(color=ROSE, width=2)),
        fill="tozeroy", fillcolor="rgba(229,115,138,0.12)",
    ))
    if show_ma and len(df) >= 3:
        fig.add_trace(go.Scatter(x=df["Tahun"], y=df["KEMISKINAN"].rolling(3).mean(),
                                 name="MA-3", mode="lines",
                                 line=dict(color="#FFFFFF", width=2, dash="dot")))
    fig.update_layout(title="Tingkat Kemiskinan")
    fig.update_yaxes(rangemode="tozero")
    st.plotly_chart(style_fig(fig, 400), use_container_width=True)

# ------------------------------------------------------------------
# Hubungan
# ------------------------------------------------------------------
st.markdown("<div class='section-title'>Hubungan Antar Variabel</div>"
            "<div class='section-sub'>Korelasi dan sebaran belanja modal terhadap kemiskinan</div>",
            unsafe_allow_html=True)

tab1, tab2 = st.tabs(["Scatter & Tren", "Matriks Korelasi"])

with tab1:
    a, b = st.columns(2)
    for col, key, color, name in [
        (a, "bm_pendidikan", GOLD, "BM Pendidikan"),
        (b, "bm_ekonomi", TEAL, "BM Ekonomi"),
    ]:
        with col:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df[key], y=df["KEMISKINAN"], mode="markers+text",
                text=df["Tahun"].astype(str), textposition="top center",
                textfont=dict(size=10, color=MUTED), name="Tahun",
                marker=dict(size=13, color=color, opacity=0.9,
                            line=dict(color=INK, width=2)),
                hovertemplate="Tahun %{text}<br>" + name + ": %{x:.1f}<br>Kemiskinan: %{y:.2f}<extra></extra>",
            ))
            if show_trend and len(df) >= 3:
                m, c0 = np.polyfit(df[key], df["KEMISKINAN"], 1)
                xs = np.linspace(df[key].min(), df[key].max(), 50)
                fig.add_trace(go.Scatter(x=xs, y=m * xs + c0, mode="lines", name="Tren linear",
                                         line=dict(color="#FFFFFF", width=2, dash="dash")))
            r = df[key].corr(df["KEMISKINAN"])
            fig.update_layout(title=f"{name} vs Kemiskinan  (r = {r:.2f})", showlegend=False)
            fig.update_xaxes(title=name, tickmode="auto")
            fig.update_yaxes(title="Kemiskinan")
            st.plotly_chart(style_fig(fig, 400), use_container_width=True)

with tab2:
    cols = ["bm_pendidikan", "bm_ekonomi", "KEMISKINAN"]
    corr = df[cols].corr()
    names = [LABELS[c] for c in cols]
    fig = go.Figure(go.Heatmap(
        z=corr.values, x=names, y=names, zmin=-1, zmax=1,
        colorscale=[[0, ROSE], [0.5, PANEL], [1, GOLD]],
        text=np.round(corr.values, 2), texttemplate="%{text}",
        textfont=dict(size=16, color=TEXT), showscale=True,
        colorbar=dict(outlinewidth=0, tickfont=dict(color=MUTED)),
    ))
    fig.update_layout(title="Matriks Korelasi Pearson")
    fig.update_xaxes(showgrid=False, tickmode="auto")
    fig.update_yaxes(showgrid=False, autorange="reversed")
    st.plotly_chart(style_fig(fig, 460), use_container_width=True)

# ------------------------------------------------------------------
# Insight otomatis
# ------------------------------------------------------------------
r_p = df["bm_pendidikan"].corr(df["KEMISKINAN"])
r_e = df["bm_ekonomi"].corr(df["KEMISKINAN"])


def describe(r):
    s = abs(r)
    kuat = "sangat lemah" if s < 0.2 else "lemah" if s < 0.4 else "sedang" if s < 0.6 else "kuat" if s < 0.8 else "sangat kuat"
    arah = "negatif" if r < 0 else "positif"
    return f"{kuat} ({arah}, r = {r:.2f})"


st.markdown("<div class='section-title'>Ringkasan Wawasan</div>", unsafe_allow_html=True)
st.markdown(
    f"""
    <div class="insight">
    • Korelasi <b>BM Pendidikan</b> dengan kemiskinan: <b>{describe(r_p)}</b>.<br>
    • Korelasi <b>BM Ekonomi</b> dengan kemiskinan: <b>{describe(r_e)}</b>.<br>
    • Kemiskinan terendah tercatat pada <b>{int(best['Tahun'])}</b> ({best['KEMISKINAN']:.2f}),
      tertinggi pada <b>{int(df.loc[df['KEMISKINAN'].idxmax(), 'Tahun'])}</b>
      ({df['KEMISKINAN'].max():.2f}).<br>
    • Dengan jumlah observasi yang kecil (n = {len(df)}), korelasi bersifat indikatif dan
      belum membuktikan hubungan sebab-akibat.
    </div>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# Tabel data
# ------------------------------------------------------------------
st.markdown("<div class='section-title'>Data Lengkap</div>"
            "<div class='section-sub'>Data pada rentang tahun terpilih</div>",
            unsafe_allow_html=True)
show = df.rename(columns={**LABELS, "Tahun": "Tahun", "Kota": "Kota"})
st.dataframe(
    show.style.format({LABELS["bm_pendidikan"]: "{:,.2f}", LABELS["bm_ekonomi"]: "{:,.2f}",
                       LABELS["bm_total"]: "{:,.2f}", LABELS["KEMISKINAN"]: "{:.2f}"})
    .background_gradient(subset=[LABELS["KEMISKINAN"]], cmap="YlOrBr"),
    use_container_width=True, hide_index=True,
)
st.download_button("Unduh data (CSV)", df.to_csv(index=False).encode("utf-8"),
                   "fiskal_pekanbaru_filtered.csv", "text/csv")

st.markdown("<div class='footer'>◆ DASHBOARD FISKAL PEKANBARU ◆</div>", unsafe_allow_html=True)
