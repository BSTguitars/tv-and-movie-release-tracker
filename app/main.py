from fastapi import FastAPI, Form
from fastapi.responses import RedirectResponse, HTMLResponse
from dotenv import load_dotenv
from pathlib import Path
import os

from app.trakt import (
    exchange_code_for_token,
    get_current_user,
    get_watchlist,
    add_to_watchlist,
    remove_from_watchlist,   # <-- ADDED
    search_trakt,
    get_new_releases_since_added,
    get_new_in_last_days,
    get_my_calendar,
)

load_dotenv()

app = FastAPI()

WEB_INDEX = Path("web/index.html")


@app.get("/", response_class=HTMLResponse)
def index():
    return WEB_INDEX.read_text(encoding="utf-8")


@app.get("/auth/trakt")
def trakt_auth_start():
    client_id = os.getenv("TRAKT_CLIENT_ID")
    redirect_uri = "http://localhost:8765/auth/trakt/callback"

    url = (
        "https://trakt.tv/oauth/authorize"
        f"?response_type=code"
        f"&client_id={client_id}"
        f"&redirect_uri={redirect_uri}"
    )

    return RedirectResponse(url)


@app.get("/auth/trakt/callback")
def trakt_auth_callback(code: str | None = None):
    if not code:
        return {"error": "no code returned"}

    return exchange_code_for_token(code)


@app.get("/trakt/me")
def trakt_me():
    return get_current_user()


@app.get("/trakt/watchlist")
def trakt_watchlist():
    return get_watchlist()


@app.post("/trakt/watchlist/add")
def trakt_watchlist_add(
    trakt_type: str = Form(...),
    trakt_id: int = Form(...),
):
    return add_to_watchlist(trakt_type=trakt_type, trakt_id=trakt_id)


# ✅ NEW: remove from watchlist
@app.post("/trakt/watchlist/remove")
def trakt_watchlist_remove(
    trakt_type: str = Form(...),
    trakt_id: int = Form(...),
):
    return remove_from_watchlist(trakt_type=trakt_type, trakt_id=trakt_id)


@app.get("/trakt/search")
def trakt_search(q: str, trakt_type: str = "show"):
    return search_trakt(query=q, trakt_type=trakt_type)


# Legacy "new" logic (kept for now)
@app.get("/trakt/new")
def trakt_new(limit: int = 50, days: int | None = None):
    if days is not None:
        return get_new_in_last_days(days=days, limit=limit)
    return get_new_releases_since_added(limit=limit)


# Calendar-based upcoming/recent releases for your tracked items
@app.get("/trakt/calendar/shows")
def trakt_calendar_shows(days: int = 7, start_date: str | None = None):
    return get_my_calendar(kind="shows", start_date=start_date, days=days)


@app.get("/trakt/calendar/movies")
def trakt_calendar_movies(days: int = 7, start_date: str | None = None):
    return get_my_calendar(kind="movies", start_date=start_date, days=days)
