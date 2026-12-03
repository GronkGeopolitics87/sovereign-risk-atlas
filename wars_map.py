"""
wars_map.py - interactive map of how states entered, financed and came out of wars (1904-1953).
Reads ONE file: the master workbook  sovereign_debt_database.xlsx
  (sheets WARS, WAR_ROLES, WAR_FISCAL, WAR_FINANCING, Other_sources for the JST time series, sources, countries).
Writes site/wars_map.html next to the workbook (the tab "Wars: Who Could Afford Them").

Setup (once, in Terminal):   pip3 install pandas plotly openpyxl
Run:                         open in IDLE and press F5

Map features: choose a war, then a metric (role in the war; debt/GDP before the war; change in debt to the end of the war and five
years later; peak spending; peak inflation; fiscal balance; WWI direct cost per head), click a country for its fiscal state at
fixed points, JST time series against the neutral and belligerent medians, and every transcribed war-financing figure with page,
table, source, confidence and a flag where sources disagree. MLA footnote popups. Search, CSV, shareable link (URL hash).
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from i18n import core_js, SELECTOR_CSS
from i18n_wars import ALL as TR_WARS

WORKBOOK = "sovereign_debt_database.xlsx"
FOLDER_OVERRIDE = None   # e.g. FOLDER_OVERRIDE = r"/Users/yourname/Desktop"
Y0, Y1 = 1895, 1965      # years of JST series shipped to the page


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


SHORT = {"jst_debt_gdp_pct": "debt", "jst_revenue_pct_gdp": "rev", "jst_expenditure_pct_gdp": "exp", "jst_inflation_pct": "infl",
         "jst_long_rate_pct": "lr", "balance_pct_gdp": "bal"}
EXTRA_NAMES = {"GBR_EMP": "Rest of the British Empire", "OTH_ALLIES": "Other Allies", "AUT_HUN": "Austria-Hungary", "TUR_BGR": "Turkey and Bulgaria",
               "ALLIES": "Allied Powers (total)", "CENTRAL": "Central Powers (total)", "ALL": "All combatants (total)", "OTHER": "Other creditors",
               "SUN": "Soviet Union", "ITA": "Italy"}
NOTE = {"RUS": "Russian Empire in the source", "AUT": "Austria-Hungary in the source", "HUN": "Austria-Hungary in the source",
        "TUR": "Turkey and Bulgaria in the source", "BGR": "Turkey and Bulgaria in the source"}
# modern country -> the entity the source (Bogart, Table 6) reports
ALIAS = {"AUT": "AUT_HUN", "HUN": "AUT_HUN", "TUR": "TUR_BGR", "BGR": "TUR_BGR"}
TOTAL_KEYS = {"ALLIES", "CENTRAL", "ALL", "OTHER", "OTH_ALLIES", "GBR_EMP"}
ROLE_ORDER = ["Belligerent", "Occupied", "Intervener", "Part of a belligerent", "Neutral"]
ROLE_COLOR = ["#c0392b", "#e08a1e", "#8e44ad", "#7f8c8d", "#2e86c1"]
THEMES = ["War spending and costs", "Taxes, borrowing and loans", "Money creation", "Gold, silver and foreign credit", "Reparations",
          "Resources and prices", "Other"]
MONTH = ["Jan.", "Feb.", "Mar.", "Apr.", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec."]


def theme_of(ind):
    if "reparation" in ind: return 4
    if re.search(r"bank_of_spain|money", ind): return 2
    if re.search(r"gold|silver|credit_to", ind): return 3
    if re.search(r"tax|borrow|loans", ind): return 1
    if re.search(r"resources|population|gdp|price|territory", ind): return 5
    if re.search(r"spending|cost|advances", ind): return 0
    return 6


def mla_date(iso):
    try:
        y, m, d = str(iso)[:10].split("-")
        return f"{int(d)} {MONTH[int(m) - 1]} {y}"
    except Exception:
        return str(iso)


def nn(x):
    """NaN / '' -> None, numpy numbers -> python numbers (so json can write them)."""
    if x is None or (isinstance(x, float) and x != x) or x == "":
        return None
    if isinstance(x, (np.integer,)): return int(x)
    if isinstance(x, (np.floating,)): return float(x)
    return x


def flag_conflicts(rows):
    """Mark rows that disagree: same country, side, indicator and period but values >5% apart, or a value outside another row's [low, high]."""
    groups = {}
    for r in rows:
        groups.setdefault((r["k"], r["sd"], r["i"], r["y"], r["ye"], r["pr"]), []).append(r)
    for g in groups.values():
        if len(g) < 2: continue
        pts = [r for r in g if r["v"] is not None]
        for a in g:
            for b in g:
                if a is b: continue
                bad = False
                if a["v"] is not None and b["v"] is not None and max(abs(a["v"]), abs(b["v"])) > 0:
                    bad = abs(a["v"] - b["v"]) / max(abs(a["v"]), abs(b["v"])) > 0.05
                if a["v"] is not None and b["v"] is None:
                    if (b["lo"] is not None and a["v"] < b["lo"]) or (b["hi"] is not None and a["v"] > b["hi"]): bad = True
                if bad:
                    a["cf"] = True; b["cf"] = True


