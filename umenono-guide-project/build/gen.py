# -*- coding: utf-8 -*-
"""data.py を編集したら、このスクリプトを実行して各成果物を再生成します。
  使い方:  python build/gen.py   （プロジェクト直下から）
  生成物:  web/umenono-guide.html（プレビュー用・単体で動く）
           gas/Index.html（Apps Script用）
           data/umenono-faq-template.xlsx, data/FAQ.csv
"""
import os, sys, json, html as H, csv
HERE=os.path.dirname(os.path.abspath(__file__))
ROOT=os.path.dirname(HERE)
sys.path.insert(0, HERE)
import data
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

NOTE="（金額はR8年度現在）"
CATS=data.CATS
FAQ=[list(x) for x in data.FAQ]
for r in FAQ:
    if "円" in r[5] and NOTE not in r[5]:
        r[5]=r[5].rstrip()+NOTE
lab={c[0]:c[1] for c in CATS}
COLOR={"gyoji":"F3C6CB","touen":"FBE3CD","jimu":"D6ECF2","kenko":"DDD0EC","sukoyaka":"BCD9B0"}
def e(s): return H.escape(str(s),quote=True)
def has_bar(w,wh,wt): return bool((w or "").strip() or (wh or "").strip() or (wt or "").strip())

# ---------- FAQ.csv ----------
with open(os.path.join(ROOT,"data","FAQ.csv"),"w",encoding="utf-8-sig",newline="") as fo:
    w=csv.writer(fo); w.writerow(["カテゴリ表示","カテゴリID","質問(Q)","誰が","いつまでに","何を","回答(A)","クッション言葉"])
    for cat,q,who,when,what,a,c in FAQ: w.writerow([lab[cat],cat,q,who,when,what,a,c])

# ---------- xlsx ----------
wb=openpyxl.Workbook(); ws=wb.active; ws.title="FAQ"
ws.append(["カテゴリ表示","カテゴリID","質問(Q)","誰が","いつまでに","何を","回答(A)","クッション言葉"])
for cat,q,who,when,what,a,c in FAQ: ws.append([lab[cat],cat,q,who,when,what,a,c])
hf=PatternFill("solid",fgColor="A9D3E0"); thin=Side(style="thin",color="D9CFC0"); bd=Border(thin,thin,thin,thin)
for cell in ws[1]:
    cell.font=Font(bold=True,color="5B4F42"); cell.fill=hf
    cell.alignment=Alignment(horizontal="center",vertical="center"); cell.border=bd
for i,wd in enumerate([12,11,38,12,22,30,66,46],1):
    ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width=wd
for r in ws.iter_rows(min_row=2):
    for cell in r: cell.alignment=Alignment(vertical="top",wrap_text=True); cell.border=bd
    r[0].fill=PatternFill("solid",fgColor=COLOR.get(r[1].value,"FFFFFF"))
ws.freeze_panes="A2"
wb.save(os.path.join(ROOT,"data","umenono-faq-template.xlsx"))

def color_css():
    base={"gyoji":"var(--pink)","touen":"var(--orange-soft)","jimu":"var(--blue-soft)","kenko":"var(--lav)","sukoyaka":"var(--green)"}
    out=[]
    for cat in base: out.append(".card.c-%s{background:%s;}"%(cat,base[cat])); out.append(".chip-%s{background:%s;}"%(cat,base[cat]))
    return "\n  ".join(out)

CSS_VARS="--beige:#f4ede0;--beige-deep:#ece0cc;--blue:#a9d3e0;--blue-soft:#d6ecf2;--orange:#f6c89a;--orange-soft:#fbe3cd;--green:#bcd9b0;--pink:#f3c6cb;--lav:#ddd0ec;--yellow:#f6e7a6;--ink:#5b4f42;--ink-soft:#8a7d6d;--white:#fffdf9;--shadow:0 4px 14px rgba(120,100,70,.12);--radius:20px;"

