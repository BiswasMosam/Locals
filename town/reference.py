"""The hiring panel's reference set (study/panel.md section 4): twenty junior portfolios, drawn by a rule, never by hand.

The rule, as written before the draw: a GitHub user located in India, with a personal site repository
(<login>.github.io) or a repository named or described as a portfolio; who describes themselves as a student, a recent
graduate or looking for a first role; with at least three repositories of their own (not forks) and a commit in 2025 or
2026. The search results that meet it are shuffled with a seed from secrets.randbits(32) and the first twenty taken.

How each part is read by code (written into study/panel.md section 6 with the seed):
- the search is fixed: two repository queries (a portfolio by name or description; a repository named like a site),
  each pushed in 2025 or later and not a fork, up to three pages of 100 per month the repository was created in
  (2023 to 2026), newest push first; profiles are read 100 at a time through GraphQL;
- "located in India" is the profile's location naming India, a state or union territory, or one of the larger cities;
- "a student, a recent graduate or looking for a first role" is the profile's bio, by the words in STUDENT; a bio that
  also says senior, lead, a title above junior or years of experience is not a junior's;
- the panel reads a site, so a portfolio needs one: the <login>.github.io site, else the portfolio repository's
  homepage, and it must answer when its turn comes (one that does not is passed over, and counted).

Everything is kept in runs/panel/reference/ (ignored by git): the draw in draw.json, each portfolio's evidence in
NN/evidence.json. No login, name or link from the set leaves this machine; results about it are counts."""
import json
import os
import random
import re
import secrets
import time
import urllib.parse
from datetime import date
from pathlib import Path

from . import panel

FOLDER = panel.PANEL / "reference"
SIZE = 20
PER_PAGE = 100
PAGES = 3  # per query and month: up to 300 repositories each
QUERIES = ("portfolio in:name,description fork:false pushed:>=2025-01-01",
           "github.io in:name fork:false pushed:>=2025-01-01")
SLICES = [(f"{y}-{m:02d}-01", f"{y + m // 12}-{m % 12 + 1:02d}-01") for y in range(2023, 2027) for m in range(1, 13)]
PROFILES = """query($ids: [ID!]!) { nodes(ids: $ids) { ... on User { login location bio websiteUrl
  repositories(ownerAffiliations: OWNER, isFork: false) { totalCount } } } }"""
CANDIDATE = "biswasmosam"  # the candidate is compared with the set, never part of it

STUDENT = re.compile(r"\b(student|undergrad\w*|b\.?\s?tech|m\.?\s?tech|bca|mca|b\.?\s?sc|final[- ]year|pursuing|fresher|"
                     r"(recent|new|fresh)\s+grad\w*|graduate|graduating|looking for|seeking|open to (work|opportunit\w*)|"
                     r"intern(ship)?s?)\b", re.I)
B_E = re.compile(r"\bB\.\s?E\b")  # "B.E" only with its dot and capitals: "be" is a word
NOT_JUNIOR = re.compile(r"\b(senior|sr\.|lead|principal|staff engineer|architect|manager|head of|director|founder|"
                        r"co-?founder|cto|ceo|professor|\d+\+?\s*(years|yrs))\b", re.I)
INDIA = re.compile(r"\b(india|bharat|" + "|".join([
    "andhra pradesh", "arunachal", "assam", "bihar", "chhattisgarh", "goa", "gujarat", "haryana", "himachal", "jharkhand",
    "karnataka", "kerala", "madhya pradesh", "maharashtra", "manipur", "meghalaya", "mizoram", "nagaland", "odisha",
    "orissa", "rajasthan", "sikkim", "tamil nadu", "tamilnadu", "telangana", "tripura", "uttar pradesh", "uttarakhand",
    "west bengal", "jammu", "kashmir", "ladakh", "puducherry", "pondicherry", "chandigarh", "delhi", "new delhi",
    "mumbai", "bombay", "navi mumbai", "thane", "pune", "bengaluru", "bangalore", "hyderabad", "chennai", "madras",
    "kolkata", "calcutta", "ahmedabad", "surat", "vadodara", "jaipur", "lucknow", "kanpur", "nagpur", "indore", "bhopal",
    "patna", "noida", "gurgaon", "gurugram", "ghaziabad", "kochi", "cochin", "coimbatore", "madurai", "visakhapatnam",
    "vizag", "vijayawada", "bhubaneswar", "dehradun", "guwahati", "ranchi", "mysore", "mysuru", "mangalore", "mangaluru",
    "thiruvananthapuram", "trivandrum", "nashik", "aurangabad", "raipur", "varanasi", "prayagraj", "allahabad", "agra",
    "jodhpur", "udaipur", "kota", "ludhiana", "amritsar", "jalandhar", "mohali", "rajkot", "gwalior", "jabalpur"]) + r")\b", re.I)


def located_in_india(location):
    return bool(INDIA.search(location or ""))


def junior(bio):
    bio = bio or ""
    return bool(STUDENT.search(bio) or B_E.search(bio)) and not NOT_JUNIOR.search(bio)


def portfolio_repo(repo, login):
    """A personal site repository, or one named or described as a portfolio (the search also finds near misses)."""
    name = (repo.get("name") or "").lower()
    return name == f"{login.lower()}.github.io" or "portfolio" in name or "portfolio" in (repo.get("description") or "").lower()


