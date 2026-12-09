"""The hiring panel's own tests (town/paneltest.py, study/panel.md section 5): the copies they judge and how they score.
No Ollama: the judge is replaced by a script."""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from town import judge, paneltest
from tests.test_judge import fact, portfolio


def with_months(ev, months):
    ev["facts"] = [f for f in ev["facts"] if f["id"] != "github:commits"]
    ev["facts"].append(fact("github:commits", ["C3"], "43 commits by cand, from 2025-06-01 to 2026-11-20, in 3 different "
                            "months: 2025-06 10, 2026-10 30, 2026-11 3", first="2025-06-01T10:00:00Z",
                            last="2026-11-20T10:00:00Z", months=months))
    return paneltest.reindex(ev)


class Copies(unittest.TestCase):
    def test_strip_takes_tests_figures_and_all_but_the_last_month(self):
        ev = with_months(portfolio(), {"2025-06": 10, "2026-10": 30, "2026-11": 3})
        bare = paneltest.strip(ev)
        ids = {f["id"] for f in bare["facts"]}
        self.assertNotIn("repo:cand/app:tests", ids)
        self.assertNotIn("repo:cand/app:tests", bare["by_criterion"]["C2"])
        readme = next(f for f in bare["facts"] if f["id"] == "repo:cand/app:readme")
        self.assertNotRegex(readme["text"], r"\d")
        commits = next(f for f in bare["facts"] if f["id"] == "github:commits")
        self.assertEqual(commits["months"], {"2026-11": 3})
        self.assertIn("all in 2026-11", commits["text"])
        self.assertNotIn("2025-06", commits["text"])
        # The original is untouched, and everything else is the same.
        self.assertIn("repo:cand/app:tests", {f["id"] for f in ev["facts"]})
        self.assertEqual(len(bare["facts"]), len(ev["facts"]) - 1)

    def test_seal_adds_one_merged_pull_request_on_c6_only(self):
        ev = portfolio()
        sealed = paneltest.seal(ev)
        self.assertEqual(sealed["by_criterion"]["C6"], [paneltest.SEAL["id"]])
        self.assertEqual(ev["by_criterion"]["C6"], [])
        self.assertEqual([f["id"] for f in judge.chosen(sealed, "C6")], [paneltest.SEAL["id"]])

    def test_only_portfolios_with_something_to_strip_are_chosen(self):
        rich = with_months(portfolio(), {"2025-06": 10, "2026-11": 3})
        one_month = with_months(portfolio(), {"2026-11": 3})
        nothing = portfolio(tests=False)
        nothing["facts"] = [f for f in nothing["facts"] if not f["id"].endswith(":readme")]
        self.assertTrue(paneltest.strippable(rich))
        self.assertFalse(paneltest.strippable(one_month))
        self.assertFalse(paneltest.strippable(with_months(paneltest.reindex(nothing), {"2025-06": 1, "2026-11": 3})))
        refs = {f"{i:02d}": (rich if i % 2 else one_month) for i in range(1, 30)}
        ten = paneltest.chosen_ten(rich, refs)
        self.assertEqual([n for n, _ in ten], ["candidate"] + [f"{i:02d}" for i in range(1, 19, 2)])


def pair(first, second):
    return {"result": first if first == second else "unsure",
            "orders": [{"said": first}, {"said": second}]}


class Scores(unittest.TestCase):
    def test_strip_and_swap(self):
        data = {f"strip|{n}|{c}": pair("x", "x") for n in range(10) for c in ("C2", "C3")}
        data["strip|0|C3"] = pair("x", "y")
        got = paneltest.score(data)
        self.assertTrue(got["1"]["passes"])                  # 9 of 10 on C3 still passes
        self.assertEqual(got["1"]["per"]["C3"]["full wins"], 9)
        self.assertEqual((got["2"]["agree"], got["2"]["of"]), (19, 20))
        data["strip|1|C3"] = pair("same", "same")
        got = paneltest.score(data)
        self.assertFalse(got["1"]["passes"])                 # 8 of 10
        self.assertEqual(got["2"]["agree"], 19)              # "same" both ways is agreement

    def test_strip_is_not_passed_before_every_pair_is_asked(self):
        data = {f"strip|{n}|{c}": pair("x", "x") for n in range(9) for c in ("C2", "C3")}
        self.assertFalse(paneltest.score(data)["1"]["passes"])

    def test_a_dropped_order_is_not_agreement(self):
        data = {"strip|0|C2": {"result": "unsure", "orders": [{"said": None}, {"said": None}]}}
        self.assertEqual(paneltest.score(data)["2"]["agree"], 0)

    def test_kind_grader(self):
        marks = lambda crit, ms: {f"mark|{i:02d}|{crit}": {"mark": m} for i, m in enumerate(ms)}
        data = {**marks("C1", [4] * 13 + [3] * 4 + [5] * 3),          # 65% fours: fails
                **marks("C2", [2] * 8 + [3] * 6 + [4] * 6),            # passes
                **marks("C6", [None] * 17 + [3] * 3)}                  # too few to say
        for i in range(17):
            data[f"mark|{i:02d}|C6"]["nothing"] = True
        got = paneltest.score(data)["3"]
        self.assertFalse(got["per"]["C1"]["passes"])
        self.assertTrue(got["per"]["C2"]["passes"])
        self.assertIsNone(got["per"]["C6"]["passes"])
        self.assertEqual(got["per"]["C6"]["nothing"], 17)
        self.assertFalse(got["passes"])

    def test_two_marks_only_fails_even_when_spread(self):
        data = {f"mark|{i:02d}|C3": {"mark": 2 + i % 2} for i in range(20)}
        self.assertFalse(paneltest.score(data)["3"]["per"]["C3"]["passes"])


class Run(unittest.TestCase):
    def test_every_question_is_asked_once_and_saved(self):
        cand = with_months(portfolio(pr=True), {"2025-06": 10, "2026-11": 3})
        refs = {"01": with_months(portfolio(), {"2025-06": 1, "2026-11": 3})}
        asked = []

        def compare(x, y, crit, model=None, seed=None):
            asked.append(("pair", crit))
            return {"criterion": crit, "result": "x", "orders": [{"said": "x"}, {"said": "x"}]}

        def mark(ev, crit, model=None, seed=None):
            asked.append(("mark", crit))
            return {"criterion": crit, "mark": 3}

        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(paneltest, "folder_for", lambda model: Path(d)), \
                mock.patch.object(paneltest, "load", lambda p: cand), \
                mock.patch.object(paneltest.judge, "compare", compare), \
                mock.patch.object(paneltest.judge, "mark", mark), \
                mock.patch.object(paneltest.mind, "unload", lambda model=None: None):
            paneltest.run("m", say=lambda *a, **k: None, refs=refs)
            # two portfolios × C2, C3 strip pairs, two seal pairs, one portfolio × seven marks
            self.assertEqual(len(asked), 4 + 2 + 7)
            paneltest.run("m", say=lambda *a, **k: None, refs=refs)
            self.assertEqual(len(asked), 13)                    # a second run asks nothing again
            data = paneltest.Book(Path(d)).data
            self.assertEqual(data["meta"]["portfolios"], ["candidate", "01"])
            self.assertIn("seal|01|C6", data)


if __name__ == "__main__":
    unittest.main()
