"""The bench runner and its score (town/bench.py), with a fake page and a scripted model: no browser, no Ollama."""
import contextlib
import io
import json
import shutil
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

from town import bench, day, mind, people
from town.people import ROOT


class FakeTapPage:
    """tap-size in miniature: three squares, the x in the middle; two trials, then the words the card's check waits for.
    It keeps the bench record the real page keeps, so the score reads it the same way."""

    def __init__(self, task, device, files, out_dir, watch=False):
        self.task, self.downloads, self.log, self.taps = task, [], [{"kind": "page", "exp": "tap-size",
                                                                     "version": task.id}], 0

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        pass

    def see(self):
        done = self.taps >= 2
        items = [] if done else [
            {"id": k, "role": "button", "text": t, "lines": [t], "hint": "", "disabled": False, "active": False,
             "checked": False, "value": "", "x": 100 + 30 * n, "y": 300, "w": 23 if self.task.id == "b" else 57, "h": 23}
            for n, (k, t) in enumerate((("A", "a"), ("B", "x"), ("C", "b")))]
        return {"items": items, "blocks": [self.text()], "title": "Tap", "url": self.task.url, "scrollable": False,
                "at_bottom": True}

    def snapshot(self, path):
        Path(path).write_bytes(b"")

    def act(self, action, target=None, text=""):
        if action == "tap":
            self.taps += 1
            self.log.append({"kind": "tap", "ok": target == "B"})
        return "ok"

    def text(self):
        return "All the trials are done" if self.taps >= 2 else "Tap the square marked x"

    def location(self):
        return self.task.url

    def observe(self):
        return {"platform": "web", "console": [], "errors": [], "failed": [], "uploads": [], "bench": self.log}


def tap_x(system, user, seed):
    return {"thought": "the x", "action": "tap", "target": "B", "text": "", "feeling": "fine"}


class Plan(unittest.TestCase):
    def test_every_local_and_seed_does_both_versions_from_the_same_start(self):
        who = [people.load(i) for i in ("rekha", "kavita", "prakash")]
        runs = bench.plan(["tap-size", "nav-phone"], who, [7, 8], order_seed=0)
        self.assertEqual(len(runs), 2 * 2 * 3 * 2)
        for exp in ("tap-size", "nav-phone"):
            for l in who:
                for s in (7, 8):
                    both = [r for r in runs if (r["exp"], r["local"], r["seed"]) == (exp, l.id, s)]
                    self.assertEqual(sorted(r["version"] for r in both), ["a", "b"])
                    self.assertEqual(both[0]["start"], both[1]["start"])
        self.assertEqual({r["start"] for r in runs if r["exp"] == "nav-phone"}, {None})

    def test_starts_turn_through_every_position(self):
        who = [people.load(i) for i in ("rekha", "kavita", "prakash", "sunil", "nikhil")]
        runs = bench.plan(["tap-size", "hint-inside"], who, [7], order_seed=0)
        taps = sorted({r["start"] for r in runs if r["exp"] == "tap-size"})
        self.assertEqual(taps, [1, 3, 5, 7, 9])  # 6 trials each from these covers all ten positions evenly
        self.assertEqual(sorted({r["start"] for r in runs if r["exp"] == "hint-inside"}), [1, 2, 3, 4, 5])

    def test_the_order_is_shuffled_and_the_same_for_the_same_seed(self):
        who = [people.load(i) for i in ("rekha", "kavita")]
        one, two = (bench.plan(["tap-size", "rules-first"], who, [7, 8], 0) for _ in range(2))
        self.assertEqual(one, two)
        self.assertNotEqual(one, sorted(one, key=lambda r: (r["exp"], r["local"], r["seed"], r["version"])))

    def test_a_draw_takes_from_every_family(self):
        who = bench.draw(1, 0)
        fams = {bench.family(l) for l in people.everyone()}
        self.assertEqual(sorted(bench.family(l) for l in who), sorted(fams))
        self.assertEqual([l.id for l in bench.draw(1, 0)], [l.id for l in who])

    def test_the_start_reaches_the_page(self):
        task = bench.task_for({"exp": "tap-size", "version": "b", "start": 7})
        self.assertEqual(task.url, "tap-size/b.html?from=7")
        self.assertEqual(bench.task_for({"exp": "rules-first", "version": "a", "start": None}).url, "rules-first/a.html")


