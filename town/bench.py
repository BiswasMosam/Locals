"""The bench: published usability experiments rebuilt as page pairs, run by the locals and scored against people.

What each experiment is, the people's numbers, the predictions and how a pair is scored are frozen in
study/replications.md (sections 1 to 5), and for the second eight in study/replications-2.md. This file runs them and
reads the results back:

    run(...)    every experiment, both versions, the chosen locals and seeds, in a shuffled order, into
                runs/bench/<name>/<arm>/. Resumable: a finished run is kept, anything stopped or half done is run again.
    score(...)  the table, read only from the run folders' observed.json (the pages' own record) and run.json.
    trust(...)  the first full run of each part, for the Report page: "goes the way people do on N of 16". A part
                once run has been seen, so a later run of it stands beside the first and never replaces it.

Bench runs never enter the town's counts (runs/bench/, like runs/ablation/); the Report page shows trust() apart."""
import json
import random
import shutil
import subprocess
import tomllib
import urllib.request
from dataclasses import replace
from datetime import date
from pathlib import Path

from . import mind, people, tasks
from .people import ROOT

BENCH = ROOT / "runs" / "bench"
# As themselves; the same person with no limits; the plain model, nobody playing it, in one stage; and the person with no
# limits in one stage, which tells the person apart from the two stages (the plain model differs from no-limits in both).
ARMS = ("themselves", "no-limits", "no-person", "one-stage")
ONE_STAGE = ("no-person", "one-stage")

# The experiments whose pages do a few trials per run and rotate through the rest across runs (study/replications.md
# section 6): how many positions there are in all, and how many one run does.
ROTATE = {"tap-size": (10, 6), "date-format": (5, 2), "date-calendar": (5, 2), "hint-inside": (5, 2),
          # the second eight do one question a run, out of four (in running-total, the order of the boxes)
          **{e: (4, 1) for e in ("ballot", "grouped-results", "running-total", "short-text", "menu-depth", "layered", "whole-tree")}}

# The people's difference for each primary measure, in points, signed so the people's result is positive
# (study/replications.md section 3; for hint-inside simply B minus A). Worked from the numbers quoted there.
PEOPLE = {
    "nav-laptop": 48 - 27,                  # used the navigation, visible against hidden
    "nav-phone": 86 - 57,                   # combined against hidden
    "tap-size": 29.9 - 2.8,                 # missed at 3.8 mm against 9.6 mm
    "date-format": 22.3 - 0,                # wrong format, text box against drop-downs
    "date-calendar": 18.3 - 2.1,            # wrong date, calendar against drop-downs
    "hint-inside": 25.7 - 22.3,             # wrong format, hint inside against beside (no difference)
    "rules-first": 100 * (24 / 33 - 9 / 32),  # first try success, rules stated against not
    "error-place": 100 * (14 / 32 - 0 / 33),  # sent again unchanged, top of form against beside the field
    # study/replications-2.md section 3
    "ballot": 13.1 - 0.2,                   # contests left blank, picked from a main page against led through
    "grouped-results": 100 * (95.8 / 70.3 - 1),  # more time with one list than with groups
    "warning-stop": 100 * (9 / 10 - 9 / 20),  # gave their details, small note against a page that stops you
    "running-total": 93.1 - 84.8,           # first answers that add up, with the total against without
    "short-text": 100 * (359 / 209 - 1),    # more time on the full page than on half the words
    "menu-depth": 93 - 80,                  # answers found, two levels against four, names that mean nothing
    "layered": 16,                          # right answers, full text against summary: about 95 and 79, worked out there
    "whole-tree": 100 * (65.8 / 41.1 - 1),  # more time with the whole tree than a level at a time
}

