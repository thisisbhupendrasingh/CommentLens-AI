# 🔭 CommentLens AI
**Intelligent Comment Intelligence Platform**

> Decode the conversation beneath every video — sentiment, toxicity, summarization, and word frequency, all in real time.

---

## Project Structure

```
commentlens/
├── app.py                        # Entry point — Landing page (3 video cards)
├── pages/
│   └── watch.py                  # Watch page — video player + full comment analysis
├── data/
│   ├── comments.py               # Seed video metadata + pre-loaded demo comments
│   └── user_comments.json        # Auto-created — persisted user-posted comments
├── utils/
│   ├── nlp.py                    # All NLP logic (sentiment, toxicity, summary, freq)
│   ├── storage.py                # JSON-based persistent comment storage
│   └── styles.py                 # Global dark theme CSS (Syne + DM Sans fonts)
└── requirements.txt
```

---

## Setup & Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Launch the app
streamlit run app.py
```

---

## Full Application Flow

### Page 1 — Landing (`app.py`)

- User lands on a dark-themed home screen showing **3 video cards**
- Each card displays: title, channel, view count, duration, category, and topic tags
- Clicking **"🔭 Analyze Comments"** stores the selected `video_id` in `st.session_state` and navigates to the Watch page via `st.switch_page("pages/watch.py")`

---

### Page 2 — Watch & Analyze (`pages/watch.py`)

The watch page runs in a **two-column layout** — video + comments on the left, analytics panels on the right.

#### Startup Sequence (runs top-level before any columns)

```
App loads
    │
    ├── Guard check: video selected? → else redirect to app.py
    │
    ├── Session state init
    │     ├── user_comments    → {}
    │     ├── pending_removals → {}  (abusive comment timers)
    │     └── deleted_texts    → set()  (permanently removed comment texts)
    │
    ├── sync_to_session()
    │     └── Loads persisted comments from data/user_comments.json into session
    │         (only if session is fresh — never overwrites live in-memory state)
    │
    ├── Purge expired removals
    │     └── For every comment in pending_removals where now >= due_time:
    │           ├── Remove from pending_removals
    │           ├── Add text to deleted_texts
    │           ├── Filter out of session user_comments list
    │           └── delete_comment() → remove from user_comments.json on disk
    │
    ├── Build all_comments = user_comments[video_id] + filtered seed comments
    │
    ├── Schedule abusive comments
    │     └── For each comment in all_comments:
    │           └── If toxicity == "Abusive" and not already scheduled:
    │                 pending_removals[text] = time.time() + 5
    │
    └── Fire st.toast() for every pending comment with live countdown
```

> **Why this runs before columns:** `st.rerun()` aborts everything after it. If scheduling/toasting lived inside `with main_col:`, the right panel would never render and comments would never display on cycles where abusive ones are pending.

---

#### Left Column — Video + Comments

**Video Player**
- Embedded YouTube iframe rendered via `st.markdown` with `unsafe_allow_html=True`
- Video title, channel, views, duration, description, and tag pills displayed below

**Comment Input**
- Username field + text area
- On "Post Comment":
  1. New comment dict built with avatar, timestamp, `is_new: True` flag
  2. Inserted at position 0 in `st.session_state["user_comments"][video_id]`
  3. `save_comment(video_id, comment)` → atomically written to `data/user_comments.json`
  4. `st.rerun()` refreshes the page to show the new comment

**Comment Rendering Loop**
- For each comment in `all_comments` (user comments first, then seed):

```
comment
    │
    ├── analyze_comment(text)
    │     ├── VADER sentiment → compound score → Positive / Negative / Neutral
    │     └── Profanity + regex → Abusive / Normal
    │
    ├── is_pending check → if text in pending_removals
    │     ├── secs_left = due_time - now
    │     ├── pending_banner HTML built (orange warning strip inside card)
    │     ├── border_accent → bright orange #f9731688
    │     └── opacity → 0.5 (faded card)
    │
    ├── html_mod.escape(text) + html_mod.escape(user)
    │     └── Prevents raw HTML/XSS from user-typed content rendering in browser
    │
    └── st.markdown(comment card HTML, unsafe_allow_html=True)
          ├── Sentiment badge  → 😊 Positive / 😟 Negative / 😐 Neutral  (color coded)
          ├── Toxicity badge   → ✅ Normal / 🚨 Abusive  (color coded)
          └── Compound score   → e.g. score: +0.66
```

> **HTML indentation rule:** All HTML inside `st.markdown()` must start at **column 0** with no leading spaces. Markdown spec treats 4+ spaces of indentation as a `<pre><code>` block, rendering raw HTML as plain text instead of rendering it.

**Abusive Comment Deletion Flow**
```
Comment flagged Abusive
    │
    ├── pending_removals[text] = now + 5  (first time seen)
    │
    ├── st.toast("🚨 @user's comment violates policy · removing in Xs")
    │
    ├── Comment renders faded (opacity 0.5) with orange border + countdown banner
    │
    ├── After all columns render → time.sleep(1) → st.rerun()  (polling loop)
    │
    └── On rerun where now >= due_time:
          ├── deleted_texts.add(text)
          ├── Filtered out of session list
          ├── delete_comment() removes it from user_comments.json
          └── Comment disappears from UI permanently
