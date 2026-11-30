"""Refresh the public Steam statistics used by both Fun pages."""

import json
import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
from html.parser import HTMLParser
from pathlib import Path
from tempfile import NamedTemporaryFile
from xml.etree import ElementTree

import requests
import yaml


ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "_data/game_library.yml"
SNAPSHOT = ROOT / "_data/steam_stats.json"
STEAM_ID = "76561199350578330"
PROFILE = f"https://steamcommunity.com/profiles/{STEAM_ID}"
PLAYTIME = f"https://playtime-panorama.superserio.us/api/playtime/{STEAM_ID}"


def get(url, **params):
    for attempt in range(3):
        try:
            response = requests.get(url, params=params, timeout=(10, 25))
            response.raise_for_status()
            return response
        except requests.RequestException:
            if attempt == 2:
                raise
            time.sleep(2 ** (attempt + 1))


def played_games():
    data = get(PLAYTIME).json()
    games = {game["appid"]: game for game in data["games"]}
    if str(data["steamID"]) != STEAM_ID or not games or data["game_count"] != len(games):
        raise ValueError("Steam returned an incomplete game library")
    return games


def hours(minutes):
    if type(minutes) is not int or minutes < 0:
        raise ValueError(f"Invalid playtime in minutes: {minutes!r}")
    result = (Decimal(minutes) / 60).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return float(result) if result % 1 else int(result)


class PageText(HTMLParser):
    """Steam's newer achievement pages render the public count in the HTML."""

    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden = False

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.hidden = True

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.hidden = False

    def handle_data(self, text):
        if not self.hidden:
            self.parts.append(text)


def achievement_counts(appid):
    stats = get(f"{PROFILE}/stats/{appid}/", xml=1)
    if stats.content.lstrip().startswith(b"<?xml"):
        root = ElementTree.fromstring(stats.content)
        if root.findtext("player/steamID64") != STEAM_ID or root.findtext("privacyState") != "public":
            raise ValueError(f"Player achievements unavailable for {appid}")
        achievements = root.findall("achievements/achievement")
        if achievements:
            states = [achievement.get("closed") for achievement in achievements]
            if not all(state in ("0", "1") for state in states):
                raise ValueError(f"Invalid achievement state for {appid}")
            return states.count("1"), len(states)

    # Some older games redirect the XML request to an HTML page.
    page = PageText()
    page.feed(get(f"{PROFILE}/achievements/{appid}", l="english").text)
    match = re.search(r"([\d,]+)\s*/\s*([\d,]+)\s+achievements? unlocked\b",
                      " ".join(page.parts), re.IGNORECASE)
    if match:
        unlocked, total = (int(number.replace(",", "")) for number in match.groups())
        if 0 <= unlocked <= total and total > 0:
            return unlocked, total
    raise ValueError(f"No public achievement counts for {appid}")


def refresh(catalog, previous):
    owned = played_games()
    tracked = [game for game in catalog["featured"] + catalog["more"]
               if game.get("source") != "external"]

    def update(game):
        appid = game["id"]
        key = str(appid)
        stats = {}
        if appid in owned:
            playtime = owned[appid]
            stats["hours"] = hours(playtime["playtime_forever"])
            stats["recent"] = hours(playtime.get("playtime_2weeks", 0))
        elif game.get("source") == "shared":
            if "hours" in previous.get(key, {}):
                stats["hours"] = previous[key]["hours"]
        else:
            raise ValueError(f"Missing previously listed game {appid} in Steam response")

        if game.get("steam_achievements", True):
            stats["unlocked"], stats["achievements"] = achievement_counts(appid)
        return key, stats

    with ThreadPoolExecutor(max_workers=3) as pool:
        return dict(pool.map(update, tracked))


def main():
    catalog = yaml.safe_load(CATALOG.read_text(encoding="utf-8"))
    previous = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    games = refresh(catalog, previous["games"])
    updated = datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")
    result = {"updated_at": updated, "games": games}
    # Publish the timestamp and all stats together after every source succeeds.
    with NamedTemporaryFile("w", dir=SNAPSHOT.parent, encoding="utf-8", delete=False) as output:
        json.dump(result, output, indent=2)
        output.write("\n")
    Path(output.name).replace(SNAPSHOT)
    print(f"Updated {len(games)} Steam games at {updated}")


if __name__ == "__main__":
    main()
