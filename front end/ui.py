import streamlit as st


def load_css():
    st.markdown("""
    <style>

    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    :root {
        --bg: #07111f;
        --panel: #0d1b2d;
        --panel2: #10243a;
        --line: #1e3853;
        --blue: #27a7ff;
        --cyan: #36d6e7;
        --text: #e8f1fb;
        --muted: #91a8bf;
    }

    /* General Layout */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: radial-gradient(circle at 80% 0%, #102b48 0%, #07111f 42%, #050c16 100%);
        color: var(--text);
    }

    [data-testid="stHeader"] {
        background: rgba(5, 12, 22, .75);
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1440px;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: #081525;
        border-right: 1px solid #19334d;
    }

    [data-testid="stSidebar"] * {
        color: #dce9f7;
    }

    [data-testid="stSidebarNav"] {
        padding-top: 15px;
    }

    [data-testid="stSidebarNav"] a {
        border-radius: 10px;
        padding: 10px 14px;
        margin: 4px 0;
        transition: all 0.2s ease;
    }

    [data-testid="stSidebarNav"] a:hover {
        background: #163653;
        border-left: 3px solid #27a7ff;
    }

    [data-testid="stSidebar"] a:hover {
        background: #122b45;
    }

    /* Headings */
    h1, h2, h3 {
        color: #f2f7ff !important;
        letter-spacing: -.4px;
    }

    p, label, .stMarkdown {
        color: #c6d5e5;
    }

    /* Hero Section */
    .hero {
        padding: 25px 28px;
        border: 1px solid #214767;
        border-radius: 18px;
        background: linear-gradient(115deg, rgba(18,52,82,.95), rgba(10,25,43,.96));
        box-shadow: 0 12px 35px rgba(0,0,0,.22);
        margin-bottom: 22px;
    }

    .hero-kicker {
        color: #52c6ff;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 2px;
        text-transform: uppercase;
    }

    .hero-title {
        color: #f5f9ff;
        font-size: 30px;
        font-weight: 800;
        margin: 7px 0 5px;
    }

    .hero-sub {
        color: #a9bfd4;
        font-size: 14px;
        margin: 0;
    }

    /* Metric Cards */
    .metric-card {
        background: linear-gradient(145deg, #10243a, #0b192a);
        border: 1px solid #1d3a56;
        border-radius: 15px;
        padding: 18px 20px;
        min-height: 112px;
    }

    .metric-label {
        color: #91a8bf;
        font-size: 12px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    .metric-value {
        color: #f4f8ff;
        font-size: 30px;
        font-weight: 800;
        margin-top: 7px;
    }

    .metric-note {
        color: #5bc4ff;
        font-size: 11px;
        margin-top: 3px;
    }

    /* Section Labels */
    .section-label {
        color: #59c4ff;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin: 18px 0 8px;
    }

    /* Information Cards */
    .info-card {
        background: #0d1b2d;
        border: 1px solid #1c3852;
        border-radius: 14px;
        padding: 17px 19px;
        margin: 8px 0;
    }

    .info-card h4 {
        color: #eef6ff;
        margin: 0 0 7px;
        font-size: 15px;
    }

    .info-card p {
        color: #a9bfd4;
        margin: 0;
        font-size: 13px;
        line-height: 1.6;
    }

    /* Status */
    .status-pill {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 11px;
        font-weight: 700;
        background: #163d5d;
        color: #79d0ff;
    }

    /* Streamlit Metrics */
    div[data-testid="stMetric"] {
        background: #0d1b2d;
        border: 1px solid #1c3852;
        border-radius: 14px;
        padding: 14px 16px;
    }

    div[data-testid="stMetric"] label {
        color: #9bb2c9 !important;
    }

    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #f2f7ff !important;
    }

    /* Buttons */
    .stButton > button,
    .stDownloadButton > button {
        background: linear-gradient(90deg, #087fce, #16a8df);
        color: white;
        border: 0;
        border-radius: 9px;
        font-weight: 700;
        padding: .55rem 1.1rem;
        transition: all 0.25s ease;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(39, 167, 255, 0.25);
        border: 1px solid #70d5ff;
        color: white;
    }

    /* Input Fields */
    input, textarea, [data-baseweb="select"] > div {
        background: #0b1a2b !important;
        color: #eaf4ff !important;
        border-color: #254765 !important;
        border-radius: 8px !important;
    }

    input:focus, textarea:focus {
        border: 1px solid #27a7ff !important;
        box-shadow: 0 0 0 2px rgba(39, 167, 255, 0.15) !important;
    }

    /* Data Tables */
    [data-testid="stDataFrame"] {
        border: 1px solid #1c3852;
        border-radius: 12px;
        overflow: hidden;
    }

    /* Divider */
    hr {
        border-color: #1b344d;
    }

    </style>
    """, unsafe_allow_html=True)


def page_header(title, subtitle, kicker="SECURITY OPERATIONS CENTER"):
    st.markdown(f"""
    <div class="hero">
        <div class="hero-kicker">{kicker}</div>
        <div class="hero-title">{title}</div>
        <p class="hero-sub">{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


def metric_card(label, value, note=""):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-note">{note}</div>
    </div>
    """, unsafe_allow_html=True)