JS_SEARCH=r'''
function norm(s){return String(s).replace(/[Ａ-Ｚａ-ｚ０-９]/g,function(ch){return String.fromCharCode(ch.charCodeAt(0)-65248);});}
function tokenize(q){return norm(q.toLowerCase()).split(/[\s　、。．・,，?？!！]+|いつ|どこ|いくら|だれ|どなた|なぜ|何時|[のはがをにへとでやもなかねよ]/).filter(Boolean);}
function matchTok(text,tok){if(!tok)return true;if(text.indexOf(tok)>-1)return true;if(tok.length<4)return false;for(var k=2;k<=tok.length-2;k++){if(text.indexOf(tok.slice(0,k))>-1&&matchTok(text,tok.slice(k)))return true;}return false;}
'''

# ---------- standalone (web/umenono-guide.html) ----------
radios="\n  ".join(['<input type="radio" name="cat" id="cat-%s" class="catradio">'%c[0] for c in CATS])
cards="\n      ".join(['<label class="card c-%s" for="cat-%s"><span class="emoji">%s</span><span class="t">%s</span><span class="d">%s</span></label>'%(c[0],c[0],c[4],e(c[5]),e(c[6])) for c in CATS])
filt="\n  ".join(["#cat-%s:checked ~ .wrap .faq-%s{display:block;}"%(c[0],c[0]) for c in CATS])
active=",\n  ".join(["#cat-%s:checked ~ .wrap .card.c-%s"%(c[0],c[0]) for c in CATS])+"{outline:3px solid rgba(255,255,255,.9);filter:saturate(1.15);transform:translateY(-2px);}"
items=[]
for cat,q,who,when,what,a,c in FAQ:
    dt=e(("%s %s %s %s %s %s"%(q,a,who,when,what,c)).replace("\n"," "))
    bar=('\n          <div class="who">👤 <b>%s</b> が ／ 🕒 %s ／ ✅ %s</div>'%(e(who),e(when),e(what))) if has_bar(who,when,what) else ''
    items.append('''      <details class="faq faq-%s" data-cat="%s" data-text="%s">
        <summary><span class="q">Q.</span><span class="qt">%s<span class="cat-chip chip-%s">%s</span></span><span class="arrow">▾</span></summary>
        <div class="body">%s
          <p>%s</p>
          <div class="cushion">💛 %s</div>
        </div>
      </details>'''%(cat,cat,dt,e(q),cat,e(lab[cat]),bar,e(a).replace("\n","<br>"),e(c)))
items_html="\n".join(items)