def prepare(folder):
    sh = pd.read_excel(folder / WORKBOOK, sheet_name=["WARS", "WAR_ROLES", "WAR_FISCAL", "WAR_FINANCING", "sources", "countries", "Other_sources"])
    wars, roles, fisc, fin, src, cty, oth = (sh[k] for k in ["WARS", "WAR_ROLES", "WAR_FISCAL", "WAR_FINANCING", "sources", "countries", "Other_sources"])
    real = cty[cty["Region"].notna() & (cty["Region"].astype(str) != "")]
    names = dict(zip(cty["Country Code"], cty["TableName"])); names.update(EXTRA_NAMES)
    WARLIST = [{"id": w.war_id, "name": w.name, "onset": int(w.onset_year), "end": int(w.end_year), "type": w.type, "status": w.date_status,
                "note": nn(w.note) or ""} for w in wars.itertuples()]
    ROLES = {}
    for r in roles.itertuples():
        ROLES.setdefault(r.war_id, {})[r.iso3] = [r.role, nn(r.side) or "", int(r.entry_year), nn(r.note) or ""]
    FISC = {}
    for r in fisc.itertuples():
        FISC.setdefault(r.war_id, {}).setdefault(r.iso3, {}).setdefault(SHORT[r.indicator], {})[r.point] = [int(r.year), round(float(r.value), 2)]
    SER = {}
    j = oth[oth["source_id"].astype(str).str.startswith("JST_R6_") & oth["indicator"].isin(SHORT)]
    j = j[(j.year >= Y0) & (j.year <= Y1)]
    for (iso, ind), g in j.groupby(["iso3", "indicator"]):
        arr = [None] * (Y1 - Y0 + 1)
        for y, v in zip(g.year, g.value):
            if pd.notna(v): arr[int(y) - Y0] = round(float(v), 2)
        SER.setdefault(iso, {})[SHORT[ind]] = arr
    jst_exp = {(iso, y): v for iso, d in SER.items() for y, v in zip(range(Y0, Y1 + 1), d.get("exp", [])) if v is not None}

    FIN, TOT, used = {}, {}, set()
    rows = []
    for r in fin.itertuples():
        key = "RUS" if r.iso3 == "SUN" else r.iso3
        alt = jst_exp.get((r.iso3, int(r.year))) if r.indicator == "gov_spending_pct_gdp" else None
        rows.append({"w": r.war_id, "k": key, "sd": nn(r.side) or "", "i": r.indicator, "d": r.basis, "th": theme_of(r.indicator),
                     "y": int(r.year), "ye": int(r.year_end) if nn(r.year_end) is not None else "", "v": nn(r.value), "lo": nn(r.value_low), "hi": nn(r.value_high),
                     "u": r.unit, "s": r.source_id, "p": "" if nn(r.page) is None else str(r.page), "t": nn(r.table_or_figure) or "", "c": r.confidence,
                     "dv": bool(r.derived), "ck": r.checked_against_page == "yes", "n": nn(r.note) or "", "pr": nn(r.period) or "", "cf": False, "alt": alt})
        used.add(r.source_id)
    flag_conflicts(rows)
    for x in rows:
        (TOT if x["k"] in TOTAL_KEYS else FIN).setdefault(x["w"], {}).setdefault("_" if x["k"] in TOTAL_KEYS else x["k"], []).append(x)
    for w in FIN:
        for k in FIN[w]: FIN[w][k].sort(key=lambda x: (x["th"], x["sd"], x["i"], x["y"]))
    TOT = {w: v["_"] for w, v in TOT.items()}
    # modern-country values for the "cost per head" map metric (Bogart, Table 6, via Broadberry and Harrison 2005)
    XM = {"WWI": {"cost_head": {}}}
    for x in rows:
        if x["w"] == "WWI" and x["i"] == "war_cost_net_per_head_usd" and x["v"] is not None:
            for iso in ([x["k"]] if x["k"] not in ("AUT_HUN", "TUR_BGR") else (["AUT", "HUN"] if x["k"] == "AUT_HUN" else ["TUR", "BGR"])):
                XM["WWI"]["cost_head"][iso] = [x["v"], x["s"]]

    CITES = {}
    for sid in used | {"JST_R6_jst_debt_gdp_pct", "JST_R6_jst_revenue_pct_gdp", "JST_R6_jst_expenditure_pct_gdp", "JST_R6_jst_inflation_pct",
                       "JST_R6_jst_long_rate_pct", "DERIVED_WARFISCAL", "COW_WAR_V4"}:
        m = src[src.source_id == sid]
        if m.empty: continue
        s = m.iloc[0]
        CITES[sid] = {"pub": "This project" if "DERIVED" in sid else str(s.publisher), "title": str(s.indicator_name).replace("DERIVED: ", "Calculated by this project: "),
                      "container": "" if "DERIVED" in sid else str(s.dataset), "url": str(s.url) if str(s.url).startswith("http") else "",
                      "accessed": mla_date(s.retrieved), "vintage": str(s.vintage), "license": str(s.license)}
    return dict(wars=WARLIST, roles=ROLES, fisc=FISC, ser=SER, fin=FIN, tot=TOT, xm=XM, cites=CITES, names=names, isos=sorted(real["Country Code"]))


