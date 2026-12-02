from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

# ==================================================================
# Konfigurasi halaman
# ==================================================================
st.set_page_config(
    page_title="Pekanbaru Fiscal Intelligence",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)

GOLD = "#D4AF37"
GOLD_SOFT = "#E8D08A"
TEAL = "#4FD1C5"
ROSE = "#E5738A"
VIOLET = "#9B8CFF"
INK = "#080B14"
PANEL = "#121826"
MUTED = "#9AA3B5"
TEXT = "#F3EFE6"

# ==================================================================
# CSS (ditulis sebagai string biasa, token __X__ diganti warna)
# ==================================================================
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@500;600;700;800&family=Inter:wght@300;400;500;600&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; color: __TEXT__; }

.stApp {
    background:
        radial-gradient(1100px 600px at 90% -10%, rgba(212,175,55,0.13), transparent 60%),
        radial-gradient(900px 600px at -10% 15%, rgba(79,209,197,0.09), transparent 60%),
        radial-gradient(800px 500px at 50% 110%, rgba(155,140,255,0.08), transparent 60%),
        __INK__;
    background-attachment: fixed;
}
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1350px; }

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0E1424 0%, #070A12 100%);
    border-right: 1px solid rgba(212,175,55,0.25);
}
section[data-testid="stSidebar"] * { color: __TEXT__; }

@keyframes shimmer { 0% {background-position: 0% 50%;} 100% {background-position: 200% 50%;} }
@keyframes fadeUp { from {opacity: 0; transform: translateY(16px);} to {opacity: 1; transform: translateY(0);} }
@keyframes pulse { 0%,100% {box-shadow: 0 0 0 0 rgba(212,175,55,0.5);} 50% {box-shadow: 0 0 0 8px rgba(212,175,55,0);} }

.hero { animation: fadeUp .8s ease both; padding: 0.5rem 0 0.2rem 0; }
.hero .badge {
    display: inline-flex; align-items: center; gap: 0.5rem;
    border: 1px solid rgba(212,175,55,0.45); border-radius: 999px;
    padding: 0.28rem 0.9rem; font-size: 0.7rem; letter-spacing: 0.3em;
    color: __GOLD__; text-transform: uppercase; background: rgba(212,175,55,0.06);
}
.hero .dot { width: 7px; height: 7px; border-radius: 50%; background: __GOLD__; animation: pulse 2s infinite; }
.hero h1 {
    font-family: 'Playfair Display', serif; font-weight: 800;
    font-size: 3.4rem; line-height: 1.08; margin: 0.9rem 0 0.6rem 0; letter-spacing: -0.01em;
    background: linear-gradient(90deg, #F7E7B0, __GOLD__, #FFF6D6, __GOLD__, #F7E7B0);
    background-size: 200% auto; -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    animation: shimmer 6s linear infinite;
}
.hero p { color: __MUTED__; font-weight: 300; font-size: 1.05rem; margin: 0; max-width: 780px; line-height: 1.6; }
.divider { height: 1px; margin: 1.5rem 0 1.8rem 0;
    background: linear-gradient(90deg, __GOLD__, rgba(212,175,55,0.05) 75%); }

.kpi {
    position: relative; overflow: hidden;
    background: linear-gradient(145deg, rgba(28,37,60,0.75), rgba(13,18,32,0.85));
    backdrop-filter: blur(10px);
    border: 1px solid rgba(212,175,55,0.2); border-radius: 20px; padding: 1.3rem 1.4rem 0.9rem 1.4rem;
    box-shadow: 0 14px 40px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.06);
    transition: transform .3s ease, border-color .3s ease, box-shadow .3s ease;
    animation: fadeUp .8s ease both; height: 100%;
}
.kpi:hover { transform: translateY(-6px); border-color: rgba(212,175,55,0.75);
    box-shadow: 0 20px 50px rgba(212,175,55,0.12), inset 0 1px 0 rgba(255,255,255,0.08); }
.kpi .glow { position: absolute; right: -40px; top: -40px; width: 120px; height: 120px;
    border-radius: 50%; filter: blur(45px); opacity: 0.28; }
