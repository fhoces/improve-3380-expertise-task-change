"""Inputs: tasks of 1977 and 2018, crosswalks, wages and hours. No result is computed here."""
import os, re, zipfile
import numpy as np, pandas as pd
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); I = os.environ.get("EXPERTISE_INPUTS", f"{H}/inputs")
# codes of occ1990dd that the package merged into another code: read from the hours of 1980 by occupation, which these merges reproduce exactly
MERGED = {225: 235, 308: 347, 349: 347, 467: 459, 475: 479, 583: 599, 594: 599, 644: 684, 645: 684, 734: 736, 738: 749, 739: 749, 825: 834, 853: 859, 885: 887,
          707: 779, 708: 779, 709: 779, 713: 779, 723: 779, 724: 779, 743: 779, 745: 779, 764: 779}
EXCLUDED = {76: "Physical scientists, n.e.c.", 106: "Physicians' assistants", 387: "Teacher's aides"}   # named in the paper
def need(p):
    if not os.path.exists(p): raise SystemExit(f"missing: {os.path.relpath(p, I)}. README.md says where to get it.")
    return p
stata = lambda f: pd.read_stata(need(f), convert_categoricals=False)

def cut(text):
    """a DOT definition into tasks"""
    t = re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", " ", text)).strip()
    return [s for s in (x.strip() for x in re.split(r"(?<=[.:])\s+", t)) if len(re.findall(r"[A-Za-z]+", s)) > 1 and not s.startswith("May be designated")]

def dot(only_flagged=True):
    x = stata(f"{I}/newfrontiers/dot77_dot91_occ1990dd_18_xwalk.dta"); x = x[x.occ1990dd_18.notna() & (x.description77 != "")]
    if only_flagged: x = x[x.special_dot_set == 1]
    x = x.drop_duplicates(["dot77", "title77", "occ1990dd_18"])
    r = [(int(o), f"{d}|{t}", s) for o, d, t, txt in zip(x.occ1990dd_18, x.dot77, x.title77, x.description77) for s in cut(txt)]
    d = pd.DataFrame(r, columns=["occ", "title", "task"]); return d

def onet(green="new", core_only=False):
    """green: "new" drops the tasks O*NET calls new green tasks, "all" also the existing tasks it calls green, None drops nothing"""
    z = zipfile.ZipFile(need(f"{I}/onet/db_23_0.zip")); rd = lambda n: pd.read_csv(z.open(f"db_23_0_text/{n}.txt"), sep="\t")
    t = rd("Task Statements"); g = rd("Green Task Statements"); G = rd("Green Occupations")
    if green == "new": g = g[g["Green Task Type"] == "New Green Task"]
    if green: t = t[~t["Task ID"].isin(g["Task ID"]) & ~t["O*NET-SOC Code"].isin(G[G["Green Occupational Category"] == "Green New & Emerging"]["O*NET-SOC Code"])]
    if core_only: t = t[t["Task Type"] == "Core"]
    r = rd("Sample of Reported Titles")
    return t.rename(columns={"O*NET-SOC Code": "code", "Task": "task"})[["code", "task"]].reset_index(drop=True), r.rename(columns={"O*NET-SOC Code": "code", "Reported Job Title": "title"})[["code", "title"]]

def onet_to_occ(codes):
    """O*NET code -> census code (Webb) -> occ1990dd (Dorn) -> the package's merges. A code missing in Webb's list takes that of its nearest relatives."""
    w = stata(f"{I}/crosswalk/onet_to_occ1990dd.dta"); d = stata(f"{I}/crosswalk/occ2010_occ1990dd.dta")
    m = pd.to_numeric(w.occ).map(dict(zip(d[[c for c in d.columns if "1990" not in c][0]].astype(int), d.occ1990dd.astype(int)))); m.index = w.onetsoccode
    out, guessed = {}, []
    for c in codes:
        if c in m.index: v = m[c]
        else:
            for n in (7, 6, 5, 4):
                s = m[[k for k in m.index if k[:n] == c[:n]]]
                if len(s): break
            v = s.mode().iloc[0]; guessed.append((c, int(v)))
        out[c] = MERGED.get(int(v), int(v))
    return out, guessed