def search(net, say=print):
    """Every repository the fixed queries return: owner login -> the portfolio repositories found for them."""
    found, ids, asked = {}, {}, 0
    for q in QUERIES:
        for start, end in SLICES:
            query = f"{q} created:{start}..{end}"
            for n in range(1, PAGES + 1):
                url = (f"{panel.API}/search/repositories?q={urllib.parse.quote(query)}&sort=updated&order=desc"
                       f"&per_page={PER_PAGE}&page={n}")
                before = net.calls
                status, data, _ = net.json(url)
                if net.calls > before:
                    asked += 1
                    time.sleep(2.2)  # the search API allows 30 a minute
                if status != 200:
                    say(f"  search answered {status} for {query} page {n}; left out")
                    break
                items = data.get("items", [])
                for r in items:
                    owner = r.get("owner") or {}
                    if owner.get("type") != "User" or not portfolio_repo(r, owner.get("login", "")):
                        continue
                    ids[owner["login"]] = owner.get("node_id")
                    found.setdefault(owner["login"], []).append(
                        {k: r.get(k) for k in ("full_name", "name", "homepage", "pushed_at")})
                if len(items) < PER_PAGE:
                    break
        say(f"  {q.split(' in:')[0]}: {len(found)} people so far ({asked} searches asked, the rest from the cache)")
    return found, ids


def users(ids, net):
    """Location, bio and how many repositories of their own (not forks), 100 profiles to a GraphQL question."""
    out, keys = {}, sorted(i for i in ids.values() if i)
    for k in range(0, len(keys), 100):
        got = net.graphql(PROFILES, {"ids": keys[k:k + 100]})
        for u in ((got.get("data") or {}).get("nodes") or []):
            if u and u.get("login"):
                out[u["login"]] = {"location": u.get("location"), "bio": u.get("bio"), "blog": u.get("websiteUrl"),
                                   "own_repos": (u.get("repositories") or {}).get("totalCount", 0)}
    return out


def site_of(login, repos):
    for r in repos:
        if (r["name"] or "").lower() == f"{login.lower()}.github.io":
            return f"https://{login.lower()}.github.io/"
    for r in repos:
        if (r.get("homepage") or "").startswith("http") and "github.com" not in r["homepage"]:
            return r["homepage"]
    return None


def pool_of(net, say=print):
    """Everyone who meets the rule, with the counts at each part of it."""
    found, ids = search(net, say)
    found = {k: v for k, v in found.items() if k.lower() != CANDIDATE}
    profiles = users({k: ids[k] for k in found}, net)
    counts = {"found": len(found), "india": 0, "junior": 0, "own_repos": 0, "site": 0}
    pool = []
    for login in sorted(found, key=str.lower):
        u = profiles.get(login)
        if not u or not located_in_india(u.get("location")):
            continue
        counts["india"] += 1
        if not junior(u.get("bio")):
            continue
        counts["junior"] += 1
        if u["own_repos"] < 3:
            continue
        counts["own_repos"] += 1
        site = site_of(login, found[login])
        if not site:
            continue
        counts["site"] += 1
        pool.append({"login": login, "site": site})
    say("  meets the rule: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    return pool, counts


def draw(net=None, folder=FOLDER, say=print):
    """Draws the twenty once; a second call reads the same draw back (same seed, same cached searches)."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "draw.json"
    net = net or panel.Net(panel.PANEL / "cache", os.environ.get("GITHUB_TOKEN"))
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    seed = old.get("seed") or secrets.randbits(32)
    drawn_on = old.get("drawn_on") or date.today().isoformat()
    pool, counts = pool_of(net, say)
    order = sorted(pool, key=lambda p: p["login"].lower())
    random.Random(seed).shuffle(order)
    picked, passed_over = [], []
    for p in order:
        if len(picked) == SIZE:
            break
        r = net.get(p["site"])
        if r.get("status") == 200 and isinstance(r.get("body"), str) and "html" in r.get("type", ""):
            picked.append({"n": len(picked) + 1, **p})
        else:
            passed_over.append({**p, "status": r.get("status"), "error": r.get("error", "")})
    out = {"seed": seed, "drawn_on": drawn_on, "queries": list(QUERIES), "slices": len(SLICES), "per_page": PER_PAGE, "pages": PAGES,
           "counts": {**counts, "site_answers_passed_over": len(passed_over)}, "picked": picked, "passed_over": passed_over}
    path.write_text(json.dumps(out, indent=1), encoding="utf-8")
    say(f"  seed {seed}: {len(picked)} drawn, {len(passed_over)} passed over (site did not answer)")
    return out


def collect_all(drawn, net=None, folder=FOLDER, say=print):
    """Each drawn portfolio through the same collector as the candidate, into NN/evidence.json."""
    own = net is None
    net = net or panel.Net(panel.PANEL / "cache", os.environ.get("GITHUB_TOKEN"), browser=True)
    paths = []
    try:
        for p in drawn["picked"]:
            out = Path(folder) / f"{p['n']:02d}"
            kept = out / "evidence.json"
            # Kept only if it is the same person: a folder from an earlier draw is collected again, never reused.
            if kept.exists() and json.loads(kept.read_text(encoding="utf-8")).get("candidate") == p["login"]:
                paths.append(kept)
                continue
            say(f"Portfolio {p['n']:02d}")
            paths.append(panel.collect(p["site"], out=out, net=net, say=say, login=p["login"]))
    finally:
        if own:
            net.close()
    return paths
