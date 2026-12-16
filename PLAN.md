# Locals: the plan to 16 December 2026

Written 4 December 2026, at Mosam's asking: make Locals good enough that a research paper about it would be worth writing. These twelve days are about the tool itself. Writing the paper is a task for another day. Twelve working days, Saturday 5 to Wednesday 16 December. **On 16 December this file and the README's "weeks ahead" section are cleaned away** (day 12); the history stays in git.

---

## 0. Starting a session

### For Claude (every session, in this order)

1. Read **the log (section 7)** first, then **today's day in section 4**.
2. Read `D:\Garage\docs\projects\Locals.md` (the traps and the "do not break" list) and `study/validity.md` (what is already measured).
3. Check the real state: `git log --oneline -5`, `git status`, then `.venv\Scripts\python.exe -m unittest discover -s tests -t .`. The count must match the last log entry (**170** on 4 Dec).
4. Build, test, then **run it for real** on the machine. A unit test of a module is not a test of the bench.
5. After a run: unload the model (`keep_alive: 0`, see the project doc) and stop anything you started. AMINAL shares Ollama.
6. Commit and push to `master` once green (his standing instruction). No AI attribution in any commit.
7. Update this file: tick the day in section 4, the README's weeks ahead, the log, and **"First thing next session"** at the bottom.

### For Mosam

- Start a session with **"Locals, continue PLAN.md"**.
- A new idea: just say it. It goes into section 6 with a day, or after the 16th.
- What only you can do is in section 5. It is short on purpose.

---

## 1. The goal

**The question:** do the locals stumble where real people stumble?

Locals already says how close it is in a few places (78% completion, 15% on Android in the Wild), but none of those asks what someone testing an app cares about: **if a design is worse for people, is it worse for the locals too, and by about as much?** That is the gap between a demo and a tool.

**How, without live interviews** (his rule, 3 Nov): usability research has many published experiments where people used two versions of a design and one was measurably worse. Hidden menus against visible ones, placeholder text against real labels, small tap targets against big ones. Each one is a known answer, measured on real people. We rebuild a set of them as two-version pages we control, send the locals through both, and compare. Nobody's time is needed, and the human side is already published.

**What Locals gains:**

1. **A bench that checks the town against people.** `python -m town bench` reruns it after any change to the model or the engine.
2. **A trust score in the window:** the Report shows "goes the way people do on N of 8".
3. **A better town:** where the bench shows the locals going wrong, the engine is fixed from rules, and the bench says whether the fix helped.

---

## 2. The rules

1. **No live interviews.** The human side comes from published studies only (his call, 3 Nov).
2. **Predictions before runs.** Day 1 writes each experiment's human result and the town's predicted direction into `study/replications.md` and commits it. The predictions do not change after the first full run.
3. **Half the experiments are held out.** Four are for building and fixing the bench, four are run once, on day 7, and never fixed against. A fix comes from a rule (a trap in a driver, a page bug, a limit the studies support), never from wanting a number.
4. **Every number traces to a run folder** in `runs/bench/`.
5. **Report failures as plainly as successes.** An experiment the town gets wrong is a result.
6. **One model, one machine:** `qwen3:4b-instruct`, two stages, the RTX 4060. Another model only as a named comparison. The hiring panel's judge is the one named exception: `qwen3:8b`, compared with 4b in its own test 5.
7. **Bench runs stay out of the town's report** (`runs/bench/`, like `runs/ablation/`).
8. **The README stays short.** The weeks ahead section is the only temporary addition, and it goes on 16 December.

---

## 3. Where Locals stands on 4 December 2026

| Thing | Value |
| --- | --- |
| Tests | **133 green**, about 9 s |
| Town | 114 locals, 9 job families, limits from published data |
| Completion | 83% across 12 runs as themselves (two stages) against 78% for people across 1,189 tasks |
| Ablation | Limits barely matter on easy screens; on a hard one they cost in the right direction (two stages) |
| Android in the Wild | 15% first moves matched (22% where possible); no limits 15%, no person 15%: the model is the ceiling |
| Homogeneity | Two thirds of locals give the same answer on an average screen |
| Known weak spots | Small numbers (6 to 12 locals, one seed); graders in rooms are kind; slips grow on small touch targets but only up to three times (people: about ten times, see `study/replications.md` 3.3); typos never touch digits |

