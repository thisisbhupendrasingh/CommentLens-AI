"""
CommentLens AI — Global Styles
"""

GLOBAL_CSS = """
<style>
/* ── Import fonts ─────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

/* ── Reset & base ─────────────────────── */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: #080808 !important;
    color: #e8e8e8;
}

/* Hide Streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1.5rem !important; padding-bottom: 2rem !important; }

/* ── Typography ───────────────────────── */
h1, h2, h3 {
    font-family: 'Syne', sans-serif !important;
    letter-spacing: -0.02em;
}

/* ── Scrollbar ────────────────────────── */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: #111; }
::-webkit-scrollbar-thumb { background: #333; border-radius: 10px; }

/* ── Stremlit input fields ────────────── */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    background: #111111 !important;
    border: 1px solid #2a2a2a !important;
    color: #e8e8e8 !important;
    border-radius: 10px !important;
    font-family: 'DM Sans', sans-serif !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #00d4ff !important;
    box-shadow: 0 0 0 2px rgba(0, 212, 255, 0.15) !important;
}

/* ── Buttons ──────────────────────────── */
.stButton > button {
    background: linear-gradient(135deg, #00d4ff, #0066ff) !important;
    color: #000 !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.5rem 1.5rem !important;
    transition: all 0.2s ease !important;
    letter-spacing: 0.02em;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 20px rgba(0, 212, 255, 0.3) !important;
}

/* ── Sidebar ──────────────────────────── */
[data-testid="stSidebar"] {
    background: #0e0e0e !important;
    border-right: 1px solid #1e1e1e !important;
}

/* ── Dividers ─────────────────────────── */
hr { border-color: #1e1e1e !important; }

/* ── Metric labels ────────────────────── */
[data-testid="stMetricLabel"] { color: #888 !important; font-size: 0.75rem !important; }
[data-testid="stMetricValue"] { font-family: 'Syne', sans-serif !important; }

/* ── Selectbox ────────────────────────── */
.stSelectbox > div > div {
    background: #111 !important;
    border-color: #2a2a2a !important;
    border-radius: 10px !important;
    color: #e8e8e8 !important;
}

/* ── Spinner ──────────────────────────── */
.stSpinner { color: #00d4ff !important; }
</style>
"""