.kpi .label { font-size: 0.7rem; letter-spacing: 0.2em; text-transform: uppercase; color: __MUTED__; }
.kpi .value { font-family: 'Playfair Display', serif; font-size: 2.3rem; font-weight: 700;
    color: __TEXT__; margin: 0.4rem 0 0.15rem 0; line-height: 1.1; }
.kpi .value small { font-family: 'Inter', sans-serif; font-size: 0.8rem; color: __MUTED__; font-weight: 400; margin-left: 0.3rem; }
.kpi .sub { font-size: 0.8rem; color: __MUTED__; margin-bottom: 0.5rem; }
.kpi .up { color: __TEAL__; }
.kpi .down { color: __ROSE__; }
.kpi svg { display: block; width: 100%; height: 38px; }

.section-title { font-family: 'Playfair Display', serif; font-size: 1.6rem; font-weight: 700;
    color: __TEXT__; margin: 2.6rem 0 0.15rem 0; display: flex; align-items: center; gap: 0.7rem; }
.section-title::before { content: ''; width: 5px; height: 1.5rem; border-radius: 3px;
    background: linear-gradient(180deg, __GOLD__, rgba(212,175,55,0.1)); }
.section-sub { color: __MUTED__; font-size: 0.88rem; margin: 0 0 1rem 1.1rem; font-weight: 300; }

.stat {
    background: linear-gradient(145deg, rgba(28,37,60,0.7), rgba(13,18,32,0.8));
    border: 1px solid rgba(212,175,55,0.18); border-radius: 18px; padding: 1.2rem 1.4rem;
    animation: fadeUp .8s ease both; height: 100%;
}
.stat .t { font-family: 'Playfair Display', serif; font-size: 1.15rem; color: __GOLD_SOFT__; margin-bottom: 0.7rem; }
.stat .row { display: flex; justify-content: space-between; padding: 0.42rem 0;
    border-bottom: 1px dashed rgba(255,255,255,0.08); font-size: 0.9rem; }
.stat .row:last-child { border-bottom: none; }
.stat .row span:first-child { color: __MUTED__; }
.stat .row span:last-child { color: __TEXT__; font-weight: 600; }

.insight { background: linear-gradient(90deg, rgba(212,175,55,0.1), rgba(212,175,55,0.02));
    border: 1px solid rgba(212,175,55,0.2); border-left: 4px solid __GOLD__;
    border-radius: 14px; padding: 1.1rem 1.3rem; font-size: 0.93rem; line-height: 1.8; }

div[data-testid="stPlotlyChart"] {
    background: linear-gradient(145deg, rgba(24,32,54,0.6), rgba(10,14,26,0.7));
    border: 1px solid rgba(212,175,55,0.14); border-radius: 20px; padding: 0.7rem;
    box-shadow: 0 14px 40px rgba(0,0,0,0.35);
}
div[data-testid="stDataFrame"] { border: 1px solid rgba(212,175,55,0.22); border-radius: 14px; overflow: hidden; }

.stTabs [data-baseweb="tab-list"] { gap: 8px; border-bottom: 1px solid rgba(212,175,55,0.15); }
.stTabs [data-baseweb="tab"] { background: rgba(255,255,255,0.03); border-radius: 12px 12px 0 0;
    padding: 0.55rem 1.3rem; color: __MUTED__; }
.stTabs [aria-selected="true"] { color: __GOLD__ !important; background: rgba(212,175,55,0.1); }

.stDownloadButton button { background: linear-gradient(90deg, __GOLD__, __GOLD_SOFT__); color: #1a1405;
    border: none; font-weight: 700; border-radius: 12px; padding: 0.55rem 1.4rem; }
