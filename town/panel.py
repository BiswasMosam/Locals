"""The hiring panel's collector (study/panel.md section 3, step 1): everything a candidate's site shows, read by code.

No model. From the site: every page on the same host linked from the home page, the résumé, every repository it
links to, every other link fetched once (the live demos). From the GitHub API, per repository: owner or fork, the
candidate's commits and their dates, who else committed, languages, test files, the last CI run, stars and forks,
the README, dependency files. Pull requests the candidate got merged into other people's repositories. Saved as
runs/panel/<date>/<host>/evidence.json; every fact has an id built from what it is about, so the same site collected
twice gives the same ids.

The network is one object (Net) with a cache on disk, so a collection is repeatable and the tests run on a saved
fixture. A GitHub token in GITHUB_TOKEN raises the API's limit from 60 requests an hour to 5,000; a site with a
dozen repositories needs about a hundred."""
import io
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

from .people import ROOT

PANEL = ROOT / "runs" / "panel"
API = "https://api.github.com"
AGENT = "Locals-panel (github.com/BiswasMosam/Locals)"
MAX_PAGES = 40       # pages of the site itself
MAX_DEMOS = 30       # other links fetched once
README_CHARS = 6000  # enough for what a project is and how it is tested
PAGE_CHARS = 8000

TEST_FILE = re.compile(r"(^|/)(tests?|__tests__|spec|integration_test)/|(^|/)test_[^/]+\.py$|_test\.(go|dart|py)$"
                       r"|\.(test|spec)\.[cm]?[jt]sx?$|(^|/)Test[^/]*\.java$")
DEPENDENCIES = ("package.json", "requirements.txt", "pyproject.toml", "pubspec.yaml", "go.mod", "Cargo.toml")
NOT_DEMOS = ("github.com", "linkedin.com", "x.com", "twitter.com", "instagram.com", "facebook.com", "youtube.com",
             "mailto:", "tel:", "wa.me", "fonts.googleapis.com", "fonts.gstatic.com", "googletagmanager.com")
CI_EVENTS = ("push", "pull_request", "schedule", "workflow_dispatch", "merge_group")
SKIP_LOGINS = {"sponsors", "orgs", "topics", "features", "about", "settings", "login", "apps", "marketplace"}


