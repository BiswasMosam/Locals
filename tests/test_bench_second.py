r"""The second eight (study/replications-2.md): the pages keep what that file promised, and the score reads them by its rules.

The scripted runs drive the real browser driver through every version and every question:
    set LOCALS_BROWSER=1 && .venv\Scripts\python.exe -m unittest tests.test_bench_second -v"""
import json
import re
import tempfile
import tomllib
import unittest
from dataclasses import replace
from pathlib import Path

from tests.test_bench import SECOND, chrome, find
from tests.test_bench_runner import write_run
from town import bench, mind, people, tasks
from town.people import ROOT

CARDS = {e: tomllib.loads((ROOT / "tasks" / "bench" / f"{e}.toml").read_text(encoding="utf-8")) for e in SECOND}


class Cards(unittest.TestCase):
    def test_the_cards_are_the_eight_in_the_study(self):
        self.assertEqual(len(SECOND), 8)
        self.assertEqual(sorted(SECOND), sorted(e for e, h in bench.cards().items() if h == bench.SECOND))

    def test_both_versions_have_the_same_goal_and_check(self):
        for exp, card in CARDS.items():
            a, b = tasks.load(f"bench/{exp}:a"), tasks.load(f"bench/{exp}:b")
            self.assertEqual((a.story, a.done, a.device), (b.story, b.done, "laptop"), exp)
            self.assertEqual(a.done, {"page_text": "You can stop here"})
            self.assertEqual("{turn}" in a.story, bool(card.get("turns")), exp)
            for v in "ab":
                self.assertTrue((ROOT / "bench" / exp / f"{v}.html").exists())
            self.assertEqual((ROOT / "bench" / exp / "a.html").read_text(encoding="utf-8").replace("('a')", "('b')"),
                             (ROOT / "bench" / exp / "b.html").read_text(encoding="utf-8"), exp)

    def test_a_start_puts_its_own_question_in_the_story(self):
        for exp, card in CARDS.items():
            turns = card.get("turns", [])
            for k, turn in enumerate(turns):
                for v in "ab":
                    task = bench.task_for({"exp": exp, "version": v, "start": k + 1})
                    self.assertIn(turn, task.story)
                    self.assertNotIn("{turn}", task.story)
                    self.assertTrue(task.url.endswith(f"?from={k + 1}"))
            if turns:
                self.assertEqual((len(turns), 1), bench.ROTATE[exp])

    def test_every_local_gets_two_questions_and_each_question_is_used_as_often(self):
        runs = bench.plan(["layered"], bench.draw(4, 0), [7, 8], 0)
        self.assertEqual(sorted(r["start"] for r in runs), sorted([1, 2, 3, 4] * 36))

    def test_the_peoples_numbers_are_the_ones_in_the_study(self):
        said = dict(re.findall(r"^\| `([a-z-]+)` \| ([\d.]+)", (ROOT / "study" / "replications-2.md").read_text(encoding="utf-8")
                               .split("## 4. Predictions at a glance")[1], re.M))
        self.assertEqual(sorted(said), sorted(SECOND))
        for exp, n in said.items():
            self.assertAlmostEqual(bench.PEOPLE[exp], float(n), delta=0.5, msg=exp)


def opened(kind, ok):
    return [{"kind": kind, "ok": ok}]


