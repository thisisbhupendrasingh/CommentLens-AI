"""
CommentLens AI — NLP Utilities
Handles: sentiment scoring, toxicity detection, summarization, word frequency
"""

import re
from collections import Counter
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from better_profanity import profanity

# ── Initialize tools ─────────────────────────────────────────────────────────
profanity.load_censor_words()
_vader = SentimentIntensityAnalyzer()

# Lightweight stopwords (no NLTK download required)
STOPWORDS = {
    "i", "me", "my", "myself", "we", "our", "ours", "ourselves", "you", "your",
    "yours", "yourself", "he", "him", "his", "himself", "she", "her", "hers",
    "herself", "it", "its", "itself", "they", "them", "their", "theirs",
    "themselves", "what", "which", "who", "whom", "this", "that", "these",
    "those", "am", "is", "are", "was", "were", "be", "been", "being", "have",
    "has", "had", "having", "do", "does", "did", "doing", "a", "an", "the",
    "and", "but", "if", "or", "because", "as", "until", "while", "of", "at",
    "by", "for", "with", "about", "against", "between", "into", "through",
    "during", "before", "after", "above", "below", "to", "from", "up", "down",
    "in", "out", "on", "off", "over", "under", "again", "further", "then",
    "once", "here", "there", "when", "where", "why", "how", "all", "both",
    "each", "few", "more", "most", "other", "some", "such", "no", "nor",
    "not", "only", "own", "same", "so", "than", "too", "very", "s", "t",
    "can", "will", "just", "don", "should", "now", "d", "ll", "m", "o",
    "re", "ve", "y", "ain", "aren", "couldn", "didn", "doesn", "hadn",
    "hasn", "haven", "isn", "ma", "mightn", "mustn", "needn", "shan",
    "shouldn", "wasn", "weren", "won", "wouldn", "video", "this", "really",
    "it", "lol", "got", "get", "also", "much", "like", "even", "one",
    "would", "could", "want", "make", "see", "know", "go", "think", "well",
    "still", "way", "use", "good", "great", "love", "time", "need",
}


# ── Sentiment Analysis ────────────────────────────────────────────────────────

def analyze_sentiment(text: str) -> dict:
    """
    Returns sentiment flags:
      - polarity: 'Positive' | 'Negative' | 'Neutral'
      - compound: float -1.0 → 1.0
      - emoji: corresponding emoji
      - color: hex color for badge
    """
    scores = _vader.polarity_scores(text)
    compound = scores["compound"]

    if compound >= 0.05:
        polarity = "Positive"
        emoji = "😊"
        color = "#22c55e"      # green
        bg = "#052e16"
    elif compound <= -0.05:
        polarity = "Negative"
        emoji = "😟"
        color = "#ef4444"      # red
        bg = "#450a0a"
    else:
        polarity = "Neutral"
        emoji = "😐"
        color = "#a3a3a3"      # grey
        bg = "#171717"

    return {
        "polarity": polarity,
        "compound": compound,
        "pos": scores["pos"],
        "neg": scores["neg"],
        "neu": scores["neu"],
        "emoji": emoji,
        "color": color,
        "bg": bg,
    }


# ── Toxicity / Abusiveness Detection ─────────────────────────────────────────

# Extra patterns that better_profanity might miss
_TOXIC_PATTERNS = [
    r"\bidiot\b", r"\bstupid\b", r"\bdumb\b", r"\bmoron\b", r"\bscam\b",
    r"\bgarbage\b", r"\btrash\b", r"\bfool\b", r"\bjoke\b", r"\brunin\b",
    r"\bgo away\b", r"\bshut up\b", r"\blame\b", r"\bhate\b", r"\bawful\b",
    r"\bterrible\b", r"\bhorrible\b", r"\bdisgusting\b", r"\bpathetic\b",
    r"\buseless\b", r"\bworthless\b", r"\bfreak\b",
]
_TOXIC_RE = re.compile("|".join(_TOXIC_PATTERNS), re.IGNORECASE)


def classify_toxicity(text: str) -> dict:
    """
    Returns:
      - label: 'Abusive' | 'Normal'
      - color, bg, emoji
    """
    has_profanity = profanity.contains_profanity(text)
    has_toxic = bool(_TOXIC_RE.search(text))

    if has_profanity or has_toxic:
        return {
            "label": "Abusive",
            "emoji": "🚨",
            "color": "#f97316",   # orange
            "bg": "#431407",
        }
    else:
        return {
            "label": "Normal",
            "emoji": "✅",
            "color": "#84cc16",   # lime
            "bg": "#1a2e05",
        }


# ── Full Comment Analysis ─────────────────────────────────────────────────────

def analyze_comment(text: str) -> dict:
    sentiment = analyze_sentiment(text)
    toxicity = classify_toxicity(text)
    return {"sentiment": sentiment, "toxicity": toxicity}


# ── Word Frequency ────────────────────────────────────────────────────────────

def get_word_frequency(comments: list[dict], top_n: int = 15) -> list[tuple]:
    """Extract top N meaningful words across all comments."""
    all_text = " ".join(c["text"] for c in comments).lower()
    words = re.findall(r"\b[a-z]{3,}\b", all_text)
    filtered = [w for w in words if w not in STOPWORDS]
    return Counter(filtered).most_common(top_n)


# ── Summarization ─────────────────────────────────────────────────────────────

def extractive_summarize(comments: list[dict], n_sentences: int = 4) -> str:
    """
    Lightweight extractive summarization using TF-IDF-like scoring.
    Selects top sentences by word importance weight.
    Falls back gracefully if < 4 comments.
    """
    texts = [c["text"] for c in comments]
    if not texts:
        return "No comments to summarize."
    if len(texts) <= 3:
        return " ".join(texts)

    # Word frequency across all comments
    all_words = re.findall(r"\b[a-z]{3,}\b", " ".join(texts).lower())
    word_freq = Counter(w for w in all_words if w not in STOPWORDS)

    # Score each comment by sum of word importance
    scored = []
    for text in texts:
        words = re.findall(r"\b[a-z]{3,}\b", text.lower())
        score = sum(word_freq.get(w, 0) for w in words if w not in STOPWORDS)
        score /= max(len(words), 1)  # normalize by length
        scored.append((score, text))

    scored.sort(reverse=True)
    top = [t for _, t in scored[:n_sentences]]
    return " ".join(top)


def sentiment_summary_stats(comments: list[dict]) -> dict:
    """Aggregate sentiment statistics across comments."""
    sentiments = [analyze_sentiment(c["text"]) for c in comments]
    toxicities = [classify_toxicity(c["text"]) for c in comments]

    n = len(comments)
    positive = sum(1 for s in sentiments if s["polarity"] == "Positive")
    negative = sum(1 for s in sentiments if s["polarity"] == "Negative")
    neutral = n - positive - negative
    abusive = sum(1 for t in toxicities if t["label"] == "Abusive")
    avg_compound = sum(s["compound"] for s in sentiments) / n if n else 0

    return {
        "total": n,
        "positive": positive,
        "negative": negative,
        "neutral": neutral,
        "abusive": abusive,
        "normal": n - abusive,
        "avg_compound": round(avg_compound, 3),
        "positivity_pct": round(positive / n * 100, 1) if n else 0,
    }
