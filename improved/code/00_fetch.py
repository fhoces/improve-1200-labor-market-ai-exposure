"""Downloads every public input with plain file requests (no table tool, no sign-in) and writes inputs/SOURCES.tsv.
Usage: python3 code/00_fetch.py            (from the study folder; a file already there is kept)
Census asks for 3 seconds between requests (robots.txt): the script waits."""
import hashlib, os, subprocess, sys, time, datetime
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'inputs')
GH = 'https://raw.githubusercontent.com/'
C = 'https://www2.census.gov/programs-surveys/'
F = [
 ('exposure/AIOE_DataAppendix.xlsx', GH+'AIOE-Data/AIOE/main/AIOE_DataAppendix.xlsx', 'Felten, Raj, Seamans: AIOE by SOC 2010; no licence stated, asks for a citation'),
 ('exposure/occ_level.csv', GH+'openai/GPTs-are-GPTs/main/data/occ_level.csv', 'Eloundou and others: ratings by O*NET-SOC 2019 occupation'),
 ('exposure/genaiexp_estz_occscores.csv', GH+'gschubert/website/gh-pages/genaiexp_estz_occscores.csv', 'Eisfeldt, Schubert, Zhang (Taska): scores by SOC 2010; asks for a citation'),
 ('exposure/soc_ai_applicability_scores_2025-08.csv', GH+'microsoft/working-with-ai/cc13bcac13af3897728eae0a9a731f97fa8f6235/soc_ai_applicability_scores.csv', 'Tomlinson and others: score by SOC 2018, first release (August 2025); the file of December 2025 holds revised values'),
 ('crosswalk/2010_to_2019_Crosswalk.csv', 'https://www.onetcenter.org/taxonomy/2019/walk/2010_to_2019_Crosswalk.csv?fmt=csv', 'O*NET-SOC 2010 to 2019, CC BY 4.0'),
 ('crosswalk/2018-occupation-code-list-and-crosswalk.xlsx', C+'demo/guidance/industry-occupation/2018-occupation-code-list-and-crosswalk.xlsx', 'Census 2018 occupation codes and SOC 2018, US government'),
 ('onet/db_25_0_text.zip', 'https://www.onetcenter.org/dl_files/database/db_25_0_text.zip', 'last O*NET release on SOC 2010, CC BY 4.0'),
 ('onet/db_25_1_text.zip', 'https://www.onetcenter.org/dl_files/database/db_25_1_text.zip', 'first O*NET release on SOC 2018, CC BY 4.0'),
 ('oews/national_M2024_dl.csv', GH+'Budget-Lab-Yale/AI-Employment-Model/main/resources/national_M2024_dl.csv', 'BLS OEWS May 2024 national file, copy in the authors\' later repository (bls.gov refuses scripts)'),
 ('authors_later/soc_data.csv', GH+'Budget-Lab-Yale/budget-lab-interactives/main/tools/ai-labor-market-tracker/data/crosswalks/soc_data.csv', 'the authors\' later file of the six measures on SOC 2018; used in tier 1 and as a check of tier 2'),
 ('authors/TBL-Data-AI-Exposure-What-do-we-know-202602-Updated.xlsx', 'https://budgetlab.yale.edu/sites/default/files/2026-02/TBL-Data-AI-Exposure-What-do-we-know-202602-Updated.xlsx', 'the workbook published with the study'),
 ('cps/2024_layout.txt', C+'cps/datasets/2024/basic/2024_Basic_CPS_Public_Use_Record_Layout_plus_IO_Code_list.txt', 'record layout'),
]
for y in (24, 25):
    for m in 'jan feb mar apr may jun jul aug sep oct nov dec'.split():
        if (y, m) == (25, 'oct'): continue   # no October 2025 survey (government shutdown)
        F.append((f'cps/{m}{y}pub.dat.gz', C+f'cps/datasets/20{y}/basic/{m}{y}pub.dat.gz', 'CPS basic monthly public use file'))
# Not fetched here: crosswalk/soc_2010_to_2018_crosswalk.xlsx (US Bureau of Labor Statistics, November 2017).
# https://www.bls.gov/soc/2018/soc_2010_to_2018_crosswalk.xlsx refuses scripts: download it in a browser and put it in
# inputs/crosswalk/. Expected sha256: see BLS_SHA.
BLS_SHA = 'f3a847561562d3e5a30eb848f2902a5f7b02e9c48b3d7f2cc8879899fbc242a7'
src = os.path.join(B, 'SOURCES.tsv')
done = {l.split('\t')[0] for l in open(src)} if os.path.exists(src) else set()
out = open(src, 'a')
if not done: out.write('file\taddress\tdate\tsha256\tbytes\tnote\n')
for f, u, n in F:
    p = os.path.join(B, f); os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p):
        r = subprocess.run(['curl', '-sSL', '--fail', '--max-time', '300', '-A', 'curl/8', '-o', p, u], capture_output=True, text=True)
        time.sleep(3)
        if r.returncode:
            print('FAILED', f, r.stderr.strip())
            if os.path.exists(p): os.remove(p)
            continue
    if f not in done:
        b = open(p, 'rb').read()
        out.write('\t'.join([f, u, datetime.date.today().isoformat(), hashlib.sha256(b).hexdigest(), str(len(b)), n]) + '\n'); out.flush()
b = os.path.join(B, 'crosswalk/soc_2010_to_2018_crosswalk.xlsx')
if not os.path.exists(b): print('MISSING', b, '(browser download, see the note in this script)')
elif hashlib.sha256(open(b, 'rb').read()).hexdigest() != BLS_SHA: print('WARNING: the BLS crosswalk is not the version used here')
print('done')
