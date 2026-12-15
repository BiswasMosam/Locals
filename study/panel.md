# The hiring panel

The town answers "can people find their way through this?". It cannot answer "does this candidate's work hold up?": a local is a small model that skims a few screens with five to sixteen steps of patience, and on a portfolio that gave verdicts like "no real projects" about a site with twelve (4 December 2026, `runs/2026-12-04_035259`).

The hiring panel is a second mode for a candidate's site. It reads everything first, by code, then judges the work the way published studies say employers judge it, and says where the candidate stands among other junior developers. It does not replace the town: the town still says whether a recruiter finds the résumé.

Written on 4 December 2026, before anything is built. Sections 1 to 5 are frozen once committed; changes made while building go in section 6, as in `replications.md`.

---

## 1. What employers trust: the published basis

**Marlow and Dabbish, 2013** [1]. Seven employers who used GitHub to hire (companies from under 50 to over 500 people, United States) thought aloud while reading the profiles of people they had hired or were thinking of hiring; six job seekers were interviewed too. All seven employers believed a profile showed ability "in a more reliable way than resumes or code samples taken out of context". Their Table 1, read through signalling theory (a signal that is costly to fake is trusted; a cheap one is not):

| Signal | What employers read into it | Reliable? | Easy to check? |
|---|---|---|---|
| Active open source involvement | shared values | reliable | easy |
| Contributions accepted to a well-known project | the quality of the work, vouched for by others | reliable | hard |
| Owning projects (started, not forked) | initiative, design, managing a project | reliable | easy |
| Side projects | love of the work, initiative | reliable | hard |
| Watchers and forks | popularity | **unreliable** | easy |

Two more findings shape the panel. Employers "described looking at the project where the applicant had made the most commits ... and then assessing the actual code that was written there". And a fork alone meant nothing: "a lot of people will just fork a lot of projects kind of to collect them" (E4); recent and frequent commits showed real engagement.

**Oliveira, Souza and Figueiredo, 2024** [2]. Fifteen recruiters (Brazil, Canada, United States; fourteen from large companies) compared GitHub with a summary mined from a developer's own commits. What they found useful, of 15: the languages the developer really wrote in (13), how often they commit (12), how long they have been at it (11), the frameworks and APIs they use (8), the number of repositories (7); a cluttered profile got in the way (3). For a junior, knowing many technologies is "optional", and a thin GitHub sends recruiters to look elsewhere (P6).

**Where the two disagree: stars.** Marlow and Dabbish's employers distrusted popularity ("it kind of depends on how good a marketer that person was", E7); 11 of Oliveira's 15 recruiters wanted star counts. The panel shows stars and forks as measured facts and never scores them, because they are the one signal the earlier study found cheap to produce.