---

## 4. The days

### Week 1 · Sat 5 to Sun 6 Dec

**Day 1 · Sat 5 Dec · Choose the experiments** [x] (done 4 Dec)
- Pick **8** from the candidates below. One qualifies when: the source is public, it measured real people on two versions, the result is a number (success, errors, time or steps), and the difference is something a local can perceive (words, layout, size, contrast, steps). Nothing that needs eye tracking.
- Write for each in `study/replications.md`: source, the human numbers, the A and B pages to build, the measure, the predicted direction. Split into 4 build and 4 held out (by coin, written down). How a pair is scored: the difference between A and B with a 95% interval, and whether it goes the human way.
- Commit before anything is built.

Candidates (verify each on the day, drop any that fail the test above):
1. Hidden menu against visible navigation (Pernice and Budiu, NN/g, 2016)
2. Errors shown as you type against only after Submit (Wroblewski, 2009)
3. Placeholder text as the only label against a label above the box (NN/g, 2014)
4. Small against large tap targets (Parhi, Karlson and Bederson, 2006; Henze et al., 2011)
5. Low against good text contrast (Hall and Hanna, 2004)
6. Something important styled like an advert (Benway and Lane, 1998, banner blindness)
7. Icons alone against icons with words (NN/g icon usability)
8. Content folded into tabs or accordions against shown on the page
9. Password rules shown up front against only after a failed try
10. "Read more" links against links that say where they go

**Day 2 · Sun 6 Dec · The bench pages** [x] (done 4 Dec)
- `bench/`: a small static site, one folder per experiment, `a.html` and `b.html`, plain HTML and CSS, the same content and goal in both, only the one thing changed.
- A task card per experiment in `tasks/bench/*.toml`, served locally through the card's `serve` field, with a check that knows when the goal is done.
- A test that every card loads, both versions have the same goal text, and the check fires on a scripted perfect run.

### Week 2 · Mon 7 to Sun 13 Dec

**Day 3 · Mon 7 Dec · The bench runner, and a pilot** [x] (done 4 Dec)
- `python -m town bench`: every experiment, both versions, the chosen locals and seeds, in a shuffled order, into `runs/bench/<date>/`. Resumable after a stop. `--arm themselves|no-limits|no-person`.
- `python -m town bench --score`: the table, read from the run folders.
- Tests with the fake app and the scripted model.
- Pilot: the 4 build experiments, 4 locals, 1 seed. Measure the time per run and size the full run so all three arms fit in about 24 hours of machine time.

**Day 4 · Tue 8 Dec · Full run, as themselves** [x] (done 6 Dec)
- The 4 build experiments, locals from all nine families, the seeds the pilot allows. Overnight. Fix only real bugs (drivers, pages), each written in the log.

**Day 5 · Wed 9 Dec · With no limits, and with no person** [x] (done 8 Dec)
- The same two more times: no human limits, and the plain model with no person. Overnight.

**Day 6 · Thu 10 Dec · Read the build half** [x] (done 8 Dec)
- Per experiment: did the town go the human way, how big, where it failed, and whether the failure was the model or the person. Count the model's own mistakes apart, as `report` does.
- What each part is worth: limits, person, two stages.
- Write it into `study/validity.md`, section 6.

**Day 7 · Fri 11 Dec · The held-out half, once** [x] (done 9 Dec)
- Run the 4 held-out experiments, as themselves, once. Score it. Never fix against it.
- How alike the locals are: per experiment, how much their outcomes differ.

**Day 8 · Sat 12 Dec · The trust score in the window** [x] (done 9 Dec)
- The Report page shows the bench result ("goes the way people do on N of 8"), read from the latest bench run.
- One line in the README's "Why trust it", linking `study/replications.md`.
- `docs/make_data.py` rerun if the site's Report changes.

