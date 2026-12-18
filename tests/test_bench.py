r"""The bench: published experiments rebuilt as page pairs (study/replications.md, bench/, tasks/bench/).

The first tests need nothing but the files. The scripted runs drive the real browser driver (town/web.py) through every
page pair, as a local would. They take about two minutes, so they run only when asked:
    set LOCALS_BROWSER=1 && .venv\Scripts\python.exe -m unittest tests.test_bench -v
and are skipped where Chrome cannot start."""
import os
import re
import unittest

from town import people, tasks
from town.people import ROOT

STUDY = (ROOT / "study" / "replications.md").read_text(encoding="utf-8")
EXPERIMENTS = re.findall(r"^### 3\.\d+ `([a-z-]+)`", STUDY, re.M)
SECOND = re.findall(r"^### 3\.\d+ `([a-z-]+)`", (ROOT / "study" / "replications-2.md").read_text(encoding="utf-8"), re.M)
CARDS = sorted(p.stem for p in (ROOT / "tasks" / "bench").glob("*.toml") if p.stem not in SECOND)  # SECOND: test_bench_second.py


def split():
    """The build and held-out halves, as drawn and written in study/replications.md section 4."""
    section = STUDY.split("## 4. The split", 1)[1].split("\n## ", 1)[0]
    halves = {}
    for build, held in re.findall(r"^\| `([a-z-]+)` \| `([a-z-]+)` \|$", section, re.M):
        halves[build], halves[held] = "build", "held out"
    return halves


class Cards(unittest.TestCase):
    def test_every_experiment_has_a_card_and_every_card_an_experiment(self):
        self.assertEqual(len(EXPERIMENTS), 8)
        self.assertEqual(sorted(EXPERIMENTS), CARDS)

    def test_each_card_sits_in_the_half_it_was_drawn_into(self):
        import tomllib
        halves = split()
        self.assertEqual(sorted(halves.values()).count("build"), 4)
        for exp in CARDS:
            card = tomllib.loads((ROOT / "tasks" / "bench" / f"{exp}.toml").read_text(encoding="utf-8"))
            self.assertEqual(card["experiment"], exp)
            self.assertEqual(card["half"], halves[exp], exp)

    def test_both_versions_load_with_the_same_goal_and_check(self):
        sources = "".join(p.read_text(encoding="utf-8") for p in (ROOT / "bench").rglob("*.js"))
        for exp in CARDS:
            a, b = tasks.load(f"bench/{exp}:a"), tasks.load(f"bench/{exp}:b")
            self.assertEqual(a.story, b.story, exp)
            self.assertEqual(a.done, b.done, exp)
            self.assertIn(a.device, ("phone", "laptop"))
            self.assertEqual(a.serve, ROOT / "bench")
            for t, v in ((a, "a"), (b, "b")):
                self.assertEqual(t.url, f"{exp}/{v}.html")
                self.assertTrue((ROOT / "bench" / t.url).exists(), t.url)
            # The words the check waits for are written by the pages, so a finished run can show them.
            self.assertIn(a.done["page_text"], sources, exp)

    def test_bench_cards_stay_out_of_the_catalogue(self):
        self.assertFalse([c for c in tasks.catalogue() if c["ref"].startswith("bench/")])


def chrome():
    if os.environ.get("LOCALS_BROWSER") != "1":
        return False
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            pw.chromium.launch(channel="chrome", headless=True).close()
        return True
    except Exception:
        return False


def find(screen, name):
    name = name.lower()
    for i in screen["items"]:
        words = [i["text"].lower(), i["hint"].lower()]
        if name in words or any(w.startswith(name + " ") for w in words if w):
            return i["id"]
    return None


