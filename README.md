# Sovereign Risk Atlas

Four interactive maps, built in Python with plotly from one data workbook, with every number sourced:

| Tab | What it shows |
|---|---|
| Sovereign Debt Today and Since 1870 | Debt, reserves, interest rates and fundamentals for every country, with a year slider, a formula builder and the sources for each number |
| WWII: Who Paid for Germany's War | Occupation costs as a share of GDP, how they were financed, clearing balances and forced labour, 1939-45 |
| Wars: Who Could Afford Them | How the combatants of 1904-1950 financed their wars and what that did to public debt |
| Country-Risk Scorecard | Ten fiscal, external and price/credit indicators ranked across countries each year, with a back-test |

Languages: English, Português, Español, Euskara (menu at the top right).

## Run it

```bash
pip3 install pandas plotly openpyxl scipy xlsxwriter
python3 run_all.py
```

This builds `site/index.html` (about 20 seconds) and opens it in your browser. The built HTML files are not stored in this repo; they are rebuilt from the workbook each time.

## Files

- `sovereign_debt_database.xlsx`: the single data workbook. Every row carries its source; the `sources` sheet holds the citations and licence notes; the `conflicts` sheet lists where sources disagree (both values are kept, not resolved).
- `run_all.py`: builds all four maps and the tabbed site.
- `sovereign_debt_map.py`, `ww2_extraction_map.py`, `wars_map.py`, `scorecard_map.py`: one script per map.
- `i18n*.py`: page text in Portuguese, Spanish and Basque. Country names come from the Unicode CLDR via Babel.
- `conflict_test.py`, `conflict_results.json`: a one-off test of whether the scorecard flagged countries before a new armed conflict began (2000-2023). It downloads the UCDP/PRIO Armed Conflict Dataset on its first run; that file is not stored here. Result: no better than a coin flip (AUROC 0.50), while income per person alone scored 0.75.
- `load_allianz.py`, `README_allianz.md`: optional Allianz Trade country ratings. These are not included here (personal-use terms); see `README_allianz.md`.

## Data and licences

The licence status below is copied from the workbook's `sources` sheet. Several are **not yet confirmed for redistribution**. Rights stay with the publishers named; this repo claims no rights over their data.

| Source | Licence status recorded in the workbook |
|---|---|
| World Bank (WDI, IDS, QEDS) | CC BY 4.0 on the indicator pages; for some catalog items the exact licence is not confirmed |
| International Monetary Fund (WEO, Global Debt Database) | (c) IMF, terms of use at imf.org; not confirmed for redistribution |
| Bank for International Settlements (policy rates) | BIS terms allow reuse with the national source quoted; to be confirmed |
| Jorda-Schularick-Taylor Macrohistory Database (R6) | Stated as CC BY-NC-SA 4.0 on macrohistory.net; not yet verified |
| Scherner and White (eds.), *Paying for Hitler's War* (Cambridge UP, 2016) | (c) the authors and Cambridge UP; figures transcribed for research, with page and table cited; **not confirmed for redistribution** |
| Broadberry and Harrison (eds.), *The Economics of World War I* (Cambridge UP, 2005) | (c) the authors and Cambridge UP; figures cited with table and page; redistribution not confirmed |
| UCDP/PRIO Armed Conflict Dataset v26.1, Uppsala Conflict Data Program (used by `conflict_test.py` only, downloaded at run time) | CC BY 4.0, as stated on ucdp.uu.se/downloads; cite Davies, Pettersson and Öberg (2026), *Journal of Peace Research*, and Gleditsch et al. (2002), *Journal of Peace Research* 39(5) |
| Other sources (Correlates of War, 1914-1918-online, Hansard, FRUS, Wikipedia and others) | See the `sources` sheet, row by row |

If you hold rights in any of this data and want it changed or removed, please open an issue.

## Translations

The Portuguese, Spanish and Basque page text was machine-written (by Claude) and has not yet been reviewed by native speakers. Data publishers' own text (definitions, source notes, table titles) stays in English, because it is quoted.
