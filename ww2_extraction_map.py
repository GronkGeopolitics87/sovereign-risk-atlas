"""
ww2_extraction_map.py - interactive map of what Nazi Germany took from Europe, 1939-45.
Reads ONE file: the master workbook  sovereign_debt_database.xlsx  (sheets BOOK_map, BOOK_raw, sources, countries).
Data: Scherner and White (eds.), Paying for Hitler's War (Cambridge UP, 2016); every number carries page, table,
the book's source note and the underlying source.

Writes site/ww2_extraction_map.html next to the workbook (the tab "WWII: Who Paid for Germany's War").
Setup (once, in Terminal):   pip3 install pandas plotly openpyxl
Run:                         open in IDLE and press F5
Map features: metric dropdown, year slider, click panel (occupation cost, financing mix of taxes/debt/money,
clearing, forced labor, every other number we extracted), MLA footnote popups, coverage matrix.
"""
import json
import re
import sys
from pathlib import Path

import pandas as pd

from i18n import core_js, SELECTOR_CSS     # language toggle (i18n.py, i18n_names.py, i18n_ww2.py must sit next to this script)
from i18n_ww2 import ALL as TR_WW2

WORKBOOK = "sovereign_debt_database.xlsx"
FOLDER_OVERRIDE = None   # e.g. FOLDER_OVERRIDE = r"/Users/yourname/Desktop"


def find_folder():
    home = Path.home()
    here = Path(__file__).resolve().parent if "__file__" in globals() else Path(".")
    cands = ([Path(sys.argv[1])] if len(sys.argv) > 1 else []) + [
        here, Path.cwd(), home / "Desktop", home / "OneDrive" / "Desktop", home / "Documents", home / "Downloads"]
    for base in (home / "Desktop", home / "OneDrive" / "Desktop"):
        if base.is_dir():
            cands += [p for p in base.iterdir() if p.is_dir()]
    for c in cands:
        if (c / WORKBOOK).exists():
            return c
    raise SystemExit("Could not find " + WORKBOOK + ". Put it on your Desktop or set FOLDER_OVERRIDE near the top of this script.")


# ----------------------------------------------------------------------------------------------
# what the map shows
# ----------------------------------------------------------------------------------------------
# key, label, indicator in BOOK_map, has a year?, colour scale (plotly name), zmin, zmax, unit, how to read it
METRICS = [
    ("occ", "Occupation costs, % of GDP (strict: only countries where the book gives costs and GDP)", "occ_cost_pct_gdp", True,
     "YlOrRd", 0, 60, "% of GDP", "France: printed by White. Norway: computed by us (German withdrawals on the occupation account / Vogt GDP)."),
    ("pay", "Payments to Germany, % of GDP (broad: bases differ by country, see hover)", "payments_pct_gdp", True,
     "YlOrRd", 0, 60, "% of GDP", "Mixed bases: France and Norway occupation costs; Belgium occupation PLUS clearing; Netherlands all real payments (1940 and 1943 only); Denmark 1940-45 average."),
    ("money", "Share of occupation costs paid for by money creation", "fin_money_pct", True,
     "Reds", 0, 60, "% of occupation costs", "France only (White, Table 2). The other countries' financing mixes are not tabulated in the book."),
    ("labor", "Forced labor in Germany: civilian deportees + POWs, % of prewar labor force", "forced_labor_pct_lf", False,
     "Purples", 0, 20, "% of prewar labor force", "Custodis, Table 10 (aggregate 1942-44). France, Belgium, Netherlands only."),
    ("pow", "Peak POW employment in Germany, % of prewar labor force", "pow_peak_pct_lf", False,
     "Purples", 0, 8, "% of prewar labor force", "Custodis, Table 13."),
    ("cov", "Data coverage: how many book series we hold per country", "__coverage__", False,
     "Blues", 0, 150, "series", "Counts every extracted variable. Shows where the book is rich (Bulgaria, Sweden, Finland) and thin."),
]

SECTIONS = ["Occupation costs and extraction", "Financing: taxes, debt, money", "Clearing, trade and payments",
            "Forced labor, POWs and people", "Economy, prices and output", "Other"]


