import os
import time
import json
import requests
from datetime import datetime, timezone, timedelta, date

TRAKT_TOKEN_URL = "https://api.trakt.tv/oauth/token"
TRAKT_API_BASE = "https://api.trakt.tv"
TOKEN_FILE = "data/trakt_tokens.json"


def _load_tokens():
    if not os.path.exists(TOKEN_FILE):
        return None
    with open(TOKEN_FILE, "r") as f:
        return json.load(f)


def _headers(access_token: str):
    return {
        "Authorization": f"Bearer {access_token}",
        "trakt-api-version": "2",
        "trakt-api-key": os.getenv("TRAKT_CLIENT_ID") or "",
        "Content-Type": "application/json",
    }


def exchange_code_for_token(code: str):
    client_id = os.getenv("TRAKT_CLIENT_ID")
    client_secret = os.getenv("TRAKT_CLIENT_SECRET")
    redirect_uri = "http://localhost:8765/auth/trakt/callback"

    if not client_id or not client_secret:
        return {"error": "Missing TRAKT_CLIENT_ID or TRAKT_CLIENT_SECRET"}

    payload = {
        "code": code,
        "client_id": client_id,
        "client_secret": client_secret,
        "redirect_uri": redirect_uri,
        "grant_type": "authorization_code",
    }

    r = requests.post(TRAKT_TOKEN_URL, json=payload, timeout=20)
    data = r.json()

    if r.status_code != 200:
        return {"error": "Token exchange failed", "status_code": r.status_code, "response": data}

    token_data = {
        "access_token": data.get("access_token"),
        "refresh_token": data.get("refresh_token"),
        "expires_in": data.get("expires_in"),
        "created_at": int(time.time()),
    }

    with open(TOKEN_FILE, "w") as f:
        json.dump(token_data, f, indent=2)

    def mask(s: str):
        if not s:
            return ""
        return f"{s[:4]}...{s[-4:]}"

    return {
        "status": "token saved",
        "access_token": mask(token_data["access_token"]),
        "refresh_token": mask(token_data["refresh_token"]),
        "expires_in_seconds": token_data["expires_in"],
    }


def get_current_user():
    tokens = _load_tokens()
    if not tokens or not tokens.get("access_token"):
        return {"error": "No access token found. Re-auth at /auth/trakt"}

    access_token = tokens["access_token"]
    r = requests.get(f"{TRAKT_API_BASE}/users/me", headers=_headers(access_token), timeout=20)

    try:
        data = r.json()
    except Exception:
        data = {"raw": r.text}

    if r.status_code != 200:
        return {"error": "Failed to fetch user", "status_code": r.status_code, "response": data}

    return {"status": "ok", "user": data}


def get_watchlist():
    tokens = _load_tokens()
    if not tokens or not tokens.get("access_token"):
        return {"error": "No access token found. Re-auth at /auth/trakt"}

    access_token = tokens["access_token"]

    r = requests.get(
        f"{TRAKT_API_BASE}/sync/watchlist",
        headers=_headers(access_token),
        timeout=20,
    )

    try:
        data = r.json()
    except Exception:
        data = {"raw": r.text}

    if r.status_code != 200:
        return {
            "error": "Failed to fetch watchlist",
            "status_code": r.status_code,
            "response": data,
        }

    return {"status": "ok", "items": data}


def add_to_watchlist(trakt_type: str, trakt_id: int):
    tokens = _load_tokens()
    if not tokens or not tokens.get("access_token"):
        return {"error": "No access token found. Re-auth at /auth/trakt"}

    access_token = tokens["access_token"]

    trakt_type = (trakt_type or "").strip().lower()
    if trakt_type not in ("movies", "shows"):
        return {"error": "trakt_type must be 'movies' or 'shows'"}

    payload = {trakt_type: [{"ids": {"trakt": int(trakt_id)}}]}

    r = requests.post(
        f"{TRAKT_API_BASE}/sync/watchlist",
        headers=_headers(access_token),
        json=payload,
        timeout=20,
    )

    try:
        data = r.json()
    except Exception:
        data = {"raw": r.text}

    if r.status_code not in (200, 201):
        return {
            "error": "Failed to add to watchlist",
            "status_code": r.status_code,
            "response": data,
        }

    return {"status": "ok", "result": data}


def remove_from_watchlist(trakt_type: str, trakt_id: int):
    tokens = _load_tokens()
    if not tokens or not tokens.get("access_token"):
        return {"error": "No access token found. Re-auth at /auth/trakt"}

    access_token = tokens["access_token"]

    trakt_type = (trakt_type or "").strip().lower()
    if trakt_type not in ("movies", "shows"):
        return {"error": "trakt_type must be 'movies' or 'shows'"}

    payload = {trakt_type: [{"ids": {"trakt": int(trakt_id)}}]}

    r = requests.post(
        f"{TRAKT_API_BASE}/sync/watchlist/remove",
        headers=_headers(access_token),
        json=payload,
        timeout=20,
    )

    try:
        data = r.json()
    except Exception:
        data = {"raw": r.text}

    if r.status_code not in (200, 201):
        return {
            "error": "Failed to remove from watchlist",
            "status_code": r.status_code,
            "response": data,
        }

    return {"status": "ok", "result": data}


