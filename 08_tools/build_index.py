#!/usr/bin/env python3
"""编译 L1 数据为对照阅读页（90_out/index.html）。
用法：python3 08_tools/build_index.py
只读 50_data/52_l1_assembly/l1.json，写 90_out/。不手改产物。
"""
import json, os, html, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L1 = os.path.join(ROOT, '50_data', '52_l1_assembly', 'l1.json')
OUT = os.path.join(ROOT, '90_out')
os.makedirs(OUT, exist_ok=True)

doc = json.load(open(L1, encoding='utf-8'))
entries = doc['entries']

pin_order = {'上品': 0, '中品': 1, '下品': 2}
cards = []
for e in entries:
    v = e['versions'].get('SN-006')
    text = html.escape(v['text']) if v else '<span class="none">待录</span>'
    cards.append(f'''
<article class="card" data-pin="{e['pin']}" data-bu="{html.escape(e['bu'])}"
         data-search="{html.escape(e['snb'] + ' ' + e['name'] + ' ' + (v['text'] if v else ''))}"
         id="{e['snb']}">
  <header>
    <span class="snb">{e['snb']}</span>
    <h2>{html.escape(e['name'])}</h2>
    <span class="tags"><em class="pin">{e['pin']}</em><em class="bu">{html.escape(e['bu'])}</em></span>
  </header>
  <div class="body">{text}</div>
  <footer class="src">顾观光本 · 笈成CM096</footer>
</article>''')

n = len(entries)
c120 = sum(1 for e in entries if e['pin'] == '上品')
c240 = sum(1 for e in entries if e['pin'] == '中品')
c365 = sum(1 for e in entries if e['pin'] == '下品')

bu_list = []
seen = set()
for e in entries:
    if e['bu'] not in seen:
        seen.add(e['bu'])
        bu_list.append(e['bu'])

page = f'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>神农本草经 · SNB 365 条对照</title>
<style>
:root {{
  --bg:#faf8f4; --paper:#ffffff; --ink:#2b2620; --muted:#8a8071;
  --line:#e6e0d4; --accent:#8c3b2e; --chip:#f1ece1;
}}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--ink);
  font-family:"Songti SC","Noto Serif CJK SC",serif; line-height:1.9; }}
header.top {{ padding:48px 20px 20px; max-width:960px; margin:0 auto; }}
header.top h1 {{ font-size:30px; margin:0 0 6px; letter-spacing:.12em; }}
header.top .sub {{ color:var(--muted); font-size:14px; }}
.stats {{ display:flex; gap:14px; margin-top:14px; flex-wrap:wrap; }}
.stats div {{ background:var(--paper); border:1px solid var(--line); border-radius:10px;
  padding:8px 16px; font-size:13px; }}
.stats b {{ color:var(--accent); }}
nav.controls {{ position:sticky; top:0; z-index:5; background:rgba(250,248,244,.94);
  border-bottom:1px solid var(--line); padding:10px 20px; display:flex; gap:10px;
  flex-wrap:wrap; align-items:center; max-width:none; }}
nav.controls input {{ flex:1; min-width:200px; max-width:420px; padding:8px 12px;
  border:1px solid var(--line); border-radius:8px; font:inherit; background:var(--paper); }}
button.chip {{ border:1px solid var(--line); background:var(--paper); border-radius:999px;
  padding:6px 14px; font:inherit; font-size:13px; cursor:pointer; }}
button.chip.on {{ background:var(--accent); color:#fff; border-color:var(--accent); }}
main {{ max-width:960px; margin:0 auto; padding:20px; display:grid; gap:14px; }}
article.card {{ background:var(--paper); border:1px solid var(--line); border-radius:12px;
  padding:16px 20px; }}
article.card header {{ display:flex; align-items:baseline; gap:12px; flex-wrap:wrap; }}
article.card h2 {{ font-size:20px; margin:0; letter-spacing:.08em; }}
.snb {{ font-size:12px; color:var(--muted); font-family:ui-monospace,monospace; }}
.tags em {{ font-style:normal; font-size:12px; background:var(--chip); border-radius:6px;
  padding:2px 8px; margin-left:6px; color:var(--muted); }}
.body {{ margin-top:6px; font-size:17px; }}
.none {{ color:var(--muted); }}
.src {{ margin-top:8px; font-size:12px; color:var(--muted); border-top:1px dashed var(--line);
  padding-top:6px; }}
.hidden {{ display:none; }}
footer.page {{ max-width:960px; margin:0 auto; padding:24px 20px 48px; color:var(--muted);
  font-size:12px; }}
</style>
</head>
<body>
<header class="top">
  <h1>神农本草经</h1>
  <div class="sub">SNB 365 条骨架 · 条序按顾观光本（SN-006） · {html.escape(doc['meta']['generated'])} 编译</div>
  <div class="stats">
    <div>条目 <b>{n}</b></div>
    <div>上品 <b>{c120}</b></div>
    <div>中品 <b>{c240}</b></div>
    <div>下品 <b>{c365}</b></div>
    <div>版本 <b>顾观光本</b>（孙本待接）</div>
  </div>
</header>

<nav class="controls">
  <input id="q" type="search" placeholder="搜药名 / SNB 号 / 正文…">
  <button class="chip on" data-pin="all">全部</button>
  <button class="chip" data-pin="上品">上品</button>
  <button class="chip" data-pin="中品">中品</button>
  <button class="chip" data-pin="下品">下品</button>
  <select id="bu" style="font:inherit;padding:8px 12px;border:1px solid var(--line);
    border-radius:8px;background:var(--paper)">
    <option value="all">全部部类</option>
    {''.join(f'<option>{html.escape(b)}</option>' for b in bu_list)}
  </select>
</nav>

<main id="list">
{''.join(cards)}
</main>

<footer class="page">
  数据源：50_data/52_l1_assembly/l1.json · 编译：08_tools/build_index.py ·
  骨架 SNB-001..365 锚定顾观光本卷首目录 · 条文标点保留电子本原样，未校勘 ·
  改数据请改 l1.json 后重编译，勿手改本页。
</footer>

<script>
const q = document.getElementById('q');
const bu = document.getElementById('bu');
const chips = [...document.querySelectorAll('button.chip')];
let pin = 'all';
function apply() {{
  const kw = q.value.trim().toLowerCase();
  const b = bu.value;
  document.querySelectorAll('article.card').forEach(c => {{
    let show = (pin === 'all' || c.dataset.pin === pin) &&
               (b === 'all' || c.dataset.bu === b) &&
               (!kw || c.dataset.search.toLowerCase().includes(kw));
    c.classList.toggle('hidden', !show);
  }});
}}
q.addEventListener('input', apply);
bu.addEventListener('change', apply);
chips.forEach(c => c.addEventListener('click', () => {{
  pin = c.dataset.pin;
  chips.forEach(x => x.classList.toggle('on', x === c));
  apply();
}}));
</script>
</body>
</html>'''

out_path = os.path.join(OUT, 'index.html')
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(page)
print('写入', out_path, len(page), '字符 ·', n, '条')
