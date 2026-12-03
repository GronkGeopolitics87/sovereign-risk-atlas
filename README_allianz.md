# Allianz Trade country risk ratings: how they are integrated

**What it is.** Allianz Trade (Euler Hermes) Economic Research rates the risk that companies in a country will not pay. Two parts:
Country Grade (medium term, AA lowest risk, then A, BB, B, C, D highest) combines macroeconomic, structural business environment and political scores;
Country Risk Level (short term, 1 Low, 2 Medium, 3 Sensitive, 4 High) combines a financing-flows indicator and a commercial-risk indicator.
Methodology: https://www.allianz-trade.com/content/dam/onemarketing/aztrade/allianz-trade_com/en_gl/erd/map/country-map/countryriskmethodology2025.pdf
Updated quarterly; the list is a PDF ("Country Risk Ratings", Q3 2026 at last check) on https://www.allianz-trade.com/en_global/economic-research/country-reports.html

**LICENSE NOTE.** The PDF is blocked to automated download (robots.txt), and Allianz Trade's legal page (https://www.allianz-trade.com/en_global/legal.html)
limits copying and distribution of site content to personal use without prior written consent, naming author and source. So: no ratings are bundled here;
you download the PDF yourself; the ratings stay in your private workbook; set `INCLUDE_ALLIANZ = False` in scorecard_map.py before publishing anything.
To publish with the ratings, ask Allianz Trade Economic Research for written permission (their contact is on the country-risk page).

**Steps (about 5 minutes).**
1. Download "Country Risk Ratings" (latest quarter) from the page above. Open the PDF, select all, copy, paste into `allianz_q3_2026.txt`.
2. `python3 -I load_allianz.py . allianz_q3_2026.txt "Q3 2026 (September 2026)" 2026-11-29`  - it prints any country names it could not match; add them to ALIAS in the script.
3. `python3 -I build_workbook.py .`  (adds the ALLIANZ sheet; the other maps ignore it)
4. Run scorecard_map.py (F5).

**What you get in the scorecard.** Two new map views (Allianz grade, Allianz level); an Allianz block in each country panel; on the home panel a comparison:
Spearman rank correlation between your score and Allianz's grade and level, and the countries where the two disagree most in each direction.
Differences are expected: Allianz rates non-payment risk of companies including business environment and politics; the scorecard rates fiscal and external vulnerability.
Allianz publishes no free history, so it cannot be added to the back-test; the ratings are one snapshot, compared with the latest scorecard year.
