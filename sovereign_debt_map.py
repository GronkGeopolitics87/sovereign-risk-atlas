"""
sovereign_debt_map.py - builds the interactive sovereign-debt world map from ONE file:
the master workbook  sovereign_debt_database.xlsx  (sheets: README, sources, conflicts, countries, and one sheet per data source).

Writes site/debt_map.html and site/index.html (tabs for all our maps) next to the workbook, then opens the site.
Setup (once, in Terminal):   pip3 install pandas plotly openpyxl
Run:                         open in IDLE and press F5 (loading the workbook takes about a minute)
The script looks for the workbook in: the folder you pass, its own folder, the current folder,
your Desktop (also OneDrive Desktop), Documents, Downloads and folders directly inside the Desktop.
"""
import json
import re
import sys
from pathlib import Path

import pandas as pd

from i18n import core_js, SELECTOR_CSS, build_site     # language toggle (i18n.py, i18n_names.py, i18n_debt.py must sit next to this script)
from i18n_debt import ALL as TR_DEBT

WORKBOOK = "sovereign_debt_database.xlsx"


def find_folder():
    """Find the folder holding the workbook: argument, script folder, current folder, Desktop (incl. OneDrive)."""
    home = Path.home()
    here = Path(__file__).resolve().parent if "__file__" in globals() else Path(".")
    candidates = ([Path(sys.argv[1])] if len(sys.argv) > 1 else []) + [
        here, Path.cwd(), home / "Desktop", home / "OneDrive" / "Desktop", home / "OneDrive" / "Escritorio",
        home / "Documents", home / "Downloads"]
    # also look one level down inside Desktop folders (e.g. Desktop/sovereign_debt)
    for base in (home / "Desktop", home / "OneDrive" / "Desktop"):
        if base.is_dir():
            candidates += [p for p in base.iterdir() if p.is_dir()]
    for c in candidates:
        if (c / WORKBOOK).exists():
            return c
    tried = "\n  ".join(str(c) for c in candidates[:8])
    raise SystemExit("Could not find " + WORKBOOK + ". Looked in:\n  " + tried +
                     "\nPut the workbook on your Desktop or set FOLDER_OVERRIDE near the top of this script.")


FOLDER_OVERRIDE = None   # e.g. FOLDER_OVERRIDE = r"C:\Users\BenjaminBurstein\Desktop"
FOLDER = Path(FOLDER_OVERRIDE) if FOLDER_OVERRIDE else find_folder()
print("Reading data from:", FOLDER)
print('Loading workbook (about a minute) ...')
_SKIP = {'README', 'sources', 'conflicts', 'countries', 'BOOK_raw', 'BOOK_map', 'WARS', 'WAR_ROLES', 'WAR_FISCAL', 'WAR_FINANCING','ALLIANZ'}   # BOOK_* feed the WWII map and WAR_* the wars tab, not this one
_sheets = pd.read_excel(FOLDER / WORKBOOK, sheet_name=None)

# The columns this script reads from each sheet. A workbook that lacks any of them is out of step with the script
# (the script and the workbook are a matched pair), so stop at once with a list instead of a KeyError halfway through.
# "conflicts" is optional (the map just shows no conflict ranges without it), but if it is there it must have these columns.
# Every sheet NOT in _SKIP is treated as a data sheet and must have the DATA_SHEET_COLUMNS.
DATA_SHEET_COLUMNS = ["iso3", "indicator", "year", "value", "source_id", "source_url", "series_definition", "is_projection", "notes"]
REQUIRED_COLUMNS = {
    "sources": ["source_id", "publisher", "dataset", "indicator_name", "url", "license", "vintage", "retrieved"],
    "countries": ["Country Code", "TableName", "IncomeGroup"],
}
OPTIONAL_COLUMNS = {
    "conflicts": ["iso3", "concept", "series_a", "series_b", "year_start", "year_end", "n_years", "max_gap", "gap_unit",
                  "independence", "comparability"],
}


def check_workbook(sheets):
    """Compare the workbook's sheet headers with the lists above and stop with one clear message listing every gap."""
    problems = []
    for sheet, cols in list(REQUIRED_COLUMNS.items()) + list(OPTIONAL_COLUMNS.items()):
        if sheet not in sheets:
            if sheet in REQUIRED_COLUMNS:
                problems.append("  sheet '%s' is missing" % sheet)
            continue
        missing = [c for c in cols if c not in sheets[sheet].columns]
        if missing:
            problems.append("  sheet '%s' lacks: %s" % (sheet, ", ".join(missing)))
    data_sheets = [n for n in sheets if n not in _SKIP]
    if not data_sheets:
        problems.append("  no data sheets found (every sheet is in the skip list)")
    for n in data_sheets:
        missing = [c for c in DATA_SHEET_COLUMNS if c not in sheets[n].columns]
        if missing:
            problems.append("  data sheet '%s' lacks: %s" % (n, ", ".join(missing)))
    if problems:
        raise SystemExit("The workbook does not match this script:\n" + "\n".join(problems) +
                         "\nWorkbook used: %s\nUse the workbook that goes with this script (keep them in the same folder)."
                         % (FOLDER / WORKBOOK))


check_workbook(_sheets)
_OBS = pd.concat([df for n, df in _sheets.items() if n not in _SKIP], ignore_index=True)
_SRC, _CTY = _sheets['sources'], _sheets['countries']
_CONF = _sheets.get('conflicts', pd.DataFrame(columns=['iso3']))
print('Loaded', len(_OBS), 'observations from', len(_sheets) - len(_SKIP), 'data sheets')

# =====================  STEP 2: build the map  =====================
STALE_BEFORE = 2021          # latest value older than this is greyed out and labelled stale
MAP_INDICATOR = "gov_gross_debt_pct_gdp"   # what the colours show