standalone='''<!DOCTYPE html>
<html lang="ja"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>梅乃園幼稚園 保護者ガイド</title>
<style>
  :root{%s}
  *{box-sizing:border-box;margin:0;padding:0;}
  body{font-family:"Hiragino Maru Gothic ProN","Rounded Mplus 1c","Segoe UI",system-ui,sans-serif;background:var(--beige);color:var(--ink);line-height:1.75;font-size:16px;}
  .wrap{max-width:560px;margin:0 auto;padding:0 16px 48px;}
  .catradio{position:absolute;width:0;height:0;opacity:0;pointer-events:none;}
  header{background:linear-gradient(160deg,var(--blue-soft),var(--beige) 80%%);text-align:center;padding:28px 16px 22px;border-radius:0 0 32px 32px;box-shadow:var(--shadow);}
  .logo{width:62px;height:62px;border-radius:50%%;background:var(--white);display:flex;align-items:center;justify-content:center;font-size:30px;margin:0 auto 8px;box-shadow:var(--shadow);}
  header h1{font-size:1.25rem;}
  header .creed{margin-top:8px;font-size:.92rem;color:var(--ink-soft);background:rgba(255,255,255,.55);display:inline-block;padding:6px 16px;border-radius:999px;}
  .search-box{position:relative;margin:22px 0 8px;display:none;}
  .search-box.on{display:block;}
  .search-box input{width:100%%;padding:15px 46px 15px 18px;border:none;border-radius:999px;background:var(--white);font-size:1rem;color:var(--ink);box-shadow:var(--shadow);outline:none;font-family:inherit;}
  .search-box .ico{position:absolute;right:18px;top:50%%;transform:translateY(-50%%);color:var(--ink-soft);}
  .cards{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:14px;}
  .card{display:block;cursor:pointer;border-radius:var(--radius);padding:16px 14px;box-shadow:var(--shadow);color:var(--ink);}
  .card .emoji{font-size:1.8rem;display:block;margin-bottom:6px;}
  .card .t{font-weight:700;font-size:.98rem;display:block;}
  .card .d{font-size:.76rem;color:var(--ink-soft);display:block;margin-top:3px;}
  %s
  .filter-note{display:flex;align-items:center;justify-content:space-between;margin:22px 4px 10px;}
  .clear-btn{border:none;background:var(--beige-deep);color:var(--ink-soft);font-family:inherit;font-size:.8rem;padding:6px 14px;border-radius:999px;cursor:pointer;}
  .faq-list{display:flex;flex-direction:column;gap:10px;}
  .faq{background:var(--white);border-radius:16px;box-shadow:var(--shadow);overflow:hidden;}
  .faq summary{list-style:none;cursor:pointer;padding:15px 44px 15px 16px;position:relative;font-weight:600;font-size:.97rem;display:flex;gap:9px;}
  .faq summary::-webkit-details-marker{display:none;}
  .faq summary .q{flex:none;font-weight:800;color:var(--blue);}
  .faq summary .arrow{position:absolute;right:16px;top:16px;transition:transform .2s;color:var(--ink-soft);}
  .faq[open] summary .arrow{transform:rotate(180deg);}
  .faq .body{padding:0 16px 16px 41px;font-size:.92rem;}
  .faq .body p{margin:0;}
  .faq .who{background:var(--beige);border-radius:12px;padding:8px 12px;margin:4px 0 10px;font-size:.82rem;color:var(--ink-soft);}
  .faq .who b{color:var(--ink);}
  .faq .cushion{margin-top:10px;font-size:.85rem;color:var(--ink-soft);border-left:3px solid var(--orange);padding-left:10px;}
  .cat-chip{display:inline-block;font-size:.7rem;padding:2px 9px;border-radius:999px;margin-left:6px;color:var(--ink);font-weight:600;}
  .faq{display:none;}
  #cat-all:checked ~ .wrap .faq{display:block;}
  %s
  %s
  .faq.s-hide{display:none !important;}
  .empty{text-align:center;color:var(--ink-soft);padding:36px 16px;display:none;}
  .empty .big{font-size:2rem;display:block;margin-bottom:6px;}
  footer{margin-top:34px;text-align:center;background:var(--blue-soft);border-radius:24px;padding:22px 18px;box-shadow:var(--shadow);}
  footer .small{font-size:.72rem;margin-top:14px;color:#b5a994;}
  mark{background:var(--orange-soft);border-radius:4px;padding:0 2px;}
</style></head>
<body>
  <input type="radio" name="cat" id="cat-all" class="catradio" checked>
  %s
  <header><div class="logo">🌸</div><h1>梅乃園幼稚園 保護者ガイド</h1><div class="creed">お子様のありのままを、一緒に楽しみましょう。</div></header>
  <div class="wrap">
    <div class="search-box" id="searchBox"><input type="search" id="search" placeholder="何をお探しですか？キーワードを入力..." autocomplete="off"><span class="ico">🔍</span></div>
    <div class="cards">
      %s
    </div>
    <div class="filter-note"><h2>よくある質問</h2><label class="clear-btn" for="cat-all" id="clearBtn">× すべて表示</label></div>
    <div class="faq-list" id="faqList">
%s
    </div>
    <div class="empty" id="empty"><span class="big">🍃</span>該当するご質問が見つかりませんでした。<br>別のことばでお試しいただくか、パステルアプリよりお気軽にお尋ねください。</div>
    <footer><div class="ttl">解決しないときは</div><p style="font-size:.86rem;color:var(--ink-soft)">個別のご事情・ご相談・緊急のご連絡は、パステルアプリよりお願いいたします。</p><p class="small">梅乃園幼稚園 保護者ガイド ／ 金額はR8年度現在</p></footer>
  </div>
  <script>
  (function(){
    var box=document.getElementById('searchBox'),input=document.getElementById('search'),faqs=[].slice.call(document.querySelectorAll('.faq')),empty=document.getElementById('empty'),allRadio=document.getElementById('cat-all');
    if(!box||!input)return; box.classList.add('on');
    %s
    function clearSearch(){input.value='';faqs.forEach(function(f){f.classList.remove('s-hide');});empty.style.display='none';}
    input.addEventListener('input',function(){
      var kw=input.value.trim().toLowerCase(); if(kw){allRadio.checked=true;}
      var toks=tokenize(kw),hits=0;
      faqs.forEach(function(f){var blob=norm((f.getAttribute('data-text')||'').toLowerCase());var m=!kw||toks.every(function(t){return matchTok(blob,t);});f.classList.toggle('s-hide',!m);if(m)hits++;});
      empty.style.display=(kw&&hits===0)?'block':'none';
    });
    document.querySelectorAll('.card, #clearBtn').forEach(function(el){el.addEventListener('click',clearSearch);});
  })();
  </script>
</body></html>'''%(CSS_VARS, color_css(), filt, active, radios, cards, items_html, JS_SEARCH)
open(os.path.join(ROOT,"web","umenono-guide.html"),"w",encoding="utf-8").write(standalone)