```

---

#### Right Column — Analytics Panels

**Panel 1 — Section Pulse**
- Calls `sentiment_summary_stats(all_comments)`
- Aggregates Positive / Negative / Neutral / Abusive counts across all comments
- Displays overall mood emoji + label + mini horizontal bar chart for each category
- Shows average VADER compound score

**Panel 2 — AI Summary**
- Button triggers `extractive_summarize(all_comments, n_sentences=4)`
- Scoring: each comment scored by sum of word frequencies (TF-IDF style), normalized by length
- Top 4 highest-scoring comments selected and joined as the summary
- Result stored in `st.session_state["summary_text"][video_id]` and displayed in italic

**Panel 3 — Top Words**
- Calls `get_word_frequency(all_comments, top_n=12)`
- Tokenizes all comment text, filters an 80-word custom stopword list, counts with `Counter`
- Rendered using native `st.columns + st.progress` (not injected HTML) to avoid markdown escaping bugs

**Panel 4 — Legend**
- Static reference card explaining all badge colors and score thresholds

---

#### Polling Rerun (bottom of file, after both columns)

```python
if st.session_state["pending_removals"]:
    time.sleep(1)
    st.rerun()
```

Placed at the very bottom so both columns always fully render before the rerun fires.

---

## NLP Pipeline

```
Raw Comment Text
        │
        ├─── VADER SentimentIntensityAnalyzer
        │       └── compound score
        │             ≥  0.05  → Positive 😊 (green)
        │             ≤ -0.05  → Negative 😟 (red)
        │             else     → Neutral  😐 (grey)
        │
        └─── Toxicity Classifier (two-stage)
                ├── better_profanity.contains_profanity()  [dictionary based]
                └── regex _TOXIC_RE  [idiot, stupid, scam, garbage, hate, ...]
                      Either match → Abusive 🚨 (orange)
                      No match     → Normal  ✅ (lime)
```

---

## Persistent Storage (`utils/storage.py`)

All user-posted comments are stored in `data/user_comments.json`:

```json
{
  "video_1": [
    {
      "user": "Bps",
      "avatar": "👤",
      "text": "Amazing tutorial!",
      "likes": 0,
      "time": "05 Jan 2025, 14:32",
      "is_new": true
    }
  ]
}
```

| Function | Description |
|---|---|
| `load_comments(video_id)` | Read all persisted comments for a video |
| `save_comment(video_id, comment)` | Append new comment and write to disk atomically |
| `delete_comment(video_id, text)` | Remove abusive comment from disk after 5s countdown |
| `sync_to_session(video_id, state)` | Pull disk comments into session on fresh page load |

Writes use a `.tmp` → `os.replace()` pattern — crash-safe, never produces a corrupt JSON file.

---

## Tech Stack

| Layer | Technology |
|---|---|
| UI Framework | Streamlit 1.30+ |
| Sentiment Analysis | `vaderSentiment` — rule-based, no model download |
| Toxicity Detection | `better_profanity` + custom regex patterns |
| Summarization | Extractive TF-IDF scoring — fully offline, no API |
| Word Frequency | `collections.Counter` + custom stopword set |
| Persistence | JSON flat file with atomic writes |
| Styling | Custom CSS — Syne (display) + DM Sans (body) |
| HTML Safety | `html.escape()` on all user-generated content |

---

## Key Design Decisions

**Why `st.rerun()` is at the bottom of the file**
Streamlit executes top-to-bottom. Calling `st.rerun()` inside `with main_col:` would abort execution before `side_col` code ever runs — panels would never render and comments would never display on any cycle where abusive ones are pending.

**Why HTML in `st.markdown` must start at column 0**
Markdown specification treats lines with 4+ leading spaces as code blocks (`<pre><code>`). Any indented HTML passed to `st.markdown` renders as raw escaped text instead of actual HTML — regardless of `unsafe_allow_html=True`.

**Why word frequency uses native Streamlit columns instead of injected HTML**
Building HTML strings by concatenating f-strings with user data risks unescaped characters breaking the entire block silently. Native `st.columns + st.progress` is immune to this.

**Why storage uses atomic writes**
Writing directly to the target file risks corruption if the process crashes mid-write. Writing to a `.tmp` file and using `os.replace()` (atomic at OS level) guarantees the JSON file is always either the old valid version or the new valid version — never a half-written corrupt state.

---

*CommentLens AI — Built with Python · Streamlit · VADER · better-profanity*