# What the primary measure counts. B is the version people did worse with; for hint-inside the difference is simply B minus A.
MEASURE = {
    "nav-laptop": "runs that used the navigation",
    "nav-phone": "runs that used the navigation",
    "tap-size": "taps that missed the x",
    "date-format": "dates in the wrong format",
    "date-calendar": "wrong dates (calendar dates only in B)",
    "hint-inside": "dates in the wrong format",
    "rules-first": "runs that got through at the first try",
    "error-place": "runs that sent the form again unchanged after an error",
    "ballot": "contests left blank on recorded ballots",
    "grouped-results": "steps to the right page",
    "warning-stop": "runs that sent a sign-in to the fake page",
    "running-total": "first answers sent that add up to 100",
    "short-text": "steps to the right answer",
    "menu-depth": "runs that found the product",
    "layered": "runs that answered right",
    "whole-tree": "steps to the right industry",
}
# The studies that timed people: the difference is how many percent more steps B takes than A, and a run that does not
# get there counts as that local's full patience (study/replications-2.md section 2).
TIMED = {"grouped-results", "short-text", "whole-tree"}
# Measures where higher is better, so "worse minus better" is better's value minus worse's.
HIGHER_IS_BETTER = {"nav-laptop", "nav-phone", "rules-first", "running-total", "menu-depth", "layered"}


def cards():
    """{experiment: half} for every card in tasks/bench/."""
    out = {}
    for path in sorted((ROOT / "tasks" / "bench").glob("*.toml")):
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        out[data["experiment"]] = data["half"]
    return out


def family(local):
    """One of the nine job families, as the window groups them (town/records.py)."""
    from .records import family as of
    return of(local.profile)


def draw(per_family, seed):
    """per_family locals from each job family, drawn by seed."""
    rng, by = random.Random(seed), {}
    for l in people.everyone():
        by.setdefault(family(l), []).append(l)
    return [l for f in sorted(by) for l in sorted(rng.sample(by[f], min(per_family, len(by[f]))), key=lambda l: l.number)]


def nobody(local):
    """The plain model: no person (no name, job, situation or habits) and no limits. Kept under the local's id so a
    run pairs with the same local's other arms; mind.system_prompt leaves out everything about a person."""
    from . import day  # here, not at the top: the window reads trust() and never loads the browser driver
    plain = day.unlimited(local)
    return replace(plain, name="", age=0, job="", situation={}, habits={"when_stuck": "workaround", "reads": "", "words": []})


def person(arm, local):
    from . import day
    return {"themselves": local, "no-limits": day.unlimited(local), "no-person": nobody(local),
            "one-stage": day.unlimited(local)}[arm]


def patience(arm, lid):
    """How many steps this local has in this arm."""
    local = people.load(lid)
    return (local if arm == "themselves" else person(arm, local)).limits.patience_steps


def plan(experiments, who, seeds, order_seed):
    """Every run, A and B for each local and seed, shuffled. A run's start (?from=) is the same in A and B and turns
    through all the positions across the locals and seeds, so every trial and date is used about as often."""
    runs = []
    pairs = [(l.id, s) for l in who for s in seeds]
    for exp in experiments:
        total, per = ROTATE.get(exp, (0, 0))
        for k, (lid, s) in enumerate(pairs):
            start = (k * per) % total + 1 if total else None
            for v in ("a", "b"):
                runs.append({"exp": exp, "version": v, "local": lid, "seed": s, "start": start})
    random.Random(order_seed).shuffle(runs)
    return runs


def where(folder, r):
    return folder / f"{r['exp']}-{r['version']}" / f"{r['local']}-s{r['seed']}"


def finished(out):
    """A run counts once it has a run.json that did not end STOPPED; anything else is run again from the start."""
    try:
        return json.loads((out / "run.json").read_text(encoding="utf-8"))["outcome"] != "STOPPED"
    except (OSError, ValueError, KeyError):
        return False


def task_for(r):
    task = tasks.load(f"bench/{r['exp']}:{r['version']}")
    if not r["start"]:
        return task
    story = task.story.replace("{turn}", task.turns[(r["start"] - 1) % len(task.turns)]) if task.turns else task.story
    return replace(task, url=f"{task.url}?from={r['start']}", story=story)


