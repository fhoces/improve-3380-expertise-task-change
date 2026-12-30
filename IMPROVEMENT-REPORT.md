# Improvement report: Expertise

| | |
|---|---|
| Study | Expertise |
| Authors | David Autor and Neil Thompson, 2025 |
| Version used | Journal of the European Economic Association 23(4), 1203-1271, https://doi.org/10.1093/jeea/jvaf023 |
| Census score before | 3 of 6: code not published; wages, hours and the 1977 task texts are in the package of a companion article that shares an author |
| Census score after | 4 of 6: the whole chain runs with free stand-ins and does not give the printed numbers; marks "our code", "public word frequencies in place of the printed guide", "our embedding model", "equal weights of 1977 job titles" |
| Date | 23 December 2026 |
| Done by | Claude Opus 5.6, under the census project's improvement protocol |
| Cost | 2.60 dollars at API list prices for the second check and this repository. The first agent also worked on other studies, and its cost is not counted here |

## 1. Summary
The authors publish no code for their central estimates: how wages and employment of occupations moved with the expertise of the tasks they lost and gained from 1980 to 2018. This improvement adds code for the whole chain, from the texts of job tasks to column 5 of Tables 4 and 5. It gives 0.106 against the printed 0.175 for wages and -0.226 against -0.510 for employment: the same signs, smaller sizes, a miss. Two inputs are replaced by free ones, a printed word guide and a paid language model, so the miss says little about the paper: with small changes in one setting our numbers move a lot.

