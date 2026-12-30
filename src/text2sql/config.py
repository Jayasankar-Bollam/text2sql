import os
from dotenv import load_dotenv

load_dotenv()

MAIN_MODEL = "google_genai:gemini-3.5-flash-lite"
FALLBACK_MODEL = "google_genai:gemini-3.1-flash-lite"
MAX_RETRIES = 5

REDIS_URL = os.environ.get("REDIS_URL") or "redis://localhost:6379"
CACHE_SECONDS = 24 * 60 * 60 