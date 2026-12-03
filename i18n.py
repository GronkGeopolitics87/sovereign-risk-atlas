"""
i18n.py - shared English / Portuguese / Spanish / Basque language toggle for ALL maps (debt, WWII, Stalingrad airlift, tab shell).

Keep this file (and i18n_names.py) in the SAME folder as the map scripts. Nothing to run here.

How it works
  * Every page gets the same small JavaScript block (JS_CORE). English is the default and the KEY: the page text is written in
    English and looked up in a dictionary {english text: (portuguese, spanish)}; if a phrase is missing the English shows.
  * The chosen language is remembered in the browser (localStorage, wrapped in try/except) and kept in sync between the tab
    page (index.html) and the map inside it with postMessage.
  * Country names come from the Unicode CLDR (via the Babel package), see i18n_names.py.
  * Text that comes from the DATA (the book's table titles, source notes, definitions written by the data publishers) stays in
    its original language: it is a citation, and translating a citation would change what was cited.

Translations in this file were written by Claude, not by a professional translator. Review them (you read Spanish at C1);
phrases marked  # REVIEW  are the ones I am least sure of. To fix one, edit the pair here and re-run the map script.
"""
import json

try:
    from i18n_names import NAMES as COUNTRY_NAMES
except ImportError:          # the page still works in English
    COUNTRY_NAMES = {}
try:
    from i18n_eu import PHRASES as EU_PHRASES, NAMES as EU_NAMES   # Basque (Euskara), see i18n_eu.py
except ImportError:          # without it the Basque option shows English
    EU_PHRASES, EU_NAMES = {}, {}

LANGS = [("en", "English"), ("pt", "Português"), ("es", "Español"), ("eu", "Euskara")]

# --------------------------------------------------------------------------------------------------
# JavaScript shared by every page.  Placeholders: __TR__ (phrase dictionary as JSON).
# A page defines   window.onLang = function(){ ... }   to redraw anything built by script.
# --------------------------------------------------------------------------------------------------
JS_CORE = r"""
var LANG = 'en';
var TR = __TR__;
var CN = __CN__;
var LI = {pt:0, es:1, eu:2};   // position of each language in a dictionary entry [pt, es, eu]
function T(s){ if(LANG==='en') return s; var e = TR[s]; return (e && e[LI[LANG]]) || s; }
function TF(s, o){ s = T(s); for(var k in o){ s = s.split('{'+k+'}').join(o[k]); } return s; }
function LOC(){ return {en:'en-US', pt:'pt-BR', es:'es-ES', eu:'eu-ES'}[LANG]; }
function cname(iso, fallback){ var e = CN[iso]; return (LANG!=='en' && e && e[LI[LANG]]) || fallback || iso; }
function NUM(v, d){ if(d===undefined) d = 1; return v.toLocaleString(LOC(), {minimumFractionDigits: d, maximumFractionDigits: d}); }
var UNITW = {en:{bn:'bn', tn:'tn', mn:'mn'}, pt:{bn:'bi', tn:'tri', mn:'mi'}, es:{bn:'mm', tn:'bil.', mn:'M'}, eu:{bn:'mm', tn:'bil.', mn:'M'}};
function U(k){ return UNITW[LANG][k]; }
function lsGet(){ try{ return localStorage.getItem('atlas_lang'); }catch(e){ return null; } }
function lsPut(l){ try{ localStorage.setItem('atlas_lang', l); }catch(e){} }
function applyStatic(){
  document.documentElement.lang = LANG;
  var els = document.querySelectorAll('[data-t]');
  for(var i=0;i<els.length;i++){ var el = els[i];
    if(!el.hasAttribute('data-en')) el.setAttribute('data-en', el.innerHTML);
    el.innerHTML = T(el.getAttribute('data-en')); }
  var tt = document.querySelectorAll('[data-tt]');
  for(var j=0;j<tt.length;j++){ var e2 = tt[j];
    if(!e2.hasAttribute('data-ten')) e2.setAttribute('data-ten', e2.getAttribute('data-tt'));
    e2.setAttribute('title', T(e2.getAttribute('data-ten'))); }
}
function setLang(l, fromOutside){
  if(['en','pt','es','eu'].indexOf(l) < 0) return;
  LANG = l; lsPut(l);
  var s = document.getElementById('langsel'); if(s) s.value = l;
  applyStatic();
  if(window.onLang) window.onLang();
  if(!fromOutside && window.parent !== window){ try{ window.parent.postMessage({lang:l}, '*'); }catch(e){} }
}
window.addEventListener('message', function(e){ if(e.data && e.data.setLang){ setLang(e.data.setLang, true); } });
function initLang(){
  var l = lsGet();
  if(!l){ var n = (navigator.language || 'en').slice(0,2); l = (n==='pt' || n==='es' || n==='eu') ? n : 'en'; }
  var slot = document.getElementById('langslot');
  if(slot){
    var s = document.createElement('select'); s.id = 'langsel'; s.setAttribute('aria-label', 'Language');
    __LANGOPTS__.forEach(function(p){ var o = document.createElement('option'); o.value = p[0]; o.textContent = p[1]; s.appendChild(o); });
    s.onchange = function(){ setLang(this.value, false); };
    slot.appendChild(s);
    if(window.parent !== window) slot.style.display = 'none';   // inside the tab page the tab bar holds the selector
  }
  setLang(l, true);
  if(window.parent !== window){ try{ window.parent.postMessage({hello:1}, '*'); }catch(e){} }
}
"""

