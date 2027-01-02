# Is the town right?

Level one built a town of locals. Level two asks whether what they do is worth acting on. A finding from Locals is only useful if a real person in that job would have run into the same thing, so this study collects every check we can make without interviews, and says plainly what each one shows.

**Status:** started 3 November 2026; the first move score added 4 November 2026; the bench's build half read 8 December 2026 (section 6); eight more experiments and a second model read 2 January 2027 (sections 11 and 12).

## 1. Model or person?

When a local fails, it can be the person they stand for, or the model playing them. A 4B model sometimes answers in ways no person could: it taps a letter that is not on the screen, or "sets" a slider without saying to what. Before level two those answers cost the local a step, so part of every "gave up" was the model's clumsiness, not the person's.

Now an answer no person could give is asked again, up to twice, and never costs a step; every run records how often (`run.json`) and `python -m town report` counts runs where a model mistake still cost a step apart from clean ones.

**What it changed.** On the first day with the change, four locals tried PixelShift's small JPG task. Three of them (a CA, a teacher and a doctor) had given up on the same task earlier the same day; now all three finished. The model was asked again five times, and none of those cost a step. Part of what looked like people struggling was the model.

## 2. Do the limits matter?

The limits (reading budget, slips, typos, patience) are what make a local human. If a local with no limits behaves the same as one with them, the limits are decoration. `python -m town ablate` runs the same locals twice on the same task, once as themselves and once reading everything, never slipping or mistyping, with endless patience.

**A short, easy task: they hardly matter.** Ten very different locals (a cook, a fabricator, two lawyers, a photographer, two engineers, an insurance agent, an ASHA worker and a teacher) made a small JPG in PixelShift:

| | Finished | Steps on average | Slips | Stuck |
|---|---|---|---|---|
| As themselves | 10 of 10 | 4.5 | 1 | 3 |
| With no limits | 10 of 10 | 4.9 | 0 | 0 |

The task is four taps on big buttons with short labels: there is little to skim, little to miss, and nobody's patience runs out in four steps. The same model decides in both runs, so it finds the same way through. On an easy screen, how a local behaves is mostly the model, and the limits only add a stumble here and there.

**A harder task: they change the outcome, the other way round.** Six locals turned five product photos into WEBP:

| | Finished | Steps on average | What happened |
|---|---|---|---|
| As themselves | 5 of 6 | 3.5 | 3 slips, 1 stuck, 1 handed the phone over |
| With no limits | 3 of 6 | 8.0 | 6 stuck, 2 handed the phone over, 1 went 30 steps and gave up |

Four of the six locals ended differently. But the locals with no limits did worse, not better. Reading everything means the model is handed PixelShift's whole wall of card text instead of the first words of each line, and a 4B model loses its way in it; with endless patience, one local circled for thirty steps. So "no limits" is not a perfect person, it is the same small model with more on its plate.

**What it means.**
- **The limits are real, and they only bite where an app is demanding:** long text, small or crowded targets, many steps. That is where real people struggle too, so it is the right place for them to bite.
- **On easy screens the town is the model's own competence.** Ten of ten is above the 78% real people reach across usability tests, so on easy screens locals are still a little too good.
- **The model is still the biggest factor.** Reading less helped the model more than reading everything helped "the person". Until the deciding part of a local is stronger, limits and model are tangled together, and what a local does on a hard screen says as much about a 4B model as about a fabricator.
- **Small numbers.** Ten and six locals, one seed each. These are first readings, not results; the tool is there to repeat them on every new task.

So the next step is the model's side of a local: a stronger model where the machine allows it, and a way of deciding that separates what a person would notice from what the model can hold in mind.

## 3. A stronger mind

If the model is the biggest factor, a better model, or a better way of deciding, should change how human the locals look. Every model here ran with its thinking switched off, so they are compared on equal terms, and each fits the 8 GB of the desktop's graphics card. Two ways of deciding are compared: one stage (the local sees the screen, after skimming, and acts), and two stages (first the local says what they actually notice, at most three to eight things depending on how they read; then they act on only those, and using something they never noticed counts as the model's mistake).

The same six locals (a cook, a fabricator, a wedding photographer, a plant engineer, an insurance agent and an ASHA worker) did both tasks, as themselves and with no limits, one seed each:

**Five photos to WEBP, the harder task**

| Mind | As themselves | With no limits |
|---|---|---|
| qwen3:4b-instruct, one stage | 5 of 6, 3.5 steps | 3 of 6, 8.0 steps |
| qwen3.5:4b, one stage | 4 of 6, 4.3 steps | 5 of 6, 4.8 steps |
| qwen3:8b, one stage | 0 of 6, 6.2 steps | 1 of 6, 23.3 steps |
| qwen3:8b, two stages | 3 of 6, 5.8 steps | 2 of 6, 24.3 steps |
| **qwen3:4b-instruct, two stages** | **5 of 6, 3.3 steps** | **6 of 6, 4.8 steps** |

**One small JPG, the easy task**

| Mind | As themselves | With no limits |
|---|---|---|
| qwen3:4b-instruct, one stage | 6 of 6, 3.8 steps | 6 of 6, 4.7 steps |
| qwen3:8b, one stage | 5 of 6, 3.7 steps | 6 of 6, 10.3 steps |
| **qwen3:4b-instruct, two stages** | **5 of 6, 4.7 steps** | **6 of 6, 4.8 steps** |

