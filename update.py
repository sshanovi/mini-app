import json, os, re, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone

def get(url, headers={}):
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return r.read()

def api(path):
    return json.loads(get("https://api.football-data.org/v4/competitions/PL/" + path,
                          {"X-Auth-Token": os.environ["FOOTBALL_KEY"]}))

matches = [{"date": m["utcDate"], "status": m["status"],
            "home": m["homeTeam"]["shortName"], "away": m["awayTeam"]["shortName"],
            "score": m["score"]["fullTime"]} for m in api("matches")["matches"]]

table = [{"pos": t["position"], "team": t["team"]["shortName"], "played": t["playedGames"],
          "gd": t["goalDifference"], "pts": t["points"]}
         for t in api("standings")["standings"][0]["table"]]

news = []
for item in ET.fromstring(get("https://feeds.bbci.co.uk/sport/football/rss.xml")).iter("item"):
    title = item.findtext("title", "")
    text = title + " " + item.findtext("description", "")
    if re.search(r"\b(transfers?|sign(s|ed|ing)?|loan|bid)\b", text, re.I):
        news.append({"title": title, "link": item.findtext("link"), "date": item.findtext("pubDate")})

os.makedirs("site", exist_ok=True)
with open("site/data.json", "w") as f:
    json.dump({"updated": datetime.now(timezone.utc).isoformat(), "matches": matches,
               "table": table, "news": news[:15]}, f)