**Day 9 · Sun 13 Dec · Fix what the bench found** [x] (done 9 Dec)
- Take the build experiments the town got wrong. For each, find the cause in the engine and fix it from a rule the published studies support. The likely first one: slips that ignore target size (the tap target experiment will show it).

### Week 3 · Mon 14 to Wed 16 Dec

**Day 10 · Mon 14 Dec · Locals less alike** [x] (done 16 Dec: second try less alike, bench 3 of 4 as before, on)
- Two thirds of locals give the same answer on an average screen. Try one change that makes them differ the way people do (how each local notices, from their limits and habits), and measure it on the build half. Keep it only if the bench does not get worse.

**Day 11 · Tue 15 Dec · Rerun and check** [x] (done 16 Dec: 3 of 4 again, a different three; Report still 4 of 8)
- Rerun the build half with days 9 and 10 in. Say plainly what moved.
- Rerun `date-format` and `date-calendar` with the drop-down fix (9 Dec), in their own folder, reported as **seen**: never in place of the held-out score (`study/validity.md` section 7).
- Every number in `study/validity.md` and the window traced to a run. The project doc brought up to date. Tests green.

**Day 12 · Wed 16 Dec · Clean up** [ ]
- Remove the README's "weeks ahead" section and delete this file. Write one line in `study/validity.md` saying where this plan is in git (the commit before the delete). Commit and push.

### Beside the bench: the hiring panel

Added 4 Dec at his call ("start now, beside the bench"), after the portfolio run gave verdicts like "no real projects": the town can say whether a recruiter finds the résumé, not whether the work holds up. The panel reads everything by code, judges the work on what published studies say employers check, and compares the candidate with twenty other junior portfolios. Everything is in `study/panel.md`; its sections 1 to 5 are frozen once committed, like `replications.md`. It may push the bench's last days back a little (his call, 4 Dec). If it is not done by the 16th, this part moves to `study/panel.md` section 6 before the plan is deleted.

**P1 · Fri 4 Dec · The study** [x] (done 4 Dec)
- `study/panel.md`: the two employer studies (Marlow and Dabbish 2013; Oliveira, Souza and Figueiredo 2024), seven criteria each with its source, how the panel works, the rule for the reference set, and five tests with predictions. Committed before anything is built.

**P2 · Sat 5 Dec · The collector** [x] (done 4 Dec)
- `town/panel.py` collects, by code, no model: the site's pages on the same host, the résumé, every linked repository through the GitHub API (owner or fork, the candidate's commits and dates, contributors, languages, test files, last CI run, stars, README), merged pull requests to other people's repositories, live demos fetched once. Saved as `runs/panel/<date>/<site>/evidence.json`, every fact with an id.
- Tests on a saved fixture (no network): ids are stable, a fork is never counted as owned, an empty criterion stays empty.

**P3 · Sun 6 Dec · The judge** [x] (done 6 Dec)
- One criterion at a time with `qwen3:8b`: a mark from 1 to 5 with the evidence ids, dropped by the takes' checks when it has none. Pairwise comparison, both orders, a pair counts only when both agree.
- `python -m town panel https://www.mosambiswas.com/` runs it on his site. Unload the model after.

**P4 · beside week 2 · The reference set** [x] (done 7 Dec)
- Draw the twenty by the rule in `study/panel.md` section 4, seed recorded in its section 6. Collect them into `runs/panel/reference/` (git ignores it; no names anywhere public).

**P5 · beside week 2 · The tests** [x] (done 9 Dec: fails tests 1 and 3, so no verdict)
- Run tests 1 to 5 of `study/panel.md` section 5. Report each against its prediction, failures as plainly as passes. The panel shows a verdict only if tests 1 to 3 pass.

**P6 · after P5 · The answer** [x] (done 16 Dec: counts only, no verdict)
- His site through the panel against the twenty: per criterion "ahead of N, behind N, unsure on N", with the evidence. Then, if it passed, a Panel page in the window.

