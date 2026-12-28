from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import httpx
import random
from pathlib import Path
import os

app = FastAPI(title="MoodLens API", version="1.0.0")

# CORS — allow all origins in dev; lock down in production via ALLOWED_ORIGINS env var
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "*").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Serve frontend static files ─────────────────────────────────────────────
# Looks for ../frontend relative to this file (works locally and in Docker)
base_dir = Path(__file__).parent

# Look for frontend in a few common locations so the server works whether
# the static site is in `frontend/` (Docker layout) or in the repo root
# (single-repo layout used during local development).
candidate_dirs = [
    base_dir.parent / "frontend",
    base_dir / "frontend",
    base_dir,
    base_dir / "public",
]

FRONTEND_DIR = None
for d in candidate_dirs:
    if (d / "index.html").exists():
        FRONTEND_DIR = d
        break

if FRONTEND_DIR:
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

    @app.get("/app", include_in_schema=False)
    async def serve_frontend():
        return FileResponse(str(FRONTEND_DIR / "index.html"))

# ─── Mood Data ────────────────────────────────────────────────────────────────

MOOD_DATA = {
    "anxious": {
        "emoji": "😰",
        "micro_action": "Take 4 slow breaths: inhale 4s, hold 4s, exhale 6s. Do it right now.",
        "reframe": "Anxiety is your brain preparing you. The energy is real — only the story needs updating.",
        "journal": "What is the smallest thing I can control in this situation right now?"
    },
    "motivated": {
        "emoji": "🔥",
        "micro_action": "Write down your single most important task and start a 25-minute timer. Go.",
        "reframe": "Motivation is a wave — ride it now, build systems so you can surf when it's gone.",
        "journal": "What would I attempt if I knew I couldn't fail, and what's actually stopping me?"
    },
    "sad": {
        "emoji": "🌧",
        "micro_action": "Text or call one person you care about. Just say 'thinking of you.'",
        "reframe": "Sadness means something mattered. That's not weakness — that's depth.",
        "journal": "What am I grieving, and what would I want to say to that part of me?"
    },
    "grateful": {
        "emoji": "🙏",
        "micro_action": "Write 3 specific things you're grateful for — not vague, be precise and personal.",
        "reframe": "Gratitude isn't just a feeling. It's a lens. The more you use it, the sharper it gets.",
        "journal": "Who in my life deserves to hear how much they've shaped me, and what would I say?"
    },
    "stuck": {
        "emoji": "🪨",
        "micro_action": "Pick the tiniest version of your next step. Not the plan — just the next step. Do it.",
        "reframe": "Being stuck is often your mind asking for more information before it commits.",
        "journal": "If I imagine myself a year from now having broken through this — what did I do differently?"
    },
    "inspired": {
        "emoji": "✨",
        "micro_action": "Open a blank doc or notebook and brain-dump for 5 minutes without editing.",
        "reframe": "Inspiration has an expiration date. The gap between feeling it and using it is where ideas die.",
        "journal": "What idea keeps returning to me that I haven't given real time to yet?"
    },
    "tired": {
        "emoji": "😴",
        "micro_action": "Schedule a genuine break — not scrolling. Stand outside for 5 minutes.",
        "reframe": "Tired isn't a failure state. It's a signal that output has exceeded input. Rebalance.",
        "journal": "What am I carrying that isn't actually mine to carry?"
    },
    "angry": {
        "emoji": "⚡",
        "micro_action": "Write out what you're angry about — unfiltered — then put it away for 30 minutes.",
        "reframe": "Anger is clarity in disguise. It tells you what you value and what crosses the line.",
        "journal": "Beneath this anger, what am I actually protecting or afraid of losing?"
    },
    "hopeful": {
        "emoji": "🌅",
        "micro_action": "Write one concrete thing you can do this week to move toward what you're hoping for.",
        "reframe": "Hope is not passive. It's a direction. Now pair it with a single committed action.",
        "journal": "What does the life I'm hoping for actually look like, in specific detail?"
    },
    "lost": {
        "emoji": "🧭",
        "micro_action": "List 5 things that have made you lose track of time in a good way. Look for patterns.",
        "reframe": "Lost means the old map no longer fits the territory. That's not a problem — it's an invitation.",
        "journal": "What chapter of my life am I in right now, and what would I title it honestly?"
    }
}

FALLBACK_QUOTES = [
    {"q": "The only way to do great work is to love what you do.", "a": "Steve Jobs"},
    {"q": "In the middle of every difficulty lies opportunity.", "a": "Albert Einstein"},
    {"q": "It does not matter how slowly you go as long as you do not stop.", "a": "Confucius"},
    {"q": "The secret of getting ahead is getting started.", "a": "Mark Twain"},
    {"q": "We are what we repeatedly do. Excellence is not an act, but a habit.", "a": "Aristotle"},
    {"q": "Everything you've ever wanted is on the other side of fear.", "a": "George Addair"},
    {"q": "You are never too old to set another goal or to dream a new dream.", "a": "C.S. Lewis"},
]

# ─── Models ───────────────────────────────────────────────────────────────────

class MoodResponse(BaseModel):
    mood: str
    emoji: str
    quote: str
    author: str
    micro_action: str
    reframe: str
    journal: str
    quote_source: str  # "zenquotes" or "fallback"

# ─── Routes ───────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {"status": "ok", "service": "MoodLens API", "version": "1.0.0"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/moods")
def list_moods():
    """Return all available built-in moods."""
    return {
        "moods": [
            {"key": k, "emoji": v["emoji"]}
            for k, v in MOOD_DATA.items()
        ]
    }

@app.get("/quote/{mood}", response_model=MoodResponse)
async def get_mood_quote(mood: str):
    """Fetch a quote + growth insights for a given mood."""
    mood = mood.lower().strip()

    # Resolve insight — use known mood or default
    insight = MOOD_DATA.get(mood, {
        "emoji": "💭",
        "micro_action": "Pause for 60 seconds and simply notice what you're feeling without judging it.",
        "reframe": "Every emotion is data. You're not broken — you're informative.",
        "journal": "What does this feeling have to tell me that I've been too busy to hear?"
    })

    # Fetch quote from ZenQuotes
    quote_text, quote_author, source = await fetch_quote()

    return MoodResponse(
        mood=mood,
        emoji=insight["emoji"],
        quote=quote_text,
        author=quote_author,
        micro_action=insight["micro_action"],
        reframe=insight["reframe"],
        journal=insight["journal"],
        quote_source=source
    )

async def fetch_quote():
    """Try ZenQuotes API, fall back to local quotes on failure."""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get("https://zenquotes.io/api/random")
            response.raise_for_status()
            data = response.json()
            return data[0]["q"], data[0]["a"], "zenquotes"
    except Exception:
        fallback = random.choice(FALLBACK_QUOTES)
        return fallback["q"], fallback["a"], "fallback"


# Serve style.css and app.js next to /app. Mounted last so API routes win.
if FRONTEND_DIR:
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR)), name="frontend")