def oews(codes):
    """employment of May 2018 for each 6-digit code; a code the table joins with others gets an equal part of the joint line"""
    o = pd.read_excel(need(f"{I}/oews/national_owner_M2018_dl.xlsx")); o = o[o.OWNERSHIP.isin(["Private", "Federal, State, and Local government"])]
    o = o[o.OCC_GROUP == "detailed"]; e = pd.to_numeric(o.TOT_EMP, errors="coerce").groupby(o.OCC_CODE.astype(str)).sum(); s6 = sorted({c[:7] for c in codes}); out, joint = {}, []
    for c in s6:
        if c == "19-1020": continue   # Biologists, coded at a broader level: see below
        if c in e.index: out[c] = e[c]; continue
        for n in (6, 5, 4):
            k = [x for x in e.index if x[:n] == c[:n] and x not in s6]
            if k: break
        sib = [x for x in s6 if x not in e.index and x[:n] == c[:n]]; out[c] = e[k].sum() / len(sib) if k else np.nan; joint.append((c, k, len(sib)))
    if "19-1020" in s6: out["19-1020"] = out["19-1029"] = e["19-1029"] / 2; joint.append(("19-1020", ["19-1029"], 2))
    return out, joint

def partly_suppressed():
    """6-digit codes with a number for one kind of employer and a suppressed one ("**") for the other"""
    o = pd.read_excel(need(f"{I}/oews/national_owner_M2018_dl.xlsx")); o = o[o.OWNERSHIP.isin(["Private", "Federal, State, and Local government"]) & (o.OCC_GROUP == "detailed")]
    n = pd.to_numeric(o.TOT_EMP, errors="coerce").notna().groupby(o.OCC_CODE.astype(str)); return set(n.any()[n.any() & ~n.all()].index)

def census_map(year):
    """census occupation code of the year -> the package's consistent occupation. 1980: Dorn's list and the merges. 2018: our table occ2018_map.csv, found by
    matching hours by occupation; with it the hours of all 306 occupations equal those of the package exactly."""
    if year == 1980:
        d = stata(f"{I}/crosswalk/occ1980_occ1990dd.dta"); return {int(a): MERGED.get(int(b), int(b)) for a, b in zip(d.occ, d.occ1990dd)}
    d = pd.read_csv(f"{H}/code/occ2018_map.csv"); return dict(zip(d.census_code_2018, d.occ1990dd_18))

def outcomes(wage="workers"):
    """by occupation: hours and mean log hourly wage in 1980 and 2018, and the group.
    wage: "workers" the mean over workers, from the files by census code (earnings weights); "package" ln_hrw_for_wgbl of the files by consistent code (hours weights)"""
    r = {}
    for y in (1980, 2018):
        d = stata(f"{I}/newfrontiers/indocc_wagebill_{y}.dta"); d["occ"] = d.occ1990dd_18.astype(int); r[f"hours{y}"] = d.groupby("occ").lswt_hr.sum()
        if wage == "package": v = d[d.ln_hrw_for_wgbl.notna() & (d.lswt_hr > 0)]; x, w = v.ln_hrw_for_wgbl, v.lswt_hr
        else:
            e = stata(f"{I}/newfrontiers/{y}_emp_hrsw_by_ind_occ.dta"); e["occ"] = e.occ_code.map(census_map(y)); v = e[e.av_ln_hrwage.notna()]; x, w = v.av_ln_hrwage, v.wgwt
            assert (e.groupby("occ").lswt.sum() - r[f"hours{y}"]).abs().max() < 1
        r[f"lnw{y}"] = (x * w).groupby(v.occ).sum() / w.groupby(v.occ).sum()
    b = stata(f"{I}/newfrontiers/occ1990dd_18_broadocc_xwalk.dta"); r["group"] = b.set_index(b.occ1990dd_18.astype(int)).broad_occ
    return pd.DataFrame(r)