# ---- what the click panel shows: group -> list of (label, indicator name, kind)
# kind: pct = percent, usd = US$ (shown in billions)
GROUPS = [
    ("0. Macro Context", [
        ("CPI Inflation, Annual Average (IMF WEO)", "inflation_cpi_avg_pct", "pct")]),
    ("0a. Economy Fundamentals", [
        ("GDP, Nominal, US$ (IMF WEO)", "gdp_usd", "usd"),
        ("GDP per Capita, US$ (IMF WEO)", "gdp_per_capita_usd", "dollar"),
        ("Real GDP Growth (IMF WEO)", "gdp_real_growth_pct", "pct"),
        ("Population, Millions (IMF WEO)", "population_mn", "mn"),
        ("Current Account Balance, % GDP (IMF WEO)", "current_account_pct_gdp", "pct"),
        ("Government Revenue, % GDP (IMF WEO)", "gov_revenue_pct_gdp", "pct"),
        ("Government Expenditure, % GDP (IMF WEO)", "gov_expenditure_pct_gdp", "pct"),
        ("Government Primary Balance, % GDP (IMF WEO)", "gov_primary_balance_pct_gdp", "pct")]),
    ("0b. Policy Interest Rate (BIS)", [
        ("Central Bank Policy Rate, End of Period", "policy_rate_pct", "pct")]),
    ("1. Debt-to-GDP (government gross debt)", [
        ("IMF WEO: General/Central Govt Gross Debt", "gov_gross_debt_pct_gdp", "pct"),
        ("IMF GDD: General Government Debt", "gdd_general_gov_debt_pct_gdp", "pct"),
        ("IMF GDD: Central Government Debt", "gdd_central_gov_debt_pct_gdp", "pct"),
        ("World Bank: Central Government Debt", "wb_central_gov_debt_pct_gdp", "pct"),
        ("IMF WEO: Net Debt", "gov_net_debt_pct_gdp", "pct")]),
    ("1b. Private-Sector Debt (IMF GDD)", [
        ("Private Debt, Loans and Securities, % GDP", "gdd_private_debt_loans_sec_pct_gdp", "pct"),
        ("Household Debt, Loans and Securities, % GDP", "gdd_household_debt_loans_sec_pct_gdp", "pct"),
        ("Non-Financial Corporate Debt, Loans and Securities, % GDP", "gdd_nonfin_corp_debt_loans_sec_pct_gdp", "pct")]),
    ("2. External Debt", [
        ("External Debt Stock, World Bank IDS", "external_debt_stock_usd", "usd"),
        ("External Debt Stock, QEDS (all sectors)", "qeds_ext_debt_total_usd", "usd"),
        ("External Debt, % of GNI (IDS)", "external_debt_pct_gni", "pct"),
        ("Government External Debt, QEDS", "qeds_ext_debt_gen_gov_usd", "usd"),
        ("External Debt, % of GDP (IDS / WEO GDP, derived)", "ext_debt_pct_gdp_ids", "pct"),
        ("External Debt, % of GDP (QEDS / WEO GDP, derived)", "ext_debt_pct_gdp_qeds", "pct")]),
    ("3. Interest-to-Revenue", [
        ("Net Interest / Revenue, Derived from IMF WEO", "net_interest_to_revenue_derived", "pct"),
        ("Gross Interest / Revenue, Central Govt (World Bank)", "gov_interest_pct_revenue_central_gross", "pct")]),
    ("4. Debt Service", [
        ("External Debt Service (US$), IDS", "external_debt_service_usd", "usd"),
        ("PPG Debt Service, % of Exports (IDS)", "ppg_debt_service_pct_exports", "pct"),
        ("External Debt Service Due within 12 Months, All Sectors (QEDS schedule, derived)", "qeds_ds12_total_usd", "usd"),
        ("External Debt Service Due within 12 Months, General Government (QEDS schedule, derived)", "qeds_ds12_gen_gov_usd", "usd"),
        ("External Principal Due within 12 Months, All Sectors (QEDS schedule, derived)", "qeds_ds12_principal_total_usd", "usd"),
        ("External Debt Service Due within 12 Months, % of GDP (QEDS / WEO GDP, derived)", "ext_ds12_pct_gdp", "pct")]),
    ("5. Foreign vs Domestic Currency (external debt)", [
        ("Foreign-Currency Share of External Debt (QEDS, derived)", "qeds_foreign_ccy_share_ext_debt", "pct"),
        ("USD Share of Govt Foreign-Currency External Debt (QEDS, derived)", "qeds_gg_usd_share_of_fc_ext_debt", "pct")]),
    ("6. FX Reserves vs External Debt", [
        ("Reserves as % of External Debt (World Bank)", "reserves_to_external_debt", "pct"),
        ("External Debt to Reserves, Times (derived: 100 / above)", "external_debt_to_reserves_x", "x"),
        ("External Debt (QEDS) to Reserves, Times (derived; adds high-income reporters)", "ext_debt_to_reserves_x_qeds", "x"),
        ("Total Reserves Incl. Gold, US$ (World Bank)", "reserves_total_usd", "usd"),
        ("Total Reserves, % of GDP (World Bank / IMF WEO GDP, derived)", "reserves_pct_gdp", "pct"),
        ("Reserves / External Debt Service Due within 12 Months, Times (derived)", "reserves_to_ds12_x", "x")]),
    ("7. Maturity", [
        ("Short-Term Share of External Debt (QEDS, derived)", "qeds_short_term_share_ext_debt", "pct"),
        ("Due within 1 Year (remaining maturity) Share (QEDS, derived)", "qeds_remaining_short_term_share_ext_debt", "pct")]),
    ("11. Long History, 18 Advanced Economies (JST Macrohistory, 1870-2020)", [
        ("Public Debt, % GDP (JST)", "jst_debt_gdp_pct", "pct"),
        ("Long-Term Government Bond Yield (JST)", "jst_long_rate_pct", "pct"),
        ("Short-Term Interest Rate (JST)", "jst_short_rate_pct", "pct"),
        ("CPI Inflation (JST)", "jst_inflation_pct", "pct"),
        ("Unemployment Rate (JST)", "jst_unemployment_pct", "pct"),
        ("Government Revenue, % GDP (JST)", "jst_revenue_pct_gdp", "pct"),
        ("Government Expenditure, % GDP (JST)", "jst_expenditure_pct_gdp", "pct"),
        ("Current Account, % GDP (JST)", "jst_current_account_pct_gdp", "pct"),
        ("Real GDP per Capita, 2011 Intl US$ (JST/Maddison)", "jst_real_gdp_per_capita_usd", "dollar"),
        ("Population, Millions (JST)", "jst_population_mn", "mn"),
        ("Systemic Banking Crisis Year (JST)", "jst_banking_crisis", "flag")]),
    ("8-10. Market Indicators", [])]   # yields, CDS, ratings: not collected yet