---

## 5. Owed by Mosam

- **Any day, optional:** if a candidate experiment is something you have seen in your own apps, say so.

---

## 6. Ideas that join later

New ideas go here with a day, or after the 16th.

- Writing the paper (another day, his call, 4 Dec).
- **Day 11:** a fourth arm, the person with no limits in one stage, so the person and the two stages can be told apart (day 6 could not: `study/validity.md` section 6). About 6 hours.
- A vision model on the screenshot for Android in the Wild, if one fits beside everything in 8 GB.

---

## 7. Log

**4 Dec.** Plan written. Tests 133 green. The README gains a temporary "weeks ahead" section, which goes on 16 Dec.

**4 Dec, later (day 1, a day early).** `study/replications.md` committed before anything was built: eight experiments from six sources (NN/g hidden navigation on laptop and phone; Parhi target size; Bargas-Avila date fields: drop-downs, calendar, vanishing hint; Seckler format rules first; Seckler error place). Dropped with reasons: inline validation (published answers disagree), contrast (only ratings moved), banner blindness and icons (numbers only second hand), accordions and "read more" (no measured study). Split by a recorded random draw: build `tap-size`, `rules-first`, `nav-phone`, `hint-inside`; held out `error-place`, `nav-laptop`, `date-calendar`, `date-format`. Predicted: the people's way on 7 of 8, about as much on 1 or 2; `date-format` predicted wrong (typos never touch digits). Found on the way: section 3 said the slip model ignores target size; it has scaled with size on touch since 368b888, corrected above. Tests 133 green.

**4 Dec, later still (day 2, two days early).** `bench/`: eight page pairs on three shared parts (a news site, a date page, sign-up forms), plain HTML/CSS/JS; each page records what happened in the tab's session storage, and `Web.observe()` now saves it as `bench` in the run's `observed.json`, so every measure comes from the page, not the model's word. Cards in `tasks/bench/` (`bench/<exp>:a|b`, kept out of the catalogue, with `experiment` and `half`). `tests/test_bench.py`: cards, stories, halves (4 tests, always) and scripted runs through the real driver (3 tests, about 105 s, `LOCALS_BROWSER=1`). Tests **140 green**, 3 skipped by default; the browser tests pass too. Real runs (Rekha, Kavita, into `runs/bench/smoke-*`) found two page problems, fixed and written in `study/replications.md` section 6: patience is counted in steps, so runs do 6 tap trials or 2 dates (`?trials=`, `?dates=`, rotated with `?from=`); and tap-size lost its Start button, which stalled both locals. The error-place form was made taller so its top error really is off screen. Timing: 35 to 60 s per phone run of one local. Seen once, for day 6: a local with a 3-word reading budget missed the x on a screen in the notice stage.

**4 Dec, evening (the hiring panel, P1).** The portfolio run with CEOs and HR (`runs/2026-12-04_035259`) gave verdicts like "no real projects": most tapped Résumé on the first screen, which ended the task, and their take went through the business lens (prices, consumer law). Fixed f18bf0a (a card can name the lens; `portfolio:interview` has no early stop) and on the site 4f53829 (project descriptions shown on phones). The rerun (`runs/2026-12-04_041246`) browsed for real but all four gave up after 6 to 10 steps, mostly inside GitHub's own menus. He wants Locals to judge whether the work is impressive, beside the bench: `study/panel.md` written and committed before any code (Marlow and Dabbish 2013, read in full; Oliveira, Souza and Figueiredo 2024, read in full; the two disagree on stars, so stars are shown and never scored). Tests 143 green.

