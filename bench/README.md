# The bench

Sixteen published usability experiments rebuilt as page pairs, so the locals can go through both versions and the town can be checked against what real people did. What each experiment is, the people's numbers and the predictions are in [study/replications.md](../study/replications.md) for the first eight and [study/replications-2.md](../study/replications-2.md) for the second eight, which are all held out and scored apart. The task cards are in [tasks/bench/](../tasks/bench/).

Plain HTML, CSS and JavaScript, no build step. A run serves this folder on 127.0.0.1 (the card's `serve`).

| Folder | Experiment | A | B |
|---|---|---|---|
| `nav-laptop/` | 3.1 | six section links in the top bar | all six behind an icon button named Menu |
| `nav-phone/` | 3.2 | News, Food, Sport shown, the rest behind More | all six behind Menu |
| `tap-size/` | 3.3 | squares of 57 CSS px | squares of 23 CSS px |
| `date-format/` | 3.4 | Day, Month, Year drop-downs | one text box, dd.mm.yyyy beside it |
| `date-calendar/` | 3.5 | the same drop-downs | a text box with a calendar button |
| `hint-inside/` | 3.6 | dd.mm.yyyy beside the box | dd.mm.yyyy inside the box, gone on click |
| `rules-first/` | 3.7 | username and password rules beside the fields | the rules only in the error |
| `error-place/` | 3.8 | each error beside its field | all errors in one block at the top |

Shared parts: `news/` (the City Daily site both navigation experiments use), `dates/` (all three date experiments), `forms/` (both form experiments), `bench.js` and `bench.css`.

The second eight, on a laptop, sections of `study/replications-2.md`. `task.js` and `task.css` are shared by all of them:

| Folder | Experiment | A | B |
|---|---|---|---|
| `ballot/` | 3.1 | one contest a screen, then a review | a main page of contests, Record vote from anywhere |
| `grouped-results/` | 3.2 | twenty results under five category names | the same twenty in one list |
| `warning-stop/` | 3.3 | a full page warning that must be answered | the same words in a small note |
| `running-total/` | 3.4 | five boxes and a Total that adds up | the boxes alone |
| `short-text/` | 3.5 | about half the words (358) | the full page (696) |
| `menu-depth/` | 3.6 | two levels of four links | four levels of two |
| `layered/` | 3.7 | the full policy | a one-screen summary that links to it |
| `whole-tree/` | 3.8 | one level a page, with a trail | one list that opens in place |

How they keep what that file promised:

- **Both versions are one script,** told `'a'` or `'b'`. Anything that does not depend on the version cannot differ.
- **Every page has its own address** (`?p=`, `?path=`), so a local's "back" works as it does anywhere. What opens in place stays open for the run.
- **Every run ends on the words "You can stop here",** right or wrong, in the five where an answer is given. In the three where a page has to be found, the right page says it and a wrong one does not. The score reads right and wrong from the record.
- **No screen holds more than 12 lines of text,** because the engine tells a local 12 at most. A test scrolls through every long page and checks that no line is lost.
- The industries in `whole-tree/` are the manufacturing half of the 1987 Standard Industrial Classification manual (US government, public domain), the list the study took its own from. Only the six names at the top are ours.

A small flaw, the same in A and B: the answer bar covers the bottom 60 pixels of the window, and the engine still tells a local the line behind it.

## The record

Every page writes what happened into the tab's session storage through `bench.js`: a `page` entry for each page with its experiment and version, then `nav`, `menu`, `search` and `link` (news site), `tap` (tap-size, with `ok`), `entry` (dates, with `wrong_format`, `wrong_date` and `calendar`) and `submit` (forms, with the errors and the values sent). The second eight add `choice`, `recorded`, `more`, `opened`, `link`, `left`, `continued`, `deleted`, `product`, `home`, `full`, `answer` and `industry`. Nothing of it is on the screen, so a local never reads it. When a run ends, `town/web.py` saves it as `bench` in the run folder's `observed.json`. Every bench number is counted from there.

## How many per run

A local's patience is counted in steps, so a run does a few trials, not the study's whole session: `tap-size` does 6 trials (`?trials=`), the date pages copy 2 dates (`?dates=`), and both start where `?from=` says, so the runner can rotate through all ten positions and all five dates across runs. The second eight ask one question a run, out of four: `?from=` picks it on the page, and `town/bench.py` puts the same one into the story (`turns` in the card). `warning-stop` has only one.

## Running it

```
.venv\Scripts\python.exe -m town bench                       # the build half, one local from each of the nine families
.venv\Scripts\python.exe -m town bench --locals simran dinesh --seeds 2 --name pilot
.venv\Scripts\python.exe -m town bench --arm no-limits       # or no-person: the plain model, one stage, nobody playing it
.venv\Scripts\python.exe -m town bench --arm one-stage       # the person with no limits, in one stage
.venv\Scripts\python.exe -m town bench --half second        # the second eight, held out: asked for by name, run once
.venv\Scripts\python.exe -m town bench --score               # the table for every arm under today's folder
```

`town/bench.py` writes the plan first (`runs/bench/<name>/<arm>/plan.json`: every local and seed through both versions, shuffled by `--order-seed`), then one folder per run, `<experiment>-<version>/<local>-s<seed>/`. Running the same command again carries on: a finished run is kept, a stopped or half-done one is run again. A and B for the same local and seed start at the same `?from=`, and the starts turn through every trial and date across locals and seeds. The held-out half is refused unless asked for with `--half held-out` (it is run once), and the second eight unless asked for with `--half second`. The plan also notes Ollama's version and this repo's commit at each sitting, and says so if either changed. The score reads only the pages' record and `run.json`, and is written beside the runs as `score.json`.

## Tests

`tests/test_bench.py`, `tests/test_bench_second.py` and `tests/test_bench_runner.py`. The card checks, and the runner and score with a fake page and a scripted model, run with the rest of the suite. The scripted runs through the real browser driver take about six minutes and run when asked:

```
set LOCALS_BROWSER=1
.venv\Scripts\python.exe -m unittest tests.test_bench tests.test_bench_second -v
```
