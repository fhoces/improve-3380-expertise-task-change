"""From task texts to column 5 of Tables 4 and 5 ("Expertise").
usage: python3 code/run.py            the frozen choices: caliper on Figure 8, data checks, both tables
       python3 code/run.py --others   the same with other choices, one at a time (out/variants.csv)"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import score as sc
import statsmodels.api as sm
N, DEC = f"{H}/inputs/ngram/freq.json", 3.8
# Figure 8: the eight tasks it names (by a few words of each), and whether the authors kept them
NAMED77 = {"keypunch": False, "sorts according to file system": True, "traces missing file": True, "special filing": True}
NAMED18 = {"Scan or read incoming": True, "Keep records of materials filed": True, "Place materials into storage": True, "Input data, such as file": False}

class Data:
    def __init__(s, flagged=True, green="new", core=False, ngram=True, tab=None):
        from fetch_ngram import clean
        s.t77 = dot(flagged); s.t18, titles = onet(green, core); codes = sorted(set(s.t18.code)); m, s.guessed = onet_to_occ(codes); s.t18["occ"] = s.t18.code.map(m)
        # weights of 1977 titles: equal; of O*NET codes: employment, split by the Google Books frequency of the reported titles
        e, s.joint = oews(codes); f = json.load(open(need(N))) if ngram else {}; q = {c: 0.0 for c in codes}
        for c, t in zip(titles.code, titles.title):
            if c in q: q[c] += f.get(clean(t), 0.0)
        w = {}
        for c in codes:
            sib = [k for k in codes if k[:7] == c[:7]]; tot = sum(q[k] for k in sib); w[c] = e[c[:7]] * (q[c] / tot if tot > 0 else 1 / len(sib)) if e[c[:7]] > 0 else np.nan
        W = pd.Series(w); o = pd.Series(m)
        for j in set(o):   # an occupation where no code has employment data: equal weights; elsewhere such a code gets none
            k = o.index[o == j]; W[k] = W[k].fillna(0) if W[k].fillna(0).sum() > 0 else 1.0
        s.t18["w"] = s.t18.code.map(W) / s.t18.groupby("code").task.transform("size"); s.t77["w"] = 1 / s.t77.groupby(["occ", "title"]).task.transform("size")
        num = lambda k: ", ".join(k) or "none"
        s.nofigure = num(sorted({c[:7] for c in codes if not e[c[:7]] > 0})); s.part = num(sorted({c[:7] for c in codes} & partly_suppressed()))
        s.occs = sorted((set(s.t77.occ) & set(s.t18.occ)) - set(EXCLUDED)); s.only = sorted(set(s.t77.occ) ^ set(s.t18.occ))
        tab = tab or sc.table()
        for d in (s.t77, s.t18): d["x"], d.attrs["miss"] = sc.score(d.task, tab)
        V = np.load(need(f"{H}/work/vectors.npy")); ix = {t: i for i, t in enumerate(json.load(open(f"{H}/work/tasks.json")))}
        s.v77, s.v18 = V[[ix[t] for t in s.t77.task]], V[[ix[t] for t in s.t18.task]]
    def distances(s, within=True):
        """distance of each task to its nearest task of the other year"""
        d77, d18 = np.full(len(s.t77), np.nan), np.full(len(s.t18), np.nan)
        if not within:
            for a in range(0, len(d77), 2000):
                c = s.v77[a:a + 2000] @ s.v18.T; d77[a:a + 2000] = c.max(1); d18 = np.fmax(d18, c.max(0))
        else:
            for j in s.occs:
                a, b = np.flatnonzero(s.t77.occ == j), np.flatnonzero(s.t18.occ == j); c = s.v77[a] @ s.v18[b].T; d77[a], d18[b] = c.max(1), c.max(0)
        return np.sqrt(np.maximum(2 - 2 * d77, 0)), np.sqrt(np.maximum(2 - 2 * d18, 0))

def caliper(D, d77, d18, occ=335):
    a, b = (D.t77.occ == occ).values, (D.t18.occ == occ).values; x, y = d77[a], d18[b]; t, u = D.t77.task[a].tolist(), D.t18.task[b].tolist()
    cuts = np.unique(np.concatenate([x, y])); mids = (cuts[:-1] + cuts[1:]) / 2; rows = []
    for k, c in enumerate(mids):
        gap = abs((x > c).sum() - 5) / 38 + abs((y > c).sum() - 1) / 19
        right = sum((x[[i for i, s in enumerate(t) if n in s][0]] <= c) == keep for n, keep in NAMED77.items()) + sum((y[[i for i, s in enumerate(u) if n in s][0]] <= c) == keep for n, keep in NAMED18.items())
        rows.append((round(gap, 9), -int(right), c, int((x > c).sum()), int((y > c).sum()), cuts[k], cuts[k + 1]))
    g = min(r[:2] for r in rows); R = [r for r in rows if r[:2] == g]
    return (R[0][5] + R[-1][6]) / 2, dict(tasks77=len(x), tasks18=len(y), removed=R[0][3], added=R[0][4], named_right=-g[1], low=R[0][5], high=R[-1][6])

wm = lambda v, w: (v * w).sum() / w.sum()
def occupations(D, d77, d18, c, O, formula="figure"):
    r = []
    for j in D.occs:
        a, b = D.t77[(D.t77.occ == j).values & D.t77.x.notna().values], D.t18[(D.t18.occ == j).values & D.t18.x.notna().values]; ra, rb = d77[a.index] > c, d18[b.index] > c
        X77, X18 = wm(a.x, a.w), wm(b.x, b.w); sub, add = ra.mean(), rb.mean()
        f = lambda t, k: wm(t.x[k], t.w[k]) if k.any() and t.w[k].sum() > 0 else np.nan
        if formula == "figure":
            dsub = sub * (X77 - f(a, ra)) if ra.any() else 0.0
            dadd = (add * (f(b, rb) - X18) if b.w[rb].sum() > 0 else 0.0) if rb.any() else 0.0
        else: dsub, dadd = f(a, ~ra) - X77, X18 - f(b, ~rb)
        r.append((j, X77, X18, dsub, dadd, sub, add, len(a), len(b)))
    R = pd.DataFrame(r, columns="occ X77 X18 dsub dadd sub add n77 n18".split()).set_index("occ").join(O); w = R.hours1980
    mu = wm(R.X77, w); sd = np.sqrt(wm((R.X77 - mu) ** 2, w)); R["z77"], R["z18"] = (R.X77 - mu) / sd, (R.X18 - mu) / sd
    R["dxpt"] = (R.dsub + R.dadd) / sd / DEC; R["dtask"] = (R["add"] - R["sub"]) / DEC; R["dlnw"] = (R.lnw2018 - R.lnw1980) / DEC; R["dlne"] = np.log(R.hours2018 / R.hours1980) / DEC
    return R, sd

def fit(R, y, xs, fe=True):
    d = R.dropna(subset=[y] + xs); X = d[xs].astype(float)
    X = pd.concat([X, pd.get_dummies(d.group, drop_first=True, dtype=float)], axis=1) if fe else X
    return sm.WLS(d[y].astype(float), sm.add_constant(X), weights=d.hours1980).fit()
COLS = [(["dxpt"], False), (["dxpt"], True), (["dtask"], False), (["dtask"], True), (["dxpt", "dtask"], True)]
PRINT = {"dlnw": [(.194,), (.161,), (.702,), (.282,), (.175, .334)], "dlne": [(-.690,), (-.570,), (3.830,), (1.580,), (-.510, 1.430)]}
def verdict(b, e): return 0.168 <= b <= 0.182 and -0.530 <= e <= -0.490

def main():
    T = []; say = lambda *a: T.append(" ".join(str(x) for x in a)); D = Data(); O = outcomes(); d77, d18 = D.distances(); c, info = caliper(D, d77, d18)
    say(f"tasks: {len(D.t77)} of 1977 in {D.t77.title.nunique()} titles, {len(D.t18)} of 2018 in {D.t18.code.nunique()} O*NET occupations; {len(D.occs)} occupations (printed 303); found in one year only: {D.only}")
    say(f"words with no score: {100 * D.t77.attrs['miss']:.2f} percent in 1977, {100 * D.t18.attrs['miss']:.2f} in 2018 (printed about 1)")
    raw = sc.table(winsor=False); mean = lambda tab: 100 - np.nanmean(np.concatenate([sc.score(D.t77.task, tab)[0], sc.score(D.t18.task, tab)[0]]))
    say(f"mean index of a task before Winsorizing: {mean(raw):.1f} (printed 61.6, in the passage before the Winsorizing); after it {100 - pd.concat([D.t77.x, D.t18.x]).mean():.1f}")
    say(f"index before Winsorizing of the physicists' task the paper scores (words devise, procedure, physical, test, material): {100 - sc.score(['devise procedure physical test material'], raw)[0][0]:.1f} (printed 55.0)")
    say(f"O*NET codes missing in the list of links, given the occupation of their nearest codes: " + ", ".join(f"{k} to {v}" for k, v in D.guessed))
    say(f"6-digit codes with no employment figure (weight 0 where the occupation has another code): {D.nofigure}; with the figure of private or of public employers suppressed, so only the other part counts: {D.part}")
    say(f"caliper {c:.4f} (interval {info['low']:.4f} to {info['high']:.4f}): file clerks {info['removed']} of {info['tasks77']} removed (printed 5 of 38), {info['added']} of {info['tasks18']} added (printed 1 of 19); {info['named_right']} of the 8 tasks named in Figure 8 as in print")
    R, sd = occupations(D, d77, d18, c, O); w = R.hours1980; f = R.loc[335]; z = D.t18[d18 > c].groupby("occ").w.sum()
    say(f"occupations whose added tasks all have weight 0, so that they count in the share of added tasks and not in expertise: {z.index[z == 0].tolist()}")
    say(f"file clerks: expertise {f.z77:.2f} and {f.z18:.2f} (printed 0.22 and 0.51); effect of removal {f.dsub / sd:+.2f} and of addition {f.dadd / sd:+.2f} (printed +0.23 and -0.28)")
    say(f"all occupations: tasks removed {100 * wm(R['sub'], w):.1f} percent, added {100 * wm(R['add'], w):.1f} percent (hours of 1980)")
    say(f"mean change in expertise, 100 x per decade, hours of 1980 {100 * wm(R.dxpt, w):.2f}, of 2018 {100 * wm(R.dxpt, R.hours2018):.2f} (printed 0.82)")
    a = (R.z77 + R.z18) / 2; say("averages of both years: " + "; ".join(f"{n} {a[k]:.2f} (printed {p})" for n, k, p in (("proofreaders", 384, "-0.41"), ("electricians", 575, "0.91"), ("bank tellers", 383, "-0.66"), ("janitors", 453, "-1.23")) if k in a.index))
    g = {"prof": .09, "tech": .52, "exma": 1.09, "adms": -.35, "rsal": -.92, "come": .69, "prod": .18, "tran": -.63, "farm": -.72, "sclp": -1.08, "shel": -1.30, "sper": -.84}
    q = {k: wm(R.z77[R.group == k], w[R.group == k]) for k in g}; say("expertise by group in 1980, ours (printed): " + ", ".join(f"{k} {q[k]:.2f} ({g[k]})" for k in g) + f"; correlation {np.corrcoef(list(q.values()), list(g.values()))[0, 1]:.2f}")
    say(f"log wage of 1980, all workers {wm(R.lnw1980, w):.3f} (printed 2.78); change per decade {(wm(R.lnw2018, R.hours2018) - wm(R.lnw1980, w)) / DEC:.3f} (printed 0.06)")
    rows = []
    for y, lab in (("dlnw", "Table 4, wages"), ("dlne", "Table 5, employment")):
        for k, (xs, fe) in enumerate(COLS):
            m = fit(R, y, xs, fe); h = m.get_robustcov_results("HC1")
            for x, p in zip(xs, PRINT[y][k]): rows.append((lab, k + 1, x, m.params[x], m.bse[x], h.bse[list(m.params.index).index(x)], p, m.rsquared_adj, int(m.nobs)))
    pd.DataFrame(rows, columns="table column regressor ours se se_robust printed adj_r2 n".split()).round(4).to_csv(f"{H}/out/tables.csv", index=False)
    for r in rows: say(f"{r[0]}, column {r[1]}, {r[2]}: {r[3]:.3f} (s.e. {r[4]:.3f}; robust {r[5]:.3f}) printed {r[6]}; adjusted R2 {r[7]:.3f}; {r[8]} occupations")
    b, e = [r[3] for r in rows if r[1] == 5 and r[2] == "dxpt"]; say(f"VERDICT: {b:.4f} against 0.175 and {e:.4f} against -0.510: {'match' if verdict(b, e) else 'no match'}")
    open(f"{H}/out/checks.txt", "w").write("\n".join(T) + "\n"); print("\n".join(T))

def others():
    O = outcomes(); base = Data(); d = base.distances(); c, info = caliper(base, *d); rows = []
    def add(name, R, cal):
        m, e = fit(R, "dlnw", ["dxpt", "dtask"]), fit(R, "dlne", ["dxpt", "dtask"])
        rows.append((name, round(float(cal), 4), round(100 * wm(R["sub"], R.hours1980), 1), round(100 * wm(R["add"], R.hours1980), 1), round(m.params["dxpt"], 4), round(m.bse["dxpt"], 4), round(e.params["dxpt"], 4), round(e.bse["dxpt"], 4), int(m.nobs))); print(rows[-1], flush=True)
    add("as frozen", occupations(base, *d, c, O)[0], c)
    for q in (.75, .8, .85, .9, .95, 1.0, 1.05, 1.1): add(f"caliper {q}", occupations(base, *d, q, O)[0], q)
    for n, v in (("low end", info["low"] + 1e-6), ("high end", info["high"] - 1e-6)): add(f"caliper at the {n} of its interval", occupations(base, *d, v, O)[0], v)
    add("equation 19 in place of the figure's formula", occupations(base, *d, c, O, "eq19")[0], c); add("wage of the package's other files", occupations(base, *d, c, outcomes("package"))[0], c)
    x = base.distances(False); cc, _ = caliper(base, *x); add("pairs over all occupations", occupations(base, *x, cc, O)[0], cc)
    for n, k in (("all DOT titles", dict(flagged=False)), ("all green tasks dropped", dict(green="all")), ("no green task dropped", dict(green=None)), ("core tasks only", dict(core=True)), ("equal split of employment", dict(ngram=False)), ("no Winsorizing", dict(tab=sc.table(winsor=False)))):
        D = Data(**k); q = D.distances(); add(n, occupations(D, *q, c, O)[0], c)
    pd.DataFrame(rows, columns="choice caliper removed added wage se_wage employment se_employment n".split()).to_csv(f"{H}/out/variants.csv", index=False)
if __name__ == "__main__": others() if "--others" in sys.argv else main()
