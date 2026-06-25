FA_CDN = '<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css" crossorigin="anonymous"/>'

CSS = """
<style>
/* ══════════════════════════════════════════════════════
   TERRASCORE — Premium UI Design System
   Palette : #0f172a (night) · #1e40af (ocean) · #059669 (forest)
   ══════════════════════════════════════════════════════ */

@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

/* ── Reset & Base ─────────────────────────────────── */
html, body, [class*="css"], .stApp {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    background-color: #f0f4f8 !important;
}
#MainMenu, footer, header { visibility: hidden; }

/* ── Scrollbar ───────────────────────────────────── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #f0f4f8; }
::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 10px; }
::-webkit-scrollbar-thumb:hover { background: #94a3b8; }

/* ══════════════════════════════════════════════════
   SIDEBAR
   ══════════════════════════════════════════════════ */
section[data-testid="stSidebar"] {
    background: linear-gradient(160deg, #0f172a 0%, #1e293b 60%, #0f2744 100%) !important;
    border-right: 1px solid rgba(255,255,255,.06) !important;
    min-width: 260px !important;
    max-width: 320px !important;
    transform: none !important;
    visibility: visible !important;
    display: block !important;
}
section[data-testid="stSidebar"][aria-expanded="false"] {
    min-width: 260px !important;
    max-width: 320px !important;
    margin-left: 0 !important;
}
/* Hide the collapse toggle button */
button[data-testid="collapsedControl"],
button[kind="header"] {
    display: none !important;
}
section[data-testid="stSidebar"] > div { padding-top: 0 !important; }
section[data-testid="stSidebar"] * { color: #e2e8f0 !important; }
section[data-testid="stSidebar"] .stSelectbox label,
section[data-testid="stSidebar"] .stMultiSelect label {
    font-size: .78rem !important;
    font-weight: 600 !important;
    letter-spacing: .06em !important;
    text-transform: uppercase !important;
    color: #94a3b8 !important;
}
section[data-testid="stSidebar"] [data-baseweb="select"] > div,
section[data-testid="stSidebar"] [data-baseweb="tag"] {
    background: rgba(255,255,255,.07) !important;
    border: 1px solid rgba(255,255,255,.1) !important;
    border-radius: 8px !important;
}
section[data-testid="stSidebar"] .stButton > button {
    background: rgba(239,68,68,.15) !important;
    border: 1px solid rgba(239,68,68,.3) !important;
    color: #fca5a5 !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    transition: all .2s !important;
}
section[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(239,68,68,.3) !important;
    transform: translateY(-1px) !important;
}
section[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,.08) !important;
}

/* ── Sidebar logo zone ── */
.sb-logo {
    padding: 1.8rem 1rem 1.2rem;
    text-align: center;
    border-bottom: 1px solid rgba(255,255,255,.07);
    margin-bottom: 1rem;
}
.sb-logo .logo-icon {
    width: 52px; height: 52px;
    background: linear-gradient(135deg, #1e40af, #059669);
    border-radius: 14px;
    display: inline-flex; align-items: center; justify-content: center;
    font-size: 1.5rem; margin-bottom: .6rem;
    box-shadow: 0 4px 20px rgba(30,64,175,.4);
}
.sb-logo .logo-name {
    font-size: 1.2rem; font-weight: 800;
    color: #f8fafc !important;
    letter-spacing: -.5px;
}
.sb-logo .logo-sub {
    font-size: .72rem; color: #64748b !important;
    margin-top: .1rem; font-weight: 500;
}

/* ── Sidebar role badge ── */
.role-badge {
    display: flex; align-items: center; gap: .65rem;
    background: rgba(255,255,255,.06);
    border: 1px solid rgba(255,255,255,.1);
    border-radius: 12px;
    padding: .7rem 1rem;
    margin: 0 .5rem .5rem;
}
.role-badge .rb-icon {
    width: 34px; height: 34px;
    border-radius: 9px;
    display: flex; align-items: center; justify-content: center;
    font-size: .95rem; flex-shrink: 0;
}
.role-badge .rb-label { font-size: .7rem; color: #64748b !important; font-weight: 600; text-transform: uppercase; letter-spacing: .05em; }
.role-badge .rb-name  { font-size: .88rem; color: #f1f5f9 !important; font-weight: 700; margin-top: .05rem; }

/* ══════════════════════════════════════════════════
   LOGIN PAGE
   ══════════════════════════════════════════════════ */
.login-wrapper {
    min-height: 88vh;
    display: flex; align-items: center; justify-content: center;
    background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 50%, #0d4a3a 100%);
    border-radius: 20px;
    padding: 2rem;
    position: relative;
    overflow: hidden;
}
.login-wrapper::before {
    content: '';
    position: absolute; inset: 0;
    background: radial-gradient(ellipse at 30% 50%, rgba(30,64,175,.25) 0%, transparent 60%),
                radial-gradient(ellipse at 70% 50%, rgba(5,150,105,.2) 0%, transparent 60%);
}
.login-card {
    position: relative; z-index: 2;
    background: rgba(255,255,255,.07);
    backdrop-filter: blur(24px);
    -webkit-backdrop-filter: blur(24px);
    border: 1px solid rgba(255,255,255,.15);
    border-radius: 24px;
    padding: 2.8rem 2.5rem 2.2rem;
    width: 100%; max-width: 420px;
    box-shadow: 0 32px 80px rgba(0,0,0,.4);
    text-align: center;
}
.login-card .lc-icon {
    width: 68px; height: 68px;
    background: linear-gradient(135deg, #1e40af, #059669);
    border-radius: 20px;
    display: inline-flex; align-items: center; justify-content: center;
    font-size: 2rem; color: white;
    margin-bottom: 1.2rem;
    box-shadow: 0 8px 32px rgba(30,64,175,.5);
}
.login-card h2 {
    font-size: 2rem; font-weight: 800;
    color: #ffffff; margin: 0 0 .3rem;
    letter-spacing: -.5px;
}
.login-card .lc-sub {
    color: #94a3b8; font-size: .88rem;
    margin-bottom: 1.8rem; line-height: 1.5;
}
.demo-pill {
    display: inline-flex; align-items: center; gap: .4rem;
    background: rgba(30,64,175,.2);
    border: 1px solid rgba(30,64,175,.4);
    border-radius: 20px; padding: .3rem .8rem;
    font-size: .78rem; color: #93c5fd !important;
    margin: .25rem; cursor: default;
    transition: all .2s;
}
.demo-pill:hover { background: rgba(30,64,175,.35); }

/* ══════════════════════════════════════════════════
   HEADER BANNER
   ══════════════════════════════════════════════════ */
.ts-header {
    background: linear-gradient(120deg, #1e40af 0%, #0d5c8e 45%, #059669 100%);
    border-radius: 20px;
    padding: 1.8rem 2.2rem;
    margin-bottom: 1.6rem;
    color: white;
    box-shadow: 0 8px 40px rgba(30,64,175,.3);
    position: relative;
    overflow: hidden;
}
.ts-header::after {
    content: '';
    position: absolute; top: -40px; right: -40px;
    width: 200px; height: 200px;
    background: rgba(255,255,255,.06);
    border-radius: 50%;
}
.ts-header::before {
    content: '';
    position: absolute; bottom: -60px; right: 120px;
    width: 140px; height: 140px;
    background: rgba(255,255,255,.04);
    border-radius: 50%;
}
.ts-header h1 {
    font-size: 1.9rem; font-weight: 800;
    margin: 0; letter-spacing: -.5px;
    position: relative; z-index: 1;
    display: flex; align-items: center; gap: .7rem;
}
.ts-header h1 i { font-size: 1.6rem; opacity: .9; }
.ts-header p {
    margin: .4rem 0 0;
    font-size: .9rem; opacity: .8;
    position: relative; z-index: 1;
    font-weight: 400;
}

/* ══════════════════════════════════════════════════
   KPI CARDS
   ══════════════════════════════════════════════════ */
.kpi-grid { display: flex; gap: .9rem; flex-wrap: wrap; margin-bottom: 1.6rem; }
.kpi-card {
    flex: 1; min-width: 155px;
    background: #ffffff;
    border-radius: 16px;
    padding: 1.2rem 1.4rem 1rem;
    box-shadow: 0 1px 3px rgba(0,0,0,.06), 0 4px 16px rgba(0,0,0,.07);
    border: 1px solid rgba(0,0,0,.05);
    position: relative; overflow: hidden;
    transition: transform .22s cubic-bezier(.34,1.56,.64,1), box-shadow .22s;
}
.kpi-card::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0;
    height: 3px;
    background: var(--kpi-color, #1e40af);
    border-radius: 16px 16px 0 0;
}
.kpi-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 4px 8px rgba(0,0,0,.06), 0 12px 32px rgba(0,0,0,.12);
}
.kpi-card .kpi-icon {
    position: absolute; top: 1rem; right: 1.1rem;
    font-size: 2rem;
    color: var(--kpi-color, #1e40af);
    opacity: .09;
}
.kpi-card .kpi-label {
    font-size: .72rem; font-weight: 700;
    color: #94a3b8; letter-spacing: .07em;
    text-transform: uppercase; margin-bottom: .5rem;
}
.kpi-card .kpi-value {
    font-size: 1.75rem; font-weight: 800;
    color: #0f172a; line-height: 1;
}
.kpi-card .kpi-accent {
    font-size: .8rem; font-weight: 600;
    color: var(--kpi-color, #1e40af);
    margin-top: .3rem;
}

/* ══════════════════════════════════════════════════
   SECTION TITLE
   ══════════════════════════════════════════════════ */
.section-title {
    font-size: 1rem; font-weight: 700;
    color: #0f172a;
    display: flex; align-items: center; gap: .5rem;
    margin: 1.4rem 0 .8rem;
    padding-bottom: .5rem;
    border-bottom: 2px solid #e2e8f0;
}
.section-title i { color: #1e40af; font-size: .9rem; }

/* ══════════════════════════════════════════════════
   SCORE BADGES
   ══════════════════════════════════════════════════ */
.score-pill {
    display: inline-flex; align-items: center; gap: .35rem;
    padding: .3rem .9rem;
    border-radius: 20px;
    font-weight: 700; font-size: .82rem;
}
.score-green  { background: #dcfce7; color: #166534; }
.score-yellow { background: #fef9c3; color: #854d0e; }
.score-orange { background: #ffedd5; color: #9a3412; }
.score-red    { background: #fee2e2; color: #991b1b; }

/* ══════════════════════════════════════════════════
   ALERT BOXES
   ══════════════════════════════════════════════════ */
.alert-box {
    display: flex; align-items: flex-start; gap: .75rem;
    background: #fffbeb;
    border: 1px solid #fde68a;
    border-radius: 12px;
    padding: 1rem 1.2rem;
    margin: .8rem 0;
    font-size: .88rem; line-height: 1.5;
    color: #78350f;
}
.alert-box i { font-size: 1.1rem; color: #d97706; margin-top: .1rem; flex-shrink: 0; }
.alert-critical {
    background: #fff1f2;
    border-color: #fecdd3;
    color: #881337;
}
.alert-critical i { color: #e11d48; }

/* ══════════════════════════════════════════════════
   TABS
   ══════════════════════════════════════════════════ */
.stTabs [data-baseweb="tab-list"] {
    gap: .4rem;
    background: #e8edf4;
    border-radius: 14px;
    padding: .35rem;
    border: none !important;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: .86rem !important;
    padding: .5rem 1.1rem !important;
    color: #64748b !important;
    border: none !important;
    transition: all .18s !important;
}
.stTabs [aria-selected="true"] {
    background: #ffffff !important;
    color: #1e40af !important;
    box-shadow: 0 1px 6px rgba(0,0,0,.1) !important;
}

/* ══════════════════════════════════════════════════
   STREAMLIT WIDGET OVERRIDES
   ══════════════════════════════════════════════════ */
/* Metric tiles */
[data-testid="metric-container"] {
    background: #fff;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: .9rem 1.1rem !important;
    box-shadow: 0 1px 4px rgba(0,0,0,.05);
}
[data-testid="metric-container"] label {
    color: #64748b !important; font-size: .75rem !important;
    font-weight: 700 !important; text-transform: uppercase !important;
    letter-spacing: .06em !important;
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
    font-size: 1.45rem !important; font-weight: 800 !important; color: #0f172a !important;
}
/* Buttons */
.stButton > button {
    border-radius: 10px !important;
    font-weight: 600 !important;
    transition: all .2s !important;
}
/* Inputs */
.stTextInput > div > div > input,
.stSelectbox > div > div {
    border-radius: 10px !important;
    border: 1.5px solid #e2e8f0 !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
}
.stTextInput > div > div > input:focus {
    border-color: #1e40af !important;
    box-shadow: 0 0 0 3px rgba(30,64,175,.1) !important;
}
/* Dataframe */
[data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; }

/* ══════════════════════════════════════════════════
   ANIMATIONS
   ══════════════════════════════════════════════════ */
@keyframes fadeUp {
    from { opacity: 0; transform: translateY(14px); }
    to   { opacity: 1; transform: translateY(0); }
}
.ts-header, .kpi-grid, .section-title {
    animation: fadeUp .4s ease both;
}
.kpi-card { animation: fadeUp .4s ease both; }
.kpi-card:nth-child(1) { animation-delay: .05s; }
.kpi-card:nth-child(2) { animation-delay: .10s; }
.kpi-card:nth-child(3) { animation-delay: .15s; }
.kpi-card:nth-child(4) { animation-delay: .20s; }

@keyframes pulse { 0%,100%{opacity:1} 50%{opacity:.4} }
.loading-dot { display:inline-block; animation:pulse 1.2s infinite; }
</style>
<script>
(function forceSidebar() {
  function openSidebar() {
    // Click the expand button if sidebar is collapsed
    const btn = document.querySelector('[data-testid="collapsedControl"]');
    if (btn) { btn.click(); return; }
    // Also ensure sidebar element is visible
    const sb = document.querySelector('[data-testid="stSidebar"]');
    if (sb && sb.getAttribute('aria-expanded') === 'false') {
      sb.setAttribute('aria-expanded', 'true');
      sb.style.transform = 'none';
      sb.style.minWidth  = '260px';
    }
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', openSidebar);
  } else {
    setTimeout(openSidebar, 200);
  }
})();
</script>
"""
