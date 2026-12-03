# The bench

Eight published usability experiments rebuilt as page pairs, so the locals can go through both versions and the town can be checked against what real people did. What each experiment is, the people's numbers and the predictions are in [study/replications.md](../study/replications.md). The task cards are in [tasks/bench/](../tasks/bench/).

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

## The record

Every page writes what happened into the tab's session storage through `bench.js`: a `page` entry for each page with its experiment and version, then `nav`, `menu`, `search` and `link` (news site), `tap` (tap-size, with `ok`), `entry` (dates, with `wrong_format`, `wrong_date` and `calendar`) and `submit` (forms, with the errors and the values sent). Nothing of it is on the screen, so a local never reads it. When a run ends, `town/web.py` saves it as `bench` in the run folder's `observed.json`. Every bench number is counted from there.

## How many per run

A local's patience is counted in steps, so a run does a few trials, not the study's whole session: `tap-size` does 6 trials (`?trials=`), the date pages copy 2 dates (`?dates=`), and both start where `?from=` says, so the runner can rotate through all ten positions and all five dates across runs.

## Tests

`tests/test_bench.py`. The card checks run with the rest of the suite. The scripted runs through the real browser driver take about two minutes and run when asked:

```
set LOCALS_BROWSER=1
.venv\Scripts\python.exe -m unittest tests.test_bench -v
```