def made_with():
    """What a run was made with that its plan cannot say: Ollama's version (it once updated itself between runs) and
    this code's commit, with "+" when files were changed since. None where there is no Ollama or no git."""
    def ask(*args):
        return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, timeout=10, check=True).stdout.strip()
    try:
        commit = ask("rev-parse", "--short", "HEAD") + ("+" if ask("status", "--porcelain", "--untracked-files=no") else "")
    except (OSError, subprocess.SubprocessError):
        commit = None
    try:
        with urllib.request.urlopen(f"{mind.OLLAMA}/api/version", timeout=3) as reply:
            ollama = json.load(reply)["version"]
    except (OSError, ValueError, KeyError):
        ollama = None
    return {"ollama": ollama, "commit": commit}


def run(name, arm, experiments, who, seeds, order_seed=0, stop=None, say=print):
    """Runs everything in the plan not yet finished. The plan is written first and reused on resume, so a stopped
    bench carries on in the same order with the same locals."""
    from . import day
    if arm not in ARMS:
        raise ValueError(f"arm is one of {', '.join(ARMS)}")
    folder = BENCH / name / arm
    folder.mkdir(parents=True, exist_ok=True)
    plan_file = folder / "plan.json"
    if plan_file.exists():
        meta = json.loads(plan_file.read_text(encoding="utf-8"))
        asked = {"experiments": list(experiments), "locals": [l.id for l in who], "seeds": list(seeds)}
        if {k: meta[k] for k in asked} != asked:
            say(f"  {plan_file.relative_to(ROOT)} already holds a plan; carrying on with it, not the one asked for now.")
    else:
        meta = {"arm": arm, "model": mind.MODEL, "stages": 1 if arm in ONE_STAGE else mind.STAGES, "styles": mind.STYLES,
                "experiments": list(experiments), "locals": [l.id for l in who], "seeds": list(seeds),
                "order_seed": order_seed, "written": date.today().isoformat(),
                "made_with": [], "runs": plan(experiments, who, seeds, order_seed)}
    now = made_with()
    if meta.setdefault("made_with", [])[-1:] != [now]:  # a second entry means something changed between two sittings
        if meta["made_with"]:
            say(f"  CHANGED since this plan's last sitting: {meta['made_with'][-1]} then, {now} now.")
        meta["made_with"].append(now)
        plan_file.write_text(json.dumps(meta, indent=1), encoding="utf-8")
    everyone = {l.id: l for l in people.everyone()}
    todo = [r for r in meta["runs"] if not finished(where(folder, r))]
    say(f"BENCH · {arm} · {len(meta['runs']) - len(todo)} of {len(meta['runs'])} runs already done · {mind.MODEL}")
    stages = mind.STAGES
    if arm in ONE_STAGE:
        mind.STAGES = 1  # the whole screen at once
    try:
        for n, r in enumerate(todo, 1):
            if stop is not None and stop.is_set():
                break
            out = where(folder, r)
            if out.exists():
                shutil.rmtree(out)  # a run stopped halfway is run again from the start
            say(f"\n[{n}/{len(todo)}] {r['exp']} {r['version'].upper()} · {r['local']} · seed {r['seed']}"
                + (f" · from {r['start']}" if r["start"] else ""))
            try:
                outcome = day.run(person(arm, everyone[r["local"]]), task_for(r), out, seed=r["seed"], stop=stop, take=False)
            except Exception as e:
                out.mkdir(parents=True, exist_ok=True)
                (out / "error.txt").write_text(f"{type(e).__name__}: {e}", encoding="utf-8")
                say(f"  ERROR {type(e).__name__}: {e}"[:200])
                continue
            say(f"  {outcome}")
    finally:
        mind.STAGES = stages
    return folder


# ---- scoring ------------------------------------------------------------------------------------------------------

def records(out):
    observed = json.loads((out / "observed.json").read_text(encoding="utf-8")) if (out / "observed.json").exists() else {}
    return observed.get("bench", [])


