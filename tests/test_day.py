"""The run loop end to end, with a fake app and a scripted model: no browser, no Ollama."""
import contextlib
import io
import json
import shutil
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

from town import day, expertise, people, tasks
from town.people import ROOT


def item(id, text, y):
    return {"id": id, "role": "button", "text": text, "lines": [text], "hint": "", "disabled": False, "active": False,
            "checked": False, "value": "", "x": 100, "y": y, "w": 120, "h": 48}


class FakeWeb:
    """A one screen form: tapping Save saves it; Settings changes nothing."""

    def __init__(self, task, device, files, out_dir, watch=False):
        self.downloads, self.saved = [], False

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        pass

    def see(self):
        return {"items": [item("A", "Settings", 100), item("B", "Save", 300)], "blocks": ["Saved" if self.saved else "Your form"],
                "title": "Test", "url": "https://test/", "scrollable": False, "at_bottom": True}

    def snapshot(self, path):
        Path(path).write_bytes(b"")

    def act(self, action, target=None, text=""):
        self.saved = self.saved or (action == "tap" and target == "B")
        return "ok"

    def text(self):
        return "Saved" if self.saved else "Your form"

    def location(self):
        return "https://test/"

    def observe(self):
        return {"platform": "web", "console": [], "errors": [], "failed": [], "uploads": []}


class FakeBox(FakeWeb):
    """A box to write a name in: the form is saved once the name is typed into it. A tap only puts the cursor there."""

    def see(self):
        box = dict(item("A", "", 100), role="text box", lines=[], hint="Your name")
        return {"items": [box, item("B", "Settings", 300)], "blocks": ["Saved" if self.saved else "Your form"],
                "title": "Test", "url": "https://test/", "scrollable": False, "at_bottom": True}

    def act(self, action, target=None, text=""):
        self.saved = self.saved or (action == "type" and target == "A" and text == "Neha")
        return "ok"


class FakeDrop(FakeWeb):
    """A closed Month drop-down: the form is saved once March is chosen. A tap only opens and closes it."""

    def see(self):
        drop = dict(item("A", "January February March", 100), role="dropdown", hint="Month",
                    value="March" if self.saved else "January",
                    choices={"count": 3, "few": ["January", "February", "March"], "last": "March"})
        return {"items": [drop, item("B", "Settings", 300)], "blocks": ["Saved" if self.saved else "Your form"],
                "title": "Test", "url": "https://test/", "scrollable": False, "at_bottom": True}

    def act(self, action, target=None, text=""):
        self.saved = self.saved or (action == "set" and target == "A" and text == "March")
        return "ok"


TASK = tasks.Task(ref="test:save", app="Test", url="https://test/", id="save", story="Save the form.", files=[],
                  done={"page_text": "Saved"})


def says(action, target="", text=""):
    return {"thought": "trying", "action": action, "target": target, "text": text, "feeling": "fine"}