**What neither study covers**: tests, continuous integration and live demos. They are added below as evidence that a claim is true (the town's existing rule: a claim is judged next to what can be measured), and marked as our addition.

---

## 2. The criteria

Each is judged only from evidence (section 3), and each mark must name the evidence it rests on, as a local's take already must (`town/expertise.py`).

| # | Criterion | From | Evidence |
|---|---|---|---|
| C1 | **What was built, and how hard** | [1]: employers read the code of the project with the most commits | README text, the code of the candidate's busiest repositories, what the site says each project does |
| C2 | **Evidence it works** | our addition | test files and counts, the last CI run, a live demo that answers, figures in the README that a repository backs |
| C3 | **Sustained work** | [1] recent and frequent commits; [2] 12 and 11 of 15 | the candidate's own commits per month, first and last commit, months active |
| C4 | **Owned, not collected** | [1] owning projects, forks mean nothing | own repositories against forks, commits in each, who else committed |
| C5 | **Beyond coursework** | [1] side projects | what each project says it was for (a course, a client, their own) |
| C6 | **Others accepted the work** | [1] the most reliable signal of quality | pull requests merged into other people's repositories |
| C7 | **What they really use** | [2] 13 and 8 of 15 | languages by the candidate's own lines, frameworks imported |

Shown but not scored: stars, forks, followers (section 1). Not judged at all, because both studies leave it to the interview: culture fit, values, how they talk to people.

For a junior, C6 is often empty. An empty criterion is reported as "nothing to judge", never as a low mark.

---

## 3. How it works

1. **Collect, by code, no model.** From the site: every page on the same host linked from the home page, the résumé, and every repository it links to. From the GitHub API, for each repository: owner or fork, the candidate's commits and their dates, other contributors, languages, test files, the last CI run and its result, stars and forks, the README. Merged pull requests the candidate made to repositories they do not own. Every live demo link fetched once. All of it saved as `evidence.json`, and every fact gets an id, as a local's evidence does.
2. **Judge, criterion by criterion.** `qwen3:8b` (already on this machine, fits the 8 GB card) reads one criterion's evidence at a time and gives a mark from 1 to 5 with the ids it rests on. A mark with no evidence, evidence that does not exist, or a guess about what is not shown is dropped, by the same checks the takes use.
3. **Compare, in pairs, both ways round.** "Impressive" only means something next to others. For each criterion the candidate is compared with each portfolio in the reference set (section 4): "whose work is stronger on C1, and why?", asked twice with the order swapped. A pair counts only when both orders agree; otherwise it is "unsure". LLM judges are more consistent comparing two things than scoring one, and they favour a position; swapping is how that bias is measured and removed [3].
4. **Say it plainly.** Per criterion: "ahead of 14 of 20, behind 3, unsure on 3", with the evidence that decided it, plus the measured facts. No overall score.

The panel is a terminal command first (`python -m town panel <site>`); the window comes after the checks in section 5 pass. Its runs go to `runs/panel/`, never into the town's report.

---

## 4. The reference set

Twenty public portfolios of junior developers, drawn by a rule written here before the draw:

- a GitHub user located in India (the market the candidate is applying in), with a personal site repository (`<login>.github.io`) or a repository named or described as a portfolio;
- who describes themselves as a student, a recent graduate or looking for a first role;
- with at least three repositories of their own (not forks) and a commit in 2025 or 2026.

The search results that meet the rule are shuffled with a seed drawn by `secrets.randbits(32)`, recorded in section 6 with the date, and the first twenty taken. Nobody is picked by hand.

They are read only, through the same collector, and kept on this machine (`runs/panel/reference/`, ignored by git). No name, login or link from the set appears in the repository, the site or any report: results are given as counts ("ahead of 14 of 20").

---

## 5. Will we trust it? Tests, with predictions

The panel shows a verdict only if it passes tests 1 to 3. These predictions do not change after the first run.

| # | Test | Passes when | Prediction |
|---|---|---|---|
| 1 | **Strip test.** The candidate's evidence against a copy with the tests, the figures and all but the last month of commits removed. | the full copy wins on C2 and C3 in at least 9 of 10 comparisons, both orders | passes |
| 2 | **Swap test.** How often both orders agree, over all pairs. | at least 80% agree on pairs the strip test made clearly different | passes on clear pairs; far lower on close ones, as [3] found that agreement rises with the gap |
| 3 | **Kind grader test.** Across the reference set, per criterion. | at least 3 different marks used, and no one mark given to more than 60% | **fails at first on C1**: the graders in the rooms are already known to be kind, and C1 is the one judged on words alone |
| 4 | **Seal of approval test.** Two copies of one portfolio, one with a merged pull request to a well-known project. | the copy with it wins on C6, both orders, every time | passes |
| 5 | **Model test.** Tests 1 to 3 with `qwen3:4b-instruct` against `qwen3:8b`. | (a comparison, not a pass) | 8b passes more; if neither passes test 1, the panel shows only the measured facts and no verdict |

What it can never say: whether the candidate would get the job. It says how their work compares on what published studies show employers check, and it shows its evidence so a person can disagree.

---

## 6. Changes while building

**The collector (P2, 4 December 2026), `town/panel.py`.** Built and run once on the candidate's site (`runs/panel/2026-12-04/mosambiswas.com/`): 9 pages, 14 linked repositories, 101 facts, 126 API requests with a token (`GITHUB_TOKEN`; without one GitHub allows 60 an hour). Reading that first collection against section 3 changed five things, each by a rule:

- **A live demo is defined, not every link.** Section 3 says "every live demo link fetched once". Fetching every link out caught a college's page, two API key pages, a download page and a certificate check. A demo is now a repository's own homepage, or a link the site words as one (demo, live, try it, launch), never a homepage that points back at GitHub or at the site's front page. On this site: two, both apps the candidate built.
- **A fork's original is read too.** Forks still count for nothing, as [1] says. But a team project is often linked as the candidate's fork, and their work, if any, is in the original. The original is now read as someone else's repository, with the candidate's commits in it counted. On this site five links were forks; in all five originals GitHub credits the candidate with no commits (checked with anonymous contributors included for two), so the panel can see nothing of that work. That is a finding about the evidence, not about the work.
- **Languages are counted only where the candidate made at least 80% of the commits.** C7 asks for "languages by the candidate's own lines"; GitHub counts a repository's bytes, whoever wrote them.
- **The last CI run is the last one a push, a pull request, a schedule or a person started.** On one repository the last run was an AI agent's session, which says nothing about whether the code works.
- **The résumé is found by its name or title**, not by being a PDF (the first pass took a research paper for it).

Limits, said now: pages are read as served, without a browser, so a page drawn by script shows almost nothing (one project page gave six characters); the site is read one level deep from the home page, as section 3 says; and stars and followers are kept as shown facts with no criterion, so nothing can score them.

**The judge (P3, 6 December 2026), `town/judge.py`.** One question per criterion to `qwen3:8b` at temperature 0, each fact under a label (`[F3]`). The reply gives the labels, then why, then the mark, in that order, so the reasons are written before the number. The takes' checks drop a mark with no evidence, a label that does not exist, a guess (`may`, `probably` and the rest, as in the takes) or reasons that share no words with the facts they cite; it is asked once more, told why, and a mark dropped twice is reported as dropped, never filled in. Pairs (`--against`) are asked twice with the sides swapped; the side is written as free text and read by code (an enum can make a small model write blank space until it times out). Three things section 3 did not say, each by a rule:

- **A repository's README, size, tests and CI count for the candidate only where they made a commit.** Section 2's C1 is "the code of the candidate's busiest repositories"; a team project where GitHub credits them with nothing describes the team's work. On this site that took out five READMEs (the originals of the five forks). They stay in C4, which is about exactly that.
- **The facts are cut to fit one question** (14,000 characters, half each in a pair; `qwen3:8b` with an 8,192-token context fits the 8 GB card): every fact under some length stays whole, every longer one is cut to that same length, so no one project is favoured by where it sits. HTML tags, pictures and badges are taken out first; links keep their words. C1 and C5 came to about 95,000 characters on this site, so the judge reads the head of each README, not all of it.
- **No code is read.** Section 2's C1 names "the code of the candidate's busiest repositories"; the collector reads each repository's file list, README, tests, CI and dependency files, not its source. C1 is judged on what the project is and how big it is, which is a weaker reading than the employers in [1] made. Said here so a mark on C1 is not taken for a code review.

The scale the judge is given: 1 almost nothing, 2 thin, 3 what a typical junior shows, 4 clearly more than a typical junior, 5 rare for a junior and checkable in the repositories. Test 3 (kind grader) measures whether it uses it.

**The reference set (P4, 7 December 2026), `town/reference.py`, `python -m town panel --draw`.** Seed **838116899**, drawn by `secrets.randbits(32)` on 7 December 2026, before any portfolio was read. Section 4's rule is unchanged; how each part of it is read by code:

- **The search.** Two repository queries, each pushed in 2025 or later and not a fork: a portfolio by name or description, and a repository named like a site (`github.io`). Searched one month of creation at a time from January 2023 to December 2026, newest push first, up to three pages of 100 a month. The candidate is taken out of the results.
- **Located in India:** the profile's location names India, a state or union territory, or one of about seventy larger cities (the list is in the code).
- **A student, a recent graduate or looking for a first role:** the bio, by its words (student, B.Tech, final year, fresher, graduate, looking for, open to work, internship and the like). A bio that also says senior, lead, a title above junior, founder or years of experience is not a junior's.
- **Three repositories of their own:** GitHub's count of repositories they own that are not forks.
- **A site:** the panel reads a site, so a portfolio needs one: the `<login>.github.io` site, else the portfolio repository's homepage. One that does not answer when its turn comes is passed over and counted.

**The first draw was too small, and was widened before anything was judged.** Searching one quarter at a time, 50 results each, found 1,377 people, of whom 8 met the rule; 2 sites did not answer, so 6 were drawn, not 20. The search was widened to the months above (the rule itself did not change) and drawn again with the same seed. The first draw is kept on this machine (`runs/panel/reference-first-draw/`). The widened search reads profiles through GitHub's GraphQL API, 100 to a question, which needs a token.

**Sites are read in a browser.** In the first draw, three of six sites showed 17 to 50 characters: they are drawn by script, and section 6's earlier limit ("a page drawn by script shows almost nothing") would have made every comparison with them a free win. The collector now draws each of the site's own HTML pages in Chrome (headless, waiting until the network is quiet) before reading it; PDFs, the GitHub API and demos are fetched as before. Those three sites went to 2,500 to 6,300 characters. The candidate's site reads the same either way (5,751 and 5,768 characters on the home page, 101 facts with the same ids), and was collected again this way on 7 December (`runs/panel/2026-12-07/`), its GitHub answers from the cache of 4 December.

**The draw.** 24,566 people found; 1,522 located in India; 185 juniors by their bio; 184 with three repositories of their own; **135 with a site**. Shuffled, 4 were passed over (site did not answer) and 20 taken, all collected: 2 to 178 facts each.

**Found while collecting, a result and not a reading problem: 5 of the 20 sites link no repository at all** (2 to 6 facts each; their pages were drawn and read, 866 to 13,575 characters, but they link only to the GitHub profile or nothing). The candidate is read by the same rule, so these are thin portfolios as an employer arriving at the site would meet them. Merged pull requests are read from one page of the search, so a count of 100 means "100 or more" (one portfolio reaches it).

**How the tests are read (P5), written on 9 December 2026 before the first run.** `town/paneltest.py`, `python -m town panel --tests [--model M]`; every answer is saved in `runs/panel/tests/<model>/results.json` as it comes. Section 5 is unchanged; what it leaves open is read so:

- **"10 comparisons" (tests 1 and 4) are ten portfolios**, not one asked ten times: the judge runs at temperature 0, so the same question gives the same answer. The ten are the candidate and the first nine of the reference set, by number, that test 1 can strip: test files or figures in a README (C2), and commits in more than one month (C3). Twelve of the twenty qualify; the nine are 02, 03, 04, 05, 07, 08, 09, 10 and 13. Each is compared with its copy on C2 and on C3, both orders; a comparison is won when both orders name the full copy. Test 1 passes on at least 9 of 10 on each criterion.
- **What test 1 strips.** Test files: every `tests` fact. Figures: every number in a README (a run of digits, with any comma, point or percent sign). Commits: the commit fact keeps only the month of the last commit, with its count. Nothing else is touched: CI runs, demos and the résumé stay, since section 5 does not name them.
- **Test 2 is read on the strip pairs** (20 pairs): a pair agrees when both orders give the same answer, "same" included; an order the checks dropped is not agreement. Agreement on the close pairs, which the prediction expects to be lower, is reported with P6, whose pairs are the candidate against the twenty.
- **Test 3 marks all twenty** on all seven criteria. "Nothing to judge" and dropped marks are counted apart, not as marks. A criterion with fewer than five marks is "too few to say", neither a pass nor a fail. The test passes when every criterion with enough marks passes.
- **Test 4 adds one pull request** to the same ten portfolios: "Merged into pandas-dev/pandas", a bug fix in `read_csv`, dated 2026-10-14. It exists only in the copy, which never leaves this machine. Passes when the copy wins all ten, both orders.
- **Test 5** repeats tests 1 to 3 with `qwen3:4b-instruct` (`--model qwen3:4b-instruct`), with the same context and checks.

**The tests, run (P5, 9 December 2026).** `qwen3:8b`, `runs/panel/tests/qwen3-8b/results.json`, about 3 seconds a question. **The panel fails tests 1 and 3, so it shows no verdict** (section 5).

| # | Test | Result | Predicted |
|---|---|---|---|
| 1 | Strip | **fails**: the full copy wins C3 in 10 of 10, C2 in only 6 of 10 (4 unsure) | passes |
| 2 | Swap | passes, just: both orders agree on 16 of 20 strip pairs (80%) | passes on clear pairs |
| 3 | Kind grader | **fails** on C4 (10 of 13 marks are 4), C5 (13 of 20 are 4) and C7 (11 of 12 are 4); passes on C1, C2, C3 and C6 | fails on C1 |
| 4 | Seal | **fails**: the copy with the pull request wins 8 of 10 (2 unsure) | passes |

- **Where it goes wrong is the position.** Every wrong pick in tests 1 and 4 named the portfolio shown first: three C2 strip pairs and one seal pair, each right in one order and wrong in the other, with reasons that praise "Portfolio A" for facts the other side has just as much of. The fourth C2 strip pair is unsure because one order was dropped twice by the checks. This is the bias [3] measured, and the reason section 3 asks both orders; the swap catches it as "unsure", so no wrong answer stands, but a judge this sensitive to order cannot tell a stripped copy from the full one on C2 four times in ten.
- **The seal failures are the two portfolios that already had 60 and 83 merged pull requests.** One added pull request to a well-known project in that many was missed in one order each; in the eight with few or none, it was found every time.
- **C1 passes the kind grader test on its letter only.** No one mark is over 60%, but 18 of 20 are 4 or 5 (nine of each). A portfolio with three facts and no repository got 5 on C1 and C5, and one with six facts got 4 on both. The prediction (fails on C1) was wrong by the test's own rule; the kindness it predicted is there, split between two marks, which the rule does not catch. The rule is not changed after the run.
- **His own marks** (6 December: C1 4, C2 5, C3 4, C4 4, C5 4, C6 3, C7 4) sit inside the same band, so on their own they say little.

**Test 5, the smaller model** (`qwen3:4b-instruct`, `runs/panel/tests/qwen3-4b-instruct/results.json`, the same questions and checks). Strip: the full copy wins C2 in 4 of 10 (3 "same", 3 unsure) and C3 in 9 of 10. Swap: 16 of 20 agree (80%). Kind grader: fails on C1 (13 of 18 marks are 4), C2 and C3 (two different marks each), and C4 (5 of 8 are 4); passes on C5 and C6; C7 is too few to say. Its marks are dropped by the checks far more often: 40 of 140, against 3 for `qwen3:8b`; 37 of the 40 gave no mark from 1 to 5 at all (the 8b's three were guesses). **As predicted, `qwen3:8b` does better; neither passes test 1, so the panel shows only the measured facts and no verdict** (section 5, test 5).

**What this means for P6.** The candidate against the twenty can still be asked, and its answers kept, but by section 5 they are not shown as a verdict. What the panel can show today is what it measured, by code, with no model: per criterion, the facts, and counts against the twenty (repositories of their own, months with commits, test files, CI runs that passed, demos that answer, merged pull requests elsewhere). A judge that passes would need, at the least, less weight on position than a prompt can give: the next things to try are scoring each portfolio alone against a written rubric with anchors per mark, or a larger model when one fits. Neither is tried here, so neither changes this result.

**P6, the candidate against the twenty (16 December 2026).** `town/standing.py`, `python -m town panel <evidence.json> --standing`: seven counts read from the facts by code, no model, and for each how many of the twenty have more, fewer or the same. Tests and CI count only in repositories the candidate committed to, as the judge reads them. His site as collected on 7 December (`runs/panel/2026-12-07/`):

| | Counted | His | More than | Fewer than | Same as | Their median |
| --- | --- | --- | --- | --- | --- | --- |
| C4 | repositories of their own, linked from the site | 9 | 17 | 3 | 0 | 2.5 |
| C3 | his commits in the linked repositories that are not forks | 90 | 9 | 11 | 0 | 123 |
| C3 | different months with a commit | 9 | 11 | 7 | 2 | 6.5 |
| C2 | test files, in repositories he committed to | 30 | 16 | 4 | 0 | 0 |
| C2 | repositories whose last CI run passed | 4 | 19 | 1 | 0 | 0 |
| C2 | live demos that answer | 2 | 8 | 9 | 3 | 2 |
| C6 | pull requests merged into other people's repositories | 1 | 10 | 10 | 0 | 1 |

Read as counts, not marks: more test files is not better work. Two things the table shows plainly: his commits are few for the work (he commits in large pieces, and the five team projects his site links credit him with none, section 6, P2), and most of the twenty have no tests and no CI at all. No verdict is shown and no Panel page is added to the window: section 5 allows one only if tests 1 to 3 pass.

---

## Sources

1. Marlow, J. and Dabbish, L. *Activity traces and signals in software developer recruitment and hiring.* CSCW 2013, pages 145 to 156. [doi.org/10.1145/2441776.2441794](https://doi.org/10.1145/2441776.2441794), full text at [cs.cmu.edu](https://www.cs.cmu.edu/~xia/resources/Documents/Marlow-cscw13.pdf)
2. Oliveira, J., Souza, M. and Figueiredo, E. *Evaluating a Method to Select Software Developers from Source Code Analysis.* International Journal of Software Engineering and Knowledge Engineering, 2024. [labsoft-ufmg.github.io](https://labsoft-ufmg.github.io/publications/2024/ijseke-johnatan-2024.pdf)
3. Shi, L. et al. *Judging the Judges: A Systematic Study of Position Bias in LLM-as-a-Judge.* [arxiv.org/abs/2406.07791](https://arxiv.org/abs/2406.07791)