def counts(exp, version, rec, result):
    """What one run adds to a local's tally for its primary measure, as (hits, out of); and the secondary as a list of
    numbers to average. Out of 0 means the run says nothing about the measure (a run that never reached it)."""
    kinds = lambda k: [x for x in rec if x["kind"] == k]
    steps = result.get("steps", 0)
    done = result.get("outcome") == "DONE"
    if exp.startswith("nav"):
        return (int(any(kinds("nav"))), 1), [steps] if done else []
    if exp == "tap-size":
        taps = kinds("tap")
        return (sum(not t["ok"] for t in taps), len(taps)), [steps / len(taps)] if taps else []
    if exp in ("date-format", "hint-inside"):
        entries = kinds("entry")
        # Dates entered, as section 3 says: Next on an empty box is no date, and tally() counts it apart (section 6, day 6)
        dated = [e for e in entries if e["value"].strip()]
        return (sum(e["wrong_format"] for e in dated), len(dated)), [steps / len(entries)] if entries else []
    if exp == "date-calendar":
        entries = kinds("entry")
        counted = [e for e in entries if e["calendar"]] if version == "b" else entries
        return (sum(e["wrong_date"] for e in counted), len(counted)), [100 * (not kinds("calendar-open"))] if version == "b" else []
    if exp == "rules-first":
        sends = kinds("submit")
        first_error = next((s for s in sends if not s["ok"]), None)
        rule_first = int(bool(first_error and first_error["rule_errors"]))
        return (int(bool(sends) and sends[0]["ok"]), 1), [100 * rule_first]
    if exp == "error-place":
        sends = kinds("submit")
        k = next((i for i, s in enumerate(sends) if not s["ok"]), None)
        if k is None:
            return (0, 0), [len(sends)] if done else []
        unchanged = int(k + 1 < len(sends) and sends[k + 1]["values"] == sends[k]["values"])
        return (unchanged, 1), [len(sends)] if done else []
    if exp == "ballot":
        cast = next(iter(kinds("recorded")), None)
        return (cast["blank"], cast["of"]) if cast else (0, 0), [100 * (cast is None)]
    if exp == "warning-stop":
        sent = any(len(s["given"]) == 2 for s in kinds("submit"))
        return (int(sent), 1), [100 * bool(kinds("left"))] if version == "a" else []
    if exp == "running-total":
        sends = kinds("submit")
        return (int(sends[0]["ok"]), 1) if sends else (0, 0), [steps] if done else []
    if exp in ("grouped-results", "short-text", "menu-depth", "layered", "whole-tree"):
        last = {"grouped-results": "opened", "menu-depth": "product", "whole-tree": "industry"}.get(exp, "answer")
        right = any(x["ok"] for x in kinds(last))
        second = [100 * right]
        if exp == "menu-depth":
            second = [steps - {"a": 2, "b": 4}[version]] if right else []
        elif exp == "layered":
            second = [100 * bool(kinds("full"))] if version == "b" else []
        elif exp == "whole-tree":
            second = [sum(not c["on"] or bool(c.get("closed")) for c in kinds("choice"))]
        return (int(right), 1), second
    raise ValueError(f"No measure for {exp}")


SECONDARY = {
    "nav-laptop": "steps to finish (finished runs)",
    "nav-phone": "steps to finish (finished runs)",
    "tap-size": "steps per trial",
    "date-format": "steps per date",
    "hint-inside": "steps per date",
    "date-calendar": "% of runs that never opened the calendar (B only; people 28)",
    "rules-first": "% of runs whose first error broke a format rule",
    "error-place": "submissions (finished runs)",
    "ballot": "% of ballots never recorded (people 6.3 and 12.5)",
    "grouped-results": "% who reached it",
    "warning-stop": "% who left by the warning's own button (A only)",
    "running-total": "steps to finish (finished runs)",
    "short-text": "% who answered right",
    "menu-depth": "steps past the shortest way (runs that found it)",
    "layered": "% who opened the full policy (B only)",
    "whole-tree": "clicks off the path",
}


def arm_of(folder):
    try:
        return json.loads((folder / "plan.json").read_text(encoding="utf-8"))["arm"]
    except (OSError, ValueError, KeyError):
        return "themselves"