# ----------------------------------------------------------------------------------------------
PAGE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Wars: Who Could Afford Them</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:#14202e;background:#fff}
#top{display:flex;flex-wrap:wrap;gap:10px;align-items:center;padding:8px 12px;background:#f3f5f8;border-bottom:1px solid #d8dee6}
#top select{font-size:13px;padding:5px;max-width:420px}
#top label{font-size:12px;color:#445}
__SELCSS__
button.b{border:1px solid #9aa7b6;background:#fff;border-radius:5px;padding:5px 10px;font-size:12px;cursor:pointer}
#how{font-size:12px;color:#445;padding:4px 12px;background:#fbfcfd;border-bottom:1px solid #eee;min-height:18px}
#leg span{display:inline-block;margin-right:12px}#leg i{display:inline-block;width:11px;height:11px;margin-right:4px;vertical-align:middle}
#wrap{display:flex;height:calc(100vh - 100px);min-height:520px}
#mapbox{flex:1;min-width:0}
#panel{width:450px;max-width:46vw;overflow:auto;border-left:1px solid #d8dee6;padding:10px 14px;font-size:13px;line-height:1.4}
#panel h3{margin:0 0 2px;font-size:17px}
#panel h4{margin:12px 0 4px;font-size:13px;border-bottom:1px solid #e3e8ee;padding-bottom:2px}
#panel table{border-collapse:collapse;width:100%;font-size:12px;margin:2px 0 6px}
#panel td,#panel th{padding:2px 4px;border-bottom:1px dotted #e3e8ee;vertical-align:top;font-weight:normal;text-align:left}
#panel th{color:#6b7785;font-size:11px}
#panel td.v,#panel th.v{text-align:right;white-space:nowrap}
.muted{color:#6b7785}.warn{color:#9a5b00}.cf{color:#b3261e;font-weight:700}
.fn{color:#1a5fb4;cursor:pointer;font-size:10px;vertical-align:super;margin-left:2px}
.tag{display:inline-block;font-size:10px;border:1px solid #9aa7b6;border-radius:3px;padding:0 4px;margin-left:4px;color:#445}
.badge{display:inline-block;color:#fff;border-radius:4px;padding:1px 7px;font-size:12px}
details{margin:3px 0}summary{cursor:pointer;font-weight:600;font-size:12.5px}
.rk{display:flex;align-items:center;gap:6px;font-size:12px;cursor:pointer;padding:1px 0}.rk:hover{background:#f3f5f8}
.rk .nm{width:150px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}.rk .br{height:9px;background:#c0392b;border-radius:2px}
svg text{font-size:10px;fill:#556}
#pop{position:fixed;display:none;z-index:50;background:#fff;border:1px solid #6b7785;border-radius:6px;padding:10px 12px;max-width:430px;font-size:12px;box-shadow:0 4px 18px rgba(0,0,0,.25)}
#pop b{display:block;margin-bottom:3px}
</style></head><body>
<div id="top">
 <label><span data-t>War</span> <select id="war"></select></label>
 <label><span data-t>Show</span> <select id="metric"></select></label>
 <button class="b" id="scope" data-t>Zoom: Europe / World</button>
 <input id="q" list="clist" size="18" style="padding:4px 8px;border:1px solid #9aa7b6;border-radius:5px"><datalist id="clist"></datalist>
 <button class="b" id="csv" data-t>Download CSV</button>
 <button class="b" id="link" data-t>Copy link</button>
 <span id="langslot"></span>
</div>
<div id="how"></div>
<div id="wrap"><div id="mapbox">__FIG__</div><div id="panel"></div></div>
<div id="pop"></div>
<script>
var WARS=__WARS__, ROLES=__ROLES__, FISC=__FISC__, SER=__SER__, FIN=__FIN__, TOT=__TOT__, XM=__XM__, CITES=__CITES__, NAMES=__NAMES__, ISOS=__ISOS__, ALIAS=__ALIAS__, NOTE=__NOTE__,
    ROLE_ORDER=__ROLE_ORDER__, ROLE_COLOR=__ROLE_COLOR__, THEMES=__THEMES__, Y0=__Y0__, Y1=__Y1__, LASTISO=null;
__CORE__
var METRICS=[
 {key:'role',label:'Role in the war',unit:'',cat:true,how:'Who fought, who was occupied, who stayed neutral. Project coding from standard histories; to be checked against the Correlates of War file.'},
 {key:'debt_base',label:'Public debt / GDP in the year before the war',unit:'% of GDP',zmin:0,zmax:160,cs:'seq',how:'Jorda-Schularick-Taylor (JST) series. Only the 18 JST countries are covered.'},
 {key:'debt_chg_end',label:'Change in debt / GDP, year before the war to its end',unit:'percentage points',zmin:-100,zmax:100,cs:'div',how:'End-of-war debt minus pre-war debt. Blank where JST lacks either year (Germany and France have gaps around 1918).'},
 {key:'debt_chg_5',label:'Change in debt / GDP, year before the war to five years after',unit:'percentage points',zmin:-150,zmax:150,cs:'div',how:'Shows the bill that arrived after the fighting: reconstruction, interest, late payments.'},
 {key:'spend_peak',label:'Peak government spending / GDP during the war',unit:'% of GDP',zmin:0,zmax:70,cs:'seq',how:'Highest value in the war years. 1914 single-year values mix fiscal and calendar years, so treat them as rough.'},
 {key:'infl_peak',label:'Peak inflation, war onset to five years after',unit:'% a year',zmin:0,zmax:100,cs:'seq',how:'Highest annual CPI inflation from the onset to five years after the end. Finland 1918 (241%) and Japan 1945 (976%) exceed the scale.'},
 {key:'bal_base',label:'Fiscal balance in the year before the war (revenue minus spending)',unit:'% of GDP',zmin:-10,zmax:10,cs:'div',how:'Negative = deficit. Calculated by this project from two JST series.'},
 {key:'cost_head',label:'Net direct war cost per head (Bogart 1920)',unit:'US dollars',zmin:0,zmax:800,cs:'seq',wars:['WWI'],how:'Bogart\'s direct costs net of inter-allied transfers, from Broadberry and Harrison 2005, Table 6. Entities as in the source (Austria-Hungary, Turkey and Bulgaria).'}];
var CS={seq:[[0,'#ffffcc'],[0.25,'#fed976'],[0.5,'#fd8d3c'],[0.75,'#e31a1c'],[1,'#800026']], div:[[0,'#2166ac'],[0.25,'#92c5de'],[0.5,'#f7f7f7'],[0.75,'#f4a582'],[1,'#b2182b']]};
function stepScale(n){ var o=[]; for(var i=0;i<n;i++){ o.push([i/n,ROLE_COLOR[i]]); o.push([(i+1)/n,ROLE_COLOR[i]]); } return o; }
var WAR='WWI';
function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}
function key(iso){return ALIAS[iso]||iso;}
function nf(v){ if(v===null||v===undefined||isNaN(v)) return T('n.a.'); var a=Math.abs(v); return (a>=1000||v%1===0)?Math.round(v).toLocaleString(LOC()):v.toLocaleString(LOC(),{maximumFractionDigits:(a<10?2:1)}); }
function nm(iso){ var n=cname(iso,NAMES[iso]), t=NOTE[iso]; return t ? n+' ('+T(t)+')' : n; }
function warObj(){ for(var i=0;i<WARS.length;i++){ if(WARS[i].id===WAR) return WARS[i]; } return WARS[0]; }
function curMetric(){ var s=document.getElementById('metric'); var avail=availMetrics(); return avail[Math.max(0,s.selectedIndex)] || avail[0]; }
function availMetrics(){ return METRICS.filter(function(m){ return !m.wars || m.wars.indexOf(WAR)>=0; }); }
function wname(w){ return T(w.name); }
function fnLink(sid){ return sid && CITES[sid] ? '<span class="fn" onclick="showCite(\''+sid+'\',null,event)">[i]</span>' : ''; }
var FNS=[];
function fnLinkR(sid,page,table){ if(!sid||!CITES[sid]) return ''; FNS.push([sid,page||'',table||'']); return '<span class="fn" onclick="showCiteN('+(FNS.length-1)+',event)">[i]</span>'; }
function showCiteN(i,ev){ var f=FNS[i]; showCite(f[0],f[1]+'|'+f[2],ev); }
function showCite(sid,pt,ev){
  var c=CITES[sid], p=document.getElementById('pop'); if(!c) return;
  var mla=c.pub+'. "'+c.title+'." '+c.container+(c.vintage?', '+c.vintage:'')+(c.url?', '+c.url:'')+'. '+T('Accessed')+' '+c.accessed+'.';
  var where=''; if(pt){ var a=pt.split('|'); where='<br><i>'+esc(a[1]||'')+(a[0]?' ('+esc(T('page'))+' '+esc(a[0])+')':'')+'</i>'; }
  p.innerHTML='<b>'+esc(T('Source'))+'</b>'+esc(mla)+where+'<br><span class="muted">'+esc(T('License:'))+' '+esc(c.license)+'</span><br><a href="#" onclick="document.getElementById(\'pop\').style.display=\'none\';return false">'+esc(T('close'))+'</a>';
  p.style.display='block'; p.style.left=Math.min(ev.clientX+8,window.innerWidth-450)+'px'; p.style.top=Math.min(ev.clientY+8,window.innerHeight-220)+'px'; ev.stopPropagation();
}
document.addEventListener('click',function(e){var p=document.getElementById('pop'); if(p && !p.contains(e.target) && !e.target.classList.contains('fn')) p.style.display='none';});
function fget(w,iso,ind,pt){ var f=(FISC[w]||{})[iso]; return (f&&f[ind]&&f[ind][pt])||null; }
function roleIdx(r){ return ROLE_ORDER.indexOf(r); }

// ---- value of the current metric for one country: [value, detail] or null
function metricValue(m,iso){
  var w=WAR;
  if(m.key==='role'){ var r=(ROLES[w]||{})[iso]; return r ? [roleIdx(r[0])+0.5, T(r[0])+(r[1]?' ('+T(r[1])+')':'')] : null; }
  if(m.key==='cost_head'){ var c=((XM[w]||{}).cost_head||{})[iso]; return c ? [c[0],'1914-18'] : null; }
  var a,b;
  if(m.key==='debt_base'){ a=fget(w,iso,'debt','baseline'); return a?[a[1],''+a[0]]:null; }
  if(m.key==='debt_chg_end'||m.key==='debt_chg_5'){ a=fget(w,iso,'debt','baseline'); b=fget(w,iso,'debt',m.key==='debt_chg_end'?'end':'end_plus5'); return (a&&b)?[b[1]-a[1],a[0]+' - '+b[0]]:null; }
  if(m.key==='spend_peak'){ a=fget(w,iso,'exp','peak_during_war'); return a?[a[1],T('peak in')+' '+a[0]]:null; }
  if(m.key==='infl_peak'){ a=fget(w,iso,'infl','peak_to_end_plus5'); return a?[a[1],T('peak in')+' '+a[0]]:null; }
  if(m.key==='bal_base'){ a=fget(w,iso,'bal','baseline'); return a?[a[1],''+a[0]]:null; }
  return null;
}
function hasAny(iso){ var k=key(iso); return !!(((ROLES[WAR]||{})[iso])||((FISC[WAR]||{})[iso])||((FIN[WAR]||{})[k])); }
function mapValues(){
  var m=curMetric(), out={locs:[],z:[],text:[],base:[],baseText:[],rows:[]};
  ISOS.forEach(function(iso){
    var v=metricValue(m,iso);
    if(v){ out.locs.push(iso); out.z.push(v[0]); out.rows.push([iso,v]);
      out.text.push('<b>'+esc(nm(iso))+'</b><br>'+(m.cat? esc(v[1]) : esc(T(m.label))+': '+nf(v[0])+' '+esc(T(m.unit))+(v[1]?'<br><i>'+esc(v[1])+'</i>':''))); }
    else if(hasAny(iso)){ out.base.push(iso); out.baseText.push('<b>'+esc(nm(iso))+'</b><br>'+esc(T('data exists for this war, but not for this metric'))); }
  });
  return out;
}
function legendHTML(){
  var present={}; Object.keys(ROLES[WAR]||{}).forEach(function(i){ present[ROLES[WAR][i][0]]=1; });
  return ROLE_ORDER.filter(function(r){return present[r];}).map(function(r){ return '<span><i style="background:'+ROLE_COLOR[roleIdx(r)]+'"></i>'+esc(T(r))+'</span>'; }).join('');
}
function draw(){
  var m=curMetric(), v=mapValues(), gd=document.getElementById('map'), w=warObj();
  Plotly.restyle(gd,{locations:[v.base],z:[v.base.map(function(){return 0;})],text:[v.baseText]},[0]);
  var up={locations:[v.locs],z:[v.z],text:[v.text],showscale:[!m.cat]};
  if(m.cat){ up.colorscale=[stepScale(ROLE_ORDER.length)]; up.zmin=[0]; up.zmax=[ROLE_ORDER.length]; }
  else { up.colorscale=[CS[m.cs]]; up.zmin=[m.zmin]; up.zmax=[m.zmax]; up['colorbar.title.text']=T(m.unit); }
  Plotly.restyle(gd,up,[1]);
  document.getElementById('how').innerHTML='<b>'+esc(wname(w))+' '+w.onset+'-'+w.end+'.</b> '+esc(T(m.how))+(m.cat?' <span id="leg">'+legendHTML()+'</span>':'');
  writeState();
}

// ---- small SVG line charts
function median(a){ var s=a.slice().sort(function(x,y){return x-y;}), n=s.length; return n%2? s[(n-1)/2] : (s[n/2-1]+s[n/2])/2; }
function groupMedian(ind,pred){
  var w=warObj(), lo=Math.max(Y0,w.onset-6), hi=Math.min(Y1,w.end+10), out=[];
  for(var y=lo;y<=hi;y++){ var vals=[]; Object.keys(ROLES[WAR]||{}).forEach(function(iso){
      if(!pred(ROLES[WAR][iso][0])) return; var s=SER[iso]&&SER[iso][ind]; var v=s?s[y-Y0]:null; if(v!==null&&v!==undefined) vals.push(v); });
    out.push([y, vals.length>=2?median(vals):null]); }
  return out;
}
function ownSeries(iso,ind){
  var w=warObj(), lo=Math.max(Y0,w.onset-6), hi=Math.min(Y1,w.end+10), out=[], s=SER[iso]&&SER[iso][ind];
  for(var y=lo;y<=hi;y++){ var v=s?s[y-Y0]:null; out.push([y,(v===undefined)?null:v]); }
  return out;
}
function svgChart(lines,W,H){
  var w=warObj(), lo=Math.max(Y0,w.onset-6), hi=Math.min(Y1,w.end+10), mn=0, mx=0, any=false;
  lines.forEach(function(l){ l.pts.forEach(function(p){ if(p[1]!==null){ any=true; mn=Math.min(mn,p[1]); mx=Math.max(mx,p[1]); } }); });
  if(!any) return '<p class="muted">'+esc(T('No JST series for this country.'))+'</p>';
  if(mx===mn) mx=mn+1; var L=34, R=6, Tp=6, B=16;
  function X(y){ return L+(y-lo)/(hi-lo)*(W-L-R); } function Yp(v){ return Tp+(1-(v-mn)/(mx-mn))*(H-Tp-B); }
  var s='<svg width="'+W+'" height="'+H+'" role="img">';
  s+='<rect x="'+X(Math.max(w.onset,lo))+'" y="'+Tp+'" width="'+(X(Math.min(w.end,hi))-X(Math.max(w.onset,lo)))+'" height="'+(H-Tp-B)+'" fill="#f3d9d6" opacity="0.7"/>';
  if(mn<0&&mx>0) s+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+Yp(0)+'" y2="'+Yp(0)+'" stroke="#bbb"/>';
  lines.forEach(function(l){ var seg=[]; function flush(){ if(seg.length>1) s+='<polyline fill="none" stroke="'+l.color+'" stroke-width="'+(l.w||1.6)+'"'+(l.dash?' stroke-dasharray="4 3"':'')+' points="'+seg.join(' ')+'"/>'; else if(seg.length===1){ var q=seg[0].split(','); s+='<circle cx="'+q[0]+'" cy="'+q[1]+'" r="1.8" fill="'+l.color+'"/>'; } seg=[]; }
    l.pts.forEach(function(p){ if(p[1]===null){ flush(); } else { seg.push(X(p[0]).toFixed(1)+','+Yp(p[1]).toFixed(1)); } }); flush(); });
  s+='<text x="2" y="'+(Tp+8)+'">'+nf(mx)+'</text><text x="2" y="'+(H-B)+'">'+nf(mn)+'</text><text x="'+L+'" y="'+(H-3)+'">'+lo+'</text><text x="'+(W-R-22)+'" y="'+(H-3)+'">'+hi+'</text></svg>';
  return s;
}
function chartBlock(label,ind,iso){
  var lines=[], isB=function(r){return r==='Belligerent';}, isN=function(r){return r==='Neutral';};
  if(iso){ lines.push({pts:ownSeries(iso,ind),color:'#14202e',w:2}); }
  lines.push({pts:groupMedian(ind,isB),color:'#c0392b',dash:true,w:1.3}); lines.push({pts:groupMedian(ind,isN),color:'#2e86c1',dash:true,w:1.3});
  var h='<div class="muted" style="margin-top:6px">'+esc(T(label))+'</div>'+svgChart(lines,410,104);
  return h;
}
function chartLegend(iso){ return '<div class="muted" style="font-size:11px">'+(iso?'<span style="color:#14202e">&#9632;</span> '+esc(nm(iso))+' &nbsp;':'')+'<span style="color:#c0392b">- - -</span> '+esc(T('median, belligerents'))+' &nbsp;<span style="color:#2e86c1">- - -</span> '+esc(T('median, neutrals'))+' &nbsp;<span style="background:#f3d9d6">&nbsp;&nbsp;</span> '+esc(T('war years'))+'</div>'; }

// ---- panel pieces
var FROWS=[['debt','Public debt / GDP','% of GDP','debt'],['rev','Revenue / GDP','% of GDP','rev'],['exp','Spending / GDP','% of GDP','exp'],['bal','Balance (revenue - spending)','% of GDP','bal'],['infl','CPI inflation','% a year','infl'],['lr','Long-term bond yield','% a year','lr']];
var JSTID={debt:'JST_R6_jst_debt_gdp_pct',rev:'JST_R6_jst_revenue_pct_gdp',exp:'JST_R6_jst_expenditure_pct_gdp',infl:'JST_R6_jst_inflation_pct',lr:'JST_R6_jst_long_rate_pct',bal:'DERIVED_WARFISCAL'};
var PEAKPT={debt:'peak_to_end_plus5',exp:'peak_during_war',infl:'peak_to_end_plus5'};
function fiscTable(iso){
  var w=warObj(), f=(FISC[WAR]||{})[iso]; if(!f) return '<p class="muted">'+esc(T('No JST fiscal series for this country in this war (JST covers 18 countries).'))+'</p>';
  var h='<table><tr><th></th><th class="v">'+esc(T('year before'))+'<br>'+(w.onset-1)+'</th><th class="v">'+esc(T('onset'))+'<br>'+w.onset+'</th><th class="v">'+esc(T('peak'))+'</th><th class="v">'+esc(T('end'))+'<br>'+w.end+'</th><th class="v">'+esc(T('end + 5'))+'<br>'+(w.end+5)+'</th></tr>';
  FROWS.forEach(function(r){ var d=f[r[0]]; if(!d) return;
    function cell(pt){ var x=d[pt]; return '<td class="v">'+(x?nf(x[1]):'<span class="muted">'+esc(T('n.a.'))+'</span>')+'</td>'; }
    var pk=PEAKPT[r[0]]&&d[PEAKPT[r[0]]];
    h+='<tr><td>'+esc(T(r[1]))+fnLink(JSTID[r[0]])+'<br><span class="muted">'+esc(T(r[2]))+'</span></td>'+cell('baseline')+cell('onset')+'<td class="v">'+(pk?nf(pk[1])+'<br><span class="muted">'+pk[0]+'</span>':'<span class="muted">-</span>')+'</td>'+cell('end')+cell('end_plus5')+'</tr>'; });
  return h+'</table>';
}
function finVal(r){
  if(r.v!==null) return nf(r.v);
  if(r.lo!==null&&r.hi!==null) return nf(r.lo)+T(' to ')+nf(r.hi);
  if(r.hi!==null) return T('at most')+' '+nf(r.hi);
  if(r.lo!==null) return T('at least')+' '+nf(r.lo);
  return T('n.a.');
}
function finRowHTML(r){
  var per=r.pr ? r.pr : (r.ye!==''&&r.ye!==r.y ? r.y+'-'+r.ye : ''+r.y), tags='';
  if(r.cf) tags+='<span class="cf" title="'+esc(T('Sources disagree on this figure'))+'"> &#9888;</span>';
  if(r.dv) tags+='<span class="tag">'+esc(T('derived'))+'</span>';
  if(r.ck) tags+='<span class="tag" style="color:#2b7a4b;border-color:#2b7a4b" title="'+esc(T('checked against the page'))+'">&#10003;</span>';
  else tags+='<span class="tag warn" title="'+esc(T('not yet checked against the page'))+'">?</span>';
  if(r.c==='low') tags+='<span class="tag warn">'+esc(T('low'))+'</span>';
  var alt=''; if(r.alt!==null&&r.v!==null){ var d=r.v-r.alt; alt='<br><span class="muted">'+esc(T('JST gives'))+' '+nf(r.alt)+(Math.abs(d)>3?' <span class="cf">('+(d>0?'+':'')+nf(d)+')</span>':'')+'</span>'; }
  return '<tr><td>'+(r.sd?'<b>'+esc(T(r.sd))+':</b> ':'')+esc(r.d)+' <span class="muted">'+esc(per)+'</span>'+(r.n?'<br><span class="muted">'+esc(r.n)+'</span>':'')+alt+'</td><td class="v">'+esc(finVal(r))+'<br><span class="muted">'+esc(r.u)+'</span></td><td class="v">'+tags+fnLinkR(r.s,r.p,r.t)+'</td></tr>';
}
function finBlock(rows){
  var h='', nconf=rows.filter(function(r){return r.cf;}).length;
  THEMES.forEach(function(th,ti){ var list=rows.filter(function(r){return r.th===ti;}); if(!list.length) return;
    h+='<details'+(list.length<=8?' open':'')+'><summary>'+esc(T(th))+' ('+esc(list.length===1 ? T('1 figure') : TF('{n} figures',{n:list.length}))+')</summary><table>'+list.map(finRowHTML).join('')+'</table></details>'; });
  return (nconf?'<p class="warn">&#9888; '+esc(TF('{n} figures here are contradicted by another source; both are shown.',{n:nconf}))+'</p>':'')+h;
}
function rankHTML(){
  var m=curMetric(); if(m.cat) return '';
  var v=mapValues().rows.slice().sort(function(a,b){return b[1][0]-a[1][0];}); if(!v.length) return '';
  var mx=Math.max.apply(null,v.map(function(r){return Math.abs(r[1][0]);}))||1;
  return '<h4>'+esc(T('Ranking'))+': '+esc(T(m.label))+'</h4>'+v.map(function(r){ return '<div class="rk" onclick="showPanel(\''+r[0]+'\')"><span class="nm">'+esc(nm(r[0]))+'</span><span class="br" style="width:'+Math.round(Math.abs(r[1][0])/mx*120)+'px;'+(r[1][0]<0?'background:#2e86c1':'')+'"></span><span>'+nf(r[1][0])+'</span></div>'; }).join('');
}
function homeHTML(){
  var w=warObj(), h='<h3>'+esc(wname(w))+'</h3><div class="muted">'+w.onset+'-'+w.end+' &middot; '+esc(T(w.type))+'</div>';
  h+='<p class="muted" style="font-size:12px">'+esc(T('Dates:'))+' '+esc(w.status)+fnLink('COW_WAR_V4')+(w.note?'<br>'+esc(w.note):'')+'</p>';
  h+='<h4>'+esc(T('Click a country'))+'</h4><p class="muted">'+esc(T('The map shows the metric chosen above. Blue-grey countries have data for this war but not for this metric. Charts and figures appear here when you click a country.'))+'</p>';
  h+='<h4>'+esc(T('Public debt / GDP: belligerents against neutrals'))+'</h4>'+chartBlock('Public debt / GDP, median of countries with data (JST)','debt',null)+chartLegend(null);
  if(TOT[WAR]&&TOT[WAR].length){ h+='<h4>'+esc(T('War-wide totals'))+'</h4>'+finBlock(TOT[WAR]); }
  h+=rankHTML();
  h+='<p class="muted" style="font-size:11px">'+esc(T('Descriptions of transcribed figures, table titles and source notes are kept in English: they are citations.'))+'</p>';
  return h;
}
function panelHTML(iso){
  LASTISO=iso; var k=key(iso), w=warObj(), r=(ROLES[WAR]||{})[iso], rows=(FIN[WAR]||{})[k]||[], name=nm(iso);
  var h='<h3>'+esc(name)+'</h3>';
  if(!r && !rows.length && !(FISC[WAR]||{})[iso]) return h+'<p class="muted">'+esc(TF('Nothing in the database for {name} in this war yet.',{name:name}))+'</p>'+homeHTML();
  if(r){ h+='<span class="badge" style="background:'+ROLE_COLOR[roleIdx(r[0])]+'">'+esc(T(r[0]))+'</span> '+(r[1]?'<span class="muted">'+esc(T(r[1]))+'</span> ':'')+'<span class="muted">'+esc(TF('entered {y}',{y:r[2]}))+'</span>'+(r[3]?'<br><span class="muted">'+esc(r[3])+'</span>':''); }
  var m=curMetric(), mv=metricValue(m,iso); if(mv && !m.cat) h+='<p><b>'+esc(T(m.label))+'</b>: <b>'+nf(mv[0])+'</b> '+esc(T(m.unit))+(mv[1]?' <span class="muted">('+esc(mv[1])+')</span>':'')+'</p>';
  h+='<h4>'+esc(T('Fiscal state at fixed points'))+'</h4>'+fiscTable(iso);
  if((FISC[WAR]||{})[iso]||SER[iso]){ h+='<h4>'+esc(T('Time series'))+'</h4>'+chartBlock('Public debt / GDP (%)','debt',iso)+chartBlock('Government spending / GDP (%)','exp',iso)+chartBlock('CPI inflation (% a year)','infl',iso)+chartLegend(iso); }
  if(rows.length){ h+='<h4>'+esc(T('How the war was paid for: transcribed figures'))+'</h4>'+finBlock(rows); }
  else { h+='<p class="muted">'+esc(T('No financing figures transcribed for this country in this war yet.'))+'</p>'; }
  h+='<p style="margin-top:10px"><button class="b" onclick="window.parent.postMessage({go:\'debt\',iso:\''+iso+'\'},\'*\')">'+esc(T('Open sovereign debt map'))+'</button> <button class="b" onclick="window.parent.postMessage({go:\'score\',iso:\''+iso+'\'},\'*\')">'+esc(T('Open scorecard'))+'</button></p>';
  h+='<p class="muted" style="font-size:11px">'+esc(T('Descriptions of transcribed figures, table titles and source notes are kept in English: they are citations.'))+'</p>';
  return h;
}
function showPanel(iso){ document.getElementById('panel').innerHTML=panelHTML(iso); document.getElementById('panel').scrollTop=0; writeState(); }
function showHome(){ LASTISO=null; document.getElementById('panel').innerHTML=homeHTML(); writeState(); }

// ---- selectors, state, search, csv
function buildWarSel(){ var s=document.getElementById('war'); s.innerHTML=''; WARS.forEach(function(w,i){ var o=document.createElement('option'); o.textContent=wname(w)+' '+w.onset+'-'+w.end; o.value=w.id; s.appendChild(o); if(w.id===WAR) s.selectedIndex=i; }); }
function buildMetricSel(keepKey){ var s=document.getElementById('metric'); s.innerHTML=''; var av=availMetrics(), idx=0;
  av.forEach(function(m,i){ var o=document.createElement('option'); o.textContent=T(m.label); s.appendChild(o); if(m.key===keepKey) idx=i; }); s.selectedIndex=idx; }
function writeState(){ try{ var h='w='+WAR+'&m='+curMetric().key+(LASTISO?'&c='+LASTISO:''); history.replaceState(null,'','#'+h); }catch(e){} }
function readState(){ try{ var o={}; location.hash.slice(1).split('&').forEach(function(p){ var a=p.split('='); if(a[0]) o[a[0]]=a[1]; }); return o; }catch(e){ return {}; } }
function buildSearch(){ var dl=document.getElementById('clist'); dl.innerHTML=''; ISOS.forEach(function(i){ if(!hasAny(i)) return; var o=document.createElement('option'); o.value=cname(i,NAMES[i]); dl.appendChild(o); }); document.getElementById('q').placeholder=T('Search a country'); }
document.getElementById('q').oninput=function(){ var v=this.value.trim().toLowerCase(); if(!v) return;
  ISOS.forEach(function(i){ if(i.toLowerCase()===v||(NAMES[i]||'').toLowerCase()===v||cname(i,NAMES[i]).toLowerCase()===v){ showPanel(i); } }); };
document.getElementById('war').onchange=function(){ WAR=this.value; var k=curMetric().key; buildMetricSel(k); draw(); if(LASTISO&&hasAny(LASTISO)){ showPanel(LASTISO); } else { showHome(); } buildSearch(); };
document.getElementById('metric').onchange=function(){ draw(); if(LASTISO){ showPanel(LASTISO); } else { showHome(); } };
var world=true;
document.getElementById('scope').onclick=function(){ world=!world; Plotly.relayout(document.getElementById('map'),{'geo.scope':world?'world':'europe'}); };
document.getElementById('csv').onclick=function(){
  var m=curMetric(), v=mapValues(), lines=['iso3,country,war,metric,value,unit,detail'];
  v.rows.forEach(function(r){ lines.push([r[0],'"'+(NAMES[r[0]]||'').replace(/"/g,'""')+'"',WAR,m.key,m.cat?'':r[1][0],'"'+m.unit+'"','"'+String(r[1][1]).replace(/"/g,'""')+'"'].join(',')); });
  try{ var a=document.createElement('a'); a.href=URL.createObjectURL(new Blob([lines.join('\n')],{type:'text/csv'})); a.download='wars_'+WAR+'_'+m.key+'.csv'; document.body.appendChild(a); a.click(); document.body.removeChild(a); }catch(e){}
};
document.getElementById('link').onclick=function(){ try{ navigator.clipboard.writeText(location.href); this.textContent=T('Copied'); var b=this; setTimeout(function(){ b.textContent=T('Copy link'); },1500); }catch(e){} };
var gd=document.getElementById('map');
gd.on('plotly_click',function(ev){ if(ev.points&&ev.points.length){ showPanel(ev.points[0].location); } });
window.addEventListener('message',function(e){ if(e.data&&e.data.showIso){ showPanel(e.data.showIso); } });
window.onLang=function(){
  document.title=T('Wars: Who Could Afford Them'); buildWarSel(); var k=curMetric().key; buildMetricSel(k); buildSearch(); draw();
  document.getElementById('link').textContent=T('Copy link');
  if(LASTISO){ showPanel(LASTISO); } else { document.getElementById('panel').innerHTML=homeHTML(); }
  document.getElementById('pop').style.display='none';
};
function boot(){
  var st=readState(); if(st.w){ WARS.forEach(function(w){ if(w.id===st.w) WAR=w.id; }); }
  buildWarSel(); buildMetricSel(st.m||'role'); if(st.c&&ISOS.indexOf(st.c)>=0) LASTISO=st.c;
  initLang();
}
if(document.readyState==='complete'){ boot(); } else { window.addEventListener('load', boot); }
</script></body></html>"""


def main():
    import plotly.graph_objects as go

    folder = Path(FOLDER_OVERRIDE) if FOLDER_OVERRIDE else find_folder()
    print("Reading data from:", folder)
    P = prepare(folder)
    fig = go.Figure()
    fig.add_trace(go.Choropleth(locations=[], z=[], locationmode="ISO-3", showscale=False, colorscale=[[0, "#c9d4e3"], [1, "#c9d4e3"]],
                                hovertemplate="%{text}<extra></extra>", text=[], marker_line_width=0.4))
    fig.add_trace(go.Choropleth(locations=[], z=[], locationmode="ISO-3", colorscale="YlOrRd", hovertemplate="%{text}<extra></extra>",
                                text=[], marker_line_width=0.4, colorbar=dict(title="", len=0.6)))
    fig.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=720,
                      geo=dict(scope="world", showframe=False, showcoastlines=True, coastlinecolor="#99a", projection_type="natural earth",
                               landcolor="#eeeeee", bgcolor="rgba(0,0,0,0)", showcountries=True, countrycolor="#bbb"))
    div = fig.to_html(full_html=False, include_plotlyjs=True, div_id="map")
    j = lambda o: json.dumps(o, separators=(",", ":"), ensure_ascii=False)
    page = (PAGE.replace("__FIG__", div).replace("__WARS__", j(P["wars"])).replace("__ROLES__", j(P["roles"])).replace("__FISC__", j(P["fisc"]))
            .replace("__SER__", j(P["ser"])).replace("__FIN__", j(P["fin"])).replace("__TOT__", j(P["tot"])).replace("__XM__", j(P["xm"]))
            .replace("__CITES__", j(P["cites"])).replace("__NAMES__", j(P["names"])).replace("__ISOS__", j(P["isos"])).replace("__ALIAS__", j(ALIAS))
            .replace("__NOTE__", j(NOTE)).replace("__ROLE_ORDER__", j(ROLE_ORDER)).replace("__ROLE_COLOR__", j(ROLE_COLOR)).replace("__THEMES__", j(THEMES))
            .replace("__Y0__", str(Y0)).replace("__Y1__", str(Y1))
            .replace("__SELCSS__", SELECTOR_CSS).replace("__CORE__", core_js(TR_WARS, iso_codes=set(P["isos"]) | set(P["names"]))))
    site = folder / "site"; site.mkdir(exist_ok=True)
    out = site / "wars_map.html"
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