**4 Dec, night (day 3 and P2, three days early).** `town/bench.py` and `python -m town bench`: writes the plan first (`runs/bench/<name>/<arm>/plan.json`, every local and seed through A and B, shuffled), resumes after a stop (a run is kept once its `run.json` did not end STOPPED), rotates `?from=` so A and B share a start and the starts cover every trial and date, refuses the held-out half unless asked (`--half held-out`), arms `themselves`, `no-limits`, `no-person` (a plain prompt with no person, no limits, one stage; the persona prompt checked byte-identical for all 114 locals). `--score` reads only the pages' record and `run.json` and bootstraps over locals as `study/replications.md` section 2 says. `tests/test_bench_runner.py` with a fake page and a scripted model. **Pilot** (`runs/bench/pilot-2026-12-04`, Simran, Shreya, Dinesh, Arjun, seed 7): 0 of 4 the people's way, and the first real bug: the decision schema did not require `text`, so the model often chose "type" and sent no words (20 of 153 steps; Shreya chose a password in her thought and typed nothing nine times, then gave up). On ordinary town days it was 13 of 443 steps, so the town's earlier numbers carry it too. Fixed in `town/mind.py` (`text` required), test added. **Pilot again** (`runs/bench/pilot2-2026-12-04`): no empty types (0 of 145), no errors, 32 runs in 17 minutes. 1 of 4 the people's way (`hint-inside` agrees); every interval is wide on four locals, which is what a pilot is for. Seen, for day 6, not fixed: every tap-size miss in both pilots was the model tapping a stale letter after the x moved (Simran, "[E]" again), not a slip (no slips in 34 taps); locals who ask when stuck end runs early; one run in the first pilot ended on the known schema runaway (JSONDecodeError at step 5), which the runner reruns on resume. **The full run's design**, fixed from the pilot as section 2 asks: 4 locals from each of the nine families (36, drawn by `--order-seed 0`), seeds 7 and 8, 576 runs per arm; at 32 to 47 s a run, about 5 to 8 hours as themselves; the no-limits and no-person arms have 30 steps of patience and will run longer, so day 5 times their first 20 runs before committing to both overnight. **P2:** `town/panel.py` and `python -m town panel <site>`, collect only: run on his site (101 facts, 126 API requests with a token); five rules tightened from that first collection, written in `study/panel.md` section 6 (demos defined, a fork's original read, languages only where they made 80% of commits, CI not an agent's session, the résumé by name). Found: in the five team projects his site links as forks, GitHub credits him with no commits in the originals. `tests/test_panel.py` on a fixture, no network. Tests **170 green**.

**6 Dec (day 4 and P3, on their days or earlier).** Tests 170 green at the start. **Day 4:** `python -m town bench --per-family 4 --seeds 2 --order-seed 0 --name full-2026-12`, 1:01 to 6:40 AM, about 35 s a run. 560 of 576 runs kept; the 16 others ended on the known schema runaway (`JSONDecodeError` even after the retry), 13 of them in `tap-size`. One resume, as the runner is built for, kept 7 more; the 9 left fail again the same way and were not run a third time (rerunning until they pass would choose which runs count). So **9 of 576 runs (1.6%) are lost to the model**: `tap-size` A 2, B 6, `hint-inside` A 1. For day 6: the losses lean to the small-target version, so the runs that remain in B may be the easier ones. No bug fixed, no page changed. **The build half, as themselves** (`runs/bench/full-2026-12/themselves`, read by `--score`, not yet read closely; that is day 6):

| Experiment | Town | People | Verdict |
| --- | --- | --- | --- |
| `nav-phone` | +69.4 points (95% +56.9 to +81.9) | +29.0 | same way, far bigger |
| `rules-first` | +19.4 (+5.6 to +33.3) | +44.6 | same way, smaller |
| `tap-size` | +3.5 (-0.3 to +7.3) | +27.1 | no difference |
| `hint-inside` | +4.4 (-1.8 to +12.8) | +3.4 | undecided (wider than ±10) |

