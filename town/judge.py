"""The hiring panel's judge (study/panel.md section 3, steps 2 and 3): one criterion at a time, from evidence.json only.

A mark: qwen3:8b reads one criterion's facts, each under a label ([F3]), and gives the labels it rests on, why, and a
mark from 1 to 5, in that order, so the reasons are written before the number. The takes' checks drop a mark with no
evidence, evidence that does not exist, a guess, or reasons that do not talk about the facts they cite; it is asked once
more, told why, and a mark that fails twice is reported as dropped, never filled in.

A pair: two portfolios on one criterion, asked twice with the sides swapped (A first, then B first). A pair counts only
when both orders name the same side; otherwise it is "unsure" (position bias, Shi et al.).

What the judge is shown, by rule:
- a repository's README, size, tests and CI are evidence about the candidate only where they made a commit (a team
  project's README describes the team's work; GitHub credits nothing to them there);
- the facts are cut to fit one question: short facts whole, the longest cut first, the same length for every cut one.
Nothing here decides who is better: the model does, and the checks only throw out marks that do not rest on facts."""
import json
import os
import re
from datetime import date
from pathlib import Path

from . import mind
from .expertise import GUESS, tokens

MODEL = os.environ.get("LOCALS_JUDGE", "qwen3:8b")
NUM_CTX = 8192      # qwen3:8b with this context fits the 8 GB card once the town's model is unloaded
BUDGET = 14000      # characters of evidence in one question; a pair gets half each
SEED = 7

CRITERIA = {
    "C1": ("What was built, and how hard",
           "Employers open the project the candidate made the most commits to and judge the work itself: what it does, "
           "how big it is, how hard it was to build. A project described on the site counts for less than a repository "
           "that shows the same thing."),
    "C2": ("Evidence it works",
           "Signs that what the candidate claims is true: test files, a CI run that passed, a live demo that answers, "
           "figures in a README that the repository backs. A claim with nothing to check it against counts for little."),
    "C3": ("Sustained work",
           "Recent and frequent commits by the candidate, and how long they have been at it: the months they committed "
           "in, the first and the last commit."),
    "C4": ("Owned, not collected",
           "Projects the candidate started and committed to themselves, against forks, which mean nothing, and team "
           "projects where they made few or none of the commits."),
    "C5": ("Beyond coursework",
           "Side projects: what each project says it was for, a course, a client or the candidate's own idea. Work done "
           "for a real user or for its own sake counts most."),
    "C6": ("Others accepted the work",
           "Pull requests merged into other people's repositories: work vouched for by others. A merge into a well-known "
           "project counts more than one into a friend's."),
    "C7": ("What they really use",
           "The languages in repositories where the candidate made most of the commits, and the frameworks and "
           "packages those repositories import."),
}

SCALE = """Marks:
1 = the evidence shows almost nothing for this
2 = thin: one or two small signs
3 = what a typical junior developer shows
4 = clearly more than a typical junior: several solid signs
5 = rare for a junior: strong signs, more than once, that can be checked in the repositories"""

RULES = """Rules:
- Judge from the facts below and nothing else. Anything they do not show does not count, for or against.
- Stars, forks and followers are not evidence of anything here.
- In "evidence", give the labels of the facts your answer rests on, like F3.
- In "why", say in one or two plain sentences what in those facts decided it, naming the projects or the numbers.
  Do not guess about what is not shown."""

MARK = {
    "type": "object",
    "properties": {"evidence": {"type": "array", "items": {"type": "string"}}, "why": {"type": "string"},
                   "mark": {"type": "integer"}},
    "required": ["evidence", "why", "mark"],
}
# Free text, mapped in code: an enum can make a small model write blank space until it times out.
PAIR = {
    "type": "object",
    "properties": {"evidence": {"type": "array", "items": {"type": "string"}}, "why": {"type": "string"},
                   "stronger": {"type": "string"}},
    "required": ["evidence", "why", "stronger"],
}
REPO_FACT = re.compile(r"repo:(.+):(readme|size|tests|ci|languages|dependencies)$")


def theirs(ev):
    """Repositories the candidate made at least one commit to, with how many."""
    out = {}
    for f in ev["facts"]:
        m = re.match(r"repo:(.+):ownership$", f["id"])
        if not m:
            continue
        mine = f.get("mine")
        if mine is None:  # collected before the count was kept as a number
            got = re.search(r"; (\d+) of \d+ commits by", f["text"])
            mine = int(got.group(1)) if got else 0
        if mine > 0:
            out[m.group(1)] = mine
    return out


