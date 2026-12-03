"""Load Allianz Trade country risk ratings into the database.
Usage:  python3 -I load_allianz.py <folder> <ratings_file> "<review label>" [retrieved YYYY-MM-DD]
   e.g. python3 -I load_allianz.py . allianz_q3_2026.txt "Q3 2026 (September 2026)" 2026-11-29

<ratings_file> is EITHER
  (a) text you copied out of Allianz Trade's 'Country Risk Ratings' PDF (open the PDF yourself, select all, paste into a .txt file), or
  (b) a CSV with columns  country,grade,level   (level may be 1-4 or '3 (Sensitive)').
Why you do this step by hand: the PDF is blocked to automated download (robots.txt) and Allianz Trade's legal page limits copying to personal use
without written consent. So the ratings stay on your machine; see LICENSE NOTE in the README before publishing anything that contains them.

Writes  allianz_ratings.csv  (then run build_workbook.py: it adds the ALLIANZ sheet) and registers the source in sources.csv.
Scales (Allianz Trade methodology): Country Grade AA (lowest risk), A, BB, B, C, D (highest); Country Risk Level 1 Low, 2 Medium, 3 Sensitive, 4 High.
"""
import re
import sys
import unicodedata
import pandas as pd

out, path, review = sys.argv[1], sys.argv[2], sys.argv[3]
RET = sys.argv[4] if len(sys.argv) > 4 else "2026-11-29"
GRADES = ["AA", "A", "BB", "B", "C", "D"]
LEVELS = {1: "Low", 2: "Medium", 3: "Sensitive", 4: "High"}


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    s = s.replace("&", "and")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


import os
XLSX = f"{out}/sovereign_debt_database.xlsx"
XLSX_MODE = not os.path.exists(f"{out}/countries.csv")   # no CSV tables next to the script: read and update the workbook directly
if XLSX_MODE:
    cty = pd.read_excel(XLSX, sheet_name="countries", dtype=str, keep_default_na=False)
else:
    cty = pd.read_csv(f"{out}/countries.csv", dtype=str, keep_default_na=False)
by_name = {norm(n): i for i, n in zip(cty["Country Code"], cty["TableName"])}
ALIAS = {  # Allianz Trade's spellings -> ISO3 (checked against the Q2 2025 list; extend if the unmatched report shows more)
    "united states": "USA", "usa": "USA", "united kingdom": "GBR", "uk": "GBR", "russia": "RUS", "russian federation": "RUS", "south korea": "KOR", "korea south": "KOR",
    "korea republic of": "KOR", "north korea": "PRK", "korea north": "PRK", "iran": "IRN", "syria": "SYR", "vietnam": "VNM", "laos": "LAO", "venezuela": "VEN",
    "bolivia": "BOL", "tanzania": "TZA", "moldova": "MDA", "czech republic": "CZE", "czechia": "CZE", "slovakia": "SVK", "egypt": "EGY", "gambia": "GMB", "bahamas": "BHS",
    "yemen": "YEM", "kyrgyzstan": "KGZ", "turkey": "TUR", "turkiye": "TUR", "brunei": "BRN", "cape verde": "CPV", "ivory coast": "CIV", "cote d ivoire": "CIV",
    "congo people s rep of": "COG", "congo republic of": "COG", "congo rep": "COG", "congo democratic rep of": "COD", "congo dem rep": "COD", "democratic republic of congo": "COD",
    "dr congo": "COD", "east timor": "TLS", "timor leste": "TLS", "hong kong": "HKG", "macao": "MAC", "macau": "MAC", "palestine": "PSE", "west bank and gaza": "PSE",
    "palestinian territories": "PSE", "micronesia": "FSM", "myanmar burma": "MMR", "burma": "MMR", "swaziland": "SWZ", "eswatini": "SWZ", "north macedonia": "MKD",
    "macedonia": "MKD", "st kitts and nevis": "KNA", "st lucia": "LCA", "st vincent and the grenadines": "VCT", "antigua and barbuda": "ATG", "bosnia and herzegovina": "BIH",
    "sao tome and principe": "STP", "trinidad and tobago": "TTO", "curacao": "CUW", "sint maarten": "SXM", "kosovo": "XKX", "taiwan": "TWN", "reunion": "REU", "falkland islands": "FLK",
}
PAT = re.compile(r"^\s*(AA|A|BB|B|C|D)\s+([1-4])\s*(?:\(\s*(Low|Medium|Sensitive|High)\s*\))?\s*$")
PAT_LINE = re.compile(r"^\s*(.+?)\s+(AA|A|BB|B|C|D)\s+([1-4])\s*(?:\(\s*(Low|Medium|Sensitive|High)\s*\))?\s*$")