class Perfect:
    """A local who knows exactly what to do: proof the pages, the driver and the check work together."""

    def __init__(self, web):
        self.web = web

    def do(self, action, name, text=""):
        for _ in range(4):
            target = find(self.web.see(), name)
            if target:
                return self.web.act(action, target, text)
            self.web.act("scroll")
        raise AssertionError(f"{name!r} is not on the screen")

    def tap(self, name):
        return self.do("tap", name)

    def type(self, name, text):
        return self.do("type", name, text)

    def set(self, name, text):
        return self.do("set", name, text)


MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]
FIRST_DATES = ["17.05.1957", "03.11.1984"]  # bench/dates/dates.js copies two of its five dates by default


def dropdowns(p, date):
    d, m, y = date.split(".")
    p.set("Day", d), p.set("Month", m), p.set("Year", y)


def calendar(p, date):
    d, m, y = date.split(".")
    p.tap("Calendar"), p.set("Month", MONTHS[int(m) - 1]), p.set("Year", y), p.tap(str(int(d)))


SCRIPTS = {
    ("nav-laptop", "a"): lambda p: p.tap("Food"),
    ("nav-laptop", "b"): lambda p: (p.tap("Menu"), p.tap("Food")),
    ("nav-phone", "a"): lambda p: p.tap("Food"),
    ("nav-phone", "b"): lambda p: (p.tap("Menu"), p.tap("Food")),
    ("tap-size", "a"): lambda p: [p.tap("x") for _ in range(6)],
    ("tap-size", "b"): lambda p: [p.tap("x") for _ in range(6)],
    ("date-format", "a"): lambda p: [(dropdowns(p, d), p.tap("Next")) for d in FIRST_DATES],
    ("date-format", "b"): lambda p: [(p.type("dd.mm.yyyy", d), p.tap("Next")) for d in FIRST_DATES],
    ("date-calendar", "a"): lambda p: [(dropdowns(p, d), p.tap("Next")) for d in FIRST_DATES],
    ("date-calendar", "b"): lambda p: [(calendar(p, d), p.tap("Next")) for d in FIRST_DATES],
    ("hint-inside", "a"): lambda p: [(p.type("dd.mm.yyyy", d), p.tap("Next")) for d in FIRST_DATES],
    ("hint-inside", "b"): lambda p: [(p.type("dd.mm.yyyy", d), p.tap("Next")) for d in FIRST_DATES],
    ("rules-first", "a"): lambda p: (p.type("Full name", "Asha Patil"), p.type("Email", "asha@example.com"),
                                     p.type("Username", "asha1990"), p.type("Password", "garden2024"),
                                     p.tap("Create account")),
    ("error-place", "a"): lambda p: (p.type("First name", "Asha"), p.type("Email", "asha@example.com"),
                                     p.type("Date of birth", "04.03.1990"), p.type("Password", "garden2024"),
                                     p.tap("I accept the terms of use"), p.tap("Create account")),
}
SCRIPTS[("rules-first", "b")] = SCRIPTS[("rules-first", "a")]
SCRIPTS[("error-place", "b")] = SCRIPTS[("error-place", "a")]