def chosen(ev, crit):
    """The facts one criterion is judged on: the site's pages first, then repositories, busiest first."""
    facts, mine = {f["id"]: f for f in ev["facts"]}, theirs(ev)
    keep = []
    for fid in ev["by_criterion"].get(crit, []):
        m = REPO_FACT.match(fid)
        if m and m.group(1) not in mine:
            continue
        keep.append(facts[fid])
    repo = lambda f: re.match(r"repo:(.+):[a-z]+$", f["id"])
    return sorted(keep, key=lambda f: (0, 0, "") if not repo(f) else (1, -mine.get(repo(f).group(1), 0), f["id"].lower()))


def clean(text):
    """Words a reader sees: no HTML tags, no pictures or badges, links kept as their words."""
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\[!\[[^\]]*\]\([^)]*\)\]\([^)]*\)|!\[[^\]]*\]\([^)]*\)", " ", text)  # badges, then pictures
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return " ".join(text.split())


def fit(texts, budget):
    """Cuts texts to fit a budget: every text under some length stays whole, every longer one is cut to that length."""
    texts = [" ".join(t.split()) for t in texts]
    if sum(map(len, texts)) <= budget:
        return texts
    lo, hi = 0, max(map(len, texts))
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if sum(min(len(t), mid) for t in texts) <= budget:
            lo = mid
        else:
            hi = mid - 1
    return [t if len(t) <= lo else t[:lo].rstrip() + "…" for t in texts]


def labelled(facts, prefix, budget):
    """[F1] fact text ... and the map from each label back to the fact."""
    whole = [clean(f["text"]) for f in facts]
    texts = fit(whole, budget)
    labels = {f"{prefix}{i}": f for i, f in enumerate(facts, 1)}
    lines = [f"[{prefix}{i}] ({f['id'].split(':', 1)[0]}) {t}" for i, (f, t) in enumerate(zip(facts, texts), 1)]
    cut = sum(map(len, texts)) < sum(map(len, whole))
    return "\n".join(lines), labels, cut


def check(reply, labels, answer):
    """Why a reply cannot stand, or None. answer: the field that carries the verdict and what makes it valid."""
    cites = [str(c).strip("[] ").upper() for c in reply.get("evidence") or [] if str(c).strip("[] ")]
    why = " ".join(str(reply.get("why", "")).split())
    field, valid, wrong = answer
    if not valid(reply.get(field)):
        return wrong
    if not cites:
        return "has no evidence"
    if any(c not in labels for c in cites):
        return "cites evidence that does not exist"
    if GUESS.search(why):
        return "guesses at what is not shown"
    if not tokens(why) & set().union(*(tokens(labels[c]["text"]) for c in cites)):
        return "does not talk about the evidence it cites"
    return None


def ask(system, user, schema, labels, answer, model, seed):
    """One answer, checked; asked once more with the reason when the checks drop it. Returns (reply or None, dropped)."""
    dropped = []
    for attempt in (1, 2):
        prompt = user if attempt == 1 else (user + f"\n\nYour last answer was dropped because it {dropped[-1]['why']}. "
                                            "Answer again, keeping to the rules.")
        reply = mind.chat(system, prompt, schema, seed + attempt - 1, num_ctx=NUM_CTX, temperature=0, num_predict=600,
                          default={}, model=model)
        why = check(reply, labels, answer)
        if not why:
            return reply, dropped
        dropped.append({"reply": {k: reply.get(k) for k in schema["properties"]}, "why": why})
    return None, dropped


SYSTEM = ("You sit on a hiring panel reading junior developers' portfolios for a first job in software. You judge one "
          "criterion at a time, from measured facts collected from their site and their GitHub repositories.")