def section_of(label):
    s = label.lower()
    if re.search(r"deport|labor|labour|worker|pow\b|prisoner|forced|jews|camp|employ|workforce|personnel|battle death|mortality|conscript", s):
        return 3
    if re.search(r"clearing|trade|export|import|exchange|balance of payments|reichsmark|\brm\b|foreign exchange|devaluation|free account", s):
        return 2
    if re.search(r"financed|tax|debt|money|banknote|circulation|deficit|bond|loan|budget|bank|credit|inflation", s):
        return 1
    if re.search(r"occupation|tribute|contribution|payments to german|withdraw|extraction|wehrmacht|requisition|loot|reparation|profit|plunder|evacuat|shipped|expenditure", s):
        return 0
    if re.search(r"gdp|national income|gnp|price|wage|production|index|unemployment|consumption|cost of living|output|capital formation|industr|steel|iron|coal", s):
        return 4
    return 5


ALIAS = {  # modern map shape -> where the book's data sits
    "RUS": "SUN", "UKR": "SUN", "BLR": "SUN", "SVK": "CZE",
}
EXTRA_FOR = {"DEU": ["OCC_EUROPE", "OCC_WEST", "ALL", "ALL_OCC", "GBR_USA"]}   # aggregates shown in Germany's panel
BOOKSHORT = "Paying for Hitler's War: The Consequences of Nazi Hegemony for Europe, edited by Jonas Scherner and Eugene N. White, Cambridge UP, 2016"


def fmt(v, unit=""):
    if v is None or (isinstance(v, float) and v != v):
        return "n.a."
    a = abs(v)
    if a >= 1000 or float(v).is_integer():
        return f"{v:,.0f}"
    return f"{v:,.2f}".rstrip("0").rstrip(".") if a < 10 else f"{v:,.1f}"


def parse_src(name):
    """'Au, "Title," printed pp. 1-2'  ->  (author, title, pages)"""
    m = re.match(r'^(.*?),\s*"(.*?),?"\s*,?\s*printed pp\.\s*(.*)$', str(name))
    return (m.group(1), m.group(2), m.group(3)) if m else (str(name), "", "")


