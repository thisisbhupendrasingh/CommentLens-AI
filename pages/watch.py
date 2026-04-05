"""
CommentLens AI — Watch & Analyze Page
Video player + comment section with NLP flags + summarization + word frequency
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import streamlit as st
import time
import html as html_mod

from data.comments import VIDEO_META, COMMENTS_DB
from utils.nlp import (
    analyze_comment, get_word_frequency,
    extractive_summarize, sentiment_summary_stats
)
from utils.styles import GLOBAL_CSS
from utils.storage import save_comment, delete_comment, sync_to_session

st.set_page_config(
    page_title="CommentLens AI — Watch",
    page_icon="🔭",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(GLOBAL_CSS, unsafe_allow_html=True)

# ── Page-specific styles ──────────────────────────────────────────────────────
st.markdown("""
<style>
.video-wrapper {
    background: #000;
    border-radius: 14px;
    overflow: hidden;
    border: 1px solid #1e1e1e;
    margin-bottom: 1rem;
}
.video-title-main {
    font-family: 'Syne', sans-serif;
    font-size: 1.35rem;
    font-weight: 700;
    margin: 0 0 0.4rem 0;
    color: #f0f0f0;
    line-height: 1.3;
}
.video-meta-row {
    display: flex;
    align-items: center;
    gap: 1.2rem;
    flex-wrap: wrap;
}
.channel-pill {
    font-size: 0.78rem;
    color: #888;
    background: #111;
    border: 1px solid #222;
    padding: 3px 12px;
    border-radius: 100px;
}
.views-text { font-size: 0.78rem; color: #555; }
.comments-heading {
    font-family: 'Syne', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    color: #f0f0f0;
    margin: 1.5rem 0 1rem;
}
.comment-card {
    background: #0a0a0a;
    border: 1px solid #1a1a1a;
    border-radius: 14px;
    padding: 1rem 1.1rem 0.85rem;
    margin-bottom: 0.75rem;
    position: relative;
}
.comment-header {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    margin-bottom: 0.55rem;
}
.c-avatar { font-size: 1.4rem; line-height: 1; }
.c-user {
    font-family: 'Syne', sans-serif;
    font-size: 0.85rem;
    font-weight: 700;
    color: #ddd;
}
.c-time { font-size: 0.7rem; color: #444; margin-left: auto; }
.c-text { font-size: 0.88rem; color: #b0b0b0; line-height: 1.55; margin-bottom: 0.7rem; }
.c-flags { display: flex; gap: 0.5rem; flex-wrap: wrap; align-items: center; }
.flag-badge {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    font-size: 0.65rem;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 100px;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    border: 1px solid transparent;
}
.c-likes {
    position: absolute;
    top: 1rem;
    right: 1.1rem;
    font-size: 0.72rem;
    color: #444;
}
.side-panel {
    background: #0a0a0a;
    border: 1px solid #1a1a1a;
    border-radius: 14px;
    padding: 1.1rem;
    margin-bottom: 1.2rem;
}
.panel-title {
    font-family: 'Syne', sans-serif;
    font-size: 0.78rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.15em;
    color: #555;
    margin-bottom: 0.9rem;
}
.summary-text {
    font-size: 0.82rem;
    color: #999;
    line-height: 1.65;
    font-style: italic;
}
.overall-mood {
    text-align: center;
    padding: 0.75rem;
    background: #111;
    border-radius: 10px;
    margin-bottom: 0.75rem;
}
.mood-emoji { font-size: 2rem; }
.mood-label {
    font-family: 'Syne', sans-serif;
    font-size: 0.78rem;
    font-weight: 700;
    margin-top: 4px;
    text-transform: uppercase;
    letter-spacing: 0.1em;
}
.mini-bar-row {
    display: flex;
    align-items: center;
    gap: 8px;
    margin: 4px 0;
    font-size: 0.72rem;
    color: #666;
}
.mini-bar-fill {
    flex: 1;
    height: 5px;
    border-radius: 100px;
    overflow: hidden;
    background: #1a1a1a;
}
.mini-fill { height: 100%; border-radius: 100px; }
</style>
""", unsafe_allow_html=True)

# ── Guard: must have selected video ──────────────────────────────────────────
if "selected_video" not in st.session_state:
    st.warning("No video selected. Redirecting to home...")
    time.sleep(1)
    st.switch_page("app.py")

video_id = st.session_state["selected_video"]
video    = VIDEO_META[video_id]

# ── Init session state (top-level, before any columns) ───────────────────────
if "user_comments"   not in st.session_state:
    st.session_state["user_comments"] = {}
if video_id not in st.session_state["user_comments"]:
    st.session_state["user_comments"][video_id] = []

# ── Load persisted comments from disk on first visit ─────────────────────────
sync_to_session(video_id, st.session_state)
if "pending_removals" not in st.session_state:
    st.session_state["pending_removals"] = {}
if "deleted_texts" not in st.session_state:
    st.session_state["deleted_texts"] = set()

# ── Purge expired abusive comments (top-level, before columns) ───────────────
now = time.time()
expired = [k for k, due in st.session_state["pending_removals"].items() if now >= due]
if expired:
    for k in expired:
        del st.session_state["pending_removals"][k]
        st.session_state["deleted_texts"].add(k)
    st.session_state["user_comments"][video_id] = [
        c for c in st.session_state["user_comments"][video_id]
        if c["text"] not in st.session_state["deleted_texts"]
    ]
    for k in expired:
        delete_comment(video_id, k)

# ── Build comment lists (top-level so both columns can access) ───────────────
seed_comments = [c for c in COMMENTS_DB[video_id] if c["text"] not in st.session_state["deleted_texts"]]
all_comments  = st.session_state["user_comments"][video_id] + seed_comments

# ── Schedule abusive comments (top-level, before columns) ────────────────────
for comment in all_comments:
    txt = comment["text"]
    if (
        analyze_comment(txt)["toxicity"]["label"] == "Abusive"
        and txt not in st.session_state["pending_removals"]
        and txt not in st.session_state["deleted_texts"]
    ):
        st.session_state["pending_removals"][txt] = time.time() + 5

# ── Fire toasts (top-level) ───────────────────────────────────────────────────
for comment in all_comments:
    txt = comment["text"]
    if txt in st.session_state["pending_removals"]:
        due_at    = st.session_state["pending_removals"][txt]
        secs_left = max(0, int(due_at - time.time()))
        st.toast(
            f"🚨 @{comment['user']}'s comment violates community policy · removing in {secs_left}s",
            icon="🚫",
        )

# ── Top Nav ───────────────────────────────────────────────────────────────────
nav_col, _ = st.columns([1, 8])
with nav_col:
    if st.button("← Back", key="back_home"):
        st.switch_page("app.py")

st.markdown(f"""
<div style="display:flex;align-items:center;gap:0.6rem;padding:0 0 1.2rem;
     border-bottom:1px solid #1a1a1a;margin-bottom:1.5rem">
    <span style="font-family:Syne,sans-serif;font-size:1.1rem;font-weight:800;
        background:linear-gradient(135deg,#00d4ff,#0066ff);
        -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text">
        🔭 CommentLens AI
    </span>
    <span style="color:#2a2a2a">|</span>
    <span style="font-size:0.82rem;color:#555">{video['category']}</span>
    <span style="color:#2a2a2a">›</span>
    <span style="font-size:0.82rem;color:#888;max-width:300px;
        overflow:hidden;text-overflow:ellipsis;white-space:nowrap">
        {html_mod.escape(video['title'])}
    </span>
</div>
""", unsafe_allow_html=True)

# ── Main layout ───────────────────────────────────────────────────────────────
main_col, side_col = st.columns([2.2, 1], gap="large")

# =============================================================================
# LEFT — Video + Comments
# =============================================================================
with main_col:

    # Video player
    st.markdown(f"""
    <div class="video-wrapper">
        <div style="position:relative;padding-bottom:56.25%;height:0;overflow:hidden;">
            <iframe src="{video['url']}"
                style="position:absolute;top:0;left:0;width:100%;height:100%;border:0;"
                allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                allowfullscreen>
            </iframe>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Video info
    tags_html = " ".join(
        f'<span style="font-size:0.65rem;padding:2px 8px;border-radius:100px;'
        f'background:#111;border:1px solid #222;color:#666;text-transform:uppercase;'
        f'letter-spacing:0.08em">{t}</span>'
        for t in video["tags"]
    )
    st.markdown(f"""
    <div style="padding:1rem 0">
        <h2 class="video-title-main">{html_mod.escape(video['title'])}</h2>
        <div class="video-meta-row">
            <span class="channel-pill">📺 {html_mod.escape(video['channel'])}</span>
            <span class="views-text">👁 {video['views']}</span>
            <span class="views-text">⏱ {video['duration']}</span>
        </div>
        <div style="margin-top:0.75rem;font-size:0.82rem;color:#555;line-height:1.6">
            {html_mod.escape(video['description'])}
        </div>
        <div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:0.75rem">{tags_html}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<hr style="border-color:#111;margin:0.5rem 0 1.5rem">', unsafe_allow_html=True)

    # ── New comment input ─────────────────────────────────────────────────────
    st.markdown("""
    <div style="font-family:'Syne',sans-serif;font-size:0.78rem;font-weight:700;
        text-transform:uppercase;letter-spacing:0.12em;color:#555;margin-bottom:0.75rem">
        💬 Add Your Comment
    </div>
    """, unsafe_allow_html=True)

    user_name    = st.text_input("username",  placeholder="Anonymous Viewer",
                                  key="username_input", label_visibility="collapsed")
    user_comment = st.text_area("comment",   placeholder="Share your thoughts...",
                                  key="comment_input",  height=90, label_visibility="collapsed")

    _, post_col = st.columns([3, 1])
    with post_col:
        post_btn = st.button("Post Comment", key="post_btn", use_container_width=True)

    if post_btn:
        if user_comment.strip():
            new_c = {
                "user":   user_name.strip() or "Anonymous Viewer",
                "avatar": "👤",
                "text":   user_comment.strip(),
                "likes":  0,
                "time":   "Just now",
                "is_new": True,
            }
            st.session_state["user_comments"][video_id].insert(0, new_c)
            save_comment(video_id, new_c)   # ← persist to disk
            st.success("✓ Comment posted!")
            st.rerun()
        else:
            st.warning("Please write something before posting.")

    st.markdown('<hr style="border-color:#111;margin:1.2rem 0">', unsafe_allow_html=True)

    # ── Comment list ──────────────────────────────────────────────────────────
    st.markdown(f"""
    <div class="comments-heading">
        💬 {len(all_comments)} Comments
        <span style="font-size:0.7rem;color:#444;font-weight:400;margin-left:0.5rem">
            · VADER Sentiment + Profanity Filter
        </span>
    </div>
    """, unsafe_allow_html=True)

    for comment in all_comments:
        analysis  = analyze_comment(comment["text"])
        sent      = analysis["sentiment"]
        tox       = analysis["toxicity"]
        txt       = comment["text"]
        is_new    = comment.get("is_new", False)
        is_pending = txt in st.session_state["pending_removals"]
        secs_left  = (
            max(0, int(st.session_state["pending_removals"][txt] - time.time()))
            if is_pending else 0
        )

        # Build badge HTML strings first — no logic inside the markdown call
        new_badge = (
            '<span style="font-size:0.6rem;padding:2px 8px;border-radius:100px;'
            'background:#00d4ff22;border:1px solid #00d4ff55;color:#00d4ff;'
            'margin-left:6px;text-transform:uppercase;letter-spacing:0.1em">New</span>'
        ) if is_new else ""

        pending_banner = (
            f'<div style="font-size:0.7rem;color:#f97316;margin-bottom:0.6rem;'
            f'padding:5px 10px;background:#431407;border-radius:6px;">'
            f'⏳ Removing in {secs_left}s — violates community guidelines</div>'
        ) if is_pending else ""

        border_accent = (
            "#f9731688" if is_pending
            else ("#f9731622" if tox["label"] == "Abusive" else "#1e1e1e")
        )
        opacity    = "0.5" if is_pending else "1"
        safe_text  = html_mod.escape(txt)
        safe_user  = html_mod.escape(comment["user"])
        sent_style = f"background:{sent['bg']};border-color:{sent['color']}44;color:{sent['color']}"
        tox_style  = f"background:{tox['bg']};border-color:{tox['color']}44;color:{tox['color']}"
        score_str  = f"{sent['compound']:+.2f}"

        st.markdown(f"""
<div class="comment-card" style="border-color:{border_accent};opacity:{opacity};transition:opacity 0.4s ease">
{pending_banner}
<div class="c-likes">👍 {comment['likes']}</div>
<div class="comment-header">
    <span class="c-avatar">{comment['avatar']}</span>
    <span class="c-user">{safe_user}{new_badge}</span>
    <span class="c-time">{comment['time']}</span>
</div>
<div class="c-text">{safe_text}</div>
<div class="c-flags">
    <span class="flag-badge" style="{sent_style}">{sent['emoji']} {sent['polarity']}</span>
    <span class="flag-badge" style="{tox_style}">{tox['emoji']} {tox['label']}</span>
    <span style="font-size:0.62rem;color:#444;margin-left:auto">score: {score_str}</span>
</div>
</div>
""", unsafe_allow_html=True)

# =============================================================================
# RIGHT — Side Panels  (always runs — rerun logic moved to top-level)
# =============================================================================
with side_col:

    # Panel 1: Sentiment pulse
    stats   = sentiment_summary_stats(all_comments)
    n       = stats["total"] or 1
    pos_pct = stats["positive"] / n * 100
    neg_pct = stats["negative"] / n * 100
    neu_pct = stats["neutral"]  / n * 100
    abu_pct = stats["abusive"]  / n * 100

    if pos_pct >= 60:
        oe, ol, oc = "😊", "Positive Vibe", "#22c55e"
    elif neg_pct >= 40:
        oe, ol, oc = "😟", "Negative Vibe", "#ef4444"
    else:
        oe, ol, oc = "😐", "Mixed Vibe",    "#a3a3a3"

    st.markdown(f"""
<div class="side-panel">
    <div class="panel-title">📊 Section Pulse</div>
    <div class="overall-mood">
        <div class="mood-emoji">{oe}</div>
        <div class="mood-label" style="color:{oc}">{ol}</div>
    </div>
    <div class="mini-bar-row">
        <span style="min-width:56px">😊 Pos</span>
        <div class="mini-bar-fill"><div class="mini-fill" style="width:{pos_pct:.0f}%;background:#22c55e"></div></div>
        <span>{stats['positive']}</span>
    </div>
    <div class="mini-bar-row">
        <span style="min-width:56px">😟 Neg</span>
        <div class="mini-bar-fill"><div class="mini-fill" style="width:{neg_pct:.0f}%;background:#ef4444"></div></div>
        <span>{stats['negative']}</span>
    </div>
    <div class="mini-bar-row">
        <span style="min-width:56px">😐 Neu</span>
        <div class="mini-bar-fill"><div class="mini-fill" style="width:{neu_pct:.0f}%;background:#666"></div></div>
        <span>{stats['neutral']}</span>
    </div>
    <div class="mini-bar-row">
        <span style="min-width:56px">🚨 Abuse</span>
        <div class="mini-bar-fill"><div class="mini-fill" style="width:{abu_pct:.0f}%;background:#f97316"></div></div>
        <span>{stats['abusive']}</span>
    </div>
    <div style="font-size:0.65rem;color:#444;text-align:center;margin-top:0.75rem;
        letter-spacing:0.08em;text-transform:uppercase">
        Avg Score: {stats['avg_compound']:+.3f}
    </div>
</div>
""", unsafe_allow_html=True)

    # Panel 2: AI Summary
    st.markdown('<div class="side-panel">', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">📋 AI Summary</div>', unsafe_allow_html=True)

    if "summary_text" not in st.session_state:
        st.session_state["summary_text"] = {}

    if st.button("✨ Summarize Comments", key="summarize_btn", use_container_width=True):
        with st.spinner("Analyzing..."):
            time.sleep(0.5)
            st.session_state["summary_text"][video_id] = extractive_summarize(all_comments, n_sentences=4)

    if video_id in st.session_state.get("summary_text", {}):
        st.markdown(
            f'<div class="summary-text">"{html_mod.escape(st.session_state["summary_text"][video_id])}"</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div style="font-size:0.78rem;color:#333;text-align:center;padding:1rem 0;font-style:italic">'
            'Click the button to summarize all comments.</div>',
            unsafe_allow_html=True,
        )
    st.markdown('</div>', unsafe_allow_html=True)

    # Panel 3: Word frequency — native Streamlit (no HTML injection)
    st.markdown('<div class="side-panel">', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">🔤 Top Words</div>', unsafe_allow_html=True)

    word_freq = get_word_frequency(all_comments, top_n=12)
    max_count = word_freq[0][1] if word_freq else 1
    for word, count in word_freq:
        w_col, bar_col, n_col = st.columns([2, 5, 1])
        with w_col:
            st.markdown(
                f'<span style="font-size:0.82rem;color:#ccc;font-weight:500">{word}</span>',
                unsafe_allow_html=True,
            )
        with bar_col:
            st.progress(count / max_count)
        with n_col:
            st.markdown(
                f'<span style="font-size:0.72rem;color:#555">{count}</span>',
                unsafe_allow_html=True,
            )

    st.markdown(
        f'<div style="font-size:0.62rem;color:#444;text-align:center;margin-top:0.5rem;'
        f'letter-spacing:0.08em;text-transform:uppercase">'
        f'Stopwords filtered · {len(all_comments)} comments</div>',
        unsafe_allow_html=True,
    )
    st.markdown('</div>', unsafe_allow_html=True)

    # Panel 4: Legend
    st.markdown("""
<div class="side-panel">
    <div class="panel-title">💡 Legend</div>
    <div style="font-size:0.75rem;color:#555;line-height:2.1">
        😊 <span style="color:#22c55e">Positive</span> — compound ≥ 0.05<br>
        😟 <span style="color:#ef4444">Negative</span> — compound ≤ −0.05<br>
        😐 <span style="color:#888">Neutral</span> — in between<br>
        ✅ <span style="color:#84cc16">Normal</span> — no harmful content<br>
        🚨 <span style="color:#f97316">Abusive</span> — profanity or toxicity
    </div>
    <div style="font-size:0.62rem;color:#333;margin-top:0.75rem">
        VADER Sentiment + better-profanity
    </div>
</div>
""", unsafe_allow_html=True)

# ── Polling rerun — AFTER both columns fully render ───────────────────────────
if st.session_state["pending_removals"]:
    time.sleep(1)
    st.rerun()