#!/usr/bin/env python3
"""编译 L1 为阅读页。python3 08_tools/build_index.py"""
import json, os, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L1 = os.path.join(ROOT, '50_data', '52_l1_assembly', 'l1.json')
OUT = os.path.join(ROOT, '90_out')
os.makedirs(OUT, exist_ok=True)

doc = json.load(open(L1, encoding='utf-8'))
entries = doc['entries']
MEDIA_PATH = os.path.join(ROOT, '50_data', '53_media', 'nihai_bencao.json')
media = json.load(open(MEDIA_PATH, encoding='utf-8')) if os.path.exists(MEDIA_PATH) else {}
NH_PATH = os.path.join(ROOT, '50_data', '53_media', 'nihai_notes.json')
nh = json.load(open(NH_PATH, encoding='utf-8')) if os.path.exists(NH_PATH) else {}
ZS_PATH = os.path.join(ROOT, '50_data', '51_notes', '邹澍本经疏证', 'shuzheng.json')
zs = json.load(open(ZS_PATH, encoding='utf-8')) if os.path.exists(ZS_PATH) else {}

def secs(t):
    try:
        h, m, sec = (int(x) for x in t.split(':'))
        return h * 3600 + m * 60 + sec
    except Exception:
        return 0
PREF = ['SN-004', 'SN-006']

def norm(s):
    return ''.join(ch for ch in s if ch not in '，。、；：（）「」『』　 ,.;:()')

cards = []
for e in entries:
    vs = e['versions']
    base_key = e['base'] if e['base'] in vs else next(k for k in vs if k in PREF)
    base = vs[base_key]
    note = f'<p class="note">{html.escape(e["note"])}</p>' if e.get('note') else ''
    alt = ''
    for k, v in vs.items():
        if k == base_key or norm(v['text']) == norm(base['text']):
            continue
        alt += (f'<details class="alt"><summary><b>{html.escape(v["label"])}</b></summary>'
                f'<p>{html.escape(v["text"])}</p></details>')
    mv = media.get(e['snb'])
    play = ''
    if mv:
        if mv['ep']:
            first = min((q for q in mv['quotes'] if q['ep'] == mv['ep']), key=lambda q: secs(q['t']), default=mv['quotes'][0])
            play = (f'<div class="playrow"><a class="vp" target="_blank" rel="noopener" '
                    f'href="https://www.bilibili.com/video/{first["bvid"]}?t={secs(first["t"])}">&#9654; 播放</a></div>')
        alt += (f'<details class="nh"><summary>倪海厦讲解</summary>'
                f'<div class="nhv"><p>{html.escape(mv["text"])}</p></div></details>')
    BOOK = {'别录', '大明', '日华子', '药征'}
    notes = sorted(nh.get(e['snb'], []), key=lambda x: 0 if x['src'] in BOOK else 1)
    for nb in notes:
        alt += (f'<details class="nb"><summary>倪注·{html.escape(nb["src"])}</summary>'
                f'<p>{html.escape(nb["t"])}</p></details>')
    z = zs.get(e['snb'])
    if z:
        paras = ''.join(f'<p>{html.escape(q)}</p>' for q in z['t'].split('\n') if q.strip())
        alt += (f'<details class="zs"><summary>邹澍《本经疏证》</summary>'
                f'<div class="zsv">{paras}</div></details>')
    cards.append(f'''<article class="card" data-pin="{e['pin']}" data-bu="{html.escape(e['bu'])}"
  data-search="{html.escape(e['snb'] + ' ' + e['name'] + ' ' + base['text'] + ' ' + ' '.join(v['text'] for v in vs.values() if v is not base))}">
  <h2><span class="no">{e['order']}</span>{html.escape(e['name'])}<span class="meta">{e['pin']}·{html.escape(e['bu'])}</span></h2>
  <p class="text">{html.escape(base['text'])}</p>{play}{note}<div class="alts">{alt}</div>
</article>''')