def prepare(folder):
    sh = pd.read_excel(folder / WORKBOOK, sheet_name=["BOOK_raw", "BOOK_map", "sources", "countries"])
    raw, mp, src, cty = sh["BOOK_raw"], sh["BOOK_map"], sh["sources"], sh["countries"]
    names = dict(zip(cty["Country Code"], cty["TableName"]))
    names.update({"SUN": "Soviet Union", "OCC_EUROPE": "Occupied Europe (aggregate)", "OCC_WEST": "Occupied West (aggregate)",
                  "ALL": "All countries", "ALL_OCC": "All occupied countries", "GBR_USA": "UK and USA"})
    names["CZE"] = "Czechia"; names["RUS"] = "Russia"; names["UKR"] = "Ukraine"; names["BLR"] = "Belarus"; names["SVK"] = "Slovakia"
    # the book treats these under another entity; the map shows a note after the name
    note = {"CZE": "Czechoslovakia in the book", "SVK": "Czechoslovakia in the book", "RUS": "USSR in the book", "UKR": "USSR in the book", "BLR": "USSR in the book"}
    bsrc = src[src["source_id"].str.startswith("BOOK_PFHW_")].set_index("source_id")
    srcinfo = {sid: parse_src(r["indicator_name"]) for sid, r in bsrc.iterrows()}

    # ---- merge [low]/[high] rows into ranges, one record per (iso, table, variable, period)
    raw = raw.copy()
    raw["rng"] = raw["variable_label"].str.extract(r"\[(low|high)\]$")[0]
    raw["base"] = raw["variable_label"].str.replace(r"\s*\[(low|high)\]$", "", regex=True)
    cites, cite_ix = [], {}

    def cite_of(r):
        key = (r["source_id"], r["page"], r["table_or_figure"], str(r["book_source_note"]), str(r["underlying_source"]))
        if key not in cite_ix:
            au, ti, pp = srcinfo.get(r["source_id"], ("", "", ""))
            pg = f"p. {int(r['page'])}" if pd.notna(r["page"]) else ""
            cites.append({"mla": f'{au}. "{ti}." {BOOKSHORT}, {pg}.', "table": str(r["table_or_figure"]),
                          "book": "" if str(r["book_source_note"]) == "nan" else str(r["book_source_note"]),
                          "und": "" if str(r["underlying_source"]) == "nan" else str(r["underlying_source"]),
                          "conf": str(r["confidence"]), "page": pg})
            cite_ix[key] = len(cites) - 1
        return cite_ix[key]

    data, cover = {}, {}
    for (iso, tb, base, unit), g in raw.groupby(["iso3", "table_or_figure", "base", "unit"], dropna=False, sort=False):
        pts = []
        for per, h in g.groupby("period", sort=False):
            lo, hi = h[h.rng == "low"], h[h.rng == "high"]
            if len(lo) and len(hi):
                disp = f"{fmt(lo.value.iloc[0])} to {fmt(hi.value.iloc[0])}"
                yr = lo.year.iloc[0]
            else:
                x = h.iloc[0]
                disp = fmt(x["value"]) if pd.notna(x["value"]) else (str(x["as_printed"]) if pd.notna(x["as_printed"]) else "n.a.")
                yr = x["year"]
            pts.append((float(yr) if pd.notna(yr) else 0.0, str(per), disp))
        pts.sort()
        first = g.iloc[0]
        rec = {"label": str(base), "unit": "" if pd.isna(unit) else str(unit), "table": str(tb), "pts": [[p, d] for _, p, d in pts],
               "cite": cite_of(first), "conf": str(first["confidence"]),
               "basis": "" if pd.isna(first["basis"]) else str(first["basis"]), "note": "" if pd.isna(first["note"]) else str(first["note"])}
        d = data.setdefault(iso, [[] for _ in SECTIONS])
        d[section_of(str(base))].append(rec)
        cover.setdefault(iso, [0] * len(SECTIONS))[section_of(str(base))] += 1

    # ---- metrics
    mv = {}
    for key, label, ind, hasyr, cs, zmin, zmax, unit, how in METRICS:
        if ind == "__coverage__":
            m = {iso: {"": [sum(c), "", "", 0, 0]} for iso, c in cover.items()}
        else:
            m = {}
            for _, r in mp[mp["indicator"] == ind].iterrows():
                y = "" if pd.isna(r["year"]) or str(r["year"]) == "" else str(int(float(r["year"])))
                c = cite_of(r.rename({"table_or_figure": "table_or_figure"}).to_dict() | {"book_source_note": r["book_source_note"]})
                m.setdefault(r["iso3"], {})[y] = [float(r["value"]), str(r["basis"]), c,
                                                    1 if r["confidence"] == "derived" else 0, 1 if r["is_period_average"] else 0]
        mv[key] = m
    fin = {}
    for iso in ("FRA",):
        rows = mp[(mp.iso3 == iso) & mp.indicator.isin(["fin_tax_pct", "fin_debt_pct", "fin_money_pct"])]
        yrs = sorted(set(int(y) for y in rows.year))
        piv = {y: {r.indicator: float(r.value) for r in rows[rows.year == y].itertuples()} for y in yrs}
        cc = cite_of(rows.iloc[0].to_dict()) if len(rows) else None
        fin[iso] = {"years": yrs, "tax": [piv[y].get("fin_tax_pct") for y in yrs], "debt": [piv[y].get("fin_debt_pct") for y in yrs],
                    "money": [piv[y].get("fin_money_pct") for y in yrs], "cite": cc}
    return dict(data=data, cover=cover, mv=mv, fin=fin, cites=cites, names=names, note=note)