.stDownloadButton button:hover { filter: brightness(1.1); color: #1a1405; }

.footer { text-align: center; color: __MUTED__; font-size: 0.75rem; margin-top: 3.5rem;
    letter-spacing: 0.25em; text-transform: uppercase; }
.footer b { color: __GOLD__; font-weight: 500; }
</style>
"""
for _k, _v in {
    "__GOLD_SOFT__": GOLD_SOFT, "__GOLD__": GOLD, "__TEAL__": TEAL, "__ROSE__": ROSE,
    "__INK__": INK, "__MUTED__": MUTED, "__TEXT__": TEXT,
}.items():
    CSS = CSS.replace(_k, _v)
st.markdown(CSS, unsafe_allow_html=True)


# ==================================================================
# Helper
# ==================================================================
def html(s: str) -> str:
    """Rapikan HTML supaya tidak dianggap code block oleh markdown."""
    return " ".join(line.strip() for line in s.splitlines() if line.strip())


def show_chart(fig):
    try:
        st.plotly_chart(fig, width="stretch", theme=None)
    except TypeError:
        st.plotly_chart(fig, use_container_width=True, theme=None)


def show_df(obj):
    try:
        st.dataframe(obj, width="stretch", hide_index=True)
    except TypeError:
        st.dataframe(obj, use_container_width=True, hide_index=True)


def sparkline(values, color):
    vals = [float(v) for v in values]
    if len(vals) < 2:
        return ""
    lo, hi = min(vals), max(vals)
    span = (hi - lo) or 1.0
    w, h, pad = 120.0, 38.0, 4.0
    pts = []
    for i, v in enumerate(vals):
        x = i * w / (len(vals) - 1)
        y = h - pad - (v - lo) / span * (h - 2 * pad)
        pts.append((x, y))
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = f"0,{h} " + line + f" {w},{h}"
    lx, ly = pts[-1]
    return html(f"""
    <svg viewBox="0 0 {w:.0f} {h:.0f}" preserveAspectRatio="none">
      <polygon points="{area}" fill="{color}" opacity="0.14"/>
      <polyline points="{line}" fill="none" stroke="{color}" stroke-width="2"
                stroke-linejoin="round" stroke-linecap="round"/>
      <circle cx="{lx:.1f}" cy="{ly:.1f}" r="3" fill="{color}"/>
    </svg>
    """)


def kpi(label, value, sub, color, series, unit=""):
    unit_html = f"<small>{unit}</small>" if unit else ""
    return html(f"""
    <div class="kpi">
      <div class="glow" style="background:{color}"></div>
      <div class="label">{label}</div>
      <div class="value">{value}{unit_html}</div>
      <div class="sub">{sub}</div>
      {sparkline(series, color)}
    </div>
    """)


def style_fig(fig, height=420):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color=TEXT, size=13),
        margin=dict(l=20, r=20, t=60, b=20),
        legend=dict(orientation="h", y=1.14, x=0, bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor=PANEL, bordercolor=GOLD, font_color=TEXT),
        title=dict(font=dict(family="Playfair Display", size=19, color=TEXT), x=0.02),
    )
    fig.update_xaxes(showgrid=False, linecolor="rgba(212,175,55,0.3)", zeroline=False)
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.06)", zeroline=False)
    return fig


def safe_corr(a, b):
    if len(a) < 3 or a.std() == 0 or b.std() == 0:
        return float("nan")
    return float(a.corr(b))


def describe(r):
    if np.isnan(r):
        return "tidak dapat dihitung"
    s = abs(r)
    kuat = ("sangat lemah" if s < 0.2 else "lemah" if s < 0.4 else "sedang"
            if s < 0.6 else "kuat" if s < 0.8 else "sangat kuat")
    arah = "negatif" if r < 0 else "positif"
    return f"{kuat} ({arah}, r = {r:.2f})"


def regress(x, y):
    if len(x) < 3 or x.std() == 0:
        return None
    slope, intercept = np.polyfit(x, y, 1)
    r = float(np.corrcoef(x, y)[0, 1])
    return slope, intercept, r, r * r


LABELS = {
    "bm_pendidikan": "Belanja Modal Pendidikan",
    "bm_ekonomi": "Belanja Modal Ekonomi",
    "bm_total": "Total Belanja Modal",
    "KEMISKINAN": "Kemiskinan",
}


@st.cache_data
def load_data() -> pd.DataFrame:
    base = Path(__file__).parent
    candidates = [base / "Dataset Fiskal_Pekanbaru.csv", base / "Dataset_Fiskal_Pekanbaru.csv"]
    path = next((p for p in candidates if p.exists()), None)
    if path is None:
        st.error("File CSV tidak ditemukan. Letakkan 'Dataset Fiskal_Pekanbaru.csv' "
                 "di folder yang sama dengan app.py.")
        st.stop()
    d = pd.read_csv(path)
    d["Tahun"] = d["Tahun"].astype(int)
    d["bm_total"] = d["bm_pendidikan"] + d["bm_ekonomi"]
    return d.sort_values("Tahun").reset_index(drop=True)


df_all = load_data()

# ==================================================================
# Sidebar
# ==================================================================
with st.sidebar:
    st.markdown(
        html(f"""
        <div style="font-family:'Playfair Display',serif;font-size:1.7rem;color:{GOLD};margin-bottom:0.1rem">◆ Control Panel</div>
        <div style="color:{MUTED};font-size:0.8rem;margin-bottom:1.3rem">Atur periode dan tampilan analisis</div>
        """),
        unsafe_allow_html=True,
    )
    y_min, y_max = int(df_all["Tahun"].min()), int(df_all["Tahun"].max())
    yr = st.slider("Rentang tahun", y_min, y_max, (y_min, y_max))
    show_ma = st.toggle("Rata-rata bergerak 3 tahun", value=False)
    show_trend = st.toggle("Garis regresi pada scatter", value=True)
    st.markdown("---")
    unit_bm = st.text_input("Satuan belanja modal", value="", placeholder="mis. Miliar Rp")
    unit_pov = st.text_input("Satuan kemiskinan", value="", placeholder="mis. % atau ribu jiwa")
    st.markdown("---")
    st.markdown(
        html(f"""
        <div style="color:{MUTED};font-size:0.78rem;line-height:1.7">
        Sumber: Dataset Fiskal Kota Pekanbaru<br>Periode {y_min}–{y_max} · {len(df_all)} observasi
        </div>
        """),
        unsafe_allow_html=True,
    )

df = df_all[(df_all["Tahun"] >= yr[0]) & (df_all["Tahun"] <= yr[1])].copy().reset_index(drop=True)
if len(df) < 3:
    st.warning("Pilih rentang minimal 3 tahun agar analisis korelasi dan tren dapat dihitung.")
    st.stop()

# ==================================================================
# Hero
# ==================================================================
st.markdown(
    html(f"""
    <div class="hero">
      <span class="badge"><span class="dot"></span>Fiscal Intelligence · Kota Pekanbaru</span>
      <h1>Belanja Modal<br>& Kemiskinan</h1>
      <p>Menelusuri bagaimana alokasi belanja modal sektor pendidikan dan ekonomi
      bergerak bersama tingkat kemiskinan sepanjang {yr[0]}–{yr[1]}.</p>
    </div>
    <div class="divider"></div>
    """),
    unsafe_allow_html=True,
)

# ==================================================================
# KPI
# ==================================================================
first, last, prev = df.iloc[0], df.iloc[-1], df.iloc[-2]
delta_last = last["KEMISKINAN"] - prev["KEMISKINAN"]
cls = "down" if delta_last > 0 else "up"
arrow = "▲" if delta_last > 0 else "▼"
best = df.loc[df["KEMISKINAN"].idxmin()]
pk_p = df.loc[df["bm_pendidikan"].idxmax()]
pk_e = df.loc[df["bm_ekonomi"].idxmax()]

k1, k2, k3, k4 = st.columns(4)
k1.markdown(kpi("Rata-rata BM Pendidikan", f"{df['bm_pendidikan'].mean():,.1f}",
                f"Puncak {pk_p['bm_pendidikan']:,.1f} · {int(pk_p['Tahun'])}", GOLD,
                df["bm_pendidikan"], unit_bm), unsafe_allow_html=True)
k2.markdown(kpi("Rata-rata BM Ekonomi", f"{df['bm_ekonomi'].mean():,.1f}",
                f"Puncak {pk_e['bm_ekonomi']:,.1f} · {int(pk_e['Tahun'])}", TEAL,
                df["bm_ekonomi"], unit_bm), unsafe_allow_html=True)
k3.markdown(kpi("Rata-rata Kemiskinan", f"{df['KEMISKINAN'].mean():,.2f}",
                f"Terendah {best['KEMISKINAN']:.2f} · {int(best['Tahun'])}", ROSE,
                df["KEMISKINAN"], unit_pov), unsafe_allow_html=True)
k4.markdown(kpi(f"Kemiskinan {int(last['Tahun'])}",
                f"<span class='{cls}'>{arrow} {abs(delta_last):.2f}</span>",
                f"vs {int(prev['Tahun'])}: {prev['KEMISKINAN']:.2f} → {last['KEMISKINAN']:.2f}",
                VIOLET, df["KEMISKINAN"], unit_pov), unsafe_allow_html=True)

# ==================================================================
# Sorotan tahun (gauge)
# ==================================================================
st.markdown("<div class='section-title'>Sorotan Tahun</div>"
            "<div class='section-sub'>Pilih satu tahun untuk melihat posisinya terhadap rentang seluruh periode</div>",
            unsafe_allow_html=True)

years = [int(y) for y in df["Tahun"]]
sel_year = st.select_slider("Tahun sorotan", options=years, value=years[-1])
idx = years.index(sel_year)
row = df.iloc[idx]
prev_row = df.iloc[idx - 1] if idx > 0 else None


def gauge(title, key, color, invert=False):
    maxv = float(df_all[key].max()) * 1.1
    val = float(row[key])
    kwargs = dict(
        mode="gauge+number" + ("+delta" if prev_row is not None else ""),
        value=val,
        title=dict(text=title, font=dict(family="Playfair Display", size=17, color=TEXT)),
        number=dict(font=dict(family="Playfair Display", size=38, color=TEXT), valueformat=",.1f"),
        gauge=dict(
            axis=dict(range=[0, maxv], tickcolor=MUTED, tickfont=dict(color=MUTED, size=10)),
            bar=dict(color=color, thickness=0.28),
            bgcolor="rgba(255,255,255,0.04)",
            borderwidth=0,
            steps=[dict(range=[0, maxv * 0.5], color="rgba(255,255,255,0.03)"),
                   dict(range=[maxv * 0.5, maxv], color="rgba(255,255,255,0.07)")],
            threshold=dict(line=dict(color="#FFFFFF", width=3), thickness=0.8,
                           value=float(df_all[key].mean())),
        ),
    )
    if prev_row is not None:
        kwargs["delta"] = dict(
            reference=float(prev_row[key]), valueformat=",.1f",
            increasing=dict(color=ROSE if invert else TEAL),
            decreasing=dict(color=TEAL if invert else ROSE),
        )
    f = go.Figure(go.Indicator(**kwargs))
    f.update_layout(height=300, paper_bgcolor="rgba(0,0,0,0)", margin=dict(l=30, r=30, t=70, b=10),
                    font=dict(family="Inter", color=TEXT))
    return f


g1, g2, g3 = st.columns(3)
with g1:
    show_chart(gauge("BM Pendidikan", "bm_pendidikan", GOLD))
with g2:
    show_chart(gauge("BM Ekonomi", "bm_ekonomi", TEAL))
with g3:
    show_chart(gauge("Kemiskinan", "KEMISKINAN", ROSE, invert=True))
st.caption("Garis putih pada gauge menandai rata-rata seluruh periode. Angka kecil di bawah nilai "
           "menunjukkan selisih terhadap tahun sebelumnya.")

# ==================================================================
# Tren: grafik kombinasi
# ==================================================================
st.markdown("<div class='section-title'>Tren Sepanjang Waktu</div>"
            "<div class='section-sub'>Belanja modal (batang bertumpuk) berdampingan dengan kemiskinan (garis)</div>",
            unsafe_allow_html=True)

fig = make_subplots(specs=[[{"secondary_y": True}]])
fig.add_trace(go.Bar(x=df["Tahun"], y=df["bm_pendidikan"], name="BM Pendidikan",
                     marker=dict(color=GOLD), opacity=0.92), secondary_y=False)
fig.add_trace(go.Bar(x=df["Tahun"], y=df["bm_ekonomi"], name="BM Ekonomi",
                     marker=dict(color=TEAL), opacity=0.88), secondary_y=False)
fig.add_trace(go.Scatter(x=df["Tahun"], y=df["KEMISKINAN"], name="Kemiskinan",
                         mode="lines+markers", line=dict(color=ROSE, width=3.5, shape="spline"),
                         marker=dict(size=10, color=INK, line=dict(color=ROSE, width=2.5))),
              secondary_y=True)
if show_ma:
    fig.add_trace(go.Scatter(x=df["Tahun"], y=df["KEMISKINAN"].rolling(3).mean(),
                             name="MA-3 Kemiskinan", mode="lines",
                             line=dict(color="#FFFFFF", width=2, dash="dot")), secondary_y=True)
fig.update_layout(barmode="stack", bargap=0.28, title="Belanja Modal vs Kemiskinan")
style_fig(fig, 470)
fig.update_xaxes(tickmode="linear", dtick=1)
fig.update_yaxes(title_text=f"Belanja Modal {unit_bm}".strip(), secondary_y=False)
fig.update_yaxes(title_text=f"Kemiskinan {unit_pov}".strip(), secondary_y=True,
                 showgrid=False, rangemode="tozero")
show_chart(fig)

# ==================================================================
# Komposisi & perubahan tahunan
# ==================================================================
st.markdown("<div class='section-title'>Komposisi & Dinamika</div>"
            "<div class='section-sub'>Porsi setiap sektor dan perubahan kemiskinan dari tahun ke tahun</div>",
            unsafe_allow_html=True)

cL, cR = st.columns([2, 3])
with cL:
    tot_p, tot_e = df["bm_pendidikan"].sum(), df["bm_ekonomi"].sum()
    fig = go.Figure(go.Pie(
        labels=["Pendidikan", "Ekonomi"], values=[tot_p, tot_e], hole=0.7,
        marker=dict(colors=[GOLD, TEAL], line=dict(color=INK, width=3)),
        textinfo="percent", textfont=dict(size=15, color="#101010"),
        hovertemplate="%{label}: %{value:,.1f} (%{percent})<extra></extra>", sort=False,
    ))
    fig.add_annotation(text=f"<b>{tot_p + tot_e:,.0f}</b><br><span style='font-size:12px;color:{MUTED}'>total BM</span>",
                       showarrow=False, font=dict(family="Playfair Display", size=26, color=TEXT))
    fig.update_layout(title="Komposisi Belanja Modal")
    style_fig(fig, 400)
    fig.update_layout(legend=dict(orientation="h", y=-0.05, x=0.2))
    show_chart(fig)

with cR:
    yoy = df[["Tahun", "KEMISKINAN"]].copy()
    yoy["delta"] = yoy["KEMISKINAN"].diff()
    yoy = yoy.dropna()
    fig = go.Figure(go.Bar(
        x=yoy["Tahun"], y=yoy["delta"],
        marker=dict(color=[ROSE if v > 0 else TEAL for v in yoy["delta"]]),
        text=[f"{v:+.2f}" for v in yoy["delta"]], textposition="outside",
        textfont=dict(color=TEXT, size=11),
        hovertemplate="Tahun %{x}<br>Perubahan: %{y:+.2f}<extra></extra>",
    ))
    fig.add_hline(y=0, line=dict(color="rgba(255,255,255,0.3)", width=1))
    fig.update_layout(title="Perubahan Kemiskinan YoY (merah naik · hijau turun)", bargap=0.35)
    style_fig(fig, 400)
    fig.update_xaxes(tickmode="linear", dtick=1)
    show_chart(fig)

# ==================================================================
# Hubungan antar variabel
# ==================================================================
st.markdown("<div class='section-title'>Hubungan Antar Variabel</div>"
            "<div class='section-sub'>Dari sebaran data hingga matriks korelasi</div>",
            unsafe_allow_html=True)

t1, t2, t3, t4 = st.tabs(["Scatter & Regresi", "Bubble 3 Dimensi", "Matriks Korelasi", "Heatmap Indeks"])

with t1:
    a, b = st.columns(2)
    for col, key, color, name in [(a, "bm_pendidikan", GOLD, "BM Pendidikan"),
                                  (b, "bm_ekonomi", TEAL, "BM Ekonomi")]:
        with col:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df[key], y=df["KEMISKINAN"], mode="markers+text",
                text=df["Tahun"].astype(str), textposition="top center",
                textfont=dict(size=10, color=MUTED),
                marker=dict(size=14, color=color, opacity=0.92, line=dict(color=INK, width=2)),
                hovertemplate="Tahun %{text}<br>" + name + ": %{x:.1f}<br>Kemiskinan: %{y:.2f}<extra></extra>",
            ))
            res = regress(df[key], df["KEMISKINAN"])
            if show_trend and res is not None:
                xs = np.linspace(df[key].min(), df[key].max(), 50)
                fig.add_trace(go.Scatter(x=xs, y=res[0] * xs + res[1], mode="lines",
                                         line=dict(color="#FFFFFF", width=2, dash="dash")))
            r = safe_corr(df[key], df["KEMISKINAN"])
            r_txt = "n/a" if np.isnan(r) else f"{r:.2f}"
            fig.update_layout(title=f"{name} vs Kemiskinan (r = {r_txt})", showlegend=False)
            style_fig(fig, 400)
            fig.update_xaxes(title=name)
            fig.update_yaxes(title="Kemiskinan")
            show_chart(fig)

with t2:
    size_ref = 2.0 * float(df["KEMISKINAN"].max()) / (60.0 ** 2)
    fig = go.Figure(go.Scatter(
        x=df["bm_pendidikan"], y=df["bm_ekonomi"], mode="markers+text",
        text=df["Tahun"].astype(str), textposition="middle center",
        textfont=dict(size=10, color="#101010"),
        marker=dict(size=df["KEMISKINAN"], sizemode="area", sizeref=size_ref, sizemin=10,
                    color=df["KEMISKINAN"], colorscale=[[0, TEAL], [0.5, GOLD], [1, ROSE]],
                    showscale=True, opacity=0.9, line=dict(color=INK, width=2),
                    colorbar=dict(title="Kemiskinan", outlinewidth=0, tickfont=dict(color=MUTED))),
        customdata=df["KEMISKINAN"],
        hovertemplate="Tahun %{text}<br>BM Pendidikan: %{x:.1f}<br>BM Ekonomi: %{y:.1f}"
                      "<br>Kemiskinan: %{customdata:.2f}<extra></extra>",
    ))
    fig.update_layout(title="BM Pendidikan × BM Ekonomi (ukuran & warna = kemiskinan)", showlegend=False)
    style_fig(fig, 480)
    fig.update_xaxes(title="BM Pendidikan")
    fig.update_yaxes(title="BM Ekonomi")
    show_chart(fig)

with t3:
    cols3 = ["bm_pendidikan", "bm_ekonomi", "KEMISKINAN"]
    corr = df[cols3].corr()
    names3 = [LABELS[c] for c in cols3]
    fig = go.Figure(go.Heatmap(
        z=corr.values, x=names3, y=names3, zmin=-1, zmax=1,
        colorscale=[[0, ROSE], [0.5, PANEL], [1, GOLD]],
        text=np.round(corr.values, 2), texttemplate="%{text}", textfont=dict(size=17, color=TEXT),
        colorbar=dict(outlinewidth=0, tickfont=dict(color=MUTED)), xgap=4, ygap=4,
    ))
    fig.update_layout(title="Matriks Korelasi Pearson")
    style_fig(fig, 470)
    fig.update_yaxes(autorange="reversed", showgrid=False)
    show_chart(fig)

with t4:
    idx_df = df[["bm_pendidikan", "bm_ekonomi", "KEMISKINAN"]].copy()
    for c in idx_df.columns:
        rng = idx_df[c].max() - idx_df[c].min()
        idx_df[c] = (idx_df[c] - idx_df[c].min()) / (rng if rng else 1) * 100
    z = idx_df.T.values
    fig = go.Figure(go.Heatmap(
        z=z, x=df["Tahun"].astype(str), y=["BM Pendidikan", "BM Ekonomi", "Kemiskinan"],
        colorscale=[[0, "#10162A"], [0.5, "#6B5A1E"], [1, GOLD]],
        text=np.round(z, 0).astype(int), texttemplate="%{text}", textfont=dict(size=13, color=TEXT),
        colorbar=dict(title="Indeks", outlinewidth=0, tickfont=dict(color=MUTED)), xgap=3, ygap=3,
        hovertemplate="%{y} · %{x}<br>Indeks: %{z:.0f}<extra></extra>",
    ))
    fig.update_layout(title="Indeks 0–100 per Indikator (0 = terendah, 100 = tertinggi dalam periode)")
    style_fig(fig, 340)
    fig.update_yaxes(autorange="reversed", showgrid=False)
    show_chart(fig)

# ==================================================================
# Statistik regresi
# ==================================================================
st.markdown("<div class='section-title'>Statistik Regresi</div>"
            "<div class='section-sub'>Regresi linear sederhana: kemiskinan sebagai fungsi belanja modal</div>",
            unsafe_allow_html=True)

s1, s2 = st.columns(2)
for col, key, name in [(s1, "bm_pendidikan", "Belanja Modal Pendidikan"),
                       (s2, "bm_ekonomi", "Belanja Modal Ekonomi")]:
    res = regress(df[key], df["KEMISKINAN"])
    if res is None:
        col.markdown(html(f"<div class='stat'><div class='t'>{name}</div>Data tidak cukup.</div>"),
                     unsafe_allow_html=True)
        continue
    slope, icpt, r, r2 = res
    arah = "menurun" if slope < 0 else "meningkat"
    col.markdown(html(f"""
    <div class="stat">
      <div class="t">{name} → Kemiskinan</div>
      <div class="row"><span>Koefisien (slope)</span><span>{slope:+.4f}</span></div>
      <div class="row"><span>Intersep</span><span>{icpt:.2f}</span></div>
      <div class="row"><span>Korelasi (r)</span><span>{r:+.3f}</span></div>
      <div class="row"><span>R²</span><span>{r2:.3f} ({r2 * 100:.1f}% variasi dijelaskan)</span></div>
      <div class="row"><span>Arah</span><span>Kemiskinan cenderung {arah}</span></div>
    </div>
    """), unsafe_allow_html=True)

# ==================================================================
# Insight
# ==================================================================
r_p = safe_corr(df["bm_pendidikan"], df["KEMISKINAN"])
r_e = safe_corr(df["bm_ekonomi"], df["KEMISKINAN"])
worst = df.loc[df["KEMISKINAN"].idxmax()]

st.markdown("<div class='section-title'>Ringkasan Wawasan</div>", unsafe_allow_html=True)
st.markdown(html(f"""
<div class="insight">
◆ Korelasi <b>BM Pendidikan</b> dengan kemiskinan: <b>{describe(r_p)}</b>.<br>
◆ Korelasi <b>BM Ekonomi</b> dengan kemiskinan: <b>{describe(r_e)}</b>.<br>
◆ Kemiskinan terendah tercatat pada <b>{int(best['Tahun'])}</b> ({best['KEMISKINAN']:.2f}),
tertinggi pada <b>{int(worst['Tahun'])}</b> ({worst['KEMISKINAN']:.2f}).<br>
◆ Dari {int(first['Tahun'])} ke {int(last['Tahun'])}, kemiskinan berubah
<b>{last['KEMISKINAN'] - first['KEMISKINAN']:+.2f}</b>.<br>
◆ Dengan hanya <b>{len(df)}</b> observasi, hasil bersifat indikatif dan belum membuktikan hubungan sebab-akibat.
</div>
"""), unsafe_allow_html=True)

# ==================================================================
# Data
# ==================================================================
st.markdown("<div class='section-title'>Data</div>"
            "<div class='section-sub'>Tabel lengkap dan peringkat tahun</div>",
            unsafe_allow_html=True)

d1, d2 = st.tabs(["Data Lengkap", "Peringkat Kemiskinan"])
with d1:
    show = df.rename(columns=LABELS)
    fmt = {LABELS["bm_pendidikan"]: "{:,.2f}", LABELS["bm_ekonomi"]: "{:,.2f}",
           LABELS["bm_total"]: "{:,.2f}", LABELS["KEMISKINAN"]: "{:.2f}"}
    try:
        show_df(show.style.format(fmt).background_gradient(subset=[LABELS["KEMISKINAN"]], cmap="YlOrBr"))
    except Exception:
        show_df(show)
with d2:
    rank = df[["Tahun", "KEMISKINAN", "bm_pendidikan", "bm_ekonomi"]].sort_values("KEMISKINAN").reset_index(drop=True)
    rank.insert(0, "Peringkat", rank.index + 1)
    show_df(rank.rename(columns=LABELS))

st.download_button("Unduh data terfilter (CSV)", df.to_csv(index=False).encode("utf-8"),
                   "fiskal_pekanbaru_filtered.csv", "text/csv")

st.markdown("<div class='footer'><b>◆</b> Pekanbaru Fiscal Intelligence <b>◆</b></div>",
            unsafe_allow_html=True)
