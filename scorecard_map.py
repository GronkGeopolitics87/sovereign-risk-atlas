"""
scorecard_map.py - country-risk scorecard with adjustable weights, a year slider, and a back-test.
Reads ONE file: the master workbook  sovereign_debt_database.xlsx  (observation sheets, sources, countries; JST rows for the back-test).
Writes site/scorecard_map.html next to the workbook (the tab "Country-Risk Scorecard").

Setup (once, in Terminal):   pip3 install pandas plotly openpyxl scipy
Run:                         open in IDLE and press F5

What the score is: for each year, each country is ranked (0 to 100) on ten indicators of fiscal, external and price/credit vulnerability,
where 100 means "more vulnerable than every other country with data that year". The score is the weighted average of the available
percentiles. It ranks countries against each other; it is NOT a probability of default, and it does not say a country is "high risk" in absolute terms.
The back-test (static, computed here) checks the same idea on 150 years of rich-country history and is deliberately unflattering: see the page.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from i18n import core_js, SELECTOR_CSS
from i18n_score import ALL as TR_SCORE

WORKBOOK = "sovereign_debt_database.xlsx"
FOLDER_OVERRIDE = None   # e.g. FOLDER_OVERRIDE = r"/Users/yourname/Desktop"
YR0, YR1 = 2000, 2024
# Allianz Trade ratings (sheet ALLIANZ, made by load_allianz.py from a file YOU downloaded). Allianz Trade's legal page limits copying to personal use
# without written consent, so set this to False before you publish or share the HTML (the maps then contain no Allianz data at all).
INCLUDE_ALLIANZ = True
MONTH = ["Jan.", "Feb.", "Mar.", "Apr.", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec."]
SKIP = {"README", "sources", "conflicts", "countries", "BOOK_raw", "BOOK_map", "WARS", "WAR_ROLES", "WAR_FISCAL", "WAR_FINANCING", "ALLIANZ"}

# key, label, indicator in the workbook, direction (+1 = higher is more vulnerable, -1 = lower is), group, unit, decimals
COMPS = [
    ("debt", "Government gross debt / GDP", "gov_gross_debt_pct_gdp", 1, 0, "% of GDP", 0),
    ("intrev", "Net interest / government revenue", "net_interest_to_revenue_derived", 1, 0, "% of revenue", 1),
    ("prim", "Primary balance / GDP (negative = deficit)", "gov_primary_balance_pct_gdp", -1, 0, "% of GDP", 1),
    ("ca", "Current account / GDP (negative = deficit)", "current_account_pct_gdp", -1, 1, "% of GDP", 1),
    ("res", "Reserves / GDP", "reserves_pct_gdp", -1, 1, "% of GDP", 1),
    ("resdebt", "Reserves / total external debt", "reserves_to_external_debt", -1, 1, "% of external debt", 0),
    ("extgni", "External debt / GNI", "external_debt_pct_gni", 1, 1, "% of GNI", 0),
    ("short", "Short-term share of external debt", "qeds_short_term_share_ext_debt", 1, 1, "% of external debt", 1),
    ("infl", "Inflation (average CPI)", "inflation_cpi_avg_pct", 1, 2, "% a year", 1),
    ("priv", "Private debt (loans and securities) / GDP", "gdd_private_debt_loans_sec_pct_gdp", 1, 2, "% of GDP", 0),
]
GROUPS = ["Fiscal", "External", "Prices and credit"]
PRESETS = {"equal": [1] * 10, "fiscal": [3, 3, 3, 1, 1, 1, 1, 1, 1, 1], "external": [1, 1, 1, 3, 3, 3, 3, 3, 1, 1], "prices": [1, 1, 1, 1, 1, 1, 1, 1, 4, 4]}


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


def mla_date(iso):
    try:
        y, m, d = str(iso)[:10].split("-")
        return f"{int(d)} {MONTH[int(m) - 1]} {y}"
    except Exception:
        return str(iso)


# ----------------------------------------------------------------------------------------------
# back-test on the JST history: did a high score predict a systemic banking crisis in the next two years?
# ----------------------------------------------------------------------------------------------
def _auc(score, y):
    from scipy.stats import rankdata
    m = ~np.isnan(score); s, yy = score[m], y[m]
    n1, n0 = int((yy == 1).sum()), int((yy == 0).sum())
    if n1 == 0 or n0 == 0: return np.nan
    return float((rankdata(s)[yy == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def backtest(jst, reps=300, seed=0):
    """jst: long table iso3, indicator, year, value (JST rows). Returns dict for the page."""
    J = jst.pivot_table(index=["iso3", "year"], columns="indicator", values="value").reset_index()
    J["balance"] = J["jst_revenue_pct_gdp"] - J["jst_expenditure_pct_gdp"]
    spec = [("Public debt / GDP", "jst_debt_gdp_pct", 1), ("Fiscal balance (revenue minus spending)", "balance", -1),
            ("Current account / GDP", "jst_current_account_pct_gdp", -1), ("Inflation", "jst_inflation_pct", 1)]
    P = []
    for i, (lab, col, sg) in enumerate(spec):
        J[f"p{i}"] = J.groupby("year")[col].transform(lambda x: (sg * x).rank(pct=True) * 100 if x.notna().sum() >= 6 else np.nan)
        P.append(f"p{i}")
    J["comp"] = J[P].mean(axis=1).where(J[P].notna().sum(axis=1) >= 3)
    J = J.sort_values(["iso3", "year"])
    g = J.groupby("iso3")["jst_banking_crisis"]
    f1, f2 = g.shift(-1), g.shift(-2)
    J["y"] = ((f1 == 1) | (f2 == 1)).astype(float)
    J.loc[f1.isna() & f2.isna(), "y"] = np.nan
    J = J[(J["jst_banking_crisis"] != 1) & J["y"].notna()].reset_index(drop=True)
    war = J["year"].between(1914, 1919) | J["year"].between(1939, 1947)
    rng = np.random.default_rng(seed)
    countries = J["iso3"].unique()
    idx_by = {c: np.where(J["iso3"].values == c)[0] for c in countries}

    def ci(col, mask):
        sub = J[mask]; s = sub[col].values.astype(float); y = sub["y"].values.astype(float); cs = sub["iso3"].values
        point = _auc(s, y); loc = {c: np.where(cs == c)[0] for c in np.unique(cs)}; keys = list(loc)
        bs = []
        for _ in range(reps):
            pick = rng.choice(len(keys), len(keys), replace=True)
            ix = np.concatenate([loc[keys[k]] for k in pick])
            a = _auc(s[ix], y[ix])
            if not np.isnan(a): bs.append(a)
        lo, hi = (np.percentile(bs, [2.5, 97.5]) if bs else (np.nan, np.nan))
        return point, float(lo), float(hi), int((y == 1).sum()), int((y == 0).sum())

    rows = []
    for i, (lab, col, sg) in enumerate(spec):
        a = ci(f"p{i}", np.ones(len(J), bool)); b = ci(f"p{i}", ~war.values)
        rows.append({"label": lab, "auc": a[0], "lo": a[1], "hi": a[2], "auc_x": b[0], "lo_x": b[1], "hi_x": b[2]})
    a = ci("comp", np.ones(len(J), bool)); b = ci("comp", ~war.values)
    comp = {"label": "Equal-weight composite of the four", "auc": a[0], "lo": a[1], "hi": a[2], "auc_x": b[0], "lo_x": b[1], "hi_x": b[2], "n1": a[3], "n0": a[4], "n1x": b[3], "n0x": b[4]}
    return {"rows": rows, "comp": comp, "y0": int(J["year"].min()), "y1": int(J["year"].max()), "countries": int(len(countries))}


def prepare(folder):
    sh = pd.read_excel(folder / WORKBOOK, sheet_name=None)
    cty, src = sh["countries"], sh["sources"]
    real = cty[cty["Region"].notna() & (cty["Region"].astype(str) != "")]
    isos = sorted(real["Country Code"]); names = dict(zip(cty["Country Code"], cty["TableName"]))
    obs = pd.concat([d for k, d in sh.items() if k not in SKIP], ignore_index=True)
    jst = obs[obs["source_id"].astype(str).str.startswith("JST_R6_")][["iso3", "indicator", "year", "value"]].copy()
    jst["year"] = jst["year"].astype(int)
    actual = obs[(obs["is_projection"].astype(str) != "True") & obs["iso3"].isin(isos) & obs["year"].between(YR0, YR1)]
    yrs = list(range(YR0, YR1 + 1))
    DATA, CITES, comps = {}, {}, []
    for key, label, ind, sg, grp, unit, dec in COMPS:
        d = actual[actual["indicator"] == ind].dropna(subset=["value"]).drop_duplicates(["iso3", "year"])
        by = {}
        for iso, g in d.groupby("iso3"):
            arr = [None] * len(yrs)
            for y, v in zip(g["year"], g["value"]): arr[int(y) - YR0] = round(float(v), 3)
            by[iso] = arr
        DATA[key] = by
        sids = list(d["source_id"].unique())[:1]
        sid = sids[0] if sids else ""
        if sid:
            m = src[src["source_id"] == sid]
            if len(m):
                s = m.iloc[0]
                CITES[sid] = {"pub": "This project" if "DERIVED" in sid else str(s.publisher), "title": str(s.indicator_name).replace("DERIVED: ", "Calculated by this project: "),
                              "container": "" if "DERIVED" in sid else str(s.dataset), "url": str(s.url) if str(s.url).startswith("http") else "",
                              "accessed": mla_date(s.retrieved), "vintage": str(s.vintage), "license": str(s.license), "defn": str(s.indicator_name)}
        comps.append({"key": key, "label": label, "dir": sg, "group": grp, "unit": unit, "dec": dec, "src": sid, "n": len(by)})
    alz, alzrev = {}, ""
    if INCLUDE_ALLIANZ and "ALLIANZ" in sh and len(sh["ALLIANZ"]):
        a = sh["ALLIANZ"]
        for r in a.itertuples():
            if r.iso3 in isos: alz[r.iso3] = [str(r.country_grade), int(r.grade_num), int(r.risk_level), str(r.risk_level_label)]
        alzrev = str(a["review"].iloc[0])
        m = src[src["source_id"] == "ALLIANZ_TRADE_CRR"]
        if len(m):
            s = m.iloc[0]
            CITES["ALLIANZ_TRADE_CRR"] = {"pub": "Allianz Trade", "title": "Country Risk Ratings", "container": "Allianz Trade Economic Research", "url": str(s.url), "accessed": mla_date(s.retrieved),
                                          "vintage": alzrev, "license": str(s.license), "defn": ""}
    bt = backtest(jst)
    return dict(alz=alz, alzrev=alzrev, comps=comps, yrs=yrs, data=DATA, cites=CITES, names=names, isos=isos, bt=bt)


# ----------------------------------------------------------------------------------------------
PAGE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Country-Risk Scorecard</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:#14202e;background:#fff}
#top{display:flex;flex-wrap:wrap;gap:10px;align-items:center;padding:8px 12px;background:#f3f5f8;border-bottom:1px solid #d8dee6}
#top select{font-size:13px;padding:5px;max-width:380px}
#top label{font-size:12px;color:#445}
__SELCSS__
#yr{width:230px}#yv{font-weight:700;min-width:40px;display:inline-block}
button.b{border:1px solid #9aa7b6;background:#fff;border-radius:5px;padding:5px 10px;font-size:12px;cursor:pointer}
#how{font-size:12px;color:#445;padding:4px 12px;background:#fbfcfd;border-bottom:1px solid #eee;min-height:18px}
#wrap{display:flex;height:calc(100vh - 100px);min-height:520px}
#side{width:250px;overflow:auto;border-right:1px solid #d8dee6;padding:8px 10px;font-size:12px;background:#fbfcfd}
#side h5{margin:10px 0 3px;font-size:12px;color:#14202e;border-bottom:1px solid #e3e8ee}
#side .w{display:flex;align-items:center;gap:6px;margin:2px 0}#side .w span.l{flex:1;line-height:1.2}#side .w input{width:70px}#side .w b{width:12px;text-align:right}
#mapbox{flex:1;min-width:0}
#panel{width:440px;max-width:44vw;overflow:auto;border-left:1px solid #d8dee6;padding:10px 14px;font-size:13px;line-height:1.4}
#panel h3{margin:0 0 2px;font-size:17px}
#panel h4{margin:12px 0 4px;font-size:13px;border-bottom:1px solid #e3e8ee;padding-bottom:2px}
#panel table{border-collapse:collapse;width:100%;font-size:12px;margin:2px 0 6px}
#panel td,#panel th{padding:2px 4px;border-bottom:1px dotted #e3e8ee;vertical-align:middle;font-weight:normal;text-align:left}
#panel th{color:#6b7785;font-size:11px}#panel td.v,#panel th.v{text-align:right;white-space:nowrap}
.muted{color:#6b7785}.warn{color:#9a5b00}.big{font-size:30px;font-weight:700;line-height:1}
.fn{color:#1a5fb4;cursor:pointer;font-size:10px;vertical-align:super;margin-left:2px}
.pb{display:inline-block;height:8px;background:#c0392b;border-radius:2px;vertical-align:middle}.pbg{display:inline-block;width:80px;height:8px;background:#eceff3;border-radius:2px;vertical-align:middle}
.rk{display:flex;align-items:center;gap:6px;font-size:12px;cursor:pointer;padding:1px 0}.rk:hover{background:#f3f5f8}.rk .nm{width:150px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}.rk .br{height:9px;background:#c0392b;border-radius:2px}
details{margin:3px 0}summary{cursor:pointer;font-weight:600;font-size:12.5px}
svg text{font-size:10px;fill:#556}
#pop{position:fixed;display:none;z-index:50;background:#fff;border:1px solid #6b7785;border-radius:6px;padding:10px 12px;max-width:430px;font-size:12px;box-shadow:0 4px 18px rgba(0,0,0,.25)}
#pop b{display:block;margin-bottom:3px}
</style></head><body>
<div id="top">
 <label><span data-t>Show</span> <select id="view"></select></label>
 <label><span data-t>Year</span> <input id="yr" type="range"><span id="yv"></span></label>
 <button class="b" id="play"></button>
 <input id="q" list="clist" size="18" style="padding:4px 8px;border:1px solid #9aa7b6;border-radius:5px"><datalist id="clist"></datalist>
 <button class="b" id="csv" data-t>Download CSV</button>
 <button class="b" id="link" data-t>Copy link</button>
 <span id="langslot"></span>
</div>
<div id="how"></div>
<div id="wrap"><div id="side"></div><div id="mapbox">__FIG__</div><div id="panel"></div></div>
<div id="pop"></div>
<script>
var COMPS=__COMPS__, GROUPS=__GROUPS__, YRS=__YRS__, DATA=__DATA__, CITES=__CITES__, NAMES=__NAMES__, ISOS=__ISOS__, BT=__BT__, ALZ=__ALZ__, ALZREV=__ALZREV__, AGR=["AA","A","BB","B","C","D"], VIEWKEYS=["score"], PRESETS=__PRESETS__, LASTISO=null;
__CORE__
var W=COMPS.map(function(){return 1;}), MINC=5, VIEW='score', YI=YRS.length-1, RK={}, SC={}, PLAY=null;
function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}
function nf(v,d){ if(v===null||v===undefined||isNaN(v)) return T('n.a.'); return NUM(v, d===undefined?1:d); }
function nm(iso){ return cname(iso, NAMES[iso]); }
function fnLink(sid){ return sid&&CITES[sid] ? '<span class="fn" onclick="showCite(\''+sid+'\',event)">[i]</span>' : ''; }
function showCite(sid,ev){
  var c=CITES[sid], p=document.getElementById('pop'); if(!c) return;
  var mla=c.pub+'. "'+c.title+'." '+c.container+(c.vintage?', '+c.vintage:'')+(c.url?', '+c.url:'')+'. '+T('Accessed')+' '+c.accessed+'.';
  p.innerHTML='<b>'+esc(T('Source'))+'</b>'+esc(mla)+'<br><span class="muted">'+esc(T('License:'))+' '+esc(c.license)+'</span><br><a href="#" onclick="document.getElementById(\'pop\').style.display=\'none\';return false">'+esc(T('close'))+'</a>';
  p.style.display='block'; p.style.left=Math.min(ev.clientX+8,window.innerWidth-450)+'px'; p.style.top=Math.min(ev.clientY+8,window.innerHeight-220)+'px'; ev.stopPropagation();
}
document.addEventListener('click',function(e){var p=document.getElementById('pop'); if(p && !p.contains(e.target) && !e.target.classList.contains('fn')) p.style.display='none';});

// ---- scoring: percentile of each indicator among countries with data that year, then a weighted mean
function ranks(yi){
  if(RK[yi]) return RK[yi]; var out={};
  COMPS.forEach(function(c){ var arr=[], m={};
    Object.keys(DATA[c.key]).forEach(function(iso){ var v=DATA[c.key][iso][yi]; if(v!==null&&v!==undefined) arr.push([iso,c.dir*v]); });
    if(arr.length>=30){ arr.sort(function(a,b){return a[1]-b[1];}); var i=0;
      while(i<arr.length){ var j=i; while(j+1<arr.length&&arr[j+1][1]===arr[i][1]) j++; var p=((i+j)/2+0.5)/arr.length*100; for(var k=i;k<=j;k++) m[arr[k][0]]=p; i=j+1; } }
    out[c.key]=m; });
  RK[yi]=out; return out;
}
function scoreOf(iso,yi){
  var R=ranks(yi), s=0, sw=0, n=0, g=[{s:0,w:0},{s:0,w:0},{s:0,w:0}], have=0;
  COMPS.forEach(function(c,i){ var p=R[c.key][iso]; if(p===undefined) return; have++; if(W[i]>0){ s+=W[i]*p; sw+=W[i]; n++; g[c.group].s+=W[i]*p; g[c.group].w+=W[i]; } });
  return {score:(n>=MINC&&sw>0)?s/sw:null, n:n, have:have, groups:g.map(function(x){return x.w>0?x.s/x.w:null;})};
}
function scoresFor(yi){
  if(SC[yi]) return SC[yi]; var out={list:[],by:{}};
  ISOS.forEach(function(iso){ var r=scoreOf(iso,yi); out.by[iso]=r; if(r.score!==null) out.list.push([iso,r.score]); });
  out.list.sort(function(a,b){return b[1]-a[1];}); out.list.forEach(function(p,i){ out.by[p[0]].rank=i+1; }); out.N=out.list.length; SC[yi]=out; return out;
}
function invalidate(){ SC={}; }
function rawOf(key,iso,yi){ var a=DATA[key][iso]; return a?a[yi]:null; }
function isAlz(v){ return v==='alz_grade'||v==='alz_level'; }
function hasAlz(){ return Object.keys(ALZ).length>0; }
function compByKey(k){ for(var i=0;i<COMPS.length;i++){ if(COMPS[i].key===k) return COMPS[i]; } return null; }

// ---- map
function mapValues(){
  var S=scoresFor(YI), R=ranks(YI), out={locs:[],z:[],text:[],base:[],baseText:[],rows:[]};
  if(isAlz(VIEW)){
    Object.keys(ALZ).forEach(function(iso){ var a=ALZ[iso], z=VIEW==='alz_grade'?(a[1]-1)/5*100:(a[2]-1)/3*100;
      out.locs.push(iso); out.z.push(z); out.rows.push([iso,z]);
      out.text.push('<b>'+esc(nm(iso))+'</b><br>'+esc(T('Allianz Trade country grade'))+': '+a[0]+'<br>'+esc(T('Allianz Trade country risk level'))+': '+a[2]+' ('+esc(T(a[3]))+')<br>'+esc(ALZREV)); });
    return out;
  }
  ISOS.forEach(function(iso){
    var r=S.by[iso], name=esc(nm(iso));
    if(VIEW==='score'){
      if(r.score!==null){ out.locs.push(iso); out.z.push(r.score); out.rows.push([iso,r.score]);
        out.text.push('<b>'+name+'</b><br>'+esc(T('Score'))+': '+nf(r.score,0)+' &middot; '+esc(TF('rank {r} of {n}',{r:r.rank,n:S.N}))+'<br>'+esc(TF('{k} of {m} indicators used',{k:r.n,m:COMPS.length}))); }
      else if(r.have>0){ out.base.push(iso); out.baseText.push('<b>'+name+'</b><br>'+esc(TF('not enough data: {k} of {m} indicators',{k:r.n,m:COMPS.length}))); }
    } else {
      var p=R[VIEW][iso], c=compByKey(VIEW);
      if(p!==undefined){ out.locs.push(iso); out.z.push(p); out.rows.push([iso,p]);
        out.text.push('<b>'+name+'</b><br>'+esc(T(c.label))+': '+nf(rawOf(VIEW,iso,YI),c.dec)+' '+esc(T(c.unit))+'<br>'+esc(T('Percentile'))+': '+nf(p,0)); }
    }
  });
  return out;
}
function draw(){
  var v=mapValues(), gd=document.getElementById('map'), c=(VIEW==='score'||isAlz(VIEW))?null:compByKey(VIEW);
  Plotly.restyle(gd,{locations:[v.base],z:[v.base.map(function(){return 0;})],text:[v.baseText]},[0]);
  Plotly.restyle(gd,{locations:[v.locs],z:[v.z],text:[v.text],zmin:[0],zmax:[100],'colorbar.title.text':isAlz(VIEW)?T('Allianz rating scaled 0-100 (100 = highest risk)'):T('100 = most vulnerable')},[1]);
  if(isAlz(VIEW)){ document.getElementById('how').innerHTML='<b>'+esc(T(VIEW==='alz_grade'?'Allianz Trade country grade':'Allianz Trade country risk level'))+', '+esc(ALZREV)+'.</b> '+esc(T('A single quarterly snapshot published by Allianz Trade, not a time series: the year slider does not change it. It rates the risk that companies in a country do not pay, so it also reflects the business environment and political risk.'))+fnLink('ALLIANZ_TRADE_CRR'); document.getElementById('yv').textContent=YRS[YI]; writeState(); return; }
  document.getElementById('how').innerHTML='<b>'+esc(c?T(c.label):T('Composite score'))+', '+YRS[YI]+'.</b> '+esc(T('Each indicator is ranked 0-100 against all countries with data that year (100 = more vulnerable than every other); the score is the weighted average of the available ranks. A relative ranking, not a probability of default.'));
  document.getElementById('yv').textContent=YRS[YI]; writeState();
}

// ---- weights sidebar
function sideHTML(){
  var h='<div><b>'+esc(T('Weights'))+'</b> <span class="muted">0 = ignore, 5 = most important</span></div>';
  h+='<div style="margin:4px 0">'+['equal','fiscal','external','prices'].map(function(k){ return '<button class="b" style="margin:1px" onclick="preset(\''+k+'\')">'+esc(T({equal:'Equal',fiscal:'Fiscal focus',external:'External focus',prices:'Prices and credit focus'}[k]))+'</button>'; }).join('')+'</div>';
  GROUPS.forEach(function(g,gi){ h+='<h5>'+esc(T(g))+'</h5>';
    COMPS.forEach(function(c,i){ if(c.group!==gi) return;
      h+='<div class="w"><span class="l">'+esc(T(c.label))+fnLink(c.src)+'<br><span class="muted">'+esc(TF('{n} countries',{n:c.n}))+'</span></span><input type="range" min="0" max="5" step="1" value="'+W[i]+'" oninput="setW('+i+',this.value)"><b id="wv'+i+'">'+W[i]+'</b></div>'; }); });
  h+='<h5>'+esc(T('Minimum indicators needed'))+'</h5><div class="w"><span class="l muted">'+esc(T('A country is scored only if it has at least this many indicators with weight above zero.'))+'</span><input type="range" min="3" max="10" step="1" value="'+MINC+'" oninput="setMin(this.value)"><b id="mv">'+MINC+'</b></div>';
  return h;
}
function setW(i,v){ W[i]=+v; var e=document.getElementById('wv'+i); if(e) e.textContent=v; invalidate(); draw(); refreshPanel(); }
function setMin(v){ MINC=+v; var e=document.getElementById('mv'); if(e) e.textContent=v; invalidate(); draw(); refreshPanel(); }
function preset(k){ W=PRESETS[k].slice(); invalidate(); document.getElementById('side').innerHTML=sideHTML(); draw(); refreshPanel(); }

// ---- panels
function band(S,r){ var q=r.rank/S.N; return q<=0.2?T('top fifth (most vulnerable)'):q<=0.4?T('second fifth'):q<=0.6?T('middle fifth'):q<=0.8?T('fourth fifth'):T('bottom fifth (least vulnerable)'); }
function histSVG(iso){
  var pts=[], W0=410, H0=100, L=30, Rm=6, Tp=6, B=16, mn=0, mx=100;
  for(var yi=0;yi<YRS.length;yi++){ var s=scoresFor(yi).by[iso]; pts.push([YRS[yi], s&&s.score!==null?s.score:null]); }
  function X(y){ return L+(y-YRS[0])/(YRS[YRS.length-1]-YRS[0])*(W0-L-Rm); } function Y(v){ return Tp+(1-(v-mn)/(mx-mn))*(H0-Tp-B); }
  var s='<svg width="'+W0+'" height="'+H0+'"><line x1="'+L+'" x2="'+(W0-Rm)+'" y1="'+Y(50)+'" y2="'+Y(50)+'" stroke="#ddd"/>', seg=[];
  function flush(){ if(seg.length>1) s+='<polyline fill="none" stroke="#c0392b" stroke-width="1.8" points="'+seg.join(' ')+'"/>'; else if(seg.length===1){ var q=seg[0].split(','); s+='<circle cx="'+q[0]+'" cy="'+q[1]+'" r="2" fill="#c0392b"/>'; } seg=[]; }
  pts.forEach(function(p){ if(p[1]===null) flush(); else seg.push(X(p[0]).toFixed(1)+','+Y(p[1]).toFixed(1)); }); flush();
  var cur=pts[YI]; if(cur[1]!==null) s+='<circle cx="'+X(cur[0])+'" cy="'+Y(cur[1])+'" r="3.5" fill="#14202e"/>';
  return s+'<text x="2" y="'+(Tp+8)+'">100</text><text x="2" y="'+(H0-B)+'">0</text><text x="'+L+'" y="'+(H0-3)+'">'+YRS[0]+'</text><text x="'+(W0-Rm-22)+'" y="'+(H0-3)+'">'+YRS[YRS.length-1]+'</text></svg>';
}
function panelHTML(iso){
  LASTISO=iso; var S=scoresFor(YI), r=S.by[iso], R=ranks(YI), h='<h3>'+esc(nm(iso))+'</h3>';
  if(!r||r.have===0) return h+'<p class="muted">'+esc(TF('No indicators for {name} in {y}.',{name:nm(iso),y:YRS[YI]}))+'</p>'+homeHTML();
  if(r.score!==null){
    h+='<div><span class="big">'+nf(r.score,0)+'</span> <span class="muted">/ 100 &middot; '+esc(TF('rank {r} of {n}',{r:r.rank,n:S.N}))+' &middot; '+esc(band(S,r))+'</span></div>';
    h+='<div class="muted">'+esc(TF('{k} of {m} indicators used in {y}',{k:r.n,m:COMPS.length,y:YRS[YI]}))+'</div>';
  } else { h+='<p class="warn">'+esc(TF('Not scored in {y}: only {k} of the {m} indicators are available with weight above zero (minimum {min}).',{y:YRS[YI],k:r.n,m:COMPS.length,min:MINC}))+'</p>'; }
  h+='<h4>'+esc(T('By group'))+'</h4><table>'+GROUPS.map(function(g,gi){ var v=r.groups[gi]; return '<tr><td>'+esc(T(g))+'</td><td>'+(v===null?'<span class="muted">'+esc(T('n.a.'))+'</span>':'<span class="pbg"><span class="pb" style="width:'+Math.round(v*0.8)+'px"></span></span> '+nf(v,0))+'</td></tr>'; }).join('')+'</table>';
  h+='<h4>'+esc(T('Indicators'))+' ('+YRS[YI]+')</h4><table><tr><th></th><th class="v">'+esc(T('value'))+'</th><th>'+esc(T('percentile'))+'</th><th class="v">'+esc(T('weight'))+'</th></tr>';
  COMPS.forEach(function(c,i){ var p=R[c.key][iso], raw=rawOf(c.key,iso,YI);
    h+='<tr><td>'+esc(T(c.label))+fnLink(c.src)+'</td><td class="v">'+(raw===null||raw===undefined?'<span class="muted">'+esc(T('n.a.'))+'</span>':nf(raw,c.dec)+'<br><span class="muted">'+esc(T(c.unit))+'</span>')+'</td><td>'+(p===undefined?'':'<span class="pbg"><span class="pb" style="width:'+Math.round(p*0.8)+'px"></span></span> '+nf(p,0))+'</td><td class="v">'+W[i]+'</td></tr>'; });
  h+='</table>';
  if(ALZ[iso]){ var a=ALZ[iso]; h+='<h4>Allianz Trade'+fnLink('ALLIANZ_TRADE_CRR')+'</h4><table><tr><td>'+esc(T('Country grade (AA lowest risk, D highest)'))+'</td><td class="v"><b>'+a[0]+'</b></td></tr><tr><td>'+esc(T('Country risk level (1 lowest, 4 highest)'))+'</td><td class="v"><b>'+a[2]+'</b> ('+esc(T(a[3]))+')</td></tr></table><div class="muted">'+esc(ALZREV)+'. '+esc(T('Not year-specific.'))+'</div>'; }
  h+='<h4>'+esc(T('Score over time (current weights)'))+'</h4>'+histSVG(iso);
  h+='<p style="margin-top:10px"><button class="b" onclick="window.parent.postMessage({go:\'debt\',iso:\''+iso+'\'},\'*\')">'+esc(T('Open sovereign debt map'))+'</button> <button class="b" onclick="window.parent.postMessage({go:\'wars\',iso:\''+iso+'\'},\'*\')">'+esc(T('Open wars map'))+'</button></p>';
  return h;
}
function rankList(list,label){
  var h='<div class="muted" style="margin-top:4px">'+esc(label)+'</div>';
  list.forEach(function(p){ h+='<div class="rk" onclick="showPanel(\''+p[0]+'\')"><span class="nm">'+esc(nm(p[0]))+'</span><span class="br" style="width:'+Math.round(p[1]*1.2)+'px"></span><span>'+nf(p[1],0)+'</span></div>'; });
  return h;
}
function btHTML(){
  var c=BT.comp, f=function(a,l,h){ return nf(a,2)+' <span class="muted">('+nf(l,2)+' - '+nf(h,2)+')</span>'; };
  var h='<p>'+esc(TF('Question: in {a}-{b}, across {c} countries (JST data), did a high score predict a systemic banking crisis starting in the next two years? Measured by AUROC: 0.5 = no better than chance, 1 = perfect.',{a:BT.y0,b:BT.y1,c:BT.countries}))+'</p>';
  h+='<table><tr><th></th><th class="v">'+esc(T('all years'))+'</th><th class="v">'+esc(T('excluding wars'))+'</th></tr>';
  BT.rows.concat([c]).forEach(function(r){ h+='<tr><td>'+esc(T(r.label))+'</td><td class="v">'+f(r.auc,r.lo,r.hi)+'</td><td class="v">'+f(r.auc_x,r.lo_x,r.hi_x)+'</td></tr>'; });
  h+='</table><p class="muted">'+esc(TF('{n1} crisis onsets among {n} country-years (all years). Brackets: 95% interval from resampling whole countries 300 times.',{n1:c.n1,n:c.n1+c.n0}))+'</p>';
  h+='<p><b>'+esc(T('Reading it honestly.'))+'</b> '+esc(T('The composite is only slightly better than a coin flip, and public debt alone is no better than one. Of the four, the current account and inflation carry the little signal there is. Fiscal ratios describe a state\'s capacity to pay; banking crises in this sample are driven by other things (credit booms, bank funding). So read the score as a map of fiscal and external vulnerability, not as a crisis alarm.'))+'</p>';
  h+='<p class="muted">'+esc(T('Limits: 18 rich countries, banking crises only, four of the ten indicators (the others do not exist in the JST data), no modern defaults or IMF programmes yet. Next step: add sovereign default and IMF-programme outcomes and JST credit variables, then test all ten.'))+'</p>';
  return h;
}
function rankMid(a){ var idx=a.map(function(v,i){return [v,i];}).sort(function(x,y){return x[0]-y[0];}), r=new Array(a.length), i=0;
  while(i<idx.length){ var j=i; while(j+1<idx.length&&idx[j+1][0]===idx[i][0]) j++; for(var k=i;k<=j;k++) r[idx[k][1]]=(i+j)/2+1; i=j+1; } return r; }
function pearson(x,y){ var n=x.length, mx=0,my=0,i; for(i=0;i<n;i++){mx+=x[i];my+=y[i];} mx/=n; my/=n; var sxy=0,sxx=0,syy=0; for(i=0;i<n;i++){ sxy+=(x[i]-mx)*(y[i]-my); sxx+=(x[i]-mx)*(x[i]-mx); syy+=(y[i]-my)*(y[i]-my); } return sxx>0&&syy>0?sxy/Math.sqrt(sxx*syy):null; }
function alzCompare(){
  var S=scoresFor(YI), iso=[], sc=[], g=[], l=[];
  S.list.forEach(function(p){ var a=ALZ[p[0]]; if(a){ iso.push(p[0]); sc.push(p[1]); g.push(a[1]); l.push(a[2]); } });
  if(iso.length<10) return null;
  var rs=rankMid(sc), rg=rankMid(g), n=iso.length, gaps=iso.map(function(c,i){ return [c,(rs[i]-rg[i])/n*100,sc[i],ALZ[c][0]]; });
  gaps.sort(function(a,b){return b[1]-a[1];});
  return {n:n, rg:pearson(rs,rg), rl:pearson(rs,rankMid(l)), hi:gaps.slice(0,8), lo:gaps.slice(-8).reverse()};
}
function alzHTML(){
  var c=alzCompare(); if(!c) return '';
  var h='<p>'+esc(TF('Rank correlation (Spearman) between this score ({y}, current weights) and Allianz Trade, {n} countries in both: country grade {g}; country risk level {l}.',{y:YRS[YI],n:c.n,g:nf(c.rg,2),l:nf(c.rl,2)}))+'</p>';
  function list(arr,lab){ var s='<div class="muted" style="margin-top:4px">'+esc(lab)+'</div>'; arr.forEach(function(p){ s+='<div class="rk" onclick="showPanel(\''+p[0]+'\')"><span class="nm">'+esc(nm(p[0]))+'</span><span>'+esc(TF('score {s}, grade {g}',{s:nf(p[2],0),g:p[3]}))+'</span></div>'; }); return s; }
  h+=list(c.hi,T('Scored more vulnerable than Allianz Trade rates them'))+list(c.lo,T('Scored less vulnerable than Allianz Trade rates them'));
  h+='<p class="muted">'+esc(TF('Allianz Trade ratings are a single snapshot ({r}); compare with the latest year. They rate non-payment risk of companies including business environment and political risk, so differences are expected, not errors. Allianz Trade publishes no free history, so this cannot be back-tested.',{r:ALZREV}))+fnLink('ALLIANZ_TRADE_CRR')+'</p>';
  return h;
}
function homeHTML(){
  var S=scoresFor(YI), top=S.list.slice(0,15), bot=S.list.slice(-15).reverse();
  var h='<h3>'+esc(T('Country-Risk Scorecard'))+'</h3><p class="muted">'+esc(TF('{n} countries scored in {y}. Move the weights on the left and watch the map and ranking change; click a country for its breakdown.',{n:S.N,y:YRS[YI]}))+'</p>';
  if(S.N<40) h+='<p class="warn">'+esc(T('Few countries pass the minimum-indicators rule with these weights. Raise some weights above zero or lower the minimum.'))+'</p>';
  h+='<h4>'+esc(T('Most and least vulnerable'))+'</h4>'+rankList(top,T('Most vulnerable (score)'))+rankList(bot,T('Least vulnerable (score)'));
  if(hasAlz()) h+='<details open><summary>'+esc(T('Comparison with Allianz Trade country risk ratings'))+'</summary>'+alzHTML()+'<p class="warn">'+esc(T('Allianz Trade ratings are for personal use only: remove them (INCLUDE_ALLIANZ = False) before sharing this page.'))+'</p></details>';
  h+='<details open><summary>'+esc(T('Back-test: does the score predict trouble?'))+'</summary>'+btHTML()+'</details>';
  h+='<details><summary>'+esc(T('Method'))+'</summary><p>'+esc(T('1. Ten indicators in three groups (fiscal, external, prices and credit), each oriented so that higher means more vulnerable. 2. Each year, every country is ranked on each indicator against all others with data; the rank becomes a 0-100 percentile (ties share a rank). 3. The score is the weighted mean of the percentiles available for that country; a country needs a minimum number of indicators. 4. Percentiles make the score robust to outliers (a few countries with inflation above 100% do not flatten everyone else) but also mean that it is relative: in a year when every country is fragile the top still scores 100.'))+'</p></details>';
  return h;
}
function showPanel(iso){ document.getElementById('panel').innerHTML=panelHTML(iso); document.getElementById('panel').scrollTop=0; writeState(); }
function refreshPanel(){ if(LASTISO) document.getElementById('panel').innerHTML=panelHTML(LASTISO); else document.getElementById('panel').innerHTML=homeHTML(); }

// ---- controls
function buildView(){ var s=document.getElementById('view'), keep=s.selectedIndex<0?0:s.selectedIndex; s.innerHTML=''; VIEWKEYS=['score']; var o=document.createElement('option'); o.textContent=T('Composite score'); s.appendChild(o);
  COMPS.forEach(function(c){ var o2=document.createElement('option'); o2.textContent=T(c.label)+' ('+T('percentile')+')'; s.appendChild(o2); VIEWKEYS.push(c.key); });
  if(hasAlz()){ [['alz_grade','Allianz Trade country grade'],['alz_level','Allianz Trade country risk level']].forEach(function(x){ var o3=document.createElement('option'); o3.textContent=T(x[1]); s.appendChild(o3); VIEWKEYS.push(x[0]); }); }
  s.selectedIndex=keep; }
document.getElementById('view').onchange=function(){ VIEW=VIEWKEYS[this.selectedIndex]||'score'; draw(); };
var yr=document.getElementById('yr'); yr.min=0; yr.max=YRS.length-1; yr.step=1; yr.value=YI;
yr.oninput=function(){ YI=+yr.value; draw(); refreshPanel(); };
function labelPlay(){ document.getElementById('play').textContent = PLAY ? T('Pause') : T('Play'); }
document.getElementById('play').onclick=function(){
  if(PLAY){ clearInterval(PLAY); PLAY=null; labelPlay(); return; }
  if(YI>=YRS.length-1){ YI=0; } yr.value=YI; draw(); refreshPanel();
  PLAY=setInterval(function(){ if(YI>=YRS.length-1){ clearInterval(PLAY); PLAY=null; labelPlay(); return; } YI++; yr.value=YI; draw(); refreshPanel(); },700); labelPlay();
};
function buildSearch(){ var dl=document.getElementById('clist'); dl.innerHTML=''; ISOS.forEach(function(i){ var o=document.createElement('option'); o.value=cname(i,NAMES[i]); dl.appendChild(o); }); document.getElementById('q').placeholder=T('Search a country'); }
document.getElementById('q').oninput=function(){ var v=this.value.trim().toLowerCase(); if(!v) return;
  ISOS.forEach(function(i){ if(i.toLowerCase()===v||(NAMES[i]||'').toLowerCase()===v||nm(i).toLowerCase()===v){ showPanel(i); } }); };
document.getElementById('csv').onclick=function(){
  var S=scoresFor(YI), R=ranks(YI), hdr=['iso3','country','year','score','rank','indicators_used'].concat(COMPS.map(function(c){return c.key+'_value';})).concat(COMPS.map(function(c){return c.key+'_percentile';})), lines=[hdr.join(',')];
  ISOS.forEach(function(iso){ var r=S.by[iso]; if(!r||r.have===0) return;
    lines.push([iso,'"'+(NAMES[iso]||'').replace(/"/g,'""')+'"',YRS[YI],r.score===null?'':r.score.toFixed(1),r.rank||'',r.n].concat(COMPS.map(function(c){ var x=rawOf(c.key,iso,YI); return x===null||x===undefined?'':x; })).concat(COMPS.map(function(c){ var p=R[c.key][iso]; return p===undefined?'':p.toFixed(1); })).join(',')); });
  try{ var a=document.createElement('a'); a.href=URL.createObjectURL(new Blob([lines.join('\n')],{type:'text/csv'})); a.download='scorecard_'+YRS[YI]+'.csv'; document.body.appendChild(a); a.click(); document.body.removeChild(a); }catch(e){}
};
document.getElementById('link').onclick=function(){ try{ navigator.clipboard.writeText(location.href); this.textContent=T('Copied'); var b=this; setTimeout(function(){ b.textContent=T('Copy link'); },1500); }catch(e){} };
function writeState(){ try{ history.replaceState(null,'','#y='+YRS[YI]+'&v='+VIEW+'&w='+W.join('.')+'&m='+MINC+(LASTISO?'&c='+LASTISO:'')); }catch(e){} }
function readState(){ var o={}; try{ location.hash.slice(1).split('&').forEach(function(p){ var a=p.split('='); if(a[0]) o[a[0]]=a[1]; }); }catch(e){} return o; }
var gd=document.getElementById('map');
gd.on('plotly_click',function(ev){ if(ev.points&&ev.points.length){ showPanel(ev.points[0].location); } });
window.addEventListener('message',function(e){ if(e.data&&e.data.showIso){ showPanel(e.data.showIso); } });
window.onLang=function(){
  document.title=T('Country-Risk Scorecard'); buildView(); buildSearch(); labelPlay(); document.getElementById('side').innerHTML=sideHTML(); document.getElementById('link').textContent=T('Copy link');
  draw(); refreshPanel(); document.getElementById('pop').style.display='none';
};
function boot(){
  var st=readState();
  if(st.y){ var i=YRS.indexOf(+st.y); if(i>=0) YI=i; }
  if(st.w){ var a=st.w.split('.').map(Number); if(a.length===COMPS.length&&a.every(function(x){return x>=0&&x<=5;})) W=a; }
  if(st.m&&+st.m>=3&&+st.m<=10) MINC=+st.m;
  if(st.v&&(compByKey(st.v)||(isAlz(st.v)&&hasAlz()))) VIEW=st.v; if(st.c&&ISOS.indexOf(st.c)>=0) LASTISO=st.c;
  yr.value=YI; initLang();
  var vs=document.getElementById('view'); vs.selectedIndex=Math.max(0,VIEWKEYS.indexOf(VIEW)); if(VIEWKEYS.indexOf(VIEW)<0) VIEW='score';
}
if(document.readyState==='complete'){ boot(); } else { window.addEventListener('load', boot); }
</script></body></html>"""