**Goes the way people do on 2 of 4**, against a prediction of 4 of 4. `tap-size` came out at the size predicted (about 4 points) but its interval touches zero; `hint-inside` is about as much as people, but the interval is too wide to say "agrees". `hint-inside` has many WRONG DONE ends in both versions (25 and 31 runs). **P3:** `town/judge.py` and `python -m town panel <site|evidence.json> [--against ...]`: one criterion at a time with `qwen3:8b`, the reasons before the mark, the takes' checks with one second try, pairs both orders. Three rules section 3 did not cover, written in `study/panel.md` section 6: a repository's README, tests and CI count only where the candidate committed (five team READMEs out on his site); facts cut to fit one question (14,000 characters), HTML and badges out first; no source code is read, so C1 is not a code review. `mind.chat` and `mind.unload` take a model by name. **Run on his site** (`runs/panel/2026-12-04/mosambiswas.com/marks.json`, 47 s): C1 4, C2 5, C3 4, C4 4, C5 4, C6 3, C7 4, every mark citing facts, one reply dropped and fixed on the second try (C4). Read against the facts, for P5: six of seven marks are 4 or 5 (whether that is kind can only be measured on the reference set, test 3); some reasons misread a fact and pass the checks anyway (C2 counts the PixelShift README as a live demo; C6 calls a README-only pull request into someone else's small repository "a solid sign"); C1 never cites Locals, his busiest repository, though [1] says employers look there first. Not tuned against: a prompt changed to move his marks would be fixing against a number. Pairs (`--against`) have run only with the scripted model so far; their first real run is P5, once the reference set exists. Tests **183 green**.

**7 Dec (day 5 started, P4 done).** Tests 183 green at the start. **Day 5:** the no-limits arm started at 5:05 PM (`runs/bench/full-2026-12/no-limits`); its first 20 runs took 41 s each with no errors (17 DONE, 2 WRONG DONE, 1 GAVE UP, 6.3 steps on average), so all 576 fit in about 6.6 hours. The no-person arm is queued to start when it ends, then the model is unloaded. **P4:** `town/reference.py` and `python -m town panel --draw` draw the twenty by section 4's rule and collect each (`runs/panel/reference/NN/`, on this machine only). Seed 838116899. The first draw found 8 who met the rule, so 6 were drawn; the search was widened (months, not quarters; profiles through GraphQL) and drawn again with the same seed: 24,566 found, 135 meet the rule, 20 collected. The collector now draws a site's pages in Chrome before reading them (three of the first six were drawn by script and read as almost empty); his site reads the same either way and was collected again (`runs/panel/2026-12-07/`). Found: 5 of the 20 sites link no repository. All of it in `study/panel.md` section 6. The draw needs a GitHub token, so Mosam ran it. Tests **190 green**.

**8 Dec (day 5 done, day 6 done).** Tests 190 green at the start. **Day 5:** both arms ran to the end (`runs/bench/full-2026-12/no-limits`, `no-person`). No limits lost 14 runs to the schema runaway and kept all 14 on its one resume; no person lost none. **Day 6**, read run by run into `study/validity.md` section 6. In every arm the town goes the people's way on **3 of 4** build experiments, each arm differently: `nav-phone` far bigger than people as themselves (+69 against +29; the locals see the hidden Menu and choose search), about as much with no person (+31); `rules-first` the people's way, smaller (+19 against +45), because the model presses Create account first "to start" on an empty form, while complete first presses show human rule breaking at about the people's size (+50); the plain model never breaks a rule and gets its +26 from empty presses; `tap-size` no difference (+3.5): slips make small targets 1.7 times worse, people 10.7 (day 9); `hint-inside` agrees. **Found and fixed:** since the 4 Dec schema fix the model puts the words it means to write on a *tap* of a text box, and the engine dropped them: 944 taps in 571 of 1,728 runs, all arms. `town/day.py` now reads such a tap as typing (`typed_by_tap`, counted as `taps_typed`); a real check (`runs/bench/check-taps-2026-12-08`, 16 runs, 4 locals) had 12 such taps, all 12 words in the box, no empty date box. **Scorer brought in line with section 3:** Next on an empty box is no date entered, so it is left out and shown apart (`study/replications.md` section 6). That moved `hint-inside` as themselves from undecided to agrees: **the first score was 2 of 4**, said so in validity. Both changes are in before the held-out half runs. Every build number above is from before the fix; the day 11 rerun shows what it changes. Tests **193 green**.

**9 Dec (day 7 done, two days early).** Tests 193 green at the start. **Day 7:** the held-out half as themselves, once (`runs/bench/heldout-2026-12/themselves`, 1:42 to 9:09 AM); 18 runs lost to the schema runaway, one resume kept 15, so 3 of 576 are lost. **Goes the way people do on 1 of 4**, against a prediction of 3 of 4; with the build half, **4 of 8**. `nav-laptop` same way, far bigger (+79 against +21; Menu noticed in 60 of 72 runs of B, opened in 17, search in all 72); `date-format` no difference, as predicted (2 of 76 typed dates in the wrong format); `error-place` no difference where the people's way was predicted (after a failed Create account, locals **wait** for a page that is not loading, and few have a step left); `date-calendar` **no data**. **Found: the driver read a drop-down by every option in it**, so the year list "only goes to 1907": 811 stuck steps and 5 sets in the 144 runs of the two drop-down pages, 89 of 91 dates sent as the default 01.01.1900, and no date ever picked from the calendar (its month and year are drop-downs). The score stands as run. Fixed in `town/web.py` and `town/mind.py` (a drop-down is read closed: name, choice, how far its list goes); on a scratch page outside the bench the locals then put the option on a tap, as they did with words on 8 Dec, so `town/day.py` reads that as choosing it (`chosen_by_tap`, `taps_set`). Same four locals on the scratch page: 0 of 4 done before, 4 of 4 in 3 or 4 steps after. The two date experiments join the day 11 rerun as **seen**. How alike: a local agrees with itself 6 to 39 points more often than with another local (day 10's starting line). All of it in `study/validity.md` section 7 and `study/replications.md` section 6. Fill.ai's task pages have native drop-downs too, so Fill.ai days before today read them the old way. Tests **197 green** (4 skipped; one new browser test reads a drop-down through the driver).

