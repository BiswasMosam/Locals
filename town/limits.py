"""The code that makes a local human: skimming, slipping, typos.

Studies show a prompt alone leaves AI users too patient and too accurate,
so these limits are applied to what the local sees and does, not requested.
"""
import math


def skim(text, words):
    """What a person actually takes in from a label or paragraph."""
    parts = text.split()
    if len(parts) <= words:
        return text
    return " ".join(parts[:words]) + " …"


# How often a tap missed a target of each size, one thumb, standing (Parhi, Karlson and Bederson 2006, read in full;
# study/limits.md): the target's short side in mm, and the share of taps that missed. No significant difference above
# 9.6 mm, so a target that size or bigger is "comfortable", and a local's own slip rate is their rate there.
MISSED = ((3.8, 29.9), (5.8, 12.9), (7.7, 5.0), (9.6, 2.8))
MM_PER_UNIT = 0.17  # mm per dp or CSS pixel on a phone about 393 wide, as the bench converts (study/replications.md 3.3)
MOST = 0.5          # no tap misses more often than this, whoever makes it [G]


def size_factor(short_side):
    """How many times more often a target this small (dp or CSS px) is missed than a comfortable one: 1 from 9.6 mm,
    the measured curve between, held at its smallest measured size (10.7 times at 3.8 mm) below that."""
    mm = short_side * MM_PER_UNIT
    comfortable = MISSED[-1][1]
    if mm >= MISSED[-1][0]:
        return 1.0
    if mm <= MISSED[0][0]:
        return MISSED[0][1] / comfortable
    for (a, ra), (b, rb) in zip(MISSED, MISSED[1:]):
        if a <= mm <= b:
            return (ra + (rb - ra) * (mm - a) / (b - a)) / comfortable
    return 1.0


def slip(rng, rate, target, items, touch=True):
    """A tap that lands on the nearest other control instead. Returns the id actually hit.

    On a touch screen a small target is missed more often (study/limits.md): the rate is the local's own rate on a
    comfortable target times how much more often people missed one of this size, at most MOST."""
    aim = next((i for i in items if i["id"] == target), None)
    if aim is None:
        return target
    if touch and "w" in aim:
        rate = min(MOST, rate * size_factor(max(1, min(aim["w"], aim["h"]))))
    if rng.random() >= rate:
        return target
    others = [i for i in items if i["id"] != target and not i["disabled"]]
    if not others:
        return target
    nearest = min(others, key=lambda i: math.dist((i["x"], i["y"]), (aim["x"], aim["y"])))
    return nearest["id"]


NEIGHBOURS = "qwertyuiopasdfghjklzxcvbnm"


def typo(rng, rate, text):
    """Typing as it really happens on a small keyboard: a neighbouring key, a dropped letter."""
    out = []
    for ch in text:
        if ch.isalpha() and rng.random() < rate:
            if rng.random() < 0.5:
                continue
            i = NEIGHBOURS.find(ch.lower())
            out.append(NEIGHBOURS[(i + 1) % len(NEIGHBOURS)] if i >= 0 else ch)
        else:
            out.append(ch)
    return "".join(out)