@unittest.skipUnless(chrome(), "browser runs are asked for with LOCALS_BROWSER=1, and need Chrome")
class PerfectRuns(unittest.TestCase):
    def run_card(self, exp, version, script, check=True):
        import tempfile
        from town.web import Web
        task = tasks.load(f"bench/{exp}:{version}")
        with tempfile.TemporaryDirectory() as out, Web(task, task.device, [], out) as web:
            script(Perfect(web))
            done, _ = tasks.check(task, web, [])
            record = web.observe().get("bench", [])
        if check:
            self.assertTrue(done, f"{exp} {version}: the check did not fire")
        pages = [r for r in record if r["kind"] == "page"]
        self.assertEqual((pages[0]["exp"], pages[0]["version"]), (exp, version))
        return record

    def test_a_perfect_run_finishes_every_version(self):
        for (exp, version), script in SCRIPTS.items():
            with self.subTest(exp=exp, version=version):
                record = self.run_card(exp, version, script)
                if not exp.startswith("nav"):  # the news site has no end of its own: the check is the answer on screen
                    self.assertTrue(any(r["kind"] == "finished" for r in record))
                if exp.startswith("nav"):
                    self.assertTrue(any(r["kind"] == "nav" and r["to"] == "food" for r in record))
                if exp == "tap-size":
                    self.assertEqual([r["ok"] for r in record if r["kind"] == "tap"], [True] * 6)
                if exp.startswith("date") or exp == "hint-inside":
                    entries = [r for r in record if r["kind"] == "entry"]
                    self.assertEqual([e["value"] for e in entries], FIRST_DATES)
                    self.assertFalse(any(e["wrong_format"] or e["wrong_date"] for e in entries))
                    self.assertEqual(all(e["calendar"] for e in entries), (exp, version) == ("date-calendar", "b"))

    def test_the_pages_record_the_stumbles_the_measures_count(self):
        # A date in the wrong format, then a wrong date.
        rec = self.run_card("date-format", "b", lambda p: (p.type("dd.mm.yyyy", "17/5/1957"), p.tap("Next"),
                                                           p.type("dd.mm.yyyy", "03.11.1948"), p.tap("Next")))
        self.assertEqual([(e["wrong_format"], e["wrong_date"]) for e in rec if e["kind"] == "entry"],
                         [(True, False), (False, True)])
        # A miss: a square next to the x.
        rec = self.run_card("tap-size", "b", lambda p: p.tap("a"), check=False)
        self.assertEqual([r["ok"] for r in rec if r["kind"] == "tap"], [False])
        # A username that breaks the rule nobody stated, then the same form sent again unchanged.
        bad = lambda p: (p.type("Full name", "Asha Patil"), p.type("Email", "asha@example.com"),
                         p.type("Username", "asha.patil"), p.type("Password", "garden2024"),
                         p.tap("Create account"), p.tap("Create account"))
        sends = [r for r in self.run_card("rules-first", "b", bad, check=False) if r["kind"] == "submit"]
        self.assertEqual([s["rule_errors"] for s in sends], [["username"], ["username"]])
        self.assertEqual(sends[0]["values"], sends[1]["values"])

    def test_an_error_at_the_top_of_a_long_form_is_out_of_view(self):
        # The study's point, on the bench's own form: after Create account, the message at the top is off screen
        # and the one beside the field is in view.
        wrong = lambda p: (p.type("First name", "Asha"), p.type("Email", "asha@example.com"),
                           p.type("Date of birth", "4 March 1990"), p.type("Password", "garden2024"),
                           p.tap("I accept the terms of use"), p.tap("Create account"))
        import tempfile
        from town.web import Web
        for version, seen in (("a", True), ("b", False)):
            task = tasks.load(f"bench/error-place:{version}")
            with tempfile.TemporaryDirectory() as out, Web(task, task.device, [], out) as web:
                wrong(Perfect(web))
                screen = web.see()
                self.assertEqual(any("dd.mm.yyyy" in b for b in screen["blocks"]), seen, version)

    def test_a_local_reads_a_dropdown_closed_with_its_choice(self):
        # The held-out run (9 Dec): the scripted runs above set every drop-down, while real locals read the year as
        # "1900 / 1901 ... 1907" and never set it. This reads the page through the driver as a local does.
        import tempfile
        from town import mind
        from town.web import Web
        task = tasks.load("bench/date-format:a")
        with tempfile.TemporaryDirectory() as out, Web(task, task.device, [], out) as web:
            year = lambda: next(i for i in web.see()["items"] if i["hint"] == "Year")
            self.assertEqual((year()["value"], year()["choices"]["count"], year()["choices"]["last"]), ("1900", 108, "2007"))
            Perfect(web).set("Year", "1972")
            self.assertEqual(year()["value"], "1972")
            seen = mind.describe(web.see(), people.load("aryan"), [], [])
        self.assertIn('"Year", shows "1972", opens a list of 108, from 1900 to 2007', seen)
        self.assertNotIn("1907", seen)
