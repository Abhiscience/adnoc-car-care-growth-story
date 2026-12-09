"""Build the print edition of the growth story as an A4 report PDF.

Content comes from index.html (tables, the UAE chart, the screenshots); the layout
here is a report layout made for paper. Every model button and screenshot links to
the live model. Run: python3 make_pdf.py  (needs playwright, pypdf, bs4, Chrome)
"""
import asyncio, os, re
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright
from pypdf import PdfReader

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'ADNOC_Car_Care_Growth_Story_Abhinav_Sharma.pdf')
CHROME = os.environ.get('CHROME', '/usr/bin/google-chrome')
SITE = 'https://abhiscience.github.io/'
STORY = SITE + 'adnoc-car-care-growth-story/'
GCC = SITE + 'gcc-car-care-touchpoint-model/GCC_Touchpoint_Model.html'
KZ = SITE + 'car-care-opex-toolkit/simulators/3G_Kaizen_Bay_Simulator.html#baytime'
SCN = SITE + 'car-care-opex-toolkit/simulators/Car_Care_Scenario_Simulator.html'
HUB = SITE + 'car-care-hub-twin/Car_Care_Hub_Twin.html'
SCORE = SITE + 'car-care-opex-toolkit/scorecard/car_care_scorecard.html'
GH = 'https://github.com/Abhiscience/'

src = BeautifulSoup(open(os.path.join(HERE, 'index.html')).read(), 'html.parser')
DEC = str(src.select_one('#c2 table.dec'))
BAYT = str(src.select_one('#c3 table.bayt'))
UAESVG = str(src.select_one('#uae svg'))
TRUST = str(src.select_one('#trust table'))
IMG = lambda n: 'file://' + os.path.join(HERE, 'img', n)


def links(*items):
    out = ''.join(f'<a class="lk{" p" if i == 0 else ""}" href="{u}">{t} ↗</a>' for i, (t, u) in enumerate(items))
    return f'<div class="links"><span>Open the model</span>{out}</div>'


def head(tag, title, q=None):
    qq = f'<div class="askq">Question {q}</div>' if q else ''
    return f'<header class="ch"><div class="tag">{tag}</div><h1>{title}</h1>{qq}</header>'


def fig(img, url, cap, cls=''):
    return (f'<figure class="{cls}"><a href="{url}"><img src="{IMG(img)}"></a>'
            f'<figcaption>{cap} <b>Click the picture to open the live model.</b></figcaption></figure>')


def build(pages):
    P = lambda k: pages.get(k, '')
    toc = [('problem', 'The problem', 'Non-fuel growth has stalled'),
           ('approach', 'The approach', 'Six questions, one chain of logic'),
           ('c1', 'Chapter 1 · Demand', 'Where are the cars?'),
           ('uae', 'UAE close-up', 'Dubai: half the cars, 9% of car care'),
           ('c2', 'Chapter 2 · Where and how', 'Retrofit first; new-builds only where they pay'),
           ('c3', "Chapter 3 · Today's bays", 'Make the 184 bays faster'),
           ('c4', 'Chapter 4 · The future site', 'Store brings the count, car care the revenue'),
           ('c5', 'Chapter 5 · Does it add up?', 'More than 10% is reachable'),
           ('c6', 'Chapter 6 · Running it', 'Measure it every month'),
           ('answer', 'The answer', 'Five moves, in this order'),
           ('ask', 'Over to you', 'Is bay capacity or demand the constraint?'),
           ('trust', 'How far to trust it', 'Sources and status of every input')]
    toc_html = ''.join(f'<a href="#{k}"><span class="t">{a}</span><span class="d">{b}</span><span class="pg">{P(k)}</span></a>' for k, a, b in toc)

    return f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@page {{ size: A4; margin: 17mm 15mm 15mm 15mm; }}