bu_list, seen = [], set()
for e in entries:
    if e['bu'] not in seen:
        seen.add(e['bu']); bu_list.append(e['bu'])

page = f'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>本草經</title>
<style>
:root {{ --bg:#fbf9f5; --paper:#fff; --ink:#26221c; --muted:#948b7c; --line:#e8e2d6; --accent:#8c3b2e; }}
* {{ box-sizing:border-box; }}
html {{ -webkit-text-size-adjust:100%; }}
body {{ margin:0; background:var(--bg); color:var(--ink);
  font-family:"Songti SC","Noto Serif CJK SC",serif; line-height:1.95; }}
.bar {{ position:sticky; top:0; z-index:9; display:flex; align-items:center; gap:12px;
  padding:9px 18px; background:rgba(251,249,245,.95); border-bottom:1px solid var(--line);
  backdrop-filter:blur(6px); }}
.mark {{ font-size:14px; letter-spacing:.14em; color:var(--accent); white-space:nowrap; }}
.bar input {{ flex:1; min-width:120px; max-width:340px; padding:6px 10px; font:inherit; font-size:14px;
  border:1px solid var(--line); border-radius:7px; background:var(--paper); color:var(--ink); }}
.bar select {{ padding:6px 8px; font:inherit; font-size:13px; border:1px solid var(--line);
  border-radius:7px; background:var(--paper); color:var(--ink); }}
.chips {{ display:flex; gap:6px; }}
.chips button {{ border:1px solid var(--line); background:var(--paper); color:var(--muted);
  border-radius:999px; padding:3px 11px; font:inherit; font-size:13px; cursor:pointer; }}
.chips button.on {{ background:var(--accent); border-color:var(--accent); color:#fff; }}
main {{ max-width:820px; margin:0 auto; padding:26px 20px 40px; }}
article {{ padding:14px 0 16px; border-bottom:1px solid var(--line); }}
article:last-child {{ border-bottom:0; }}
h2 {{ margin:0 0 2px; font-size:19px; font-weight:600; letter-spacing:.06em; }}
h2 .meta {{ margin-left:10px; font-size:11px; font-weight:400; color:var(--muted); letter-spacing:0; }}
h2 .no {{ display:inline-block; min-width:1.9em; margin-right:.35em; font-size:12px; font-weight:400;
  color:var(--muted); font-variant-numeric:tabular-nums; }}
.text {{ margin:2px 0 0; font-size:16.5px; text-align:justify; }}
.note {{ margin:4px 0 0; font-size:12px; color:var(--muted); }}
.alts {{ display:flex; align-items:baseline; gap:14px; flex-wrap:wrap; margin-top:6px; }}
.vp {{ margin-left:auto; font-size:12px; color:var(--accent); text-decoration:none;
  border:1px solid var(--line); border-radius:999px; padding:2px 10px; white-space:nowrap; }}
.vp:hover {{ background:var(--accent); color:#fff; border-color:var(--accent); }}
.playrow {{ display:flex; justify-content:flex-end; margin-top:6px; }}
.nh {{ margin-top:10px; padding-top:8px; border-top:1px dashed var(--line); }}
.nh summary {{ font-size:13px; color:#5b4318; cursor:pointer; list-style:none; font-weight:600; }}
.nh summary::-webkit-details-marker {{ display:none; }}
.nh summary:before {{ content:"▸ "; color:#a08a5a; }}
.nhv {{ margin:4px 0 8px; padding:8px 0 8px 10px; border-left:3px solid #cbb98f; background:#fbf8f0; }}
.nhv p {{ margin:0 0 8px; font-size:13.5px; line-height:1.9; color:#3f3a2e; }}
.nhv .vp {{ margin-left:0; }}
.nb summary {{ font-size:12.5px; color:#5b4318; cursor:pointer; list-style:none; margin-top:4px; }}
.nb summary::-webkit-details-marker {{ display:none; }}
.nb summary:before {{ content:"▸ "; }}
.nb p {{ margin:4px 0 8px; padding:6px 0 6px 10px; border-left:3px solid #cbb98f;
  background:#fbf8f0; font-size:13.5px; line-height:1.85; }}
.nv summary {{ font-size:12px; color:var(--muted); cursor:pointer; list-style:none; margin-top:4px; }}
.nv summary::-webkit-details-marker {{ display:none; }}
.nv summary:before {{ content:"▸ "; }}
.nv ol {{ margin:6px 0 0; padding-left:18px; }}
.nv li {{ font-size:13.5px; color:#4a4436; line-height:1.8; }}
.nv li.first {{ font-weight:600; }}
.nv a {{ color:var(--accent); text-decoration:none; font-variant-numeric:tabular-nums; }}
.zs summary {{ font-size:12.5px; color:#5b4318; cursor:pointer; list-style:none; margin-top:4px; }}
.zs summary::-webkit-details-marker {{ display:none; }}
.zs summary:before {{ content:"▸ "; }}
.zsv {{ max-height:340px; overflow:auto; background:#fbf8f0; border-left:3px solid #cbb98f;
  border-radius:0 6px 6px 0; padding:8px 10px; margin-top:6px; }}
.zsv p {{ font-size:13.5px; line-height:1.85; margin:0 0 8px; color:#332e24; }}
.alt {{ margin-top:6px; }}
.alt summary {{ font-size:13px; color:#5b4318; cursor:pointer; list-style:none; }}
.alt summary::-webkit-details-marker {{ display:none; }}
.alt summary:before {{ content:"▸ "; color:#a08a5a; }}
.alt summary b {{ font-weight:600; }}
.alt p {{ margin:4px 0 8px; padding:6px 0 6px 10px; border-left:3px solid #cbb98f;
  background:#fbf8f0; font-size:13.5px; line-height:1.85; color:#332e24; }}
.alt summary {{ font-size:12px; color:var(--muted); cursor:pointer; list-style:none; }}
.alt summary::-webkit-details-marker {{ display:none; }}
.alt summary:before {{ content:"異文 · "; }}
.alt p {{ margin:4px 0 0; padding-left:10px; border-left:2px solid var(--line);
  font-size:14.5px; color:#57503f; }}
.hide {{ display:none; }}
footer {{ max-width:820px; margin:0 auto; padding:0 20px 40px; font-size:11px; color:var(--muted); }}
</style>
</head>
<body>
<div class="bar">
  <span class="mark">本经</span>
  <input id="q" type="search" placeholder="搜药名或正文">
  <div class="chips">
    <button class="on" data-pin="all">全部</button>
    <button data-pin="上品">上</button>
    <button data-pin="中品">中</button>
    <button data-pin="下品">下</button>
  </div>
  <select id="bu"><option value="all">全部部類</option>{''.join(f'<option>{html.escape(b)}</option>' for b in bu_list)}</select>
</div>
<main>
{''.join(cards)}
</main>
<footer>经文以孙星衍辑本为底，顾观光辑本异文入折叠。共 {len(entries)} 条。标点沿电子本，未校勘。</footer>
<script>
const q=document.getElementById('q'),bu=document.getElementById('bu'),
chips=[...document.querySelectorAll('.chips button')];let pin='all';
function apply(){{const kw=q.value.trim();const b=bu.value;
document.querySelectorAll('article').forEach(c=>{{
const ok=(pin==='all'||c.dataset.pin===pin)&&(b==='all'||c.dataset.bu===b)&&(!kw||c.dataset.search.includes(kw));
c.classList.toggle('hide',!ok);}});}}
q.addEventListener('input',apply);bu.addEventListener('change',apply);
chips.forEach(c=>c.addEventListener('click',()=>{{pin=c.dataset.pin;chips.forEach(x=>x.classList.toggle('on',x===c));apply();}}));
</script>
</body>
</html>'''

out_path = os.path.join(OUT, 'index.html')
open(out_path, 'w', encoding='utf-8').write(page)
print('写入', out_path, '·', len(entries), '条')
