"""One local, one task: see, think, act, until done, stuck or out of patience. A day is many of those."""
import hashlib
import json
import random
import time
from dataclasses import replace
from datetime import datetime

from . import expertise, mind, pixels, tasks, year
from .android import Android
from .feed import Feed
from .limits import slip, typo
from .people import ROOT
from .watch import golden_path, name_of, norm
from .web import Web


def signature(screen):
    parts = [screen["url"], screen["blocks"],
             [(i["text"], i["hint"], i["active"], i["checked"], i["value"], i["disabled"]) for i in screen["items"]]]
    return hashlib.sha1(json.dumps(parts).encode()).hexdigest()


def label(screen, target):
    item = next((i for i in screen["items"] if i["id"] == target), None)
    if item is None:
        return f"[{target}]"
    words = item["text"] or item["hint"] or "icon"
    return f'[{target}] "{" ".join(words.split()[:4])}"'


def unlimited(local):
    """The same person with none of the limits: reads everything, never slips or mistypes, endless patience.
    Running both shows what the limits change (study/limits.md)."""
    return replace(local, limits=replace(local.limits, read_words=999, patience_steps=30, repeat_before_stuck=99,
                                         slip_rate=0.0, typo_rate=0.0))


def read(decision):
    act, text = decision["action"], decision.get("text", "")
    target = str(decision.get("target") or "").strip("[] ").upper() or None
    return act, text, target, decision["thought"].strip()


def misuse(act, text, target, screen, noticed=None):
    """Answers no person could give, which come from the model, not the local; None if the answer is usable.
    With two stages, using something they never noticed is one of them."""
    if act in ("tap", "type", "set") and target not in {i["id"] for i in screen["items"]}:
        return f'"{target or "nothing"}" is not on the screen; the target must be one of the letters listed'
    if noticed and act in ("tap", "type", "set") and target not in noticed:
        return f'they have not looked at "{target}"; choose from what they noticed, or scroll, go back or say stuck'
    if act in ("type", "set") and not text.strip() and not (act == "set" and is_button(screen, target)):
        return f'the {"words to type" if act == "type" else "new value, like 30,"} must go in "text"'
    return None


def typed_by_tap(act, text, target, screen):
    """A tap on a text box that carries words is the person tapping the box and writing them, one step as a type is.
    Since "text" became required (4 Dec), the model often puts the words it means to write on a tap, and a plain tap
    dropped them: 891 taps in 563 of the 1,719 runs kept from the bench's first full run (day 6, 8 Dec). The box's own label
    or what is already in it, given as the words, is still just a tap."""
    if act != "tap" or not text.strip():
        return False
    item = next((i for i in screen["items"] if i["id"] == target), None)
    if item is None or item["role"] != "text box":
        return False
    own = {s.strip().lower() for s in (item.get("text", ""), item.get("hint", ""), item.get("near", ""), item.get("value", "")) if s}
    return text.strip().lower() not in own


def chosen_by_tap(act, text, target, screen):
    """A tap on a closed drop-down that carries an option's words is the person opening it and picking that option, one
    step as a set is: the same habit as typed_by_tap. Found on 9 Dec once drop-downs were read closed: every local
    tapped the month and year with "March" and "1972" on the tap, and the tap opened nothing. Its own name or the
    option already shown is still just a tap."""
    if act != "tap" or not text.strip():
        return False
    item = next((i for i in screen["items"] if i["id"] == target), None)
    if item is None or item["role"] != "dropdown" or not item.get("choices"):
        return False
    own = {s.strip().lower() for s in (item.get("hint", ""), item.get("near", ""), item.get("value", "")) if s}
    return text.strip().lower() not in own


def is_button(screen, target):
    """Setting a button just presses it (town/web.py), so it needs no value."""
    item = next((i for i in screen["items"] if i["id"] == target), None)
    return item is not None and item["role"] not in ("slider", "dropdown", "text box")


def size(path):
    return f"{path.stat().st_size / 1_048_576:.1f} MB"