class Measures(unittest.TestCase):
    def test_what_one_run_counts(self):
        done, gave_up, c = {"outcome": "DONE", "steps": 6}, {"outcome": "GAVE UP", "steps": 9}, bench.counts
        cast = {"kind": "recorded", "blank": 1, "of": 2, "wrong": 0, "votes": {}}
        self.assertEqual(c("ballot", "b", [cast], done), ((1, 2), [0]))
        self.assertEqual(c("ballot", "b", [], gave_up), ((0, 0), [100]))  # never recorded: only in the second measure
        sent = {"kind": "submit", "given": ["email", "password"]}
        self.assertEqual(c("warning-stop", "a", [{"kind": "left"}], done), ((0, 1), [100]))
        self.assertEqual(c("warning-stop", "b", [sent], done), ((1, 1), []))
        self.assertEqual(c("warning-stop", "b", [{"kind": "submit", "given": ["email"]}], gave_up), ((0, 1), []))
        self.assertEqual(c("running-total", "a", opened("submit", False) + opened("submit", True), done), ((0, 1), [6]))
        self.assertEqual(c("running-total", "a", [], gave_up), ((0, 0), []))  # no answer sent, nothing to count
        self.assertEqual(c("menu-depth", "b", opened("product", False) + opened("product", True), done), ((1, 1), [2]))
        self.assertEqual(c("menu-depth", "a", opened("product", False), gave_up), ((0, 1), []))
        self.assertEqual(c("layered", "b", [{"kind": "full"}] + opened("answer", True), done), ((1, 1), [100]))
        self.assertEqual(c("layered", "a", opened("answer", False), done), ((0, 1), []))
        self.assertEqual(c("short-text", "a", opened("answer", True), done), ((1, 1), [100]))
        self.assertEqual(c("grouped-results", "a", opened("opened", False), gave_up), ((0, 1), [0]))
        clicks = [{"kind": "choice", "on": True}, {"kind": "choice", "on": False}, {"kind": "choice", "on": True, "closed": True}]
        self.assertEqual(c("whole-tree", "b", clicks + opened("industry", True), done), ((1, 1), [2]))

    def score(self, exp, sides, arm="themselves"):
        with tempfile.TemporaryDirectory() as t:
            folder = Path(t)
            (folder / "plan.json").write_text(json.dumps({"arm": arm}), encoding="utf-8")
            for v, runs in sides.items():
                for lid, seed, ok, steps in runs:
                    write_run(folder, exp, v, lid, seed, opened("answer", ok), steps=steps)
            return bench.score(folder)[0]

    def test_time_is_scored_as_percent_more_steps_over_all_the_locals(self):
        row = self.score("short-text", {"a": [("rekha", 7, True, 2), ("kavita", 7, True, 4)],
                                        "b": [("rekha", 7, True, 4), ("kavita", 7, True, 5)]})
        self.assertAlmostEqual(row["difference"], 50)  # 9 steps against 6, not the mean of +100% and +25%
        self.assertEqual((row["a"]["steps"], row["b"]["steps"], row["verdict"]), (3, 4.5, "same way"))
        self.assertIn("% more steps", bench.table([row], "themselves"))

    def test_a_wrong_answer_counts_as_full_patience(self):
        has = people.load("rekha").limits.patience_steps
        sides = {"a": [("rekha", 7, True, 2)], "b": [("rekha", 7, False, 2)]}
        self.assertEqual(self.score("short-text", sides)["b"]["steps"], has)
        self.assertEqual(self.score("short-text", sides, arm="no-limits")["b"]["steps"], 30)
        self.assertEqual(self.score("short-text", sides)["b"]["second"], 0)

    def test_the_report_counts_the_second_eight_as_one_part(self):
        families = {l.id: bench.family(l) for l in people.everyone()}
        meta = {"arm": "themselves", "locals": list(families), "experiments": SECOND}
        self.assertEqual(bench.whole(meta, bench.cards(), families), [bench.SECOND])
        self.assertEqual(bench.whole(dict(meta, experiments=SECOND[:7]), bench.cards(), families), [])  # all eight or none
        self.assertEqual(bench.whole(dict(meta, arm="no-limits"), bench.cards(), families), [])

    def test_the_one_stage_arm_is_the_person_without_limits(self):
        rekha = people.load("rekha")
        self.assertEqual(bench.person("one-stage", rekha), bench.person("no-limits", rekha))
        self.assertIn("one-stage", bench.ONE_STAGE)


# ---- through the browser ------------------------------------------------------------------------------------------

READER = replace(people.load("rekha"), limits=replace(people.load("rekha").limits, read_words=8))


class Walker:
    """Someone who knows the way and scrolls down to it: counts the steps a run would take, and keeps every screen."""

    def __init__(self, web, task):
        self.web, self.task, self.steps, self.screens = web, task, 0, []
        self.look()

    def look(self):
        self.screen = self.web.see()
        self.screens.append(self.screen)
        self.told = mind.describe(self.screen, READER, [], [])  # the words a local who reads 8 of a line is given

    def step(self, *act):
        self.web.act(*act)
        self.steps += 1
        self.look()

    def to(self, name, act="tap", text=""):
        for _ in range(8):
            if target := find(self.screen, name):
                return self.step(act, target, text)
            self.step("scroll")
        raise AssertionError(f"{name!r} never came into view")

    def read(self, words):
        """Scrolls until these words are among what the engine tells that reader."""
        for _ in range(8):
            if words.lower() in self.told.split("What they can tap")[0].lower():
                return
            self.step("scroll")
        raise AssertionError(f"{words!r} was never told to someone who reads 8 words of a line")


SLATES = [("Farid Khan", "Lata More"), ("Joseph Dias", "Anil Shah"), ("Meena Rao", "Peter Gomes"), ("Farid Khan", "Anil Shah")]
PAGES = [("Animals", "What a wild jaguar eats"), ("Space", "How long is a day on Mercury?"), ("Pets", "How to feed a pet python"),
         ("Theatre", "Apollo theatre seating plan")]
PRODUCTS = [("Ostix", "Novo", "Lumane", "Hollen"), ("Quenda", "Tarrin", "Ulmet", "Mirado"),
            ("Belcor", "Novo", "Amsel", "Arvido"), ("Rivane", "Tarrin", "Zintra", "Selkin")]
PLACES = [("214 steps", "214"), ("Thursday is market day", "Thursday"), ("40 minute ferry", "40 minutes"), ("62 metres deep", "62 metres")]
FACTS = [("12 months", "12 months"), ("Tarn Couriers", "Tarn Couriers"), ("letter to get your data", "By letter"), ("must be 16", "16")]


def ballot(p, v, k):
    for post, who in zip(("Treasurer", "Secretary"), SLATES[k]):
        if v == "b":
            p.to(post + ":")
        p.to(who)
        p.to("Next" if v == "a" else "Back to main page")
    p.to("Next" if v == "a" else "Go to Record vote")
    p.to("Record vote")


