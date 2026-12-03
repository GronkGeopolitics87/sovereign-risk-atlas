FULL ATLAS - how to run (Mac, IDLE)

1. ONE-TIME SETUP (Terminal):
      pip3 install pandas plotly openpyxl scipy xlsxwriter
2. Unzip everything into ONE folder (e.g. Desktop/atlas). Do not split the files up.
3. Open run_all.py in IDLE and press F5.
   It builds the four maps (about 1-2 minutes; the debt map loads a big workbook) and opens site/index.html in your browser.
   Tabs: Sovereign debt | WWII: who paid for Germany's war | Wars: who could afford them | Country-risk scorecard. Language menu top right (EN/PT/ES).
   If a script fails it prints FAILED and the others still build; send me that message.

DATA YOU MUST DOWNLOAD: none. Everything is already inside sovereign_debt_database.xlsx
  (IMF WEO and Global Debt Database, World Bank IDS/WDI and QEDS, BIS policy rates, Jorda-Schularick-Taylor R6, Paying for Hitler's War tables, war financing tables).

OPTIONAL DATA (adds layers; see README_allianz.md for the first):
  a) Allianz Trade country risk ratings - download the PDF yourself (personal use only), then:
        python3 -I load_allianz.py . allianz_q3_2026.txt "Q3 2026 (September 2026)" 2026-11-29
     (it writes the ratings straight into sovereign_debt_database.xlsx; make a backup copy of the xlsx first), then run run_all.py again.
  b) Correlates of War inter-state war data (verifies war dates and participants): https://correlatesofwar.org/data-sets/COW-war (download "Inter-State War Data"). Not wired in yet.
  c) Books (Broadberry & Harrison ch. tables, Seligman 1919) to replace the secondhand WWI tax shares: when you are back at the books.

NOT PUBLISHED: licenses are unconfirmed (the Allianz ratings are personal use only). Keep the site folder on your machine; set INCLUDE_ALLIANZ = False in scorecard_map.py before sharing.
Stalingrad airlift map is a separate script set (airlift_lesson*.py, in the Project) and is not part of run_all.py yet.