def run(local, task, out, watch=False, seed=7, listen=None, stop=None, today=None, take=True):
    told = ""
    if task.platform == "android":
        local = replace(local, limits=replace(local.limits, device="phone"))  # an app on a phone is used on a phone
    elif task.device:
        local = replace(local, limits=replace(local.limits, device=task.device))  # a desktop extension, on their laptop
    if today is not None:
        local, told = year.shape(local, today)
        seed += today.day.toordinal() % 997  # a different date is a different day, not a replay
    rng = random.Random(f"{seed}-{local.id}-{task.id}")
    out.mkdir(parents=True, exist_ok=True)
    inputs = tasks.make_files(task, out / "device")
    feed = Feed(out, local, task, listen)
    system = mind.system_prompt(local, task.story, inputs, told)
    limits, when_stuck = local.limits, local.habits["when_stuck"]
    history, seen, stuck_on, was_stuck, said_stuck_on = [], {}, set(), False, None
    outcome, thought, steps = None, "", 0
    path, along, left_at = golden_path(task), 0, set()  # your own recorded run, and how far along it they are
    # answers the model had to give again, ones still unusable after that, and taps on a box read as typing its words
    model = {"retries": 0, "unfixed": 0, "taps_typed": 0, "taps_set": 0}
    looked_around = set()  # screens where, with two stages, they have already looked for more

    def finish(kind, says):
        nonlocal outcome
        outcome = kind
        feed.event(kind, says)

    driver = Android if task.platform == "android" else Web
    with driver(task, limits.device, inputs, out / "device", watch) as web:
        feed.event("START", f"{local.job}, on a {limits.device}" + (f" · {local.situation['place']}" if today else ""))
        if told:
            feed.event("TODAY", told)
        for n in range(1, limits.patience_steps + 1):
            if stop is not None and stop.is_set():
                finish("STOPPED", "The day was stopped.")
                break
            screen = web.see()
            shot = out / f"step-{n:02d}.png"
            web.snapshot(shot)
            feed.shot = shot.relative_to(ROOT).as_posix()
            try:  # what the pixels show and the words cannot: what is really drawn, faint text, what stands out
                pixels.look_file(shot, screen, web.box_of, limits.device)
                pixels.visible_only(screen)
            except Exception as e:
                print(f"  no pixels: {type(e).__name__}: {e}"[:160], flush=True)

            sig = signature(screen)
            seen[sig] = seen.get(sig, 0) + 1
            notes = []
            if web.downloads:
                notes.append("Saved on their device: " + ", ".join(f"{d.name} ({size(d)})" for d in web.downloads))
            if seen[sig] > limits.repeat_before_stuck:
                notes.append("They have tried things on this screen and nothing changed. They are getting frustrated.")
                if sig not in stuck_on:
                    stuck_on.add(sig)
                    was_stuck = True
                    feed.event("STUCK", "Kept landing on the same screen; nothing they tried changed it.")
                    if when_stuck in ("quit", "ask"):
                        finish(*give_up(when_stuck))
                        break
            if n >= limits.patience_steps - 1:
                notes.append("They are running out of patience.")

            began, steps = time.time(), n
            seen_now = mind.describe(screen, local, history, notes)
            noticed, looked_at = None, []
            if mind.STAGES == 2:
                # First what they notice, then a choice among only those: the model may not use what they never looked at.
                ids = {i["id"] for i in screen["items"]}
                wider = sig in looked_around
                looked_at = [x for x in mind.notice(system, seen_now, local, seed + n + 500, wider=wider) if x in ids]
                # An economic person chooses among the first things that look right; looking around, they take it all in.
                noticed = (looked_at if wider else mind.first_that_fit(looked_at, screen, local)) or None
                if noticed:
                    seen_now = mind.describe(screen, local, history, notes, only=set(noticed))
            decision = mind.decide(system, seen_now, seed + n)
            act, text, target, thought = read(decision)
            # An answer no person could give is the model's mistake, not theirs: ask again without spending patience.
            retries = 0
            while (problem := misuse(act, text, target, screen, noticed)) and retries < 2:
                retries += 1
                decision = mind.decide(system, f"{seen_now}\n\nYour last answer could not be used: {problem}. Answer again.",
                                       seed + n + 1000 * retries)
                act, text, target, thought = read(decision)
            model["retries"] += retries
            model["unfixed"] += bool(problem)
            record = {"step": n, "screen": screen, "decision": decision, "retries": retries, "noticed": noticed}
            if mind.STAGES == 2 and looked_at != (noticed or []):
                record["looked_at"] = looked_at
            if typed_by_tap(act, text, target, screen):
                act = "type"
                model["taps_typed"] += 1
                record["tap_typed"] = True
            elif chosen_by_tap(act, text, target, screen):
                act = "set"
                model["taps_set"] += 1
                record["tap_set"] = True

            if act == "done":
                ok, file = tasks.check(task, web, inputs)
                feed.step(n, "done", thought, record, round(time.time() - began, 1))
                if not task.done:
                    finish("SAYS DONE", f'"{thought}" Nothing to check it against, so this is their word only.')
                elif ok:
                    finish("DONE", done_line(file, n, feed, was_stuck))
                else:
                    finish("WRONG DONE", f'Believed it was done ("{thought}") but nothing right was saved.')
                break

            if act == "stuck" and noticed and len(noticed) < len(screen["items"]) and sig not in looked_around:
                # Stuck with most of the screen unseen is looking around, not giving up: it takes a step, and next time they see more.
                looked_around.add(sig)
                feed.step(n, "look around", thought, record, round(time.time() - began, 1))
                history.append("looked around the screen for something else; had only noticed "
                               + ", ".join(label(screen, x) for x in noticed))
                continue

            if act == "stuck":
                was_stuck = True
                feed.step(n, "stuck", thought, record, round(time.time() - began, 1))
                if said_stuck_on != sig:  # once per screen; the steps still show every repeat
                    said_stuck_on = sig
                    feed.event("STUCK", f'"{thought}"')
                if when_stuck in ("quit", "ask"):
                    finish(*give_up(when_stuck))
                    break
                history.append(f"felt stuck: {thought}")
                continue

            ids = {i["id"] for i in screen["items"]}
            if act in ("type", "set") and not text.strip() and not (act == "set" and is_button(screen, target)):
                # A finger on a slider always leaves it somewhere; an empty value is the model's slip, not theirs.
                feed.step(n, f"{act} [{target}] nothing", thought, record, round(time.time() - began, 1))
                history.append(f"tried to {act} {label(screen, target)} but put nothing in \"text\", so nothing changed; "
                               f"the {'words' if act == 'type' else 'new value, like 30,'} must go in \"text\"")
                continue
            if act in ("tap", "type", "set") and target not in ids:
                feed.step(n, f"{act} [{target}]", thought, record, round(time.time() - began, 1))
                history.append(f"{act} on something that is not on the screen; nothing happened")
                continue

            if path and act in ("tap", "type", "set"):
                # What they meant to use, before any slip. Going back to a step of your path is a retry;
                # a control you never used on your way through is where the screen led them off it.
                item = next(i for i in screen["items"] if i["id"] == target)
                on_path = [k for k, (key, _) in enumerate(path) if key == norm(name_of(item))]
                if on_path:
                    along = max(along, next((k + 1 for k in on_path if k >= along), along))
                elif along < len(path) and along not in left_at:
                    left_at.add(along)
                    feed.event("OFF PATH", f'Your path goes to "{path[along][1]}" next; they went for {label(screen, target)}.')

            hit = target
            if act == "tap":
                hit = slip(rng, limits.slip_rate, target, screen["items"], touch=limits.device == "phone")
                if hit != target:
                    feed.event("SLIP", f"Meant to tap {label(screen, target)}, hit {label(screen, hit)}.")
            if act == "type":
                text = typo(rng, limits.typo_rate, text)

            result = web.act(act, hit, text)
            line = f"{act} {label(screen, hit)}" if act in ("tap", "type", "set") else act
            if act in ("type", "set"):
                line += f" = {text}"
            record.update(hit=hit, typed=text, result=result)
            feed.step(n, line, thought, record, round(time.time() - began, 1))
            history.append(f"{line} → {result}")

            ok, file = tasks.check(task, web, inputs)
            if ok:
                finish("DONE", done_line(file, n, feed, was_stuck))
                break
        else:
            finish("GAVE UP", f'Out of patience after {limits.patience_steps} steps. Last thought: "{thought}"')

        if model["retries"]:
            feed.event("MODEL", f"The model gave an answer no person could {model['retries']} time(s) and was asked again"
                       + (f"; {model['unfixed']} still cost a step." if model["unfixed"] else "; none cost the local a step."))
        web.snapshot(out / "end.png")
        observed = web.observe()
        (out / "observed.json").write_text(json.dumps(observed, indent=1), encoding="utf-8")
    (out / "run.json").write_text(json.dumps({"outcome": outcome, "steps": steps, **model}), encoding="utf-8")
    if take and outcome != "STOPPED":
        try:  # their take comes after the run and never changes what happened in it
            expertise.take(local, task, out, feed.event, observed, web.downloads, inputs, seed, told)
        except Exception as e:
            print(f"  no take: {type(e).__name__}: {e}"[:200], flush=True)
    feed.close()
    return outcome


