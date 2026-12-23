# Labor Market AI Exposure: What Do We Know? The chain rebuilt from public files

Study: Martha Gimbel, Joshua Kendall and Ryan Kulsakdinun, The Budget Lab at Yale, 19 February 2026. The authors posted a workbook of data and results and no code. This folder holds code written from the page's method section, on public files. See [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md) for results and limits.

## Run
`sh run_all.sh` (Python 3.11.11, pandas 2.2.3, numpy 1.26.4, statsmodels 0.14.6, openpyxl 3.1.5; curl). Downloads about 0.3 GB, then half a minute.
One file needs a browser: the BLS crosswalk https://www.bls.gov/soc/2018/soc_2010_to_2018_crosswalk.xlsx, saved in `inputs/crosswalk/`. bls.gov refuses scripts.
A run ends with exit code 0 and the last line of `out/checks.txt` gives the main number. The files by occupation (`out/measures.csv`, `out/controls.csv`, `out/tier*_occupations.csv`, `out/employed_by_occ_sex_*.csv`, `out/variants/`) are written by the run and are not in the repository.

## Scripts
| Script | Does | Writes |
|---|---|---|
| `code/00_fetch.py` | plain downloads, addresses and sha256 | `inputs/SOURCES.tsv` |
| `code/01_measures.py` | the six exposure measures on SOC 2018 codes. `--multi mean` averages instead of summing | `out/measures.csv` |
| `code/02_controls.py` | share of women (CPS), salary (OEWS), major occupation. `--women cps2025`, `--minemp 0` | `out/controls.csv` |
| `code/03_estimate.py` | z-scores, weights, score, variance, dropped occupation, regressions. `--scores workbook` starts from the authors' published scores | `out/tier2_*`, `out/tier1_*` |
| `code/04_checks.py` | comparison with the published numbers | `out/checks.txt` |
| `code/05_sensitivity.py` | the variants named before the first estimate | `out/sensitivity.tsv` |
| `code/06_diagnostics.py` | written after the main number: which reading of two controls gives the authors' Figures 3 and 4 | `out/diagnostics.tsv` |
| `code/07_second_check.py` | by a second agent: the sums and zeros in the authors' files, and the main regression with the share of women shuffled | `out/second_check.txt` |

`out/choices.tsv` lists every choice the page does not settle.

## Inputs
All public; addresses, dates and hashes in `inputs/SOURCES.tsv`. The repository holds none of them.
- Exposure measures: AIOE-Data/AIOE, openai/GPTs-are-GPTs, gschubert/website (gh-pages) and microsoft/working-with-ai on GitHub.
- O*NET 25.0 and 25.1, onetcenter.org (CC BY 4.0).
- CPS basic monthly public use files, 2024 and 2025, and the 2018 occupation code list: Census Bureau.
- OEWS May 2024: US Bureau of Labor Statistics, copy in the authors' repository AI-Employment-Model.
- For checks only: the authors' workbook and their later file `soc_data.csv` (repository budget-lab-interactives).