class NoPerson(unittest.TestCase):
    def test_the_plain_model_has_no_person_and_no_limits(self):
        rekha = people.load("rekha")
        plain = bench.nobody(rekha)
        self.assertEqual(plain.id, "rekha")
        prompt = mind.system_prompt(plain, "Find the market.")
        for of_her in (rekha.name, rekha.job, rekha.situation["place"], rekha.habits["reads"]):
            self.assertNotIn(of_her, prompt)
        self.assertIn("Find the market.", prompt)
        self.assertIn(mind.RULES, prompt)
        self.assertEqual((plain.limits.read_words, plain.limits.slip_rate, plain.limits.typo_rate), (999, 0.0, 0.0))

    def test_the_model_must_always_say_what_to_type(self):
        # Left optional, the model often chose "type" and sent no words: 20 of 153 steps in the first pilot.
        self.assertIn("text", mind.DECISION["required"])

    def test_a_person_keeps_their_prompt(self):
        rekha = people.load("rekha")
        prompt = mind.system_prompt(rekha, "Find the market.")
        self.assertIn(rekha.job, prompt)
        self.assertIn(mind.RULES, prompt)


def entry(**k):
    return {"kind": "entry", "value": "17.05.1957", "wrong_format": False, "wrong_date": False, "calendar": False, **k}


class Measures(unittest.TestCase):
    def test_what_one_run_counts(self):
        done = {"outcome": "DONE", "steps": 6}
        gave_up = {"outcome": "GAVE UP", "steps": 9}
        c = bench.counts
        self.assertEqual(c("nav-phone", "a", [{"kind": "nav", "to": "food"}], done), ((1, 1), [6]))
        self.assertEqual(c("nav-phone", "b", [{"kind": "search", "q": "market"}], gave_up), ((0, 1), []))
        self.assertEqual(c("tap-size", "b", [{"kind": "tap", "ok": True}, {"kind": "tap", "ok": False}], done), ((1, 2), [3.0]))
        self.assertEqual(c("tap-size", "b", [], gave_up), ((0, 0), []))
        self.assertEqual(c("hint-inside", "b", [entry(wrong_format=True), entry()], done), ((1, 2), [3.0]))
        # Next on an empty box is no date entered: out of the measure, still a date shown for steps per date.
        empty = entry(value="", wrong_format=True, wrong_date=True)
        self.assertEqual(c("hint-inside", "b", [empty, entry(value="17.5.1957", wrong_format=True), entry()], done), ((1, 2), [2.0]))
        self.assertEqual(c("date-format", "b", [empty], gave_up), ((0, 0), [9.0]))
        # The calendar counts only dates entered with it, as the study did; A counts every date.
        cal = [entry(calendar=True, wrong_date=True), entry(calendar=False, wrong_date=True), {"kind": "calendar-open"}]
        self.assertEqual(c("date-calendar", "b", cal, done), ((1, 1), [0]))
        self.assertEqual(c("date-calendar", "b", [entry()], done), ((0, 0), [100]))
        self.assertEqual(c("date-calendar", "a", [entry(wrong_date=True), entry()], done), ((1, 2), []))
        ok = {"kind": "submit", "ok": True, "rule_errors": [], "values": {}}
        bad = {"kind": "submit", "ok": False, "rule_errors": ["username"], "values": {"u": "a.b"}}
        self.assertEqual(c("rules-first", "a", [ok], done), ((1, 1), [0]))
        self.assertEqual(c("rules-first", "b", [bad, ok], done), ((0, 1), [100]))
        self.assertEqual(c("rules-first", "b", [], gave_up), ((0, 1), [0]))
        fixed = {"kind": "submit", "ok": True, "values": {"u": "ab"}}
        self.assertEqual(c("error-place", "b", [bad, dict(bad)], gave_up), ((1, 1), []))
        self.assertEqual(c("error-place", "a", [bad, fixed], done), ((0, 1), [2]))
        self.assertEqual(c("error-place", "a", [fixed], done), ((0, 0), [1]))  # no error, nothing to say about the measure


