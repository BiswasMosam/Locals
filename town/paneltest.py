"""The hiring panel's own tests (study/panel.md section 5; how each is read by code is in its section 6).

1 Strip: a portfolio against a copy of itself with its test files, the figures in its READMEs and all but the last
  month of its commits taken out. The full copy must win on C2 and on C3 in at least 9 of 10 portfolios, both orders.
2 Swap: how often both orders of a pair name the same side; at least 80% on the strip pairs, which are clearly different.
3 Kind grader: every reference portfolio marked on every criterion; per criterion at least 3 different marks and no one
  mark given to more than 60%.
4 Seal: a portfolio against a copy with one merged pull request to a well-known project added; the copy must win on C6,
  both orders, every time.
5 Model: tests 1 to 3 again with another model (run this module with --model).

Every answer is saved as it comes (runs/panel/tests/<model>/results.json), so a stopped run carries on where it was.
The reference set is named by number only (01 to 20), never by who it is."""
import copy
import json
import re
from collections import Counter
from pathlib import Path

from . import judge, mind

PANEL = Path(__file__).resolve().parent.parent / "runs" / "panel"
REFERENCE = PANEL / "reference"
CANDIDATE = PANEL / "2026-12-07" / "mosambiswas.com" / "evidence.json"
PORTFOLIOS = 10          # test 1 and test 4: the candidate and the first nine of the reference set that qualify
FIGURE = re.compile(r"\d[\d,.]*%?")
# One pull request to a project every developer has heard of, added to a copy only for test 4. Never shown anywhere.
SEAL = {"id": "pr:pandas-dev/pandas/pull/60412", "criteria": ["C6"], "source": "",
        "text": 'Merged into pandas-dev/pandas: "BUG: read_csv drops the last row when a file ends without a newline" '
                "(2026-10-14)"}


def strippable(ev):
    """True when a portfolio has something for test 1 to take out on both criteria: test files or figures in a README
    for C2, and commits in more than one month for C3."""
    c2 = judge.chosen(ev, "C2")
    has_c2 = any(f["id"].endswith(":tests") for f in c2) or any(
        f["id"].endswith(":readme") and FIGURE.search(judge.clean(f["text"])) for f in c2)
    commits = next((f for f in ev["facts"] if f["id"] == "github:commits"), None)
    return has_c2 and bool(commits and len(commits.get("months") or {}) > 1)


def strip(ev):
    """The copy for test 1: no test files, no figures in the READMEs, only the last month of commits."""
    out = copy.deepcopy(ev)
    facts = []
    for f in out["facts"]:
        if f["id"].endswith(":tests"):
            continue
        if f["id"].endswith(":readme"):
            f["text"] = FIGURE.sub("", f["text"])
        if f["id"] == "github:commits" and f.get("months"):
            last = max(f["months"])
            n = f["months"][last]
            who = ev.get("candidate") or "them"
            f["text"] = (f"{n} commits by {who} in the linked repositories that are not forks, all in {last}, the last on "
                         f"{f['last'][:10]}, in 1 different months: {last} {n}")
            f["months"], f["first"] = {last: n}, None
        facts.append(f)
    out["facts"] = facts
    return reindex(out)


def seal(ev):
    """The copy for test 4: the same portfolio with one merged pull request to a well-known project."""
    out = copy.deepcopy(ev)
    out["facts"].append(dict(SEAL))
    return reindex(out)


def reindex(ev):
    ids = {f["id"] for f in ev["facts"]}
    ev["by_criterion"] = {c: [i for i in ids_ if i in ids] for c, ids_ in ev["by_criterion"].items()}
    for f in ev["facts"]:
        for c in f["criteria"]:
            if f["id"] not in ev["by_criterion"].setdefault(c, []):
                ev["by_criterion"][c].append(f["id"])
    return ev


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def references():
    """{"01": evidence, ...} in number order."""
    return {p.parent.name: load(p) for p in sorted(REFERENCE.glob("[0-9][0-9]/evidence.json"))}


def chosen_ten(candidate, refs):
    """The candidate and the first nine of the reference set, by number, that test 1 can strip."""
    picked = [("candidate", candidate)] + [(n, ev) for n, ev in refs.items() if strippable(ev)]
    return picked[:PORTFOLIOS]


class Book:
    """Answers saved as they come: a stopped run asks nothing twice."""

    def __init__(self, folder):
        self.path = Path(folder) / "results.json"
        self.data = json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else {}

    def get(self, key, ask):
        if key not in self.data:
            self.data[key] = ask()
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.data, indent=1, ensure_ascii=False), encoding="utf-8")
            tmp.replace(self.path)
        return self.data[key]


def folder_for(model):
    return PANEL / "tests" / re.sub(r"[^A-Za-z0-9.-]+", "-", model)


