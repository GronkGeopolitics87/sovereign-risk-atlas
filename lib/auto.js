/* i18n_auto.js - translates whatever a page still shows in English, after the page has drawn it.
   The older pages translate phrase by phrase in their own code (i18n.py). This covers the rest: it reads each block of text, turns
   numbers and dates into marks, looks the sentence up in AUTOTR (from lib/auto/<language>.js) and puts the numbers back in local form.
   In a phrase:  # number   @ date   $ money   <0>..</0> an element that stays, such as a link or bold text   <0/> one that is not translated
   A translation may use them in another order as #2, @1, $1.   ~ any words, such as a list of countries, translated on their own.   Text inside translate="no" (names of companies) is left alone. */
(function(){
var HAVE = ["es", "fr", "de", "pt", "ru", "zh", "ar", "he", "hi", "nl", "it", "el", "pl", "tr", "bn", "id", "ja", "vi", "sw", "ha", "tl", "ta", "yue", "fa"], HERE = {"es":["lib/auto/es.js?v=fc5e52396e","lib/auto/co-es.js?v=f6bfdf8196"],"fr":["lib/auto/fr.js?v=ea7af5cd51","lib/auto/co-fr.js?v=3a66f23fbd"],"de":["lib/auto/de.js?v=863b61575c","lib/auto/co-de.js?v=438e86127d"],"pt":["lib/auto/pt.js?v=72be22bd34","lib/auto/co-pt.js?v=56e7b1eb06"],"ru":["lib/auto/ru.js?v=fca8273f3a","lib/auto/co-ru.js?v=00b517959b"],"zh":["lib/auto/zh.js?v=7924606678","lib/auto/co-zh.js?v=007e136dd1"],"ar":["lib/auto/ar.js?v=7118030ad7","lib/auto/co-ar.js?v=723b733902"],"he":["lib/auto/he.js?v=69b493f6d1","lib/auto/co-he.js?v=230690de57"],"hi":["lib/auto/hi.js?v=7b31630a36","lib/auto/co-hi.js?v=d829fce5d2"],"nl":["lib/auto/nl.js?v=60c8c516c3","lib/auto/co-nl.js?v=18cd6df8be"],"it":["lib/auto/it.js?v=2948bd5e28","lib/auto/co-it.js?v=5df1e1d443"],"el":["lib/auto/el.js?v=78f2de6b9b","lib/auto/co-el.js?v=010e40da52"],"pl":["lib/auto/pl.js?v=ca7d4668e5","lib/auto/co-pl.js?v=36f7b7890e"],"tr":["lib/auto/tr.js?v=6a9b9c8559","lib/auto/co-tr.js?v=1e88824f19"],"bn":["lib/auto/bn.js?v=4640a6402d","lib/auto/co-bn.js?v=44d698b4c2"],"id":["lib/auto/id.js?v=858dd8cd92","lib/auto/co-id.js?v=293ce71ae2"],"ja":["lib/auto/ja.js?v=7c17bf38c4","lib/auto/co-ja.js?v=fe03d725b1"],"vi":["lib/auto/vi.js?v=2df17c9b9a","lib/auto/co-vi.js?v=7fc34f548e"],"sw":["lib/auto/sw.js?v=1169c3fbe9","lib/auto/co-sw.js?v=8fe5e44b13"],"ha":["lib/auto/ha.js?v=8757873505","lib/auto/co-ha.js?v=3bb998663c"],"tl":["lib/auto/tl.js?v=941822d8bc","lib/auto/co-tl.js?v=fb4e8cb3fb"],"ta":["lib/auto/ta.js?v=09721e243f","lib/auto/co-ta.js?v=ca72f20177"],"yue":["lib/auto/yue.js?v=1ad189f4f1","lib/auto/co-yue.js?v=b6d3de8e94"],"fa":["lib/auto/fa.js?v=e4b5dc8443","lib/auto/co-fa.js?v=c8a9fc9dcd"]}, L = 'en', D = null, GOT = {}, DONE = [], MISS = null, obs = null, CO = false;
var INL = {A:1,B:1,STRONG:1,I:1,EM:1,SPAN:1,BR:1,SMALL:1,SUP:1,SUB:1,ABBR:1,TSPAN:1,WBR:1,U:1,MARK:1};
var SKIP = {SCRIPT:1,STYLE:1,NOSCRIPT:1,TEXTAREA:1,IFRAME:1,CANVAS:1,PRE:1,CODE:1};
var LOCALE = {es:'es-ES',fr:'fr-FR',de:'de-DE',ru:'ru-RU',zh:'zh-CN',pt:'pt-BR',ar:'ar-u-nu-latn',he:'he-IL',hi:'hi-IN-u-nu-latn',nl:'nl-NL',it:'it-IT',el:'el-GR',pl:'pl-PL',tr:'tr-TR',
  bn:'bn-BD-u-nu-latn',id:'id-ID',ja:'ja-JP',vi:'vi-VN',sw:'sw-KE',ha:'en-NG',tl:'fil-PH',ta:'ta-IN-u-nu-latn',yue:'zh-HK',fa:'fa-IR-u-ca-gregory-nu-latn'}, COMMA = {es:'.',pt:'.',de:'.',fr:'\u202f',ru:'\u00a0',nl:'.',it:'.',el:'.',pl:'\u00a0',tr:'.',id:'.',vi:'.'};
var MUL = {es:{bn:'mil M',tn:'bill.',mn:'M'},pt:{bn:'bi',tn:'tri',mn:'mi'},fr:{bn:'Md',tn:'billions',mn:'M'},de:{bn:'Mrd.',tn:'Bio.',mn:'Mio.'},ru:{bn:'млрд',tn:'трлн',mn:'млн'},zh:{bn:'十亿',tn:'万亿',mn:'百万'},
  ar:{bn:'مليار',tn:'تريليون',mn:'مليون'},he:{bn:'מיליארד',tn:'טריליון',mn:'מיליון'},hi:{bn:'अरब',tn:'ट्रिलियन',mn:'मिलियन'},nl:{bn:'mld.',tn:'bln.',mn:'mln.'},it:{bn:'mld',tn:'mila mld',mn:'mln'},el:{bn:'δισ.',tn:'τρισ.',mn:'εκατ.'},pl:{bn:'mld',tn:'bln',mn:'mln'},tr:{bn:'milyar',tn:'trilyon',mn:'milyon'},
  bn:{bn:'বিলিয়ন',tn:'ট্রিলিয়ন',mn:'মিলিয়ন'},id:{bn:'miliar',tn:'triliun',mn:'juta'},ja:{bn:'億',tn:'兆',mn:'万'},vi:{bn:'tỷ',tn:'nghìn tỷ',mn:'triệu'},sw:{bn:'bilioni',tn:'trilioni',mn:'milioni'},ha:{bn:'biliyan',tn:'tiriliyan',mn:'miliyan'},tl:{bn:'bilyon',tn:'trilyon',mn:'milyon'},ta:{bn:'பில்லியன்',tn:'டிரில்லியன்',mn:'மில்லியன்'},yue:{bn:'億',tn:'萬億',mn:'萬'},fa:{bn:'میلیارد',tn:'تریلیون',mn:'میلیون'}};
var USD = {ru:'долл.',ar:'دولار',he:'דולר',hi:'डॉलर',pl:'USD',tr:'$',el:'$',bn:'ডলার',vi:'USD',ta:'டாலர்',fa:'دلار'}, RTL = {ar:1,he:1,fa:1};
var BEFORE = {id:'US$',tl:'US$',ha:'$',sw:'US$\u00a0'};      // the currency comes first
var MYRIAD = {zh:['万亿','亿','万','美元'],ja:['兆','億','万','ドル'],yue:['萬億','億','萬','美元']};      // counting in 10,000s; also: no space between sentences
var MON = 'January|February|March|April|May|June|July|August|September|October|November|December';
var TOK = new RegExp('(\\d{1,2} (?:'+MON+') \\d{4})|([−-]?(?:US)?\\$[\\d.,]*\\d(?: (?:bn|mn|tn|billion|million|trillion)\\b)?)|(\\d{4}-\\d\\d-\\d\\d|\\d+(?:[.,]\\d+)*)', 'g');
// right to left: a sign or percent mark stays with its number
function ltr(s){ return RTL[L] ? s.replace(/(^|[^\w\d.,%])([−+-]\d[\d.,]*%?)/g, '$1\u2066$2\u2069') : s; }
function num(s){ if(!COMMA[L] || (window.LOCNUM && window.LOCNUM[s]) || /^\d{4}-/.test(s) || !/[.,]/.test(s) || /\..*\./.test(s)) return s; return s.replace(/[.,]/g, function(c){ return c === ',' ? COMMA[L] : ','; }); }
function date(s){ var p = s.split(' '); if(L === 'ha') return p[0]+' '+'Janairu Faburairu Maris Afirilu Mayu Yuni Yuli Agusta Satumba Oktoba Nuwamba Disamba'.split(' ')[MON.split('|').indexOf(p[1])]+' '+p[2]; return new Date(Date.UTC(+p[2], MON.split('|').indexOf(p[1]), +p[0])).toLocaleDateString(LOCALE[L], {day:'numeric', month:'long', year:'numeric', timeZone:'UTC'}); }
function money(s){ var m = /^([−-]?)(?:US)?\$([\d.,]+)(?: (bn|mn|tn|billion|million|trillion))?$/.exec(s), n = +m[2].replace(/,/g,''), u = m[3]; if(u && u.length > 2) u = u[0]+'n';
  if(MYRIAD[L]){ var M = MYRIAD[L], v = n*({bn:1e9,mn:1e6,tn:1e12}[u]||1), a = v >= 1e12 ? [v/1e12,M[0]] : v >= 1e8 ? [v/1e8,M[1]] : v >= 1e4 ? [v/1e4,M[2]] : [v,'']; return m[1]+(+a[0].toPrecision(v >= 1e12 ? 4 : 5)).toLocaleString('zh-CN',{maximumFractionDigits:a[0]>=100?0:1})+a[1]+M[3]; }
  if(BEFORE[L]) return m[1]+BEFORE[L]+num(m[2])+(u ? '\u00a0'+MUL[L][u] : '');
  return m[1]+num(m[2])+(u ? '\u00a0'+MUL[L][u] : '')+'\u00a0'+(USD[L] || 'US$'); }
// (Arabic and Hebrew number formats put an invisible direction mark before a minus sign)
function mark(s, B){ return s.replace(/[\u200e\u200f]/g,'').replace(/\s+/g,' ').replace(TOK, function(_, d, m, n){ if(d){ B.d.push(d); return '@'; } if(m){ B.m.push(m); return '$'; } B.n.push(n); return '#'; }); }
function quiet(e){ return SKIP[e.nodeName.toUpperCase()] || e.getAttribute('translate') === 'no' || e.isContentEditable; }
function inline(e){ return INL[e.nodeName.toUpperCase()] && !quiet(e); }
// a block whose text is one sentence: only words and inline elements inside
function unit(e){ var words = false; for(var c = e.firstChild; c; c = c.nextSibling){ if(c.nodeType === 3){ if(/[A-Za-z]/.test(c.data)) words = true; } else if(c.nodeType === 1){ if(quiet(c) && !SKIP[c.nodeName]) continue; if(!inline(c) || !flat(c)) return false; } } return words; }
function flat(e){ for(var c = e.firstElementChild; c; c = c.nextElementSibling) if(!quiet(c) && (!inline(c) || !flat(c))) return false; return true; }
function ser(e, B){ var o = ''; for(var c = e.firstChild; c; c = c.nextSibling){ if(c.nodeType === 3) o += mark(c.data.replace(/</g,'‹'), B); else if(c.nodeType === 1){ var i = B.e.push(c)-1; o += quiet(c) || !c.firstChild ? '<'+i+'/>' : '<'+i+'>'+ser(c, B)+'</'+i+'>'; } } return o; }
function fill(s, B){ return ltr(fill1(s, B)); }
function fill1(s, B){ var k = {n:0,m:0,d:0}, g = function(a, i){ return i ? B[a][i-1] : B[a][k[a]++]; };
  return s.replace(/([#$@])(\d?)/g, function(_, c, i){ var a = {'#':'n','$':'m','@':'d'}[c]; if(B[a].length <= (i ? i-1 : k[a])) return _; return c === '#' ? num(g('n',+i)) : c === '$' ? money(g('m',+i)) : date(g('d',+i)); }); }
// the phrase itself, or the same phrase without a mark in front or a number, unit or colon behind
var PRE = /^(<\d+\/>|<(\d+)>[#$ ]+<\/\2>|▸ |#: |#\. )\s*(?=\S)/, POST = /((?: [*†])+| \(\$\)| \(#\)|:| →|, % of GDP|, US\$| <(\d+)>[^A-Za-z]*<\/\2>)$/;
function words(k){ return /[A-Za-z]{2}/.test(k.replace(/<[^>]*>/g,'')); }
// sentences with free words in them
var WILD = [], SEEN = {};
function wild(d){ WILD = Object.keys(d).filter(function(k){ return k.indexOf('~') >= 0; }).sort(function(a, b){ return b.length-a.length; }).map(function(k){ return [new RegExp('^'+k.split('~').map(function(x){ return x.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'); }).join('(.+?)')+'$'), d[k]]; }); }
function list(x){ var t = look(x, 1); if(t) return t; var p = x.split(/(; |, (?=[^,;]*\((?:#|# countries)\)))/); if(p.length < 2) p = x.split(/(, (?!(?:The|Rep\.|RB|China|Arab Rep\.|Dem\. Rep\.|Fed\. Rep\.|Fed\. Sts\.|Islamic Rep\.)(?:,|;|$)))/);
  return p.length < 2 ? lost(x) : p.map(function(q, i){ return i%2 ? (MYRIAD[L] ? (q[0] === ';' ? '；' : '、') : q) : look(q, 1) || lost(q); }).join(''); }
function lost(q){ if(MISS && words(q)) MISS['~ '+q] = (MISS['~ '+q]||0)+1; return q; }
function look(k, quietly){ var c = quietly ? 'q'+k : 'k'+k; if(D && !MISS && c in SEEN) return SEEN[c]; var t = find(k, quietly); if(D) SEEN[c] = t; return t; }
function find(k, quietly){ if(!words(k)) return null; var t = D ? D[k] : undefined, m, x; if(t) return t;
  if((m = POST.exec(k)) && m.index){ x = m[1]; if(/^, /.test(x)) x = (t = look(x.slice(2), 1)) ? ', '+t : D ? null : x; if(x && (t = look(k.slice(0, m.index), 1))) return t+x; if(MISS && !quietly && !D) return look(k.slice(0, m.index)); }
  if((m = PRE.exec(k))){ if((t = look(k.slice(m[0].length), 1))) return m[0]+t; if(MISS && !quietly && !D) return look(k.slice(m[0].length)); }
  if(D) for(var i = 0; i < WILD.length; i++) if((m = WILD[i][0].exec(k))){ var j = 1; return WILD[i][1].replace(/~/g, function(){ return list(m[j++]); }); }
  if(D && (x = k.split(/(?<=\.) (?=[A-Z<])/)).length > 1 && (x = x.map(function(q){ return look(q, 1); })).every(function(q){ return q && !/[#$@]\d/.test(q); })) return x.join(MYRIAD[L] ? '' : ' ');
  // parts set side by side with a dot: translate those that are known
  if(D && !quietly && k.indexOf(' · ') > 0){ var hit = 0; x = k.split(' · ').map(function(q){ var r = look(q, 1); if(r && !/[#$@]\d/.test(r)){ hit = 1; return r; } return q; }); if(hit) return x.join(' · '); }
  if(MISS && !quietly) MISS[k] = (MISS[k]||0)+1; return null; }
function text(s){ var B = {n:[],m:[],d:[],e:[]}, a = /^\s*/.exec(s)[0], z = /\s*$/.exec(s)[0], k = mark(s.trim(), B), t = look(k);
  if(!t && MUL[L] && /^\$( \/ \$)*$/.test(k)) t = k; return t ? a+fill(t, B)+z : null; }
function build(t, B){ var root = document.createDocumentFragment(), st = [root];
  t.split(/(<\/?\d+\/?>)/).forEach(function(p){ var m = /^<(\/?)(\d+)(\/?)>$/.exec(p); if(!m){ if(p) st[st.length-1].appendChild(document.createTextNode(p)); return; }
    if(m[1]){ st.pop(); return; } var e = B.e[+m[2]]; st[st.length-1].appendChild(e); if(!m[3]){ DONE.push([e, Array.from(e.childNodes)]); while(e.firstChild) e.removeChild(e.firstChild); st.push(e); } });
  return root; }
function block(e){ var B = {n:[],m:[],d:[],e:[]}, raw = ser(e, B), k = raw.trim(), t = look(k); if(!t) return false;
  // hold the originals of every level, then rebuild in the order of the translation
  var keep = Array.from(e.childNodes), f; t = fill(t.replace(/<(\/?)(\d+)(\/?)>/g,'\u0001$1$2$3\u0002').replace(/\u0001(\/?)(\d+)(\/?)\u0002/g, function(_,a,b,c){ return '\u0001'+a+String.fromCharCode(0xE000+ +b)+c+'\u0002'; }), B)
    .replace(/\u0001(\/?)([\uE000-\uF8FF])(\/?)\u0002/g, function(_,a,b,c){ return '<'+a+(b.charCodeAt(0)-0xE000)+c+'>'; });
  B.e.forEach(function(x){ x.__k = Array.from(x.childNodes); });
  DONE.push([e, keep]); f = build(t, B); while(e.firstChild) e.removeChild(e.firstChild); e.appendChild(f); return true; }
function attrs(e){ ['title','placeholder','aria-label','label'].forEach(function(a){ var v = e.getAttribute(a); if(!v || (e['__a'+a] && e['__a'+a][1] === v)) return; var t = text(v); if(t){ e['__a'+a] = [v, t]; DONE.push([e, a, v]); e.setAttribute(a, t); } }); }
function walk(e){ if(e.nodeType === 3){ if(/[A-Za-z]/.test(e.data) && !e.__t){ var t = text(e.data); if(t){ if(e.parentNode && e.parentNode.nodeName === 'B' && e.parentNode.parentNode.className === 'stat') t = t.replace(/\u00a0/g, ' ');   // a long amount may use two lines in its tile
      DONE.push([e, e.data, null, t]); e.data = t; e.__t = 1; } }
    else if(RTL[L] && D && /^[\s\d.,%−+–-]+$/.test(e.data) && /[−+–-]\s*\d/.test(e.data)){ var v = '\u2066'+e.data+'\u2069'; DONE.push([e, e.data, null, v]); e.data = v; } return; }   // a number or range alone: the sign stays in front
  if(e.nodeName === 'TEXTAREA') return attrs(e);
  if(e.nodeType !== 1 || quiet(e)) return; if(e.getAttribute('aria-label')||e.title||e.placeholder||e.nodeName==='OPTGROUP') attrs(e);
  if(e.lang === 'en' && D && e !== document.documentElement){ e.__alang = ['en', L]; DONE.push([e, 'lang', 'en']); e.setAttribute('lang', L);
    if(RTL[L] && e.getAttribute('dir') === 'ltr'){ e.__adir = ['ltr', 'rtl']; DONE.push([e, 'dir', 'ltr']); e.setAttribute('dir', 'rtl'); } }   // a block marked as English reads right to left once translated
  if(e.firstElementChild && unit(e) && block(e)) return;
  for(var c = e.firstChild, n; c; c = n){ n = c.nextSibling; walk(c); } }
function root(n){ var e = n.nodeType === 3 ? n.parentElement : n; while(e && inline(e) && e.parentElement) e = e.parentElement; return e; }
function hush(f){ if(obs) obs.disconnect(); f(); if(obs) obs.observe(document.documentElement, {childList:true, subtree:true, characterData:true}); }
function all(){ hush(function(){ walk(document.body); var h = document.querySelector('title'); if(h) walk(h); }); }
function undo(){ hush(function(){ for(var i = DONE.length-1; i >= 0; i--){ var d = DONE[i], e = d[0]; if(d.length === 2){ while(e.firstChild) e.removeChild(e.firstChild); d[1].forEach(function(c){ e.appendChild(c); }); } else if(e.nodeType === 3){ if(e.data === d[3]) e.data = d[1]; e.__t = 0; } else { if(e['__a'+d[1]] && e.getAttribute(d[1]) === e['__a'+d[1]][1]) e.setAttribute(d[1], d[2]); e['__a'+d[1]] = null; } } DONE = []; }); }
function seen(list){ if(!D && !MISS) return; var S = new Set(); list.forEach(function(m){ if(m.type === 'characterData'){ m.target.__t = 0; } if(m.target.isConnected) S.add(root(m.target)); }); hush(function(){ S.forEach(function(e){ if(!e.isConnected) return; for(var p = e.parentElement; p; p = p.parentElement) if(quiet(p) || S.has(p)) return; walk(e); }); });
  if(DONE.length > 20000) DONE = DONE.filter(function(d){ return d[0].isConnected; }); }
function set(l){ if(l === L) return; if(D) undo(); D = null; L = l; if(l === 'en') document.documentElement.lang = l; if(HAVE.indexOf(l) < 0){ if(l === 'en') document.documentElement.dir = 'ltr'; return; }
  document.documentElement.lang = l; document.documentElement.dir = RTL[l] ? 'rtl' : 'ltr';
  // charts keep their left-to-right axes, or the labels would be drawn outside them
  if(RTL[l] && !document.getElementById('rtlcss')){ var c = document.createElement('style'); c.id = 'rtlcss'; c.textContent = '[dir=rtl] svg{direction:ltr}'; document.head.appendChild(c); }
  var go = function(){ if(L === l){ D = GOT[l]; SEEN = {}; wild(D); all(); } }; if(GOT[l] && !GOT[l].__part) return go();
  var F = HERE[l].filter(function(f){ return !/co-/.test(f) || CO || document.getElementById('co'); }), n = F.length;
  F.forEach(function(f){ var s = document.createElement('script'); s.src = f; s.onload = function(){ if(!--n) go(); }; document.head.appendChild(s); }); }
window.autoData = function(l, d){ GOT[l] = Object.assign(GOT[l]||{}, d); };
// a page that shows a company only later asks for the company texts then
function companies(){ if(CO) return; CO = true; if(L !== 'en' && D){ var l = L; HERE[l].filter(function(f){ return /co-/.test(f); }).forEach(function(f){ var s = document.createElement('script'); s.src = f; s.onload = function(){ if(L === l && D){ D = GOT[l]; SEEN = {}; all(); } }; document.head.appendChild(s); }); } }
window.AUTO = {companies:companies, say:function(s){ return D ? D[s] : null; }, set:set, collect:function(){ MISS = MISS || {}; all(); return MISS; }, miss:function(){ return MISS; }, lang:function(){ return L; }};
function saved(){ try{ return localStorage.getItem('atlas_lang'); }catch(e){ return null; } }
function want(){ var l = window.LANG && window.LANGWANT ? (window.LANG === window.LANGWANT ? window.LANG : null) : saved() || (navigator.language||'en').toLowerCase().split('-')[0].replace(/^fil$/, 'tl'); return l; }
obs = new MutationObserver(function(m){ seen(m); }); hush(function(){});
// follow the language of the page, or of the atlas around it
addEventListener('message', function(e){ if(e.data && e.data.setLang) setTimeout(function(){ set(e.data.setLang); }, 0); });
addEventListener('storage', function(e){ if(e.key === 'atlas_lang' && e.newValue) set(e.newValue); });
if(window.setLang){ var old = window.setLang; window.setLang = function(l, o){ if(D && l !== L) set('en'); old(l, o); setTimeout(function(){ var w = want(); if(w) set(w); }, 0); }; }
(function wait(n){ var w = want(); if(w) set(w); else if(n) setTimeout(function(){ wait(n-1); }, 100); })(50);
})();
