# Do the locals stumble where people do?

Usability research has many experiments where real people used two versions of a design and one was measurably worse. Each one is a known answer. This file rebuilds eight of them as page pairs we control, so the locals can go through both versions and we can see whether the town goes the way the people did, and by about as much.

**Status:** chosen and predicted 4 December 2026, before any page was built or any local run. The human numbers, the measures, the predictions and the split below are frozen from the commit that adds this file. Results go in a section added below them, never into them.

**The rules** (from `PLAN.md`): the human side comes only from published studies; predictions come first; half the experiments are held out and run once; every number traces to a run folder in `runs/bench/`; an experiment the town gets wrong is a result like any other.

---

## 1. How an experiment qualified

An experiment stays when all four hold:

1. **The source is public** and was read, not just its citations. Where only an abstract could be read, this file says so.
2. **Real people used two versions**, and the result is a number: success, errors, time or steps.
3. **The difference is something a local can perceive:** words, layout, what is on the screen, size of a target.
4. **Nothing needs eye tracking** to measure.

### The candidates in `PLAN.md`, and what became of them

| Candidate | Verdict | Why |
|---|---|---|
| Hidden menu against visible navigation (Pernice and Budiu, NN/g, 2016) | **Kept, twice** | Read in full. Separate numbers for laptop and phone, two independent groups of people. |
| Errors shown as you type against after Submit (Wroblewski, 2009) | Dropped | The published answers disagree. Wroblewski's 22 users did better with inline validation (numbers given only as percentage changes), while Bargas-Avila et al. (2007) found more errors when messages appeared on leaving a field, because people ignored them. A known answer is needed, and this is not one. |
| Placeholder text as the only label (NN/g, 2014) | **Replaced** | The NN/g piece is advice, not a measured comparison. The one measured comparison found is a format hint inside the box that vanishes against the same hint beside the box (Bargas-Avila et al., 2011a). People did **no worse** with it. Kept as `hint-inside`, the one experiment where the right answer is "no difference". |
| Small against large tap targets (Parhi, Karlson and Bederson, 2006) | **Kept** | Read in full. Error rate per target size. |
| Low against good text contrast (Hall and Hanna, 2004) | Dropped | Contrast did not significantly change retention; what changed was how readable people *rated* the page. A rating is not a stumble. |
| Something important styled like an advert (Benway and Lane, 1998) | Dropped | The original could not be reached, and the numbers that circulate (a fifth recalled the banner) are second hand. |
| Icons alone against icons with words (NN/g; Wiedenbeck, 1999) | Dropped | The measured study (Wiedenbeck) could only be read as summaries without numbers. |
| Content folded into tabs or accordions | Dropped | No measured two-version experiment found. |
| Password rules up front against after a failed try | **Replaced** | The measured version of the same idea: format rules stated before entry against only in the error after Submit (Seckler et al., 2014; Bargas-Avila et al., 2011b). Kept as `rules-first`. |
| "Read more" against links that say where they go | Dropped | No measured two-version experiment found. |
| Drop-downs against a text box for a date (Bargas-Avila et al., 2011a) | **Added** | Read in full. Six date fields, errors and time for each. |
| Pop-up calendar against drop-downs (same study) | **Added** | Same study; wrong dates for each. |
| Error message at the top of the form against next to the field (Seckler et al., 2014; Seckler et al., 2012) | **Added** | The 2014 study read in full; the 2012 one as its abstract. |

Searching also turned up studies kept out because only their abstracts could be read and the human numbers were not in them: required fields marked by colour against an asterisk (Pauwels et al., 2009), checkboxes against a list box (Bargas-Avila et al., 2011c), and the date symbols study (Christian, Dillman and Smyth, 2007, whose abstract gives 45% to 96% across a series of versions but not which version gave which).

---

## 2. How a pair is scored

