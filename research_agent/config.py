import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ── Active provider ──────────────────────────────────────────────────────────
# Set PROVIDER in .env to switch between: claude, openai, gemini, groq, deepseek
PROVIDER = os.environ.get("PROVIDER", "claude").lower()

# ── API keys (fill whichever provider you use) ───────────────────────────────
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
OPENAI_API_KEY    = os.environ.get("OPENAI_API_KEY", "")
GEMINI_API_KEY    = os.environ.get("GEMINI_API_KEY", "")
GROQ_API_KEY      = os.environ.get("GROQ_API_KEY", "")
DEEPSEEK_API_KEY  = os.environ.get("DEEPSEEK_API_KEY", "")

# ── Default and deep models per provider ────────────────────────────────────
# "default" → everyday use (fast, cheap)
# "deep"    → toggled with --deep flag (better reasoning, costs more)
PROVIDER_MODELS = {
    "claude": {
        "default": "claude-sonnet-4-6",
        "deep":    "claude-opus-4-8",
    },
    "openai": {
        "default": "gpt-4o-mini",
        "deep":    "gpt-4o",
    },
    "gemini": {
        "default": "gemini-2.0-flash",
        "deep":    "gemini-2.5-pro",
    },
    "groq": {
        "default": "llama-3.3-70b-versatile",
        "deep":    "llama-3.3-70b-versatile",
    },
    "deepseek": {
        "default": "deepseek-chat",
        "deep":    "deepseek-reasoner",
    },
}

# Vision support per provider (used by figure_describer)
PROVIDER_HAS_VISION = {
    "claude":   True,
    "openai":   True,
    "gemini":   True,
    "groq":     True,   # via llama-3.2-11b-vision-preview
    "deepseek": False,
}


def get_model(deep: bool = False) -> str:
    models = PROVIDER_MODELS.get(PROVIDER, PROVIDER_MODELS["claude"])
    return models["deep"] if deep else models["default"]


def get_api_key() -> str:
    keys = {
        "claude":   ANTHROPIC_API_KEY,
        "openai":   OPENAI_API_KEY,
        "gemini":   GEMINI_API_KEY,
        "groq":     GROQ_API_KEY,
        "deepseek": DEEPSEEK_API_KEY,
    }
    key = keys.get(PROVIDER, "")
    if not key:
        raise RuntimeError(
            f"No API key found for provider '{PROVIDER}'. "
            f"Set {PROVIDER.upper()}_API_KEY in your .env file."
        )
    return key


# ── Paths ────────────────────────────────────────────────────────────────────
OUTPUT_DIR = Path(__file__).parent.parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

LONG_PAPER_TOKEN_THRESHOLD = 180_000
CHARS_PER_TOKEN = 4
