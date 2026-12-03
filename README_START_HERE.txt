FULL ATLAS - how to run (Mac, IDLE)

1. ONE-TIME SETUP (Terminal):
      pip3 install pandas plotly openpyxl scipy xlsxwriter
2. Unzip everything into ONE folder (e.g. Desktop/atlas). Do not split the files up.
3. Open run_all.py in IDLE and press F5.
   It builds the four maps (about 1-2 minutes; the debt map loads a big workbook) and opens site/index.html in your browser.
   Tabs: Sovereign debt | WWII: who paid for Germany's war | Wars: who could afford them | Country-risk scorecard. Language menu top right (EN/PT/ES/EU).
   If a script fails it prints FAILED and the others still build; send me that message.

DATA YOU MUST DOWNLOAD: none. Everything is already inside sovereign_debt_database.xlsx
  (IMF WEO and Global Debt Database, World Bank IDS/WDI and QEDS, BIS policy rates, Jorda-Schularick-Taylor R6, Paying for Hitler's War tables, war financing tables).

OPTIONAL DATA (adds layers; see README_allianz.md for the first):
  a) Allianz Trade country risk ratings - download the PDF yourself (personal use only), then:
        python3 -I load_allianz.py . allianz_q3_2026.txt "Q3 2026 (September 2026)" 2026-11-29
     (it writes the ratings straight into sovereign_debt_database.xlsx; make a backup copy of the xlsx first), then run run_all.py again.
  b) Correlates of War inter-state war data (verifies war dates and participants): https://correlatesofwar.org/data-sets/COW-war (download "Inter-State War Data"). Not wired in yet.
  c) Books (Broadberry & Harrison ch. tables, Seligman 1919) to replace the secondhand WWI tax shares: when you are back at the books.

PUBLIC REPO (since 2026-12-02): https://github.com/GronkGeopolitics87/sovereign-risk-atlas
  Several data licences are still unconfirmed; README.md lists each source's status from the workbook's sources sheet.
  ALLIANZ WARNING: load_allianz.py writes the ratings INTO sovereign_debt_database.xlsx, and that workbook is pushed to the
  public repo. Allianz ratings are personal use only, so never commit or push the workbook after loading them
  (work on a separate copy instead), and keep INCLUDE_ALLIANZ = False in scorecard_map.py for anything you share.
Stalingrad airlift map is its own project and repo: ~/stalingrad-airlift, https://github.com/GronkGeopolitics87/stalingrad-airlift
