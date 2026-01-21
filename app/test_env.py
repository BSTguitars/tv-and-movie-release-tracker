from dotenv import load_dotenv
import os

load_dotenv()

needed = ["TRAKT_CLIENT_ID", "TRAKT_CLIENT_SECRET", "TMDB_REGION"]
missing = [k for k in needed if not os.getenv(k)]

if missing:
    print("Missing:", ", ".join(missing))
else:
    print("OK: env vars loaded")