def search_trakt(query: str, trakt_type: str = "show"):
    tokens = _load_tokens()
    if not tokens or not tokens.get("access_token"):
        return {"error": "No access token found. Re-auth at /auth/trakt"}

    trakt_type = (trakt_type or "").strip().lower()
    if trakt_type not in ("show", "movie"):
        return {"error": "trakt_type must be 'show' or 'movie'"}

    access_token = tokens["access_token"]

    r = requests.get(
        f"{TRAKT_API_BASE}/search/{trakt_type}",
        headers=_headers(access_token),
        params={"query": query, "limit": 10},
        timeout=20,
    )

    try:
        data = r.json()
    except Exception:
        data = {"raw": r.text}

    if r.status_code != 200:
        return {
            "error": "Search failed",
            "status_code": r.status_code,
            "response": data,
        }

    return {"status": "ok", "results": data}


def _parse_iso(dt_str: str | None):
    if not dt_str:
        return None
    # Trakt uses Z for UTC sometimes; Python wants +00:00
    s = dt_str.replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(s)
    except Exception:
        return None


def get_new_releases_since_added(limit: int = 50):
    """
    Looks at your Trakt watchlist (shows only) and returns any where the latest
    aired episode is newer than when you added it to the watchlist.
    """
    wl = get_watchlist()
    if wl.get("status") != "ok":
        return wl

    tokens = _load_tokens()
    if not tokens or not tokens.get("access_token"):
        return {"error": "No access token found. Re-auth at /auth/trakt"}

    access_token = tokens["access_token"]

    items = wl.get("items", [])
    out = []

    for it in items[:limit]:
        if it.get("type") != "show":
            continue

        listed_at = _parse_iso(it.get("listed_at"))
        show = it.get("show") or {}
        ids = show.get("ids") or {}
        show_id = ids.get("slug") or ids.get("trakt")
        if not show_id:
            continue

        # Latest aired episode
        r = requests.get(
            f"{TRAKT_API_BASE}/shows/{show_id}/last_episode",
            headers=_headers(access_token),
            timeout=20,
        )

        try:
            ep = r.json()
        except Exception:
            ep = {"raw": r.text}

        if r.status_code != 200 or not isinstance(ep, dict):
            continue

        first_aired = _parse_iso(ep.get("first_aired"))

        # If we can't compare, skip
        if not listed_at or not first_aired:
            continue

        if first_aired > listed_at:
            out.append({
                "title": show.get("title"),
                "year": show.get("year"),
                "show_ids": ids,
                "added_at": it.get("listed_at"),
                "latest_episode": {
                    "season": ep.get("season"),
                    "number": ep.get("number"),
                    "title": ep.get("title"),
                    "first_aired": ep.get("first_aired"),
                },
            })

    return {"status": "ok", "new_releases": out, "count": len(out)}


def get_new_in_last_days(days: int = 7, limit: int = 50):
    wl = get_watchlist()
    if wl.get("status") != "ok":
        return wl

    tokens = _load_tokens()
    if not tokens or not tokens.get("access_token"):
        return {"error": "No access token found. Re-auth at /auth/trakt"}

    access_token = tokens["access_token"]

    cutoff = datetime.now(timezone.utc) - timedelta(days=int(days))

    items = wl.get("items", [])
    out = []

    for it in items[:limit]:
        if it.get("type") != "show":
            continue

        show = it.get("show") or {}
        ids = show.get("ids") or {}
        show_id = ids.get("slug") or ids.get("trakt")
        if not show_id:
            continue

        r = requests.get(
            f"{TRAKT_API_BASE}/shows/{show_id}/last_episode",
            headers=_headers(access_token),
            timeout=20,
        )

        try:
            ep = r.json()
        except Exception:
            ep = {"raw": r.text}

        if r.status_code != 200 or not isinstance(ep, dict):
            continue

        first_aired = _parse_iso(ep.get("first_aired"))
        if not first_aired:
            continue

        if first_aired >= cutoff:
            out.append({
                "title": show.get("title"),
                "year": show.get("year"),
                "show_ids": ids,
                "latest_episode": {
                    "season": ep.get("season"),
                    "number": ep.get("number"),
                    "title": ep.get("title"),
                    "first_aired": ep.get("first_aired"),
                },
            })

    return {"status": "ok", "days": int(days), "new_releases": out, "count": len(out)}


def get_my_calendar(kind: str = "shows", start_date: str | None = None, days: int = 7):
    """
    kind: "shows" or "movies"
    Returns Trakt 'my calendar' items for the given window.
    """
    tokens = _load_tokens()
    if not tokens or not tokens.get("access_token"):
        return {"error": "No access token found. Re-auth at /auth/trakt"}

    kind = (kind or "").strip().lower()
    if kind not in ("shows", "movies"):
        return {"error": "kind must be 'shows' or 'movies'"}

    if not start_date:
        start_date = date.today().isoformat()

    access_token = tokens["access_token"]

    r = requests.get(
        f"{TRAKT_API_BASE}/calendars/my/{kind}/{start_date}/{int(days)}",
        headers=_headers(access_token),
        params={"extended": "full"},
        timeout=20,
    )

    try:
        data = r.json()
    except Exception:
        data = {"raw": r.text}

    if r.status_code != 200:
        return {
            "error": "Failed to fetch calendar",
            "status_code": r.status_code,
            "response": data,
        }

    return {"status": "ok", "kind": kind, "start_date": start_date, "days": int(days), "items": data}