SELECTOR_CSS = "#langslot{margin-left:auto;font-size:12px}#langslot select{font-size:12px;padding:3px 6px;border-radius:5px}"


def tr_json(*dicts):
    """Merge phrase dictionaries {english: (pt, es)} into one JSON object {english: [pt, es, eu]} (Basque from i18n_eu.py)."""
    out = {}
    for d in dicts:
        for k, v in d.items():
            out[k] = list(v)[:2] + [EU_PHRASES.get(k, "")]
    return json.dumps(out, ensure_ascii=False, separators=(",", ":"))


def core_js(*dicts, iso_codes=None):
    """JS block with the phrase dictionaries and country names (only for iso_codes if given) filled in."""
    cn = {k: [v["pt"], v["es"], EU_NAMES.get(k, "")] for k, v in COUNTRY_NAMES.items() if iso_codes is None or k in iso_codes}
    return (JS_CORE.replace("__TR__", tr_json(*dicts)).replace("__CN__", json.dumps(cn, ensure_ascii=False, separators=(",", ":")))
            .replace("__LANGOPTS__", json.dumps([list(x) for x in LANGS])))


# --------------------------------------------------------------------------------------------------
# Tab page (index.html)
# --------------------------------------------------------------------------------------------------
INDEX_TR = {
    "Sovereign Debt Today and Since 1870": ("Dívida soberana hoje e desde 1870", "Deuda soberana hoy y desde 1870"),
    "WWII: Who Paid for Germany's War": ("Segunda Guerra: quem pagou a guerra da Alemanha", "Segunda Guerra Mundial: quién pagó la guerra de Alemania"),
    "Sovereign Risk Atlas": ("Atlas de Risco Soberano", "Atlas de Riesgo Soberano"),
    "Debt, reserves, rates and fundamentals for every country, with a year slider, a formula builder and sources for every number.":
        ("Dívida, reservas, juros e fundamentos econômicos de cada país, com controle deslizante de ano, construtor de fórmulas e fontes para cada número.",
         "Deuda, reservas, tipos de interés y fundamentos de cada país, con control deslizante de año, constructor de fórmulas y fuentes para cada cifra."),
    "Occupation costs as a share of GDP, how they were financed (taxes, debt, money), clearing balances and forced labor, "
    "1939-45. Data from Scherner and White (eds.), Paying for Hitler's War.":
        ("Custos de ocupação como parcela do PIB, como foram financiados (impostos, dívida, emissão de moeda), saldos de compensação (clearing) e trabalho forçado, "
         "1939-45. Dados de Scherner e White (orgs.), Paying for Hitler's War.",
         "Costes de ocupación como proporción del PIB, cómo se financiaron (impuestos, deuda, emisión de dinero), saldos de compensación (clearing) y trabajo forzoso, "
         "1939-45. Datos de Scherner y White (eds.), Paying for Hitler's War."),
    "Wars: Who Could Afford Them": ("Guerras: quem podia pagá-las", "Guerras: quién podía permitírselas"),
    "Country-Risk Scorecard": ("Painel de risco-país", "Panel de riesgo país"),
    "How the combatants of 1904-1950 financed their wars and what it did to public debt, with JST fiscal series, a role map and sourced financing figures.":
        ("Como os beligerantes de 1904-1950 financiaram suas guerras e o efeito sobre a dívida pública, com séries fiscais do JST, mapa de papéis e cifras de financiamento com fonte.",
         "Cómo los beligerantes de 1904-1950 financiaron sus guerras y qué hizo eso a la deuda pública, con series fiscales de JST, mapa de roles y cifras de financiación con fuente."),
    "Ten fiscal, external and price/credit indicators ranked across countries each year, with adjustable weights, a year slider and an honest back-test.":
        ("Dez indicadores fiscais, externos e de preços/crédito classificados entre países a cada ano, com pesos ajustáveis, controle de ano e um teste retroativo honesto.",
         "Diez indicadores fiscales, externos y de precios/crédito clasificados entre países cada año, con pesos ajustables, control de año y una prueba retrospectiva honesta."),
    "This map has not been built yet.": ("Este mapa ainda não foi gerado.", "Este mapa todavía no se ha generado."),
}

