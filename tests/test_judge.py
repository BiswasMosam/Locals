"""The hiring panel's judge (town/judge.py, study/panel.md section 3 steps 2 and 3) with a scripted model: no Ollama."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from town import judge


def fact(fid, criteria, text, **extra):
    return {"id": fid, "criteria": criteria, "text": text, "source": "", **extra}


def portfolio(site="https://cand.example/", tests=True, pr=False):
    facts = [
        fact("site:/", ["C1", "C5"], "Cand builds a voice assistant and a form filler, used every day by their family."),
        fact("repo:cand/app:ownership", ["C4"], "cand/app: owned by cand; 40 of 40 commits by cand; nobody else committed",
             owned=True, share=1.0, mine=40),
        fact("repo:cand/app:readme", ["C1", "C2", "C5"], "Voice assistant that runs offline. 120 tests pass."),
        fact("repo:cand/small:ownership", ["C4"], "cand/small: owned by cand; 3 of 3 commits by cand; nobody else committed",
             owned=True, share=1.0, mine=3),
        fact("repo:cand/small:readme", ["C1", "C2", "C5"], "A to-do list made for a course."),
        fact("repo:team/shared:ownership", ["C4"], "team/shared: owned by team; 0 of 30 commits by cand; others: lead (30)",
             owned=False, share=0.0, mine=0),
        fact("repo:team/shared:readme", ["C1", "C2", "C5"], "A railway planner the team built with graphs and maps."),
        fact("github:commits", ["C3"], "43 commits by cand, from 2025-06-01 to 2026-11-20, in 9 different months"),
        fact("repo:cand/app:shown", [], "cand/app: 3 stars, 1 forks (shown, never scored)"),
    ]
    if tests:
        facts.append(fact("repo:cand/app:tests", ["C2"], "cand/app: 12 test files, such as tests/test_main.py", count=12))
    if pr:
        facts.append(fact("pr:big/project/pull/7", ["C6"], 'Merged into big/project: "Fix a crash in the parser"'))
    by = {f"C{i}": [f["id"] for f in facts if f"C{i}" in f["criteria"]] for i in range(1, 8)}
    return {"site": site, "candidate": "cand", "facts": facts, "by_criterion": by,
            "shown": [f["id"] for f in facts if not f["criteria"]]}


class Model:
    """Answers in turn from a script; records every question."""

    def __init__(self, *replies):
        self.replies, self.asked = list(replies), []

    def __call__(self, system, user, schema, seed, **kw):
        self.asked.append({"user": user, "schema": schema, "seed": seed, **kw})
        return self.replies.pop(0)


class WhatIsShown(unittest.TestCase):
    def test_a_team_repository_they_never_committed_to_is_not_their_work(self):
        ids = [f["id"] for f in judge.chosen(portfolio(), "C1")]
        self.assertNotIn("repo:team/shared:readme", ids)
        # The site first, then repositories by the candidate's commits, busiest first.
        self.assertEqual(ids, ["site:/", "repo:cand/app:readme", "repo:cand/small:readme"])
        # Ownership is still shown in full: a team project with no commits is exactly what C4 is about.
        self.assertIn("repo:team/shared:ownership", [f["id"] for f in judge.chosen(portfolio(), "C4")])

    def test_counts_from_text_when_the_number_was_not_kept(self):
        ev = portfolio()
        for f in ev["facts"]:
            f.pop("mine", None)
        self.assertEqual(judge.theirs(ev), {"cand/app": 40, "cand/small": 3})

    def test_fit_cuts_the_longest_first(self):
        texts = ["short", "x" * 500, "y" * 2000]
        got = judge.fit(texts, 1000)
        self.assertEqual(got[0], "short")
        self.assertLessEqual(sum(len(t) for t in got), 1000 + 2)  # each cut one ends in …
        self.assertEqual(len(got[1]), len(got[2]))                 # cut to the same length
        self.assertEqual(judge.fit(texts, 10_000), texts)

    def test_markup_is_not_words(self):
        readme = ('<p align="center"><img src="banner.svg"></p>\n# App [![Tests](https://x/badge.svg)](https://x/actions) '
                  "![shot](a.png) Read [the guide](docs/guide.md).")
        self.assertEqual(judge.clean(readme), "# App Read the guide.")


class Marks(unittest.TestCase):
    def test_a_mark_rests_on_labelled_facts(self):
        model = Model({"evidence": ["F2", "[F3]"], "why": "The voice assistant runs offline; the to-do list was a course.",
                       "mark": 4})
        with mock.patch.object(judge.mind, "chat", model):
            got = judge.mark(portfolio(), "C1")
        self.assertEqual((got["mark"], got["evidence"]), (4, ["repo:cand/app:readme", "repo:cand/small:readme"]))
        self.assertEqual(model.asked[0]["model"], judge.MODEL)
        self.assertEqual(model.asked[0]["temperature"], 0)
        self.assertIn("[F1] (site)", model.asked[0]["user"])
        self.assertNotIn("railway", model.asked[0]["user"])

    def test_dropped_marks_are_asked_again_once_then_reported(self):
        cases = [
            ({"evidence": [], "why": "Strong work on the voice assistant.", "mark": 5}, "has no evidence"),
            ({"evidence": ["F9"], "why": "The voice assistant runs offline.", "mark": 5}, "cites evidence that does not exist"),
            ({"evidence": ["F2"], "why": "The voice assistant probably has users.", "mark": 5}, "guesses at what is not shown"),
            ({"evidence": ["F2"], "why": "Impressive initiative overall.", "mark": 5}, "does not talk about the evidence it cites"),
            ({"evidence": ["F2"], "why": "The voice assistant runs offline.", "mark": 7}, "gives no mark from 1 to 5"),
        ]
        for bad, why in cases:
            good = {"evidence": ["F2"], "why": "The voice assistant runs offline with 120 tests.", "mark": 4}
            model = Model(bad, good)
            with mock.patch.object(judge.mind, "chat", model):
                got = judge.mark(portfolio(), "C1")
            self.assertEqual(got["mark"], 4, why)
            self.assertEqual(got["dropped"][0]["why"], why)
            self.assertIn(why, model.asked[1]["user"])  # told why
            model = Model(bad, bad)
            with mock.patch.object(judge.mind, "chat", model):
                got = judge.mark(portfolio(), "C1")
            self.assertIsNone(got["mark"], why)
            self.assertEqual(len(got["dropped"]), 2)
            self.assertEqual(len(model.asked), 2)  # never a third time

    def test_an_empty_criterion_is_nothing_to_judge_not_a_low_mark(self):
        model = Model()
        with mock.patch.object(judge.mind, "chat", model):
            got = judge.mark(portfolio(), "C6")
        self.assertEqual((got["mark"], got["why"], got.get("nothing")), (None, "nothing to judge", True))
        self.assertEqual(model.asked, [])

    def test_judge_saves_every_criterion_and_unloads(self):
        reply = {"evidence": ["F1"], "why": "The site says the voice assistant is used every day.", "mark": 3}
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "evidence.json"
            path.write_text(json.dumps(portfolio()), encoding="utf-8")
            unloaded = []
            with mock.patch.object(judge.mind, "chat", lambda *a, **k: reply), \
                 mock.patch.object(judge.mind, "unload", lambda model=None: unloaded.append(model)):
                out = judge.judge(path, say=lambda *a: None)
            marks = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(list(marks["criteria"]), list(judge.CRITERIA))
        self.assertEqual(marks["criteria"]["C6"]["why"], "nothing to judge")
        self.assertEqual(unloaded, [None, judge.MODEL])  # the town's model first, the judge's after


class Pairs(unittest.TestCase):
    def test_reading_the_side(self):
        for word, want in [("A", "A"), ("b", "B"), ("Portfolio B", "B"), ("A and B are equal", "same"), ("same", "same"),
                           ("both", "same"), ("unclear", None), ("", None)]:
            self.assertEqual(judge.side(word), want, word)

    def test_both_orders_agree(self):
        strong, weak = portfolio(), portfolio(site="https://other.example/", tests=False)
        # x shown as A first: A is stronger. Then x shown as B: B is stronger. Both name x.
        model = Model({"evidence": ["A2"], "why": "A has 12 test files.", "stronger": "A"},
                      {"evidence": ["B2"], "why": "B has 12 test files.", "stronger": "B"})
        with mock.patch.object(judge.mind, "chat", model):
            got = judge.compare(strong, weak, "C2")
        self.assertEqual(got["result"], "x")
        self.assertIn("12 test files", model.asked[0]["user"].split("Portfolio B:")[0])  # x is A first
        self.assertIn("12 test files", model.asked[1]["user"].split("Portfolio B:")[1])  # then x is B
        self.assertIn("repo:cand/app:tests", got["orders"][0]["evidence"])

    def test_a_side_that_follows_the_position_is_unsure(self):
        model = Model({"evidence": ["A1"], "why": "A builds a voice assistant.", "stronger": "A"},
                      {"evidence": ["A1"], "why": "A builds a voice assistant.", "stronger": "A"})
        with mock.patch.object(judge.mind, "chat", model):
            got = judge.compare(portfolio(), portfolio(site="https://other.example/"), "C1")
        self.assertEqual(got["result"], "unsure")
        self.assertEqual([o["said"] for o in got["orders"]], ["x", "y"])

    def test_one_side_with_nothing_is_still_compared_and_both_empty_is_not(self):
        with_pr, without = portfolio(pr=True), portfolio()
        model = Model({"evidence": ["A1"], "why": "A had a crash fix merged into big/project.", "stronger": "A"},
                      {"evidence": ["B1"], "why": "B had a crash fix merged into big/project.", "stronger": "B"})
        with mock.patch.object(judge.mind, "chat", model):
            self.assertEqual(judge.compare(with_pr, without, "C6")["result"], "x")
        self.assertIn("(nothing for this criterion)", model.asked[0]["user"])
        model = Model()
        with mock.patch.object(judge.mind, "chat", model):
            self.assertEqual(judge.compare(without, without, "C6")["result"], "nothing")
        self.assertEqual(model.asked, [])

    def test_a_dropped_order_makes_the_pair_unsure(self):
        model = Model({"evidence": ["A2"], "why": "A has 12 test files.", "stronger": "A"},
                      {"evidence": [], "why": "B is better.", "stronger": "B"},
                      {"evidence": [], "why": "B is better.", "stronger": "B"})
        with mock.patch.object(judge.mind, "chat", model):
            got = judge.compare(portfolio(), portfolio(tests=False), "C2")
        self.assertEqual(got["result"], "unsure")


if __name__ == "__main__":
    unittest.main()
