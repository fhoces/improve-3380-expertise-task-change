"""Frequency in Google Books, 2018, of the reported job titles of O*NET occupations that share a 6-digit code (paper, footnote 16).
usage: python3 code/fetch_ngram.py   -> inputs/ngram/freq.json. About 180 requests, one every 3 seconds; an answer already saved is not asked again."""
import json, os, re, sys, time, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import H, onet
F = f"{H}/inputs/ngram/freq.json"; os.makedirs(os.path.dirname(F), exist_ok=True)
have = json.load(open(F)) if os.path.exists(F) else {}
def clean(t): return re.sub(r"\s+", " ", re.sub(r"\(.*?\)|[^A-Za-z' ]", " ", t)).strip()
def main():
    tasks, titles = onet(); codes = sorted(set(tasks.code)); s6 = [c[:7] for c in codes]
    shared = {c for c in codes if s6.count(c[:7]) > 1}
    todo = sorted({clean(t) for t in titles[titles.code.isin(shared)].title} - set(have)); todo = [t for t in todo if 1 <= len(t.split()) <= 5]
    for k in range(0, len(todo), 12):
        b = todo[k:k + 12]; q = urllib.parse.urlencode({"content": ",".join(b), "year_start": 2015, "year_end": 2018, "corpus": "en-2019", "smoothing": 0, "case_insensitive": "true"})
        try: r = json.load(urllib.request.urlopen("https://books.google.com/ngrams/json?" + q, timeout=60))
        except Exception as e: print("stopped:", e, k, "of", len(todo)); break
        got = {}
        for x in r:
            n = x["ngram"].replace(" (All)", "").strip().lower()
            if x.get("type") in ("CASE_INSENSITIVE", "NGRAM") and len(x["timeseries"]) == 4: got[n] = max(got.get(n, 0), x["timeseries"][-1])
        for t in b: have[t] = got.get(t.lower(), 0.0)
        json.dump(have, open(F, "w"), indent=0); time.sleep(3)
    print(len(have), "titles,", sum(v > 0 for v in have.values()), "found;", len([t for t in todo if t not in have]), "left")
if __name__ == "__main__": main()
