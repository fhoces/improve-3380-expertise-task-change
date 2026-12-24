"""Expertise of words and tasks: 100 minus an index of word frequency (our stand-in for the Standard Frequency Index)."""
import os, re
import numpy as np, textstat, wordfreq
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
STOP = set(stopwords.words("english")); L = WordNetLemmatizer()
def easy_words():
    return set(open(os.path.join(os.path.dirname(textstat.__file__), "resources", "en", "easy_words.txt"), encoding="utf-8").read().lower().split())
def table(n=140_000, winsor=True):
    """word -> index, 10 x (log10 of the frequency per million + 4)"""
    w = [x for x in wordfreq.top_n_list("en", 2 * n, wordlist="large") if re.fullmatch(r"[a-z]+", x)][:n]
    s = {x: 10 * (np.log10(wordfreq.word_frequency(x, "en", wordlist="large") * 1e6) + 4) for x in w}
    if winsor:
        easy = easy_words(); a = np.array([s[x] for x in w if x in easy]); b = np.array([s[x] for x in w if x not in easy]); lo, hi = np.quantile(a, .1), np.quantile(b, .9)
        s = {x: (max(v, lo) if x in easy else min(v, hi)) for x, v in s.items()}
    return s
def terms(text):
    out = []
    for t in re.findall(r"[a-z]+", text.lower()):
        if t in STOP: continue
        m = L.lemmatize(t, "n"); out.append(m if m != t else L.lemmatize(t, "v"))
    return out
def score(tasks, tab):
    """mean expertise of the words of each task; the share of words with no score"""
    miss = tot = 0; r = []
    for t in tasks:
        w = terms(t); v = [100 - tab[x] for x in w if x in tab]; miss += len(w) - len(v); tot += len(w); r.append(np.mean(v) if v else np.nan)
    return np.array(r), miss / tot
