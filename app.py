"""
Nifty 500 Breakout Screener — Streamlit Web App
Mobile-friendly, runs on Streamlit Cloud (free)
"""

import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
import ta
import warnings
from datetime import datetime

warnings.filterwarnings("ignore")

# ── Page config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Nifty 500 Breakout Scanner",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Mobile-first CSS ───────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;600;700&display=swap');

  html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
  }

  /* Dark trading terminal theme */
  .stApp {
    background: #0a0e1a;
    color: #e2e8f0;
  }

  .block-container {
    padding: 1rem 1rem 2rem 1rem !important;
    max-width: 900px !important;
    margin: 0 auto;
  }

  /* Header */
  .hero {
    background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f2027 100%);
    border: 1px solid #1e3a5f;
    border-radius: 16px;
    padding: 24px 20px 20px;
    margin-bottom: 20px;
    text-align: center;
    position: relative;
    overflow: hidden;
  }
  .hero::before {
    content: '';
    position: absolute;
    top: -50%; left: -50%;
    width: 200%; height: 200%;
    background: radial-gradient(ellipse at 60% 40%, rgba(56,189,248,0.06) 0%, transparent 60%);
    pointer-events: none;
  }
  .hero h1 {
    font-family: 'Space Mono', monospace;
    font-size: clamp(1.2rem, 5vw, 1.8rem);
    font-weight: 700;
    color: #38bdf8;
    margin: 0 0 6px 0;
    letter-spacing: -0.5px;
  }
  .hero p {
    font-size: 0.85rem;
    color: #64748b;
    margin: 0;
  }

  /* Score card */
  .stock-card {
    background: #111827;
    border: 1px solid #1e293b;
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 10px;
    transition: border-color 0.2s;
  }
  .stock-card:hover { border-color: #38bdf8; }
  .stock-card.strong { border-left: 4px solid #22c55e; }
  .stock-card.buy    { border-left: 4px solid #38bdf8; }
  .stock-card.watch  { border-left: 4px solid #f59e0b; }

  .card-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 10px;
  }
  .sym {
    font-family: 'Space Mono', monospace;
    font-size: 1.05rem;
    font-weight: 700;
    color: #f1f5f9;
  }
  .price {
    font-family: 'Space Mono', monospace;
    font-size: 0.9rem;
    color: #94a3b8;
  }
  .score-badge {
    font-family: 'Space Mono', monospace;
    font-size: 0.8rem;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 20px;
    display: inline-block;
  }
  .score-strong { background: #14532d; color: #86efac; }
  .score-buy    { background: #0c4a6e; color: #7dd3fc; }
  .score-watch  { background: #451a03; color: #fcd34d; }

  .change-pos { color: #22c55e; font-weight: 600; }
  .change-neg { color: #ef4444; font-weight: 600; }

  /* Signal pills */
  .pills { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 8px; }
  .pill {
    font-size: 0.7rem;
    padding: 2px 8px;
    border-radius: 20px;
    font-weight: 500;
  }
  .pill-on  { background: #052e16; color: #4ade80; border: 1px solid #166534; }
  .pill-off { background: #1c1917; color: #57534e; border: 1px solid #292524; }

  /* Metric strip */
  .metrics {
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
    margin-top: 8px;
  }
  .metric {
    font-size: 0.72rem;
    color: #64748b;
  }
  .metric span { color: #cbd5e1; font-family: 'Space Mono', monospace; }

  /* Summary stats */
  .stat-row {
    display: flex;
    gap: 10px;
    margin-bottom: 18px;
    flex-wrap: wrap;
  }
  .stat-box {
    flex: 1;
    min-width: 80px;
    background: #111827;
    border: 1px solid #1e293b;
    border-radius: 10px;
    padding: 12px 10px;
    text-align: center;
  }
  .stat-num {
    font-family: 'Space Mono', monospace;
    font-size: 1.4rem;
    font-weight: 700;
  }
  .stat-label { font-size: 0.7rem; color: #64748b; margin-top: 2px; }
  .green { color: #22c55e; } .blue { color: #38bdf8; }
  .amber { color: #f59e0b; } .slate { color: #94a3b8; }

  /* Button */
  .stButton > button {
    background: linear-gradient(135deg, #0ea5e9, #2563eb) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.6rem 1.4rem !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    width: 100% !important;
    letter-spacing: 0.3px;
  }
  .stButton > button:hover {
    background: linear-gradient(135deg, #38bdf8, #3b82f6) !important;
  }

  /* Selectbox / slider */
  .stSelectbox label, .stSlider label { color: #94a3b8 !important; font-size: 0.85rem !important; }

  /* Scrollable results */
  .results-scroll { max-height: 72vh; overflow-y: auto; padding-right: 4px; }

  /* Disclaimer */
  .disclaimer {
    background: #1c1917;
    border: 1px solid #292524;
    border-radius: 8px;
    padding: 10px 14px;
    font-size: 0.72rem;
    color: #57534e;
    margin-top: 18px;
    line-height: 1.5;
  }

  /* Hide default Streamlit elements */
  #MainMenu, footer, header { visibility: hidden; }
  .stDeployButton { display: none; }
</style>
""", unsafe_allow_html=True)

# ── Symbol List ────────────────────────────────────────────────────────────
SYMBOLS = [
    "RELIANCE","TCS","HDFCBANK","BHARTIARTL","ICICIBANK","INFOSYS","SBIN",
    "HINDUNILVR","ITC","LT","KOTAKBANK","AXISBANK","BAJFINANCE","MARUTI",
    "SUNPHARMA","TITAN","HCLTECH","WIPRO","ADANIENT","ONGC","NTPC","POWERGRID",
    "ULTRACEMCO","ASIANPAINT","BAJAJFINSV","NESTLEIND","COALINDIA","JSWSTEEL",
    "TATASTEEL","HINDALCO","DRREDDY","CIPLA","EICHERMOT","HEROMOTOCO","GRASIM",
    "BPCL","TATACONSUM","BRITANNIA","ADANIPORTS","APOLLOHOSP","INDUSINDBK",
    "TATAMOTORS","TECHM","LTIM","M&M","HDFCLIFE","SBILIFE","BAJAJ-AUTO",
    "DIVISLAB","SIEMENS","ABB","AMBUJACEM","HAVELLS","PIDILITIND","MUTHOOTFIN",
    "DMART","SRF","TORNTPHARM","BERGEPAINT","GODREJCP","LUPIN","BOSCHLTD",
    "TATAELXSI","NAUKRI","PIIND","AUROPHARMA","CUMMINSIND","DABUR","ICICIPRULI",
    "BANKBARODA","CHOLAFIN","COLPAL","MARICO","GODREJPROP","JUBLFOOD","VOLTAS",
    "TORNTPOWER","TVSMOTOR","IDFCFIRSTB","HDFCAMC","ICICIGI","HINDPETRO",
    "POLYCAB","DIXON","PERSISTENT","COFORGE","LTTS","KPITTECH","MPHASIS",
    "ZOMATO","IRCTC","IRFC","REC","PFC","NHPC","TATAPOWER","ADANIGREEN",
    "NMDC","GMRINFRA","CONCOR","ESCORTS","ASHOKLEY","HINDCOPPER","MOIL",
    "ATGL","IGL","GUJGASLTD","GAIL","PETRONET","BANDHANBNK","FEDERALBNK",
    "KARURVYSYA","MANAPPURAM","PHOENIXLTD","OBEROIRLTY","PRESTIGE","BRIGADE",
    "LALPATHLAB","METROPOLIS","FORTIS","MAXHEALTH","ZYDUSLIFE","ALKEM",
    "NATCOPHARM","GRANULES","AARTIIND","DEEPAKNTR","TATACHEM","GHCL",
    "WHIRLPOOL","CROMPTON","MINDA","ENDURANCE","BALKRISIND","APOLLOTYRE","MRF",
    "TRENT","JKCEMENT","RAMCOCEM","APLAPOLLO","RATNAMANI","JINDALSTEL",
    "INDIAMART","MCXINDIA","BSE","BSOFT","TANLA","MASTEK","ZENSAR",
]
SYMBOLS = list(dict.fromkeys(SYMBOLS))

# ── SuperTrend helper ──────────────────────────────────────────────────────
def supertrend(df, period=10, mult=3.0):
    hl2  = (df["High"] + df["Low"]) / 2
    atr  = ta.volatility.AverageTrueRange(df["High"], df["Low"], df["Close"], window=period).average_true_range()
    ub   = hl2 + mult * atr
    lb   = hl2 - mult * atr
    st   = pd.Series(index=df.index, dtype=float)
    dire = pd.Series(index=df.index, dtype=int)
    for i in range(1, len(df)):
        pc  = df["Close"].iloc[i-1]
        cc  = df["Close"].iloc[i]
        pst = st.iloc[i-1] if not pd.isna(st.iloc[i-1]) else lb.iloc[i]
        _lb = lb.iloc[i] if lb.iloc[i] > pst or pc < pst else pst
        _ub = ub.iloc[i] if ub.iloc[i] < pst or pc > pst else pst
        if pd.isna(st.iloc[i-1]):
            dire.iloc[i] = 1; st.iloc[i] = _lb
        elif pst == _ub:
            if cc <= _ub: dire.iloc[i] = -1; st.iloc[i] = _ub
            else:         dire.iloc[i] =  1; st.iloc[i] = _lb
        else:
            if cc >= _lb: dire.iloc[i] =  1; st.iloc[i] = _lb
            else:         dire.iloc[i] = -1; st.iloc[i] = _ub
    return dire

# ── Scan one stock ─────────────────────────────────────────────────────────
def scan(symbol):
    try:
        df = yf.download(f"{symbol}.NS", period="1y", interval="1d",
                         auto_adjust=True, progress=False, timeout=8)
        if df is None or len(df) < 60: return None
        df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]
        df.dropna(inplace=True)

        close, high, low, vol = df["Close"], df["High"], df["Low"], df["Volume"]
        lc = float(close.iloc[-1]); pc = float(close.iloc[-2])
        lh = float(high.iloc[-1]);  ll = float(low.iloc[-1])
        lv = float(vol.iloc[-1]);   av = float(vol.iloc[-21:-1].mean())
        wh = float(high.rolling(252).max().iloc[-1])

        score = 0; sigs = {}

        # 1 RSI
        rsi = ta.momentum.RSIIndicator(close, 14).rsi()
        r, rp = float(rsi.iloc[-1]), float(rsi.iloc[-2])
        ok = 55 <= r <= 75 and r > rp
        if ok: score += 1
        sigs["RSI"] = ok

        # 2 MACD
        m = ta.trend.MACD(close)
        ml, sl, h = m.macd(), m.macd_signal(), m.macd_diff()
        cross = float(ml.iloc[-1]) > float(sl.iloc[-1]) and float(ml.iloc[-2]) <= float(sl.iloc[-2])
        bull  = float(h.iloc[-1]) > 0 and float(h.iloc[-1]) > float(h.iloc[-2])
        ok = cross or bull
        if ok: score += 1
        sigs["MACD"] = ok

        # 3 Volume
        vr = lv / av if av > 0 else 0
        ok = vr >= 1.5
        if ok: score += 1
        sigs["Volume"] = ok

        # 4 EMA Stack
        e9  = float(ta.trend.EMAIndicator(close, 9).ema_indicator().iloc[-1])
        e21 = float(ta.trend.EMAIndicator(close, 21).ema_indicator().iloc[-1])
        e50 = float(ta.trend.EMAIndicator(close, 50).ema_indicator().iloc[-1])
        ok  = lc > e9 > e21 > e50
        if ok: score += 1
        sigs["EMA Stack"] = ok

        # 5 ADX
        adx = float(ta.trend.ADXIndicator(high, low, close, 14).adx().iloc[-1])
        ok  = adx >= 25
        if ok: score += 1
        sigs["ADX"] = ok

        # 6 BB
        bb  = ta.volatility.BollingerBands(close, 20, 2)
        bup = float(bb.bollinger_hband().iloc[-1])
        blo = float(bb.bollinger_lband().iloc[-1])
        bp  = (lc - blo) / (bup - blo) if (bup - blo) > 0 else 0
        ok  = bp >= 0.85
        if ok: score += 1
        sigs["BB Break"] = ok

        # 7 SuperTrend
        try:
            dire = supertrend(df)
            ok   = int(dire.iloc[-1]) == 1
        except: ok = False
        if ok: score += 1
        sigs["SuperTrend"] = ok

        # 8 Close near High
        dr = lh - ll
        cp = (lc - ll) / dr if dr > 0 else 0
        ok = cp >= 0.80
        if ok: score += 1
        sigs["Near High"] = ok

        # 9 52W proximity
        gap = (wh - lc) / wh * 100
        ok  = gap <= 5.0
        if ok: score += 1
        sigs["52W High"] = ok

        # 10 Green candle
        chg = (lc - pc) / pc * 100
        ok  = chg >= 0.3
        if ok: score += 1
        sigs["Green Day"] = ok

        return dict(symbol=symbol, close=lc, change=chg, score=score,
                    signals=sigs, rsi=r, adx=adx, vol_ratio=vr, gap52=gap)
    except:
        return None

# ── Card renderer ──────────────────────────────────────────────────────────
def render_card(r):
    s = r["score"]
    cls = "strong" if s >= 8 else ("buy" if s >= 6 else "watch")
    badge_cls = "score-strong" if s >= 8 else ("score-buy" if s >= 6 else "score-watch")
    label = "🔥 STRONG BUY" if s >= 8 else ("✅ BUY" if s >= 6 else "⚠️ WATCH")
    chg_cls = "change-pos" if r["change"] >= 0 else "change-neg"
    chg_str = f"+{r['change']:.2f}%" if r["change"] >= 0 else f"{r['change']:.2f}%"

    pills_html = ""
    for name, active in r["signals"].items():
        cls2 = "pill-on" if active else "pill-off"
        pills_html += f'<span class="pill {cls2}">{name}</span>'

    st.markdown(f"""
    <div class="stock-card {cls}">
      <div class="card-top">
        <div>
          <div class="sym">{r['symbol']}</div>
          <div class="price">₹{r['close']:,.2f} &nbsp; <span class="{chg_cls}">{chg_str}</span></div>
        </div>
        <div style="text-align:right">
          <div class="score-badge {badge_cls}">{s}/10</div>
          <div style="font-size:0.72rem;color:#64748b;margin-top:4px">{label}</div>
        </div>
      </div>
      <div class="metrics">
        <div class="metric">RSI <span>{r['rsi']:.1f}</span></div>
        <div class="metric">ADX <span>{r['adx']:.1f}</span></div>
        <div class="metric">Vol <span>{r['vol_ratio']:.1f}x</span></div>
        <div class="metric">52W Gap <span>{r['gap52']:.1f}%</span></div>
      </div>
      <div class="pills">{pills_html}</div>
    </div>
    """, unsafe_allow_html=True)

# ── UI ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <h1>🚀 Nifty 500 Breakout Scanner</h1>
  <p>Screens 130+ stocks · 10 indicators · Live NSE data</p>
</div>
""", unsafe_allow_html=True)

col1, col2 = st.columns([2, 1])
with col1:
    min_score = st.slider("Minimum Score", 4, 10, 6, 1)
with col2:
    top_n = st.selectbox("Show Top", [10, 20, 30, 50], index=1)

run = st.button("⚡ Scan Now")

st.markdown("""
<div class="disclaimer">
  ⚠️ For educational &amp; research use only. Not financial advice.
  Run after 3:30 PM IST for best results. Data via Yahoo Finance.
</div>
""", unsafe_allow_html=True)

if run:
    results = []
    prog = st.progress(0, text="Starting scan…")
    total = len(SYMBOLS)

    for i, sym in enumerate(SYMBOLS):
        prog.progress((i + 1) / total, text=f"Scanning {sym}…")
        r = scan(sym)
        if r and r["score"] >= min_score:
            results.append(r)

    prog.empty()
    results.sort(key=lambda x: (x["score"], x["vol_ratio"]), reverse=True)
    picks = results[:top_n]

    strong = sum(1 for r in results if r["score"] >= 8)
    buy    = sum(1 for r in results if 6 <= r["score"] < 8)
    watch  = sum(1 for r in results if 4 <= r["score"] < 6)

    st.markdown(f"""
    <div class="stat-row">
      <div class="stat-box"><div class="stat-num green">{strong}</div><div class="stat-label">🔥 Strong Buy</div></div>
      <div class="stat-box"><div class="stat-num blue">{buy}</div><div class="stat-label">✅ Buy</div></div>
      <div class="stat-box"><div class="stat-num amber">{watch}</div><div class="stat-label">⚠️ Watch</div></div>
      <div class="stat-box"><div class="stat-num slate">{len(results)}</div><div class="stat-label">Total Found</div></div>
    </div>
    """, unsafe_allow_html=True)

    if picks:
        st.markdown(f"<p style='color:#64748b;font-size:0.8rem;margin-bottom:10px'>Showing top {len(picks)} candidates — sorted by score + volume</p>", unsafe_allow_html=True)
        st.markdown('<div class="results-scroll">', unsafe_allow_html=True)
        for r in picks:
            render_card(r)
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.markdown("<p style='color:#64748b;text-align:center;padding:40px'>No stocks matched your filters today. Try lowering the minimum score.</p>", unsafe_allow_html=True)