def main():
    import plotly.graph_objects as go

    folder = (Path(FOLDER_OVERRIDE) if FOLDER_OVERRIDE else find_folder()).resolve()
    print("Reading data from:", folder)
    P = prepare(folder)
    bt = P["bt"]
    print("Back-test: composite AUROC", round(bt["comp"]["auc"], 3), "| rows", [(r["label"][:12], round(r["auc"], 3)) for r in bt["rows"]])
    fig = go.Figure()
    fig.add_trace(go.Choropleth(locations=[], z=[], locationmode="ISO-3", showscale=False, colorscale=[[0, "#c9d4e3"], [1, "#c9d4e3"]],
                                hovertemplate="%{text}<extra></extra>", text=[], marker_line_width=0.4))
    fig.add_trace(go.Choropleth(locations=[], z=[], locationmode="ISO-3", colorscale=[[0, "#ffffcc"], [0.25, "#fed976"], [0.5, "#fd8d3c"], [0.75, "#e31a1c"], [1, "#800026"]],
                                hovertemplate="%{text}<extra></extra>", text=[], marker_line_width=0.4, zmin=0, zmax=100, colorbar=dict(title="", len=0.6)))
    fig.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=720,
                      geo=dict(scope="world", showframe=False, showcoastlines=True, coastlinecolor="#99a", projection_type="natural earth",
                               landcolor="#eeeeee", bgcolor="rgba(0,0,0,0)", showcountries=True, countrycolor="#bbb"))
    div = fig.to_html(full_html=False, include_plotlyjs=True, div_id="map")
    j = lambda o: json.dumps(o, separators=(",", ":"), ensure_ascii=False)
    page = (PAGE.replace("__FIG__", div).replace("__COMPS__", j(P["comps"])).replace("__GROUPS__", j(GROUPS)).replace("__YRS__", j(P["yrs"]))
            .replace("__DATA__", j(P["data"])).replace("__CITES__", j(P["cites"])).replace("__NAMES__", j(P["names"])).replace("__ISOS__", j(P["isos"]))
            .replace("__ALZ__", j(P["alz"])).replace("__ALZREV__", j(P["alzrev"])).replace("__BT__", j(P["bt"])).replace("__PRESETS__", j(PRESETS))
            .replace("__SELCSS__", SELECTOR_CSS).replace("__CORE__", core_js(TR_SCORE, iso_codes=set(P["isos"]))))
    site = folder / "site"; site.mkdir(exist_ok=True)
    out = site / "scorecard_map.html"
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
