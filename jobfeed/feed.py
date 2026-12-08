"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"
CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
TRACKING_PARAMS = {"gclid", "fbclid", "msclkid"}  # plus every utm_* param

def load(path=DATA_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def _fold(text):
    """'  DATA  Analyst ' -> 'data analyst', so case and extra spaces don't matter."""
    return " ".join(str(text or "").split()).casefold()

def normalize_city(city):
    c = " ".join(city.split())
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def _clean_url(url):
    """Drop tracking params (utm_*, gclid...), scheme, #fragment and trailing '/' from a link."""
    parts = urlsplit(str(url or "").strip())
    query = sorted((k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
                   if not k.lower().startswith("utm_") and k.lower() not in TRACKING_PARAMS)
    return parts.netloc.lower() + parts.path.rstrip("/") + ("?" + urlencode(query) if query else "")

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city + link), ignoring
    case, extra spaces, city aliases and tracking params in the link. Keeps the first copy."""
    seen, out = set(), []
    for j in jobs:
        k = (_fold(j["company"]), _fold(j["title"]), normalize_city(j["city"]), _clean_url(j.get("url")))
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Cleaned posts in `city` (any case or alias) whose title contains `role_contains`
    (any case), newest first. Empty filters are ignored."""
    out = [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if not fresher_only or is_fresher(j)]
    if city and city.strip():
        want = normalize_city(city)
        out = [j for j in out if j["city"] == want]
    if role_contains and role_contains.strip():
        text = _fold(role_contains)
        out = [j for j in out if text in _fold(j["title"])]
    # posted_on is ISO YYYY-MM-DD, so text order is date order; ties keep feed order.
    return sorted(out, key=lambda j: j.get("posted_on") or "", reverse=True)