class Net:
    """GET with a cache on disk: one file per URL, kept as fetched (status, headers that matter, body)."""

    def __init__(self, cache, token=None, browser=False):
        self.cache, self.token, self.calls, self.browser = Path(cache), token, 0, browser
        self._pw = self._chrome = None
        self.cache.mkdir(parents=True, exist_ok=True)

    def page(self, url):
        """A page of a site as a person sees it: with `browser`, an HTML page is drawn in Chrome first, so a site built
        by script shows its words and links (study/panel.md section 6); a PDF or an error is the plain fetch."""
        r = self.get(url)
        if not self.browser or r.get("status") != 200 or not isinstance(r.get("body"), str) or "html" not in r.get("type", ""):
            return r
        f = self._file(url + "#drawn")
        if f.exists():
            return json.loads(f.read_text(encoding="utf-8"))
        if self._chrome is None:
            from playwright.sync_api import sync_playwright
            self._pw = sync_playwright().start()
            self._chrome = self._pw.chromium.launch(channel="chrome", headless=True)
        tab = self._chrome.new_page()
        try:
            try:
                tab.goto(url, wait_until="networkidle", timeout=25000)
            except Exception:
                pass  # a page that keeps a connection open never goes idle; what has been drawn so far is read
            out = {**r, "body": tab.content(), "drawn": True}
        except Exception as e:
            out = {**r, "drawn": False, "error": f"{type(e).__name__}: {e}"[:200]}
        finally:
            tab.close()
        if out.get("drawn"):
            f.write_text(json.dumps(out), encoding="utf-8")
        return out

    def close(self):
        if self._chrome:
            self._chrome.close()
            self._pw.stop()
            self._chrome = self._pw = None

    def graphql(self, query, variables):
        """One GraphQL question, cached by its text; it needs a token. 100 profiles cost about one point of 5,000."""
        import hashlib
        body = json.dumps({"query": query, "variables": variables}, sort_keys=True)
        f = self.cache / ("gql-" + hashlib.sha1(body.encode()).hexdigest() + ".json")
        if f.exists():
            return json.loads(f.read_text(encoding="utf-8"))
        if not self.token:
            raise SystemExit("The draw reads profiles through GitHub's GraphQL API, which needs GITHUB_TOKEN.")
        self.calls += 1
        req = urllib.request.Request(f"{API}/graphql", data=body.encode(), method="POST",
                                     headers={"User-Agent": AGENT, "Authorization": f"Bearer {self.token}",
                                              "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                out = json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            return {"errors": [{"message": f"HTTP {e.code}"}]}
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            return {"errors": [{"message": f"{type(e).__name__}: {e}"[:200]}]}
        if out.get("data") and not out.get("errors"):
            f.write_text(json.dumps(out), encoding="utf-8")
        return out

    def _file(self, url):
        import hashlib
        return self.cache / (hashlib.sha1(url.encode()).hexdigest() + ".json")

    def get(self, url, accept=None):
        f = self._file(url + (accept or ""))
        if f.exists():
            return json.loads(f.read_text(encoding="utf-8"))
        headers = {"User-Agent": AGENT}
        if accept:
            headers["Accept"] = accept
        if url.startswith(API) and self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        self.calls += 1
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
                raw, status, kind, link = r.read(), r.status, r.headers.get("Content-Type", ""), r.headers.get("Link", "")
                final = r.url
        except urllib.error.HTTPError as e:
            raw, status, kind, link, final = e.read(), e.code, e.headers.get("Content-Type", ""), "", url
            if status == 403 and url.startswith(API) and e.headers.get("X-RateLimit-Remaining") == "0":
                raise SystemExit("The GitHub API's hourly limit is used up. Set GITHUB_TOKEN, or wait an hour; "
                                 "everything fetched so far is kept and will not be fetched again.")
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            return {"status": 0, "error": f"{type(e).__name__}: {e}"[:200], "url": url}
        if "pdf" in kind or url.lower().endswith(".pdf"):
            body = {"pdf_text": pdf_text(raw), "bytes": len(raw)}
        else:
            body = raw.decode("utf-8", errors="replace")
        out = {"status": status, "type": kind, "link": link, "url": final, "body": body}
        if status < 500 and status != 403:  # a server's bad moment or a rate limit is not the page
            f.write_text(json.dumps(out), encoding="utf-8")
        return out

    def json(self, url):
        r = self.get(url, "application/vnd.github+json")
        try:
            return r["status"], json.loads(r["body"]) if isinstance(r.get("body"), str) else None, r.get("link", "")
        except ValueError:
            return r["status"], None, ""

    def pages(self, url, limit=10):
        """Every item of a paged GitHub list, following the Link header."""
        out = []
        for _ in range(limit):
            status, data, link = self.json(url)
            if status != 200 or not isinstance(data, list):
                break
            out += data
            nxt = re.search(r'<([^>]+)>;\s*rel="next"', link or "")
            if not nxt:
                break
            url = nxt.group(1)
        return out


def pdf_text(raw):
    try:
        from pypdf import PdfReader
        return "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(raw)).pages)[:PAGE_CHARS]
    except Exception:
        return ""


class Page(HTMLParser):
    """Words and links of an HTML page; script, style and template text are not words a reader sees."""

    def __init__(self):
        super().__init__()
        self.links, self.words, self.title, self._skip, self._a, self._in_title = [], [], "", 0, None, False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style", "template", "noscript", "svg"):
            self._skip += 1
        if tag == "title":
            self._in_title = True
        if tag == "a" and a.get("href"):
            self._a = {"href": a["href"], "text": ""}
            self.links.append(self._a)

    def handle_endtag(self, tag):
        if tag in ("script", "style", "template", "noscript", "svg"):
            self._skip = max(0, self._skip - 1)
        if tag == "title":
            self._in_title = False
        if tag == "a":
            self._a = None

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._skip:
            return
        text = " ".join(data.split())
        if text:
            self.words.append(text)
            if self._a is not None:
                self._a["text"] = (self._a["text"] + " " + text).strip()


def read_page(html):
    p = Page()
    p.feed(html)
    return p


def same_host(a, b):
    strip = lambda h: h.lower().removeprefix("www.")
    return strip(urllib.parse.urlparse(a).netloc) == strip(urllib.parse.urlparse(b).netloc)


def repo_of(url):
    """owner/name for a link into a GitHub repository, else None."""
    u = urllib.parse.urlparse(url)
    if u.netloc.lower() not in ("github.com", "www.github.com"):
        return None
    parts = [p for p in u.path.split("/") if p]
    if len(parts) < 2 or parts[0].lower() in SKIP_LOGINS:
        return None
    return f"{parts[0]}/{parts[1].removesuffix('.git')}"


def profile_of(url):
    u = urllib.parse.urlparse(url)
    parts = [p for p in u.path.split("/") if p]
    if u.netloc.lower() in ("github.com", "www.github.com") and len(parts) == 1 and parts[0].lower() not in SKIP_LOGINS:
        return parts[0]
    return None


def crawl(site, net):
    """The site's own pages (home first), the résumé, and every link out, sorted into repositories and the rest."""
    home = site if site.endswith("/") else site + "/"
    queue, seen, pages, outside = [home], set(), [], {}
    while queue and len(pages) < MAX_PAGES:
        url = queue.pop(0).split("#")[0]
        if url in seen:
            continue
        seen.add(url)
        r = net.page(url)
        if r.get("status") != 200:
            continue
        if isinstance(r["body"], dict):  # a PDF on the site: the résumé, usually
            pages.append({"url": url, "title": "", "text": r["body"]["pdf_text"], "pdf": True, "links": []})
            continue
        if "html" not in r.get("type", "html"):
            continue
        p = read_page(r["body"])
        links = []
        for a in p.links:
            href = urllib.parse.urljoin(url, a["href"]).split("#")[0]
            links.append({"href": href, "text": a["text"][:120]})
            if href.startswith(("mailto:", "tel:")):
                continue
            if same_host(href, home):
                last = href.split("?")[0].rsplit("/", 1)[-1].lower()
                if url == home and (last.endswith((".html", ".htm", ".pdf")) or "." not in last):  # a page, not a picture
                    queue.append(href)
            else:
                outside.setdefault(href, a["text"][:120])
        pages.append({"url": url, "title": " ".join(p.title.split()), "text": " ".join(p.words)[:PAGE_CHARS],
                      "pdf": False, "links": links})
    repos = sorted({repo_of(u) for u in outside if repo_of(u)}, key=str.lower)
    profiles = Counter(profile_of(u) for u in outside if profile_of(u))
    return {"site": home, "pages": pages, "repos": repos, "profiles": dict(profiles), "link_text": outside}


DEMO_WORDS = re.compile(r"\b(demo|live|try it|try the|open the app|launch|use it|play)\b", re.I)


def pick_demos(crawled, gh):
    """A live demo is a repository's own homepage, or a link the site words as one ("Live demo", "Try it"); every
    other link out (a college, a download page, a certificate) is not the candidate's work and is not fetched."""
    homes = [r["meta"]["homepage"] for r in gh["repos"].values() if "meta" in r and not r["meta"]["fork"]
             and (r["meta"]["homepage"] or "").startswith("http")]
    worded = [u for u, text in crawled["link_text"].items() if DEMO_WORDS.search(text) and u.startswith("http")]
    home = urllib.parse.urlparse(crawled["site"])
    is_home = lambda u: same_host(u, crawled["site"]) and urllib.parse.urlparse(u).path.strip("/") == home.path.strip("/")
    # A homepage that points back at GitHub or at the site's own front page is not a demo of anything.
    keep = [u for u in homes + worded if not any(n in u for n in NOT_DEMOS) and not is_home(u)]
    return list(dict.fromkeys(u.rstrip("/") + "/" if not urllib.parse.urlparse(u).path.rsplit("/", 1)[-1].count(".")
                              else u for u in keep))[:MAX_DEMOS]


def candidate(crawled):
    """The candidate's GitHub login: the profile the site links to most, else the owner of most linked repositories."""
    if crawled["profiles"]:
        return max(sorted(crawled["profiles"]), key=lambda k: crawled["profiles"][k])
    owners = Counter(r.split("/")[0] for r in crawled["repos"])
    return owners.most_common(1)[0][0] if owners else None


def github(repos, login, net):
    """What the API says about each repository and the candidate, as fetched (the raw half of the evidence)."""
    out = {"user": None, "repos": {}, "merged_prs": []}
    if not login:
        return out
    repos = list(repos)
    status, user, _ = net.json(f"{API}/users/{login}")
    out["user"] = user if status == 200 else None
    for full in repos:  # grows while it runs: a fork adds its parent
        status, meta, _ = net.json(f"{API}/repos/{full}")
        if status != 200 or not isinstance(meta, dict):
            out["repos"][full] = {"missing": status}
            continue
        full = meta["full_name"]  # the API's spelling, so a renamed or differently cased link is the same repository
        if full in out["repos"]:
            continue
        parent = (meta.get("parent") or {}).get("full_name")
        if meta.get("fork") and parent and parent not in repos:
            repos.append(parent)  # a team project linked as a fork: the candidate's commits are in the original
        branch = meta.get("default_branch") or "main"
        r = {"meta": {k: meta.get(k) for k in ("full_name", "fork", "description", "homepage", "stargazers_count",
                                                "forks_count", "created_at", "pushed_at", "default_branch", "archived",
                                                "size")},
             "owner": meta["owner"]["login"], "parent": (meta.get("parent") or {}).get("full_name")}
        r["contributors"] = [{"login": c.get("login"), "commits": c.get("contributions", 0)}
                             for c in net.pages(f"{API}/repos/{full}/contributors?per_page=100", 3)]
        r["own_commits"] = [c["commit"]["author"]["date"] for c in
                            net.pages(f"{API}/repos/{full}/commits?author={login}&per_page=100", 10)
                            if c.get("commit", {}).get("author", {}).get("date")]
        status, langs, _ = net.json(f"{API}/repos/{full}/languages")
        r["languages"] = langs if status == 200 and isinstance(langs, dict) else {}
        status, tree, _ = net.json(f"{API}/repos/{full}/git/trees/{branch}?recursive=1")
        paths = [t["path"] for t in (tree or {}).get("tree", []) if t.get("type") == "blob"] if status == 200 else []
        r["files"] = len(paths)
        r["truncated"] = bool((tree or {}).get("truncated"))
        r["test_files"] = sorted(p for p in paths if TEST_FILE.search(p))
        r["top"] = sorted({p.split("/")[0] for p in paths})[:40]
        r["dependencies"] = {}
        for p in paths:
            if p.split("/")[-1] in DEPENDENCIES and p.count("/") <= 1:
                got = net.get(f"https://raw.githubusercontent.com/{full}/{branch}/{urllib.parse.quote(p)}")
                if got.get("status") == 200 and isinstance(got.get("body"), str):
                    r["dependencies"][p] = got["body"][:4000]
        status, runs, _ = net.json(f"{API}/repos/{full}/actions/runs?per_page=20")
        # The last run that a push, a pull request, a schedule or a person started: an agent's session is not CI.
        listed = (runs or {}).get("workflow_runs") or [] if status == 200 else []
        run = next((w for w in listed if w.get("event") in CI_EVENTS), None)
        r["last_ci"] = {k: run.get(k) for k in ("name", "conclusion", "created_at", "html_url")} if run else None
        got = net.get(f"{API}/repos/{full}/readme", "application/vnd.github.raw")
        r["readme"] = got["body"][:README_CHARS] if got.get("status") == 200 and isinstance(got.get("body"), str) else ""
        out["repos"][full] = r
    status, found, _ = net.json(f"{API}/search/issues?q=" + urllib.parse.quote(f"type:pr author:{login} is:merged -user:{login}")
                                + "&per_page=100")
    for item in (found or {}).get("items", []) if status == 200 else []:
        repo = item["repository_url"].split("/repos/", 1)[-1]
        out["merged_prs"].append({"repo": repo, "title": item.get("title", ""), "url": item.get("html_url"),
                                  "merged": (item.get("pull_request") or {}).get("merged_at") or item.get("closed_at")})
    return out


def demos(urls, net):
    out = []
    for u in urls:
        r = net.get(u)
        title = read_page(r["body"]).title.strip() if isinstance(r.get("body"), str) and "html" in r.get("type", "") else ""
        out.append({"url": u, "status": r.get("status", 0), "title": " ".join(title.split())[:120],
                    "error": r.get("error", "")})
    return out


# ---- the facts ----------------------------------------------------------------------------------------------------

def deps_named(files):
    """Package names from dependency files, by plain reading: a list, not a judgement."""
    names = set()
    for path, text in files.items():
        name = path.split("/")[-1]
        if name == "package.json":
            try:
                data = json.loads(text)
                names |= set(data.get("dependencies", {})) | set(data.get("devDependencies", {}))
            except ValueError:
                pass
        elif name == "requirements.txt":
            names |= {re.split(r"[<>=!~\[; ]", l.strip())[0] for l in text.splitlines() if l.strip() and not l.startswith(("#", "-"))}
        elif name == "pubspec.yaml":
            block = re.search(r"^dependencies:\n((?:[ \t]+.*\n?)+)", text, re.M)
            names |= set(re.findall(r"^\s{2}([a-z_][a-z0-9_]*):", block.group(1), re.M)) if block else set()
        elif name == "go.mod":
            names |= set(re.findall(r"^\s*([a-z0-9.\-]+/[^\s]+)\s+v", text, re.M))
        elif name in ("pyproject.toml", "Cargo.toml"):
            names |= set(re.findall(r'^\s*"?([A-Za-z0-9_\-]+)\s*[<>=~"]', text, re.M)) - {"name", "version", "description"}
    return sorted(n for n in names if n)


def facts(crawled, gh, demo_results, login):
    """Every fact with an id, the criteria it bears on, and where it came from (study/panel.md section 2)."""
    out = []

    def add(fid, criteria, text, source, **extra):
        out.append({"id": fid, "criteria": criteria, "text": text, "source": source, **extra})

    for p in crawled["pages"]:
        path = urllib.parse.urlparse(p["url"]).path or "/"
        name = path.lower().rstrip("/").rsplit("/", 1)[-1]
        resume = bool(re.search(r"(resume|résumé|\bcv\b|curriculum)", name + " " + p["title"].lower()))
        add(f"site:{path}", ["C1", "C5"] + (["C3"] if resume else []), p["text"], p["url"], title=p["title"],
            resume=resume)

    owned, forks, others = [], [], []
    for full, r in sorted(gh["repos"].items(), key=lambda kv: kv[0].lower()):
        if "missing" in r:
            add(f"repo:{full}:missing", ["C4"], f"{full}: the API answered {r['missing']}, so nothing about it could be read",
                f"https://github.com/{full}")
            continue
        src = f"https://github.com/{full}"
        mine = sum(c["commits"] for c in r["contributors"] if (c["login"] or "").lower() == (login or "").lower())
        total = sum(c["commits"] for c in r["contributors"])
        if r["meta"]["fork"]:
            forks.append(full)
            add(f"repo:{full}:fork", ["C4"], f"{full} is a fork of {r['parent'] or 'another repository'}; "
                f"{len(r['own_commits'])} commits by {login} in it", src, owned=False, fork=True)
            continue  # a fork means nothing for the other criteria (study/panel.md, [1])
        is_own = r["owner"].lower() == (login or "").lower()
        (owned if is_own else others).append(full)
        who = [f"{c['login']} ({c['commits']})" for c in r["contributors"] if (c["login"] or "").lower() != (login or "").lower()]
        add(f"repo:{full}:ownership", ["C4"],
            f"{full}: {'owned by ' + login if is_own else 'owned by ' + r['owner']}; {mine} of {total} commits by {login}"
            + (f"; others: {', '.join(who)}" if who else "; nobody else committed"), src, owned=is_own, fork=False,
            share=round(mine / total, 3) if total else None, mine=mine)
        about = r["meta"]["description"] or ""
        if about or r["readme"]:
            add(f"repo:{full}:readme", ["C1", "C2", "C5"], (about + "\n\n" + r["readme"]).strip(), src + "#readme")
        add(f"repo:{full}:size", ["C1"], f"{full}: {r['files']} files" + (" (more; the list was cut)" if r["truncated"] else "")
            + f"; top level: {', '.join(r['top'])}", src)
        if r["test_files"]:
            add(f"repo:{full}:tests", ["C2"], f"{full}: {len(r['test_files'])} test files, such as "
                + ", ".join(r["test_files"][:6]), src, count=len(r["test_files"]))
        if r["last_ci"]:
            ci = r["last_ci"]
            add(f"repo:{full}:ci", ["C2"], f"{full}: last CI run \"{ci['name']}\" on {(ci['created_at'] or '')[:10]}: "
                f"{ci['conclusion'] or 'still running'}", ci["html_url"] or src, conclusion=ci["conclusion"])
        if r["languages"] and total and mine / total >= 0.8:
            # GitHub counts a repository's bytes, not a person's lines: taken as theirs only where they made most commits.
            top = sorted(r["languages"].items(), key=lambda kv: -kv[1])
            add(f"repo:{full}:languages", ["C7"], f"{full}: " + ", ".join(f"{k} {v:,} bytes" for k, v in top[:6]), src,
                bytes=dict(top))
        named = deps_named(r["dependencies"])
        if named:
            add(f"repo:{full}:dependencies", ["C7"], f"{full} uses: " + ", ".join(named[:40]), src, names=named)
        add(f"repo:{full}:shown", [], f"{full}: {r['meta']['stargazers_count']} stars, {r['meta']['forks_count']} forks "
            "(shown, never scored)", src)

    dates = sorted(d for full in owned + others if "own_commits" in gh["repos"][full] for d in gh["repos"][full]["own_commits"])
    if dates:
        months = Counter(d[:7] for d in dates)
        add("github:commits", ["C3"], f"{len(dates)} commits by {login} in the linked repositories that are not forks, "
            f"from {dates[0][:10]} to {dates[-1][:10]}, in {len(months)} different months: "
            + ", ".join(f"{m} {n}" for m, n in sorted(months.items())), f"https://github.com/{login}",
            first=dates[0], last=dates[-1], months=dict(sorted(months.items())))
    if owned or forks or others:
        add("github:owned", ["C4"], f"Linked from the site: {len(owned)} repositories of their own, {len(others)} owned by "
            f"others they committed to or were linked, {len(forks)} forks", f"https://github.com/{login}",
            owned=owned, others=others, forks=forks)
    for pr in gh["merged_prs"]:
        add(f"pr:{pr['url'].split('github.com/', 1)[-1]}", ["C6"], f"Merged into {pr['repo']}: \"{pr['title']}\""
            + (f" ({pr['merged'][:10]})" if pr.get("merged") else ""), pr["url"])
    if gh["user"]:
        u = gh["user"]
        add("github:profile", [], f"{login}: {u.get('public_repos')} public repositories, {u.get('followers')} followers "
            "(shown, never scored)", f"https://github.com/{login}")
    for d in demo_results:
        ok = 200 <= d["status"] < 400
        add(f"demo:{d['url']}", ["C2"], f"{d['url']} " + (f"answers ({d['status']}): {d['title']}" if ok
            else f"does not answer ({d['status'] or d['error']})"), d["url"], answers=ok,
            linked_as=crawled["link_text"].get(d["url"], ""))
    return out


def evidence(crawled, gh, demo_results, login):
    ev = facts(crawled, gh, demo_results, login)
    by = {f"C{i}": [f["id"] for f in ev if f"C{i}" in f["criteria"]] for i in range(1, 8)}
    return {"site": crawled["site"], "candidate": login, "collected": date.today().isoformat(), "facts": ev,
            "by_criterion": by, "shown": [f["id"] for f in ev if not f["criteria"]]}


def collect(site, out=None, net=None, say=print, login=None):
    """Collects one site into runs/panel/<date>/<host>/evidence.json and returns that path. `login` is given when the
    GitHub account is already known (the reference set is drawn from GitHub), else it is read off the site."""
    host = urllib.parse.urlparse(site).netloc.lower().removeprefix("www.") or "site"
    out = Path(out) if out else PANEL / f"{date.today():%Y-%m-%d}" / host
    own = net is None
    net = net or Net(PANEL / "cache", os.environ.get("GITHUB_TOKEN"), browser=True)
    out.mkdir(parents=True, exist_ok=True)
    say(f"Reading {site}")
    try:
        crawled = crawl(site, net)
    finally:
        if own:
            net.close()  # the browser is only for the site's own pages
    login = login or candidate(crawled)
    say(f"  {len(crawled['pages'])} pages, {len(crawled['repos'])} repositories, {len(crawled['link_text'])} other links; "
        f"GitHub: {login or 'none found'}")
    gh = github(crawled["repos"], login, net)
    ev = evidence(crawled, gh, demos(pick_demos(crawled, gh), net), login)
    path = out / "evidence.json"
    path.write_text(json.dumps(ev, indent=1, ensure_ascii=False), encoding="utf-8")
    counts = ", ".join(f"{c} {len(ids)}" for c, ids in ev["by_criterion"].items())
    say(f"  {len(ev['facts'])} facts ({counts}); {net.calls} requests made, the rest from the cache")
    return path
