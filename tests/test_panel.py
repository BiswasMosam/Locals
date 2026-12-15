"""The hiring panel's collector (town/panel.py, study/panel.md section 3 step 1) on a saved fixture: no network."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from town import panel

SITE = "https://cand.example/"
API = panel.API


def page(html, kind="text/html"):
    return {"status": 200, "type": kind, "link": "", "body": html}


def api(data, link=""):
    return {"status": 200, "type": "application/json", "link": link, "body": json.dumps(data)}


def repo(full, fork=False, parent=None):
    return {"full_name": full, "fork": fork, "description": f"About {full}", "homepage": "", "stargazers_count": 3,
            "forks_count": 1, "created_at": "2025-01-01", "pushed_at": "2026-11-01", "default_branch": "main",
            "archived": False, "size": 10, "owner": {"login": full.split("/")[0]},
            **({"parent": {"full_name": parent}} if parent else {})}


def commits(*dates):
    return [{"commit": {"author": {"date": d}}} for d in dates]


FIXTURE = {
    SITE: page('<html><title>Cand</title><body><h1>Cand builds things</h1>'
               '<a href="/resume.html">Résumé</a> <a href="/style.css">x</a> <a href="https://github.com/cand">GitHub</a>'
               '<a href="https://github.com/cand/app">App</a> <a href="https://github.com/cand/forked">A fork</a>'
               '<a href="https://github.com/team/shared">Team work</a> <a href="https://app.example/">Live app</a>'
               '<a href="https://www.linkedin.com/in/cand">LinkedIn</a><script>var hidden = "never read"</script></body></html>'),
    SITE + "resume.html": page("<html><title>Résumé</title><body>Cand, graduate, 2026</body></html>"),
    "https://app.example/": page("<html><title>The app</title></html>"),
    f"{API}/users/cand": api({"login": "cand", "public_repos": 9, "followers": 4}),
    f"{API}/repos/cand/app": api(repo("cand/app")),
    f"{API}/repos/cand/app/contributors?per_page=100": api([{"login": "cand", "contributions": 40}]),
    f"{API}/repos/cand/app/commits?author=cand&per_page=100": api(commits("2026-10-03T10:00:00Z", "2026-11-20T10:00:00Z"),
                                                                  link=f'<{API}/page2>; rel="next"'),
    f"{API}/page2": api(commits("2025-06-01T10:00:00Z")),
    f"{API}/repos/cand/app/languages": api({"Python": 9000, "HTML": 1000}),
    f"{API}/repos/cand/app/git/trees/main?recursive=1": api({"tree": [
        {"path": "app/main.py", "type": "blob"}, {"path": "tests/test_main.py", "type": "blob"},
        {"path": "requirements.txt", "type": "blob"}, {"path": "web/app.test.js", "type": "blob"}]}),
    "https://raw.githubusercontent.com/cand/app/main/requirements.txt": page("flask>=3\n# a comment\nnumpy==2.0\n", "text/plain"),
    f"{API}/repos/cand/app/actions/runs?per_page=20": api({"workflow_runs": [
        {"name": "Running Copilot cloud agent", "event": "dynamic", "conclusion": "success", "created_at": "2026-11-25T10:00:00Z",
         "html_url": "https://github.com/cand/app/actions/runs/2"},
        {"name": "tests", "event": "push", "conclusion": "success", "created_at": "2026-11-20T10:05:00Z", "html_url": "https://github.com/cand/app/actions/runs/1"}]}),
    f"{API}/repos/cand/app/readme": page("# App\nIt does a thing. 40 tests.", "text/plain"),
    f"{API}/repos/cand/forked": api(repo("cand/forked", fork=True, parent="big/project")),
    f"{API}/repos/cand/forked/contributors?per_page=100": api([{"login": "big", "contributions": 900}]),
    f"{API}/repos/cand/forked/commits?author=cand&per_page=100": api(commits("2026-01-01T00:00:00Z")),
    f"{API}/repos/cand/forked/languages": api({"C": 100000}),
    f"{API}/repos/big/project": api(repo("big/project")),
    f"{API}/repos/big/project/contributors?per_page=100": api([{"login": "big", "contributions": 900},
                                                              {"login": "cand", "contributions": 5}]),
    f"{API}/repos/big/project/commits?author=cand&per_page=100": api(commits("2026-02-10T00:00:00Z")),
    f"{API}/repos/team/shared": api(repo("team/shared")),
    f"{API}/repos/team/shared/contributors?per_page=100": api([{"login": "lead", "contributions": 30},
                                                              {"login": "cand", "contributions": 10}]),
    f"{API}/repos/team/shared/commits?author=cand&per_page=100": api(commits("2026-03-05T00:00:00Z")),
    f"{API}/repos/team/shared/languages": api({"Dart": 5000}),
}


class FakeNet(panel.Net):
    def __init__(self, data=FIXTURE):
        self.data, self.calls, self.asked, self.browser = data, 0, [], False

    def get(self, url, accept=None):
        self.asked.append(url)
        return self.data.get(url, {"status": 404, "type": "", "link": "", "body": "", "url": url})


def collect(data=FIXTURE):
    net = FakeNet(data)
    crawled = panel.crawl(SITE, net)
    login = panel.candidate(crawled)
    gh = panel.github(crawled["repos"], login, net)
    return panel.evidence(crawled, gh, panel.demos(panel.pick_demos(crawled, gh), net), login), net


class Crawl(unittest.TestCase):
    def test_the_site_its_repositories_and_the_rest(self):
        crawled = panel.crawl(SITE, FakeNet())
        self.assertEqual([p["url"] for p in crawled["pages"]], [SITE, SITE + "resume.html"])  # the stylesheet is not a page
        self.assertEqual(crawled["repos"], ["cand/app", "cand/forked", "team/shared"])
        self.assertEqual(panel.candidate(crawled), "cand")
        self.assertNotIn("never read", crawled["pages"][0]["text"])


class Evidence(unittest.TestCase):
    def test_ids_are_stable(self):
        one, _ = collect()
        two, _ = collect(dict(reversed(list(FIXTURE.items()))))
        self.assertEqual([f["id"] for f in one["facts"]], [f["id"] for f in two["facts"]])
        self.assertEqual(len({f["id"] for f in one["facts"]}), len(one["facts"]))

    def test_a_fork_is_never_counted_as_owned(self):
        ev, _ = collect()
        fork = [f for f in ev["facts"] if f["id"].startswith("repo:cand/forked")]
        self.assertEqual([f["id"] for f in fork], ["repo:cand/forked:fork"])
        self.assertEqual(fork[0]["criteria"], ["C4"])
        owned = next(f for f in ev["facts"] if f["id"] == "github:owned")
        # The fork's own commits never count; the original it was forked from is read, as someone else's repository.
        self.assertEqual((owned["owned"], owned["others"], owned["forks"]),
                         (["cand/app"], ["big/project", "team/shared"], ["cand/forked"]))
        sustained = next(f for f in ev["facts"] if f["id"] == "github:commits")
        self.assertNotIn("2026-01", sustained["months"])  # the commit in the fork
        self.assertEqual(sustained["months"], {"2025-06": 1, "2026-02": 1, "2026-03": 1, "2026-10": 1, "2026-11": 1})
        self.assertFalse([f for f in ev["facts"] if "C 100,000" in f["text"]])  # the fork's language is not theirs

    def test_an_empty_criterion_stays_empty(self):
        ev, _ = collect()
        self.assertEqual(ev["by_criterion"]["C6"], [])  # no merged pull requests: nothing, not a low mark

    def test_what_each_criterion_gets(self):
        ev, _ = collect()
        by = ev["by_criterion"]
        self.assertIn("repo:cand/app:tests", by["C2"])
        self.assertIn("repo:cand/app:ci", by["C2"])
        self.assertIn("demo:https://app.example/", by["C2"])
        self.assertIn("repo:cand/app:languages", by["C7"])
        self.assertNotIn("repo:team/shared:languages", by["C7"])  # a quarter of the commits: not their language
        deps = next(f for f in ev["facts"] if f["id"] == "repo:cand/app:dependencies")
        self.assertEqual(deps["names"], ["flask", "numpy"])
        tests = next(f for f in ev["facts"] if f["id"] == "repo:cand/app:tests")
        self.assertEqual(tests["count"], 2)
        shared = next(f for f in ev["facts"] if f["id"] == "repo:team/shared:ownership")
        self.assertEqual((shared["owned"], shared["share"], shared["mine"]), (False, 0.25, 10))
        self.assertIn("site:/resume.html", by["C3"])
        self.assertNotIn("site:/", by["C3"])
        ci = next(f for f in ev["facts"] if f["id"] == "repo:cand/app:ci")
        self.assertIn('"tests"', ci["text"])  # the last CI run, not the agent's session after it
        self.assertEqual(sorted(ev["shown"]), sorted(["github:profile", "repo:cand/app:shown", "repo:team/shared:shown",
                                                      "repo:big/project:shown"]))

    def test_only_the_work_is_fetched_as_a_demo(self):
        crawled = panel.crawl(SITE, FakeNet())
        gh = {"repos": {"cand/app": {"meta": {"fork": False, "homepage": "https://cand.example/app/"}},
                        "cand/cli": {"meta": {"fork": False, "homepage": "https://github.com/cand/cli"}},
                        "cand/site": {"meta": {"fork": False, "homepage": "https://www.cand.example"}},
                        "cand/forked": {"meta": {"fork": True, "homepage": "https://big.example/"}}}}
        # A repository's own homepage and the link worded "Live app"; never LinkedIn, a fork's homepage,
        # a homepage that is GitHub again, or the site's own front page.
        self.assertEqual(panel.pick_demos(crawled, gh), ["https://cand.example/app/", "https://app.example/"])

    def test_a_merged_pull_request_elsewhere_is_c6(self):
        data = dict(FIXTURE)
        q = panel.urllib.parse.quote("type:pr author:cand is:merged -user:cand")
        data[f"{API}/search/issues?q={q}&per_page=100"] = api({"items": [
            {"repository_url": f"{API}/repos/big/project", "title": "Fix a crash", "html_url": "https://github.com/big/project/pull/7",
             "pull_request": {"merged_at": "2026-05-01T00:00:00Z"}}]})
        ev, _ = collect(data)
        self.assertEqual(ev["by_criterion"]["C6"], ["pr:big/project/pull/7"])


class Cache(unittest.TestCase):
    def test_a_url_is_fetched_once(self):
        class Reply:
            status, url = 200, SITE
            headers = {"Content-Type": "text/html"}

            def read(self):
                return b"<html></html>"

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                pass

        with tempfile.TemporaryDirectory() as d, mock.patch.object(panel.urllib.request, "urlopen", return_value=Reply()) as get:
            net = panel.Net(Path(d))
            self.assertEqual(net.get(SITE)["body"], "<html></html>")
            self.assertEqual(net.get(SITE)["body"], "<html></html>")
            self.assertEqual(get.call_count, 1)
            self.assertEqual(net.calls, 1)


class StandingTests(unittest.TestCase):
    """P6: counts against the twenty, by code (town/standing.py)."""

    def test_counts_from_the_collected_fixture(self):
        from town import standing
        ev, _ = collect()
        got = standing.measures(ev)
        owned = next(f for f in ev["facts"] if f["id"] == "github:owned")
        self.assertEqual(got["own"], len(owned["owned"]))
        self.assertEqual(set(got), {k for k, _, _ in standing.MEASURES})
        self.assertTrue(all(isinstance(v, int) and v >= 0 for v in got.values()))

    def test_tests_and_ci_count_only_where_the_candidate_committed(self):
        from town import standing
        fact = lambda fid, **kw: {"id": fid, "criteria": [], "text": "", "source": "", **kw}
        ev = {"facts": [
            fact("repo:me/a:ownership", mine=3), fact("repo:me/a:tests", count=4), fact("repo:me/a:ci", conclusion="success"),
            fact("repo:them/b:ownership", mine=0), fact("repo:them/b:tests", count=50),
            fact("repo:them/b:ci", conclusion="success"),
            fact("github:owned", owned=["me/a"]), fact("github:commits", months={"2026-11": 2, "2026-12": 1}),
            fact("demo:https://a.example/", answers=True), fact("demo:https://b.example/", answers=False),
            fact("pr:x/y/pull/1")]}
        self.assertEqual(standing.measures(ev), {"own": 1, "commits": 3, "months": 2, "tests": 4, "ci": 1, "demos": 1,
                                                 "prs": 1})

    def test_more_fewer_and_the_same(self):
        from town import standing
        empty = {"facts": []}
        one = {"facts": [{"id": "pr:x/y/pull/1"}]}
        rows = {r["key"]: r for r in standing.against(one, [empty, empty, one])}
        self.assertEqual((rows["prs"]["fewer"], rows["prs"]["more"], rows["prs"]["same"]), (2, 0, 1))
        self.assertEqual(rows["prs"]["median"], 0)
        self.assertIn("no verdict", standing.table(list(rows.values())))


if __name__ == "__main__":
    unittest.main()