def give_up(when_stuck):
    if when_stuck == "quit":
        return "GAVE UP", "Gave up on the app."
    return "ASKED", "Would hand the device to someone else now."


def done_line(file, n, feed, was_stuck):
    saved = f"{file.name}, {size(file)} · " if file else ""
    return f"{saved}{n} steps · {feed.clock()}" + (" · after being stuck" if was_stuck else "")


def run_day(task, who, folder, watch=False, seed=7, listen=None, stop=None, today=None, index=None, take=True):
    """Sends each local to the task in turn; they share one model, so they take turns."""
    listen = listen or (lambda entry: None)
    ids = [l.id for l in who]
    meta = {"day": folder.name, "task": f"{task.app}: {task.id}", "ref": task.ref, "url": task.url,
            "locals": ids, "model": mind.MODEL, "index": index or [1, 1]}
    if today is not None:
        meta.update(date=today.day.isoformat(), today=today.label(), scene=today.scene())
    listen({"type": "day", "phase": "start", **meta})
    results = {}
    for local in who:
        if stop is not None and stop.is_set():
            break
        try:
            results[local.id] = run(local, task, folder / local.id, watch, seed, listen, stop, today, take)
        except Exception as e:
            results[local.id] = "ERROR"
            print(f"  ERROR      {type(e).__name__}: {e}", flush=True)
            entry = {"type": "event", "local": local.id, "kind": "ERROR", "says": f"{type(e).__name__}: {e}"[:300],
                     "at": "", "shot": None}
            (folder / local.id).mkdir(parents=True, exist_ok=True)
            with (folder / local.id / "feed.jsonl").open("a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
            listen(entry)
    folder.mkdir(parents=True, exist_ok=True)
    board = expertise.panel(folder, list(results)) if take else None
    if board and board["points"]:
        print(f"\nWHAT THEIR JOBS LET THEM SEE · {board['kept']} of {board['proposed']} remarks kept by the checks")
        for g in board["points"][:8]:
            print(f"  {g['evidence'][:110]}")
            for r in g["remarks"]:
                print(f"    {r['by']}, {r['field']} ({r['standing']}): {r['remark']}")
    runs = {i: json.loads((folder / i / "run.json").read_text(encoding="utf-8")) for i in results if (folder / i / "run.json").exists()}
    (folder / "day.json").write_text(json.dumps({**meta, "results": results, "runs": runs, "panel": board}, indent=2), encoding="utf-8")
    listen({"type": "day", "phase": "end", **meta, "results": results, "panel": board, "ended_at": time.time()})
    return results


def run_year(task, who, days, runs, watch=False, seed=7, listen=None, stop=None, pandemic=None, take=True):
    """The same locals and task on several dates in one year, one day after another."""
    listen = listen or (lambda entry: None)
    listen({"type": "year", "phase": "start", "task": f"{task.app}: {task.id}", "dates": [d.isoformat() for d in days],
            "locals": [l.id for l in who], "pandemic": pandemic})
    summary = []
    for i, d in enumerate(days, 1):
        if stop is not None and stop.is_set():
            break
        folder = runs / datetime.now().strftime("%Y-%m-%d_%H%M%S")
        while folder.exists():
            time.sleep(1)
            folder = runs / datetime.now().strftime("%Y-%m-%d_%H%M%S")
        t = year.today(d, pandemic)
        results = run_day(task, who, folder, watch, seed, listen, stop, today=t, index=[i, len(days)], take=take)
        summary.append({"date": d.isoformat(), "label": t.label(), "day": folder.name, "results": results})
    listen({"type": "year", "phase": "end", "task": f"{task.app}: {task.id}", "days": summary, "ended_at": time.time()})
    return summary