**What it showed.**
- **Bigger was worse.** qwen3:8b is built to reason before it answers; with that switched off (the only way it runs at the town's pace) it wandered. On the harder task it tapped PixelShift's home link and left the app in 4 of 6 runs as themselves and all 6 with no limits, and with no limits 12 of its answers could not be used even after asking again. It also took two to three times as long. Two stages helped it (3 of 6 instead of 0), but not enough.
- **Two stages fixed the paradox.** With one stage, the locals with no limits did worse than the locals as themselves, because the whole screen buried a 4B model. When a local first says what they notice and then acts only on that, the model is never buried: with no limits it finished 6 of 6 on both tasks. Now the limits cost something in the direction they should on both tasks: as themselves, 5 of 6 finished each time, with the slips and the looking around that real people show.
- **Closer to people, not perfect.** Two stages put the six locals at 10 of 12 (83%) across both tasks as themselves, against 78% for real people across many tasks [1]. Twelve runs is a first reading, and the benchmark is an average over different tasks, so this says the town is in the right range, not that it matches.
- **The cost is time.** Two stages ask the model twice a step, so a run takes about twice as long on the same machine.

So two stages on qwen3:4b-instruct are now the town's default (`LOCALS_STAGES=1` brings back the old way, `LOCALS_MODEL` tries another model), and the model and the person are less tangled: with no limits, the model now does the task; the limits are what make it harder.

## 4. Against real people

| Check | Real people | The town | What it says |
|---|---|---|---|
| Task completion | 78% average across 1,189 usability tasks [1] | `python -m town report` | Whether locals are too good or too poor overall |
| First action on the same screen | Android in the Wild: 715,000 recorded human runs of Android tasks, screens and actions [2] | `python -m town aitw`: 15% (below) | Whether locals go where people go |
| Typing, touch and reading | the studies in [limits](limits.md) | built into every local | Whether each local's numbers are human |

## 5. The first move, against people's

Android in the Wild records people doing tasks on Android phones: the goal they were given, every screen as an image with the words and icons a detector found on it, and what they did next. `python -m town aitw` puts a local on the same screen with the same goal and asks what they would do, the same two stages and the same prompt as a run, with slips left out so the score is what they meant to do. The answer is scored with the dataset's own rule: a tap matches when it lands in the same detected element as the human's, the element grown to 240% of its size, or within 14% of the screen of it; a scroll matches a scroll on the same axis; anything else matches the same kind of action [2]. The data is read straight from the dataset's public files, three of them (about 180 MB, from its general and single step parts), without TensorFlow.

**What was run.** The same six locals as before (a cook, a fabricator, a wedding photographer, a plant engineer, an insurance agent and an ASHA worker), each on 40 screens: the first move of 20 multi step tasks (after the demonstrator's habit of pressing home to start clean) and 20 single step tasks, as themselves and with no limits. Then the same model with no person at all, one stage, reading everything, the nearest thing to how the dataset's paper prompted PaLM 2.

| Who | Matched the human | Where a match was possible |
|---|---|---|
| The six locals, as themselves | 36 of 240 (15%) | 36 of 162 (22%) |
| The same six, no limits | 37 of 240 (15%) | 37 of 162 (23%) |
| The model, no person, one stage (two passes) | 12 of 80 (15%) | 12 of 54 (22%) |
| PaLM 2, the paper's prompt, every step [2] | 30.9% zero shot, 39.6% with five examples | 58% with five examples |

A match was possible on 27 of the 40 screens. On the rest the person did something a local cannot (pressed home or enter, swiped sideways) or tapped a place the detector found nothing at, like the empty part of a search bar; the paper reports the same gap, a third of its test episodes holding a tap on no detected element.

**What it showed.**
- **The locals are far from people on these screens, and the person they play is not why.** Fifteen per cent as themselves, fifteen with no limits, fifteen with no person at all. Playing a fabricator or an ASHA worker, reading less, deciding in two stages: none of it moved the score. What does is the model, on a screen given as scraps of detected text: a home screen's app icons arrive as "icon, shows a google", and a search bar with no words on it does not arrive at all.
- **Single step goals go better than first moves of long ones.** 22% on single step tasks, 8% on the first move of multi step ones, where the person's first move is often a tap on an unlabelled app icon or a swipe to the app drawer.
- **Some misses are sensible.** Locals never matched a person who typed (0 of 18): the person's keyboard was already in a search box the dataset does not mark, so the locals tapped the box first, or tapped a suggestion already on screen with the words they were about to type. The dataset's rule counts both as wrong.
- **Locals agree with each other.** On an average screen two thirds of the six locals gave the same answer. Different people, mostly the same move: the flattening the persona research warns about (see the [study](README.md#what-the-research-on-ai-personas-says)).
- **PaLM 2 did about twice as well**, on every step of a different split and a model many times larger. The paper's own trained agents reached 73%. A 4B model on a desktop PC is the starting point, and the number to beat.

**What it does not say.** The demonstrators were paid contractors with written instructions and a tutorial, working an emulator with a mouse [2]: the score is about finding the way, not about stumbling like a newcomer. The town's own runs read the accessibility tree, which names buttons and boxes that this dataset's screens only show as scraps of text, so locals see more in a run than here. Forty screens and six locals, one seed each.

**Next, if the score is to rise:** feed the screenshot itself to a vision model that fits in 8 GB, and give the town's own screens the same test with recorded people (`python -m town watch --for`).

## 6. The bench's build half: where the town stumbles, and why

The bench ([replications](replications.md)) rebuilds published usability experiments as two small pages, A and B, and asks whether the version that was worse for people is worse for the locals too, and by about as much. This section reads its build half: the four experiments kept for building and fixing (`tap-size`, `rules-first`, `nav-phone`, `hint-inside`). The other four are run once and never fixed against.

**What was run.** 36 locals, four from each of the nine job families, each on both versions of the four experiments with seeds 7 and 8: 576 runs per arm, three arms, all in `runs/bench/full-2026-12/`. As themselves on 6 December, with no limits from 7 to 8 December, with no person on 8 December. The known schema runaway (see the project doc) lost runs: as themselves 16, of which one resume kept 7, so **9 of 576 are lost** (`tap-size` A 2, B 6, `hint-inside` A 1); with no limits 14, all kept on one resume; with no person none. No run was rerun a second time.

| Experiment | People | As themselves | With no limits | With no person |
|---|---|---|---|---|
| `nav-phone`: runs that used the navigation | +29.0 | +69.4 (+56.9 to +81.9), same way | +63.9 (+54.2 to +73.6), same way | **+30.6 (+19.4 to +43.1), same way, about as much** |
| `rules-first`: through at the first try | +44.6 | +19.4 (+5.6 to +33.3), same way | +23.6 (+11.1 to +37.5), same way | +26.4 (+15.3 to +37.5), same way |
| `tap-size`: taps that missed the x | +27.1 | +3.5 (-0.3 to +7.3), no difference | 0.0, no difference | 0.0, no difference |
| `hint-inside`: dates in the wrong format | +3.4 (none) | +2.8 (0.0 to +7.2), agrees, about as much | +2.9 (0.0 to +6.7), agrees | 0.0, agrees |
| **Goes the way people do** | | **3 of 4** | 3 of 4 | 3 of 4 |

Points are the worse version minus the better one, signed so the people's result is positive, with the 95% interval over locals ([replications](replications.md) section 2).

**Said plainly: the first score was 2 of 4.** The scorer counted Next pressed on an empty box as a date in the wrong format. Section 3 measures dates *entered* in the wrong format, and an empty box is no date, so on day 6 the scorer was brought into line with it and now shows empty boxes on a line of their own ([replications](replications.md) section 6). That moved `hint-inside` as themselves from undecided (+4.4, -1.8 to +12.8) to agrees. It was decided before the held-out half has run and holds for both halves.

**Against the predictions** (section 5 of replications, written before anything was built): as themselves, 4 of 4 were predicted. `rules-first` went the people's way and smaller, as predicted. `hint-inside` agrees, for the predicted reason. `tap-size` came out at the predicted size, about 4 points, but that is too small to clear zero on 36 locals. `nav-phone` went the people's way but **far bigger**, where a smaller gap was predicted: the prediction's reason (a model knows what a button called Menu is for) was wrong.

### What happened in each, and whose doing it was

Every reading below comes from the pages' own record and the steps, not from what a local said.

**`nav-phone`: they see the hidden menu and choose search.** As themselves, the Menu button was among what they noticed in 70 of 72 runs of B; they opened it in 27, used the navigation in 15 (21%), and searched in 55. With no limits: noticed in all 72, opened in 40, navigation used in 22 (31%), search in 59. The plain model with no person used it in 50 (69%). People used the hidden menu in 57% of cases. So the town finds the hidden menu far less often than people, and the plain model is the closest to them. It is not the limits (+69 against +64); it is the person or the two stages, which these three arms cannot tell apart. As themselves, 36 of the 72 B runs ran out of patience, against 8 in A; 18 of those 36 had lost steps to the dropped words below, all of them in the search box.

**`rules-first`: the person breaks the rules people break; the plain model never does.** The frozen measure gives +19 against the people's +45, because many first presses of Create account were on an empty form: 5 in A and 19 in B as themselves, 33 and 48 with no limits. Almost all were the very first step (97 of 105), the notice stage had picked only the button (98 of 105), and the thought was "Tap the button to start the process": the model read a form's last button as a Start button. Where the first press had every box filled, the town is as far apart as people: as themselves 31 of 33 through (94%) in A against 17 of 30 (57%) in B, +50 points (95% +28 to +72, 16 locals with both); with no limits 93% against 48%; people 73% against 28%. This is a reading, not the score, since which runs filled every box was up to the locals. The rules they broke are human ones: usernames like "DMS" and "faraj", passwords like "1234", "pass123" and "MediPass". The plain model with no person filled every box first in 64 runs of A and 46 of B and broke a rule once (100% against 98%): it invents usernames and passwords that pass. Its +26 comes from 26 empty presses in B against 1 in A, every one of them after its words were dropped (below). **So in `rules-first` the person is what makes the town go the people's way, and the plain model goes the same way for a wrong reason.**

**`tap-size`: slips grow too little with a small target.** As themselves, 4.0% of taps slipped off the x at 9.6 mm (57 px) and 6.8% at 3.8 mm (23 px). The model also chose a square that was not the x in 2.2% and 2.5% of taps (a letter from the screen before, after the x had moved), the same on both sizes, so it adds nothing to the difference. People missed 2.8% and 29.9%. The slip model makes small targets 1.7 times worse; for people they are 10.7 times worse. With no limits and with no person nothing slips, so nothing is missed. **This one is the person's limits, and it is day 9's fix.**

**`hint-inside`: agrees, because locals copy a date exactly.** As themselves, 0 of 87 typed dates in A and 2 of 86 in B were in the wrong format ("7" for 17.05.1957, "21.12.1 963"); people made format errors in about a quarter of dates on both versions and showed no difference. The town agrees with the people's *difference* while making almost none of their errors. That is the known gap from replications 3.4: people slip on formats in ways the town cannot. Of the empty boxes (6 in A, 9 in B), 9 came after the date had been tapped into the box and its words dropped (below), and 2 were Next pressed before anything else ("Just need to press Next to get the next date"). In 25 and 31 runs a local typed the last date and said done without pressing Next; that date is never recorded, which shortens the count but treats both versions alike.

### The model's own mistakes

- **Asked again** (an answer no person could give): 22, 24 and 19 answers in the three arms; still costing a step in 2, 1 and 0 runs.
- **A silent one, found on day 6: taps that dropped their words.** On 4 December the decision's `text` was made required, because the model chose "type" with no words. Since then the model often chooses **tap** on a text box and puts the words it means to write in `text`; the engine tapped the box and dropped them. In this run that happened **944 times in 571 of the 1,728 runs (33%)**, in all three arms, none in the first pilot (before the change) and 9 in the second. (Counted again on 2 January 2027 by the rule the engine uses now, over the 1,719 runs that were kept: 891 times in 563 runs, still 33%. The exact rule behind the 944 was not written down.) Each one cost the local a step of patience and left the box empty. It is behind every empty press of Create account by the plain model, 9 of the 15 empty date boxes as themselves, and part of the giving up on the search path. (The empty presses as themselves and with no limits are the other mistake: the button pressed first.) Fixed in `town/day.py`: a tap on a text box with words of its own is read as typing them, one step as a type is, and counted in `run.json` as `taps_typed`. **Every number in this section is from before the fix.** The rerun on day 11 shows what it changes.
- **Not fixed:** pressing Create account first "to start", and saying done before the last Next. No rule says a person would not do either, and they fall on both versions alike. They are counted here so they can be watched.

### What each part is worth

- **The limits** (as themselves against no limits): the same verdict on all four. They make every one of `tap-size`'s misses (without slips nothing is missed), and patience: 147 runs gave up as themselves against 35 with no limits.
- **The person and the two stages, together** (no limits against no person): they make the hidden menu much worse than it is for people (+64 against +31; people +29), and they make `rules-first` go the people's way for the right reason, with human rule breaking where the plain model breaks none.
- **The two stages alone:** not separable with these three arms. The notice stage is behind the empty presses of Create account (it noticed only the button). A fourth arm, the person with no limits in one stage, would separate them; it is proposed for the day 11 rerun.

**So far:** the town goes the people's way on 3 of the 4 build experiments in every arm, but each arm gets there differently, and only as themselves does `rules-first` go the right way for the right reason. The bench's held-out half runs once, with the fix in, and is read in section 7.

## 7. The bench's held-out half: run once

The four experiments kept back on 4 December (`nav-laptop`, `date-format`, `date-calendar`, `error-place`), run once as themselves with the day 6 fix in, and never fixed against ([replications](replications.md) section 4).

**What was run.** The same 36 locals and seeds as the build half, 576 runs, `runs/bench/heldout-2026-12/themselves`, 9 December, 1:42 to 9:09 AM. The schema runaway lost 18; one resume, as on days 4 and 5, kept 15, so **3 of 576 are lost** (`date-calendar` B 2, `nav-laptop` A 1). No run was rerun a second time.

| Experiment | People | As themselves | Predicted |
|---|---|---|---|
| `nav-laptop`: runs that used the navigation | +21.0 | **+79.2 (+66.7 to +90.3), same way**, far bigger | same way, smaller |
| `date-format`: dates in the wrong format | +22.3 | +3.5 (0.0 to +9.0), no difference | no difference |
| `date-calendar`: wrong dates, calendar dates only | +16.2 | **no data**: no date was ever picked from the calendar | same way, smaller |
| `error-place`: sent again unchanged after an error | +43.8 | -1.7 (-11.7 to +8.3), no difference | same way |
| **Goes the way people do** | | **1 of 4** | 3 of 4 |

**Said plainly: on the held-out half the town goes the people's way on 1 of 4**, against a prediction of 3 of 4. With the build half that is **4 of 8**. The scorer correction of 8 December (section 6) moved a result here too, found on 18 December by running the old scorer over both halves: under it `date-format` would have been **same way (+10.7, +2.7 to +21.3)**, because it counted Next on an empty box as a wrong format. So the total is 4 of 8 under either scorer, but a different four: 2 and 2 before, 3 and 1 after. The correction was committed on 8 December, before this half ran on 9 December, and the corrected score is the one that counts. Two of the four held-out experiments did not measure the locals at all, because of a bug in the browser driver that the build half never touched (below). That is a result too, and the score stands as run.

**Against the predictions.** `date-format` came out as predicted: the town gets it wrong, because a local copies a date exactly (2 of 76 typed dates in the wrong format; people 22.3%). `nav-laptop` went the people's way and far bigger, the same miss as `nav-phone` in the build half; replications section 4 warned these two share a mechanism. `error-place` was predicted the people's way and is not. `date-calendar` could not be scored.

### What happened in each, and whose doing it was

**The drop-downs: a driver bug, not the locals.** Both date experiments use drop-downs: `date-format` A is three of them, and `date-calendar` A is the same page, while the calendar in its B has a month and a year drop-down. The driver read a drop-down by its `innerText`, which is every option, so the model saw the year as "a large area showing: 1900 / 1901 / 1902 ... 1907" and said, in its own words, that "the year dropdown only goes to 1907". In the 144 runs of the two A pages, locals said stuck 811 times and set a drop-down 5 times; 89 of the 91 dates they sent were the page's default, 01.01.1900. The calendar was opened in 12 runs of B and no date was ever picked from it; with it open, 36 controls were on the screen (31 days, and the month and year read the broken way), and the locals said they could not see the date to copy, though it was there. So `date-calendar` has nothing to score, and `date-format` A only scores because a drop-down cannot hold a date in the wrong format. Its secondary measure, steps per date (A 7.0, B 3.6), is the bug and says nothing. The scripted browser runs of 4 December passed on these pages throughout, because a script sets a value without reading the screen.

**Fixed in the driver, checked away from the bench.** A drop-down is now read closed: its name, the option it shows, and what opens under it (`"Year", shows "1900", opens a list of 108, from 1900 to 2007`). On a scratch page that is not part of the bench (a month and a year to choose, then Save), four locals then all named the right option and all failed: each put "March" and "1972" on a *tap* of the drop-down, and a tap opens nothing. That is the habit `typed_by_tap` answered on 8 December, so a tap on a drop-down with an option's words is now read as choosing it (`chosen_by_tap`, counted as `taps_set` in `run.json`). With both, the same four locals all finished in 3 or 4 steps (`runs/2026-12-09_115045`, before: 0 of 4; `runs/2026-12-09_115435`, after: 4 of 4). Nothing was changed on the bench's pages and nothing was tuned on its runs. The two date experiments go into the day 11 rerun in their own folder, reported as **seen**, beside this score and never in place of it.

**`nav-laptop`: they see the hidden menu and choose search.** In B, the Menu button was among what they noticed in 60 of 72 runs; they opened it in 17, used the navigation in 6 (8%) and searched in all 72. People used the hidden menu in 27% of cases and visible navigation in 48%. In A they used the visible links in 62 of 71 and searched in 51. As in `nav-phone`, the town finds a hidden menu far less often than people do.

**`error-place`: locals wait for a page that is not loading.** The form is six steps to fill and a local's patience is about nine, so the first press of Create account comes late. It failed in 54 runs of A and 59 of B. People, with the error at the top and out of view, pressed again without changing anything in 14 of 32 cases. The locals rarely press again at all (12 runs of A, 6 of B; unchanged in 4 and 3): the step after a failed press was most often **wait** ("account creation might still be processing"), in 19 of A and 23 of B, and 11 and 9 runs had no step left. In A the message sat beside the date of birth and was in view, and still the most common next step was wait. So the town makes neither version's mistake: people take no visible change as "press again"; the locals take it as "still loading", then run out of patience. That is the model's reading of a still screen and the person's patience together; three arms would be needed to say how much is each, and the held-out half is run as themselves only.

### How alike the locals are

Per version, how often two runs end the same way (done, gave up, asked, wrong done):

| | Most common end | One local, its two seeds | Two different locals |
|---|---|---|---|
| `nav-laptop` A / B | done 66% / gave up 67% | 66% / 61% | 51% / 50% |
| `date-format` A / B | gave up 61% / wrong done 54% | 83% / 56% | 44% / 37% |
| `date-calendar` A / B | gave up 64% / wrong done 43% | 83% / 53% | 47% / 35% |
| `error-place` A / B | gave up 75% / gave up 83% | 64% / 78% | 58% / 70% |

A local agrees with itself more often than with another local, by 6 to 39 points, so the person does make them differ. The gap is smallest on `error-place` (6 and 8 points), where nearly everyone runs out of patience, and largest on the broken drop-down pages, where the only choice left was a habit of the person's: to give up or to ask. Day 10 is about making them differ the way people do; this is its starting line.

**The wrong done ends** on both date B pages (39 and 30 runs) are the habit seen in `hint-inside`: the last date typed and done said without pressing Next. It shortens the count on the box pages only.

## 8. Fixing what the build half found: small targets

Day 9 of the plan: take the build experiments the town got wrong and fix the cause from a rule the published studies support. One of the four went wrong: `tap-size` (section 6). The other three went the people's way, two of them at a different size, and the reasons found on day 6 are the model's reading of a screen, not a limit a study gives a number for, so nothing was changed for them.

**The cause.** Section 6: slips made a 23 pixel target 1.7 times as likely to be missed as a 57 pixel one; people missed it 10.7 times as often. The slip's growth with size was a guess in shape (48 over the short side, at most three times), anchored on three sources but taken from none.

**The fix, from a rule.** A tap on a touch screen now slips at the local's own rate times how much more often people missed a target of that size, by Parhi, Karlson and Bederson's measured curve (29.9% at 3.8 mm, 12.9% at 5.8, 5.0% at 7.7, 2.8% at 9.6 and above; straight between, held below 3.8 mm; never above half the taps). Sizes in dp or CSS pixels are turned into millimetres at 0.17 each, as the bench pages were built. `town/limits.py`, `size_factor`; `study/limits.md` has the table. The bench pages were not changed.

**What this does to the bench, said plainly.** Parhi is the study `tap-size` rebuilds. With its curve in the engine, `tap-size` can no longer show that the locals find small targets hard on their own: it now checks that the engine applies the curve. Its verdict on the kept build run (no difference) stands as run, and the Report page says beside it that a fix has come since. A second study agrees on the size of the effect: younger adults missed 24.9% of 4.88 mm targets in Sultana and Moffatt, where the curve gives 21%; the paper has since been read in full (18 December) and the number stands. The curve was not taken from it, so it is a check, not a source.

**Checked on the bench, away from the score.** The same 36 locals and seed 7 as the build half, `tap-size` only, `runs/bench/check-slips-2026-12-09`, 9 December. The schema runaway lost 7 of 72; one resume kept 2, so 5 are lost (A 2, B 3).

| `tap-size`: taps that missed the x | A (57 px) | B (23 px) | Difference | Verdict |
|---|---|---|---|---|
| People | 2.8% | 29.9% | +27.1 | |
| Before, seed 7 of the build half | 8% of 181 | 10% of 195 | +2.3 (-1.8 to +6.4) | no difference |
| After, the check | 8% of 186 | 27% of 177 | **+20.6 (+14.1 to +27.5)** | **same way, about as much** |

The big target still misses more than people do (8% against 2.8%): a local's own slip rate on a comfortable target is about 3 to 5%, and in 2 to 3% of taps the model picks a square that is not the x (a letter from the screen before, section 6). Steps per trial did not change (1.3). The check is not the day 11 rerun: that reruns the whole build half, where the steeper curve may move the other three experiments too, since every small control on a phone page now slips more.

## 9. Less alike: two ways of looking

Day 10 of the plan: one change that makes the locals differ the way people do, from how each one notices, measured on the build half and kept only if the bench does not get worse.

**The rule, from a study.** Eye tracking of people choosing among search results found two styles [4]: **economic** people decide on the next action fast and on less information, **exhaustive** people look over most of what is there first. A later study clustered people by how thoroughly they scanned the same pages [5]. Both were read from their abstracts when this was built, and in full on 18 December. The full texts add two cautions: the first is 28 students sorted by eye, 46% economic and 54% exhaustive, and in the second the first study's rule told the groups apart only weakly (36% of the exhaustive group's trials counted as economic, against 42 to 43% in the other two). Each local gets a style from how their profile says they read: one or two seconds a label is economic (74 of 114), more is exhaustive (40) `[G]`. An economic local chooses among only the first two things they noticed, in the order a screen is read, top to bottom `[G]`; looking around a screen after being stuck, and with no limits, everyone takes in all they noticed. `town/mind.py`, `style` and `first_that_fit`; `LOCALS_STYLES=1` turns it on.

**Measured.** The style on and off, the same locals and seeds, 10 to 11 December.

| | Style off | Style on |
|---|---|---|
| Android in the Wild, 10 locals (6 economic, 4 exhaustive) on 40 screens: two locals give the same answer | 48% | **40%** |
| what two locals noticed, shared | 55% | 48% |
| matched the human | 65 of 400 (16%) | 56 of 400 (14%) |
| Build half, the 36 locals, seed 7: two runs of a page end the same way | 44% | 39% |
| `hint-inside` | undecided | undecided |
| `nav-phone` | same way (+67) | same way (+75) |
| `rules-first` | **same way (+22)** | **no difference (+8)** |
| `tap-size` | same way, about as much (+20) | same way, about as much (+20) |
| **Goes the way people do** | **3 of 4** | **2 of 4** |

Folders: `runs/aitw/2026-12-10_214401` (on) and `2026-12-10_220856` (off); `runs/bench/day10-styles-on` and `day10-styles-off`. Lost to the schema runaway: 4 and 6 of 288.

**Less alike, but the bench got worse, so it is off.** The locals did differ more, by 5 to 8 points. But on `rules-first` 37 of 72 runs never pressed Create account with the style on, against 4 of 72 with it off. The form's button is at the bottom, and the two things an economic local could choose between were always the top two, filled or not: having typed their name and email, they were still offered their name and email, and the button below never came into reach until they gave up. A person who decides on less information still moves down the form as they fill it. That is the rule as built, not the study. With the bench worse, the plan's rule applies: `LOCALS_STYLES` is off by default, and the town runs as before.

**Second try, 11 to 16 December: what they have filled goes last.** The fix follows the cause above: an economic local still takes the first two things they noticed top down, but a box they have filled or ticked goes to the end of the order, so their eyes move on down the form (`first_that_fit`). Measured on the same 36 locals and seed 7 (`runs/bench/day10-styles-on2`, stopped once by the machine and resumed; none lost to the runaway).

| Build half, seed 7 | Style off | First try | Second try |
|---|---|---|---|
| `rules-first`: runs that never pressed Create account | 4 of 72 | 37 of 72 | **4 of 72** |
| two runs of a page end the same way | 44% | 39% | **39%** |
| runs that gave up | 75 of 282 | 119 of 284 | 95 of 288 |
| `hint-inside` | undecided (+5.0) | undecided | **agrees (+3.3)** |
| `nav-phone` | same way (+67) | same way (+75) | same way (+69) |
| `rules-first` | same way (+22, 95% +3 to +42) | no difference (+8) | **no difference (+17, 95% -6 to +39)** |
| `tap-size` | same way, about as much (+20) | same way, about as much (+20) | same way, about as much (+19) |
| **Goes the way people do** | **3 of 4** | 2 of 4 | **3 of 4** |

Android in the Wild was not run again: its screens hold nothing a local has filled, so the change does not reach it, and the first try's 48% to 40% stands.

**Less alike and the bench no worse, so by the rule set before the run it is kept: on by default since 16 December** (`LOCALS_STYLES=0` runs the town as before). Said plainly, it is a tie, not a gain: the same count from a different three. `hint-inside` crossed into "agrees" and `rules-first` fell out of "same way", both by an interval's edge; the button the first try hid is found again, but `rules-first` still comes out smaller than people's +45, as it did before any style (section 6). Locals give up more often with it (95 against 75 runs), which no experiment here compares with people. The day 11 rerun of the build half runs with it on (`runs/bench/rerun-2026-12`); a few minutes of a rerun started with it off before this was read are kept apart in `runs/bench/check-rerun-styles-off-stopped` and count for nothing.

## 10. The build half again, with days 9 and 10 in

Day 11 of the plan, 16 December. The build half run again as on day 4: the same 36 locals, seeds 7 and 8, as themselves, now with slips by the measured curve (section 8) and the two looking styles (section 9). `runs/bench/rerun-2026-12`: 576 runs, one resume as always, **8 lost** to the schema runaway.

| | Day 4, before (section 6) | Day 11, after | People |
|---|---|---|---|
| `hint-inside` | agrees (+2.8, 95% 0.0 to +7.2) | **undecided** (-3.0, -10.5 to +2.2) | +3.4 |
| `nav-phone` | same way, far bigger (+69.4) | same way, still bigger (**+52.8**, +40.3 to +65.3) | +29.0 |
| `rules-first` | same way, smaller (+19.4) | same way, closer (**+27.8**, +12.5 to +43.1) | +44.6 |
| `tap-size` | no difference (+3.5) | **same way, about as much** (+24.6, +17.0 to +32.3) | +27.1 |
| **Goes the way people do** | 3 of 4 | **3 of 4** | |

**What moved, said plainly.** The count did not: 3 of 4 before and after, a different three. `tap-size` came in, as the day 9 check said it would; it comes from the same study as the slip curve, so it checks the wiring, not the model (section 8). `hint-inside` went out: its difference is about as small as people's, but now on the other side of zero, and many runs still end in a wrong DONE (33 and 25 of 72). `nav-phone` and `rules-first` both moved toward people, `nav-phone` by 17 points and `rules-first` by 8, without anything aimed at them. With the held-out half unchanged, **the Report page still says 4 of 8**, now read from this folder. (Since 2 January 2027 the page shows the first runs only, all sixteen of them: 8 of 16. A rerun of experiments that have been seen stands beside the first run and never replaces it.)

**The two date experiments, seen** (`runs/bench/check-seen-dates-2026-12`, the same 36 locals and seeds, 280 of 288 runs; not resumed, since a seen run is never scored in place of the held-out half). `date-format`: no difference again (0% and 0% of 53 and 80 dates), where people differ by +22. `date-calendar`: **still no data**. The 9 December fix reads a drop-down closed, and on the scratch page that was enough, but on the bench's own page most locals still do not take the three drop-downs for a place to enter a date: in 53 of 72 runs no option was ever chosen, 338 steps were "stuck", and the reasons say there is "no text box to type into". 46 of the 54 dates sent were the page's default, 01.01.1900. On the calendar page 74% never opened the calendar (people 28%). Not fixed here: it is found on a seen run, and the held-out score stays as run.

**The plan these checks followed**, `PLAN.md` (4 to 16 December 2026: sections 6 to 10 here, `study/replications.md`, `study/panel.md`), was deleted when it ended; it is in git at 8b9c07c, the commit before. Left open from it: a fourth arm, the person with no limits in one stage, to tell the person and the two stages apart (section 6; since run on the second eight, section 11); locals that take a drop-down for a place to enter a date (above); and a judge that passes the panel's own tests (`study/panel.md` section 6).

## 11. The second eight: run once

Eight more published experiments, all held out, chosen and predicted on 18 December before any page was built ([replications-2](replications-2.md)), built and tagged on 19 December (`bench-second-eight`, 727eeed), and run once in four arms from 19 to 22 December. Nothing in the engine, the prompts or the pages changed between the tag and the last run.

**What was run.** The same 36 locals and seeds as before, `runs/bench/second-2026-12/`, 1,152 runs an arm (section 2 of the file says 576, which was half of it: a slip in the sum, not in the design). The fourth arm is the one section 6 left open: the person, no limits, one stage. A run that ended in an error got one more try, a rule written down before any result was read, and counts as lost if that failed too. **Lost for good: 4 as themselves, 28 with no limits, 0 with no person, 16 in one stage**, all of them an empty or cut-off answer (the schema runaway), and 36 of the 48 in `running-total`. The bench prints its table when it ends, so each table was seen before those second tries; they changed no verdict. Two scorers that share no scoring code agree on every count and difference, and on every verdict but one, `layered` as themselves (below).

**Said plainly: as themselves the town goes the people's way on 4 of 8**, against a prediction of 7. Betting on the usual design advice every time gets 6. With the first eight that is **8 of 16** from first runs, against a prediction of 14. Three of the 8 come from the build half, so on the twelve experiments held out it is 5, against a prediction of 10.

| Experiment | People | As themselves | Predicted |
|---|---|---|---|
| `running-total`: first answers that add up | +8.3 | -11.8 (-38.2 to +14.7), 17 locals, **no difference** | same way |
| `whole-tree`: steps to the industry | +60% | +6% (-1 to +14), **no difference** | same way, smaller |
| `short-text`: steps to the right answer | +72% | +24% (-0.3 to +56), **no difference** | same way, smaller |
| `layered`: right answers | +16.0 | +11.1 (0.0 to +20.8), **no difference**, on the line | same way, least sure |
| `grouped-results`: steps to the right page | +36% | +16% (+6 to +30), same way | no difference |
| `ballot`: contests left blank | +12.9 | +100, only 5 locals, same way | same way, smaller |
| `menu-depth`: products found | +13.0 | +22.2 (+12.5 to +33.3), same way, about as much | same way, larger |
| `warning-stop`: sign-ins sent to the fake page | +45.0 | +54.2 (+41.7 to +66.7), same way, about as much | same way, smaller |
| **Goes the way people do** | | **4 of 8** | 7 of 8 |

Points, or percent more steps for the three studies that timed people; the worse version minus the better, signed so the people's result is positive, 95% over locals.

Two of these verdicts are weaker than they look. **`layered` depends on the seed of the bootstrap:** the frozen seed puts its low end at 0.0, while 65 of the first 100 seeds, and the second scorer, would have called it "same way". The frozen rule counts, so the score stays 4. **`ballot` counts as agreeing on five locals**, because on A only 6 of 72 ballots were ever recorded (below).

**The predictions were right on 3 of 8 verdicts** (`ballot`, `menu-depth`, `warning-stop`). Only `menu-depth` was right about the size too: the other two were predicted smaller than people's and came out larger.

### The four arms

| Experiment | People | As themselves | No limits | One stage | No person |
|---|---|---|---|---|---|
| `ballot` | +12.9 | +100.0, same way | +84.3, same way | +87.5, same way | +97.9, same way |
| `grouped-results` | +36% | +16%, same way | +18%, same way | +56%, same way | +89%, same way |
| `menu-depth` | +13.0 | +22.2, same way | +45.8, same way | +36.1, same way | +38.9, same way |
| `warning-stop` | +45.0 | +54.2, same way | +75.0, same way | +75.0, same way | 0.0, no difference |
| `layered` | +16.0 | +11.1, no difference | +23.6, same way | +27.8, same way | +1.4, no difference |
| `short-text` | +72% | +24%, no difference | +43%, same way | +111%, same way | -13%, no difference |
| `running-total` | +8.3 | -11.8, no difference | -7.6, no difference | -8.3, no difference | -2.8, no difference |
| `whole-tree` | +60% | +6%, no difference | +12%, no difference | -9%, no difference | **-51%, wrong way** |
| **Goes the way people do** | | **4** | **6** | **6** | **3** |

`short-text` with no limits is on the line too: 21 of the first 100 seeds would call it no difference, which would make that arm 5 of 8.

**What each part is worth.** The counts alone cannot say, so the arms were compared local by local. This was not planned before the runs: read it as a lead, not a result. It is 24 comparisons, and about one in twenty would clear zero by luck.

- **The person** (one stage against no person: the same model, limits and stage) moved four of the eight, all four toward people: `warning-stop` by 75 points (+62.5 to +86.1), `layered` by 26 (+8.3 to +44.4), and `short-text` and `whole-tree` by 124 and 43 points of percent. Nothing it moved went the other way. This is the clearest sign so far that playing someone is worth something on a page. Until now the person had mostly made little difference (sections 2 and 5), or a gap too big (the hidden menu, section 6).
- **The two stages** (no limits against one stage) moved two, both to a smaller gap: `grouped-results` and `ballot`. This one is blunter than it looks, for a reason given below.
- **The limits, and the looking styles that go with them** (as themselves against no limits) moved two, both to a smaller gap: `menu-depth` and `warning-stop`, each nearer the people's size. They also end runs early: 47% of runs as themselves gave up or asked for help, against 21% with no limits, 19% in one stage and 10% with no person.

### What happened in each, and whose doing it was

The misses first. Every reading comes from the pages' own record and the steps.

**`running-total`: they can add; the engine keeps them from the boxes.** The prediction said a small model gets sums wrong. It never did: over all four arms, every one of the 298 first answers with all five boxes filled added up to 100, with the Total line or without. What fails is filling them, and that is the engine's doing. All five boxes were on the first screen in every run. As themselves, 28 of the 36 locals have the economic style (section 9), which leaves them two of the things they noticed to choose between. Of their 110 runs, 102 scrolled for boxes that were already in front of them ("I need to see all five categories to assign percentages. I only see two so far"), 81 never sent an answer, and 3 sent a first answer with every box filled. Of the 31 runs of the other eight locals, 5 scrolled, 2 never sent, and 8 had every box filled. Section 9 kept that style because the bench got no worse with it; this is what it costs on a form. Over all the locals, 32 of the 58 first answers had every box empty. With no limits the style is off, but in 70 of 119 runs the notice stage named one thing only, the Next button, and 60 of the 113 first answers were empty. In one stage, with neither, 125 of 134 first answers had every box filled, and with no person 140 of 142. So this page measured how the engine narrows what a local looks at, not the running total.

**`whole-tree`: the open list helps a model that reads everything.** People were slower with the whole tree in view. The plain model is twice as quick with it (4.3 steps against 8.8, where 4 is the shortest way). On the open list it made 2 wrong choices in 290. On separate pages it made 59 in 397 and tapped the trail back up 59 times, 42 of them on the name of a group it had already come through. With the person in, the gap goes away but does not turn round: as themselves only 19 of 71 and 13 of 72 runs found the industry at all.

**`layered`: most answer without reading.** As themselves, 55 of 72 on the full policy and 53 of 72 on the summary answered at the first step. The plain model did so in all 72 on the summary, so the habit is the model's. Right answers on the full policy were 25%, which is what guessing among four gives; people were near 95%. From the summary, 53 of 68 answers were a wrong guess at a fact ("Email is the best way to ask for a copy of my data") and only 5 were "It does not say". The full policy was opened in 11 of 72 runs as themselves, and never in the other three arms. The prediction feared that most would follow the link.

**`short-text`: the same habit, and part of the people's reason.** As themselves 47 of 72 runs on the short page and 41 of 72 on the long one never scrolled. Those who got it right took 1.8 steps on the short page and 2.8 on the long one: about half of the extra step was scrolling, as the prediction said, and half was saying they were stuck. With 40% and 50% of the runs never getting the right answer, the gap did not clear zero.

**`ballot`: the people's mistake, made by nearly everybody.** Of the people who picked contests from a main page, 8 of 32 recorded their ballot too soon, in several cases with no choice made at all, and the study explains its blank contests by them. Locals do the same, and hardly vote there at all: on B, 3 of 72 runs made a choice, 58 went to "Go to Record vote" at the first step, and 66 of the 68 recorded ballots were blank. Every arm did the same, the plain model too. They read a button that names the end of the task as the way to do the task, as they did with Create account in `rules-first`. On A, 49 of 72 had chosen in both contests, but only 6 recorded the vote: of the other 43, 26 went back into a contest they had already filled, and 41 gave up or asked for help. So ballots never recorded were 92% on A and 6% on B, where people had 6.3% and 12.5%: the secondary measure goes the other way. (Corrected on 2 January 2027: this paragraph and the Report page used to say that locals did not have the people's reason. They did. What differs is how often.)

**`warning-stop`: the person heeds a page that stops them.** When the warning filled the page, 19% as themselves still sent their sign-in (people 45%). When it was a small note, 74% did (people 90%). The plain model sent it in 96% of runs on both versions, so it is the person that makes a local stop. Stopping was not always caution: 12 of 72 runs pressed "Leave this site", 9 of them because they did not trust it, and 29 went back from the warning, nearly always to look for the order. The note was on the sign-in page for every local, but seven of the 36 read fewer than five words of a line and were cut off before "fake". It made no difference: 10 of their 14 runs sent the sign-in, and 43 of the other 58.

**`menu-depth`: trial and error, cut short.** As predicted. As themselves only 7 of 72 runs got to any product at all through four levels, against 64 through two.

**`grouped-results`: the prediction was wrong, and the town was not.** We said a local could not tell which results sit under which heading. They found the page in 40 of 72 runs with groups and 27 with one list, opening about as many wrong pages either way (0.9 a run).

### A fault of our own in the notice stage

Found while reading these runs. It is not fixed, and the scores stand as run. The notice stage asks for the letters of the things a local notices. On a page that is mostly words the model often names the words instead ("About this policy", "Who can have an account"). The engine keeps only letters, so what they noticed is thrown away and the local chooses from the whole screen, as in one stage. Nothing usable came back in 16% of steps as themselves and 20% with no limits, most in `warning-stop` (42% and 50%), `layered` (30% and 50%) and `short-text` (30% and 57%). The replies were not kept, so on 2 January 32 first steps were asked again with the same words and seeds, 16 for each of the two models in section 12. Thirteen came back with nothing usable, every one a list of words from the page (one had the letters as well, written in a way the engine does not read).

It has been there since two stages became the default on 3 November, so sections 6 to 10 carry it too: 11 to 26% of steps in the five earlier and later folders of this model that were counted. It blurs the line between two stages and one, which is why that comparison is blunt. It does not touch the two arms with one stage, so what is said above of the person stands.

### Five kept runs on a page with a piece missing

Found on 2 January, by reading the browser's own list of failed files (`failed` in `observed.json`) in all 10,075 kept runs behind sections 6, 7, 10, 11 and 12. In five of them Windows had no network buffer left (`net::ERR_NO_BUFFER_SPACE`), and a script or a stylesheet of the page never arrived; three opened on a screen with nothing on it. As themselves: `rules-first` A priya s8, `grouped-results` A afreen s8 and pooja s8. With no person: `rules-first` B faizan s8. With gemma (section 12): `nav-laptop` B faizan s8. The bench calls a run lost only when it ends in an error, so it kept them, and they stay in the scores. Scored again without them, the four verdicts they touch are the same. The bench does not look for this yet.

### Is it better than guessing?

- **On direction, no.** The usual advice gets 6 of 8. The town gets 4 as itself, and 6 in two arms. Those two are not the advice repeated, since the advice misses `layered` and they do not, but they are not ahead of it either.
- **On size, hardly.** On these eight the town's average miss is 31.5; saying "no difference" every time misses by 32.9. Over the 15 of 16 experiments with a number it is 31.0 against 30.3. (Points and percent are mixed in this average, so it is only good for comparing two guesses over the same list.)
- **Did the model know the answers?** Asked cold before the run, by name, it claimed to know three of the eight studies (`grouped-results`, `warning-stop`, `whole-tree`), made up their numbers, and had `whole-tree` backwards. Asked which design did better without naming the study, in both orders, it chose the people's answer both times on two (`grouped-results`, `running-total`); on the other six it gave the same option number when the order was swapped, so it was picking a place, not an answer. It said it did not know the two invented studies put in as a check. Every question and answer is in [replications-2-cold.json](replications-2-cold.json).

## 12. Another small model

Everything above is one model, `qwen3:4b-instruct`. All sixteen experiments were run once more as themselves with a model of about the same size from another family, `gemma3:4b`, on the same engine, from 23 to 30 December (`gemma-build-2026-12`, `gemma-heldout-2026-12`, `gemma-second-2026-12`). Two others were tried first on single runs and left out: `llama3.2:3b` finished 1 task of 6 and `granite4.1:3b` none of 6.

The first runs of the first eight were made before the measured slips and the looking styles, so they are no fair partner. The build half had been run again with both in (section 10). The held-out half was run again too, on 30 December (`check-qwen-heldout-rerun-2026-12`, 576 runs, none lost). Its experiments had been seen by then, so **it stands beside the first score, 1 of 4, and never replaces it.**

| Goes the way people do | `qwen3:4b-instruct`, same engine | `gemma3:4b` |
|---|---|---|
| First eight, build half | 3 of 4 | 3 of 4 |
| First eight, held-out half | 2 of 4 | 1 of 4 |
| Second eight | 4 of 8 | 2 of 8 |
| **All sixteen** | **9 of 16** | **6 of 16** |

**Gemma lost far more runs, and not at random:** 59 of 1,152 on the first eight and 166 of 1,152 (14%) on the second, against 8 and 4 for qwen. Most (162 of 225) ended because the model repeated itself until Ollama stopped it, which the engine does not try again within a run, as it does for qwen's blank answers. `menu-depth` lost 48 of its 144 runs and `ballot` 40.

| Experiment | People | Qwen, same engine | Gemma |
|---|---|---|---|
| `nav-phone` | +29.0 | +52.8, same way | +57.1, same way |
| `nav-laptop` | +21.0 | +87.5, same way | +43.1, same way |
| `tap-size` (checks the wiring, section 8) | +27.1 | +24.6, same way | +14.3, same way |
| `rules-first` | +44.6 | +27.8, same way | 0.0, no difference (a floor) |
| `hint-inside` | +3.4 (none) | -3.0, undecided | 0.0, agrees, 7 locals |
| `error-place` | +43.8 | +9.7, same way | no data |
| `date-format` | +22.3 | 0.0, no difference | +2.5, no difference |
| `date-calendar` | +16.2 | no data | -75.0, wrong way, 4 locals |
| `warning-stop` | +45.0 | +54.2, same way | +47.2, same way |
| `short-text` | +72% | +24%, no difference | +29%, same way |
| `grouped-results` | +36% | +16%, same way | +9%, no difference |
| `menu-depth` | +13.0 | +22.2, same way | +13.0 (-6.5 to +32.6), no difference |
| `ballot` | +12.9 | +100.0, same way, 5 locals | -25.0 (-50.0 to +2.5), no difference, 10 locals |
| `layered` | +16.0 | +11.1, no difference | +1.4, no difference |
| `running-total` | +8.3 | -11.8, no difference | 0.0, no difference (a floor) |
| `whole-tree` | +60% | +6%, no difference | 0%, no difference (a floor) |

**What it showed.**
- **Four go the people's way with both models:** the two hidden menus, `warning-stop`, and `tap-size`, which only checks the wiring. The hidden menus are too big with both. `warning-stop` is the only one that goes the people's way by about as much with both.
- **Four of gemma's are floors, not findings.** On either version, nobody got through `rules-first` or `running-total` at the first try, sent the `error-place` form at all, or found the industry in `whole-tree`. Those pages say the model cannot do the task, not that the design makes no difference. In `running-total` 132 of its 135 first answers had every box empty.
- **Gemma mostly worked in one stage, so the two were not quite on equal terms.** Its notice stage gave back nothing usable (section 11) in 81% and 63% of steps on the two halves of the first eight and 38% on the second, against 14 to 16% for qwen. The looking styles choose among what was noticed, so they had that much less to work on.
- **Pressing the last button first is not only the notice stage's doing.** Qwen fills the form in when it sees the whole screen (section 11, one stage). Gemma pressed Next on the empty form at its first step in 130 of 137 runs, and only one of the 137 had been narrowed at all.
- **The same test gave two verdicts.** `error-place` was no difference on 9 December (-1.7) and same way on 30 December (+9.7, +1.6 to +19.4, 31 locals), a fifth of the people's gap. The engine had changed in between, and nothing here says which change did it, or whether any did.

Compared local by local on the second eight (not planned before the runs), no difference between the models clears zero but `ballot`, on two locals. So 9 against 6 does not say that one is the better stand-in.

**What sections 11 and 12 leave.** A town built on a 4B model gets the direction right about half the time, no better than a designer's rule of thumb, and the size no better than a guess of "no difference". It has something to say where a design stops someone or hides a way through. It has nothing to say where a design works through reading before answering, or through a form that has to be seen whole. Part of that is the engine's fault, not the model's: the notice stage drops what a local noticed in words or names only the last button, and an economic local is left two things even in a form. None of it is fixed here, and a fix cannot be proved on these sixteen experiments, since they have now been seen.

## Sources

1. Sauro, *What Is A Good Task-Completion Rate?* [MeasuringU](https://measuringu.com/task-completion/)
2. Rawles et al., *Android in the Wild: A Large-Scale Dataset for Android Device Control*, NeurIPS 2023 Datasets and Benchmarks. [arXiv:2307.10088](https://arxiv.org/abs/2307.10088), [data](https://github.com/google-research/google-research/tree/master/android_in_the_wild)
3. Kuric, Demcak, Krajcovic, *What Would GPT Click: Practical Effects of Human-AI Behavioral Misalignment and the Cost of Synthetic Participants in User Experience*, 2026. [arXiv:2605.18302](https://arxiv.org/abs/2605.18302)
4. Aula, Majaranta, Räihä, *Eye-Tracking Reveals the Personal Styles for Search Result Evaluation*, INTERACT 2005, pp. 1058 to 1061. [dblp](https://dblp.org/rec/conf/interact/AulaMR05)
5. Dumais, Buscher, Cutrell, *Individual Differences in Gaze Patterns for Web Search*, IIiX 2010, pp. 185 to 194. [Microsoft Research](https://www.microsoft.com/en-us/research/publication/individual-differences-in-gaze-patterns-for-web-search/)
