"""A local's mind: one small model on this machine, through Ollama."""
import json
import os
import urllib.request

# The number, not "localhost": on Windows the name tries IPv6 first and stalls about two seconds before every request
# (measured here, 15 Nov 2026: 2,060 ms against 20 to 50 ms), and a step is two or more requests.
OLLAMA = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")
MODEL = os.environ.get("LOCALS_MODEL", "qwen3:4b-instruct")
THINK = os.environ.get("LOCALS_THINK") == "1"  # models that reason before answering are far slower; off unless asked for
STAGES = int(os.environ.get("LOCALS_STAGES", "2"))  # first what they notice, then what they do with it; 1: the whole screen at once
# One context size for every call of a day. Ollama reloads the whole model when it changes, and steps at 4096 with the
# take at 6144 reloaded it twice per local (38 reloads in 18 minutes, 11 Dec). 6144 is what the take needs.
NUM_CTX = 6144

DECISION = {
    "type": "object",
    "properties": {
        "thought": {"type": "string"},
        "action": {"type": "string", "enum": ["tap", "type", "set", "scroll", "back", "wait", "done", "stuck"]},
        "target": {"type": "string"},
        "text": {"type": "string"},
        "feeling": {"type": "string", "enum": ["fine", "unsure", "annoyed"]},
    },
    "required": ["thought", "action", "target", "text", "feeling"],  # text too: left optional, the model typed nothing (pilot, 4 Dec)
}


RULES = """Rules:
- You only know what is on the screen described to you. You have never used this app before.
- Text ending in … is where they stopped reading. They did not see the rest.
- Choose exactly one action per turn:
  tap (target = letter), type (target = letter, text = the exact words they type, never empty), set (target = letter, text = the new value, such as 40 for a slider or an option's words for a dropdown; never empty),
  scroll, back, wait (when the screen says something is still happening, like Converting… or Loading…),
  done (the goal is reached), stuck (they cannot see any way forward).
- "target" is the letter in square brackets of the thing they use, like D for [D]. Use an empty string for scroll, back, wait, done and stuck.
- Only things under "What they can tap or use" can be tapped. Lines under "What they can read" are just text on the screen.
- "thought" is one short sentence in their own plain voice about what they are looking for or noticing. No accent, no acting.
- If they finished, say done. If nothing on screen helps, say stuck and say what they were looking for."""


def system_prompt(local, story, files=(), today=""):
    s, h = local.situation, local.habits
    today = f"\nToday: {today}" if today else ""
    gallery = ", ".join(f"{p.name} ({p.stat().st_size / 1_048_576:.1f} MB)" for p in files)
    if gallery:
        story += f"\n\nFiles already on their {local.limits.device}, ready to pick when an app asks for one: {gallery}"
    if not s:  # no person at all (town/bench.py's no-person arm): the same task and rules, nobody playing it
        return f"""You use an app on a {local.limits.device}.{today}

What you need to get done:
{story}

{RULES}"""
    return f"""You act out one real person using an app on their {local.limits.device}. Stay inside their situation.

{local.name}, {local.age}, works as: {local.job}.
Where they are: {s['place']}
Hands and attention: {s['hands']}
Time: {s['time']}
Their {local.limits.device}: {s['device']}
Mood: {s['mood']}{today}
How they read screens: {h['reads']}
Words they use at work: {', '.join(h['words'])}

What they need to get done:
{story}

{RULES}"""


NOTICE = {
    "type": "object",
    "properties": {"looking_for": {"type": "string"}, "noticed": {"type": "array", "items": {"type": "string"}}},
    "required": ["looking_for", "noticed"],
}


