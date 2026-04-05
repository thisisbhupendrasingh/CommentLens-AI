"""
CommentLens AI — Landing Page
Entry point of the app. Shows 3 video thumbnails for selection.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
from data.comments import VIDEO_META
from utils.styles import GLOBAL_CSS

st.set_page_config(
    page_title="CommentLens AI",
    page_icon="🔭",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Apply global styles ───────────────────────────────────────────────────────
st.markdown(GLOBAL_CSS, unsafe_allow_html=True)

# ── Landing page styles ───────────────────────────────────────────────────────
st.markdown("""
<style>
/* Hero section */
.hero-wrapper {
    text-align: center;
    padding: 3rem 0 2.5rem 0;
    position: relative;
}
.hero-logo {
    font-size: 3rem;
    margin-bottom: 0.5rem;
    filter: drop-shadow(0 0 30px rgba(0,212,255,0.4));
}
.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: clamp(2.5rem, 6vw, 4.5rem);
    font-weight: 800;
    background: linear-gradient(135deg, #00d4ff 0%, #ffffff 50%, #0066ff 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
    line-height: 1.1;
    letter-spacing: -0.03em;
}
.hero-tagline {
    font-family: 'DM Sans', sans-serif;
    font-size: 1.05rem;
    color: #666;
    margin-top: 0.75rem;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    font-weight: 300;
}
.hero-sub {
    font-size: 1rem;
    color: #888;
    margin-top: 0.5rem;
    max-width: 500px;
    margin-left: auto;
    margin-right: auto;
}
.section-label {
    font-family: 'Syne', sans-serif;
    font-size: 0.7rem;
    text-transform: uppercase;
    letter-spacing: 0.2em;
    color: #444;
    margin-bottom: 2rem;
    text-align: center;
}

/* Video cards */
.video-card {
    background: #0e0e0e;
    border: 1px solid #1e1e1e;
    border-radius: 18px;
    overflow: hidden;
    transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1);
    cursor: pointer;
    position: relative;
}
.video-card:hover {
    border-color: #333;
    transform: translateY(-6px);
    box-shadow: 0 24px 60px rgba(0,0,0,0.6);
}
.thumbnail {
    width: 100%;
    aspect-ratio: 16/9;
    display: flex;
    align-items: center;
    justify-content: center;
    position: relative;
    overflow: hidden;
}
.thumb-emoji {
    font-size: 4.5rem;
    position: relative;
    z-index: 2;
    filter: drop-shadow(0 0 20px currentColor);
}
.duration-badge {
    position: absolute;
    bottom: 10px;
    right: 10px;
    background: rgba(0,0,0,0.85);
    color: #fff;
    font-size: 0.72rem;
    font-weight: 600;
    padding: 3px 8px;
    border-radius: 5px;
    font-family: 'DM Sans', sans-serif;
    letter-spacing: 0.02em;
}
.card-body {
    padding: 1.1rem 1.25rem 1.4rem;
}
.card-category {
    font-size: 0.65rem;
    text-transform: uppercase;
    letter-spacing: 0.15em;
    font-weight: 600;
    margin-bottom: 0.4rem;
}
.card-title {
    font-family: 'Syne', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    color: #f0f0f0;
    line-height: 1.35;
    margin-bottom: 0.5rem;
}
.card-channel {
    font-size: 0.78rem;
    color: #555;
    margin-bottom: 0.6rem;
}
.card-views {
    font-size: 0.72rem;
    color: #444;
}
.card-tags {
    display: flex;
    flex-wrap: wrap;
    gap: 5px;
    margin-top: 0.75rem;
}
.tag-pill {
    font-size: 0.62rem;
    padding: 2px 9px;
    border-radius: 100px;
    background: #181818;
    border: 1px solid #2a2a2a;
    color: #666;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}
.cta-section {
    text-align: center;
    padding: 2.5rem 0 1rem;
}
.feat-grid {
    display: flex;
    justify-content: center;
    gap: 2.5rem;
    flex-wrap: wrap;
    margin-top: 2rem;
    padding-bottom: 1.5rem;
}
.feat-item {
    text-align: center;
    max-width: 120px;
}
.feat-icon { font-size: 1.6rem; }
.feat-label {
    font-size: 0.7rem;
    color: #555;
    margin-top: 0.4rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    line-height: 1.4;
}
</style>
""", unsafe_allow_html=True)

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-wrapper">
    <div class="hero-logo">🔭</div>
    <h1 class="hero-title">CommentLens AI</h1>
    <p class="hero-tagline">Intelligent Comment Intelligence Platform</p>
    <p class="hero-sub">Decode the conversation beneath every video. Sentiment, toxicity, and insight — at a glance.</p>
</div>
""", unsafe_allow_html=True)

# ── Features strip ────────────────────────────────────────────────────────────
st.markdown("""
<div class="feat-grid">
    <div class="feat-item"><div class="feat-icon">😊</div><div class="feat-label">Sentiment Analysis</div></div>
    <div class="feat-item"><div class="feat-icon">🚨</div><div class="feat-label">Toxicity Detection</div></div>
    <div class="feat-item"><div class="feat-icon">📋</div><div class="feat-label">AI Summarization</div></div>
    <div class="feat-item"><div class="feat-icon">📊</div><div class="feat-label">Word Frequency</div></div>
    <div class="feat-item"><div class="feat-icon">💬</div><div class="feat-label">Live Comments</div></div>
</div>
<hr style="margin: 1.5rem 0; border-color: #1a1a1a;">
""", unsafe_allow_html=True)

st.markdown('<p class="section-label">↓ Choose a video to analyze</p>', unsafe_allow_html=True)

# ── Video Cards ───────────────────────────────────────────────────────────────
cols = st.columns(3, gap="large")
videos = list(VIDEO_META.values())

for i, (col, video) in enumerate(zip(cols, videos)):
    with col:
        # Build accent gradient for thumbnail bg
        accent = video["accent"]
        bg = video["thumbnail_color"]
        
        tags_html = "".join(f'<span class="tag-pill">{t}</span>' for t in video["tags"])
        
        st.markdown(f"""
        <div class="video-card">
            <div class="thumbnail" style="background: radial-gradient(ellipse at center, {accent}22 0%, {bg} 70%);">
                <span class="thumb-emoji">{video["thumbnail_emoji"]}</span>
                <span class="duration-badge">{video["duration"]}</span>
            </div>
            <div class="card-body">
                <div class="card-category" style="color:{accent}">{video["category"]}</div>
                <div class="card-title">{video["title"]}</div>
                <div class="card-channel">by {video["channel"]}</div>
                <div class="card-views">👁 {video["views"]}</div>
                <div class="card-tags">{tags_html}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button(f"🔭 Analyze Comments", key=f"btn_{video['id']}", use_container_width=True):
            st.session_state["selected_video"] = video["id"]
            st.switch_page("pages/watch.py")

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; padding: 3rem 0 1rem; color: #333; font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.15em;">
    CommentLens AI · Built with Streamlit & VADER NLP · 2024
</div>
""", unsafe_allow_html=True)