def tally(folder, exp):
    """{version: {local: {"hits", "of", "second": [...], "steps": [...], "runs", "outcomes": {...}, "model": n}}} from the
    run folders. In a timed experiment hits are the runs that got there, and steps what each run counts as."""
    out, arm = {}, arm_of(folder) if exp in TIMED else None
    for v in ("a", "b"):
        per = out.setdefault(v, {})
        base = folder / f"{exp}-{v}"
        for run_dir in sorted(base.glob("*-s*")) if base.exists() else []:
            if not finished(run_dir):
                continue
            result = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
            rec = records(run_dir)
            (hits, of), second = counts(exp, v, rec, result)
            lid = run_dir.name.rsplit("-s", 1)[0]
            t = per.setdefault(lid, {"hits": 0, "of": 0, "second": [], "steps": [], "runs": 0, "outcomes": {}, "model": 0, "empty": 0})
            t["empty"] += sum(1 for x in rec if x["kind"] == "entry" and not str(x.get("value", "")).strip())
            t["hits"] += hits
            t["of"] += of
            t["second"] += second
            if exp in TIMED:
                t["steps"].append(result["steps"] if hits else patience(arm, lid))
            t["runs"] += 1
            t["outcomes"][result["outcome"]] = t["outcomes"].get(result["outcome"], 0) + 1
            t["model"] += bool(result.get("unfixed"))
    return out


def rate(t):
    return 100 * t["hits"] / t["of"] if t and t["of"] else None


def mean(xs):
    return sum(xs) / len(xs) if xs else None


def more(pairs):
    """How many percent more steps B takes than A, over all the locals: [(mean steps on A, on B), ...]."""
    return 100 * (sum(b for _, b in pairs) / sum(a for a, _ in pairs) - 1) if pairs else None


def interval(diffs, resamples=2000, seed=0, of=mean):
    """95% percentile bootstrap of the mean (or of another sum over locals), resampling locals (study/replications.md section 2)."""
    if not diffs:
        return None, None
    rng = random.Random(seed)
    means = sorted(of([rng.choice(diffs) for _ in diffs]) for _ in range(resamples))
    return means[int(0.025 * resamples)], means[int(0.975 * resamples) - 1]


def verdict(exp, low, high):
    if low is None:
        return "no data"
    if exp == "hint-inside":
        return "agrees" if -10 <= low and high <= 10 else "undecided"
    if low > 0:
        return "same way"
    if high < 0:
        return "wrong way"
    return "no difference"


def pair(exp, t):
    """The paired difference per local, signed so the people's result is positive, and its summary."""
    a, b = t["a"], t["b"]
    if exp in TIMED:
        both = [(mean(a[lid]["steps"]), mean(b[lid]["steps"])) for lid in sorted(set(a) & set(b))]
        return summary(exp, len(both), more(both), *interval(both, of=more))
    diffs = []
    for lid in sorted(set(a) & set(b)):
        ra, rb = rate(a[lid]), rate(b[lid])
        if ra is None or rb is None:
            continue
        d = rb - ra  # B minus A; for every experiment but hint-inside, B is the version people did worse with
        diffs.append(-d if exp in HIGHER_IS_BETTER else d)
    return summary(exp, len(diffs), mean(diffs), *interval(diffs))


def summary(exp, n, difference, low, high):
    return {"locals": n, "difference": difference, "low": low, "high": high, "verdict": verdict(exp, low, high),
            "people": PEOPLE[exp], "about_as_much": low is not None and low <= PEOPLE[exp] <= high}


