import asyncio, os
from playwright.async_api import async_playwright
PRINT_CSS = """
@page { size: A4; margin: 14mm 13mm 16mm 13mm; }
nav.top { display:none !important; }
html { scroll-behavior:auto; }
body { font-size: 11.5pt; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
header.hero { padding: 6mm 0 8mm; }
section { padding: 9mm 0 !important; border-bottom: none; }
section.band { background: #f5f7f6 !important; }
section#c1, section#c2, section#c3, section#c4, section#c5, section#c6, section#answer, section#trust { break-before: page; }
.wrap { max-width: none; padding: 0 2mm; }
h1 { font-size: 30pt; } h2 { font-size: 21pt; }
.figwide .shot { max-width: 100%; }
figure, .shot, .found, .kpi, .move, .minikpi div, .uaekpi div, tr, .q { break-inside: avoid; }
.dectable h3, .figwide h3 { break-after: avoid; }
.tablewrap { overflow: visible !important; }
.dec { min-width: 0 !important; font-size: 9.5pt; }
.bayt td:nth-child(2), .bayt th:nth-child(2) { display: table-cell !important; }
.btns { margin-top: 10px; }
.btn { padding: 5px 12px; font-size: 10pt; }
.btn::after { content: " \\2197"; }
.chain a { padding: 10px; }
#uae .shot div { overflow: visible !important; }
#uae svg { min-width: 0 !important; }
section#approach, section#ask { break-before: page; }
#uae { break-before: page; }
.chain { break-inside: avoid; grid-template-columns: repeat(3,1fr) !important; }
#c4 .figwide .shot { max-width: 56%; margin: 0 auto !important; }
#c5 .figwide .shot { max-width: 62%; margin: 0 auto !important; }
#c6 .figwide .shot { max-width: 58%; margin: 0 auto !important; }
#c1 .figwide .shot { max-width: 100%; }

.pdfnote { font-size: 10pt; color: #4b5654; border: 1px solid #e2e6e4; border-radius: 8px; padding: 8px 12px; margin-top: 16px; }
"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'))
        pg = await b.new_page(viewport={'width':1100,'height':1400})
        await pg.goto('file://' + os.path.abspath('index.html'))
        await pg.evaluate("""() => {
          document.querySelectorAll('img[loading]').forEach(i => i.removeAttribute('loading'));
          // make in-page and image links point to the live site so they work from the PDF
          const base='https://abhiscience.github.io/adnoc-car-care-growth-story/';
          const M={'img/1_map_gap.jpg':'https://abhiscience.github.io/gcc-car-care-touchpoint-model/GCC_Touchpoint_Model.html#map-sec',
                   'img/4_hub.jpg':'https://abhiscience.github.io/car-care-hub-twin/Car_Care_Hub_Twin.html',
                   'img/5_montecarlo.jpg':'https://abhiscience.github.io/gcc-car-care-touchpoint-model/GCC_Touchpoint_Model.html#sim',
                   'img/6_scorecard.jpg':'https://abhiscience.github.io/car-care-opex-toolkit/scorecard/car_care_scorecard.html'};
          document.querySelectorAll('figure.shot > a[href^="img/"]').forEach(a => { a.href = M[a.getAttribute('href')] || (base + a.getAttribute('href')); });
          document.querySelectorAll('figure.shot figcaption').forEach(c => { if (c.closest('#uae')) return; c.insertAdjacentHTML('beforeend', ' <b>Click the picture to open the live model.</b>'); });
          const by = document.querySelector('header.hero .by');
          const n = document.createElement('div'); n.className='pdfnote';
          n.innerHTML = 'Every button and link in this PDF opens the live, interactive model in your browser. Online version: <a href="'+base+'">abhiscience.github.io/adnoc-car-care-growth-story</a>';
          by.after(n);
        }""")
        await pg.add_style_tag(content=PRINT_CSS)
        await pg.wait_for_function("[...document.images].every(i => i.complete && i.naturalWidth > 0)")
        await pg.emulate_media(media='print')
        await pg.pdf(path='./ADNOC_Car_Care_Growth_Story_Abhinav_Sharma.pdf', format='A4', print_background=True,
                     margin={'top':'14mm','bottom':'16mm','left':'13mm','right':'13mm'},
                     display_header_footer=True, header_template='<span></span>',
                     footer_template='<div style="font-size:8px;color:#7a8583;width:100%;padding:0 13mm;display:flex;justify-content:space-between;font-family:Arial"><span>From 1.9% to 10%: car care growth story · Abhinav Sharma</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>')
        await b.close()
asyncio.run(main())
