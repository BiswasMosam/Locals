"""Where a candidate stands against the reference set, counted by code with no model (study/panel.md section 6, P6).

The panel failed its own tests 1 and 3 on 9 December, so it shows no verdict (section 5). What it can still show is
what it measured: a few counts read from the facts in each evidence.json, and how many of the twenty have more, fewer
or the same. A count is not a mark: more test files is not better work, it is only more test files."""

import json
import re
from pathlib import Path
from statistics import median

from .judge import theirs
from .people import ROOT

REFERENCE = ROOT / "runs" / "panel" / "reference"

# (key, criterion, what is counted). Tests and CI count only in repositories the candidate committed to, as the
# judge reads them (study/panel.md section 6, P3).
MEASURES = [
    ("own", "C4", "repositories of their own, linked from the site"),
    ("commits", "C3", "their commits in the linked repositories that are not forks"),
    ("months", "C3", "different months with a commit"),
    ("tests", "C2", "test files, in repositories they committed to"),
    ("ci", "C2", "repositories whose last CI run passed"),
    ("demos", "C2", "live demos that answer"),
    ("prs", "C6", "pull requests merged into other people's repositories"),
]


def measures(ev):
    """The counts, read from the facts alone."""
    facts, mine = ev["facts"], theirs(ev)
    one = lambda fid: next((f for f in facts if f["id"] == fid), None)
    repo = lambda f, kind: (re.match(rf"repo:(.+):{kind}$", f["id"]) or [None, None])[1]
    owned, commits = one("github:owned"), one("github:commits")
    return {
        "own": len(owned["owned"]) if owned else 0,
        "commits": sum(commits["months"].values()) if commits else 0,
        "months": len(commits["months"]) if commits else 0,
        "tests": sum(f.get("count", 0) for f in facts if repo(f, "tests") in mine),
        "ci": sum(1 for f in facts if repo(f, "ci") in mine and f.get("conclusion") == "success"),
        "demos": sum(1 for f in facts if f["id"].startswith("demo:") and f.get("answers")),
        "prs": sum(1 for f in facts if f["id"].startswith("pr:")),
    }


def against(ev, others):
    """For each count: the candidate's, how many of the others have more, fewer and the same, and their median."""
    me, them = measures(ev), [measures(o) for o in others]
    out = []
    for key, crit, what in MEASURES:
        vals = [t[key] for t in them]
        out.append({"key": key, "criterion": crit, "what": what, "candidate": me[key], "of": len(vals),
                    "more": sum(v > me[key] for v in vals), "fewer": sum(v < me[key] for v in vals),
                    "same": sum(v == me[key] for v in vals), "median": median(vals) if vals else None})
    return out


def reference():
    """The reference set's evidence, in its drawn order (kept on this machine only, never named)."""
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(REFERENCE.glob("[0-9][0-9]/evidence.json"))]


def table(rows):
    lines = [f"Against {rows[0]['of']} junior portfolios drawn by study/panel.md section 4. Counts, not marks: no verdict "
             "(the panel failed its tests 1 and 3, section 5)."] if rows else []
    for r in rows:
        med = f"{r['median']:g}" if r["median"] is not None else "-"
        lines.append(f"  {r['criterion']} {r['what']:<58} {r['candidate']:>5}   more than {r['fewer']:>2}, fewer than "
                     f"{r['more']:>2}, the same as {r['same']:>2}   (their median {med})")
    return "\n".join(lines)
