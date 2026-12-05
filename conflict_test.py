"""
conflict_test.py - does the Country-Risk Scorecard flag countries before a new armed conflict starts?
A one-off analysis (not part of the site). Run:  python3 conflict_test.py   (about 15 seconds)

Reads:  sovereign_debt_database.xlsx (via scorecard_map.prepare, so the scores are exactly the page's, equal weights, min 5 indicators)
        downloads_ucdp/extracted/UcdpPrioConflict_v26_1.csv  - downloaded from UCDP on the first run (46 KB zip), not stored in this repo:
        UCDP/PRIO Armed Conflict Dataset v26.1, Uppsala Conflict Data Program, https://ucdp.uu.se/downloads/ (CC BY 4.0).
        Cite: Gleditsch, Nils Petter, Peter Wallensteen, Mikael Eriksson, Margareta Sollenberg and Havard Strand (2002)
        "Armed Conflict 1946-2001: A New Dataset", Journal of Peace Research 39(5); and Davies, Shawn, Therese Pettersson and
        Magnus Oberg (2026) "Organized violence 1989-2025, and violent political protests", Journal of Peace Research,
        https://doi.org/10.1093/jopres/xjag046 (citations as listed on the UCDP download page, read 2026-12-05).
Writes: conflict_results.json next to this file.
Result (2026-12-05): composite AUROC 0.50 (95% 0.42-0.57); income per person alone 0.75. See conflict_results.json.

Question: for country-years 2000-2023 with no armed conflict under way, did a high score predict that a NEW conflict episode
would start within the next two years?
  Outcome: the country's government is a primary warring party (side A or B) in the new episode. (Counting episodes located
  in the country instead gives identical results: in UCDP a primary government side is always a location country.)
A conflict = at least 25 battle-related deaths in a year between a government and another organised party (UCDP definition).
An episode starts in the year of start_date2. AUROC: 0.5 = coin flip, 1 = perfect; 95% interval from resampling whole countries.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import scorecard_map as sm  # noqa: E402

UCDP = ROOT / "downloads_ucdp" / "extracted" / "UcdpPrioConflict_v26_1.csv"
UCDP_URL = "https://ucdp.uu.se/downloads/ucdpprio/ucdp-prio-acd-261-csv.zip"
Y0, Y1 = 2000, 2023          # score years; outcomes need t+1 and t+2, and UCDP v26.1 ends in 2025
REPS = 500

# Gleditsch-Ward codes whose UCDP government names differ from the workbook's country names (UCDP name -> workbook ISO3)
GW_FIX = {"2": "USA", "101": "VEN", "345": "SRB", "346": "BIH", "365": "RUS", "420": "GMB", "437": "CIV", "484": "COG",
          "490": "COD", "520": "SOM", "552": "ZWE", "630": "IRN", "640": "TUR", "651": "EGY", "652": "SYR", "678": "YEM",
          "703": "KGZ", "731": "PRK", "732": "KOR", "775": "MMR", "811": "KHM", "812": "LAO", "816": "VNM"}


def fetch_ucdp():
    """Download and unpack the UCDP/PRIO file once (CC BY 4.0), into downloads_ucdp/ (ignored by git)."""
    if UCDP.exists():
        return
    import io
    import urllib.error
    import urllib.request
    import zipfile
    print("Downloading", UCDP_URL)
    try:
        with urllib.request.urlopen(UCDP_URL, timeout=60) as r:
            raw = r.read()
    except urllib.error.URLError as e:
        # python.org builds on a Mac often lack certificates (fix: run "Install Certificates.command" once); curl uses the system's
        import subprocess
        print("Python could not download it (" + str(e.reason)[:60] + "); trying curl")
        raw = subprocess.run(["curl", "-sSfL", "--max-time", "60", UCDP_URL], check=True, capture_output=True).stdout
    z = zipfile.ZipFile(io.BytesIO(raw))
    UCDP.parent.mkdir(parents=True, exist_ok=True)
    UCDP.write_bytes(z.read(UCDP.name))


def gw_to_iso(d, countries):
    names = {str(n).lower(): i for n, i in zip(countries["TableName"], countries["Country Code"])}
    m = dict(GW_FIX)
    for side, col in [("side_a", "gwno_a"), ("side_b", "gwno_b")]:
        for s, g in zip(d[side], d[col]):
            ss, gg = [x.strip() for x in s.split(",")], [x.strip() for x in g.split(",")]
            if len(ss) != len(gg):
                continue
            for a, b in zip(ss, gg):
                if a.startswith("Government of ") and b and b not in m and a[14:].lower() in names:
                    m[b] = names[a[14:].lower()]
    return m


def codes(cell):
    return [x.strip() for x in str(cell).split(",") if x.strip()]


def auc(s, y):
    from scipy.stats import rankdata
    n1, n0 = int((y == 1).sum()), int((y == 0).sum())
    if n1 == 0 or n0 == 0:
        return np.nan
    return float((rankdata(s)[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def ci(df, col, rng):
    sub = df[df[col].notna()]
    s, y, cs = sub[col].values.astype(float), sub["y"].values.astype(float), sub["iso3"].values
    point = auc(s, y)
    loc = {c: np.where(cs == c)[0] for c in np.unique(cs)}
    keys = list(loc)
    bs = []
    for _ in range(REPS):
        ix = np.concatenate([loc[keys[k]] for k in rng.choice(len(keys), len(keys), replace=True)])
        a = auc(s[ix], y[ix])
        if not np.isnan(a):
            bs.append(a)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return {"auc": point, "lo": float(lo), "hi": float(hi), "onsets": int((y == 1).sum()), "rows": int(len(y)),
            "countries": int(len(keys))}


def main():
    P = sm.prepare(ROOT)
    isos, yrs, comps, data = P["isos"], P["yrs"], P["comps"], P["data"]
    # percentiles exactly as the page: rank among countries with data that year (needs >= 30), ties averaged
    rows = []
    for yi, yr in enumerate(yrs):
        if not (Y0 <= yr <= Y1):
            continue
        pct = {}
        for c in comps:
            vals = {iso: arr[yi] for iso, arr in data[c["key"]].items() if arr[yi] is not None}
            if len(vals) < 30:
                pct[c["key"]] = {}
                continue
            s = pd.Series({k: c["dir"] * v for k, v in vals.items()})
            pct[c["key"]] = ((s.rank(method="average") - 0.5) / len(s) * 100).to_dict()
        for iso in isos:
            ps = {c["key"]: pct[c["key"]].get(iso) for c in comps}
            have = [v for v in ps.values() if v is not None]
            rows.append({"iso3": iso, "year": yr, "score": float(np.mean(have)) if len(have) >= 5 else np.nan, **ps})
    S = pd.DataFrame(rows)

    fetch_ucdp()
    d = pd.read_csv(UCDP, dtype=str).fillna("")
    d["year"] = d["year"].astype(int)
    d["ep_start"] = pd.to_datetime(d["start_date2"]).dt.year
    cty = pd.read_excel(ROOT / sm.WORKBOOK, sheet_name="countries")
    gmap = gw_to_iso(d, cty)

    def party_isos(r):
        return {gmap[g] for g in codes(r["gwno_a"]) + codes(r["gwno_b"]) if g in gmap}

    def loc_isos(r):
        return {gmap[g] for g in codes(r["gwno_loc"]) if g in gmap}

    active, onA, unmapped = set(), set(), set()
    for _, r in d.iterrows():
        pa = party_isos(r)
        for g in codes(r["gwno_a"]) + codes(r["gwno_b"]) + codes(r["gwno_loc"]):
            if g not in gmap and r["year"] >= Y0:
                unmapped.add((g, r["location"]))
        for iso in pa | loc_isos(r):
            active.add((iso, r["year"]))
        if r["year"] == r["ep_start"]:
            for iso in pa:
                onA.add((iso, r["year"]))

    out = {"unmapped_codes": sorted(unmapped), "score_years": [Y0, Y1], "ucdp_version": "26.1",
           "note": "Outcome B (conflict located in the country) gave identical results: in UCDP the primary government side is always a location country, so only outcome A is kept."}
    # income per person for comparison: IMF WEO GDP per capita, current US$ (actuals only), poorer = higher percentile
    w = pd.read_excel(ROOT / sm.WORKBOOK, sheet_name="IMF_WEO")
    w = w[(w["indicator"] == "gdp_per_capita_usd") & (w["is_projection"].astype(str) != "True")][["iso3", "year", "value"]]
    w = w.dropna().drop_duplicates(["iso3", "year"]).rename(columns={"value": "gdppc"})
    S = S.merge(w, on=["iso3", "year"], how="left")
    S["poorer"] = S.groupby("year")["gdppc"].transform(lambda x: ((-x).rank(method="average") - 0.5) / x.notna().sum() * 100)
    rng = np.random.default_rng(0)
    on = onA
    df = S[S["score"].notna()].copy()
    df = df[[(i, y) not in active for i, y in zip(df.iso3, df.year)]]
    df["y"] = [1.0 if ((i, y + 1) in on or (i, y + 2) in on) else 0.0 for i, y in zip(df.iso3, df.year)]
    res = {"composite": ci(df, "score", rng), "income_poorer": ci(df, "poorer", rng), "indicators": {}}
    for c in comps:
        res["indicators"][c["label"]] = ci(df, c["key"], rng)
    # does anything survive once income is held roughly fixed? AUROC inside each income fifth, averaged by onsets
    df["inc5"] = pd.qcut(df["poorer"], 5, labels=False)
    within = {}
    for col in ["score", "priv", "infl", "res"]:
        parts = [(auc(g[col].values, g["y"].values), int(g["y"].sum())) for _, g in df[df[col].notna()].groupby("inc5")]
        parts = [(a, n) for a, n in parts if not np.isnan(a)]
        within[col] = float(sum(a * n for a, n in parts) / sum(n for a, n in parts))
    res["within_income_fifths"] = within
    df["fifth"] = pd.qcut(df["score"], 5, labels=[1, 2, 3, 4, 5])
    g = df.groupby("fifth", observed=True)["y"].agg(["mean", "sum", "count"])
    res["by_fifth"] = [{"fifth": int(k), "rate_pct": float(v["mean"] * 100), "onsets": int(v["sum"]), "rows": int(v["count"])}
                       for k, v in g.iterrows()]
    res["base_rate_pct"] = float(df["y"].mean() * 100)
    res["examples_top"] = df[df.y == 1].sort_values("score", ascending=False)[["iso3", "year", "score"]].round(1).values.tolist()[:10]
    res["examples_low"] = df[df.y == 1].sort_values("score")[["iso3", "year", "score"]].round(1).values.tolist()[:10]
    onrows = d[d["year"] == d["ep_start"]]
    onrows = onrows[onrows["year"].between(Y0 + 1, Y1 + 2)]
    res["onset_episodes_by_type"] = onrows["type_of_conflict"].map({"1": "extrasystemic", "2": "interstate", "3": "intrastate", "4": "internationalised intrastate"}).value_counts().to_dict()
    out["A_government_party"] = res
    (HERE / "conflict_results.json").write_text(json.dumps(out, indent=1, default=str))
    r = res
    print("composite", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r["composite"].items()})
    print("income (poorer)", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r["income_poorer"].items()})
    for k, v in r["indicators"].items():
        print("   ", f"{k[:45]:45s}", round(v["auc"], 3), f"({v['lo']:.2f}-{v['hi']:.2f})", v["onsets"])
    print("by fifth:", [(b["fifth"], round(b["rate_pct"], 1), b["onsets"], b["rows"]) for b in r["by_fifth"]], "base", round(r["base_rate_pct"], 2))
    print("within income fifths:", {k: round(v, 3) for k, v in within.items()})
    print("types:", r["onset_episodes_by_type"])
    print("top:", r["examples_top"]); print("low:", r["examples_low"])
    print("unmapped (2000+):", out["unmapped_codes"])


if __name__ == "__main__":
    main()
