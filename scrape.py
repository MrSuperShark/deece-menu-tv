"""Fetch today's Gordon Commons menu and save it as menu.json."""
import html, json, re, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

URL = "https://vassar.cafebonappetit.com/cafe/gordon/"

req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (dorm TV menu)"})
page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")

found = re.search(r"Bamco\.menu_items = (\{.*?\});\s*\n", page)
items = json.loads(found.group(1)) if found else {}  # no data when Gordon is closed

meals = []
for m in re.finditer(r"Bamco\.dayparts\['\d+'\] = (\{.*?\});\s*\n", page):
    d = json.loads(m.group(1))
    stations = []
    for s in d["stations"]:
        foods = []
        for i in s["items"]:
            it = items.get(i)
            if not it or it.get("special") != 1:  # featured items only, like the website
                continue
            foods.append({
                "name": html.unescape(it["label"]),
                "tags": sorted(set(it.get("cor_icon", {}).values()) if isinstance(it.get("cor_icon"), dict) else []),
            })
        if foods:
            stations.append({"name": html.unescape(s["label"]), "items": foods})
    meals.append({"name": d["label"].strip(), "start": d["starttime"], "end": d["endtime"], "stations": stations})

meals.sort(key=lambda x: x["start"])
now = datetime.now(ZoneInfo("America/New_York"))
with open("menu.json", "w") as f:
    json.dump({"date": now.strftime("%Y-%m-%d"), "updated": now.strftime("%-I:%M %p"), "meals": meals}, f, indent=1)
print(f"Saved {len(meals)} meals")