# ---- map metrics: one button per metric; the map colours and the hover show ONLY the selected metric
# cands: indicators tried in order (first with data wins); group = which panel group it belongs to
METRICS = [
    dict(key="debt_gdp", label="Debt-to-GDP", title="Government Gross Debt, % of GDP (IMF WEO from 1980; IMF Global Debt Database general, then central, government fills 1950-1979 and gaps; JST Macrohistory back to 1870 for 18 advanced economies; level of government varies)",
         cands=["gov_gross_debt_pct_gdp", "gdd_general_gov_debt_pct_gdp", "gdd_central_gov_debt_pct_gdp", "jst_debt_gdp_pct"], kind="pct", zmin=0, zmax=200, scale="YlOrRd", group="1."),
    dict(key="ext_gdp", label="External Debt / GDP", title="External Debt, % of GDP (World Bank IDS or QEDS over IMF WEO GDP; derived)",
         cands=["ext_debt_pct_gdp_ids", "ext_debt_pct_gdp_qeds"], kind="pct", zmin=0, zmax=150, scale="Purples", group="2."),
    dict(key="ext_usd", label="External Debt (US$)", title="Gross External Debt, US$ (World Bank IDS or QEDS; log colour scale)",
         cands=["external_debt_stock_usd", "qeds_ext_debt_total_usd"], kind="usd", log=True, zmin=-1, zmax=3.5, scale="Blues", group="2."),
    dict(key="gdp", label="GDP (US$)", title="Nominal GDP, US$ (IMF WEO; log colour scale)",
         cands=["gdp_usd"], kind="usd", log=True, zmin=-1, zmax=4.5, scale="Blues", group="0a.",
         ticks=[[-1, 0, 1, 2, 3, 4], ["$0.1bn", "$1bn", "$10bn", "$100bn", "$1tn", "$10tn"]]),
    dict(key="gdppc", label="GDP per Capita", title="Nominal GDP per Capita, US$ (IMF WEO; log colour scale)",
         cands=["gdp_per_capita_usd"], kind="dollar", log=True, zmin=2.3, zmax=5, scale="Viridis", group="0a.",
         ticks=[[2.3, 3, 4, 5], ["$200", "$1k", "$10k", "$100k"]]),
    dict(key="growth", label="Real GDP Growth", title="Real GDP Growth, % per Year (IMF WEO)",
         cands=["gdp_real_growth_pct"], kind="pct", zmin=-6, zmax=10, scale="RdBu", group="0a."),
    dict(key="pop", label="Population", title="Population, Millions (IMF WEO; log colour scale)",
         cands=["population_mn", "jst_population_mn"], kind="mn", log=True, zmin=-1, zmax=3.2, scale="Purples", group="0a.",
         ticks=[[-1, 0, 1, 2, 3], ["0.1 mn", "1 mn", "10 mn", "100 mn", "1 bn"]]),
    dict(key="ca", label="Current Account", title="Current Account Balance, % of GDP (IMF WEO)",
         cands=["current_account_pct_gdp", "jst_current_account_pct_gdp"], kind="pct", zmin=-15, zmax=15, scale="RdBu", group="0a."),
    dict(key="rev", label="Government Revenue / GDP", title="General Government Revenue, % of GDP (IMF WEO)",
         cands=["gov_revenue_pct_gdp", "jst_revenue_pct_gdp"], kind="pct", zmin=0, zmax=60, scale="Greens", group="0a."),
    dict(key="spend", label="Government Spending / GDP", title="General Government Expenditure, % of GDP (IMF WEO)",
         cands=["gov_expenditure_pct_gdp", "jst_expenditure_pct_gdp"], kind="pct", zmin=0, zmax=60, scale="Oranges", group="0a."),
    dict(key="pbal", label="Primary Balance", title="Government Primary Balance, % of GDP (IMF WEO; negative = deficit)",
         cands=["gov_primary_balance_pct_gdp"], kind="pct", zmin=-10, zmax=10, scale="RdBu", group="0a."),
    dict(key="ltrate", label="Long-Term Bond Yield (JST)", title="Long-Term Government Bond Yield, % per Year (JST Macrohistory; 18 advanced economies, 1870-2020)",
         cands=["jst_long_rate_pct"], kind="pct", zmin=0, zmax=15, scale="YlOrRd", history=True, group="11."),
    dict(key="unemp", label="Unemployment (JST)", title="Unemployment Rate, % (JST Macrohistory; 18 advanced economies, 1870-2020; definitions vary across eras)",
         cands=["jst_unemployment_pct"], kind="pct", zmin=0, zmax=20, scale="Reds", history=True, group="11."),
    dict(key="rgdppc", label="Real GDP per Capita (JST)", title="Real GDP per Capita, 2011 International US$ (JST/Maddison; 18 advanced economies; log colour scale)",
         cands=["jst_real_gdp_per_capita_usd"], kind="dollar", log=True, zmin=3.0, zmax=4.7, scale="Viridis", history=True, group="11.",
         ticks=[[3, 3.7, 4, 4.7], ["$1k", "$5k", "$10k", "$50k"]]),
    dict(key="crisis", label="Banking Crisis Year (JST)", title="Systemic Banking Crisis in That Year (JST Macrohistory; 18 advanced economies, 1870-2020; red = crisis)",
         cands=["jst_banking_crisis"], kind="flag", zmin=0, zmax=1, scale="Reds", history=True, group="11."),
    dict(key="priv", label="Private Debt / GDP", title="Private-Sector Debt (loans and securities), % of GDP (IMF Global Debt Database)",
         cands=["gdd_private_debt_loans_sec_pct_gdp"], kind="pct", zmin=0, zmax=200, scale="YlOrRd", group="1b."),
    dict(key="int_rev", label="Interest / Revenue", title="Interest Payments, % of Government Revenue (net, derived from IMF WEO; else gross, World Bank)",
         cands=["net_interest_to_revenue_derived", "gov_interest_pct_revenue_central_gross"], kind="pct", zmin=0, zmax=40, scale="Reds", group="3."),
    dict(key="svc", label="Debt Service", title="PPG External Debt Service, % of Exports of Goods, Services and Primary Income (World Bank IDS)",
         cands=["ppg_debt_service_pct_exports"], kind="pct", zmin=0, zmax=40, scale="Oranges", group="4."),
    dict(key="ds12", label="Ext. Debt Service Due 12m / GDP", title="External Debt Service (principal + interest) Due within 12 Months, % of GDP (QEDS schedule over IMF WEO GDP; derived; about 20 countries report the full schedule)",
         cands=["ext_ds12_pct_gdp"], kind="pct", zmin=0, zmax=15, scale="Oranges", group="4."),
    dict(key="ds12usd", label="Ext. Debt Service Due 12m (US$)", title="External Debt Service (principal + interest) Due within 12 Months, US$ (QEDS schedule; derived; log colour scale)",
         cands=["qeds_ds12_total_usd"], kind="usd", log=True, zmin=-1, zmax=3.5, scale="Oranges", group="4."),
    dict(key="fc", label="Foreign-Currency Share", title="Foreign-Currency Share of External Debt, % (QEDS, derived; external debt only)",
         cands=["qeds_foreign_ccy_share_ext_debt"], kind="pct", zmin=0, zmax=100, scale="Greens", group="5."),
    dict(key="res", label="External Debt / Reserves", title="External Debt to FX Reserves, Times (World Bank, derived; reserves include gold)",
         cands=["external_debt_to_reserves_x", "ext_debt_to_reserves_x_qeds"], kind="x", zmin=0, zmax=8, scale="PuRd", group="6."),
    dict(key="resusd", label="Reserves (US$)", title="Total FX Reserves Including Gold, US$ (World Bank WDI; log colour scale; euro-area members exclude ECB-held reserves)",
         cands=["reserves_total_usd"], kind="usd", log=True, zmin=-1, zmax=3.5, scale="Greens", group="6."),
    dict(key="respct", label="Reserves / GDP", title="Total FX Reserves Including Gold, % of GDP (World Bank over IMF WEO GDP; derived)",
         cands=["reserves_pct_gdp"], kind="pct", zmin=0, zmax=60, scale="Greens", group="6."),
    dict(key="rescover", label="Reserves / 12m Debt Service", title="Reserves Divided by External Debt Service Due within 12 Months, Times (QEDS schedule; about 20 countries; above 1 = covered)",
         cands=["reserves_to_ds12_x"], kind="x", zmin=0, zmax=5, scale="PuRd", group="6."),
    dict(key="st", label="Short-Term Share", title="Short-Term Share of External Debt, % (QEDS, derived)",
         cands=["qeds_short_term_share_ext_debt"], kind="pct", zmin=0, zmax=100, scale="YlGnBu", group="7."),
    dict(key="infl", label="Inflation", title="CPI Inflation, Annual Average % (IMF WEO from 1980; JST Macrohistory 1871-1979 for 18 advanced economies)",
         cands=["inflation_cpi_avg_pct", "jst_inflation_pct"], kind="pct", zmin=0, zmax=30, scale="YlOrBr", group="0."),
    dict(key="policy", label="Policy Rate", title="Central Bank Policy Interest Rate, % End of Period (BIS; euro members = ECB rate; before BIS coverage, JST short-term rate for 18 advanced economies)",
         cands=["policy_rate_pct", "jst_short_rate_pct"], kind="pct", zmin=0, zmax=15, scale="Purples", group="0b."),
]
YEAR_MIN = 1870
STALE_COLOR = "#c3ccd6"
NODATA_COLOR = "#d9d9d9"
SRC_SHORT = (("IMF_WEO", "IMF WEO"), ("IMF_GDD", "IMF GDD"), ("BIS_", "BIS"), ("WB_QEDS", "World Bank QEDS"), ("WB_IDS", "World Bank"), ("DERIVED", "derived"))


def short_src(sid):
    return next((n for p, n in SRC_SHORT if str(sid).startswith(p)), str(sid))


def fmt(v, kind):
    if kind == "usd":
        return f"${v / 1e12:,.2f} tn" if abs(v) >= 1e12 else f"${v / 1e9:,.1f} bn"
    if kind == "dollar":
        return f"${v:,.0f}"
    if kind == "flag":
        return "Yes" if v >= 0.5 else "No"
    if kind == "mn":
        return f"{v:,.1f} mn"
    return f"{v:,.1f}x" if kind == "x" else f"{v:,.1f}%"


LABEL = {ind: label for _, rows in GROUPS for label, ind, _ in rows}
CONCEPT_GROUP = {"central government debt, % GDP": "1.", "general government gross debt, % GDP": "1.",
                 "gross external debt, US$": "2.", "external debt, % GDP": "2.", "CPI inflation, annual %": "0."}


def reason(income, title):
    """Why a group is empty: not applicable vs missing vs not collected."""
    if title.startswith("0b"):
        return "Not covered: the BIS policy-rate set tracks about 50 central banks (euro members use the ECB rate)."
    if title.startswith("11."):
        return "Not covered: the JST Macrohistory Database has 18 advanced economies only."
    if title.startswith("8-10"):
        return "Not collected yet (needs market data sources: ratings, yields, CDS; average maturity)."
    if title.startswith(("2.", "4.", "6.")):
        if income == "High income":
            return "Not applicable: high-income countries are outside World Bank external-debt reporting (IDS); QEDS has no entry either."
        return "Missing: should be covered by World Bank IDS but no data is available."
    if title.startswith(("5.", "7.")):
        return "Missing: reporting to QEDS is voluntary and this country has no usable entry."
    return "Missing: none of the sources we hold has data for this country."


