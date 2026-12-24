# Code: the expertise of job tasks in 1977 and 2018, and the regressions of Tables 4 and 5

The report is in [IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md). No data are included. Python 3.11 with the packages of section 8 of the report, and the
stop words and WordNet of nltk (`python3 -m nltk.downloader stopwords wordnet omw-1.4`).

    python3 -I test/run_test.py        # made-up cases; needs no input file
    python3 code/fetch_ngram.py        # frequencies of 1,758 job titles from Google Books, slow on purpose (about 8 minutes)
    python3 code/embed.py              # vectors of the tasks, on this machine (a few minutes)
    python3 code/run.py                # caliper, data checks, both tables: out/checks.txt and out/tables.csv
    python3 code/run.py --others       # other choices, one at a time: out/variants.csv

Save the inputs in `inputs/` under these names. `inputs/SOURCES.tsv` has the address and checksum of each.

| Folder | Files | From |
|---|---|---|
| `newfrontiers/` | `dot77_dot91_occ1990dd_18_xwalk.dta`, `occ1990dd_18_broadocc_xwalk.dta`, `indocc_wagebill_1980.dta`, `indocc_wagebill_2018.dta`, `1980_emp_hrsw_by_ind_occ.dta`, `2018_emp_hrsw_by_ind_occ.dta` | the replication package of "New Frontiers" |
| `onet/` | `db_23_0.zip` | O*NET 23.0, text files |
| `crosswalk/` | `onet_to_occ1990dd.dta`; `occ1980_occ1990dd.dta` and `occ2010_occ1990dd.dta` | Michael Webb; David Dorn |
| `oews/` | `national_owner_M2018_dl.xlsx` | Bureau of Labor Statistics, May 2018 |
| `model/` | `onnx_model.onnx`, `vocab.txt` | the language model all-MiniLM-L6-v2 |

- `code/common.py`: reads the inputs, cuts the 1977 definitions into tasks, and links occupations.
- `code/score.py`: the expertise of words and tasks. `code/embed.py`: vectors of the tasks. `code/run.py`: everything after that.
- `code/occ2018_map.csv`: our table from census occupation codes of 2018 to the consistent occupations, codes only.
- `out/choices.tsv`: every choice, fixed before the first score or regression; `out/frozen_at.txt`: when, and what had been seen.