INDEX = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>__TITLE__</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
html,body{margin:0;height:100%;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
#bar{display:flex;align-items:center;gap:6px;padding:6px 12px;background:#14202e;color:#fff;height:40px;box-sizing:border-box}
#bar .brand{font-weight:700;margin-right:14px;font-size:14px;white-space:nowrap}
#bar button{border:0;background:#2a3a4d;color:#dbe5f0;padding:7px 14px;border-radius:6px 6px 0 0;cursor:pointer;font-size:13px}
#bar button.on{background:#fff;color:#14202e;font-weight:600}
__SELCSS__
#frame{width:100%;height:calc(100% - 40px);border:0;display:block}
</style></head><body>
<div id="bar"><span class="brand" id="brand"></span><span id="langslot"></span></div>
<iframe id="frame" title="map"></iframe>
<script>
var MAPS = __MAPS__, TITLE = __TITLEJSON__, CUR = null, PENDING = null;
__CORE__
var bar = document.getElementById('bar'), fr = document.getElementById('frame');
function show(k){
  CUR = k;
  for(var i=0;i<MAPS.length;i++){ if(MAPS[i].key===k){ fr.src = MAPS[i].file; } }
  var b = bar.querySelectorAll('button'); for(var j=0;j<b.length;j++){ b[j].className = (b[j].dataset.k===k)?'on':''; }
  try{ history.replaceState(null,'','#'+k); }catch(e){}
}
MAPS.forEach(function(m){ var b=document.createElement('button'); b.dataset.k=m.key; b.onclick=function(){show(m.key);}; bar.insertBefore(b, document.getElementById('langslot')); });
function tell(){ try{ fr.contentWindow.postMessage({setLang:LANG}, '*'); }catch(e){} }
window.onLang = function(){
  document.getElementById('brand').textContent = T(TITLE);
  var b = bar.querySelectorAll('button'); for(var j=0;j<b.length;j++){ b[j].textContent = T(MAPS[j].title); }
  tell();
};
window.addEventListener('message', function(e){
  var d = e.data || {};
  if(d.go){ PENDING = d.iso || null; show(d.go); }
  else if(d.hello){ tell(); if(PENDING){ try{ fr.contentWindow.postMessage({showIso:PENDING}, '*'); }catch(e){} PENDING = null; } }                                   // a map has loaded: give it the current language
  else if(d.lang){ LANG = d.lang; lsPut(LANG); var s=document.getElementById('langsel'); if(s) s.value=LANG; window.onLang(); }
});
initLang();
var start = location.hash.slice(1); if(!MAPS.some(function(m){return m.key===start;})) start = MAPS[0].key; show(start);
</script></body></html>"""

PLACEHOLDER = """<!doctype html><html><head><meta charset="utf-8"><title>__T__</title>
<style>body{font-family:system-ui,sans-serif;display:flex;align-items:center;justify-content:center;height:100vh;margin:0;background:#f4f6f8;color:#14202e}
div{max-width:560px;padding:28px;text-align:center}h2{margin:0 0 10px}p{color:#556;line-height:1.5}</style></head>
<body><div><h2 data-t>__T__</h2><p data-t>__B__</p><p><i data-t>This map has not been built yet.</i></p></div>
<script>__CORE__
initLang();</script></body></html>"""


def write_site(folder, maps, title="Sovereign Risk Atlas"):
    """Write site/index.html (tab page with the language selector) and placeholder pages for maps not built yet.
    maps = list of (key, tab title, file in site/, one-line description). Returns the path of index.html."""
    from pathlib import Path
    site = Path(folder) / "site"
    site.mkdir(exist_ok=True)
    core = core_js(INDEX_TR)
    for key, t, f, blurb in maps:
        if not (site / f).exists():
            (site / f).write_text(PLACEHOLDER.replace("__CORE__", core).replace("__T__", t).replace("__B__", blurb), encoding="utf-8")
    idx = site / "index.html"
    html = (INDEX.replace("__CORE__", core).replace("__SELCSS__", SELECTOR_CSS).replace("__TITLE__", title)
            .replace("__TITLEJSON__", json.dumps(title))
            .replace("__MAPS__", json.dumps([{"key": k, "title": t, "file": f} for k, t, f, _ in maps])))
    idx.write_text(html, encoding="utf-8")
    return idx


# ONE registry of the maps shown as tabs: key, tab title, file in site/, one-line description.
# To add a map later: have its script write site/<name>.html and add one line here (and its phrases to INDEX_TR above).
MAPS = [
    ("debt", "Sovereign Debt Today and Since 1870", "debt_map.html",
     "Debt, reserves, rates and fundamentals for every country, with a year slider, a formula builder and sources for every number."),
    ("ww2", "WWII: Who Paid for Germany's War", "ww2_extraction_map.html",
     "Occupation costs as a share of GDP, how they were financed (taxes, debt, money), clearing balances and forced labor, "
     "1939-45. Data from Scherner and White (eds.), Paying for Hitler's War."),
    ("wars", "Wars: Who Could Afford Them", "wars_map.html",
     "How the combatants of 1904-1950 financed their wars and what it did to public debt, with JST fiscal series, a role map and sourced financing figures."),
    ("score", "Country-Risk Scorecard", "scorecard_map.html",
     "Ten fiscal, external and price/credit indicators ranked across countries each year, with adjustable weights, a year slider and an honest back-test."),
]


def build_site(folder, title="Sovereign Risk Atlas"):
    return write_site(folder, MAPS, title)
