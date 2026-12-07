"""The panel's reference set (town/reference.py, study/panel.md section 4): the rule read by code, on a fake network."""
import json
import tempfile
import unittest
import urllib.parse
from unittest import mock

from town import panel, reference
from tests.test_panel import FakeNet, api, page

API = panel.API


def searched(items):
    """Every fixed search answers with the same items (the draw must not count anyone twice)."""
    out = {}
    for q in reference.QUERIES:
        for start, end in reference.SLICES:
            query = urllib.parse.quote(f"{q} created:{start}..{end}")
            out[f"{API}/search/repositories?q={query}&sort=updated&order=desc&per_page={reference.PER_PAGE}&page=1"] = \
                api({"items": items})
    return out


class GraphNet(FakeNet):
    """FakeNet with GitHub's GraphQL: profiles by node id."""

    def __init__(self, data, profiles):
        super().__init__(data)
        self.profiles, self.questions = profiles, 0

    def graphql(self, query, variables):
        self.questions += 1
        return {"data": {"nodes": [self.profiles.get(i) for i in variables["ids"]]}}


def person(login, location, bio, own=3, site=True):
    repo = {"full_name": f"{login}/{login}.github.io", "name": f"{login}.github.io", "homepage": "", "pushed_at": "2026-11-01",
            "owner": {"login": login, "type": "User", "node_id": f"U_{login}"}}
    profile = {"login": login, "location": location, "bio": bio, "websiteUrl": None,
               "repositories": {"totalCount": own}}
    data = {f"https://{login.lower()}.github.io/": page("<html><title>Me</title></html>")} if site else {}
    return repo, data, profile


class Rule(unittest.TestCase):
    def test_located_in_india(self):
        for yes in ("India", "Pune, Maharashtra", "Bengaluru", "New Delhi, IN", "kolkata"):
            self.assertTrue(reference.located_in_india(yes), yes)
        for no in ("", None, "Berlin", "Indiana, USA", "Lahore, Pakistan"):
            self.assertFalse(reference.located_in_india(no), no)

    def test_a_junior_by_their_own_words(self):
        for yes in ("CSE student at XYZ", "B.Tech '26 | web dev", "Final year undergrad", "Fresher looking for SDE roles",
                    "B.E in Computer Engineering", "Open to work"):
            self.assertTrue(reference.junior(yes), yes)
        for no in ("", None, "Senior engineer, graduate of IIT", "Full stack dev with 5+ years", "Founder of a startup",
                   "I like to be curious", "Web developer"):
            self.assertFalse(reference.junior(no), no)

    def test_a_portfolio_repository(self):
        self.assertTrue(reference.portfolio_repo({"name": "Asha.github.io"}, "asha"))
        self.assertTrue(reference.portfolio_repo({"name": "site", "description": "My Portfolio"}, "asha"))
        self.assertFalse(reference.portfolio_repo({"name": "other.github.io"}, "asha"))  # someone else's site name


class Draw(unittest.TestCase):
    def setUp(self):
        repos, data, profiles = [], {}, {}
        people = [(f"dev{i:02d}", "Mumbai, India", "CS student", 3, True) for i in range(30)]
        people += [("abroad", "Berlin", "student", 5, True), ("senior", "Pune", "Senior dev", 5, True),
                   ("few", "Delhi", "student", 2, True), ("down", "Chennai", "student", 4, False),
                   ("BiswasMosam", "Mumbai, India", "graduate", 9, True)]
        for login, loc, bio, own, site in people:
            r, d, p = person(login, loc, bio, own, site)
            repos.append(r)
            data.update(d)
            profiles[f"U_{login}"] = p
        data.update(searched(repos))
        self.net = GraphNet(data, profiles)
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def test_twenty_drawn_by_the_rule(self):
        out = reference.draw(self.net, self.dir.name, say=lambda *_: None)
        self.assertEqual(len(out["picked"]), reference.SIZE)
        picked = {p["login"] for p in out["picked"]}
        self.assertFalse(picked & {"abroad", "senior", "few", "BiswasMosam"})
        self.assertEqual(out["counts"]["found"], 34)  # the candidate is never in the set; nobody counted twice
        self.assertEqual(out["counts"]["site"], 31)   # 30 + "down", whose site does not answer
        self.assertEqual([p["n"] for p in out["picked"]], list(range(1, 21)))
        self.assertEqual(self.net.questions, 1)  # 34 profiles in one GraphQL question, not one request each

    def test_a_folder_from_another_draw_is_never_reused(self):
        out = reference.draw(self.net, self.dir.name, say=lambda *_: None)
        stale = reference.Path(self.dir.name) / "01"
        stale.mkdir()
        (stale / "evidence.json").write_text(json.dumps({"candidate": "someone-else"}), encoding="utf-8")
        got = []
        with mock.patch.object(reference.panel, "collect", lambda site, out, net, say, login: got.append(login) or out):
            reference.collect_all(out, self.net, self.dir.name, say=lambda *_: None)
        self.assertEqual(got[0], out["picked"][0]["login"])
        self.assertEqual(len(got), 20)

    def test_the_same_draw_twice(self):
        first = reference.draw(self.net, self.dir.name, say=lambda *_: None)
        again = reference.draw(self.net, self.dir.name, say=lambda *_: None)
        self.assertEqual(first["seed"], again["seed"])
        self.assertEqual(first["picked"], again["picked"])

    def test_a_site_that_does_not_answer_is_passed_over(self):
        with mock.patch.object(reference.secrets, "randbits", return_value=1):
            out = reference.draw(self.net, self.dir.name, say=lambda *_: None)
        order = sorted(["down"] + [f"dev{i:02d}" for i in range(30)])
        reference.random.Random(1).shuffle(order)
        if "down" in order[:21]:
            self.assertEqual([p["login"] for p in out["passed_over"]], ["down"])
        self.assertEqual([p["login"] for p in out["picked"]], [x for x in order if x != "down"][:20])
        saved = json.loads((reference.Path(self.dir.name) / "draw.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["seed"], 1)


if __name__ == "__main__":
    unittest.main()
