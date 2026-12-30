# Improvement report: Labor market AI exposure

| | |
|---|---|
| Study | Labor Market AI Exposure: What Do We Know? |
| Authors | Martha Gimbel, Joshua Kendall and Ryan Kulsakdinun (The Budget Lab at Yale), 2026 |
| Version used | Web page of 19 February 2026, https://budgetlab.yale.edu/research/labor-market-ai-exposure-what-do-we-know, with its workbook marked "Updated" |
| Census score before | 3 of 6: code not published (a workbook of data and results is posted) |
| Census score after | 6 of 6 since 29 December 2026 (matches, from raw data), under the match rule of that date: within 10 percent of the printed number (note of 29 December 2026 below). Before: 4 of 6: the chain runs from public source files, and the main number is close but does not round to the published one, which the census asks for here (section 4); marks "our code", "crosswalk rule read off a later file of the authors" |
| Date | 23 December 2026 |
| Done by | Claude Opus 5.6, under the census project's improvement protocol |
| Cost | 5.10 dollars at API list prices: 3.12 for the searches, the code and its checks and 1.98 for the second check and this repository |

## 1. Summary
The authors posted their results and no code, and one variable of the main regression (the share of women by occupation) was not published. This work adds code for the whole chain, from the six measures' own files to the regression. The main coefficient comes out at 0.0603 against 0.0617 published, 2.2 percent lower. That is inside the 4 percent rule set before the estimate, but that rule would also pass a version known to be wrong. In that case the census asks that the result round to the printed number, and it does not. So it counts as a miss: level 4 of 6.

## 2. What the authors published
- The page and a workbook with the z-scores, the combined score, the variance and the regression tables. No code.
- Later repositories of the Budget Lab on GitHub hold the six measures on common occupation codes and a script for the combined score. They hold no code for the variances or the regressions, and no crosswalk from the studies' own files.
- Searched on 18, 22 and 23 December 2026: GitHub, Harvard Dataverse, Zenodo, OSF (18 December only), DataCite, the authors' pages. openICPSR gave an error. No package for this study.

## 3. What was improved
- The six measures on SOC 2018 codes, built from each study's own public file (`code/01_measures.py`).
- The controls: share of women from the Census Bureau's CPS files, salary from the BLS wage survey, major occupation (`code/02_controls.py`).
- The combined score, the variance, the dropped occupation and the regressions (`code/03_estimate.py`).

## 4. How it was checked
The match rule and the choices for the controls were written before the first estimate. A second agent, which did not write the code, ran everything again and got the same files byte for byte. It also wrote the chain a second time, with other tools, and got the same coefficient, 0.0603 (0.0086).

The first five checks below pass partly by construction. The way to carry scores from older to newer occupation codes was read off a later file of the authors, before any regression (section 6). They show that the rule is the authors' rule, not that we found it from the page alone.

| Check | Result |
|---|---|
| Six measures against the authors' later file, 867 codes | equal to 14 decimals or better: passed |
| Occupations: any measure, all six, after the drop | 867, 779, 778, as published: passed |
| z-scores, score and variance against the workbook, 778 occupations | equal to 13 decimals or better: passed |
| Weights against Table A2 | equal to the printed digits: passed |
| Slope without controls | 0.0547, published 0.0547: passed |
| **Main: coefficient with controls (Table A4)** | **0.0603 (0.0086), published 0.0617 (0.0088), -2.2 percent: inside the 4 percent band, does not round to the published number: counted as a miss** |
| Specification 2 with controls | 0.1161, published 0.1164 |
| R-squared | 0.2351, published 0.2357 |
| Averages by fifth of women share (Figure 4) | gaps up to 0.030 in the variance and 0.45 in the score: **fell short** |
| Averages by fifth of salary (Figure 3) | gaps up to 0.007 and 0.16: **fell short** |
| Coefficient on women | -0.071, published -0.121: our women share is not the authors' variable |

How much the match proves. The steps up to the score and the variance are exact. The controls are not the authors' variables to the digit. The rule is not empty: without salary (0.0568), without major occupation (0.0584) or without any control (0.0547) the number fails it.

The rule says almost nothing about the share of women. With that variable left out the coefficient is 0.0594, which also passes. With its values shuffled at random among the occupations, 1,000 times, it passes 77 times in 100 (`out/second_check.txt`). The census has a stricter rule for such a case: when the band also passes a version known to be wrong, the result must round to the printed number. It was applied after the result was known, and 0.0603 does not round to 0.0617. So the level is 4, not 6. The closeness still supports the main coefficient. It does not show that the share of women is right, and the two checks on that variable in the table say that it is not the authors' variable.