class RunTests(unittest.TestCase):
    def setUp(self):
        (ROOT / "runs").mkdir(exist_ok=True)
        self.out = Path(tempfile.mkdtemp(dir=ROOT / "runs", prefix="_test-"))
        self.addCleanup(shutil.rmtree, self.out, True)
        for target, value in ((day, {"Web": FakeWeb}), (day.mind, {"STAGES": 1})):  # one stage unless a test says two
            for name, fake in value.items():
                patcher = mock.patch.object(target, name, fake)
                patcher.start()
                self.addCleanup(patcher.stop)

    def local(self, who="neha", **limits):
        l = people.load(who)
        return replace(l, limits=replace(l.limits, slip_rate=0.0, typo_rate=0.0, **limits))

    def run_with(self, answers, local=None, take=False):
        with mock.patch.object(day.mind, "decide", side_effect=answers), contextlib.redirect_stdout(io.StringIO()):
            outcome = day.run(local or self.local(), TASK, self.out, take=take)
        feed = [json.loads(l) for l in (self.out / "feed.jsonl").open(encoding="utf-8")]
        return outcome, json.loads((self.out / "run.json").read_text(encoding="utf-8")), feed

    def test_tapping_save_is_done(self):
        outcome, run, _ = self.run_with([says("tap", "B")])
        self.assertEqual(outcome, "DONE")
        self.assertEqual((run["retries"], run["unfixed"]), (0, 0))

    def test_a_model_mistake_is_asked_again_and_costs_no_step(self):
        outcome, run, feed = self.run_with([says("tap", "Z"), says("tap", "B")])
        self.assertEqual(outcome, "DONE")
        self.assertEqual((run["steps"], run["retries"], run["unfixed"]), (1, 1, 0))
        self.assertIn("MODEL", [e.get("kind") for e in feed])

    def test_a_mistake_that_stays_costs_one_step(self):
        outcome, run, _ = self.run_with([says("tap", "Z"), says("tap", "Y"), says("tap", "X"), says("tap", "B")])
        self.assertEqual(outcome, "DONE")
        self.assertEqual((run["steps"], run["retries"], run["unfixed"]), (2, 2, 1))

    def test_an_empty_slider_value_is_the_models_mistake(self):
        self.assertIsNotNone(day.misuse("type", "", "A", FakeWeb(TASK, "phone", [], ".").see()))
        self.assertIsNone(day.misuse("set", "", "A", FakeWeb(TASK, "phone", [], ".").see()))  # setting a button presses it

    def test_a_tap_on_a_text_box_with_words_types_them(self):
        with mock.patch.object(day, "Web", FakeBox):
            outcome, run, feed = self.run_with([says("tap", "A", "Neha")])
        self.assertEqual((outcome, run["steps"], run["taps_typed"]), ("DONE", 1, 1))
        self.assertIn("type", next(e["line"] for e in feed if e.get("type") == "step"))

    def test_a_tap_on_a_dropdown_with_an_options_words_chooses_it(self):
        with mock.patch.object(day, "Web", FakeDrop):
            outcome, run, _ = self.run_with([says("tap", "A", "March")])
        self.assertEqual((outcome, run["steps"], run["taps_set"], run["taps_typed"]), ("DONE", 1, 1, 0))

    def test_a_dropdowns_own_name_or_choice_on_a_tap_is_just_a_tap(self):
        drop, buttons = FakeDrop(TASK, "phone", [], ".").see(), FakeWeb(TASK, "phone", [], ".").see()
        self.assertTrue(day.chosen_by_tap("tap", "March", "A", drop))
        self.assertFalse(day.chosen_by_tap("tap", "Month", "A", drop))    # its name
        self.assertFalse(day.chosen_by_tap("tap", "January", "A", drop))  # what it already shows
        self.assertFalse(day.chosen_by_tap("tap", "", "A", drop))
        self.assertFalse(day.chosen_by_tap("tap", "March", "B", buttons))  # not a drop-down
        self.assertFalse(day.typed_by_tap("tap", "March", "A", drop))      # a drop-down is never typed into

    def test_only_words_of_their_own_make_a_tap_typing(self):
        box, buttons = FakeBox(TASK, "phone", [], ".").see(), FakeWeb(TASK, "phone", [], ".").see()
        self.assertTrue(day.typed_by_tap("tap", "Neha", "A", box))
        self.assertFalse(day.typed_by_tap("tap", "your name", "A", box))  # the box's own label: just a tap
        self.assertFalse(day.typed_by_tap("tap", "", "A", box))
        self.assertFalse(day.typed_by_tap("type", "Neha", "A", box))  # already typing
        self.assertFalse(day.typed_by_tap("tap", "Save", "B", buttons))  # a button's words are its name

    def test_the_same_screen_again_and_again_makes_a_quitter_give_up(self):
        quitter = self.local("sunil", repeat_before_stuck=1)
        outcome, _, feed = self.run_with([says("tap", "A")], local=quitter)
        self.assertEqual(outcome, "GAVE UP")
        self.assertIn("STUCK", [e.get("kind") for e in feed])

    def test_patience_runs_out(self):
        outcome, run, _ = self.run_with([says("tap", "A"), says("tap", "A")], local=self.local(patience_steps=2, repeat_before_stuck=9))
        self.assertEqual((outcome, run["steps"]), ("GAVE UP", 2))

    def test_saying_done_is_not_being_done(self):
        outcome, _, _ = self.run_with([says("done")])
        self.assertEqual(outcome, "WRONG DONE")

    def test_two_stages_refuse_what_they_never_noticed(self):
        screen = FakeWeb(TASK, "phone", [], ".").see()
        self.assertIsNotNone(day.misuse("tap", "", "B", screen, noticed=["A"]))
        self.assertIsNone(day.misuse("tap", "", "A", screen, noticed=["A"]))

    @mock.patch.object(day.mind, "STYLES", True)
    def test_an_economic_local_chooses_among_the_first_things_down_the_screen(self):
        screen = {"items": [item("A", "Home", 40), item("B", "Help", 200), item("C", "Save", 300), item("D", "Menu", 20)]}
        economic, exhaustive = self.local("sunil"), self.local("neha")
        self.assertEqual((day.mind.style(economic), day.mind.style(exhaustive)), ("economic", "exhaustive"))
        self.assertEqual(day.mind.first_that_fit(["C", "B", "D"], screen, economic), ["D", "B"])
        self.assertEqual(day.mind.first_that_fit(["C", "B", "D"], screen, exhaustive), ["C", "B", "D"])
        self.assertEqual(day.mind.style(day.unlimited(economic)), "exhaustive")  # no limits: they read everything
        with mock.patch.object(day.mind, "STYLES", False):
            self.assertEqual(day.mind.style(economic), "exhaustive")

    @mock.patch.object(day.mind, "STYLES", True)
    def test_an_economic_local_moves_on_from_what_they_have_filled(self):
        name, email, button = item("A", "", 40), item("B", "", 100), item("C", "Create account", 300)
        for box in (name, email):
            box.update(role="text box", value="Sunil")
        self.assertEqual(day.mind.first_that_fit(["A", "B", "C"], {"items": [name, email, button]}, self.local("sunil")), ["C", "A"])

    def test_styles_are_on_unless_turned_off(self):
        # on by default since 16 Dec (study/validity.md section 9); LOCALS_STYLES=0 runs the town as before
        import importlib, os
        try:
            for value, want in ((None, True), ("0", False), ("1", True)):
                with mock.patch.dict(os.environ, {} if value is None else {"LOCALS_STYLES": value}):
                    if value is None:
                        os.environ.pop("LOCALS_STYLES", None)
                    self.assertEqual(importlib.reload(day.mind).STYLES, want)
        finally:
            importlib.reload(day.mind)

    @mock.patch.object(day.mind, "STYLES", True)
    def test_an_economic_local_takes_everything_in_when_looking_around(self):
        screen = FakeWeb(TASK, "phone", [], ".").see()
        screen["items"].append(item("C", "Help", 20))
        with mock.patch.object(FakeWeb, "see", return_value=screen), mock.patch.object(day.mind, "STAGES", 2), \
                mock.patch.object(day.mind, "notice", side_effect=[["B", "A", "C"], ["B", "A", "C"]]):
            outcome, run, _ = self.run_with([says("stuck"), says("tap", "B")], local=self.local("sunil", repeat_before_stuck=5))
        self.assertEqual((outcome, run["steps"]), ("DONE", 2))
        steps = [json.loads(l) for l in (self.out / "steps.jsonl").open(encoding="utf-8")]
        self.assertEqual((steps[0]["noticed"], steps[0]["looked_at"]), (["C", "A"], ["B", "A", "C"]))
        self.assertEqual(steps[1]["noticed"], ["B", "A", "C"])

    def test_two_stages_look_around_before_a_quitter_quits(self):
        quitter = self.local("sunil", repeat_before_stuck=5)
        with mock.patch.object(day.mind, "STAGES", 2), mock.patch.object(day.mind, "notice", side_effect=[["A"], ["A", "B"]]):
            outcome, run, feed = self.run_with([says("stuck"), says("tap", "B")], local=quitter)
        self.assertEqual((outcome, run["steps"]), ("DONE", 2))
        self.assertIn("look around", [e.get("line") for e in feed])

    def test_their_take_keeps_what_is_grounded_and_drops_a_verdict(self):
        reply = {"take": "It saved after one tap.", "remarks": [
            {"about": ["S1"], "kind": "unclear", "remark": "The heading \"Your form\" does not say what the form is for.", "cites": []},
            {"about": ["S2"], "kind": "error in my field", "remark": "The Settings screen violates the law.", "cites": []},
        ]}
        with mock.patch.object(expertise.mind, "chat", side_effect=[reply, {"take": "", "remarks": []}]):
            self.run_with([says("tap", "B")], take=True)
        t = json.loads((self.out / "take.json").read_text(encoding="utf-8"))
        self.assertEqual([r["about"] for r in t["remarks"]], [["S1"]])
        self.assertEqual(t["dropped"][0]["why"], "concludes a law is broken")

    def test_a_card_can_name_the_lens_their_take_is_read_through(self):
        reply = {"take": "Saved in one tap; I would call him.", "remarks": []}
        with mock.patch.object(expertise.mind, "chat", return_value=reply) as chat,                 mock.patch(f"{__name__}.TASK", replace(TASK, lens="hiring")):
            self.run_with([says("tap", "B")], take=True)
        t = json.loads((self.out / "take.json").read_text(encoding="utf-8"))
        self.assertEqual(t["field"], "hiring")
        self.assertIn("a task on a site", chat.call_args[0][0])

if __name__ == "__main__":
    unittest.main()
