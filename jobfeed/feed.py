"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, os, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

DEFAULT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "jobs.json")

def load(path=None):
    with open(path or DEFAULT_PATH) as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join(city.split())
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return int(nums[0]) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def _key(text):
    return " ".join(text.split()).lower()

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (_key(j["company"]), _key(j["title"]), normalize_city(j["city"]).lower())
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Clean, filter and sort jobs (newest first). Safe to call on raw or already-cleaned jobs."""
    out = [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if fresher_only:
        out = [j for j in out if is_fresher(j)]
    if city and city.strip():
        want = normalize_city(city)
        out = [j for j in out if j["city"] == want]
    if role_contains and role_contains.strip():
        q = role_contains.strip().lower()
        out = [j for j in out if q in j["title"].lower()]
    out.sort(key=lambda j: j["id"])
    out.sort(key=lambda j: j["posted_on"], reverse=True)
    return out