# ----------------------------------------------------------------------------------------------
PAGE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>WWII: Who Paid for Germany's War</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:#14202e;background:#fff}
#top{display:flex;flex-wrap:wrap;gap:10px;align-items:center;padding:8px 12px;background:#f3f5f8;border-bottom:1px solid #d8dee6}
#top select{font-size:13px;padding:5px;max-width:520px}
#top label{font-size:12px;color:#445}
__SELCSS__
#yr{width:260px}#yv{font-weight:700;min-width:44px;display:inline-block}
button.b{border:1px solid #9aa7b6;background:#fff;border-radius:5px;padding:5px 10px;font-size:12px;cursor:pointer}
#how{font-size:12px;color:#445;padding:4px 12px;background:#fbfcfd;border-bottom:1px solid #eee}
#wrap{display:flex;height:calc(100vh - 100px);min-height:520px}
#mapbox{flex:1;min-width:0}
#panel{width:430px;max-width:44vw;overflow:auto;border-left:1px solid #d8dee6;padding:10px 14px;font-size:13px;line-height:1.4}
#panel h3{margin:0 0 2px;font-size:17px}
#panel h4{margin:12px 0 4px;font-size:13px;border-bottom:1px solid #e3e8ee;padding-bottom:2px}
#panel table{border-collapse:collapse;width:100%;font-size:12px;margin:2px 0 6px}
#panel td{padding:2px 4px;border-bottom:1px dotted #e3e8ee;vertical-align:top}
#panel td.v{text-align:right;white-space:nowrap}
.muted{color:#6b7785}.warn{color:#9a5b00}
.fn{color:#1a5fb4;cursor:pointer;font-size:10px;vertical-align:super;margin-left:2px}
details{margin:3px 0}summary{cursor:pointer;font-weight:600;font-size:12.5px}
.bar{display:flex;height:22px;border-radius:3px;overflow:hidden;margin:2px 0}
.bar div{color:#fff;font-size:11px;text-align:center;line-height:22px;overflow:hidden}
.lg{display:inline-block;width:10px;height:10px;margin:0 3px 0 8px;vertical-align:middle}
#pop{position:fixed;display:none;z-index:50;background:#fff;border:1px solid #6b7785;border-radius:6px;padding:10px 12px;max-width:430px;font-size:12px;box-shadow:0 4px 18px rgba(0,0,0,.25)}
#pop b{display:block;margin-bottom:3px}
#cov{position:fixed;display:none;z-index:40;left:5%;top:8%;width:90%;max-height:80%;overflow:auto;background:#fff;border:1px solid #6b7785;border-radius:8px;padding:14px;box-shadow:0 6px 24px rgba(0,0,0,.3)}
#cov table{border-collapse:collapse;font-size:12px}#cov td,#cov th{border:1px solid #dde3ea;padding:3px 7px;text-align:right}#cov th{background:#f3f5f8}#cov td:first-child,#cov th:first-child{text-align:left}
</style></head><body>
<div id="top">
 <label><span data-t>Show</span> <select id="metric"></select></label>
 <label><span data-t>Year</span> <input id="yr" type="range"><span id="yv"></span></label>
 <button class="b" id="covbtn" data-t>What do we have for which country?</button>
 <button class="b" id="scope" data-t>Zoom: Europe / World</button>
 <button class="b" id="play"></button>
 <input id="q" list="clist" size="18" style="padding:4px 8px;border:1px solid #9aa7b6;border-radius:5px"><datalist id="clist"></datalist>
 <button class="b" id="csv" data-t>Download CSV</button>
 <span id="langslot"></span>
</div>
<div id="how"></div>
<div id="wrap"><div id="mapbox">__FIG__</div><div id="panel"></div></div>
<div id="pop"></div><div id="cov"></div>
<script>
var METRICS=__METRICS__, MV=__MV__, DATA=__DATA__, COVER=__COVER__, FIN=__FIN__, CITES=__CITES__, NAMES=__NAMES__, SECTIONS=__SECTIONS__, ALIAS=__ALIAS__, EXTRA=__EXTRA__, NOTE=__NOTE__, LASTISO=null;
__CORE__
var YMIN=1939, YMAX=1945;
function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}
function key(iso){return ALIAS[iso]||iso;}
function nf(v){ if(v===null||v===undefined||isNaN(v)) return T('n.a.'); var a=Math.abs(v); return (a>=1000||v%1===0)?Math.round(v).toLocaleString(LOC()):v.toLocaleString(LOC(),{maximumFractionDigits:(a<10?2:1)}); }
function nm(iso){ var n=cname(iso,NAMES[iso]), t=NOTE[iso]; return t ? n+' ('+T(t)+')' : n; }
function locNum(s){   // numbers printed in English style inside the book's series ('1,234.5') -> current language
  if(LANG==='en') return String(s);
  return String(s).replace(/\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d+/g,function(x){ var t=x.replace(/,/g,'#').replace(/\./g,LANG==='pt'?',':',').replace(/#/g,LANG==='pt'?'.':' '); return t; }).replace(/ to /g, T(' to ')); }
function basisText(v){ return T(v[1])+(v[3]?' '+T('[computed by us]'):'')+(v[4]?' '+T('[period average]'):''); }
function curMetric(){return METRICS[document.getElementById('metric').selectedIndex];}
function curYear(){return String(document.getElementById('yr').value);}
function haveData(iso){var k=key(iso);return !!(DATA[k]||MV.cov[k]);}
function fnLink(i){return '<span class="fn" onclick="showCite('+i+',event)">['+(i+1)+']</span>';}
function showCite(i,ev){var c=CITES[i],p=document.getElementById('pop');
  p.innerHTML='<b>'+esc(TF('Footnote {n}',{n:i+1}))+'</b>'+esc(c.mla)+'<br><i>'+esc(c.table)+(c.page?' ('+esc(c.page)+')':'')+'</i>'+
   (c.book?'<br><b style="display:inline;margin-top:6px">'+esc(T('Book\'s source note:'))+'</b> '+esc(c.book):'')+
   (c.und?'<br><b style="display:inline">'+esc(T('Underlying source:'))+'</b> '+esc(c.und):'')+'<br><span class="muted">'+esc(T('Transcription confidence:'))+' '+esc(T(c.conf))+'</span>'+
   '<br><a href="#" onclick="document.getElementById(\'pop\').style.display=\'none\';return false">'+esc(T('close'))+'</a>';
  p.style.display='block'; p.style.left=Math.min(ev.clientX+8,window.innerWidth-450)+'px'; p.style.top=Math.min(ev.clientY+8,window.innerHeight-220)+'px'; ev.stopPropagation();}
document.addEventListener('click',function(e){var p=document.getElementById('pop'); if(p && !p.contains(e.target) && !e.target.classList.contains('fn')) p.style.display='none';});

// ---- values for the map at the chosen metric/year
function mapValues(){
  var m=curMetric(), y=m.hasyear?curYear():'', out={locs:[],z:[],text:[],base:[]};
  var all=Object.keys(NAMES);
  all.forEach(function(iso){
    if(['OCC_EUROPE','OCC_WEST','ALL','ALL_OCC','GBR_USA','SUN'].indexOf(iso)>=0) return;
    var k=key(iso), rec=(MV[m.key]||{})[k]; var v=rec?rec[y]:null;
    if(v!==undefined && v!==null){ out.locs.push(iso); out.z.push(v[0]);
      out.text.push('<b>'+esc(nm(iso))+'</b><br>'+(m.hasyear?y+': ':'')+nf(v[0])+' '+esc(T(m.unit))+'<br><i>'+esc(basisText(v))+'</i>'); }
    else if(haveData(iso)){ out.base.push(iso); }
  });
  return out;
}
function draw(){
  var m=curMetric(), v=mapValues(), gd=document.getElementById('map');
  var baseText=v.base.map(function(i){return '<b>'+esc(nm(i))+'</b><br>'+esc(T('book data exists, but not for this metric/year'));});
  Plotly.restyle(gd,{locations:[v.base],z:[v.base.map(function(){return 0;})],text:[baseText]},[0]);
  Plotly.restyle(gd,{locations:[v.locs],z:[v.z],text:[v.text],colorscale:[m.cs],zmin:[m.zmin],zmax:[m.zmax],'colorbar.title.text':T(m.unit)},[1]);
  document.getElementById('how').innerHTML='<b>'+esc(T('How to read:'))+'</b> '+esc(T(m.how))+(m.hasyear?'':esc(T(' (one value per country, no year)')));
  document.getElementById('yv').textContent=m.hasyear?curYear():'-';
  document.getElementById('yr').disabled=!m.hasyear;
}

// ---- click panel
function varTable(list){
  var h='<table>';
  list.forEach(function(r){
    var pts=r.pts.map(function(p){return '<span class="muted">'+esc(p[0])+'</span> '+esc(locNum(p[1]));}).join('; ');
    h+='<tr><td>'+esc(r.label)+(r.conf==='low'?' <span class="warn" title="'+esc(T('low confidence transcription'))+'">?</span>':(r.conf==='medium'?' <span class="muted" title="'+esc(T('medium confidence'))+'">~</span>':''))+
       '<br><span class="muted">'+esc(r.unit)+'</span></td><td class="v">'+pts+fnLink(r.cite)+'</td></tr>';
  });
  return h+'</table>';
}
function finBlock(iso){
  var f=FIN[iso]; if(!f||!f.years.length) return '<p class="muted">'+esc(TF('The book does not tabulate how {name} financed its occupation costs between taxes, debt and money creation (only France has a year-by-year table). The sections below hold the closest numbers we have (money supply, public debt, bank balances).',{name:nm(iso)}))+'</p>';
  var h='<div class="muted">'+esc(T('Share of occupation costs financed by'))+' <span class="lg" style="background:#2b7a4b"></span>'+esc(T('taxes'))+'<span class="lg" style="background:#c0702d"></span>'+esc(T('debt'))+'<span class="lg" style="background:#a12d3a"></span>'+esc(T('money creation'))+fnLink(f.cite)+'</div>';
  f.years.forEach(function(y,i){
    h+='<div style="display:flex;align-items:center;gap:6px"><span style="width:34px">'+y+'</span><div class="bar" style="flex:1">'+
      '<div style="width:'+f.tax[i]+'%;background:#2b7a4b">'+f.tax[i]+'</div><div style="width:'+f.debt[i]+'%;background:#c0702d">'+f.debt[i]+'</div><div style="width:'+f.money[i]+'%;background:#a12d3a">'+f.money[i]+'</div></div></div>';
  });
  return h;
}
function panelHTML(iso){
  var k=key(iso), name=nm(iso); LASTISO=iso;
  var secs=DATA[k]; var h='<h3>'+esc(name)+'</h3>';
  var extra=[]; (EXTRA[iso]||[]).forEach(function(e){ if(DATA[e]) extra.push(e); });
  if(!secs && !extra.length){
    return h+'<p class="muted">'+esc(T('Nothing extracted from the book for this country yet. Chapters cover France, Belgium, the Netherlands, Italy (construction), Norway, Sweden, Denmark, Finland, Czechoslovakia, Bulgaria, the USSR/Ukraine and Poland, plus Germany-wide totals.'))+'</p>';
  }
  if(k!==iso) h+='<div class="muted">'+esc(TF('Shown for the book\'s entity: {name}',{name:nm(k)}))+'</div>';
  var m=curMetric(), rec=(MV[m.key]||{})[k];
  if(rec){ var y=m.hasyear?curYear():''; var v=rec[y]; if(v && v[2]!=='' && m.key!=='cov') h+='<p><b>'+esc(T(m.label).split(' (')[0])+'</b>'+(m.hasyear?' '+esc(TF('in {y}',{y:y})):'')+': <b>'+nf(v[0])+'</b> '+esc(T(m.unit))+fnLink(v[2])+'<br><span class="muted">'+esc(basisText(v))+'</span></p>'; }
  h+='<h4>'+esc(T('Financing mix: taxes, debt, money creation'))+'</h4>'+finBlock(k);
  var order=[0,1,2,3,4,5];
  order.forEach(function(si){
    var list=(secs&&secs[si])||[]; var ex=[]; extra.forEach(function(e){ if(DATA[e][si]) ex=ex.concat(DATA[e][si]); });
    if(!list.length && !ex.length) return;
    var n=list.length+ex.length; var open=(si===0||si===2||si===3)&&n<=14;
    h+='<details'+(open?' open':'')+'><summary>'+esc(T(SECTIONS[si]))+' ('+esc(TF('{n} series',{n:n}))+')</summary>'+(list.length?varTable(list):'')+(ex.length?'<div class="muted">'+esc(T('Totals for all occupied Europe / Germany:'))+'</div>'+varTable(ex):'')+'</details>';
  });
  h+='<p class="muted" style="font-size:11px">'+esc(T('Table titles, notes and source notes below are quoted from the book in English.'))+'</p>';
  h+='<p style="margin-top:10px"><button class="b" onclick="window.parent.postMessage({go:\'debt\',iso:\''+iso+'\'},\'*\')">'+esc(T('Open sovereign debt map'))+'</button> <span class="muted">'+esc(T('for this country\'s debt history'))+'</span></p>';
  return h;
}
function showPanel(iso){ document.getElementById('panel').innerHTML=panelHTML(iso); document.getElementById('panel').scrollTop=0; }

// ---- coverage matrix
function coverHTML(){
  var rows=Object.keys(COVER).sort(function(a,b){return COVER[b].reduce(function(x,y){return x+y;},0)-COVER[a].reduce(function(x,y){return x+y;},0);});
  var h='<b>'+esc(T('What we have, by country and theme'))+'</b> '+esc(T('(number of distinct series extracted from the book; a dash means none)'))+'<br><br><table><tr><th>'+esc(T('Country'))+'</th>';
  SECTIONS.forEach(function(s){h+='<th>'+esc(T(s))+'</th>';}); h+='<th>'+esc(T('Total'))+'</th></tr>';
  rows.forEach(function(iso){ var c=COVER[iso]; var t=c.reduce(function(x,y){return x+y;},0);
    h+='<tr><td>'+esc(nm(iso))+'</td>'+c.map(function(x){return '<td>'+(x||'-')+'</td>';}).join('')+'<td><b>'+t+'</b></td></tr>'; });
  return h+'</table><br><button class="b" onclick="document.getElementById(\'cov\').style.display=\'none\'">'+esc(T('close'))+'</button>';
}
document.getElementById('covbtn').onclick=function(){var c=document.getElementById('cov'); c.innerHTML=coverHTML(); c.style.display='block';};

// ---- setup
var sel=document.getElementById('metric');
function buildSel(){ var keep=sel.selectedIndex<0?0:sel.selectedIndex; sel.innerHTML=''; METRICS.forEach(function(m){var o=document.createElement('option'); o.textContent=T(m.label); sel.appendChild(o);}); sel.selectedIndex=keep; }
buildSel();
var yr=document.getElementById('yr'); yr.min=YMIN; yr.max=YMAX; yr.step=1; yr.value=1943;
sel.onchange=draw; yr.oninput=draw;
var world=false;
document.getElementById('scope').onclick=function(){ world=!world; Plotly.relayout(document.getElementById('map'),{'geo.scope':world?'world':'europe'}); };
var gd=document.getElementById('map');
gd.on('plotly_click',function(ev){ if(ev.points&&ev.points.length){ showPanel(ev.points[0].location); } });
function homeHTML(){ return '<h3>'+esc(T('Click a country'))+'</h3><p class="muted">'+esc(T('The map colours show the metric chosen above. Blue-grey countries have book data, just not for this metric or year. Grey countries have nothing from the book yet.\nThe panel lists everything extracted for the country, with a footnote on each line.'))+'</p>'; }
var ISOSKIP=['OCC_EUROPE','OCC_WEST','ALL','ALL_OCC','GBR_USA','SUN'], PLAY=null;
function labelPlay(){ document.getElementById('play').textContent = PLAY ? T('Pause') : T('Play'); }
function buildSearch(){
  var dl=document.getElementById('clist'); dl.innerHTML='';
  Object.keys(NAMES).forEach(function(i){ if(ISOSKIP.indexOf(i)>=0||!haveData(i)) return; var o=document.createElement('option'); o.value=cname(i,NAMES[i]); dl.appendChild(o); });
  document.getElementById('q').placeholder=T('Search a country');
}
document.getElementById('q').oninput=function(){
  var v=this.value.trim().toLowerCase(); if(!v) return;
  Object.keys(NAMES).forEach(function(i){ if(ISOSKIP.indexOf(i)>=0) return; if(i.toLowerCase()===v||NAMES[i].toLowerCase()===v||cname(i,NAMES[i]).toLowerCase()===v){ showPanel(i); } });
};
document.getElementById('play').onclick=function(){
  if(PLAY){ clearInterval(PLAY); PLAY=null; labelPlay(); return; }
  if(!curMetric().hasyear) return;
  var y=+curYear(); if(y>=YMAX){ y=YMIN; } yr.value=y; draw(); PLAY=setInterval(function(){ var n=+curYear()+1; if(n>YMAX||!curMetric().hasyear){ clearInterval(PLAY); PLAY=null; labelPlay(); return; } yr.value=n; draw(); },900); labelPlay();
};
document.getElementById('csv').onclick=function(){
  var m=curMetric(), v=mapValues(), y=m.hasyear?curYear():'', lines=['iso3,country,value,unit,year'];
  v.locs.forEach(function(iso,i){ lines.push([iso,'"'+NAMES[iso].replace(/"/g,'""')+'"',v.z[i],'"'+m.unit+'"',y].join(',')); });
  try{ var a=document.createElement('a'); a.href=URL.createObjectURL(new Blob([lines.join('\n')],{type:'text/csv'})); a.download='ww2_'+m.key+'_'+(y||'all')+'.csv'; document.body.appendChild(a); a.click(); document.body.removeChild(a); }catch(e){}
};
window.addEventListener('message',function(e){ if(e.data&&e.data.showIso){ showPanel(e.data.showIso); } });
window.onLang=function(){
  buildSearch(); labelPlay();
  document.title=T("WWII: Who Paid for Germany's War");
  buildSel(); draw();
  if(LASTISO){ showPanel(LASTISO); } else { document.getElementById('panel').innerHTML=homeHTML(); }
  var c=document.getElementById('cov'); if(c.style.display==='block'){ c.innerHTML=coverHTML(); }
  document.getElementById('pop').style.display='none';
};
if(document.readyState==='complete'){ initLang(); } else { window.addEventListener('load', initLang); }
</script></body></html>"""


def main():
    import plotly.graph_objects as go
    import plotly.colors as pc

    folder = Path(FOLDER_OVERRIDE) if FOLDER_OVERRIDE else find_folder()
    print("Reading data from:", folder)
    P = prepare(folder)
    fig = go.Figure()
    fig.add_trace(go.Choropleth(locations=[], z=[], locationmode="ISO-3", showscale=False, colorscale=[[0, "#c9d4e3"], [1, "#c9d4e3"]],
                                hovertemplate="%{text}<extra></extra>", text=[], marker_line_width=0.4))
    fig.add_trace(go.Choropleth(locations=[], z=[], locationmode="ISO-3", colorscale="YlOrRd", hovertemplate="%{text}<extra></extra>",
                                text=[], marker_line_width=0.4, colorbar=dict(title="", len=0.6)))
    fig.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=720,
                      geo=dict(scope="europe", showframe=False, showcoastlines=True, coastlinecolor="#99a", projection_type="natural earth",
                               landcolor="#eeeeee", bgcolor="rgba(0,0,0,0)", showcountries=True, countrycolor="#bbb"))
    div = fig.to_html(full_html=False, include_plotlyjs=True, div_id="map")
    metrics = [{"key": k, "label": l, "ind": i, "hasyear": h, "cs": [[float(a), b] for a, b in pc.get_colorscale(cs)],
                "zmin": zmin, "zmax": zmax, "unit": u, "how": how} for k, l, i, h, cs, zmin, zmax, u, how in METRICS]
    j = lambda o: json.dumps(o, separators=(",", ":"), ensure_ascii=False)
    page = (PAGE.replace("__FIG__", div).replace("__METRICS__", j(metrics)).replace("__MV__", j(P["mv"])).replace("__DATA__", j(P["data"]))
            .replace("__COVER__", j(P["cover"])).replace("__FIN__", j(P["fin"])).replace("__CITES__", j(P["cites"]))
            .replace("__NAMES__", j(P["names"])).replace("__SECTIONS__", j(SECTIONS)).replace("__ALIAS__", j(ALIAS)).replace("__EXTRA__", j(EXTRA_FOR)).replace("__NOTE__", j(P["note"]))
            .replace("__SELCSS__", SELECTOR_CSS).replace("__CORE__", core_js(TR_WW2, iso_codes=set(P["names"]))))
    site = folder / "site"; site.mkdir(exist_ok=True)
    out = site / "ww2_extraction_map.html"
    out.write_text(page, encoding="utf-8")
    try:
        from mapsite import build_site          # rewrites index.html (tabs) if mapsite.py sits next to this script
        import webbrowser
        webbrowser.open(build_site(folder).as_uri())
    except ImportError:
        import webbrowser
        webbrowser.open(out.as_uri())
    print("Wrote", out)


if __name__ == "__main__":
    main()