def write_run(folder, exp, version, local, seed, record, outcome="DONE", steps=6, unfixed=0):
    out = folder / f"{exp}-{version}" / f"{local}-s{seed}"
    out.mkdir(parents=True)
    (out / "observed.json").write_text(json.dumps({"bench": record}), encoding="utf-8")
    (out / "run.json").write_text(json.dumps({"outcome": outcome, "steps": steps, "retries": 0, "unfixed": unfixed}),
                                  encoding="utf-8")


class Score(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())

    def taps(self, version, local, misses, of=6):
        write_run(self.folder, "tap-size", version, local, 7, [{"kind": "tap", "ok": i >= misses} for i in range(of)])

    def test_more_misses_on_small_targets_is_the_people_way(self):
        for i, lid in enumerate(("rekha", "kavita", "prakash", "sunil")):
            self.taps("a", lid, 0)
            self.taps("b", lid, 1 + i % 2)
        row = bench.score(self.folder)[0]
        self.assertEqual((row["exp"], row["locals"], row["verdict"]), ("tap-size", 4, "same way"))
        self.assertAlmostEqual(row["difference"], 100 * 1.5 / 6)
        self.assertGreater(row["low"], 0)
        self.assertTrue(row["about_as_much"])  # the people's 27.1 points sit inside 17 to 33
        self.assertTrue((self.folder / "score.json").exists())

    def test_no_change_is_no_difference_and_a_reversal_is_the_wrong_way(self):
        for lid in ("rekha", "kavita", "prakash"):
            self.taps("a", lid, 1)
            self.taps("b", lid, 1)
        self.assertEqual(bench.score(self.folder)[0]["verdict"], "no difference")
        self.folder = Path(tempfile.mkdtemp())
        for lid in ("rekha", "kavita", "prakash"):
            self.taps("a", lid, 3)
            self.taps("b", lid, 0)
        self.assertEqual(bench.score(self.folder)[0]["verdict"], "wrong way")

    def test_higher_is_better_is_signed_so_the_people_way_is_positive(self):
        ok = {"kind": "submit", "ok": True, "rule_errors": [], "values": {}}
        bad = {"kind": "submit", "ok": False, "rule_errors": ["password"], "values": {}}
        for lid in ("rekha", "kavita", "prakash"):
            write_run(self.folder, "rules-first", "a", lid, 7, [ok])
            write_run(self.folder, "rules-first", "b", lid, 7, [bad, ok])
        row = bench.score(self.folder)[0]
        self.assertEqual((row["difference"], row["verdict"]), (100, "same way"))
        self.assertEqual(row["b"]["second"], 100)

    def test_hint_inside_agrees_only_when_the_interval_is_narrow(self):
        for lid in ("rekha", "kavita", "prakash", "sunil"):
            for v in ("a", "b"):
                write_run(self.folder, "hint-inside", v, lid, 7, [entry(), entry()])
        self.assertEqual(bench.score(self.folder)[0]["verdict"], "agrees")
        self.folder = Path(tempfile.mkdtemp())
        for k, lid in enumerate(("rekha", "kavita", "prakash", "sunil")):
            write_run(self.folder, "hint-inside", "a", lid, 7, [entry(), entry()])
            write_run(self.folder, "hint-inside", "b", lid, 7, [entry(wrong_format=k < 2), entry()])
        self.assertEqual(bench.score(self.folder)[0]["verdict"], "undecided")

    def test_empty_boxes_are_counted_apart_and_shown(self):
        empty = entry(value="", wrong_format=True, wrong_date=True)
        for k, lid in enumerate(("rekha", "kavita", "prakash", "sunil")):
            write_run(self.folder, "hint-inside", "a", lid, 7, [entry(), entry()])
            write_run(self.folder, "hint-inside", "b", lid, 7, [empty, entry()] if k < 2 else [entry(), entry()])
        row = bench.score(self.folder)[0]
        self.assertEqual((row["verdict"], row["a"]["empty"], row["b"]["empty"]), ("agrees", 0, 2))
        self.assertIn("Next on an empty box, no date entered (left out above): A 0   B 2", bench.table([row], "themselves"))

    def test_a_local_with_nothing_measured_in_one_version_is_left_out_of_the_pair(self):
        self.taps("a", "rekha", 0)
        write_run(self.folder, "tap-size", "b", "rekha", 7, [], outcome="GAVE UP")
        self.taps("a", "kavita", 0)
        self.taps("b", "kavita", 2)
        row = bench.score(self.folder)[0]
        self.assertEqual(row["locals"], 1)
        self.assertEqual(row["b"]["outcomes"], {"DONE": 1, "GAVE UP": 1})

    def test_the_interval_is_the_same_every_time(self):
        diffs = [5.0, -2.0, 10.0, 0.0, 3.0]
        self.assertEqual(bench.interval(diffs), bench.interval(diffs))
        low, high = bench.interval(diffs)
        self.assertLessEqual(low, sum(diffs) / len(diffs))
        self.assertGreaterEqual(high, sum(diffs) / len(diffs))

    def test_the_table_says_the_count(self):
        for lid in ("rekha", "kavita", "prakash"):
            self.taps("a", lid, 0)
            self.taps("b", lid, 2)
        text = bench.table(bench.score(self.folder), "themselves")
        self.assertIn("SAME WAY", text)
        self.assertIn("Goes the way people do on 1 of 1.", text)