A test made after the main number was known asked which reading of the share of women comes closest to the authors' Figure 4. Of the 21 readings tried, the three closest use the CPS of 2024, the 50,000 minimum, and an occupation's own share only when its Census code stands for that occupation alone (or, in two of them, when the Census list writes the occupation's code out in full). Every other occupation gets the share of its major group. These three give a main coefficient between 0.0615 and 0.0617, and close to -0.12 for women. This may be what the authors did. It was picked with their results in view, so it is not a result of this work: **the result is 0.0603**. All readings are in `out/diagnostics.tsv`.

## 5. What it does not do
- It does not reproduce the authors' women share or salary to the digit, Figures 3 and 4, the comparison that includes Webb's measure, the missing-data tests or the density plots.
- It does not judge the exposure measures.

Three facts about the authors' files, with their effect here (`out/second_check.txt`, `out/sensitivity.tsv`):
- Scores that meet in one new code. For 16 of the 778 occupations, several older codes with a score feed one new code. In the authors' later file, and in the z-scores of the study's workbook, the value on the AIOE and on the two Eisfeldt measures is the sum of the similarity-weighted scores. A mean does not give the values in the file. The page says that the similarity scales the score and does not mention a sum. The average variance of the 16 is 1.03, against 0.22 for the others. The dropped occupation, software quality assurance analysts and testers, is the sum of three codes.
- Zeros. For 28 occupations, software developers among them, the later file holds a zero on these three measures, and the z-scores of the workbook agree with it. All 28 have a score under their older code. The O*NET release that gives the authors' other values (25.1) has no ability data under their new code.
- With averages instead of sums, missing values instead of zeros, and no occupation dropped, the coefficient is 0.0497 (0.0067) on 751 occupations: positive, and about a fifth smaller.

With standard errors robust to heteroskedasticity the main coefficient has a standard error of 0.0194 instead of 0.0086. It stays more than three standard errors from zero.

## 6. Choices the paper does not state
In `out/choices.tsv`.
- The crosswalk choices (the sum, the zeros, the O*NET releases, the release of the Microsoft score file, the equal split of broad codes) are not all stated on the page. They were settled on a file the authors posted later for another product (`soc_data.csv`, six measures by occupation), before any regression was run. The chain reads no value from that file.
- The choices for the share of women, the salary and the standard errors were fixed in advance, with no comparison.
- The minimum of 50,000 employed people is the rule of the BLS annual table by occupation and sex: "values not shown where base is less than 50,000" (Table 11, annual averages 2024, archived copy of 31 May 2025: https://web.archive.org/web/20250531105714/https://www.bls.gov/cps/cpsaat11.htm). The study does not say that it follows that rule. Using it is our choice. With no minimum the coefficient is 0.0594.

## 7. How to get the data
Every input is public; `inputs/SOURCES.tsv` lists addresses and hashes. The script fetches all but one. The BLS crosswalk of occupation codes must be downloaded in a browser because bls.gov refuses scripts; the copy used here comes from the data archive of Goldschlag and Eckhardt, whose method the study follows. The BLS wage file is the copy in the authors' own repository. Both were compared with archived copies of the BLS originals: the crosswalk is the same file, and the 853 entries used for mean wages agree. The repository holds no data.

## 8. How to run it
Python 3.11 with pandas, numpy, statsmodels and openpyxl (`pip install -r requirements.txt`). From the folder `improved/`: `sh run_all.sh`. It downloads about 0.3 GB, then runs for about a minute.

## 9. Files
`improved/`: `code/`, `run_all.sh`, `README.md`, `inputs/SOURCES.tsv` (addresses and hashes) and `out/` (results, checks, choices, sensitivities, diagnostics, second check). The files by occupation are not included, because they hold the scores of other authors: the scripts write them. The authors' workbook is on their page.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. This report was written under the earlier rule (within 4 percent, and in some cases rounding to the printed digits). Nothing in the code or the outputs changed. 0.0603 against 0.0617 is 2.3 percent below: a match. A known wrong version, with the share of women by occupation shuffled at random, also falls within 10 percent (and within 4 percent in 77 runs of 100). The project lead chose that a known wrong version inside the threshold does not make a match a miss; it is said beside the result, as here. The chain runs from raw public files: 6 of 6.

29 December 2026: level 4 to 6, match rule changed to within 10 percent of the printed number (was 4 percent and rounding).