**9 Dec, evening (P5, day 8 and day 9: week 2 done, four days early).** Tests 197 green at the start. **P5:** how each test is read written into `study/panel.md` section 6 and committed before any run (ccea784): ten portfolios (the candidate and the first nine of the reference set that can be stripped), the strip, the seal (one pull request to `pandas-dev/pandas`, only in a copy kept on this machine). `town/paneltest.py`, `python -m town panel --tests [--model M]`, every answer kept as it comes. With `qwen3:8b`: **test 1 fails** (the full copy wins C3 10 of 10, C2 only 6 of 10), test 2 passes on its edge (80%), **test 3 fails** on C4, C5 and C7 (mostly 4s), test 4 fails (8 of 10). Every wrong pick named the portfolio shown first. C1 passes test 3 on its letter only: 18 of 20 marks are 4 or 5, split evenly, and a portfolio with three facts and no repository got 5. Test 5: `qwen3:4b-instruct` does worse (C2 strip 4 of 10; 40 of 140 marks dropped, against 3), as predicted. **So the panel shows no verdict** (section 5); P6 can show the measured facts and counts against the twenty, by code. **Day 8** (7442fcb): the Report page, in the window and on the site, reads the newest whole run of each half as themselves: **"Goes the way people do on 4 of 8"** (build 3, held out 1), experiment by experiment, the town's difference beside the people's, and what is known about a run said beside it (`bench.KNOWN`: the drop-down bug on the two held-out date pages). Pilots and checks never count. README "Why trust it" gains one line. The site's export holds back the two 4 Dec days of hiring locals reading his portfolio (`HELD_BACK` in `docs/make_data.py`) until Mosam says. Found on the way: the cards say `held out`, the command line `held-out`; a filter on the wrong one counted every plan as a whole held-out run (fixed before commit, test added). **Day 9:** the one build experiment the town got wrong was `tap-size`, and the cause is the person's limits (section 6). A small target now slips by Parhi's measured curve (`limits.size_factor`: 10.7 times at 3.8 mm, straight between the measured sizes, at most half the taps) instead of a guessed shape that stopped at three times. Parhi is `tap-size`'s own source, so from now on that experiment checks the wiring, not the model; said in `validity.md` section 8, `replications.md` section 6 and on the Report page. Sultana and Moffatt agree on the size (24.9% at 4.88 mm, the curve 21%), read from a summary only. **Check** (`runs/bench/check-slips-2026-12-09`, the same 36 locals, seed 7, `tap-size` only, one resume, 5 of 72 lost to the runaway): **+20.6 points (+14.1 to +27.5), same way, about as much** as people's +27.1; seed 7 of the build half before: +2.3, no difference. Tests **215 green**.