# ---------- GAS Index.html ----------
cards_btn="\n      ".join(['<button class="card c-%s" data-cat="%s"><span class="emoji">%s</span><span class="t">%s</span><span class="d">%s</span></button>'%(c[0],c[0],c[4],e(c[5]),e(c[6])) for c in CATS])
cats_js=",".join(['%s:{label:"%s",chip:"chip-%s"}'%(c[0],c[1],c[0]) for c in CATS])
index='''<!DOCTYPE html>
<html lang="ja"><head><base target="_top"><meta charset="UTF-8">
<style>
  :root{%s}
  *{box-sizing:border-box;margin:0;padding:0;}
  body{font-family:"Hiragino Maru Gothic ProN","Rounded Mplus 1c","Segoe UI",system-ui,sans-serif;background:var(--beige);color:var(--ink);line-height:1.75;font-size:16px;}
  .wrap{max-width:560px;margin:0 auto;padding:0 16px 48px;}
  header{background:linear-gradient(160deg,var(--blue-soft),var(--beige) 80%%);text-align:center;padding:28px 16px 22px;border-radius:0 0 32px 32px;box-shadow:var(--shadow);}
  .logo{width:62px;height:62px;border-radius:50%%;background:var(--white);display:flex;align-items:center;justify-content:center;font-size:30px;margin:0 auto 8px;box-shadow:var(--shadow);}
  header h1{font-size:1.25rem;}
  header .creed{margin-top:8px;font-size:.92rem;color:var(--ink-soft);background:rgba(255,255,255,.55);display:inline-block;padding:6px 16px;border-radius:999px;}
  .search-box{position:relative;margin:22px 0 8px;}
  .search-box input{width:100%%;padding:15px 46px 15px 18px;border:none;border-radius:999px;background:var(--white);font-size:1rem;color:var(--ink);box-shadow:var(--shadow);outline:none;font-family:inherit;}
  .search-box .ico{position:absolute;right:18px;top:50%%;transform:translateY(-50%%);color:var(--ink-soft);}
  .cards{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:14px;}
  .card{border:none;cursor:pointer;text-align:left;border-radius:var(--radius);padding:16px 14px;box-shadow:var(--shadow);font-family:inherit;color:var(--ink);}
  .card.active{outline:3px solid rgba(255,255,255,.9);filter:saturate(1.15);transform:translateY(-2px);}
  .card .emoji{font-size:1.8rem;display:block;margin-bottom:6px;}
  .card .t{font-weight:700;font-size:.98rem;display:block;}
  .card .d{font-size:.76rem;color:var(--ink-soft);display:block;margin-top:3px;}
  %s
  .filter-note{display:flex;align-items:center;justify-content:space-between;margin:22px 4px 10px;}
  .clear-btn{border:none;background:var(--beige-deep);color:var(--ink-soft);font-family:inherit;font-size:.8rem;padding:5px 14px;border-radius:999px;cursor:pointer;display:none;}
  .clear-btn.show{display:inline-block;}
  .faq-list{display:flex;flex-direction:column;gap:10px;}
  .faq{background:var(--white);border-radius:16px;box-shadow:var(--shadow);overflow:hidden;}
  .faq summary{list-style:none;cursor:pointer;padding:15px 44px 15px 16px;position:relative;font-weight:600;font-size:.97rem;display:flex;gap:9px;}
  .faq summary::-webkit-details-marker{display:none;}
  .faq summary .q{flex:none;font-weight:800;color:var(--blue);}
  .faq summary .arrow{position:absolute;right:16px;top:16px;transition:transform .2s;color:var(--ink-soft);}
  .faq[open] summary .arrow{transform:rotate(180deg);}
  .faq .body{padding:0 16px 16px 41px;font-size:.92rem;}
  .faq .who{background:var(--beige);border-radius:12px;padding:8px 12px;margin:4px 0 10px;font-size:.82rem;color:var(--ink-soft);}
  .faq .who b{color:var(--ink);}
  .faq .cushion{margin-top:10px;font-size:.85rem;color:var(--ink-soft);border-left:3px solid var(--orange);padding-left:10px;}
  .cat-chip{display:inline-block;font-size:.7rem;padding:2px 9px;border-radius:999px;margin-left:6px;color:var(--ink);font-weight:600;}
  .empty{text-align:center;color:var(--ink-soft);padding:36px 16px;}
  .empty .big{font-size:2rem;display:block;margin-bottom:6px;}
  footer{margin-top:34px;text-align:center;background:var(--blue-soft);border-radius:24px;padding:22px 18px;box-shadow:var(--shadow);}
  footer .small{font-size:.72rem;margin-top:14px;color:#b5a994;}
  mark{background:var(--orange-soft);border-radius:4px;padding:0 2px;}
</style></head>
<body>
<header><div class="logo">🌸</div><h1>梅乃園幼稚園 保護者ガイド</h1><div class="creed">お子様のありのままを、一緒に楽しみましょう。</div></header>
<div class="wrap">
  <div class="search-box"><input type="search" id="search" placeholder="何をお探しですか？キーワードを入力..." autocomplete="off"><span class="ico">🔍</span></div>
  <div class="cards" id="cards">
      %s
  </div>
  <div class="filter-note"><h2 id="listTitle">よくある質問</h2><button class="clear-btn" id="clearBtn">× すべて表示</button></div>
  <div class="faq-list" id="faqList"></div>
  <footer><div class="ttl">解決しないときは</div><p style="font-size:.86rem;color:var(--ink-soft)">個別のご事情・ご相談・緊急のご連絡は、パステルアプリよりお願いいたします。</p><p class="small">梅乃園幼稚園 保護者ガイド ／ 金額はR8年度現在</p></footer>
</div>
<script>
var FAQ = <?!= faqJson ?>;
var CATS={%s};
var listEl=document.getElementById('faqList'),titleEl=document.getElementById('listTitle'),clearBtn=document.getElementById('clearBtn'),searchEl=document.getElementById('search'),cardEls=[].slice.call(document.querySelectorAll('.card'));
var activeCat=null,keyword='',missTimer=null;
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
%s
function hl(t){var s=esc(t);if(!keyword)return s;var toks=tokenize(keyword).sort(function(a,b){return b.length-a.length;});toks.forEach(function(tk){var re=new RegExp('('+tk.replace(/[.*+?^${}()|[\\]\\\\]/g,'\\\\$&')+')','gi');s=s.replace(re,'<mark>$1</mark>');});return s;}
function render(){
  var kw=keyword.toLowerCase(), toks=tokenize(kw);
  var items=FAQ.filter(function(f){
    var catOk=!activeCat||f.cat===activeCat;
    var blob=norm((f.q+' '+f.a+' '+f.who.who+' '+f.who.when+' '+f.who.what+' '+f.c).toLowerCase());
    var kwOk=!kw||toks.every(function(t){return matchTok(blob,t);});
    return catOk&&kwOk;
  });
  titleEl.textContent=activeCat?((CATS[activeCat]?CATS[activeCat].label:'')+'のご質問'):(keyword?'検索結果':'よくある質問');
  clearBtn.className='clear-btn'+((activeCat||keyword)?' show':'');
  if(items.length===0){listEl.innerHTML='<div class="empty"><span class="big">🍃</span>該当するご質問が見つかりませんでした。<br>別のことばでお試しいただくか、パステルアプリよりお気軽にお尋ねください。</div>';return;}
  listEl.innerHTML=items.map(function(f){
    var c=CATS[f.cat]||{label:f.cat,chip:''};
    var chip=activeCat?'':'<span class="cat-chip '+c.chip+'">'+esc(c.label)+'</span>';
    var hasBar=(f.who.who||f.who.when||f.who.what);
    var bar=hasBar?'<div class="who">👤 <b>'+esc(f.who.who)+'</b> が ／ 🕒 '+esc(f.who.when)+' ／ ✅ '+esc(f.who.what)+'</div>':'';
    var ans=hl(f.a).split(String.fromCharCode(10)).join('<br>');
    return '<details class="faq"><summary><span class="q">Q.</span><span>'+hl(f.q)+chip+'</span><span class="arrow">▾</span></summary><div class="body">'+bar+ans+'<div class="cushion">💛 '+esc(f.c)+'</div></div></details>';
  }).join('');
}
cardEls.forEach(function(card){card.addEventListener('click',function(){var cat=card.getAttribute('data-cat');activeCat=(activeCat===cat)?null:cat;cardEls.forEach(function(c){c.classList.toggle('active',c.getAttribute('data-cat')===activeCat);});render();document.querySelector('.filter-note').scrollIntoView({behavior:'smooth',block:'start'});});});
searchEl.addEventListener('input',function(e){keyword=e.target.value.trim();render();scheduleMiss();});
clearBtn.addEventListener('click',function(){activeCat=null;keyword='';searchEl.value='';cardEls.forEach(function(c){c.classList.remove('active');});render();});
function scheduleMiss(){if(missTimer)clearTimeout(missTimer);var q=keyword;if(!q||q.length<2)return;missTimer=setTimeout(function(){var toks=tokenize(q);var hit=FAQ.some(function(f){var blob=norm((f.q+' '+f.a+' '+f.who.who+' '+f.who.when+' '+f.who.what+' '+f.c).toLowerCase());return toks.every(function(t){return matchTok(blob,t);});});if(!hit&&typeof google!=='undefined'&&google.script&&google.script.run){try{google.script.run.logMiss(q);}catch(e){}}},1400);}
render();
</script>
</body></html>'''%(CSS_VARS, color_css(), cards_btn, cats_js, JS_SEARCH)
open(os.path.join(ROOT,"gas","Index.html"),"w",encoding="utf-8").write(index)
print("generated: web/umenono-guide.html, gas/Index.html, data/FAQ.csv, data/umenono-faq-template.xlsx | FAQ=%d"%len(FAQ))
