"""Made-up cases with answers known by hand. Needs no input file (nltk data and the word list packages are needed)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "code"))
import numpy as np, pandas as pd
from common import cut
import score as sc, run
T = []; ok = lambda n, a, b: T.append((n, list(a) == list(b) if isinstance(b, list) and isinstance(b[0], str) else bool(np.allclose(np.asarray(a, float), np.asarray(b, float), atol=1e-9))))
ok("cut", cut("   Mends nets for boats: Sews holes. Ties knots [KNOT TIER ]. May be designated according to boat as TUG MENDER ."), ["Mends nets for boats:", "Sews holes.", "Ties knots ."])
ok("words", sc.terms("Sews the holes in customers' nets, etc."), ["sews", "hole", "customer", "net", "etc"] if "sews" in sc.terms("sews") else ["sew", "hole", "customer", "net", "etc"])
ok("only the listed stop words are dropped", sc.terms("the x-ray of a tooth"), ["x", "ray", "tooth"])   # one-letter words stay unless on the list of stop words
ok("mean of words", sc.score(["net hole", "zzqx net"], {"net": 40.0, "hole": 60.0})[0], [50.0, 60.0])
ok("words with no score", sc.score(["net hole", "zzqx net"], {"net": 40.0, "hole": 60.0})[1], .25)
t = sc.table(20000); raw = sc.table(20000, False); easy = sc.easy_words(); lo = np.quantile([v for w, v in raw.items() if w in easy], .1); hi = np.quantile([v for w, v in raw.items() if w not in easy], .9)
ok("Winsorizing", [min(v for w, v in t.items() if w in easy), max(v for w, v in t.items() if w not in easy)] == [lo, hi], True)
# two occupations, one title each. Occupation 1: tasks 10, 20, 60 in 1977, the last one gone; 20, 40 in 2018, the last one new. Occupation 2: 50 in both years.
class D: pass
D.t77 = pd.DataFrame(dict(occ=[1, 1, 1, 2], title=list("aaab"), x=[10., 20., 60., 50.], w=[1 / 3] * 3 + [1.])); D.t18 = pd.DataFrame(dict(occ=[1, 1, 2], code=list("aab"), x=[20., 40., 50.], w=[.5, .5, 1.])); D.occs = [1, 2]
O = pd.DataFrame(dict(hours1980=[1., 1.], hours2018=[1., np.e ** 3.8], lnw1980=[1., 1.], lnw2018=[1., 4.8], group=["g", "h"]), index=[1, 2])
R, sd = run.occupations(D, np.array([0, 0, 1., 0]), np.array([0, 1., 0]), .5, O)
ok("mean and spread of 1977", [R.z77[1], R.z77[2], sd], [-1., 1., 10.])     # 30 and 50: mean 40, spread 10
ok("removal and addition", [R.dsub[1], R.dadd[1]], [(30 - 60) / 3, (40 - 30) / 2])   # -10 and +5
R19 = run.occupations(D, np.array([0, 0, 1., 0]), np.array([0, 1., 0]), .5, O, "eq19")[0]
ok("equation 19", [R19.dsub[1], R19.dadd[1]], [15 - 30, 30 - 20])
ok("per decade", [R.dxpt[1], R.dtask[1], R.dlnw[2], R.dlne[2]], [-5 / 10 / 3.8, (1 / 2 - 1 / 3) / 3.8, 1., 1.])
# the effects printed in Figure 8 follow from its shares and means
ok("Figure 8", [round(5 / 38 * (.22 + 1.55), 2), round(1 / 19 * (-4.79 - .51), 2)], [.23, -.28])
rng = np.random.default_rng(1); n = 60; F = pd.DataFrame(dict(dxpt=rng.normal(size=n), dtask=rng.normal(size=n), hours1980=rng.uniform(1, 5, n), group=rng.choice(list("abc"), n))); F["dlnw"] = .2 * F.dxpt + .3 * F.dtask + F.group.map(dict(a=1., b=2., c=3.))
ok("regression", run.fit(F, "dlnw", ["dxpt", "dtask"]).params[["dxpt", "dtask"]].values, [.2, .3])
bad = [k for k, v in T if not v]; print(f"{len(T)} made-up cases; failed: {bad or 'none'}"); sys.exit(bool(bad))