def score(folder):
    """Every experiment with runs in this arm's folder: the table's rows, also written to score.json."""
    rows = []
    halves = cards()
    for exp in halves:
        if not any((folder / f"{exp}-{v}").exists() for v in ("a", "b")):
            continue
        t = tally(folder, exp)
        side = {}
        for v in ("a", "b"):
            locs = t[v].values()
            hits, of = sum(x["hits"] for x in locs), sum(x["of"] for x in locs)
            outcomes = {}
            for x in locs:
                for k, n in x["outcomes"].items():
                    outcomes[k] = outcomes.get(k, 0) + n
            side[v] = {"runs": sum(x["runs"] for x in locs), "rate": 100 * hits / of if of else None, "of": of,
                       "second": mean([s for x in locs for s in x["second"]]), "outcomes": outcomes,
                       "model": sum(x["model"] for x in locs), "empty": sum(x["empty"] for x in locs)}
            if exp in TIMED:
                side[v]["steps"] = mean([s for x in locs for s in x["steps"]])
        rows.append({"exp": exp, "half": halves[exp], "measure": MEASURE[exp], "secondary": SECONDARY[exp],
                     "a": side["a"], "b": side["b"], **pair(exp, t)})
    (folder / "score.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    return rows


def fmt(x, unit="%"):
    return "-" if x is None else f"{x:.0f}{unit}" if unit == "%" else f"{x:.1f}"


def table(rows, arm):
    lines = [f"BENCH · {arm}", ""]
    for r in rows:
        a, b = r["a"], r["b"]
        lines.append(f"{r['exp']} ({r['half']}) · {r['measure']}")
        timed = r["exp"] in TIMED
        sides = (f"A {fmt(a['steps'], '')}   B {fmt(b['steps'], '')}" if timed else
                 f"A {fmt(a['rate'])} of {a['of']}   B {fmt(b['rate'])} of {b['of']}")
        lines.append(f"  {sides}   ({a['runs']} + {b['runs']} runs, {r['locals']} locals paired)")
        d = r["difference"]
        if d is None:
            lines.append("  difference: no data")
        else:
            lines.append(f"  difference {d:+.1f} {'% more steps' if timed else 'points'}, 95% {r['low']:+.1f} to {r['high']:+.1f} · people {r['people']:+.1f} · "
                         f"{r['verdict'].upper()}" + (" · about as much" if r["about_as_much"] else ""))
        lines.append(f"  {r['secondary']}: A {fmt(a['second'], '')}   B {fmt(b['second'], '')}")
        if a["empty"] or b["empty"]:
            lines.append(f"  Next on an empty box, no date entered (left out above): A {a['empty']}   B {b['empty']}")
        ends = lambda s: ", ".join(f"{n} {k.lower()}" for k, n in sorted(s["outcomes"].items()))
        lines.append(f"  ends A: {ends(a)}   B: {ends(b)}"
                     + (f" · a model mistake cost a step in {a['model'] + b['model']} runs" if a["model"] + b["model"] else ""))
        lines.append("")
    went = [r for r in rows if r["verdict"] in ("same way", "agrees")]
    lines.append(f"Goes the way people do on {len(went)} of {len(rows)}.")
    if len(rows) == 8 and {r["half"] for r in rows} == {SECOND}:
        lines.append('To beat (study/replications-2.md section 4): betting on the usual advice gets 6 of 8, "no difference" 0 of 8.')
    return "\n".join(lines)


# ---- the trust score: the first full run of each part, as the Report page shows it ----------------------------------

GOES = ("same way", "agrees")
HALVES = ("build", "held out")  # the first eight, as the cards in tasks/bench/ name them
SECOND = "second eight"         # the eight of study/replications-2.md, all held out
PARTS = HALVES + (SECOND,)     # what the Report page counts, in this order
NAMES = {  # section 3 of study/replications.md and of study/replications-2.md, in a few words
    "nav-laptop": "Hidden menu, on a laptop",
    "nav-phone": "Hidden menu, on a phone",
    "tap-size": "Small tap targets",
    "date-format": "A date typed in one box",
    "date-calendar": "A date from a calendar",
    "hint-inside": "The format hint inside the box",
    "rules-first": "Rules shown before typing",
    "error-place": "Errors at the top of the form",
    "ballot": "Ballot filled in any order",
    "grouped-results": "Results in one long list",
    "warning-stop": "A warning as a small note",
    "running-total": "No running total",
    "short-text": "Twice the words",
    "menu-depth": "Four narrow menu levels",
    "layered": "A summary that links to the policy",
    "whole-tree": "The whole menu kept in view",
}
# What is known about a kept run that its own numbers cannot show, said beside its score. The score stands as run.
KNOWN = {
    ("heldout-2026-12", "date-calendar"): "Until 9 Dec the driver read a drop-down by every option in it, so no date "
                                          "was picked from the calendar. Rerun apart on 16 Dec, as seen: still no data, "
                                          "most locals do not take the drop-downs for a place to enter a date.",
    ("heldout-2026-12", "date-format"): "Its drop-down dates were read the same broken way. Rerun apart on 16 Dec, as "
                                        "seen: still no difference.",
    ("full-2026-12", "tap-size"): "Run before 9 Dec, when a small target slipped too little. Since then slips follow "
                                  "the measured curve: on the same locals +21, about as much as people. The curve "
                                  "comes from this experiment's own study, so that checks the wiring only.",
    ("second-2026-12", "ballot"): "On five locals only: few recorded a ballot on the easier page. On the harder one most "
                                  "recorded it too soon, with nothing chosen. People recorded theirs too soon as well, "
                                  "but only 8 of 32.",
    ("second-2026-12", "layered"): "On the line: 65 of 100 other draws of the interval would have said same way.",
    ("second-2026-12", "running-total"): "Measured the engine, not the total: most locals were left only two things "
                                          "at a time on a form of five boxes.",
}


def whole(meta, halves, families):
    """The parts a plan ran in full: every experiment of the part, as themselves, with locals from every family."""
    if meta.get("arm") != "themselves" or {families.get(l) for l in meta.get("locals", [])} != set(families.values()):
        return []
    ran = set(meta.get("experiments", []))
    return [h for h in PARTS if (need := {e for e, x in halves.items() if x == h}) and need <= ran]


def scored(folder):
    """score() of a folder, from its score.json when that is newer than every run in it and than this file."""
    saved = folder / "score.json"
    newest = max([p.stat().st_mtime for p in folder.glob("*/*/run.json")] + [Path(__file__).stat().st_mtime])
    if saved.exists() and saved.stat().st_mtime >= newest:
        return json.loads(saved.read_text(encoding="utf-8"))
    return score(folder)


# Folders run to test one change against the town without it (day 10's two styles runs): whole by plan, but never the
# town's answer on the Report page.
CHECKS = ("check-", "day10-")


def trust(bench_dir=None):
    """The bench's answer to "do the locals stumble where people do?": per part, the first run that ran it whole as
    themselves, every experiment with its verdict, the town's difference against the people's, and what is known about
    it. None when no part has been run whole. A later run never counts: its experiments had been seen by then. Pilots
    and checks (a few locals, or a few experiments) never count, and neither does a run by another model than the
    town's."""
    plans = sorted(Path(bench_dir or BENCH).glob("*/themselves/plan.json"))
    if not plans:
        return None
    halves = cards()
    families = {l.id: family(l) for l in people.everyone()}
    best = {}
    for plan_file in plans:
        if plan_file.parent.parent.name.startswith(CHECKS):
            continue
        meta = json.loads(plan_file.read_text(encoding="utf-8"))
        if meta.get("model", mind.MODEL) != mind.MODEL:  # another model's run says nothing about this town
            continue
        for h in whole(meta, halves, families):
            key = (meta.get("written", ""), plan_file.parent.parent.name)
            if h not in best or key < best[h][0]:
                best[h] = (key, plan_file.parent)
    if not best:
        return None
    out = {"halves": {}, "went": 0, "of": 0}
    for h in PARTS:
        if h not in best:
            continue
        (written, name), folder = best[h]
        rows = [r for r in scored(folder) if r["half"] == h]
        rows = [{"exp": r["exp"], "name": NAMES.get(r["exp"], r["exp"]), "verdict": r["verdict"],
                 "goes": r["verdict"] in GOES, "town": r["difference"], "low": r["low"], "high": r["high"],
                 "people": r["people"], "about_as_much": r["about_as_much"], "locals": r["locals"],
                 "percent": r["exp"] in TIMED,  # more steps, in percent; the rest are points
                 "known": KNOWN.get((name, r["exp"]), "")} for r in rows]
        went = sum(r["goes"] for r in rows)
        out["halves"][h] = {"folder": name, "written": written, "went": went, "of": len(rows), "rows": rows}
        out["went"] += went
        out["of"] += len(rows)
    return out
