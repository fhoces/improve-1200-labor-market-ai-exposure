# Improvement of "Labor Market AI Exposure: What Do We Know?" (Gimbel, Kendall and Kulsakdinun)

The Budget Lab at Yale, 19 February 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

**Level since 29 December 2026: 6 of 6.** The census project's match rule changed that day to within 10 percent of the printed number, with no rounding condition; see the note of that date at the end of the report. 29 December 2026: level 4 to 6, match rule changed to within 10 percent of the printed number (was 4 percent and rounding).

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the page
by the census project, that goes from public files to the study's main regression (how much more six measures of exposure to AI disagree on the
more exposed occupations). It gives 0.0603 against the published 0.0617. Everything is in `improved/`. It holds none of the authors' materials
and no input data.

## Where to get the original materials

- **The study**: https://budgetlab.yale.edu/research/labor-market-ai-exposure-what-do-we-know. The authors published a workbook of data and
  results, linked on that page, and no code. Section 2 of the report lists the places searched.
- **The authors' later file of the six measures** (used for checks only): `soc_data.csv` in
  https://github.com/Budget-Lab-Yale/budget-lab-interactives.
- **The six measures at their sources** (public): https://github.com/AIOE-Data/AIOE, https://github.com/openai/GPTs-are-GPTs,
  https://github.com/gschubert/website (branch gh-pages) and https://github.com/microsoft/working-with-ai (first release of the scores).
- **O*NET 25.0 and 25.1** (public, CC BY 4.0): https://www.onetcenter.org/db_releases.html.
- **Current Population Survey, basic monthly files, 2024 and 2025** (public): https://www2.census.gov/programs-surveys/cps/datasets/.
- **Occupational Employment and Wage Statistics, May 2024** (public): US Bureau of Labor Statistics; the script takes the copy in
  https://github.com/Budget-Lab-Yale/AI-Employment-Model.
- **Crosswalk from SOC 2010 to SOC 2018** (public): https://www.bls.gov/soc/2018/soc_2010_to_2018_crosswalk.xlsx. Download it in a browser:
  the site refuses scripts.

All addresses, dates and checksums are in `improved/inputs/SOURCES.tsv`. No input needs a sign-in or a key.

## Running

Python 3.11. From `improved/`, with the crosswalk saved in `inputs/crosswalk/`:

    pip install -r requirements.txt
    sh run_all.sh      # downloads the other inputs (about 0.3 GB), runs the chain and the checks