**10 to 11 Dec (day 10, first try).** Tests 215 green at the start. Two looking styles from eye tracking (Aula, Majaranta and Räihä 2005; Dumais, Buscher and Cutrell 2010): an economic local chooses among the first two things they noticed, top down; exhaustive locals among all (`town/mind.py`, `LOCALS_STYLES`). Measured on and off with the same locals and seeds: Android in the Wild, 10 locals on 40 screens, same answer 48% to **40%**, matched the human 16% to 14%; build half, 36 locals, seed 7: **3 of 4 off, 2 of 4 on**. `rules-first` lost: 37 of 72 runs never pressed Create account, because the top two stayed the top two after they were filled and the button below never came into reach. Bench worse, so the style is **off by default**; `study/validity.md` section 9. Day 10's bench folders are named `day10-` and never count on the Report page (`bench.CHECKS`). `python -m town aitw --themselves` skips the no-limits arm. Site: the two 4 Dec portfolio days are on it (his call, b992bdf). Tests **218 green**.

**16 Dec (P6 and day 10 done; day 11 running).** Tests 223 green at the start. **P6** (b20696a): `town/standing.py`, `panel <evidence.json> --standing`, seven counts from the facts against the twenty, no model, no verdict; his site in `study/panel.md` section 6 (own repositories 9 against a median of 2.5, test files 30 against 0, CI passing 4 against 0, his commits 90 against 123). **Day 10, second try:** a box a local has filled goes last in the economic scan. `rules-first` never pressed 4 of 72 (first try 37), runs ending the same way 39% (off 44%), **3 of 4** as off, a different three (`hint-inside` agrees, `rules-first` no difference, both on an interval's edge), more give-ups (95 against 75). By the rule, kept: `LOCALS_STYLES` on by default; `study/validity.md` section 9. **Day 11** started at 6:50 AM: `runs/bench/rerun-2026-12` (36 locals, seeds 7 and 8, styles on). The fourth arm moves to after the 16th. Tests **226 green**.

**16 Dec, evening (day 11 done).** Build half rerun (`runs/bench/rerun-2026-12`, 8 of 576 lost): **3 of 4** as before, a different three: `tap-size` in (+24.6, about as much, the wiring), `hint-inside` out (-3.0, undecided), `nav-phone` +69 to +53 and `rules-first` +19 to +28, both toward people. Report page still **4 of 8**, now read from the rerun; its notes updated (`bench.KNOWN`). Dates seen (`runs/bench/check-seen-dates-2026-12`): `date-format` no difference again; `date-calendar` still no data: most locals do not take the drop-downs for a place to enter a date (no option chosen in 53 of 72 runs), found, not fixed. Every run folder `study/validity.md` cites exists and its build, held-out and slips numbers score the same again. Site data rebuilt; four one-local PixelShift checks (11 and 15 Dec) held back in `docs/make_data.py` until Mosam says. `study/validity.md` section 10. Tests **226 green**.

**First thing next session (written 11 Dec, kept for the history):** day 10, locals less alike (`study/validity.md` section 7 is its starting line: a local agrees with itself 6 to 39 points more often than with another), measured on the build half and kept only if the bench does not get worse. Then day 11: the build half rerun with days 9 and 10 in (every small control on a phone page now slips more, so the other three may move), the two date experiments rerun apart as seen, and the fourth arm if there is time. P6, if wanted: the candidate against the twenty, measured facts only, no verdict (`study/panel.md` section 6). (10 Dec: Mosam let the two held-back portfolio days go on the site; they are on it.)
