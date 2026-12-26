import json
import re
import urllib.request
from datetime import datetime, timezone

CF_HANDLE = "Manish_."
CC_HANDLE = "kumarmanish30"
LC_HANDLE = "Shashank-Shekhar71"
AT_HANDLE = "Manish98"

HEADERS = {"User-Agent": "Mozilla/5.0"}

def fetch_cf_max(handle):
    try:
        url = f"https://codeforces.com/api/user.info?handles={handle}"
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=15) as res:
            data = json.loads(res.read().decode())
            if data.get("status") == "OK":
                user = data["result"][0]
                best = user.get("maxRating") or user.get("rating")
                if best is not None:
                    return str(best)
    except Exception:
        pass
    return None

def fetch_lc_max(handle):
    try:
        url = "https://leetcode.com/graphql"
        payload = json.dumps({
            "query": """
                query($username: String!) {
                  userContestRanking(username: $username) { rating }
                  userContestRankingHistory(username: $username) {
                    attended
                    rating
                  }
                }
            """,
            "variables": {"username": handle}
        }).encode()
        req = urllib.request.Request(
            url, data=payload,
            headers={**HEADERS, "Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=15) as res:
            data = json.loads(res.read().decode()).get("data", {})
            history = data.get("userContestRankingHistory") or []
            attended_ratings = [
                item["rating"] for item in history
                if item.get("attended") and item.get("rating") is not None
            ]
            if attended_ratings:
                return str(round(max(attended_ratings)))
            ranking = data.get("userContestRanking")
            if ranking and ranking.get("rating") is not None:
                return str(round(ranking["rating"]))
    except Exception:
        pass
    return None

def fetch_cc_max(handle):
    try:
        url = f"https://www.codechef.com/users/{handle}"
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=15) as res:
            html = res.read().decode("utf-8", errors="ignore")
            m_highest = re.search(r'Highest\s*Rating\s*</span>\s*<[^>]*>\s*(\d+)', html, re.IGNORECASE)
            if m_highest:
                return m_highest.group(1)
            m_all = re.findall(r'class="rating-number">\s*(\d+)', html)
            if m_all:
                return str(max(int(x) for x in m_all))
    except Exception:
        pass
    return None

def fetch_at_max(handle):
    try:
        url = f"https://atcoder.jp/users/{handle}/history/json"
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=15) as res:
            data = json.loads(res.read().decode())
            ratings_list = [
                item.get("NewRating") for item in data
                if item.get("NewRating") is not None
            ]
            if ratings_list:
                return str(max(ratings_list))
    except Exception:
        pass
    return None

try:
    with open("ratings.json", "r", encoding="utf-8") as f:
        ratings = json.load(f)
except FileNotFoundError:
    ratings = {"cf": "--", "cc": "--", "lc": "--", "at": "--"}

for key, max_key, fn, handle in [
    ("cf", "cfMax", fetch_cf_max, CF_HANDLE),
    ("cc", "ccMax", fetch_cc_max, CC_HANDLE),
    ("lc", "lcMax", fetch_lc_max, LC_HANDLE),
    ("at", "atMax", fetch_at_max, AT_HANDLE),
]:
    val = fn(handle)
    if val:
        ratings[max_key] = val
        ratings[key] = val

ratings["updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

with open("ratings.json", "w", encoding="utf-8") as f:
    json.dump(ratings, f, indent=2)
