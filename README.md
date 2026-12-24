# Improvement of "Expertise" (Autor and Thompson)

Journal of the European Economic Association 23(4), 2025, pages 1203 to 1271 (also NBER Working Paper 33941).

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, from the texts of job tasks to column 5 of Tables 4 and 5. It runs and does not give the printed numbers. Everything is in
`improved/`. It holds none of the authors' materials and no input data.

## Where to get the original materials

- **The paper**: https://doi.org/10.1093/jeea/jvaf023. No code or data of the authors for it was found. Section 2 of the report lists the places searched.
- **Occupation data and the 1977 job definitions**: the replication package of "New Frontiers: The Origins and Content of New Work, 1940-2018"
  (Autor, Chin, Salomons and Seegmiller), https://doi.org/10.7910/DVN/7RYD2E, with a link to a folder of files.
- **O*NET 23.0** (public, CC BY 4.0): https://www.onetcenter.org/dl_files/database/db_23_0_text.zip.
- **Employment by occupation, May 2018**: Bureau of Labor Statistics, https://www.bls.gov/oes/tables.htm.
- **Links between occupation codes**: https://www.ddorn.net/data.htm and https://www.michaelwebb.co/.
- **Language model** all-MiniLM-L6-v2 (Apache 2.0): https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2.

`improved/inputs/SOURCES.tsv` has the address and checksum of each file.

## Running

Python 3.11 with the packages of section 8 of the report. From `improved/`:

    python3 -I test/run_test.py        # made-up cases, needs no input file
    python3 code/fetch_ngram.py        # job titles in Google Books, about 8 minutes
    python3 code/embed.py              # vectors of the tasks, a few minutes
    python3 code/run.py                # checks and both tables
    python3 code/run.py --others       # other choices, one at a time

Where to save each input is in `improved/README.md`.