MLA_MONTH = ["Jan.", "Feb.", "Mar.", "Apr.", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec."]
CITES = {}   # source_id -> MLA citation pieces, filled by prepare() and shown as footnotes in the click panel


def mla_date(iso):
    """'2026-11-16' -> '16 Nov. 2026' (MLA style)."""
    try:
        y, m, d = str(iso)[:10].split("-")
        return f"{int(d)} {MLA_MONTH[int(m) - 1]} {y}"
    except Exception:
        return str(iso)


def build_cites(src):
    """One MLA-style citation per source: Publisher. "Title." Container, URL. Accessed date."""
    for _, r in src.iterrows():
        derived = "DERIVED" in str(r.source_id)
        title = str(r.indicator_name)
        if derived:
            title = title.replace("DERIVED: ", "Calculated by this project: ")
        url = str(r.url) if str(r.url).startswith("http") else ""
        CITES[r.source_id] = {"pub": "This project" if derived else str(r.publisher), "title": title,
                              "container": "" if derived else str(r.dataset), "url": url,
                              "accessed": mla_date(r.retrieved), "acc": str(r.retrieved)[:10], "vintage": str(r.vintage), "license": str(r.license)}


def prepare():
    """Return (data, mvals): data = per-country click-panel content; mvals[metric key][iso] = value record."""
    obs = _OBS[["iso3", "indicator", "year", "value", "source_id", "source_url", "series_definition", "is_projection", "notes"]].copy()
    src, cty, conf = _SRC, _CTY, _CONF
    income = dict(zip(cty["Country Code"], cty["IncomeGroup"]))
    build_cites(src)

    actual = obs[obs.is_projection.astype(str) != "True"]
    last = (actual.sort_values("year").groupby(["iso3", "indicator"]).tail(1)
            .set_index(["iso3", "indicator"]))

    data = {}
    for iso, name in zip(cty["Country Code"], cty["TableName"]):
        groups = []
        for title, rows in GROUPS:
            out = []
            for label, ind, kind in rows:
                if (iso, ind) not in last.index:
                    continue
                r = last.loc[(iso, ind)]
                out.append({"ind": ind, "label": label, "raw": float(r.value), "kind": kind,
                            "year": int(r.year), "stale": bool(r.year < STALE_BEFORE),
                            "src": r.source_id, "def": str(r.series_definition),
                            "tag": "euro-area (ECB) rate" if str(r.notes).startswith("euro-area policy rate") else ""})
            # conflicts.csv ranges for this country and group (generated by build_conflicts.py)
            cl = []
            if len(conf) and iso in set(conf.iso3):
                for _, c in conf[(conf.iso3 == iso) & conf.concept.map(lambda x: CONCEPT_GROUP.get(x, "") ) .eq(title[:2])].iterrows():
                    share = str(c.gap_unit).startswith("share")
                    cl.append({"a": c.series_a, "b": c.series_b, "y0": int(c.year_start), "y1": int(c.year_end), "n": int(c.n_years),
                               "gap": round(float(c.max_gap) * (100 if share else 1), 1), "share": share,
                               "indep": str(c.independence), "comp": str(c.comparability)})
            # crude same-year flag kept only for interest-to-revenue (gross vs net differ by definition)
            flag = None
            pct = [x for x in out if x["kind"] == "pct" and x["ind"] != "gov_net_debt_pct_gdp"]
            if not title.startswith("3."):
                pct = []          # conflicts for other groups come from conflicts.csv
            for i in range(len(pct)):
                for j in range(i + 1, len(pct)):
                    if pct[i]["year"] == pct[j]["year"] and abs(pct[i]["raw"] - pct[j]["raw"]) > 5:
                        flag = {"y": pct[i]["year"], "v1": pct[i]["raw"], "v2": pct[j]["raw"]}
            groups.append({"title": title, "rows": out, "flag": flag, "conflicts": cl,
                           "reason": "" if out else reason(income.get(iso, ""), title)})
        data[iso] = {"name": name, "groups": groups, "cg": sorted({g["title"][:2] for g in groups if g["conflicts"]}),
                     "conflict_groups": sorted({g["title"][:2] for g in groups if g["conflicts"]})}

    # per-metric latest actual value for each country (first candidate indicator that has data)
    mvals = {}
    for m in METRICS:
        mvals[m["key"]] = {}
        for iso in data:
            ind = next((c for c in m["cands"] if (iso, c) in last.index), None)
            if ind is None:
                continue
            r = last.loc[(iso, ind)]
            mvals[m["key"]][iso] = {"v": float(r.value), "year": int(r.year), "src": r.source_id, "ind": ind,
                                    "stale": bool(r.year < STALE_BEFORE) and not m.get("history"), "primary": ind == m["cands"][0], "short": short_src(r.source_id)}
    for iso, d in data.items():
        d["income"] = income.get(iso, "")
    # year-by-year values: yvals[metric key][iso][year] = [value, index of candidate indicator]; earlier candidates win
    yvals = {}
    for m in METRICS:
        yv = {}
        for ci in reversed(range(len(m["cands"]))):
            sub = actual[(actual.indicator == m["cands"][ci]) & (actual.year >= YEAR_MIN)]
            sub = sub.sort_values("source_id").drop_duplicates(["iso3", "year"], keep="last")
            for iso, yr, v in zip(sub.iso3, sub.year, sub.value):
                if iso in data:
                    yv.setdefault(iso, {})[int(yr)] = [round(float(v), 4), ci]
        yvals[m["key"]] = yv
    return data, mvals, yvals


def metric_hover(m, iso, d, rec):
    """Hover text for ONE metric and one country."""
    name = f"<b>{d['name']}</b>"
    if rec is None:
        return f"{name}<br>{m['label']}: {reason(d['income'], m['group'])}"
    txt = f"{name}<br>{m['label']}: <b>{fmt(rec['v'], m['kind'])}</b> ({rec['year']})"
    txt += f"<br><span style='font-size:11px'>{short_src(rec['src'])}</span>"
    if rec["stale"]:
        txt += f"<br>STALE: latest value is from {rec['year']} (before {STALE_BEFORE})"
    if m["group"] in d["conflict_groups"]:
        txt += "<br>Sources disagree (click for detail)"
    return txt + "<br><i>click for all sources</i>"


PAGE = r"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Sovereign Debt Map</title>
<style>
body{font-family:system-ui,Arial,sans-serif;margin:0;color:#222}
#panel{display:none;position:fixed;top:0;right:0;width:min(360px,90vw);height:100vh;box-sizing:border-box;padding:12px 16px;overflow:auto;border-left:1px solid #bbb;background:#fff;box-shadow:-4px 0 18px rgba(0,0,0,.22);font-size:13px;z-index:40}
#panel .close{float:right;cursor:pointer;font-size:22px;line-height:1;color:#666}
#cite{display:none;position:fixed;top:90px;right:min(370px,92vw);width:min(330px,60vw);max-height:70vh;overflow:auto;box-sizing:border-box;padding:12px 14px;background:#fff;border:1px solid #888;border-radius:8px;box-shadow:0 4px 18px rgba(0,0,0,.25);font-size:12px;z-index:50}
#cite .x{float:right;cursor:pointer;font-size:16px;line-height:1;color:#666}
#head{display:flex;align-items:center;padding-right:16px}
h1{font-size:18px;margin:10px 16px 0}
.sub{margin:2px 16px 6px;color:#666;font-size:12px}
__SELCSS__
#btns{margin:6px 16px}
#yearbar button.on{background:#222;color:#fff;border-color:#222}
#mtitle{margin:2px 16px 0;font-weight:600;font-size:13px}
#builder{margin:6px 16px;padding:8px;background:#f4f6f8;border-radius:6px;font-size:12px}#builder input{font-family:monospace;padding:3px}#builder button{border:1px solid #222;background:#222;color:#fff;border-radius:12px;padding:3px 10px;cursor:pointer}#fxmsg{color:#b00}
h3{font-size:14px;margin:14px 0 4px;border-bottom:1px solid #eee}
.row{margin:5px 0}.val{font-weight:600}.stale{color:#999}.flag{background:#fff4e0;padding:4px;border-radius:4px;margin:4px 0}
.meta{font-size:11px;color:#777}.fn{font-size:11px;color:#444;margin:4px 0;padding-left:14px;text-indent:-14px}sup a{text-decoration:none;color:#06c}summary{cursor:pointer;font-size:12px;margin-top:8px;color:#555}.none{color:#999;font-style:italic}
</style></head><body>
<div id="head"><h1 data-t>Sovereign Debt Map</h1><span id="langslot"></span></div>
<div class="sub" id="sub"></div>
<div id="btns"><b data-t>Measure:</b> <select id="msel" onchange="pick(+this.value)" style="font-size:14px;padding:4px 8px;max-width:min(560px,90vw)"></select></div>
<div id="builder"><b data-t>Build your own variable</b> &mdash; <span data-t>type a formula using the codes below, e.g.</span> <code>infl / debt_gdp</code> <span data-t>or</span> <code>int_rev * debt_gdp / 100</code>
<input id="fx" value="infl / debt_gdp" size="40"> <button onclick="runFormula()" data-t>Map it</button> <span id="fxmsg"></span>
<div class="meta" id="codes"></div></div>
<div id="yearbar" style="margin:4px 16px;font-size:12px"><b data-t>Year:</b>
<button id="ylatest" onclick="setYear(null)" class="on" style="border:1px solid #bbb;border-radius:12px;padding:3px 10px;cursor:pointer" data-t>Latest available</button>
<input id="yr" type="range" min="__YMIN__" max="__YMAX__" value="__YMAX__" step="1" style="width:min(520px,60vw);vertical-align:middle" oninput="setYear(+this.value)">
<span id="ylab" style="font-weight:600">latest</span> <button id="play" onclick="togglePlay()" style="border:1px solid #bbb;border-radius:12px;padding:3px 10px;cursor:pointer"></button>
&nbsp;<span class="meta" data-t>In a single year only values reported for exactly that year are drawn (light grey = none that year). Years after the last actual are not shown. The click panel always shows the latest values.</span></div>
<div id="tools" style="margin:6px 16px;font-size:12px;display:flex;gap:8px;align-items:center;flex-wrap:wrap">
<input id="q" list="clist" oninput="doSearch(this.value)" size="22" style="padding:4px 8px;border:1px solid #bbb;border-radius:12px"><datalist id="clist"></datalist>
<button id="rankbtn" onclick="toggleRank()" style="border:1px solid #bbb;border-radius:12px;padding:3px 10px;cursor:pointer;background:#fff"></button>
<button id="csvbtn" onclick="dlCSV()" style="border:1px solid #bbb;border-radius:12px;padding:3px 10px;cursor:pointer;background:#fff"></button></div>
<div id="rank" style="display:none;margin:4px 16px 8px;padding:8px;background:#f9fafb;border:1px solid #e5e8ec;border-radius:6px"></div>
<div id="mtitle"></div>
<div id="wrap"><div id="mapcol">__FIG__</div><div id="panel"></div></div>
<div id="cite"></div>
<script>
var DATA = __DATA__;
var SOURCES = __SOURCES__;
var METRICS = __METRICS__;
var MV = __MV__;
var MVX = __MVX__;
var YV = __YV__;
var LBL = __LBL__;
var RT = __RT__;
var STALE = __STALE__;
var WW2ISO = __WW2ISO__;
var CUSTOM_ROWS = [], RANKON = false, PLAY = null;
var NT = METRICS.length*3;   // index of the custom trace; NT+1 = single-year trace
var CURM = 0, YEAR = null, MIDX = {}, LASTISO = null, LASTCITE = 0;
METRICS.forEach(function(m,i){ MIDX[m.key]=i; });
__CORE__
function getV(k,c){   // [value, year] for variable k in country c under the current year mode, or null
  if(YEAR===null){ var r = MV[k] && MV[k][c]; return (r && !r[2]) ? [r[0], r[1]] : null; }
  var e = YV[k] && YV[k][c] && YV[k][c][YEAR]; if(!e) return null;
  return [METRICS[MIDX[k]].kind==='usd' ? e[0]/1e9 : e[0], YEAR];
}
function fmtv(v,kind){
  if(kind==='usd'){ return Math.abs(v)>=1e12 ? '$'+NUM(v/1e12,2)+' '+U('tn') : '$'+NUM(v/1e9,1)+' '+U('bn'); }
  if(kind==='flag') return T(v>=0.5?'Yes':'No');
  if(kind==='dollar') return '$'+NUM(Math.round(v),0);
  if(kind==='mn') return NUM(v,1)+' '+U('mn');
  return NUM(v,1)+(kind==='x'?'x':'%'); }
function tUnits(s){ if(LANG==='en') return s; return String(s).replace(/(\d)\s?(bn|tn|mn)\b/g, function(_,d,u){ return d+' '+U(u); }).replace(/(\d)\.(\d)/g,'$1,$2'); }
function ml(m){ return T(m.label); }
function mt(m){ return T(m.title); }
function cat(m){ return T(m.cat); }
function setButtons(){ document.getElementById('msel').value = String(CURM); }
function hoverFor(mi, iso){      // hover text for ONE metric and one country, in the current language
  var m = METRICS[mi], d = DATA[iso], r = (MV[m.key]||{})[iso], nm = '<b>'+esc(cname(iso, d.name))+'</b>';
  if(!r){ return nm+'<br>'+esc(ml(m))+': '+esc(T((RT[m.group]||{})[d.income]||'')); }
  var kv = (m.kind==='usd') ? r[0]*1e9 : r[0];
  var t = nm+'<br>'+esc(ml(m))+': <b>'+fmtv(kv,m.kind)+'</b> ('+r[1]+')<br><span style="font-size:11px">'+esc(MVX[m.key][iso])+'</span>';
  if(r[2]){ t += '<br>'+esc(TF('STALE: latest value is from {y} (before {s})',{y:r[1], s:STALE})); }
  if(d.cg.indexOf(m.group)>=0){ t += '<br>'+esc(T('Sources disagree (click for detail)')); }
  return t+'<br><i>'+esc(T('click for all sources'))+'</i>';
}
function refreshHovers(){
  var gd = document.getElementById('map'), idx = [], txt = [];
  for(var i=0;i<NT;i++){ var locs = gd.data[i].locations || []; var mi = Math.floor(i/3);
    idx.push(i); txt.push(locs.map(function(c){ return hoverFor(mi, c); })); }
  Plotly.restyle('map', {text: txt}, idx);
  var li = [], lt = [], ti = [], tv = [], tx = [];
  METRICS.forEach(function(m,i){ li.push(3*i+2); lt.push(ml(m));
    if(m.log){ ti.push(3*i+2); tv.push(m.ticks[0]); tx.push(m.ticks[1].map(tUnits)); } });
  Plotly.restyle('map', {'colorbar.title.text': lt}, li);
  if(ti.length){ Plotly.restyle('map', {'colorbar.tickvals': tv, 'colorbar.ticktext': tx}, ti); }
}
function render(){
  if(CURM===-1){ applyFormula(); return; }
  var m = METRICS[CURM], vis = [];
  for(var k=0;k<NT;k++){ vis.push(YEAR===null && Math.floor(k/3)===CURM); } vis.push(false); vis.push(YEAR!==null);
  Plotly.restyle('map', {visible: vis});
  if(YEAR!==null){
    var iso=[], z=[], text=[];
    Object.keys(DATA).forEach(function(c){
      var e = YV[m.key] && YV[m.key][c] && YV[m.key][c][YEAR]; if(!e) return;
      iso.push(c); z.push(m.log ? (m.kind==='usd' ? Math.log10(Math.max(e[0]/1e9,0.1)) : Math.log10(Math.max(e[0],0.1))) : e[0]);
      text.push('<b>'+esc(cname(c, DATA[c].name))+'</b><br>'+esc(ml(m))+': <b>'+fmtv(e[0],m.kind)+'</b> ('+YEAR+')<br><span style="font-size:11px">'+esc(T(m.srcs[e[1]]))+'</span><br><i>'+esc(T('click for all sources (latest values)'))+'</i>');
    });
    var upd = {locations:[iso], z:[z], text:[text], colorscale:[m.cs], zmin:m.zmin, zmax:m.zmax, 'colorbar.title.text':ml(m)};
    if(m.log){ upd['colorbar.tickvals']=[m.ticks[0]]; upd['colorbar.ticktext']=[m.ticks[1].map(tUnits)]; }
    else { upd['colorbar.tickvals']=[null]; upd['colorbar.ticktext']=[null]; }
    Plotly.restyle('map', upd, [NT+1]);
    document.getElementById('mtitle').textContent = TF('{t}  —  {y}: {n} countries with data', {t:mt(m), y:YEAR, n:iso.length});
  } else { document.getElementById('mtitle').textContent = mt(m); }
  setButtons();
  if(RANKON){ buildRank(); }
  writeState();
}
function pick(i){ CURM = i; render(); }
function setYear(y){
  YEAR = y;
  document.getElementById('ylab').textContent = (y===null) ? T('latest') : y;
  document.getElementById('ylatest').className = (y===null) ? 'on' : '';
  if(y!==null){ document.getElementById('yr').value = y; }
  render();
}
function runFormula(){ CURM = -1; applyFormula(); }
function applyFormula(){
  var msg = document.getElementById('fxmsg'); msg.textContent = '';
  var f = document.getElementById('fx').value.trim();
  var names = METRICS.map(function(m){return m.key;});
  var toks = f.match(/[A-Za-z_][A-Za-z0-9_]*|\d+\.?\d*|[-+*\/()^]|\S/g) || [];
  var used = {}, expr = '';
  for(var t=0;t<toks.length;t++){ var k = toks[t];
    if(/^[A-Za-z_]/.test(k)){ if(names.indexOf(k)<0){msg.textContent=TF('Unknown code: {k}',{k:k}); return;} used[k]=1; expr += 'V["'+k+'"]'; }
    else if(/^\d/.test(k)){ expr += k; }
    else if(k==='^'){ expr += '**'; }
    else if('+-*/()'.indexOf(k)>=0){ expr += k; }
    else { msg.textContent = TF('Not allowed: {k}',{k:k}); return; } }
  var keys = Object.keys(used); if(!keys.length){msg.textContent=T('Use at least one variable code'); return;}
  var fn; try { fn = new Function('V','return '+expr+';'); } catch(e){ msg.textContent=T('Cannot read that formula'); return; }
  var iso=[], z=[], text=[];
  Object.keys(DATA).forEach(function(c){
    var V = {}, ok = true, parts = [];
    keys.forEach(function(k){ var r = getV(k,c); if(!r){ok=false;return;} V[k]=r[0]; parts.push(k+' = '+r[0].toFixed(1)+' ('+r[1]+')'); });
    if(!ok) return; var y; try { y = fn(V); } catch(e){ return; }
    if(!isFinite(y)) return;
    iso.push(c); z.push(y); text.push('<b>'+esc(cname(c, DATA[c].name))+'</b><br>'+esc(f)+' = <b>'+(Math.abs(y)>=100?y.toFixed(0):(Math.abs(y)>=1?y.toFixed(2):y.toPrecision(2)))+'</b><br><span style="font-size:11px">'+parts.join('<br>')+'</span><br><i>'+esc(T('click for all sources'))+'</i>');
  });
  if(iso.length<5){ msg.textContent = YEAR===null ? TF('Only {n} countries have all those variables (latest, non-stale).',{n:iso.length}) : TF('Only {n} countries have all those variables in {y}.',{n:iso.length, y:YEAR}); return; }
  CUSTOM_ROWS = iso.map(function(c,i){ return {iso:c, v:z[i], y:(YEAR===null?'':YEAR)}; });
  var s = z.slice().sort(function(a,b){return a-b;});
  var lo = s[Math.floor(s.length*0.05)], hi = s[Math.floor(s.length*0.95)];
  var vis = []; for(var k2=0;k2<NT;k2++){ vis.push(false); } vis.push(true); vis.push(false);
  Plotly.restyle('map', {visible: vis}); 
  Plotly.restyle('map', {locations:[iso], z:[z], text:[text], zmin:lo, zmax:hi, 'colorbar.title.text':f}, [NT]);
  document.getElementById('mtitle').textContent = TF('Custom: {f}  ({n} countries; colours clipped at the 5th/95th percentile; {mode})',
    {f:f, n:iso.length, mode: YEAR===null ? T('latest non-stale values, mixed years possible') : TF('year {y} only',{y:YEAR})});
  setButtons();
  if(RANKON){ buildRank(); }
  writeState();
}
function buildSelect(){
  var sel = document.getElementById('msel'), groups = {}; sel.innerHTML = '';
  METRICS.forEach(function(m,i){
    if(!groups[m.cat]){ var og = document.createElement('optgroup'); og.label = cat(m); sel.appendChild(og); groups[m.cat] = og; }
    var o = document.createElement('option'); o.value = i; o.textContent = ml(m); groups[m.cat].appendChild(o); });
  var oc = document.createElement('option'); oc.value = -1; oc.textContent = T('(your custom formula)'); sel.appendChild(oc);
  sel.value = String(CURM);
  document.getElementById('codes').textContent = T('Codes:')+' '+METRICS.map(function(m){
    // a label like "Reserves (US$)" already names the currency: swap its "(US$)" for the unit ("US$ bn") instead of adding a second bracket
    var lab = ml(m);
    if (m.unit && /\(US\$\)$/.test(lab) && /US\$/.test(m.unit)) lab = lab.replace(/\s*\(US\$\)$/, '');
    return m.key+' = '+lab+(m.unit?' ('+tUnits(m.unit)+')':'');}).join(' | ');
}

function curRows(){
  if(CURM===-1){ return CUSTOM_ROWS.slice(); }
  var m = METRICS[CURM], out = [];
  Object.keys(DATA).forEach(function(c){ var r = getV(m.key,c); if(r){ out.push({iso:c, v:r[0], y:r[1]}); } });
  return out;
}
function fmtRow(v){ if(CURM===-1) return NUM(v,2); var m = METRICS[CURM]; return fmtv(m.kind==='usd' ? v*1e9 : v, m.kind); }
function buildRank(){
  var box = document.getElementById('rank'); var rows = curRows().sort(function(a,b){return b.v-a.v;});
  if(!rows.length){ box.innerHTML = ''; return; }
  function tbl(list){ return '<table style="font-size:12px;border-collapse:collapse">'+list.map(function(r,i){
    return '<tr style="cursor:pointer" onclick="showPanel(\''+r.iso+'\')"><td style="padding:1px 6px;color:#888">'+(i+1)+'</td><td style="padding:1px 6px">'+esc(cname(r.iso, DATA[r.iso].name))+'</td><td style="padding:1px 6px;text-align:right;font-weight:600">'+fmtRow(r.v)+'</td></tr>'; }).join('')+'</table>'; }
  box.innerHTML = '<div style="display:flex;gap:40px;flex-wrap:wrap"><div><b>'+esc(T('Highest'))+'</b>'+tbl(rows.slice(0,10))+'</div><div><b>'+esc(T('Lowest'))+'</b>'+tbl(rows.slice(-10).reverse())+'</div></div><div class="meta" style="margin-top:4px">'+esc(TF('{n} countries ranked',{n:rows.length}))+'</div>';
}
function toggleRank(){ RANKON = !RANKON; document.getElementById('rank').style.display = RANKON ? 'block' : 'none'; if(RANKON){ buildRank(); } labelButtons(); }
function dlCSV(){
  var rows = curRows().sort(function(a,b){return b.v-a.v;});
  var lab = CURM===-1 ? document.getElementById('fx').value : METRICS[CURM].key, unit = CURM===-1 ? '' : METRICS[CURM].unit;
  var lines = ['iso3,country,value,unit,year'];
  rows.forEach(function(r){ lines.push([r.iso, '"'+DATA[r.iso].name.replace(/"/g,'""')+'"', r.v, '"'+unit+'"', r.y].join(',')); });
  try{
    var blob = new Blob([lines.join('\n')], {type:'text/csv'}), a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = 'debt_map_'+String(lab).replace(/\W+/g,'_')+'_'+(YEAR===null?'latest':YEAR)+'.csv';
    document.body.appendChild(a); a.click(); document.body.removeChild(a);
  }catch(e){}
}
function doSearch(v){
  v = String(v).trim().toLowerCase(); if(!v) return; var hit = null;
  Object.keys(DATA).forEach(function(c){ if(c.toLowerCase()===v || DATA[c].name.toLowerCase()===v || cname(c,DATA[c].name).toLowerCase()===v){ hit = c; } });
  if(hit){ showPanel(hit); }
}
function buildSearch(){
  var dl = document.getElementById('clist'); dl.innerHTML = '';
  Object.keys(DATA).forEach(function(c){ var o = document.createElement('option'); o.value = cname(c, DATA[c].name); dl.appendChild(o); });
  document.getElementById('q').placeholder = T('Search a country');
}
function labelButtons(){
  document.getElementById('play').textContent = PLAY ? T('Pause') : T('Play');
  document.getElementById('rankbtn').textContent = RANKON ? T('Hide ranking') : T('Ranking: highest and lowest 10');
  document.getElementById('csvbtn').textContent = T('Download CSV');
}
function yrRange(){
  var yr = document.getElementById('yr'), mn = +yr.max || 2025, mx = +yr.min || 1870;
  if(CURM>=0){ var d = YV[METRICS[CURM].key] || {}; Object.keys(d).forEach(function(c){ Object.keys(d[c]).forEach(function(y){ y = +y; if(y<mn) mn = y; if(y>mx) mx = y; }); }); }
  if(mn>mx){ mn = +yr.min || 1870; mx = +yr.max || 2025; }
  return [mn, mx];
}
function togglePlay(){
  if(PLAY){ clearInterval(PLAY); PLAY = null; labelButtons(); return; }
  var r = yrRange(), y = (YEAR===null || YEAR>=r[1] || YEAR<r[0]) ? r[0] : YEAR;
  setYear(y); labelButtons();
  PLAY = setInterval(function(){ var n = (YEAR===null ? r[0] : YEAR) + 1; if(n>r[1]){ clearInterval(PLAY); PLAY = null; labelButtons(); return; } setYear(n); }, 700);
}
function sparkSVG(m, iso){
  var s = YV[m.key] && YV[m.key][iso]; if(!s) return '';
  var ys = Object.keys(s).map(Number).sort(function(a,b){return a-b;}); if(ys.length<3) return '';
  var vs = ys.map(function(y){return s[y][0];}), lo = Math.min.apply(null, vs), hi = Math.max.apply(null, vs), hi0 = hi; if(hi===lo){ hi = lo+1; }
  var W = 320, H = 64, p = 4, x0 = ys[0], x1 = ys[ys.length-1];
  function X(y){ return p+(W-2*p)*(y-x0)/Math.max(x1-x0,1); } function Y(v){ return H-p-(H-2*p)*(v-lo)/(hi-lo); }
  var pts = ys.map(function(y){ return X(y).toFixed(1)+','+Y(s[y][0]).toFixed(1); }).join(' ');
  var mark = (YEAR!==null && s[YEAR]) ? '<circle cx="'+X(YEAR).toFixed(1)+'" cy="'+Y(s[YEAR][0]).toFixed(1)+'" r="3.5" fill="#c00"/>' : '';
  return '<div class="meta" style="margin-top:8px"><b>'+esc(T('Time series'))+':</b> '+esc(ml(m))+'</div><svg width="'+W+'" height="'+H+'" style="max-width:100%;background:#f7f9fb"><polyline points="'+pts+'" fill="none" stroke="#1f4e79" stroke-width="1.5"/>'+mark+'</svg>'
    + '<div class="meta">'+x0+': '+fmtv(s[x0][0],m.kind)+' &nbsp; '+x1+': '+fmtv(s[x1][0],m.kind)+' &nbsp; '+esc(T('min'))+' '+fmtv(lo,m.kind)+' &nbsp; '+esc(T('max'))+' '+fmtv(hi0,m.kind)+'</div>';
}
function writeState(){
  try{ var h = 'm='+(CURM>=0 ? METRICS[CURM].key : 'custom')+(YEAR!==null ? '&y='+YEAR : '')+(LASTISO ? '&c='+LASTISO : ''); history.replaceState(null, '', '#'+h); }catch(e){}
}
function readState(){
  try{ var p = new URLSearchParams(location.hash.slice(1)), m = p.get('m'), y = p.get('y');
    if(m && MIDX[m]!==undefined){ CURM = MIDX[m]; } if(y && +y){ YEAR = +y; } return p.get('c'); }catch(e){ return null; }
}
window.addEventListener('message', function(e){ if(e.data && e.data.showIso && DATA[e.data.showIso]){ showPanel(e.data.showIso); } });
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
var CUR = {order:[], defs:{}};
function closePanel(){ LASTISO = null; writeState(); document.getElementById('panel').style.display='none'; document.getElementById('cite').style.display='none'; }
document.addEventListener('keydown', function(e){ if(e.key==='Escape'){ closePanel(); } });
function fmtDate(c){ if(LANG==='en' || !c.acc) return c.accessed; var d = new Date(c.acc+'T12:00:00'); return isNaN(d) ? c.accessed : d.toLocaleDateString(LOC(), {day:'numeric', month:'short', year:'numeric'}); }
function showCite(n){
  var sid = CUR.order[n-1]; if(!sid) return; LASTCITE = n;
  var c = SOURCES[sid] || {pub:sid,title:'',container:'',url:'',accessed:''};
  var h = '<span class="x" onclick="document.getElementById(\'cite\').style.display=\'none\'">&times;</span><b>'+esc(TF('Note {n}',{n:n}))+'</b><div class="fn" style="margin:6px 0;text-indent:0;padding-left:0;font-size:12px">'
    + esc(c.pub)+'. &ldquo;'+esc(c.title.replace(/\.$/,''))+'.&rdquo; '
    + (c.container?'<i>'+esc(c.container)+'</i>, ':'') + (c.url?'<a href="'+esc(c.url)+'" target="_blank" rel="noopener">'+esc(c.url.replace(/^https?:\/\//,''))+'</a>. ':'')
    + esc(TF('Accessed {d}.',{d:fmtDate(c)}))+'</div>'
    + '<div class="meta"><b>'+esc(T('Definition:'))+'</b> '+esc(CUR.defs[sid]||'')+'<br><b>'+esc(T('Version:'))+'</b> '+esc(c.vintage||'')+'<br><b>'+esc(T('License:'))+'</b> '+esc(c.license||'')+'</div>'
    + (LANG!=='en' ? '<div class="meta" style="margin-top:6px"><i>'+esc(T('(definitions, versions and licenses are quoted from the publisher in English)'))+'</i></div>' : '');
  var box = document.getElementById('cite'); box.innerHTML = h; box.style.display = 'block';
}
function conflictText(c){
  var gap = c.share ? TF('{p}% of the larger value',{p:NUM(c.gap,1)}) : TF('{p} points',{p:NUM(c.gap,1)});
  return TF('{a} vs {b}: disagree {y0}-{y1} ({n} yr, up to {gap}). {indep}. {comp}.',
    {a:T(LBL[c.a]||c.a), b:T(LBL[c.b]||c.b), y0:c.y0, y1:c.y1, n:c.n, gap:gap, indep:T(c.indep), comp:T(c.comp)});
}
function showPanel(iso){
  var d = DATA[iso]; var p = document.getElementById('panel'); LASTISO = iso;
  if(!d){p.innerHTML = '<span class="close" onclick="closePanel()">&times;</span>'+esc(TF('No record for {iso}',{iso:iso})); p.style.display='block'; return;}
  var order = [], num = {}, defs = {};
  function fn(sid, def){ if(!(sid in num)){ order.push(sid); num[sid] = order.length; defs[sid] = def; } return num[sid]; }
  var h = '<span class="close" onclick="closePanel()">&times;</span><h2 style="margin:0">'+esc(cname(iso, d.name))+' <span class="meta">'+esc(iso)+'</span></h2>';
  if(CURM>=0){ h += sparkSVG(METRICS[CURM], iso); }
  d.groups.forEach(function(g){
    h += '<h3>'+esc(T(g.title))+'</h3>';
    if(g.rows.length===0){h += '<div class="none">'+esc(g.reason ? T(g.reason) : T('no data'))+'</div>';}
    g.rows.forEach(function(r){
      var n = fn(r.src, r.def);
      h += '<div class="row'+(r.stale?' stale':'')+'">'+esc(T(r.label))+': <span class="val">'+esc(fmtv(r.raw, r.kind))+'</span> ('+r.year+')'
         + '<sup><a href="#" onclick="showCite('+n+');return false;">'+n+'</a></sup>'+(r.stale?' <span class="meta">'+esc(T('STALE'))+'</span>':'')+(r.tag?' <span class="meta">['+esc(T(r.tag))+']</span>':'')+'</div>';
    });
    (g.conflicts||[]).forEach(function(c){h += '<div class="flag"><b>'+esc(T('Sources conflict.'))+'</b> '+esc(conflictText(c))+'</div>';});
    if(g.flag){h += '<div class="flag">'+esc(TF('Sources differ in {y}: {v1} vs {v2}. Definitions differ (see each row); this is not necessarily an error.',
      {y:g.flag.y, v1:NUM(g.flag.v1,1)+'%', v2:NUM(g.flag.v2,1)+'%'}))+'</div>';}
  });
  if(WW2ISO.indexOf(iso)>=0){ h += '<p style="margin-top:14px"><button onclick="window.parent.postMessage({go:\'ww2\',iso:\''+iso+'\'},\'*\')" style="border:1px solid #bbb;border-radius:12px;padding:4px 10px;cursor:pointer;background:#fff">'+esc(T('Open WWII map for this country'))+'</button></p>'; }
  CUR = {order: order, defs: defs};
  document.getElementById('cite').style.display = 'none';
  p.style.display = 'block';
  p.innerHTML = h;
  writeState();
}
window.onLang = function(){
  document.title = T('Sovereign Debt Map');
  document.getElementById('sub').textContent = TF('Pick a measure; hover a country for its value on that measure only; click a country for every source, definition and conflict. Dark grey = no data (hover says why). Blue-grey = value older than {stale}.', {stale:STALE});
  buildSelect(); buildSearch(); labelButtons();
  document.getElementById('ylab').textContent = (YEAR===null) ? T('latest') : YEAR;
  if(window.Plotly && document.getElementById('map').data){ refreshHovers(); }
  render();
  if(LASTISO){ var keep = LASTCITE, open = document.getElementById('cite').style.display==='block'; showPanel(LASTISO); if(open){ showCite(keep); } }
};
function boot(){ var c0 = readState(); initLang(); if(YEAR!==null){ setYear(YEAR); } if(c0 && DATA[c0]){ showPanel(c0); } }
if(document.readyState==='complete'){ boot(); } else { window.addEventListener('load', boot); }
</script></body></html>"""

POST = """var gd = document.getElementById('{plot_id}');
gd.on('plotly_click', function(ev){ if(ev.points && ev.points.length){ showPanel(ev.points[0].location); } });"""


def build_traces(data, mvals):
    """Return a list of trace specs (plain dicts), 3 per metric: no data, stale, fresh."""
    import math
    specs = []
    for mi, m in enumerate(METRICS):
        vals = mvals[m["key"]]
        groups = {"nodata": [], "stale": [], "fresh": []}
        for iso, d in data.items():
            rec = vals.get(iso)
            groups["nodata" if rec is None else ("stale" if rec["stale"] else "fresh")].append(iso)
        for kind in ("nodata", "stale", "fresh"):
            isos = groups[kind]
            if m.get("log"):
                zf = (lambda r: math.log10(max(r["v"] / 1e9, 0.1))) if m["kind"] == "usd" else (lambda r: math.log10(max(r["v"], 0.1)))
            else:
                zf = lambda r: r["v"]
            z = [0] * len(isos) if kind != "fresh" else [zf(vals[i]) for i in isos]
            specs.append({"isos": isos, "z": z, "kind": kind, "mi": mi,
                          "text": [metric_hover(m, i, data[i], vals.get(i)) for i in isos]})
    return specs


# The tab page (index.html) and its map list now live in i18n.py (one place for all maps); build_site is imported at the top.


def ww2_isos(data):
    """Countries that have data in the WWII map (sheet BOOK_map), so the click panel can link to it."""
    book = "BOOK_raw" if "BOOK_raw" in _sheets else ("BOOK_map" if "BOOK_map" in _sheets else None)
    if book is None:
        return []
    have = set(_sheets[book]["iso3"].dropna().astype(str))
    if "SUN" in have:
        have |= {"RUS", "UKR", "BLR"}
    if "CZE" in have:
        have.add("SVK")
    return sorted(c for c in have if c in data)


def main():
    import plotly.graph_objects as go   # imported here so prepare() can be tested without plotly

    data, mvals, yvals = prepare()
    import plotly.colors as pc
    fig = go.Figure()
    for sp in build_traces(data, mvals):
        m = METRICS[sp["mi"]]
        common = dict(locations=sp["isos"], z=sp["z"], locationmode="ISO-3", text=sp["text"],
                      hovertemplate="%{text}<extra></extra>", marker_line_width=0.3, visible=(sp["mi"] == 0))
        if sp["kind"] == "fresh":
            cb = dict(title=m["label"], len=0.6)
            if m.get("log"):
                tv, tt = m.get("ticks", [[-1, 0, 1, 2, 3], ["$0.1bn", "$1bn", "$10bn", "$100bn", "$1tn"]])
                cb.update(tickvals=tv, ticktext=tt)
            fig.add_trace(go.Choropleth(colorscale=m["scale"], zmin=m["zmin"], zmax=m["zmax"], colorbar=cb, **common))
        else:
            col = NODATA_COLOR if sp["kind"] == "nodata" else STALE_COLOR
            fig.add_trace(go.Choropleth(colorscale=[[0, col], [1, col]], showscale=False, **common))
    fig.add_trace(go.Choropleth(locations=[], z=[], locationmode="ISO-3", text=[], hovertemplate="%{text}<extra></extra>",
                                colorscale="Viridis", marker_line_width=0.3, visible=False,
                                colorbar=dict(title="custom", len=0.6)))
    fig.add_trace(go.Choropleth(locations=[], z=[], locationmode="ISO-3", text=[], hovertemplate="%{text}<extra></extra>",
                                colorscale="Viridis", marker_line_width=0.3, visible=False,
                                colorbar=dict(title="year", len=0.6)))   # single-year trace (index NT+1)
    fig.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=620,
                      geo=dict(showframe=False, showcoastlines=False, projection_type="natural earth",
                               landcolor="#eeeeee", bgcolor="rgba(0,0,0,0)"))
    yrs = [y for kv in yvals.values() for ys in kv.values() for y in ys]
    ymin, ymax = (min(yrs), max(yrs)) if yrs else (YEAR_MIN, 2025)
    div = fig.to_html(full_html=False, include_plotlyjs=True, div_id="map", post_script=POST)
    incomes = sorted({d["income"] for d in data.values()} | {""})
    page = (PAGE.replace("__FIG__", div).replace("__STALE__", str(STALE_BEFORE)).replace("__SELCSS__", SELECTOR_CSS)
            .replace("__METRICS__", json.dumps([{"key": m["key"], "label": m["label"], "title": m["title"], "kind": m["kind"], "group": m["group"],
                                                 "unit": {"pct": "%", "usd": "US$ bn", "x": "x", "dollar": "US$", "mn": "mn", "flag": ""}[m["kind"]],
                                                 "cat": next(t for t, _ in GROUPS if t.startswith(m["group"])),
                                                 "ticks": m.get("ticks", [[-1, 0, 1, 2, 3], ["$0.1bn", "$1bn", "$10bn", "$100bn", "$1tn"]]),
                                                 "log": bool(m.get("log")), "zmin": m["zmin"], "zmax": m["zmax"],
                                                 "cs": [[float(a), b] for a, b in pc.get_colorscale(m["scale"])],
                                                 "srcs": [LABEL.get(c, c) for c in m["cands"]]} for m in METRICS]))
            .replace("__YV__", json.dumps(yvals, separators=(",", ":")))
            .replace("__YMIN__", str(ymin)).replace("__YMAX__", str(ymax))
            .replace("__MVX__", json.dumps({m["key"]: {i: r["short"] for i, r in mvals[m["key"]].items()} for m in METRICS}, ensure_ascii=False))
            .replace("__MV__", json.dumps({m["key"]: {i: [r["v"] / 1e9 if m["kind"] == "usd" else r["v"], r["year"], r["stale"]]
                                                      for i, r in mvals[m["key"]].items()} for m in METRICS}))
            .replace("__WW2ISO__", json.dumps(ww2_isos(data)))
            .replace("__LBL__", json.dumps(LABEL, ensure_ascii=False))
            .replace("__RT__", json.dumps({m["group"]: {inc: reason(inc, m["group"]) for inc in incomes} for m in METRICS}, ensure_ascii=False))
            .replace("__SOURCES__", json.dumps(CITES))
            .replace("__DATA__", json.dumps({k: {"name": v["name"], "income": v["income"], "cg": v["cg"], "groups": v["groups"]} for k, v in data.items()}))
            .replace("__CORE__", core_js(TR_DEBT, iso_codes=set(data))))
    site = FOLDER / "site"; site.mkdir(exist_ok=True)
    out = site / "debt_map.html"
    out.write_text(page, encoding="utf-8")
    import webbrowser
    top = build_site(FOLDER)
    webbrowser.open(top.as_uri())
    n = {m["key"]: len(mvals[m["key"]]) for m in METRICS}
    print(f"Wrote {out}\nCountries with data per metric: {n}")


if __name__ == "__main__":
    main()