- **A run** is one local on one version, from a fresh start (a local remembers nothing between runs). Every chosen local does both versions, in a shuffled order. Which locals and how many seeds are fixed on day 3 from the pilot's timing, drawn from all nine job families.
- **The measure** for each experiment is fixed below, with the people's number beside it. Where people were timed, the town is compared in **steps** (one step is one action), because a local's clock is the model's, not a person's.
- **The difference** is worse version minus better version, signed so that the people's result is positive. For the one "no difference" experiment it is simply B minus A.
- **The interval** is a 95% bootstrap interval, resampling **locals** (not runs or taps, because one local's taps are not independent), 2,000 resamples, seed 0, percentile method.
- **The verdict:**
  - **Same way:** the whole interval is above zero.
  - **Wrong way:** the whole interval is below zero.
  - **No difference:** the interval includes zero.
  - For `hint-inside`, where people showed no difference, the town **agrees** when the whole interval lies within ±10 percentage points, and is **undecided** when it is wider.
- **About as much:** the people's difference lies inside the town's interval. Reported beside the verdict, not instead of it.
- **The trust score** in the window counts experiments where the town went the people's way (same way, or agrees for `hint-inside`): "goes the way people do on N of 8". Build and held-out halves are reported separately as well.
- **Three arms:** as themselves; with no limits (reads everything, never slips or mistypes, endless patience); and with no person (the plain model, one stage, no persona). A model mistake that the engine asked again is counted apart, as `report` does.

---

## 3. The eight

People's numbers are quoted from the sources. "Better" is the version people did better with.

### 3.1 `nav-laptop` · Hidden menu against visible navigation, on a laptop

- **Source:** Pernice and Budiu, *Hamburger Menus and Hidden Navigation Hurt UX Metrics*, NN/g, 2016, and its methodology page [1]. Read in full.
- **People:** 99 people in the UK on desktop (179 in all), six real news and shopping sites, each in a hidden, visible or combined version. Remote, unmoderated, no thinking aloud.
- **What they found:** on desktop, people used the hidden menu in **27%** of the cases where they needed navigation, against **48%** for visible navigation. With the menu hidden they were **at least 39% slower**, and took 5 to 7 seconds longer before they first touched the navigation. Task success was not reported.
- **A (better):** a small site whose top bar shows its six section links as words. **B (worse):** the same site with the six links behind an icon button named "Menu" (with that accessible name, as real sites have). A search box sits in the top bar in both, as on the real sites.
- **Task:** find a fact that lives on a section page, not on the home page.
- **Measure:** share of runs that used the navigation (primary); steps to finish (secondary).
- **People's difference:** 21 points more use of navigation when it is visible; at least 39% more time when hidden.
- **Prediction, as themselves:** **same way, smaller.** A local sees the hidden menu as a button with a name, and a model knows what a button called "Menu" is for, so it will open it more readily than people, who often never looked at the icon. Some locals will go to search instead, which is how the gap shows. With no limits and with no person the gap should shrink further, because reading everything puts "Menu" on equal footing with the visible links.

### 3.2 `nav-phone` · Hidden menu against a menu partly shown, on a phone

- **Source:** the same study [1], its mobile half. Read in full.
- **People:** 80 different people on their own phones. On phones the study compared hidden navigation with a combined version (some links visible, the rest behind a menu); fully visible navigation was not tested.
- **What they found:** on phones people used the hidden navigation in **57%** of the cases and the combined navigation in **86%**, and were **15% slower** with it hidden.
- **A (better):** the same small site on a phone, three section links shown under the header and the other three behind "More". **B (worse):** all six behind an icon button named "Menu".
- **Task:** the same kind of task as `nav-laptop`, a fact on a section page.
- **Measure:** share of runs that used the navigation (primary); steps to finish (secondary).
- **People's difference:** 29 points more use of navigation in the combined version; 15% more time when hidden.
- **Prediction, as themselves:** **same way, smaller,** for the same reason as on a laptop. If the target section is one of the three shown, the combined version gives the local its words directly, which a skimming local (median reading budget 8 words) uses at once.

### 3.3 `tap-size` · Small against large tap targets, on a phone

- **Source:** Parhi, Karlson and Bederson, *Target Size Study for One-Handed Thumb Use on Small Touchscreen Devices*, MobileHCI 2006 [2]. Read in full.
- **People:** 20 right-handed people, standing, one thumb, on a touchscreen handheld. Each trial: tap a start button, then the target marked "x" among neighbouring distractors with no gap between them. 225 trials each.
- **What they found:** the share of trials that missed the target was **29.9%** at 3.8 mm, 12.9% at 5.8 mm, 5.0% at 7.7 mm, **2.8%** at 9.6 mm and 1.6% at 11.5 mm. No significant difference above 9.6 mm.
- **A (better):** a grid of 9.6 mm squares. **B (worse):** the same grid at 3.8 mm. On the bench phone (393 CSS pixels wide, about 0.17 mm per CSS pixel on a typical phone of that width) that is **57 and 23 CSS pixels.** Each square carries a letter; the target says "x"; no gaps.
- **Task:** ten trials per run, each "tap Start, then tap the square marked x", the target moving between trials.
- **Measure:** share of target taps that land on anything other than the target (primary); steps per trial (secondary).
- **People's difference:** 27.1 points more misses on the small targets.
- **Prediction, as themselves:** **same way, far smaller.** The slip model does grow with a small target on a touch screen (`town/limits.py`: the rate scales with 48 over the short side, up to three times). At the median slip rate of 4%, that is about 8% misses at 23 px against 4% at 57 px: four points, not twenty-seven. Whether four points clear zero depends on how many locals the pilot allows. With no limits there are no slips, so no difference at all. *(Note: `PLAN.md` section 3 says the slip model ignores target size. The code says otherwise; size-aware slips came with the limits from published data, 368b888. The prediction above is from the code.)*

### 3.4 `date-format` · Drop-downs against one text box with the format beside it

- **Source:** Bargas-Avila, Brenzikofer, Tuch, Roth and Opwis, *Working towards Usable Forms on the World Wide Web: Optimizing Date Entry Input Fields*, Advances in Human-Computer Interaction, 2011 [3]. Read in full (open access).
- **People:** 172 people, online, each copying five given dates (such as 17.05.1957) into all six designs, in random order.
- **What they found:** entries in the wrong format were **0%** with three drop-downs (day, month, year) and **22.3%** with one text box and "dd.mm.yyyy" to its left. But the drop-downs were slower: **6.94 s** against **3.61 s**.
- **A (better for format):** day, month and year drop-downs (the year from 1900 to 2007, as in the study). **B (worse for format):** one text box with "dd.mm.yyyy" to its left, a format check on Next, two digit day and month and four digit year required.
- **Task:** five screens per run, each "copy this date", then Next.
- **Measure:** share of dates entered in the wrong format (primary); steps per date (secondary; people were slower with drop-downs, so here the drop-downs are expected to cost more).
- **People's difference:** 22.3 points more wrong formats in the text box; drop-downs about twice as slow.
- **Prediction, as themselves:** **no difference on format** (the town gets this one wrong), **same way on steps.** A local copies "17.05.1957" exactly, and the typo model only ever changes letters, never digits or dots, so the text box will see almost no wrong formats. The drop-downs take three settings where the box takes one typing, so the steps will go the people's way. This is a known gap: people make format slips the town cannot make.

### 3.5 `date-calendar` · Pop-up calendar against drop-downs

- **Source:** the same study [3]. Read in full.
- **People:** the same 172; for the calendar, only the 126 who actually used it were counted. 28% of people never used the calendar at all, and typed instead.
- **What they found:** **18.3%** of dates entered with the calendar were the wrong date, against **2.1%** with drop-downs. The calendar took 5.03 s against 6.94 s for the drop-downs.
- **A (better):** the three drop-downs of `date-format`. **B (worse):** a text box with a calendar button beside it; the calendar has a month and a year drop-down and a grid of days, as in the study.
- **Task:** five screens per run, "copy this date", then Next.
- **Measure:** share of wrong dates, counting only dates where the calendar was used, as the study did (primary); share of runs that never opened the calendar (secondary, people: 28%).
- **People's difference:** 16.2 points more wrong dates with the calendar.
- **Prediction, as themselves:** **same way, smaller.** A slip on the grid of days lands on the next day, which is a wrong date; on a laptop the slip rate is not raised for small targets, so about 4% of day taps, plus whatever the model does to month and year. Drop-downs set a value by name, so a wrong date there needs the model to choose the wrong option. Several locals will type into the box and skip the calendar, as people did.

### 3.6 `hint-inside` · Format hint inside the box that vanishes, against the hint beside the box

- **Source:** the same study [3], versions 5 and 3. Read in full.
- **What they found:** wrong formats were **25.7%** with "dd.mm.yyyy" as text inside the box that disappears on clicking, against **22.3%** with it beside the box. The study found **no difference** between the four text box designs on format, and these two were the fastest (3.41 s and 3.61 s) with the best ratings.
- **A:** one text box with "dd.mm.yyyy" to its left (as in `date-format`). **B:** one text box with "dd.mm.yyyy" as its placeholder, gone once the box is used.
- **Task and measure:** as `date-format`: share of dates in the wrong format (primary), steps (secondary).
- **People's difference:** none (3.4 points, not significant).
- **Prediction, as themselves:** **agrees, for a reason worth knowing.** The engine shows a box's placeholder as its hint whether or not the box has been typed in, so a local never loses the hint the way a person does. With almost no format slips in either version (see `date-format`), both sides sit near zero.

### 3.7 `rules-first` · Format rules stated before entry, against only in the error after Submit

- **Sources:** Seckler, Heinz, Bargas-Avila, Opwis and Tuch, *Designing Usable Web Forms: Empirical Evaluation of Web Form Improvement Guidelines*, CHI 2014 [4], read in full; and Bargas-Avila, Orsini, Piosczyk, Urwyler and Opwis, *Enhancing Online Forms: Use Format Specifications for Fields with Format Restrictions to Help Respondents*, Interacting with Computers, 2011 [5], read as its abstract only.
- **People:** in [4], 65 people registered on copies of three real newspaper forms, 32 on the originals and 33 on versions improved by 20 guidelines. In [5], 166 people online, four ways of stating format rules.
- **What they found:** on the form whose original gave no format rules for its username and password (NZZ), **17 of 32** people's first errors were a broken format rule, against **2 of 33** once the rules were stated beside the fields; **9 of 32** submitted successfully at the first try, against **24 of 33**. The improved form also changed other things, so the first number is the one tied to the rules. [5] found that stating the rule in advance gives "significantly fewer errors and trials", and that adding an example on top of the rule did not help.
- **A (better):** a sign-up form whose username and password fields say their rules beside them (for example "6 to 20 letters or numbers" and "at least 8 characters, with a number"). **B (worse):** the same form saying nothing until Submit, then the same rules as error messages next to the fields.
- **Task:** make an account. The local chooses what to type, as a person would.
- **Measure:** share of runs that submit successfully at the first try (primary); share of runs whose first error is a broken format rule (secondary).
- **People's difference:** 45 points more first try successes with the rules stated (28% against 73%); 47 points fewer format rule errors.
- **Prediction, as themselves:** **same way, smaller.** A local who reads the rule follows it. But the model tends to invent passwords that already pass common rules (a word, a symbol, digits), so many will pass at the first try without reading anything, and the gap will be narrower than people's. Locals with a small reading budget may skim past a long rule; keep the rules short so the budget, not the page, decides.

### 3.8 `error-place` · Error messages at the top of the form, against next to the field

- **Sources:** Seckler et al., 2014 [4], read in full; and Seckler, Tuch, Opwis and Bargas-Avila, *User-friendly Locations of Error Messages in Web Forms: Put Them on the Right Side of the Erroneous Input Field*, Interacting with Computers, 2012 [6], read as its abstract only.
- **People:** in [4], the same 65. In [6], 303 people, error messages placed right, left, above and below the field, and at the top and bottom of the form.
- **What they found:** on the original Sueddeutsche form, **14 of 32** people sent the form again without correcting anything after an error, against **0 of 33** on the improved form, whose messages sat beside the fields in red with an icon. [6]: messages near the field gave significantly better performance than messages at the top or bottom of the form.
- **A (better):** a long sign-up form (longer than one laptop screen, as the newspaper forms were) whose errors appear beside each field after Submit. **B (worse):** the same form whose errors appear as one block at the top of the form after Submit, the page staying where it was.
- **Task:** make an account, with one field set up so the first try usually fails (for example a postcode that must be 6 digits, the task giving the local a full address).
- **Measure:** share of runs that send the form again without changing anything after the first error (primary); submissions until success (secondary).
- **People's difference:** 44 points more resubmissions without corrections.
- **Prediction, as themselves:** **same way.** A local sees only what is in the window, so a message at the top of a long form, with the page left at the Submit button, is off screen; the local sees the same form and may press Submit again. Next to the field, the message is in view. With no limits the gap stays, because the limit here is the window, not the reading budget.

---

## 4. The split

Four experiments are for building and fixing the bench; four are run once, on day 7, and never fixed against.

Drawn on 4 December 2026 by shuffling the eight names with Python's `random.Random(2471687181).shuffle`, the seed itself taken from `secrets.randbits(32)`, and keeping the first four for building:

| Build | Held out |
|---|---|
| `tap-size` | `error-place` |
| `rules-first` | `nav-laptop` |
| `nav-phone` | `date-calendar` |
| `hint-inside` | `date-format` |

The order of the list before shuffling was: nav-laptop, nav-phone, tap-size, date-format, date-calendar, hint-inside, rules-first, error-place.

**A weakness of this draw, said now:** `nav-phone` (build) and `nav-laptop` (held out) test the same mechanism on two devices, so a fix made for the first will reach the second. The held-out result for `nav-laptop` is therefore partly a test of how well a fix carries across devices, not wholly unseen. The two date experiments that were held out share no build partner except `hint-inside`, which uses the same text box as `date-format`.

---

## 5. Predictions at a glance

| Experiment | Half | People's difference | Town, as themselves |
|---|---|---|---|
| `nav-laptop` | held out | 21 points more navigation use when visible; 39% slower hidden | same way, smaller |
| `nav-phone` | build | 29 points more navigation use when partly shown; 15% slower hidden | same way, smaller |
| `tap-size` | build | 27.1 points more misses on small targets | same way, far smaller (about 4 points) |
| `date-format` | held out | 22.3 points more wrong formats in the text box; drop-downs slower | **no difference** on format, same way on steps |
| `date-calendar` | held out | 16.2 points more wrong dates with the calendar | same way, smaller |
| `hint-inside` | build | no difference | agrees |
| `rules-first` | build | 45 points more first try successes with rules stated | same way, smaller |
| `error-place` | held out | 44 points more resubmissions without corrections | same way |

Counted honestly, the town is predicted to go the people's way on 7 of 8, about as much on perhaps 1 or 2. The bench is there to show where these predictions are wrong.

---

## 6. How the built pages differ from section 3

Sections 1 to 5 are frozen. These are the places where building the pages (day 2, 4 December, before any bench run) departed from the descriptions above, and why. None changes a measure or a prediction.

- **Fewer trials per run.** A local's patience is counted in steps (median 9.5, from 5 to 16). Ten tap trials or five dates through three drop-downs are twenty steps, and most runs would end halfway, more often on the version that takes more steps. So a run does 6 tap trials or 2 dates, and the runner rotates through all ten positions and all five dates across runs (`?from=`). The measures are per tap and per date, as before.
- **`tap-size` has no Start button.** In the study, Start fixed how far the thumb travelled before each tap. A local's slip does not depend on travel (it lands on the nearest control), so Start measured nothing here. On the first real runs it confused the locals: two tried hiding the squares until Start, then showing them greyed out as the study did, and both stalled ("x is greyed out"). The study's people had 45 practice trials; a local has none. Each trial is now just "tap the square marked x".
- **Drop-down labels are two digits** (01 to 31, 01 to 12), where the study's showed 1 to 31. The dates to copy are written with two digits, and the browser driver chooses an option by its exact words.
- **The calendar's text box is labelled "Date"**, so the box has a name for a local as it had a place on the study's page.
- **The `error-place` form has help lines under its fields and a footer**, so it is longer than a laptop screen, as the study's newspaper forms were. The first build was 849 px tall, and the message at the top stayed in view after Create account; now it is out of view in B and the message beside the field is in view in A (tested).
- **`hint-inside` removes the hint when the box is clicked**, as the study's version 5 did. Section 3.6 says the engine shows a placeholder as a hint even after typing; on this page the hint is gone once the box has focus. The prediction does not rest on that: a local types the whole date in one step, after reading the hint.
- **Which locals and how many seeds** (section 2 left this to day 3, from the pilot's timing): four locals from each of the nine job families, 36 in all, drawn with `python -m town bench --per-family 4 --order-seed 0`, and seeds 7 and 8. That is 576 runs per arm. The pilot (32 runs, `runs/bench/pilot2-2026-12-04`) took 32 to 47 seconds a run. More locals were chosen over more seeds because the interval resamples locals.
- **One fix before any full run.** The first pilot found the model choosing "type" with no words in 20 of 153 steps, because the decision's schema did not require them. Fixed (`town/mind.py`); the second pilot had none. This changes no measure or prediction; it removes a model mistake that would have cost locals steps on every form.
- **An empty box is no date entered** (day 6, 8 December, after the first full run of the build half and before any run of the held-out half). The date pages never refuse an entry, on purpose, and log Next on an empty box as an entry; `judge()` in `bench/dates/dates.js` calls it the wrong format, and the first scorer counted it so. Sections 3.4 and 3.6 measure dates *entered* in the wrong format. The scorer now counts only dates with something in the box, and prints the empty ones on a line of their own. Only text boxes can be empty (drop-downs always hold a value), so this touches `hint-inside` and `date-format` B. In the first full run every empty box was the model's: Next pressed before typing, or the date put on a tap and dropped by the engine (fixed the same day, `town/day.py`, see [validity](validity.md) section 6). It moved `hint-inside` as themselves from undecided (+4.4, 95% -1.8 to +12.8) to agrees (+2.8, 0.0 to +7.2). No measure, prediction or verdict rule in sections 1 to 5 changed.
- **The held-out half ran with a broken drop-down** (day 7, 9 December, found after its one run). The driver read a drop-down by every option in it, so locals saw the year list stop at 1907 and never set it: `date-format` A, `date-calendar` A and the calendar in `date-calendar` B measured the driver, not the locals. The held-out score stands as run (1 of 4). The driver was fixed and checked on a page outside the bench; the two date experiments are rerun on day 11 in their own folder and reported as seen, never in place of the held-out score. The account is in [validity](validity.md) section 7.
- **Slips follow a measured curve since day 9** (9 December, after both halves had run). The slip model's growth with a small target was a guess in shape and made `tap-size` 1.7 times worse where people were 10.7 times worse (`validity.md` section 6). It now follows Parhi's curve, which is section 3.3's own source, so `tap-size` from here on checks the wiring and is no longer independent evidence about the locals. Its verdict in the kept build run stands. The pages and measures did not change. `validity.md` section 8 has the check: +20.6 points, about as much as people.

---

## Sources

1. Pernice, K. and Budiu, R. *Hamburger Menus and Hidden Navigation Hurt UX Metrics.* Nielsen Norman Group, 2016. [nngroup.com/articles/hamburger-menus](https://www.nngroup.com/articles/hamburger-menus/), methodology at [nngroup.com/articles/hidden-navigation-methodology](https://www.nngroup.com/articles/hidden-navigation-methodology/)
2. Parhi, P., Karlson, A. K. and Bederson, B. B. *Target Size Study for One-Handed Thumb Use on Small Touchscreen Devices.* MobileHCI 2006, pp. 203 to 210. [doi:10.1145/1152215.1152260](https://doi.org/10.1145/1152215.1152260), open copy as HCIL tech report 2006-11 at cs.umd.edu
3. Bargas-Avila, J. A., Brenzikofer, O., Tuch, A. N., Roth, S. P. and Opwis, K. *Working towards Usable Forms on the World Wide Web: Optimizing Date Entry Input Fields.* Advances in Human-Computer Interaction, 2011, article 202701. [doi:10.1155/2011/202701](https://doi.org/10.1155/2011/202701), open access
4. Seckler, M., Heinz, S., Bargas-Avila, J. A., Opwis, K. and Tuch, A. N. *Designing Usable Web Forms: Empirical Evaluation of Web Form Improvement Guidelines.* CHI 2014, pp. 1275 to 1284. [doi:10.1145/2556288.2557265](https://doi.org/10.1145/2556288.2557265), open copy at [research.google.com/pubs/archive/42513.pdf](https://research.google.com/pubs/archive/42513.pdf)
5. Bargas-Avila, J. A., Orsini, S., Piosczyk, H., Urwyler, D. and Opwis, K. *Enhancing Online Forms: Use Format Specifications for Fields with Format Restrictions to Help Respondents.* Interacting with Computers 23(1), 2011, pp. 33 to 39. Abstract only.
6. Seckler, M., Tuch, A. N., Opwis, K. and Bargas-Avila, J. A. *User-friendly Locations of Error Messages in Web Forms: Put Them on the Right Side of the Erroneous Input Field.* Interacting with Computers 24(3), 2012, pp. 107 to 118. Abstract only.

Dropped, for the record: Wroblewski, L. *Inline Validation in Web Forms*, A List Apart, 2009 ([alistapart.com](https://alistapart.com/article/inline-validation-in-web-forms/)); Bargas-Avila, J. A. et al. *Usable Error Message Presentation in the World Wide Web: Do Not Show Errors Right Away*, Interacting with Computers 19(3), 2007 (its result as reported in [3]); Hall, R. H. and Hanna, P. *The Impact of Web Page Text-Background Colour Combinations on Readability, Retention, Aesthetics and Behavioural Intention*, Behaviour and Information Technology 23(3), 2004.
