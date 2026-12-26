import json
import re
import urllib.request
from datetime import datetime, timezone

CF_HANDLE = "Manish_."
CC_HANDLE = "kumarmanish30"
LC_HANDLE = "Shashank-Shekhar71"
AT_HANDLE = "Manish98"

HEADERS = {"User-Agent": "Mozilla/5.0"}

def fetch_cf(handle):
    try:
        url = f"https://codeforces.com/api/user.info?handles={handle}"
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=15) as res:
            data = json.loads(res.read().decode())
            if data.get("status") == "OK":
                return str(data["result"][0].get("rating", "Unrated"))
    except Exception:
        pass
    return None

def fetch_lc(handle):
    try:
        url = "https://leetcode.com/graphql"
        payload = json.dumps({
            "query": "query($username: String!) { userContestRanking(username: $username) { rating } }",
            "variables": {"username": handle}
        }).encode()
        req = urllib.request.Request(
            url, data=payload,
            headers={**HEADERS, "Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=15) as res:
            data = json.loads(res.read().decode())
            ranking = data.get("data", {}).get("userContestRanking")
            if ranking and ranking.get("rating"):
                return str(round(ranking["rating"]))
    except Exception:
        pass
    return None

def fetch_cc(handle):
    try:
        url = f"https://www.codechef.com/users/{handle}"
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=15) as res:
            html = res.read().decode("utf-8", errors="ignore")
            m = re.search(r'class="rating-number">\s*(\d+)', html)
            if m:
                return m.group(1)
    except Exception:
        pass
    return None

def fetch_at(handle):
    try:
        url = f"https://atcoder.jp/users/{handle}/history/json"
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=15) as res:
            data = json.loads(res.read().decode())
            if data:
                return str(data[-1].get("NewRating", "Unrated"))
    except Exception:
        pass
    return None

try:
    with open("ratings.json", "r", encoding="utf-8") as f:
        ratings = json.load(f)
except FileNotFoundError:
    ratings = {"cf": "--", "cc": "--", "lc": "--", "at": "--"}

for key, fn, handle in [
    ("cf", fetch_cf, CF_HANDLE),
    ("cc", fetch_cc, CC_HANDLE),
    ("lc", fetch_lc, LC_HANDLE),
    ("at", fetch_at, AT_HANDLE),
]:
    val = fn(handle)
    if val:
        ratings[key] = val

ratings["updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

with open("ratings.json", "w", encoding="utf-8") as f:
    json.dump(ratings, f, indent=2)