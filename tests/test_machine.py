"""machine.pace reads every kept feed to estimate how long a new day will take.

On 11 Dec a day was cut off mid-write and left a feed whose last line was 230 NUL bytes. pace() met it with
json.loads, raised, and the window would not start. These tests build their own runs folder in a temporary
directory and never read the real runs/.
"""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from town import machine


def write_feed(folder, entries, tail=b""):
    folder.mkdir(parents=True)
    body = "".join(json.dumps(e) + "\r\n" for e in entries).encode("utf-8")
    (folder / "feed.jsonl").write_bytes(body + tail)


class PaceTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.runs = Path(self.tmp.name) / "runs"
        step = lambda secs: {"type": "step", "local": "neha", "secs": secs}
        write_feed(self.runs / "2026-01-01_000000" / "neha", [{"type": "day"}, step(4.0), step(6.0)])
        # What a power cut leaves: one good step, then the rest of the file's length as NUL bytes.
        write_feed(self.runs / "2026-01-02_000000" / "lata", [step(8.0)], tail=b"\0" * 230)

    def tearDown(self):
        self.tmp.cleanup()

    def test_a_corrupt_feed_is_skipped_with_a_warning(self):
        with self.assertWarnsRegex(RuntimeWarning, r"skipped 1 unreadable line in .*lata"):
            pace = machine.pace(self.runs)
        # The good lines of both feeds still count: three steps, two feeds.
        self.assertEqual(pace, {"secs_per_step": 6.0, "steps_per_task": 1.5, "measured": True})

    def test_half_a_line_and_bad_utf8_are_skipped_too(self):
        write_feed(self.runs / "2026-01-03_000000" / "sunil", [], tail=b'{"type": "step", "se\r\n\xff\xfe\r\n[1]\r\n')
        with self.assertWarnsRegex(RuntimeWarning, r"skipped 3 unreadable lines in .*sunil"):
            pace = machine.pace(self.runs)
        self.assertEqual(pace["secs_per_step"], 6.0)

    def test_the_default_is_runs_under_root(self):
        with mock.patch.object(machine, "ROOT", Path(self.tmp.name)), self.assertWarns(RuntimeWarning):
            self.assertTrue(machine.pace()["measured"])

    def test_no_feeds_gives_the_guess(self):
        self.assertEqual(machine.pace(Path(self.tmp.name) / "nothing"),
                         {"secs_per_step": 6.0, "steps_per_task": 6.0, "measured": False})


if __name__ == "__main__":
    unittest.main()
