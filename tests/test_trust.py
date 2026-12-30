"""The trust score on the Report page (bench.trust, appstate.trust_view): which bench runs count, and how it reads.
No browser and no model: bench folders are written by hand with a score.json."""
import json
import os
import tempfile
import time
import unittest
from pathlib import Path

from town import appstate, bench, mind, report

HALF = {"build": ["hint-inside", "nav-phone", "rules-first", "tap-size"],
        "held out": ["date-calendar", "date-format", "error-place", "nav-laptop"]}


def row(exp, verdict, half, diff=10.0):
    return {"exp": exp, "half": half, "verdict": verdict, "difference": None if verdict == "no data" else diff,
            "low": 1.0, "high": 20.0, "people": bench.PEOPLE[exp], "about_as_much": False, "locals": 36}


class Bench(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name) / "bench"
        self.everyone = [l.id for l in bench.draw(1, 0)]  # one local from every family

    def tearDown(self):
        self.tmp.cleanup()

    def kept(self, name, experiments, rows, locals_=None, written="2026-12-06", arm="themselves",
             model=mind.MODEL):
        folder = self.dir / name / arm
        folder.mkdir(parents=True)
        (folder / "plan.json").write_text(json.dumps({"arm": arm, "model": model, "experiments": experiments, "written": written,
                                                      "locals": locals_ or self.everyone, "runs": []}), encoding="utf-8")
        (folder / "score.json").write_text(json.dumps(rows), encoding="utf-8")
        return folder

    def test_nothing_run_is_none(self):
        self.assertIsNone(bench.trust(self.dir))
        self.assertIsNone(report.summary(self.tmp.name)["trust"])

    def test_the_cards_name_the_halves_as_the_score_reads_them(self):
        halves = bench.cards()
        self.assertEqual({h: sorted(e for e, x in halves.items() if x == h) for h in bench.HALVES}, HALF)

    def test_a_pilot_or_a_check_never_counts(self):
        rows = [row(e, "same way", "build") for e in HALF["build"]]
        self.kept("pilot", HALF["build"], rows, locals_=self.everyone[:4])           # not every family
        self.kept("check", HALF["build"][:1], rows[:1], written="2026-12-09")       # not the whole half
        self.kept("no-limits", HALF["build"], rows, arm="no-limits")                # not as themselves
        self.kept("day10-styles-on", HALF["build"], rows, written="2026-12-10")    # whole, but a test of one change
        self.assertIsNone(bench.trust(self.dir))

    def test_the_newest_whole_run_of_each_half(self):
        self.kept("full", HALF["build"], [row(e, "same way" if e != "tap-size" else "no difference", "build")
                                          for e in HALF["build"]], written="2026-12-06")
        self.kept("older", HALF["build"], [row(e, "wrong way", "build") for e in HALF["build"]], written="2026-12-05")
        held = [row(e, "no data" if e == "date-calendar" else "no difference", "held out") for e in HALF["held out"]]
        held[-1]["verdict"] = "same way"
        self.kept("heldout-2026-12", HALF["held out"], held, written="2026-12-09")
        got = bench.trust(self.dir)
        self.assertEqual((got["went"], got["of"]), (4, 8))
        self.assertEqual(got["halves"]["build"]["folder"], "full")
        self.assertEqual((got["halves"]["held out"]["went"], got["halves"]["held out"]["of"]), (1, 4))
        calendar = next(r for r in got["halves"]["held out"]["rows"] if r["exp"] == "date-calendar")
        self.assertIn("drop-down", calendar["known"])  # what is known about that run is said beside it
        self.assertIsNone(calendar["town"])

    def test_a_newer_run_by_another_model_never_counts(self):
        self.kept("full", HALF["build"], [row(e, "same way", "build") for e in HALF["build"]], written="2026-12-06")
        self.kept("other", HALF["build"], [row(e, "wrong way", "build") for e in HALF["build"]], written="2026-12-23",
                  model="another-model:4b")
        got = bench.trust(self.dir)
        self.assertEqual((got["halves"]["build"]["folder"], got["went"]), ("full", 4))

    def test_a_held_out_run_is_not_a_build_run(self):
        self.kept("heldout", HALF["held out"], [row(e, "same way", "held out") for e in HALF["held out"]])
        got = bench.trust(self.dir)
        self.assertEqual(list(got["halves"]), ["held out"])

    def test_a_kept_score_is_read_again_once_a_run_is_newer(self):
        folder = self.kept("full", HALF["build"], [row(e, "same way", "build") for e in HALF["build"]])
        self.assertEqual(len(bench.scored(folder)), 4)               # fresh: read as kept
        run = folder / "tap-size-a" / "simran-s7" / "run.json"
        run.parent.mkdir(parents=True)
        run.write_text("{}", encoding="utf-8")
        later = time.time() + 5
        os.utime(run, (later, later))
        again = bench.scored(folder)                                  # stale: scored again from the runs themselves
        self.assertEqual([(r["exp"], r["verdict"]) for r in again], [("tap-size", "no data")])


class View(unittest.TestCase):
    def test_the_page_reads_it_plainly(self):
        t = {"went": 4, "of": 8, "halves": {
            "build": {"folder": "full", "written": "2026-12-06", "went": 3, "of": 4, "rows": [
                {"exp": "nav-phone", "name": "Hidden menu, on a phone", "verdict": "same way", "goes": True, "town": 69.4,
                 "people": 29, "about_as_much": False, "known": ""},
                {"exp": "hint-inside", "name": "The format hint inside the box", "verdict": "agrees", "goes": True,
                 "town": 2.8, "people": 3.4, "about_as_much": True, "known": ""}]},
            "held out": {"folder": "h", "written": "2026-12-09", "went": 1, "of": 4, "rows": [
                {"exp": "date-calendar", "name": "A date from a calendar", "verdict": "no data", "goes": False,
                 "town": None, "people": 16.2, "about_as_much": False, "known": "The driver read it wrong."}]}}}
        v = appstate.trust_view(t)
        self.assertEqual(v["head"], "Goes the way people do on 4 of 8.")
        self.assertIn("Build 3 of 4 and held out 1 of 4.", v["sub"])
        self.assertEqual([h["title"] for h in v["halves"]],
                         ["Build half · 3 of 4 · run 6 Dec", "Held out, run once · 1 of 4 · run 9 Dec"])
        phone, hint = v["halves"][0]["rows"]
        self.assertEqual((phone["verdict"], phone["town"], phone["people"]), ("Same way", "+69", "+29"))
        self.assertEqual(hint["verdict"], "Agrees")   # "about as much" adds nothing to an agreement
        cal = v["halves"][1]["rows"][0]
        self.assertEqual((cal["verdict"], cal["town"], cal["known"]), ("No data", "", "The driver read it wrong."))
        # Every row has every key with one type: the page takes its shape from the first.
        keys = {k: type(x) for k, x in phone.items()}
        for h in v["halves"]:
            for r in h["rows"]:
                self.assertEqual({k: type(x) for k, x in r.items()}, keys)

    def test_no_bench_shows_nothing(self):
        v = appstate.trust_view(None)
        self.assertFalse(v["any"])
        self.assertEqual(v["halves"], [])
        self.assertIn("trust", appstate.report_view(report.summary(tempfile.gettempdir() + "/no-such-runs")))


if __name__ == "__main__":
    unittest.main()