## 2. What the authors published
The article. The occupation data come from the replication package of "New Frontiers: The Origins and Content of New Work, 1940-2018" (Autor, Chin, Salomons and Seegmiller), which is public and holds the 1977 job definitions by title, wages and hours. Searched on 17 December 2026 for code of this article: GitHub, Zenodo (also the journal's collection), OSF, Harvard Dataverse, Crossref and the first author's data page: nothing. The article's page at the publisher, the working paper's page and the second author's page were opened in a browser on 23 December 2026: no package. openICPSR answered the script with an error and was not searched.

## 3. What was improved
Code (`code/`) for each step:
1. **Tasks.** 29,063 tasks of 1977, cut from 3,802 job definitions, and 17,649 tasks of 2018 from O*NET 23.0.
2. **Expertise of a task.** The rarer its words, the higher. The article uses the Standard Frequency Index of a printed commercial guide. The code uses the frequencies of the open package wordfreq, on the same scale.
3. **Tasks lost and gained.** A task counts as kept when a task of the other year in the same occupation is close to it in meaning. The article uses a paid model. The code uses the free model all-MiniLM-L6-v2 on a laptop.
4. **Occupations.** 302 occupations with their wages and hours in 1980 and 2018, and the two regressions.

## 4. How it was checked
- **Main output: a miss.** Column 5, change in expertise. Rule fixed in advance: both within 4 percent.

| | Printed | Here |
|---|---|---|
| Wages (Table 4) | 0.175 (standard error 0.047) | 0.106 (0.052) |
| Employment (Table 5) | -0.510 (0.199) | -0.226 (0.224) |

  The change in the number of tasks also misses, and for wages it changes sign: -0.034 against 0.334, and 0.447 against 1.430 for employment. All ten columns are in `out/tables.csv`. With standard errors that allow for unequal spread, no expertise coefficient of ours differs from zero at the usual 5 percent.
- **How far the closeness setting decides.** Our cut-off (1.098) was set on Figure 8 alone, before any result. At the two ends of the interval that fits the figure equally well, the wage coefficient is 0.037 and 0.105. With other cut-offs from 0.75 to 1.10 it runs from -0.030 to 0.126. `out/variants.csv` has 20 versions. None matches.
- **What agrees with print.**
  - File clerks have 38 tasks in 1977 and 19 in 2018. With 5 and 1 of them changed, these give the printed 13.16 and 5.26 percent (Figure 8).
  - 3,802 job titles of 1977 (printed 3,810), 207 O*NET titles that share a broader code (printed 207), 302 occupations (printed 303; supervisors of guards have no O*NET tasks in our links).
  - Hours in 1980 by occupation group: all 12 shares equal Table 3 to the printed digit. Log wage in 1980: 2.77 against 2.78. Change per decade: 0.060 against 0.06. By group the wages of 1980 are within 0.01.
  - The task of physicists that the article scores (page 1227): 55.4 against 55.0.
  - Mean change in expertise: 0.79 against 0.82 (Table 3, times 100, per decade).
- **What does not.**
  - Figure 8: our model finds the 5 tasks removed and none of the one added, and sorts 6 of the 8 named tasks as in print. The file clerks' expertise is -0.68 and 0.00 here, 0.22 and 0.51 in print.
  - The mean index of a task is 55.5, against 61.6 (page 1227, before the article limits the extreme scores). After that step it is 50.7: 47 percent of the words of the tasks then get one common value. The words with a printed score show the same scale, not the same values: color 59.1 (61.0), mop 43.9 (44.0), luminance 35.4 (30.5), workpiece 36.0 (25.9).
  - Expertise by occupation group in 1980 correlates 0.69 with Table 3. Health services differ most: 0.44 against -1.30. That group has two occupations here, dental assistants and health aides. Nurse aides are one of 16 job titles of health aides and get an equal weight with the others, because the numbers of workers by title are not at hand.
- **Test.** 12 made-up cases with answers known by hand: all pass.
- **Second check.** Another agent computed the caliper and both coefficients with its own code and got the same numbers under the same rules. It corrected one error: the code dropped "etc" and one-letter words, which the list of choices does not say. The two coefficients were 0.107 and -0.223 before.

## 5. What it does not do
It does not test the article's result with the article's own measure. For that one needs the printed word guide, the paid model and the numbers of workers by job title in 1971. It does not redo the part on routine tasks, or the tables by sex and education.

## 6. Choices the paper does not state
How a definition is cut into tasks; the tool for word forms; which O*NET job titles are counted in Google Books; whether two tasks are compared inside an occupation or over all of them. Three more replace inputs: the word frequencies, the language model with its cut-off, and equal weights for the job titles of 1977, because the survey file with the number of workers by title is behind a sign-in. All are in `out/choices.tsv`, fixed before any score or regression. Three were changed after a first version and still before any score; `out/choices.tsv` says which and why.

Two gaps in the inputs are filled by us. Six O*NET occupations are not in the list of links and take the occupation of their nearest codes. The employment table hides some figures: ten broader codes have none, and four count private or public workers only. Totals of the states in place of these figures give 0.104 and -0.209. The codes are in `out/checks.txt`.

Two details are not in the list of choices. The 140,000 words are the most frequent ones made of letters only. In two occupations all added tasks have weight zero: they count in the share of added tasks and not in expertise. With the other option for both, the coefficients are 0.102 and -0.212.

## 7. How to get the data
The replication package of "New Frontiers" (Harvard Dataverse, doi:10.7910/DVN/7RYD2E, with a link to a folder of files); O*NET 23.0; the employment table of the Bureau of Labor Statistics of May 2018; the lists of Webb and Dorn between occupation codes; the language model. Addresses and checksums: `inputs/SOURCES.tsv`. The repository holds no data.

## 8. How to run it
Python 3.11 with pandas 3.1.2, numpy 2.4.6, statsmodels 0.15.0, nltk 3.10.4, openpyxl 3.1.5, wordfreq 3.1.1, textstat 0.7.13 and onnxruntime 1.32.0, from the folder `improved/`:

    python3 -I test/run_test.py
    python3 code/fetch_ngram.py
    python3 code/embed.py
    python3 code/run.py
    python3 code/run.py --others

The first needs no input file. The others need the files listed in `improved/README.md`.

## 9. Files
There is no `original/` folder: nothing of the authors is included. In `improved/`: `code/`, the programs; `test/`, the made-up cases and their result; `out/`, checks, both tables, other choices and the list of choices; `inputs/SOURCES.tsv`, where every input comes from.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 4 of 6, does not change.
