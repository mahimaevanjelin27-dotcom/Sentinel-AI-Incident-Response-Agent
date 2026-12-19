"""Shared Sentinel visual system for the Streamlit frontend."""

import streamlit as st

from components import hero as build_hero, section_title, pill


_CSS = r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root{--bg:#080d18;--panel:#101827;--panel2:#141f31;--line:#26364c;--blue:#62a8ff;--cyan:#5de0df;--text:#edf3fb;--muted:#94a5ba;--green:#55d6a2;--amber:#f3bd69;--red:#ff7785;}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:radial-gradient(ellipse at 80% -15%,#1a3150 0%,transparent 42%),linear-gradient(145deg,#080d18 0%,#0b1220 55%,#080d18 100%);color:var(--text)}
[data-testid="stHeader"]{background:rgba(8,13,24,.72)}
.block-container{max-width:1480px;padding-top:2.1rem;padding-bottom:3rem}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0b1423,#09111d);border-right:1px solid #1e2d42}
[data-testid="stSidebar"]>div:first-child{padding-top:1.25rem}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{color:#aebed0}
[data-testid="stSidebarNav"]{padding-top:1rem}
[data-testid="stSidebarNav"] a{border-radius:10px;padding:9px 12px;margin:3px 0;color:#b9c8d9;transition:.18s}
[data-testid="stSidebarNav"] a:hover{background:#172943;color:#fff}
[data-testid="stSidebarNav"] a[aria-current="page"]{background:linear-gradient(90deg,rgba(73,145,232,.2),rgba(73,145,232,.06));border-left:3px solid var(--blue);color:#fff}
[data-testid="stSidebar"] hr{border-color:#24344a}
h1,h2,h3,h4{font-family:'Manrope',sans-serif!important;color:#f2f6fc!important;letter-spacing:-.035em}
h1{font-size:2rem!important}h2{font-size:1.45rem!important}h3{font-size:1.15rem!important}
p,li{color:#c0ccda;line-height:1.65}
small,.stCaption{color:var(--muted)!important}
.hero{position:relative;overflow:hidden;padding:28px 32px;border:1px solid #2a4564;border-radius:20px;background:linear-gradient(112deg,rgba(22,47,77,.96),rgba(13,24,41,.96) 70%);box-shadow:0 18px 45px rgba(0,0,0,.22);margin:0 0 25px}
.hero:after{content:'';position:absolute;width:260px;height:260px;right:-70px;top:-130px;border-radius:50%;border:1px solid rgba(105,183,255,.18);box-shadow:0 0 0 28px rgba(105,183,255,.035),0 0 0 58px rgba(105,183,255,.025)}
.hero-kicker{color:#79c6ff;font-size:10px;font-weight:800;letter-spacing:2px;text-transform:uppercase}
.hero-title{font:800 clamp(25px,3vw,34px)/1.2 'Manrope',sans-serif;color:#f4f8ff;margin:9px 0 7px;letter-spacing:-1.1px}
.hero-sub{color:#aebed0;font-size:14px;max-width:760px;margin:0}
.sx-hero{position:relative;overflow:hidden;padding:28px 32px;border:1px solid #2a4564;border-radius:20px;background:linear-gradient(112deg,rgba(22,47,77,.96),rgba(13,24,41,.96) 70%);box-shadow:0 18px 45px rgba(0,0,0,.22);margin:0 0 25px}
.sx-kicker{color:#79c6ff;font-size:10px;font-weight:800;letter-spacing:2px;text-transform:uppercase}
.sx-hero-title{font:800 clamp(25px,3vw,34px)/1.2 'Manrope',sans-serif;color:#f4f8ff;margin:9px 0 7px;letter-spacing:-1.1px}
.sx-hero-sub{color:#aebed0;font-size:14px;max-width:760px;margin:0}
.sx-section{display:flex;align-items:baseline;justify-content:space-between;gap:12px;margin:24px 0 12px;padding-bottom:9px;border-bottom:1px solid #24354a}
.sx-section-title{font:700 15px 'Manrope',sans-serif;color:#eaf2fc;letter-spacing:-.2px}
.sx-section-note{font-size:11px;color:#8296ad}
.sx-step{display:inline-grid;place-items:center;width:23px;height:23px;margin-right:9px;border-radius:7px;background:#172d48;color:#83c7ff;font-size:10px}
.stMetric,[data-testid="stMetric"]{background:linear-gradient(145deg,#131f31,#0f1928);border:1px solid #263950;border-radius:15px;padding:15px 17px;box-shadow:0 8px 24px rgba(0,0,0,.12)}
div[data-testid="stMetricLabel"]{color:#9eafc3!important;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.7px}
div[data-testid="stMetricValue"]{color:#f3f7fc!important;font:800 28px 'Manrope',sans-serif}
div[data-testid="stMetricDelta"]{font-size:11px}
.stButton>button,.stDownloadButton>button,[data-testid="stFormSubmitButton"]>button{border:1px solid #3c83c7;border-radius:10px;background:linear-gradient(105deg,#226ab2,#268fba);color:white;font-weight:700;min-height:2.55rem;transition:all .18s ease}
.stButton>button:hover,.stDownloadButton>button:hover,[data-testid="stFormSubmitButton"]>button:hover{border-color:#8bd4ff;background:linear-gradient(105deg,#2b7cc8,#2aa8c9);box-shadow:0 7px 20px rgba(39,132,201,.22);transform:translateY(-1px);color:white}
.stButton>button:focus,.stDownloadButton>button:focus{box-shadow:0 0 0 2px rgba(98,168,255,.25)}
input,textarea,[data-baseweb="select"]>div{background:#0d1828!important;color:#eaf2fc!important;border-color:#2a3d55!important;border-radius:9px!important}
[data-testid="stTextInput"] label,[data-testid="stTextArea"] label,[data-testid="stSelectbox"] label,[data-testid="stMultiSelect"] label,[data-testid="stDateInput"] label{color:#b7c6d8!important;font-size:12px;font-weight:600}
[data-testid="stDataFrame"],[data-testid="stTable"]{border:1px solid #263950;border-radius:13px;overflow:hidden}
[data-testid="stExpander"]{border:1px solid #293b52;border-radius:12px;background:rgba(16,24,39,.72)}
[data-testid="stExpander"] summary{color:#e6eef8;font-weight:600}
.stAlert{border-radius:12px;border:1px solid #30435a}
hr{border-color:#26364b!important}
.stTabs [data-baseweb="tab-list"]{gap:7px;border-bottom:1px solid #2a3b51}
.stTabs [data-baseweb="tab"]{border-radius:9px 9px 0 0;color:#9fb0c4;padding:9px 15px}
.stTabs [aria-selected="true"]{color:#83caff!important;border-bottom:2px solid #62a8ff!important}
.stProgress>div>div>div>div{background:linear-gradient(90deg,#3c91db,#5de0df)}
.dashboard-status{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;padding:12px 16px;margin:0 0 20px;border:1px solid #294a61;border-radius:12px;background:linear-gradient(100deg,#11263a,#101c2d)}
.status-online{color:#78dfb7;font-size:11px;font-weight:800;letter-spacing:1px}.dashboard-subtitle{color:#8fa5bc;font-size:11px}
.quick-card{min-height:150px;padding:19px;border:1px solid #2b4059;border-radius:14px;background:linear-gradient(145deg,#15263b,#101b2b);margin:8px 0 12px}.quick-card h4{font:700 15px 'Manrope',sans-serif;color:#8bcaff!important;margin:0 0 8px}.quick-card p{font-size:12px;color:#aebed0;line-height:1.65;margin:0}
.section-heading{color:#8bcaff;font:800 10px 'Manrope',sans-serif;letter-spacing:1.5px;text-transform:uppercase;margin:25px 0 11px}
.sx-pill{display:inline-flex;align-items:center;gap:6px;padding:5px 9px;border-radius:99px;border:1px solid #33465e;background:#182538;color:#c8d5e4;font-size:10px;font-weight:700;letter-spacing:.25px}
.sx-pill-same{background:#10342f;border-color:#236b5b;color:#8de0c3}.sx-pill-cross{background:#332a1c;border-color:#6b512d;color:#f2c77f}.sx-pill-unknown{background:#252c39;border-color:#475367;color:#bdc8d6}.sx-pill-danger{background:#3b202b;border-color:#783b4b;color:#ff9daa}.sx-pill-orange{background:#382b1d;border-color:#70502d;color:#f3c17e}.sx-pill-warn{background:#342d1d;border-color:#67542c;color:#f0d18b}.sx-pill-ok{background:#14352d;border-color:#286a55;color:#8be0bd}.sx-pill-info{background:#172f49;border-color:#315b80;color:#91caff}
.sx-dot{width:6px;height:6px;border-radius:50%;background:currentColor}
.sx-kpi{height:100%;padding:16px 18px;border-radius:15px;border:1px solid #2a3c53;background:linear-gradient(145deg,#142238,#101a29)}.sx-kpi-label{color:#9eb0c5;font-size:10px;font-weight:800;letter-spacing:1px;text-transform:uppercase}.sx-kpi-value{font:800 28px 'Manrope',sans-serif;color:#f4f8ff;margin-top:8px}.sx-kpi-note{font-size:11px;color:#8ea2b9;margin-top:3px}.sx-kpi-icon{font-size:17px}.sx-kpi-top{display:flex;justify-content:space-between;align-items:center}
.sx-card,.sx-block,.sx-report-sec{border:1px solid #293c53;background:linear-gradient(145deg,rgba(19,31,49,.95),rgba(14,23,37,.95));border-radius:13px;padding:16px 18px;margin:9px 0}.sx-card-title{font-weight:700;color:#eaf2fb;margin-bottom:7px}.sx-card-body,.sx-block-body{color:#aebed0;font-size:13px;line-height:1.65}.sx-block-label{font-size:10px;font-weight:800;letter-spacing:1px;text-transform:uppercase;color:#7fc4ff;margin-bottom:7px}.sx-callout{border-radius:12px;padding:13px 16px;margin:10px 0;border:1px solid #30445c;background:#14243a}.sx-callout-title{font-weight:700;color:#eaf2fb}.sx-callout-body{color:#adbed1;font-size:12px;margin-top:4px}.sx-callout-warn{border-color:#69532e;background:#2c261b}.sx-callout-danger{border-color:#713b4a;background:#301d27}.sx-callout-ok{border-color:#28624f;background:#142a25}.sx-callout-info{border-color:#315a7e;background:#14283d}
.sx-strip{display:flex;align-items:center;gap:12px;flex-wrap:wrap;padding:12px 15px;border:1px solid #293c53;border-radius:12px;background:#111d2d;margin:9px 0}.sx-strip-main{display:flex;gap:9px;align-items:center;flex:1}.sx-strip-id{font-weight:800;color:#80c5ff}.sx-strip-cat{font-weight:700;color:#e9f1fa}.sx-strip-pills{display:flex;gap:6px;flex-wrap:wrap}.sx-strip-date{font-size:11px;color:#8fa2b8}
.sx-table-wrap{overflow-x:auto;border:1px solid #293c53;border-radius:12px}.sx-table{width:100%;border-collapse:collapse;font-size:12px}.sx-table th{text-align:left;background:#17263a;color:#9fb4ca;padding:11px}.sx-table td{padding:10px 11px;border-top:1px solid #26374d;color:#c4d0de}.sx-td-id{color:#82c7ff!important;font-weight:700}.sx-td-desc{max-width:280px}.sx-td-date{white-space:nowrap;color:#91a4b9!important}
.sx-legend{display:grid;gap:8px;margin:10px 0}.sx-legend-item{display:flex;align-items:center;gap:10px;color:#aebed0;font-size:11px}.sx-evsum{display:flex;align-items:center;gap:7px;flex-wrap:wrap;margin:10px 0}.sx-evsum-count{font-weight:700;color:#e7f0fa;margin-right:4px}.sx-guide{border:1px solid #2a3d54;background:#111d2d;border-radius:12px;padding:14px 16px;margin:12px 0}.sx-guide-title{font-weight:700;color:#e8f1fb;margin-bottom:9px}.sx-guide-item{display:flex;align-items:center;gap:10px;margin:7px 0;font-size:11px;color:#aebed0}.sx-guide-foot{border-top:1px solid #293b50;padding-top:9px;margin-top:9px;color:#8498ae;font-size:10px}.sx-conf{display:inline-block;padding:4px 8px;border-radius:20px;font-size:10px;font-weight:800}.sx-conf-high{background:#17392f;color:#8be0bd}.sx-conf-medium{background:#3a301e;color:#f0cd83}.sx-conf-low{background:#3a222b;color:#ff9ba8}.sx-stated{color:#83caff;font-size:9px}
.sx-empty,.sx-chart-empty{border:1px dashed #354b64;border-radius:13px;padding:25px;text-align:center;color:#91a5bb;background:rgba(15,26,42,.55)}.sx-empty-icon{font-size:24px;margin-bottom:8px}.sx-empty-title{font-weight:700;color:#e7eff9}.sx-empty-body{font-size:12px;margin-top:5px}
.sx-kv-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:9px;margin:12px 0}.sx-kv{padding:11px 13px;border:1px solid #293c53;border-radius:10px;background:#111d2d}.sx-kv-label{color:#91a6bc;font-size:9px;font-weight:800;letter-spacing:.8px;text-transform:uppercase}.sx-kv-value{color:#e7eff9;font-size:12px;font-weight:600;margin-top:5px;overflow-wrap:anywhere}
.sx-report{border:1px solid #314963;border-radius:15px;padding:20px;background:linear-gradient(135deg,#172a42,#101b2c)}.sx-report-title{font:800 22px 'Manrope',sans-serif;color:#f2f7fd;margin:6px 0 12px}.sx-report-sec-title{font-weight:700;color:#e8f1fb;margin-bottom:7px}.sx-report-sec-body{font-size:12px;color:#afbed0;line-height:1.7;white-space:normal}.sx-report-banner{padding:9px 12px;border-radius:9px;background:#182d45;color:#a9d7ff;font-size:11px;margin:10px 0}.sx-action{display:flex;align-items:center;gap:12px;padding:12px;border:1px solid #2b3e55;border-radius:10px;margin:7px 0;background:#111e2e}.sx-action-num{color:#83c7ff;font-weight:800}.sx-action-text{flex:1;color:#c5d1df;font-size:12px}.sx-action-tag{font-size:10px}
@media(max-width:700px){.block-container{padding:1.2rem 1rem 2rem}.sx-hero,.hero{padding:22px}.sx-section{align-items:flex-start;flex-direction:column}.sx-strip-date{width:100%}}
</style>
"""


def load_css():
    st.markdown(_CSS, unsafe_allow_html=True)
    # Consistent product identity above Streamlit's built-in page navigation.
    st.sidebar.markdown(
        '<div style="padding:4px 4px 14px;border-bottom:1px solid #22344a;margin-bottom:8px">'
        '<div style="font:800 19px Manrope,sans-serif;color:#f0f6ff;letter-spacing:-.5px">◈ SENTINEL</div>'
        '<div style="font-size:10px;color:#7f9ab6;letter-spacing:1.5px;margin-top:3px">INCIDENT INTELLIGENCE</div>'
        '<div style="margin-top:11px"><span class="sx-pill sx-pill-ok"><span class="sx-dot"></span> WORKSPACE ACTIVE</span></div>'
        '</div>',
        unsafe_allow_html=True,
    )


def page_header(title, subtitle, kicker="SENTINEL · INCIDENT INTELLIGENCE"):
    st.markdown(build_hero(title, subtitle, kicker), unsafe_allow_html=True)


def section(title, caption="", step=""):
    st.markdown(section_title(title, caption, step), unsafe_allow_html=True)


def metric_card(label, value, note="", icon=""):
    from components import kpi_card
    st.markdown(kpi_card(label, value, note, icon), unsafe_allow_html=True)


def status_badge(label, kind="neutral"):
    st.markdown(pill(label, kind), unsafe_allow_html=True)