def attention(local):
    """How many things on a screen they take in before choosing, from their reading budget (study/validity.md)."""
    return max(3, min(8, local.limits.read_words // 2 + 2))


def notice(system, seen, local, seed, wider=False):
    """The first of two stages: what they actually look at, before deciding anything. Returns the letters.
    wider: they have already looked around this screen once, so they take in twice as much."""
    k = attention(local) * (2 if wider else 1)
    reply = chat(system, f"{seen}\n\nBefore doing anything: what does {local.name} actually notice on this screen, in the order "
                         f"their eyes land on it? Give the letters of at most {k} things in \"noticed\", and in \"looking_for\" "
                         "say in a few words what they are looking for.", NOTICE, seed)
    return [str(x).strip("[] ").upper() for x in reply.get("noticed", [])][:k]


# Eye tracking finds two ways of choosing among links (study/validity.md section 9, off by default): economic people act on the first
# thing that looks right, top of the screen first; exhaustive people look over most of it, then choose. A local's style
# comes from how their profile says they read: one or two seconds a label is economic [G].
STYLES = os.environ.get("LOCALS_STYLES", "1") == "1"  # on since 16 Dec: less alike, bench not worse (validity.md section 9)
ECONOMIC_GLANCE = 2.0  # seconds a label, at most [G]
ECONOMIC_KEEP = 2      # the first things in screen order that look right, that an economic person chooses between [G]


def style(local):
    """economic or exhaustive. With no limits they read everything, so they are exhaustive."""
    if not STYLES or local.limits.read_words >= 999:
        return "exhaustive"
    return "economic" if local.traits.get("glance", 3.0) <= ECONOMIC_GLANCE else "exhaustive"


def first_that_fit(noticed, screen, local):
    """What they choose between: everything they noticed, or for an economic person the first ECONOMIC_KEEP of it
    in the order a screen is read, top to bottom, then left to right. What they have already filled in or ticked comes
    last: their eyes move on down the form (the first try kept filled boxes on top, section 9)."""
    if style(local) != "economic" or len(noticed) <= ECONOMIC_KEEP:
        return noticed
    filled = lambda i: bool(i.get("checked") or (i.get("role") == "text box" and i.get("value")))
    where = {i["id"]: (filled(i), i["y"], i["x"]) for i in screen["items"] if "y" in i}
    ordered = sorted(noticed, key=lambda x: where.get(x, (True, float("inf"), 0)))
    return ordered[:ECONOMIC_KEEP]


def describe(screen, local, history, notes, only=None):
    """The screen as this person takes it in, after skimming; with only, just the things they noticed."""
    from .limits import skim
    from .pixels import words_for
    w = local.limits.read_words
    lines = [f'Screen: "{skim(screen["title"], 8)}"']
    if screen["blocks"]:
        lines.append("What they can read:")
        lines += [f"- {skim(b, w)}" for b in screen["blocks"][:12]]
    lines.append("What they noticed and can tap or use:" if only else "What they can tap or use:")
    for i in screen["items"]:
        if only and i["id"] not in only:
            continue
        if i["role"] == "text box":
            label = f'filled with "{i["value"]}"' if i["value"] else f'empty, shows "{skim(i["hint"], w)}"' if i["hint"] else "empty"
        elif i.get("choices"):
            # A closed drop-down: its name, the option it shows, and what opens under it (web.py reads a <select>).
            c, name = i["choices"], i["hint"] or i.get("near", "")
            label = (f'"{skim(name, w)}", ' if name else "") + (f'shows "{i["value"]}"' if i["value"] else "shows nothing")
            if not c["count"]:
                label += ", opens an empty list"
            elif c["count"] <= len(c["few"]):
                label += ", opens a list: " + ", ".join(c["few"])
            else:
                label += f', opens a list of {c["count"]}, from {c["few"][0]} to {c["last"]}'
        elif len(i.get("lines", [])) > 1:
            # Measured on the screenshot (town/pixels.py).
            faint = {t.lower(): c for t, c in i.get("line_contrast", {}).items()}
            label = "a large area showing: " + " / ".join(
                skim(line, w) + (f" ({words_for(faint[line.lower()]).split(',')[0]})" if line.lower() in faint else "")
                for line in i["lines"][:8])
        elif i["text"]:
            label = skim(i["text"], w)
        elif i.get("looks"):
            # Seeing a symbol is not reading, so it is not skimmed.
            label = f'icon, no words, shows a {i["looks"]}' + (f' ({i["hint"]})' if i["hint"] else "")
        else:
            label = f'icon, no words (hint: "{skim(i["hint"], w)}")' if i["hint"] else "icon, no words"
        state = []
        if i.get("faint"): state.append(words_for(i["contrast"]))
        if i["disabled"]: state.append("greyed out")
        if i["active"]: state.append("selected")
        if i["checked"]: state.append("ticked")
        if i["value"] and i["role"] != "text box" and not i.get("choices"): state.append(f'value {i["value"]}')
        extra = f" ({', '.join(state)})" if state else ""
        under = f' under "{skim(i["near"], w)}"' if i.get("near") and not i["text"] and i["near"] != i["hint"] else ""
        lines.append(f'[{i["id"]}] {i["role"]}{under}: {label}{extra}')
    standout = [x for x in screen.get("stands_out", []) if not only or x in only]
    if standout:
        lines.append("What catches the eye first on this screen: " + ", ".join(f"[{x}]" for x in standout))
    if only and len(only) < len(screen["items"]):
        lines.append("They have not looked at anything else on this screen yet. If none of this helps, they can look around "
                     "by saying stuck, scroll, or go back.")
    if screen["scrollable"] and not screen["at_bottom"]:
        lines.append("There is more below if they scroll.")
    if notes:
        lines.append("")
        lines += notes
    if history:
        lines.append("")
        lines.append("What they did so far:")
        lines += [f"- {h}" for h in history[-5:]]
    return "\n".join(lines)


def unload(model=None):
    """Hands the GPU memory back. Other things on this machine want it, and the model would sit there ten more minutes."""
    body = json.dumps({"model": model or MODEL, "keep_alive": 0}).encode()
    try:
        urllib.request.urlopen(urllib.request.Request(f"{OLLAMA}/api/generate", data=body,
                                                      headers={"Content-Type": "application/json"}), timeout=5).read()
    except (OSError, ValueError):
        pass


def decide(system, user, seed):
    return chat(system, user, DECISION, seed)


def chat(system, user, schema, seed, num_ctx=NUM_CTX, temperature=0.5, num_predict=1500, default=None, model=None):
    """One reply from the model, shaped by a JSON schema. Reading and judging use temperature 0; acting out a person does not.
    default: what to return when even the retry cannot be read, instead of failing the whole run.
    model: another model than the town's, by name (the hiring panel's judge)."""
    # One retry: Ollama can stall while another app on this machine makes it swap models, and a small model shaped
    # by a schema can run on without end, writing nothing but blank space when it wants a word the schema forbids. The
    # cap on length cuts a runaway short; the retry gets a new seed and some warmth, because at temperature 0 the same
    # question runs away the same way again.
    for attempt in (1, 2):
        warmth = temperature if attempt == 1 else max(0.6, temperature)
        body = {
            "model": model or MODEL,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "stream": False,
            "format": schema,
            "think": THINK,
            "options": {"temperature": warmth, "seed": seed + (attempt - 1) * 7919, "num_ctx": num_ctx, "num_predict": num_predict},
            "keep_alive": "10m",
        }
        req = urllib.request.Request(f"{OLLAMA}/api/chat", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=240) as r:
                reply = json.load(r)
            return json.loads(reply["message"]["content"])
        except (TimeoutError, json.JSONDecodeError):
            if attempt == 2:
                if default is not None:
                    return default
                raise