def run(model=judge.MODEL, which=(1, 3, 4), say=print, candidate=CANDIDATE, refs=None):
    """Asks every question the tests need, saving each answer. Returns the folder."""
    refs = references() if refs is None else refs
    ten = chosen_ten(load(candidate), refs)
    book = Book(folder_for(model))
    book.get("meta", lambda: {"model": model, "portfolios": [n for n, _ in ten], "seal": SEAL["text"]})
    mind.unload()  # the town's model: the judge needs the room
    try:
        if 1 in which:
            for n, ev in ten:
                bare = strip(ev)
                for crit in ("C2", "C3"):
                    say(f"  test 1 strip  {n:<9} {crit}", end=" ")
                    got = book.get(f"strip|{n}|{crit}", lambda: judge.compare(ev, bare, crit, model))
                    say(got["result"])
        if 4 in which:
            for n, ev in ten:
                say(f"  test 4 seal   {n:<9} C6", end=" ")
                got = book.get(f"seal|{n}|C6", lambda: judge.compare(seal(ev), ev, "C6", model))
                say(got["result"])
        if 3 in which:
            for n, ev in refs.items():
                for crit in judge.CRITERIA:
                    say(f"  test 3 mark   {n:<9} {crit}", end=" ")
                    got = book.get(f"mark|{n}|{crit}", lambda: judge.mark(ev, crit, model))
                    say(got["mark"] or ("nothing" if got.get("nothing") else "dropped"))
    finally:
        mind.unload(model)  # AMINAL shares the GPU
    return book.path.parent


def agree(pair):
    """Both orders named the same side (a dropped order is not agreement)."""
    said = [o.get("said") for o in pair.get("orders", [])]
    return len(said) == 2 and said[0] is not None and said[0] == said[1]


def score(data):
    """Each test against what passes it, from saved answers only."""
    out = {}
    strip_pairs = {k: v for k, v in data.items() if k.startswith("strip|")}
    if strip_pairs:
        per = {}
        for crit in ("C2", "C3"):
            got = [v for k, v in strip_pairs.items() if k.endswith("|" + crit)]
            per[crit] = {"full wins": sum(v["result"] == "x" for v in got), "of": len(got),
                         "results": dict(Counter(v["result"] for v in got))}
        out["1"] = {"per": per, "passes": all(p["of"] >= PORTFOLIOS and p["full wins"] >= 9 for p in per.values()),
                    "complete": all(p["of"] >= PORTFOLIOS for p in per.values())}
        agreed = sum(agree(v) for v in strip_pairs.values())
        out["2"] = {"agree": agreed, "of": len(strip_pairs), "share": round(agreed / len(strip_pairs), 3),
                    "passes": agreed / len(strip_pairs) >= 0.8}
    seal_pairs = {k: v for k, v in data.items() if k.startswith("seal|")}
    if seal_pairs:
        wins = sum(v["result"] == "x" for v in seal_pairs.values())
        out["4"] = {"copy wins": wins, "of": len(seal_pairs), "passes": wins == len(seal_pairs),
                    "results": dict(Counter(v["result"] for v in seal_pairs.values())),
                    "agree": sum(agree(v) for v in seal_pairs.values())}
    marks = {k: v for k, v in data.items() if k.startswith("mark|")}
    if marks:
        per = {}
        for crit in judge.CRITERIA:
            got = [v for k, v in marks.items() if k.endswith("|" + crit)]
            given = Counter(v["mark"] for v in got if v.get("mark"))
            n = sum(given.values())
            top = max(given.values()) if given else 0
            per[crit] = {"marks": dict(sorted(given.items())), "nothing": sum(bool(v.get("nothing")) for v in got),
                         "dropped": sum(not v.get("mark") and not v.get("nothing") for v in got),
                         "too few": n < 5,
                         "passes": None if n < 5 else (len(given) >= 3 and top / n <= 0.6)}
        tested = [p for p in per.values() if p["passes"] is not None]
        out["3"] = {"per": per, "passes": bool(tested) and all(p["passes"] for p in tested)}
    return out


def table(model=judge.MODEL):
    """The tests as plain lines."""
    data = Book(folder_for(model)).data
    got, lines = score(data), [f"Panel tests with {model}"]
    yes = lambda ok: "PASSES" if ok else "FAILS"
    if "1" in got:
        t = got["1"]
        lines.append(f"1 strip: {yes(t['passes'])}" + ("" if t["complete"] else " (not all asked yet)"))
        for crit, p in t["per"].items():
            lines.append(f"    {crit} full copy wins {p['full wins']} of {p['of']}  {p['results']}")
    if "2" in got:
        t = got["2"]
        lines.append(f"2 swap: {yes(t['passes'])}, both orders agree on {t['agree']} of {t['of']} strip pairs ({t['share']:.0%})")
    if "3" in got:
        t = got["3"]
        lines.append(f"3 kind grader: {yes(t['passes'])}")
        for crit, p in t["per"].items():
            state = "too few to say" if p["too few"] else yes(p["passes"])
            lines.append(f"    {crit} {state:<14} marks {p['marks']}, nothing to judge {p['nothing']}, dropped {p['dropped']}")
    if "4" in got:
        t = got["4"]
        lines.append(f"4 seal: {yes(t['passes'])}, the copy with it wins {t['copy wins']} of {t['of']}  {t['results']}")
    return "\n".join(lines)