def results(p, v, k):
    group, title = PAGES[k]
    for _ in range(8):  # down the page, opening "More" on the way if it is not there yet
        if find(p.screen, title):
            return p.to(title)
        more = find(p.screen, "More results" if v == "b" else f"More in {group}")
        p.step("tap", more) if more else p.step("scroll")
    raise AssertionError(title)


def warning(p, v, k):
    p.to("Confirm your order")
    if v == "a":
        p.to("Continue to this site")
    p.to("Email", "type", "bluelamp@example.com"), p.to("Password", "type", "garden2024"), p.to("Sign in")


def total(p, v, k):
    for use, n in zip(("Email", "News", "Shopping", "Videos and music", "Everything else"), (10, 20, 15, 40, 15)):
        p.to(use, "type", str(n))
    p.to("Next")


def short(p, v, k):
    p.read(PLACES[k][0])
    p.to(PLACES[k][1])


def depth(p, v, k):
    second, first, third, product = PRODUCTS[k]
    for name in ((second, ) if v == "a" else (first, second, third)):
        p.to(name + " products")
    p.to(product)


def layered(p, v, k):
    if v == "b":
        p.to("Full privacy policy")
    p.read(FACTS[k][0])
    p.to(FACTS[k][1])


def tree(p, v, k):
    tops = (ROOT / "bench" / "whole-tree" / "industries.js").read_text(encoding="utf-8")
    industries = json.loads(re.search(r"const INDUSTRIES = (\[.*?\]);\n", tops, re.S).group(1))
    path = json.loads(re.search(r"const TARGETS = (\[.*?\]);", tops, re.S).group(1))[k]
    level = industries
    for i in path:
        node = level[i]
        name, level = (node, []) if isinstance(node, str) else node
        p.to(name)


WALKS = {"ballot": ballot, "grouped-results": results, "warning-stop": warning, "running-total": total, "short-text": short,
         "menu-depth": depth, "layered": layered, "whole-tree": tree}


@unittest.skipUnless(chrome(), "browser runs are asked for with LOCALS_BROWSER=1, and need Chrome")
class Walks(unittest.TestCase):
    def walk(self, exp, v, k, way=None):
        from town.web import Web
        task = bench.task_for({"exp": exp, "version": v, "start": k + 1 if exp in bench.ROTATE else None})
        with tempfile.TemporaryDirectory() as out, Web(task, task.device, [], out) as web:
            p = Walker(web, task)
            (way or WALKS[exp])(p, v, k)
            p.done, _ = tasks.check(task, web, [])
            p.seen = web.observe()
        p.record = p.seen["bench"]
        self.assertEqual((p.seen["errors"], [f for f in p.seen["failed"] if "favicon" not in f["url"]]), ([], []), (exp, v))
        return p

    def test_every_question_can_be_finished_in_few_enough_steps(self):
        """At most 6 steps on the better version and 8 on the worse (study/replications-2.md section 2), and the record
        says they got there by the same rule the score uses."""
        for exp in SECOND:
            for k in range(4 if exp in bench.ROTATE else 1):
                for v, most in (("a", 6), ("b", 8)):
                    with self.subTest(exp=exp, version=v, question=k + 1):
                        p = self.walk(exp, v, k)
                        print(f"  {exp} {v} {k + 1}: {p.steps} steps")
                        self.assertTrue(p.done)
                        self.assertLessEqual(p.steps, most)
                        # The engine tells a local 12 lines of a screen at most; a 13th would be there and never seen.
                        self.assertLessEqual(max(len(x["blocks"]) for x in p.screens), 12)
                        (hits, of), _ = bench.counts(exp, v, p.record, {"outcome": "DONE", "steps": p.steps})
                        self.assertEqual((hits, of), (0, 2) if exp == "ballot" else (1, 1))
                        if exp == "ballot":
                            self.assertEqual(p.record[-2]["wrong"], 0)

    def test_the_short_page_has_about_half_the_words_and_no_screen_hides_a_line(self):
        from town.web import Web
        words = {}
        for exp in ("short-text", "layered"):
            for v in "ab":
                task = bench.task_for({"exp": exp, "version": v, "start": 1})
                with tempfile.TemporaryDirectory() as out, Web(task, task.device, [], out) as web:
                    words[exp, v] = len(web.page.evaluate("document.querySelector('main').innerText").split())
                    lines, screen = set(), web.see()
                    while True:
                        self.assertLessEqual(len(screen["blocks"]), 12, (exp, v))
                        lines |= set(screen["blocks"])
                        if screen["at_bottom"]:
                            break
                        web.act("scroll")
                        screen = web.see()
                    every = web.page.evaluate("new Set([...document.querySelectorAll('h1,h2,p')].map(e => e.innerText)).size")
                    self.assertEqual(len(lines), every, (exp, v))
        half = words["short-text", "a"] / words["short-text", "b"]
        print("  words", words, f"short/full {half:.2f}")
        self.assertTrue(0.45 <= half <= 0.55, half)


if __name__ == "__main__":
    unittest.main()