def mark(ev, crit, model=MODEL, seed=SEED):
    """One criterion of one portfolio: a mark from 1 to 5 with the facts it rests on, or nothing to judge."""
    name, what = CRITERIA[crit]
    facts = chosen(ev, crit)
    out = {"criterion": crit, "name": name, "facts": len(facts)}
    if not facts:
        return {**out, "mark": None, "nothing": True, "why": "nothing to judge", "evidence": [], "dropped": []}
    text, labels, cut = labelled(facts, "F", BUDGET)
    user = (f"Criterion {crit}: {name}.\nWhat counts: {what}\n\n{SCALE}\n\n{RULES}\n\n"
            f"The facts about this candidate ({ev.get('site', '')}):\n{text}")
    valid = lambda m: isinstance(m, int) and not isinstance(m, bool) and 1 <= m <= 5
    reply, dropped = ask(SYSTEM, user, MARK, labels, ("mark", valid, "gives no mark from 1 to 5"), model, seed)
    if reply is None:
        return {**out, "mark": None, "why": "dropped twice by the checks", "evidence": [], "dropped": dropped, "cut": cut}
    cites = list(dict.fromkeys(str(c).strip("[] ").upper() for c in reply["evidence"] if str(c).strip("[] ")))
    return {**out, "mark": reply["mark"], "why": " ".join(reply["why"].split()), "evidence": [labels[c]["id"] for c in cites],
            "dropped": dropped, "cut": cut}


def side(word):
    """"A", "B" or "same" from what the model wrote, else None."""
    w = str(word or "").strip().strip("[]().\"'").lower()
    if w in ("a", "b"):
        return w.upper()
    if re.search(r"\b(same|equal|equally|neither|tie|even|both)\b", w):  # before the letter: "A and B are equal"
        return "same"
    got = re.match(r"^(?:portfolio |candidate )?([ab])\b", w)
    return got.group(1).upper() if got else None


def one_way(first, second, crit, model, seed):
    """first is shown as A, second as B. Returns "A", "B", "same" or None (dropped), with the reply."""
    name, what = CRITERIA[crit]
    a_text, a_labels, _ = labelled(chosen(first, crit), "A", BUDGET // 2)
    b_text, b_labels, _ = labelled(chosen(second, crit), "B", BUDGET // 2)
    labels = {**a_labels, **b_labels}
    user = (f"Criterion {crit}: {name}.\nWhat counts: {what}\n\n{RULES.replace('like F3', 'like A2 or B5')}\n"
            '- In "stronger", write A, B, or same.\n\n'
            f"Portfolio A:\n{a_text or '(nothing for this criterion)'}\n\n"
            f"Portfolio B:\n{b_text or '(nothing for this criterion)'}\n\n"
            f"On {name.lower()}, whose work is stronger, A or B?")
    reply, dropped = ask(SYSTEM, user, PAIR, labels, ("stronger", side, "names neither A, B nor same"), model, seed)
    if reply is None:
        return None, {"dropped": dropped}
    cites = [str(c).strip("[] ").upper() for c in reply["evidence"] if str(c).strip("[] ")]
    return side(reply["stronger"]), {"why": " ".join(reply["why"].split()), "evidence": [labels[c]["id"] for c in cites],
                                     "dropped": dropped}


def compare(x, y, crit, model=MODEL, seed=SEED):
    """x against y on one criterion, both orders. "x", "y", "same", "unsure", or "nothing" when neither has facts."""
    if not chosen(x, crit) and not chosen(y, crit):
        return {"criterion": crit, "result": "nothing", "orders": []}
    a, first = one_way(x, y, crit, model, seed)      # x is A
    b, second = one_way(y, x, crit, model, seed)     # y is A
    flip = {"A": "y", "B": "x", "same": "same", None: None}
    said = [{"A": "x", "B": "y", "same": "same", None: None}[a], flip[b]]
    result = said[0] if said[0] and said[0] == said[1] else "unsure"
    return {"criterion": crit, "result": result, "orders": [{"x is": "A", "said": said[0], **first},
                                                            {"x is": "B", "said": said[1], **second}]}


def judge(evidence_path, model=MODEL, say=print):
    """Every criterion of one portfolio, saved beside its evidence as marks.json."""
    path = Path(evidence_path)
    ev = json.loads(path.read_text(encoding="utf-8"))
    mind.unload()  # the town's model, if a run left it loaded: the judge needs the room
    out = {"site": ev.get("site"), "candidate": ev.get("candidate"), "model": model, "judged": date.today().isoformat(),
           "evidence": str(path.name), "criteria": {}}
    try:
        for crit in CRITERIA:
            say(f"  {crit} {CRITERIA[crit][0]} …")
            out["criteria"][crit] = got = mark(ev, crit, model)
            say(f"     {got['mark'] or '-'}  {got['why']}")
    finally:
        mind.unload(model)  # AMINAL shares the GPU
    target = path.with_name("marks.json")
    target.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    return target


def shown(ev):
    """Measured facts with no criterion (stars, forks, followers): shown, never scored."""
    facts = {f["id"]: f for f in ev["facts"]}
    return [facts[i]["text"] for i in ev.get("shown", [])]