class Runner(unittest.TestCase):
    def setUp(self):
        (ROOT / "runs").mkdir(exist_ok=True)
        self.root = Path(tempfile.mkdtemp(dir=ROOT / "runs", prefix="_test-"))  # a run's screenshots are kept under ROOT
        self.addCleanup(shutil.rmtree, self.root, True)
        for target, name, fake in ((bench, "BENCH", self.root), (day, "Web", FakeTapPage), (day.mind, "decide", tap_x)):
            p = mock.patch.object(target, name, fake)
            p.start()
            self.addCleanup(p.stop)
        self.who = [people.load(i) for i in ("rekha", "kavita")]

    def go(self, arm="themselves", stop=None, stages=1):
        with mock.patch.object(day.mind, "STAGES", stages), contextlib.redirect_stdout(io.StringIO()):
            return bench.run("t", arm, ["tap-size"], self.who, [7], stop=stop, say=lambda *a: None)

    def test_a_run_fills_the_plan_and_scores_from_the_pages_record(self):
        folder = self.go()
        plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
        self.assertEqual(len(plan["runs"]), 4)
        for r in plan["runs"]:
            self.assertTrue((bench.where(folder, r) / "run.json").exists(), r)
        row = bench.score(folder)[0]
        self.assertEqual((row["a"]["runs"], row["b"]["runs"], row["locals"]), (2, 2, 2))
        self.assertEqual(row["a"]["of"], 4)  # two trials each, read from the page's record

    def test_a_stopped_bench_carries_on_where_it_stopped(self):
        stop = threading.Event()
        calls = []
        real = day.run

        def once(*a, **k):
            calls.append(a[1].ref)
            if len(calls) == 2:
                stop.set()  # stopped during the second run: it ends STOPPED and must be run again
            return real(*a, **k)

        with mock.patch.object(day, "run", once):
            folder = self.go(stop=stop)
        plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))["runs"]
        ends = [json.loads((bench.where(folder, r) / "run.json").read_text())["outcome"] for r in plan[:2]]
        self.assertEqual(ends, ["DONE", "STOPPED"])
        self.assertFalse((bench.where(folder, plan[2])).exists())
        self.assertEqual(bench.score(folder)[0]["a"]["runs"] + bench.score(folder)[0]["b"]["runs"], 1)
        self.go()
        outcomes = [json.loads((bench.where(folder, r) / "run.json").read_text())["outcome"] for r in plan]
        self.assertEqual(outcomes, ["DONE"] * 4)

    def test_the_no_person_arm_runs_one_stage_and_puts_it_back(self):
        seen = []

        def look(system, user, seed):
            seen.append((day.mind.STAGES, system))
            return tap_x(system, user, seed)

        with mock.patch.object(day.mind, "decide", look), mock.patch.object(day.mind, "STAGES", 2):
            with contextlib.redirect_stdout(io.StringIO()):
                bench.run("t", "no-person", ["tap-size"], self.who, [7], say=lambda *a: None)
            self.assertEqual(day.mind.STAGES, 2)  # put back for everything after
        self.assertEqual({s for s, _ in seen}, {1})
        self.assertFalse(any("Rekha" in p or "Kavita" in p for _, p in seen))


if __name__ == "__main__":
    unittest.main()