rows = []
if path.lower().endswith(".csv"):
    d = pd.read_csv(path, dtype=str, keep_default_na=False)
    for _, r in d.iterrows():
        lv = re.match(r"\s*([1-4])", r["level"])
        rows.append((r["country"].strip(), r["grade"].strip().upper(), int(lv.group(1)) if lv else None))
else:
    prev = None
    for line in open(path, encoding="utf-8", errors="ignore"):
        line = line.replace("\u00b7", "  ").strip()
        if not line or line.lower().startswith(("country", "allianz", "medium-term", "short-term", "(country", "page", "internal", "review")) or re.search(r"\d{4} review", line.lower()):
            continue
        m = PAT_LINE.match(line)
        if m:
            rows.append((m.group(1), m.group(2), int(m.group(3)))); prev = None; continue
        m = PAT.match(line)
        if m and prev:                      # PDF text often puts the name and the rating on separate lines
            rows.append((prev, m.group(1), int(m.group(2)))); prev = None; continue
        prev = line
if not rows:
    raise SystemExit("No ratings found in " + path + ". Expected lines like 'Albania  BB  2 (Medium)'.")

recs, unmatched = [], []
for name, g, lv in rows:
    if g not in GRADES or lv not in LEVELS:
        unmatched.append((name, "bad rating " + str(g) + " " + str(lv))); continue
    k = norm(name)
    iso, how = (by_name[k], "name") if k in by_name else ((ALIAS[k], "alias") if k in ALIAS else (None, ""))
    if iso is None:
        unmatched.append((name, "no ISO3 match")); continue
    recs.append((iso, name, g, GRADES.index(g) + 1, lv, LEVELS[lv], review, "ALLIANZ_TRADE_CRR", RET, how))
df = pd.DataFrame(recs, columns=["iso3", "country_as_published", "country_grade", "grade_num", "risk_level", "risk_level_label", "review", "source_id", "retrieved", "matched_by"])
dup = df[df.duplicated("iso3", keep=False)]
df = df.drop_duplicates("iso3", keep="first")

src = (pd.read_excel(XLSX, sheet_name="sources", dtype=str, keep_default_na=False) if XLSX_MODE
       else pd.read_csv(f"{out}/sources.csv", dtype=str, keep_default_na=False))
src = src[src["source_id"] != "ALLIANZ_TRADE_CRR"]
row = dict(source_id="ALLIANZ_TRADE_CRR", publisher="Allianz Trade (Euler Hermes), Economic Research", dataset="Country Risk Ratings (quarterly list)",
           indicator_code="country_grade, country_risk_level", indicator_name="Country Risk Ratings: Country Grade (AA-D) and Country Risk Level (1-4), " + review,
           source_org_field="Allianz Trade Economic Research; methodology: countryriskmethodology2025.pdf",
           url="https://www.allianz-trade.com/en_global/economic-research/country-reports.html",
           license="PERSONAL USE ONLY: Allianz Trade's legal page limits copying and distribution of site content to personal use without prior written consent. Do not publish without permission.",
           vintage=review, retrieved=RET)
src = pd.concat([src, pd.DataFrame([row])], ignore_index=True)
if XLSX_MODE:
    with pd.ExcelWriter(XLSX, engine="openpyxl", mode="a", if_sheet_exists="replace") as w:
        df.to_excel(w, sheet_name="ALLIANZ", index=False); src.to_excel(w, sheet_name="sources", index=False)
    print("Updated the ALLIANZ and sources sheets inside", XLSX, "(no need to run build_workbook.py)")
else:
    df.to_csv(f"{out}/allianz_ratings.csv", index=False); src.to_csv(f"{out}/sources.csv", index=False)

print(f"{len(df)} countries loaded for {review}; {len(unmatched)} lines not matched")
for n, why in unmatched: print("  UNMATCHED:", n, "|", why)
if len(dup): print("  DUPLICATE ISO3 (kept first):", dup[["iso3", "country_as_published"]].values.tolist())
real = set(cty[cty["Region"] != ""]["Country Code"])
print("Countries in the workbook with no Allianz rating:", len(real - set(df.iso3)))
print(df.groupby("country_grade").size().reindex(GRADES).to_string())
