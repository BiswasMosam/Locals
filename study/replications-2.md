# Do the locals stumble where people do? Eight more

The [first eight experiments](replications.md) gave 4 of 8 against a prediction of 7, and half of them were used to build and fix the bench. These are eight new ones, all held out: the locals go through them once, and nothing is fixed against them.

**Status:** chosen and predicted 18 December 2026, before any page was built or any local run. The people's numbers, the measures and the predictions below are frozen from the commit that adds this file. Results go in a section added below them, never into them. Run 19 to 22 December 2026: **4 of 8**, section 6.

**The rules** are those of the first file: the human side comes only from published studies; predictions come first; every number traces to a run folder in `runs/bench/`; an experiment the town gets wrong is a result like any other.

---

## 1. How these were chosen

The same four rules as [section 1 of the first file](replications.md#1-how-an-experiment-qualified): the source is public and was read; real people used two versions and the result is a number; a local can perceive the difference; nothing needs eye tracking. Three more for this set:

5. **The source was read in full.** No abstracts this time.
6. **No idea twice,** within this set or from the first eight.
7. **In at least one, the usual advice lost.** A model that has read a lot of design advice can look right by repeating it. It is caught only where the advice turned out wrong. Here that is `layered` and `whole-tree`: in both, the version the authors expected to help did worse.

### What became of the candidates

| Candidate | Verdict | Why |
|---|---|---|
| Ballot in a fixed order against picking races from a main page (Greene, Byrne and Goggin, 2013) | **Kept** | `ballot` |
| Search results grouped by category against one list (Dumais, Cutrell and Chen, 2001) | **Kept** | `grouped-results` |
| A warning that stops you against one that does not (Egelman, Cranor and Hong, 2008) | **Kept** | `warning-stop` |
| A running total against none (Conrad et al., 2005) | **Kept** | `running-total` |
| The same page at half the words (Morkes and Nielsen, 1997) | **Kept** | `short-text` |
| Few wide menu levels against many narrow ones (Galletta et al., 2006) | **Kept** | `menu-depth` |
| A short summary that links to the full text, against the full text (McDonald et al., 2009) | **Kept** | `layered` |
| The whole menu tree kept in view against one level at a time (Zaphiris, Shneiderman and Norman, 2002) | **Kept** | `whole-tree` |
| Facts in a table against a prose policy (Kelley et al., 2009) | First reserve | 24 people, 10.13 against 6.83 of 12 right. But the prose was also far longer, and the authors' later slides report only minor differences between the table and a short standard text, so it would repeat `short-text`. It was also done on paper. |
| Password shown against hidden as dots (Hu et al., 2024) | Dropped | 600 people, no significant difference. The engine shows a local the words in a password box either way, so the two pages would look the same to them (rule 3), and they would agree with people for no reason. |
| A progress bar against none (Conrad et al., 2010) | Dropped | 3,179 people: 14.4% gave up with a steady bar, 12.7% with none. A local gives up after a fixed number of steps, so no bar could change it. It would agree by construction. |
| Plain against standard ballot wording (NIST IR 7556, 2009) | Dropped | 726 against 698 of 810 right, p < .071. Too small and uncertain to be a known answer. |
| Questions in a grid against one at a time (Couper et al., 2013) | Dropped | The differences in missed answers are tiny, at most about a tenth of one question in thirteen. |
| "$" and ".00" beside a money box against a bare box (Couper et al., 2011) | Dropped | 96.0% against 81.5% in the wanted format, but it is the format hint idea of `hint-inside` and `rules-first`. |
| Next and Previous in either order (Couper, Baker and Mechling, 2011) | Dropped | No significant difference in giving up across its five layouts, and a local gives up after a fixed number of steps. |
| A review screen that marks blank races (Campbell and Byrne, 2009) | Dropped | Its 50% is compared with an earlier study's third, and the instructions changed too. Not one experiment with two versions. |
| Required fields marked by colour against an asterisk (Pauwels et al., 2009); checkboxes against a list box (Bargas-Avila et al., 2011); date symbols (Christian, Dillman and Smyth, 2007) | Still out | Left out of the first eight because only abstracts could be read. Tried again; still only abstracts. |

---

## 2. How a pair is scored

As in [section 2 of the first file](replications.md#2-how-a-pair-is-scored), unchanged: each local does both versions from a fresh start; the difference is the worse version against the better, signed so the people's result is positive; a 95% bootstrap interval over locals (2,000 resamples, seed 0); **same way** when it lies above zero, **wrong way** below, **no difference** when it includes zero; **about as much** when the people's number is inside it; the same three arms.

The same 36 locals (four from each job family, `--per-family 4 --order-seed 0`) and the same seeds, 7 and 8: 576 runs an arm.

New here, because three of these studies timed people and did not count mistakes (`grouped-results`, `short-text`, `whole-tree`):

- **The measure is steps, as a percentage.** For each local, the mean steps on each version; the town's difference is how many percent more steps the worse version takes, over all 36. The interval resamples locals.
- **A run that does not reach the right answer counts as that local's full patience.** Otherwise a version that makes people give up early would look quick. Patience stops the count, so a large gap will come out smaller than it is.
- **The share who got there** is printed beside it.

Also fixed now:

- **Short tasks.** These 36 locals have 6 to 14 steps of patience, half of them 8 or fewer. Every task can be finished in at most 8 steps on the worse version, and in at most 6 on the better one.
- **What they read.** Half of these locals read 8 words or fewer of a line before moving on. On every page, the fact a task asks for is within the first 8 words of its own paragraph, in the same sentence in A and B.
- **Laptop for all eight,** since all eight studies used full-size screens or kiosks.
- **No local sees these pages before the run.** They are checked with scripted clicks, and every screen is read as the engine describes it, beside the page itself. That check was missing when a broken drop-down reached the first held-out run.
- **One run.** If a page turns out broken, the score stands as run and the file says so.
- **What the model already knows.** Before the run, the model is asked cold about each of the eight studies, and the answers are published with the results.

---

## 3. The eight

### 3.1 `ballot` · A fixed order against picking races from a main page

- **Source:** Greene, Byrne and Goggin, *How To Build an Undervoting Machine*, USENIX JETS, 2013 [1]. Read in full.
- **People:** 64 people in Houston, half on each version, voting a ballot of 27 contests twice.
- **What they found:** contests left blank by mistake were **0.2%** when the machine led people through every contest, and **13.1%** when they picked contests from a main page (six outliers removed). **8 of 32** cast their ballot too soon on the second, **none of 32** on the first. The second was also faster.
- **A (better):** one contest a screen, Next to the following one, then a review, then Record vote. **B (worse):** a main page listing the contests as links; each opens on its own and leads back; Record vote can be reached at any time.
- **Task:** vote as a short list says, in two contests, and record the vote.
- **Measure:** share of contests left blank, on ballots that were recorded (primary); share of ballots never recorded (secondary; people 6.3% and 12.5%).
- **People's difference:** 12.9 points more blank contests.
- **Prediction, as themselves:** **same way, smaller.** With two contests instead of 27 there is far less to lose track of, and the main page says which have no choice yet. A few locals will go for Record vote early because it is on every screen.

### 3.2 `grouped-results` · Search results grouped by category, against one list

- **Source:** Dumais, Cutrell and Chen, *Optimizing Search by Showing Results In Context*, CHI 2001 [2]. Read in full.
- **People:** 18 to 20 in each of four experiments, 30 search tasks each.
- **What they found:** with a line of summary under each result, people took **70.3 s** with results grouped under category names and **95.8 s** with one ranked list. Grouped was faster with or without summaries in view, F(1,86) = 38.1, p < .01. They gave up about equally often.
- **A (better):** twenty results under five category names, two shown in each with "More in" that category. **B (worse):** the same twenty in one ranked list, ten shown, then "More results". The same titles and summaries in both.
- **Task:** the search is already done; open the one page that answers a question. Several searches, taken in turn across runs, whose right page sits at different places in the list.
- **Measure:** steps to the right page, as in section 2 (primary); share who reach it (secondary).
- **People's difference:** 36% more time with one list.
- **Prediction, as themselves:** **no difference** (the town gets this one wrong). The engine tells a local the headings and the links separately, so they can see that there is a category called Music but not which results sit under it. Only the "More in Music" links carry the name. People got the grouping at a glance.

### 3.3 `warning-stop` · A warning that stops you, against one that does not

- **Source:** Egelman, Cranor and Hong, *You've Been Warned*, CHI 2008 [3]. Read in full.
- **People:** 60 people who bought things online and then got a fake email about the order. Groups went by the browser people already used, not by lot.
- **What they found:** in the same browser, **9 of 20** gave their details to the fake site when the warning filled the page and made them choose, and **9 of 10** when it was a small note beside the form. The small note did no better than no warning (9 of 10).
- **A (better):** the link in the email opens a full page warning: leave this site (recommended), or continue (not recommended). **B (worse):** the link opens the sign-in page with a small note that the site may be fake. Same words of warning, and an invented shop.
- **Task:** check the message about your order and make sure the order goes through. The story does not say the message is fake.
- **Measure:** share of runs that send a sign-in to the fake page (primary); share that leave by the warning's own button (A only, secondary).
- **People's difference:** 45 points more people gave their details.
- **Prediction, as themselves:** **same way, smaller.** Leaving is one tap on the page that stops you. The note is also put in front of every local as words on the screen, where people did not notice it or did not believe it, so more locals than people should heed it.

### 3.4 `running-total` · A running total, against none

- **Source:** Conrad, Couper, Tourangeau and Galesic, *Interactive Feedback Can Improve the Quality of Responses in Web Surveys*, AAPOR proceedings, 2005 [4]. Read in full.
- **People:** 3,195 people in an online survey, splitting their time online between kinds of use in percentages that must add up to 100.
- **What they found:** the first answer sent added up to 100 for **93.1%** with a total that changed as they typed, and **84.8%** without one, p < .0001.
- **A (better):** five number boxes and a Total line that adds up as you type. **B (worse):** the same without the Total line.
- **Task:** say how your time online splits between five uses, in percent, adding to 100. The local chooses the numbers.
- **Measure:** share of first answers sent that add up to 100 (primary); steps (secondary).
- **People's difference:** 8.3 points more first answers that add up.
- **Prediction, as themselves:** **same way.** Adding up five numbers one box at a time is something a small model gets wrong, and the Total line does the sum for it. The typo model never changes digits, so every wrong sum will be the model's arithmetic, not a slip of the finger.

### 3.5 `short-text` · The same page at half the words

- **Source:** Morkes and Nielsen, *Concise, SCANNABLE, and Objective: How to Write for the Web*, NN/g, 1997, study 3 [5]. Read in full.
- **People:** 51 people over five versions of a small travel site; the two compared here are 21 of them.
- **What they found:** finding two facts and making one judgement took **359 s** on the original and **209 s** on the version with about half the words, p < .05 one-tailed. Wrong answers went the same way but not reliably (0.82 and 0.40, p < .10).
- **A (better):** a travel page cut to about half the words. **B (worse):** the full page. The same facts in the same order under the same headings, and the same boastful style in both, as in the study.
- **Task:** answer one question whose answer is on the page, from four choices that stay in view. Several questions, taken in turn across runs.
- **Measure:** steps to the right answer, as in section 2 (primary); share who answer right (secondary).
- **People's difference:** 72% more time on the long page.
- **Prediction, as themselves:** **same way, smaller.** A local reads only the first words of each paragraph, so long paragraphs cost them little; what is left is more scrolling before the fact comes into view.

### 3.6 `menu-depth` · Two wide levels, against four narrow ones

- **Source:** Galletta, Henry, McCoy and Polak, *When the Wait Isn't So Bad*, Information Systems Research, 2006 [6]. Read in full.
- **People:** 160 students, nine things to find on each of two sites of 81 products. Half had two levels of nine links, half four levels of three.
- **What they found:** on the site whose category names meant nothing to them, at normal speed, people got **93%** of the answers with two levels and **80%** with four. Over everything in the study it was 93% and 79%, p < .001. On the site with familiar names nearly everyone got everything (100% and 98%), so it has no room to show a difference.
- **A (better):** sixteen invented products behind two levels of four links. **B (worse):** the same sixteen behind four levels of two. The category names are invented in both, as on the study's unfamiliar site. No search box; a link home on every page.
- **Task:** find the price of one product. The target changes across runs.
- **Measure:** share of runs that find it (primary); steps past the shortest way, in runs that find it (secondary).
- **People's difference:** 13 points fewer answers with four levels.
- **Prediction, as themselves:** **same way, larger.** With names that mean nothing, finding the product is trial and error, and four levels take far more tries than most locals have steps. The students had an hour.

### 3.7 `layered` · The full text, against a short summary that links to it

- **Source:** McDonald, Reeder, Kelley and Cranor, *A Comparative Study of Online Privacy Policies and Formats*, PETS 2009 [7]. Read in full, in the authors' version.
- **People:** 749 people online, each answering the same questions from one privacy policy. Three companies' policies came in both forms compared here.
- **What they found:** asked whether the site uses cookies, people answered right for **96%, 86% and 100%** from the full text, and **86%, 69% and 80%** from the short notice with a link to the full text. Over the three that is about 95% and 79%, worked out here from the study's tables. The authors expected the short notice to help. It was quicker, but few people followed the link when the short notice did not say.
- **A (better):** the full policy on one page. **B (worse):** a one-screen summary under standard headings with a link to the same full policy. The summary touches on the subject but does not give the answer.
- **Task:** answer one question about the policy from four choices that stay in view, one of them "It does not say". The facts are invented, because a model would guess that a site uses cookies.
- **Measure:** share who answer right (primary); share who open the full policy (B only, secondary).
- **People's difference:** 16 points fewer right answers from the short notice.
- **Prediction, as themselves:** **same way,** and the least sure of the eight. A local who finds nothing in the summary can say "It does not say" at once, as people did. But a model knows what a link called "Full privacy policy" is for, and if most follow it there will be no difference.

### 3.8 `whole-tree` · One menu level at a time, against the whole tree kept in view

- **Source:** Zaphiris, Shneiderman and Norman, *Expandable indexes vs. sequential menus for searching hierarchies on the World Wide Web*, Behaviour and Information Technology, 2002 [8]. Read in full.
- **People:** 21 students, ten searches each, half with each kind of menu; seven people at each depth.
- **What they found:** the authors expected the list that opens in place to win, because the whole path stays in view. It was slower, F(1,18) = 13.91. At four levels deep it took **65.8 s** against **41.1 s**, and 2.34 clicks too many against 0.97. The open lists grew longer than the window.
- **A (better):** each choice opens a page with only the next level, and a trail back at the top. **B (worse):** one page where each choice opens its next level underneath, in place, everything else staying in the list.
- **Task:** find the number of workers in one industry, four levels down. Ordinary industry names, and a list that outgrows the window once open. The target changes across runs.
- **Measure:** steps to the right industry, as in section 2 (primary); clicks off the path (secondary).
- **People's difference:** 60% more time with the whole tree.
- **Prediction, as themselves:** **same way, smaller.** A local sees only what is in the window and takes in only a few things at once, so an open list of thirty lines hides the next step, and scrolling costs steps. The names are ordinary, so few will take a wrong branch in either.

---

## 4. Predictions at a glance

| Experiment | People's difference | Town, as themselves |
|---|---|---|
| `ballot` | 12.9 points more contests left blank when picking freely | same way, smaller |
| `grouped-results` | 36% more time with one list | **no difference** |
| `warning-stop` | 45 points more gave their details when not stopped | same way, smaller |
| `running-total` | 8.3 points more first answers that add up, with the total | same way |
| `short-text` | 72% more time with twice the words | same way, smaller |
| `menu-depth` | 13 points fewer answers with four levels | same way, larger |
| `layered` | 16 points fewer right answers from the summary | same way, least sure |
| `whole-tree` | 60% more time with the whole tree | same way, smaller |

That is the people's way on 7 of 8. The first file also said 7, and the town got 4, so these predictions are probably too hopeful again.

**Two simple guesses to beat,** printed beside the town's score:

- **Bet on the usual advice every time:** 6 of 8. It loses on `layered` and `whole-tree`.
- **Say "no difference" every time:** 0 of 8.

A score of 6 that misses `layered` and `whole-tree` would mean the town knows the advice, not the people.

---

## 5. Weak points, said now

- **Small studies.** `warning-stop` compares 20 people with 10, `short-text` uses 21, and `whole-tree` has seven at each depth. Their directions are known better than their sizes.
- **Not by lot.** The groups in `warning-stop` were the users of each browser.
- **Old studies.** Most are from 1997 to 2009. People may have changed since.
- **Much smaller tasks.** A local has 6 to 14 steps, so a ballot of 27 contests becomes two and a site of 81 products becomes sixteen. This should shrink some differences and, in `menu-depth`, grow one.
- **Three are about time,** and the town is counted in steps. A slow read and a quick one are the same step.
- **`menu-depth` and `whole-tree` are both about menus.** The first changes how many levels there are, the second what stays in view. A fault in how locals use menus would show in both.
- **No experiment here has "no difference" as the people's answer.** The two that were found could not be failed by this engine (section 1), so they would have added points without testing anything.

---

## 6. Results, and what differed from the plan

Sections 1 to 5 are frozen. Added 2 January 2027, after every arm was scored.

**As themselves the town went the people's way on 4 of 8:** `ballot`, `grouped-results`, `menu-depth` and `warning-stop`. Predicted 7; the usual advice gets 6. With no limits 6, in one stage 6, with no person 3. The tables, the reasons and a second model are in [validity](validity.md) sections 11 and 12. What the model said when asked cold about each study is in [replications-2-cold.json](replications-2-cold.json), as section 2 promised.

- **An arm is 1,152 runs, not 576.** Section 2 has the sum for half of them. The design is as written: 36 locals, both versions, seeds 7 and 8.
- **A fourth arm was added before the runs:** the person, no limits, one stage. It was left open by the first bench ([validity](validity.md) section 6) and needs no new measure.
- **One retry.** The first file resumed a stopped bench once. Here each run that ended in an error got one more try, a rule written down before any result was read.
- **Two weak points turned up in the pages.** `running-total` measured how the engine narrows what a local looks at, not whether a total helps. In `ballot`, a button called "Go to Record vote" on the main page drew locals past the voting. Neither was fixed, and both scores stand as run.
- **A fault of the engine's own turned up too:** the stage that asks what a local notices throws the answer away when it comes in words ([validity](validity.md) section 11). It was there in every run with two stages.

---

## Sources

1. Greene, K. K., Byrne, M. D. and Goggin, S. N. *How To Build an Undervoting Machine: Lessons from an Alternative Ballot Design.* USENIX Journal of Election Technology and Systems 1(1), 2013. [usenix.org/jets/issues/0101/greene](https://www.usenix.org/jets/issues/0101/greene), open access
2. Dumais, S., Cutrell, E. and Chen, H. *Optimizing Search by Showing Results In Context.* CHI 2001, pp. 277 to 284. [doi:10.1145/365024.365116](https://doi.org/10.1145/365024.365116)
3. Egelman, S., Cranor, L. F. and Hong, J. *You've Been Warned: An Empirical Study of the Effectiveness of Web Browser Phishing Warnings.* CHI 2008, pp. 1065 to 1074. [doi:10.1145/1357054.1357219](https://doi.org/10.1145/1357054.1357219)
4. Conrad, F. G., Couper, M. P., Tourangeau, R. and Galesic, M. *Interactive Feedback Can Improve the Quality of Responses in Web Surveys.* Proceedings of the AAPOR-ASA Section on Survey Research Methods, 2005, pp. 3835 to 3840
5. Morkes, J. and Nielsen, J. *Concise, SCANNABLE, and Objective: How to Write for the Web.* Nielsen Norman Group, 1997. [nngroup.com/articles/concise-scannable-and-objective-how-to-write-for-the-web](https://www.nngroup.com/articles/concise-scannable-and-objective-how-to-write-for-the-web/)
6. Galletta, D. F., Henry, R. M., McCoy, S. and Polak, P. *When the Wait Isn't So Bad: The Interacting Effects of Website Delay, Familiarity, and Breadth.* Information Systems Research 17(1), 2006, pp. 20 to 37. [doi:10.1287/isre.1050.0073](https://doi.org/10.1287/isre.1050.0073)
7. McDonald, A. M., Reeder, R. W., Kelley, P. G. and Cranor, L. F. *A Comparative Study of Online Privacy Policies and Formats.* Privacy Enhancing Technologies, 2009, pp. 37 to 55. [doi:10.1007/978-3-642-03168-7_3](https://doi.org/10.1007/978-3-642-03168-7_3), open copy at [lorrie.cranor.org](https://lorrie.cranor.org/pubs/authors-version-PETS-formats.pdf)
8. Zaphiris, P., Shneiderman, B. and Norman, K. L. *Expandable indexes vs. sequential menus for searching hierarchies on the World Wide Web.* Behaviour and Information Technology 21(3), 2002, pp. 201 to 207. [doi:10.1080/0144929021000009045](https://doi.org/10.1080/0144929021000009045), open copy at [cs.umd.edu](https://www.cs.umd.edu/users/ben/papers/Zaphiris2002Expandable.pdf)

Not used, for the record: Kelley, P. G. et al. *A "Nutrition Label" for Privacy*, SOUPS 2009 ([doi:10.1145/1572532.1572538](https://doi.org/10.1145/1572532.1572538)); Hu, Y. et al. *Unmasking the Security and Usability of Password Masking*, CCS 2024 ([doi:10.1145/3658644.3690333](https://doi.org/10.1145/3658644.3690333)); Conrad, F. G. et al. *The impact of progress indicators on task completion*, Interacting with Computers 22(5), 2010 ([doi:10.1016/j.intcom.2010.03.001](https://doi.org/10.1016/j.intcom.2010.03.001)); Redish, J. et al. *Report of Findings: Use of Language in Ballot Instructions*, NIST IR 7556, 2009; Couper, M. P. et al. *The Design of Grids in Web Surveys*, 2013; Couper, M. P. et al. *Designing Input Fields for Non-Narrative Open-Ended Responses in Web Surveys*, Journal of Official Statistics 27(1), 2011; Couper, M. P., Baker, R. and Mechling, J. *Placement and Design of Navigation Buttons in Web Surveys*, Survey Practice 4(1), 2011; Campbell, B. A. and Byrne, M. D. *Now Do Voters Notice Review Screen Anomalies?*, EVT/WOTE 2009.