@page :first {{ margin: 0 0 12mm 0; }}
:root {{ --teal:#0f6b62; --teal2:#0b4a43; --ink:#16201f; --mut:#56625f; --line:#dfe5e3; --bg:#f3f6f5; --red:#a3263b; --amb:#b7791f; }}
* {{ box-sizing:border-box; }}
html {{ -webkit-print-color-adjust:exact; print-color-adjust:exact; }}
body {{ margin:0; font-family:"Fira Sans","DM Sans",Arial,sans-serif; font-weight:400; color:var(--ink); font-size:9.6pt; line-height:1.45; }}
a {{ color:var(--teal); text-decoration:none; }}
p {{ margin:0 0 6pt; }}
ul {{ margin:2pt 0 7pt; padding-left:13pt; }} li {{ margin:0 0 3pt; }}
b, strong {{ font-weight:600; }}

/* cover */
.cover {{ break-after:page; }}
.band {{ background:linear-gradient(135deg,#0b4a43,#0f6b62 60%,#16897d); color:#fff; padding:22mm 16mm 13mm; }}
.band .eye {{ font-size:8.5pt; letter-spacing:.14em; text-transform:uppercase; opacity:.8; font-weight:500; }}
.band h1 {{ font-size:27pt; line-height:1.12; font-weight:600; margin:7pt 0 9pt; max-width:165mm; }}
.band .sub {{ font-size:11pt; opacity:.92; max-width:160mm; margin:0 0 12pt; }}
.band .by {{ font-size:9pt; opacity:.85; border-top:1px solid rgba(255,255,255,.3); padding-top:7pt; }}
.band .by a {{ color:#fff; text-decoration:underline; }}
.cin {{ padding:9mm 16mm 0; }}
.h3 {{ font-size:8.3pt; letter-spacing:.13em; text-transform:uppercase; color:var(--teal); font-weight:600; margin:0 0 5pt; }}
.kpis {{ display:grid; grid-template-columns:repeat(4,1fr); gap:6pt; margin:0 0 9pt; }}
.kpi {{ border:1px solid var(--line); border-top:3px solid var(--teal); padding:6pt 8pt; border-radius:3px; }}
.kpi.bad {{ border-top-color:var(--red); }}
.kpi .v {{ font-size:17pt; font-weight:600; line-height:1.1; }} .kpi.bad .v {{ color:var(--red); }}
.kpi .l {{ font-size:7.8pt; color:var(--mut); line-height:1.3; margin-top:2pt; }}
.qbox {{ background:var(--bg); border-left:4px solid var(--teal); padding:8pt 11pt; margin:0 0 9pt; }}
.qbox .k {{ font-size:8pt; letter-spacing:.12em; text-transform:uppercase; color:var(--teal); font-weight:600; }}
.qbox .s {{ font-size:12pt; font-weight:500; line-height:1.3; margin-top:2pt; }}
.qbox.ans .s {{ font-size:10.5pt; font-weight:400; }}
.toc a {{ display:grid; grid-template-columns:52mm 1fr 10mm; gap:8pt; padding:4pt 0; border-bottom:1px dotted #c9d2cf; color:var(--ink); }}
.toc .t {{ font-weight:600; }} .toc .d {{ color:var(--mut); }} .toc .pg {{ text-align:right; color:var(--teal); font-weight:600; }}
.note {{ font-size:8pt; color:var(--mut); }}

/* chapters */
section {{ break-before:page; }}
section.flow {{ break-before:auto; margin-top:9mm; }}
header.ch {{ border-bottom:2px solid var(--teal); padding-bottom:5pt; margin-bottom:8pt; break-after:avoid; }}
header.ch .tag {{ display:inline-block; background:var(--teal); color:#fff; font-size:8pt; letter-spacing:.12em; text-transform:uppercase; font-weight:600; padding:2pt 7pt; border-radius:2px; }}
header.ch h1 {{ font-size:17pt; line-height:1.2; font-weight:600; margin:5pt 0 2pt; color:var(--ink); }}
header.ch .askq {{ font-size:9.5pt; color:var(--mut); font-style:italic; }}
h2 {{ font-size:11pt; font-weight:600; color:var(--teal2); margin:9pt 0 4pt; break-after:avoid; }}
.find {{ background:#e6f2ef; border-left:4px solid var(--teal); padding:6pt 10pt; margin:6pt 0 7pt; break-inside:avoid; }}
.find .k {{ display:block; font-size:7.8pt; letter-spacing:.12em; text-transform:uppercase; color:var(--teal); font-weight:600; margin-bottom:1pt; }}
.links {{ display:flex; flex-wrap:wrap; align-items:center; gap:5pt; margin:5pt 0 8pt; break-inside:avoid; }}
.links span {{ font-size:7.8pt; letter-spacing:.1em; text-transform:uppercase; color:var(--mut); font-weight:600; margin-right:2pt; }}
.lk {{ border:1px solid var(--teal); color:var(--teal); border-radius:12pt; padding:2pt 9pt; font-size:8.6pt; font-weight:500; }}
.lk.p {{ background:var(--teal); color:#fff; }}
figure {{ margin:4pt 0 0; break-inside:avoid; }}
figure img {{ width:100%; display:block; border:1px solid var(--line); border-radius:3px; }}
figcaption {{ font-size:7.8pt; color:var(--mut); margin-top:3pt; }}
.two {{ display:grid; grid-template-columns:1fr 1fr; gap:9mm; align-items:start; }}
.two.w {{ display:block; }}
#c4 figure {{ width:96mm; margin:6pt auto 0; }} #c5 figure {{ width:116mm; margin:6pt auto 0; }} #c3 figure {{ width:74mm; margin:4pt auto 0; }} #c6 figure {{ width:106mm; margin:6pt auto 0; }}
table.bayt th:nth-child(1) {{ width:27%; }} table.bayt th:nth-child(2) {{ width:14%; }} table.bayt th:nth-child(3), table.bayt th:nth-child(4), table.bayt th:nth-child(5) {{ width:10%; }}
.ty {{ white-space:nowrap; }}

/* tables */
table {{ width:100%; border-collapse:collapse; font-size:8.3pt; margin:3pt 0 5pt; }}
th {{ text-align:left; font-size:7.3pt; letter-spacing:.06em; text-transform:uppercase; color:#fff; background:var(--teal2); font-weight:600; padding:4pt 5pt; vertical-align:bottom; }}
td {{ padding:3.5pt 5pt; border-bottom:1px solid var(--line); vertical-align:top; }}
tbody tr:nth-child(even) td {{ background:#f7f9f8; }}
tr {{ break-inside:avoid; }} thead {{ display:table-header-group; }}
.n {{ text-align:right; white-space:nowrap; }}
.cty {{ display:block; font-size:7.3pt; color:var(--mut); }}
.pill {{ display:inline-block; font-size:7.5pt; line-height:1.25; padding:1.5pt 5pt; border-radius:3px; }}
.pill.a {{ background:#fbf0dc; color:#7a4f0f; }} .pill.r {{ background:#f8e1e5; color:#7d1a2c; }} .pill.g {{ background:#dff0ea; color:#0b4a43; }}
.conf {{ display:block; font-size:7pt; color:var(--mut); margin-top:1pt; }}
.ty {{ font-size:7.3pt; padding:1pt 5pt; border-radius:8pt; border:1px solid; }}
.ty.w {{ color:var(--red); }} .ty.n {{ color:var(--mut); }} .ty.v {{ color:var(--teal); }}
.sv {{ color:var(--teal); font-weight:600; }}
tr.tot td {{ border-top:1.5px solid var(--ink); background:#fff !important; }}
.tag {{ font-size:7.3pt; padding:1pt 5pt; border-radius:8pt; }}
.tag.v {{ background:#dff0ea; color:#0b4a43; }} .tag.e {{ background:#fbf0dc; color:#7a4f0f; }}
.minikpi {{ display:grid; grid-template-columns:repeat(4,1fr); gap:6pt; margin:6pt 0; }}
.minikpi div {{ border:1px solid var(--line); border-top:3px solid var(--teal); padding:5pt 7pt; }}
.minikpi b {{ display:block; font-size:14pt; color:var(--teal); }} .minikpi span {{ font-size:7.8pt; color:var(--mut); }}
.chain {{ display:grid; grid-template-columns:repeat(3,1fr); gap:6pt; margin:6pt 0 4pt; }}
.chain a {{ display:block; border:1px solid var(--line); border-left:4px solid var(--teal); padding:6pt 8pt; color:var(--ink); }}
.chain .n {{ font-size:15pt; font-weight:600; color:var(--teal); line-height:1; }}
.chain .t {{ font-weight:600; margin-top:3pt; }} .chain .p {{ font-size:8pt; color:var(--mut); }}
.moves {{ counter-reset:m; }}
.move {{ display:grid; grid-template-columns:9mm 1fr 22mm; gap:6pt; align-items:start; border-bottom:1px solid var(--line); padding:6pt 0; break-inside:avoid; }}
.move:before {{ counter-increment:m; content:counter(m); font-size:18pt; font-weight:600; color:var(--teal); line-height:1; }}
.move h3 {{ font-size:10.3pt; margin:0 0 2pt; font-weight:600; }} .move p {{ margin:0; }}
.move .ev {{ font-size:8pt; text-align:right; font-weight:500; }}
.bigq {{ font-size:15pt; font-weight:600; color:var(--teal2); border-left:5px solid var(--teal); padding:4pt 0 4pt 12pt; margin:4pt 0 9pt; }}
.uaekpi {{ display:grid; grid-template-columns:repeat(3,1fr); gap:6pt; margin:2pt 0 8pt; }}
.uaekpi div {{ border:1px solid var(--line); border-top:3px solid var(--red); padding:5pt 8pt; }}
.uaekpi div:last-child {{ border-top-color:var(--teal); }}
.uaekpi b {{ display:block; font-size:17pt; color:var(--red); }} .uaekpi div:last-child b {{ color:var(--teal); }}
.uaekpi span {{ font-size:8pt; color:var(--mut); }}
.uaesvg {{ width:100%; height:auto; font-family:"Fira Sans",Arial,sans-serif; }}
table.dec th:nth-child(1) {{ width:19%; }} table.dec th:nth-child(2) {{ width:8%; }} table.dec th:nth-child(3) {{ width:12%; }}
table.dec th:nth-child(4) {{ width:21%; }} table.dec th:nth-child(5) {{ width:8%; }} table.dec th:nth-child(6) {{ width:32%; }}
table.dec td {{ padding:3pt 5pt; }}
#uae figure {{ width:90%; margin-left:auto; margin-right:auto; }}
#c1 figure {{ width:96%; margin:0 auto; }}
.endnote {{ margin-top:10pt; padding-top:6pt; border-top:1px solid var(--line); font-size:8pt; color:var(--mut); }}
</style></head><body>

<div class="cover">
 <div class="band">
  <div class="eye">Capstone · outside-in strategy for a GCC fuel retailer</div>
  <h1>From 1.9% to 10%: how car care can restart ADNOC Distribution's non-fuel growth</h1>
  <p class="sub">One business problem worked through in six steps. Each chapter links to the working model behind it, so every number can be opened, tested and changed.</p>
  <div class="by">Abhinav Sharma · MBA International Business, Curtin University Dubai · December 2026<br>
  Independent work built only on public information; not ADNOC Distribution material. Online version: <a href="{STORY}">abhiscience.github.io/adnoc-car-care-growth-story</a></div>
 </div>
 <div class="cin">
  <div class="h3">The situation at a glance</div>
  <div class="kpis">
   <div class="kpi bad"><div class="v">+1.9%</div><div class="l">UAE non-fuel transactions, 9M 2026 (+9.3% in 2025)</div></div>
   <div class="kpi bad"><div class="v">25.7%</div><div class="l">Store conversion, 9M 2026 (26.6% in 2025)</div></div>
   <div class="kpi"><div class="v">1,081</div><div class="l">Stations: 570 UAE, 264 Saudi Arabia, 247 Egypt</div></div>
   <div class="kpi"><div class="v">184 / 157</div><div class="l">UAE car-wash / lube sites; almost none at the new Saudi stations</div></div>
  </div>
  <div class="qbox"><div class="k">The question</div><div class="s">What would it take to grow UAE non-fuel transactions by more than 10% in 2027, and where and how should car care carry that growth?</div></div>
  <div class="qbox ans"><div class="k">The answer in brief</div><div class="s">Five moves, cheapest first: win back store conversion, speed up today's 184 lube bays (≈AED 57m a year), retrofit before building, grow Saudi Arabia through partner sites, and hold new-builds in Egypt. Together they give a median <b>+10.7%</b> with a <b>65%</b> chance of beating 10%.</div></div>
  <div class="h3" style="margin-top:4pt">Contents <span style="text-transform:none;letter-spacing:0;color:var(--mut);font-weight:400">· click any line to jump; every "Open the model" button opens the live model</span></div>
  <div class="toc">{toc_html}</div>
 </div>
</div>

<section id="problem">
 {head('The problem', 'Non-fuel growth has stalled just as the strategy needs it to accelerate')}
 <p>ADNOC Distribution's plan to 2030 is to double non-fuel transactions against 2023, triple car washes and double oil changes. In 2025 non-fuel transactions in the UAE grew 9.3%. In the first nine months of 2026 that growth fell to 1.9%, and the share of fuel customers who also buy in the store slipped from 26.6% to 25.7%. Meanwhile the network kept growing fast, mostly in Saudi Arabia, but car care did not grow with it.</p>
 <p>Getting from the 2026 estimate of 55.0 million transactions to 60.5 million in 2027 means finding about <b>5.5 million extra transactions in one year</b>.</p>
</section>

<section id="approach" class="flow">
 {head('The approach', 'Six questions, six pieces of work, one chain of logic')}
 <p>Each step answers one question and hands its result to the next. Click a step to jump to its chapter.</p>
 <div class="chain">
  <a href="#c1"><div class="n">01</div><div class="t">Where are the cars?</div><div class="p">GCC touchpoint map · p. {P('c1')}</div></a>
  <a href="#c2"><div class="n">02</div><div class="t">Where to add car care, and how?</div><div class="p">Service-gap check · p. {P('c2')}</div></a>
  <a href="#c3"><div class="n">03</div><div class="t">Can today's bays do more?</div><div class="p">Kaizen bay simulator · p. {P('c3')}</div></a>
  <a href="#c4"><div class="n">04</div><div class="t">What does a future site look like?</div><div class="p">Car Care Hub Twin · p. {P('c4')}</div></a>
  <a href="#c5"><div class="n">05</div><div class="t">Does it add up to 10%?</div><div class="p">Monte Carlo simulation · p. {P('c5')}</div></a>
  <a href="#c6"><div class="n">06</div><div class="t">How would we run it?</div><div class="p">Scorecard and risk register · p. {P('c6')}</div></a>
 </div>
 <h2>The working models behind the story</h2>
 <table><thead><tr><th>Model</th><th>What it does</th><th>Live model</th></tr></thead><tbody>
  <tr><td><b>GCC Touchpoint Model</b></td><td>Vehicles, stations and car-care sites by trade area in the UAE, Saudi Arabia and Egypt; service-gap check; 20,000-run Monte Carlo of 2027</td><td><a href="{GCC}">Open ↗</a> · <a href="{GH}gcc-car-care-touchpoint-model">Code ↗</a></td></tr>
  <tr><td><b>Kaizen Bay Simulator</b></td><td>Discrete-event simulation of a lube bay with eight Kaizen fixes, scaled to 184 bays</td><td><a href="{KZ}">Open ↗</a> · <a href="{GH}car-care-opex-toolkit">Code ↗</a></td></tr>
  <tr><td><b>Car Care Scenario Simulator</b></td><td>Commercial view of the same bays: utilisation, add-on attach, retention</td><td><a href="{SCN}">Open ↗</a></td></tr>
  <tr><td><b>Car Care Hub Twin</b></td><td>Animated digital twin of one station, levers switched on one at a time</td><td><a href="{HUB}">Open ↗</a> · <a href="{GH}car-care-hub-twin">Code ↗</a></td></tr>
  <tr><td><b>OpEx toolkit</b></td><td>Network scorecard, risk register, mystery-shop programme, lever plan</td><td><a href="{SCORE}">Open ↗</a> · <a href="{GH}car-care-opex-toolkit">Code ↗</a></td></tr>
 </tbody></table>
</section>

<section id="c1" class="flow">
 {head('Chapter 1 · Demand', "Car-care demand follows the cars, and most of the cars are not where ADNOC's car care is", '01: Where are the cars?')}
 <p>I mapped the three ADNOC Distribution markets at trade-area level: <b>32.4 million registered vehicles</b> (UAE 4.65m, Saudi Arabia 16.7m, Egypt 11.1m, all from official counts) against every ADNOC station and car-care site I could verify. The map places 27.4 million of them in named trade areas: about 5 million Saudi vehicles have no published region, so the Saudi areas on the map add up to 11.7 million.</p>
 <ul>
  <li>All 581 UAE fuel sites were read one by one from ADNOC's own station finder, including which offer car care. The finder also lists marine, mobile and truck sites, which is why ADNOC's results report 570 stations.</li>
  <li>88 of the 264 Saudi stations were located on public maps; the rest are spread by vehicle numbers and marked as estimates.</li>
  <li>The map has three views: where the cars are, where ADNOC is, and where car care is missing.</li>
 </ul>
 <div class="find"><span class="k">Key finding</span>The UAE is largely served, except Dubai, where ADNOC only arrived in 2018. <b>Saudi Arabia is the gap:</b> Riyadh has about 410,000 vehicles for each ADNOC car-care site, Jeddah about 560,000 and Dammam about 320,000.</div>
 {links(('Open the map', GCC + '#map-sec'), ('Model and data', GH + 'gcc-car-care-touchpoint-model'))}
 {fig('1_map_gap.jpg', GCC + '#map-sec', 'View 3, "Where car care is missing": red bubbles mark the most cars without ADNOC car care.')}
</section>

<section id="uae" class="flow">
 {head('Chapter 1 · UAE close-up', "Half of the UAE's cars are in Dubai, but under 1 in 10 of ADNOC's car-care sites")}
 <div class="uaekpi">
  <div><b>50%</b><span>of UAE vehicles are registered in Dubai (2.3m of 4.65m)</span></div>
  <div><b>9%</b><span>of ADNOC's 184 UAE car-care sites are in Dubai: 17 sites</span></div>
  <div><b>234k</b><span>vehicles per car-care site in Dubai Core, vs about 11k on Abu Dhabi mainland</span></div>
 </div>
 <figure>{UAESVG}<figcaption>Sources: Salik (UAE vehicles, Q3 2025), RTA (Dubai share); ADNOC station finder (car-care sites, 9 Dec 2026). Split within each emirate is estimated. Cars per site: red 60k+, amber 20–60k, green under 20k.</figcaption></figure>
 <div class="find"><span class="k">What it means</span>Dubai Core, New Dubai, Dubai East and Dubai South all run at 67,000–234,000 cars per ADNOC car-care site, against 6,000–19,000 across Abu Dhabi. Dubai is where the UAE plan should add capacity first.</div>
 {links(('Open the UAE view', GCC + '#uae-parc'))}
</section>

<section id="c2" class="flow">
 {head('Chapter 2 · Where and how', 'Retrofit first, everywhere. Owned new-builds only where they pay back', '02: Where to add car care, and how?')}
 <p>For every area with 400,000+ vehicles I worked out how many oil changes its cars need, how many ADNOC and the quick-lube chains do today, what goes to independent garages, and how much ADNOC could realistically win. Then I tested our 24-month plan (<b>134 car-care additions: 98 retrofits, 36 new-builds</b>) against that demand, with a low and a high case.</p>
 <ul>
  <li><b>Saudi Arabia:</b> ADNOC does under 1% of quick-lube oil changes in Riyadh, Jeddah and Dammam. About AED 252m a year is winnable, but a retrofit pays back in about 2 years and an owned new-build in about 9: retrofit every feasible station, then use leased or partner sites.</li>
  <li><b>UAE:</b> Dubai justifies its planned new-builds (about 6.6-year payback, little room to retrofit). Sharjah and Abu Dhabi mainland have retrofit room the plan had not used.</li>
  <li><b>Egypt:</b> lube is already at about 92% of stations and the ticket is about AED 60; a new-build would take 20+ years to pay back. Drop the 6 planned new-builds and fill the existing bays.</li>
 </ul>
 <div class="find"><span class="k">Decision confirmed, with three changes</span>Retrofit-first holds. Saudi new-builds become partner or leased sites; Egypt new-builds are dropped; Sharjah and Abu Dhabi mainland retrofits are added.</div>
 {links(('Open the decision check', GCC + '#service-gap'), ('Data table', GH + 'gcc-car-care-touchpoint-model/blob/main/service_gap.csv'))}
 <h2>Decision check, area by area</h2>
 {DEC}
 <p class="note">Areas with 400,000+ vehicles. Payback shown as retrofit / owned new-build. Low case: demand −20%, quick-lube share −25%, competitor throughput +25%; high case the reverse. High confidence means even the low case supports the plan.</p>
</section>

<section id="c3">
 {head("Chapter 3 · Today's bays", 'Before building more bays, make the 184 we have faster', "03: Can today's bays do more?")}
 <p>184 lube bays at 157 lube sites. Average bay use is under 45%, yet more than one driver in four who arrives at a lube bay leaves without being served, mostly in the evening peak. A discrete-event simulation of one bay, scaled to the network, tests eight Kaizen fixes; each is credited only for the gap ADNOC has not already closed.</p>
 <div class="minikpi">
  <div><b>27.6 → 20.0</b><span>minutes per lube job (28% faster)</span></div>
  <div><b>107,000</b><span>bay hours freed a year</span></div>
  <div><b>12.6 → 18.6</b><span>cars served per bay a day</span></div>
  <div><b>AED 57m</b><span>extra gross profit a year</span></div>
 </div>
 <h2>Bay time table: minutes per step of one lube job</h2>
 {BAYT}
 <p class="note">"Today" already credits what ADNOC has in place from public evidence. All eight fixes ticked. Maximum jobs per bay in a 16-hour day rise from 35 to 48. A separate commercial view of the same bays finds about AED 66m; the two overlap and should not be added.</p>
 <div class="find"><span class="k">Key finding</span>The fastest money in car care is in the bays ADNOC already owns. The extra jobs come from fewer drivers lost at the peak, not from idle off-peak time.</div>
 {links(('Open the Kaizen bay simulator', KZ), ('Scenario simulator', SCN), ('Toolkit code', GH + 'car-care-opex-toolkit'))}
 {fig('3b_scenario.jpg', SCN, 'Car Care Scenario Simulator: the commercial view of the same bays (utilisation, add-on attach, retention).')}
</section>

<section id="c4">
 {head('Chapter 4 · The future site', 'At one forecourt, the store brings the transactions and car care brings the revenue', '04: What does a future site look like?')}
 <div class="two w">
  <div>
   <p>A digital twin of an illustrative ADNOC-style station plays the plan forward one lever at a time: store conversion, wash levers, lube levers and add-on sales. Every car is animated by what it came for, and a station turns red when it cannot keep up.</p>
   <h2>Busy hour, today vs plan</h2>
   <table><thead><tr><th>Measure</th><th class="n">Today</th><th class="n">Plan</th><th class="n">Change</th></tr></thead><tbody>
    <tr><td>Non-fuel transactions</td><td class="n">60</td><td class="n">70</td><td class="n sv">+16%</td></tr>
    <tr><td>Non-fuel revenue (AED)</td><td class="n">2,500</td><td class="n">3,158</td><td class="n sv">+26%</td></tr>
    <tr><td>Car care share of revenue</td><td class="n">68%</td><td class="n">73%</td><td class="n sv">+5 pts</td></tr>
    <tr><td>Tunnel wash load, month 24</td><td class="n"></td><td class="n">70%</td><td class="n">next limit</td></tr>
   </tbody></table>
   <div class="find"><span class="k">Key finding</span>Transactions and revenue come from different places. Conversion is how the count grows; car care is where the money is. New sites should plan for the wash tunnel to be the next constraint.</div>
   {links(('Open the Hub Twin', HUB), ('Model and code', GH + 'car-care-hub-twin'))}
  </div>
  {fig('4_hub.jpg', HUB, 'Car Care Hub Twin: press "Play the plan" to switch levers on one at a time.')}
 </div>
</section>

<section id="c5">
 {head('Chapter 5 · Does it add up?', 'More than 10% is reachable, but not with car care alone', '05: Does it add up to 10%?')}
 <div class="two w">
  <div>
   <p>Twelve growth levers, each with a low, base and high value and a chance of being delivered, run through <b>20,000 simulations of 2027</b>.</p>
   <table><thead><tr><th>Scenario</th><th class="n">Median growth</th><th class="n">Chance &gt;10%</th></tr></thead><tbody>
    <tr><td>No new levers</td><td class="n">+2.1%</td><td class="n">0%</td></tr>
    <tr><td>Car care levers only</td><td class="n">+4.9%</td><td class="n">0%</td></tr>
    <tr><td>All except store conversion recovery</td><td class="n">+8.5%</td><td class="n">11%</td></tr>
    <tr><td><b>Full programme</b></td><td class="n"><b>+10.7%</b></td><td class="n"><b>65%</b></td></tr>
   </tbody></table>
   <div class="find"><span class="k">Key finding</span>Store conversion is the swing factor for the count: getting it back to its 2025 level is worth about 1.4 million transactions. Car care carries the value: one lube job is worth about ten store baskets.</div>
   {links(('Open the simulation', GCC + '#sim'), ('Lever plan with owners', GCC + '#plan'))}
  </div>
  {fig('5_montecarlo.jpg', GCC + '#sim', '20,000 runs: the full programme clears 10% in about two runs out of three.')}
 </div>
</section>

<section id="c6">
 {head('Chapter 6 · Running it', 'A plan only works if it is measured every month', '06: How would we run it?')}
 <div class="two w">
  <div>
   <p>The operating toolkit turns the plan into routines a car-care manager can run.</p>
   <ul>
    <li><b>Network scorecard:</b> 14 KPIs against target, a driver tree from bay time to gross profit per site, and a league table of which sites to visit first.</li>
    <li><b>Risk register:</b> 15 risks on a 5×5 heat map, with owners and mitigations.</li>
    <li><b>Mystery-shop programme:</b> site plan, scoring template and analysis, to check the bay times and upsell the models assume.</li>
    <li><b>Lever plan:</b> owner, KPI, 2027 target, AED value and first 30, 60 and 90 days for each lever.</li>
   </ul>
   <div class="find"><span class="k">Key finding</span>The measures that matter most are drivers lost to the queue, job cycle time, add-on attach and comeback rate. They link the bay floor to the profit line.</div>
   {links(('Open the scorecard', SCORE), ('Risk register', GH + 'car-care-opex-toolkit/tree/main/risk'), ('Mystery shop', GH + 'car-care-opex-toolkit/tree/main/mystery_shop'))}
  </div>
  {fig('6_scorecard.jpg', SCORE, 'Scorecard on sample data: which KPIs are off target, and which sites to visit first.')}
 </div>
</section>

<section id="answer">
 {head('The answer', 'Five moves, in this order')}
 <p>Put together, the six pieces of work give one recommendation. The order matters: the cheapest, fastest money comes first.</p>
 <div class="moves">
  <div class="move"><div><h3>Win back store conversion</h3><p>Return conversion to its 2025 level. It is the biggest swing in the transaction count, worth about 1.4 million transactions.</p></div><a class="ev" href="#c5">Chapter 5, p. {P('c5')} →</a></div>
  <div class="move"><div><h3>Make today's 184 lube bays faster</h3><p>Run the Kaizen programme: 27.6 to 20 minutes a job, about AED 57m of gross profit a year, with little capital.</p></div><a class="ev" href="#c3">Chapter 3, p. {P('c3')} →</a></div>
  <div class="move"><div><h3>Retrofit before building</h3><p>Add bays at existing stations first: Dubai, Sharjah and Abu Dhabi mainland in the UAE, and every feasible Saudi station (about 67 in the big cities). Retrofits pay back in about 1.5 to 2 years.</p></div><a class="ev" href="#c2">Chapter 2, p. {P('c2')} →</a></div>
  <div class="move"><div><h3>Grow Saudi car care with partners, not owned new-builds</h3><p>Saudi Arabia holds most of the winnable demand (about AED 252m a year), but owned new-builds take about 9 years to pay back. Use leased or partner sites, such as quick-lube pods on dealer forecourts. Keep owned new-builds for Dubai.</p></div><a class="ev" href="#c2">Chapter 2, p. {P('c2')} →</a></div>
  <div class="move"><div><h3>Hold new-builds in Egypt; design new sites around the wash tunnel</h3><p>Egypt's bays are already in place; fill them. In new Hub sites, plan wash capacity first, because it is the next constraint.</p></div><a class="ev" href="#c4">Chapter 4, p. {P('c4')} →</a></div>
 </div>
 <div class="qbox" style="margin-top:8pt"><div class="k">Result</div><div class="s" style="font-size:10.5pt;font-weight:400">The full programme gives a median of <b>+10.7%</b> UAE non-fuel transaction growth in 2027, with about a <b>two-in-three chance</b> of beating 10%. Car care alone gets to about +5%, but it brings most of the profit.</div></div>
</section>

<section id="ask" class="flow">
 {head('Over to you', 'The question I would most like to answer with you')}
 <div class="bigq">Is bay capacity or demand the real constraint today?</div>
 <p>The answer decides the order of the plan. If drivers are leaving full queues at the evening peak, <b>capacity</b> is the constraint: speed up the bays first (Chapter 3), then retrofit. If bays sit idle because too few drivers come in for an oil change, <b>demand</b> is the constraint: lead with the prompt at the pump, booking and reminders, and build only where the cars are (Chapters 1 and 2). From the outside the models point to capacity at the peak and demand off-peak, but your own bay data would settle it in a week.</p>
 <h2>Two more I would bring to the first conversation</h2>
 <ul>
  <li>What stops a Saudi dealer-owned station from adding a lube bay today: forecourt space, permits, or the dealer's appetite?</li>
  <li>Which single car-care KPI does leadership review every month, and is it the one that moves gross profit?</li>
 </ul>
</section>

<section id="trust">
 {head('How far to trust it', 'Every number is either verified or labelled as an estimate')}
 {TRUST}
 <p class="note">Re-check all figures against ADNOC Distribution's FY 2026 results (due about February 2027) before relying on them.</p>
 <div class="endnote">Built by Abhinav Sharma. Python models (Monte Carlo, discrete-event simulation, queueing) with interactive HTML front ends, developed with AI-assisted engineering. All inputs are public or stated assumptions; no confidential ADNOC Distribution data was used. Online version and all models: <a href="{STORY}">abhiscience.github.io/adnoc-car-care-growth-story</a> · <a href="https://github.com/Abhiscience">github.com/Abhiscience</a></div>
</section>
</body></html>'''


HEADER = '<span></span>'
FOOTER = ('<div style="font-family:Arial;font-size:7.5px;color:#7a8583;width:100%;padding:0 15mm;display:flex;'
          'justify-content:space-between"><span>From 1.9% to 10%: how car care can restart ADNOC Distribution\'s non-fuel growth · Abhinav Sharma</span>'
          '<span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>')


async def render(html, path):
    tmp = os.path.join(HERE, '.print.html')
    open(tmp, 'w').write(html)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME)
        pg = await b.new_page()
        await pg.goto('file://' + tmp)
        await pg.wait_for_function("[...document.images].every(i => i.complete && i.naturalWidth > 0)")
        await pg.pdf(path=path, format='A4', print_background=True, prefer_css_page_size=True,
                     display_header_footer=True, header_template=HEADER, footer_template=FOOTER)
        await b.close()
    os.remove(tmp)


def find_pages(path):
    """Page number of each section, found from its tag line in the PDF text."""
    marks = {'problem': 'THE PROBLEM', 'approach': 'THE APPROACH', 'c1': 'CHAPTER 1 · DEMAND', 'uae': 'UAE CLOSE-UP',
             'c2': 'CHAPTER 2 ·', 'c3': 'CHAPTER 3 ·', 'c4': 'CHAPTER 4 ·', 'c5': 'CHAPTER 5 ·', 'c6': 'CHAPTER 6 ·',
             'answer': 'THE ANSWER', 'ask': 'OVER TO YOU', 'trust': 'HOW FAR TO TRUST IT'}
    texts = [pg.extract_text() or '' for pg in PdfReader(path).pages]
    found = {}
    for k, m in marks.items():
        for i, t in enumerate(texts[1:], start=2):
            if m.upper() in t.upper():
                found[k] = i
                break
    return found


async def main():
    await render(build({}), OUT)
    pages = find_pages(OUT)
    await render(build(pages), OUT)
    print(len(PdfReader(OUT).pages), 'pages', pages)

asyncio.run(main())
