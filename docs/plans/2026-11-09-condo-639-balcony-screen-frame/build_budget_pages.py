"""Single budget calculation for the current six-carrier design and shared plan/PDF."""
from pathlib import Path
RATE=35
P=Path(__file__).resolve().parent
PROOF=[
 ('One narrow 50 W panel',526,526,'https://ai24shop.com/product/38314','Panel-only variant; proof-order delivery unknown'),
 ('Shared 40 A-class MPPT',1500,2500,'https://www.epever.com/wp-content/uploads/2024/01/XTRA-N-G3-BLE-Manual-EN-V1.8.pdf','Generic allowance, not a verified EPEVER price; compare China quote'),
 ('Small 12 V 20 Ah AGM proof battery',725,1100,'https://www.lazada.co.th/tag/lithium-battery-12v-20ah/','Verify actual AGM SKU, charge profile/current and controller limit; not a lithium selection'),
 ('Regulated 12 V buck–boost',250,500,'https://www.lazada.co.th/tag/automatic-buck-boost-converter-module/','Size input range, continuous watts and cooling to loads'),
 ('Regulated 24 V boost',300,650,'https://www.lazada.co.th/tag/dc-to-dc-12/','Shared 12.8 V battery input; verify supported loads'),
 ('Starter wiring/protection allowance',300,600,'https://www.lazada.co.th/tag/house-fuse-box/','Only an allowance: price the complete fuses, isolators, buses, LVD, SPD, enclosure and connectors before ordering'),
 ('Small DC proof lights/test loads',100,250,'https://www.homepro.co.th/m/search?q=led+light+strip','Both outputs tested after dark; room-lighting quantity not specified'),
]
EXPAND=[('Five further narrow 50 W modules',2630,2630,'https://ai24shop.com/product/38314','Reuse carriers and MPPT; split-order delivery unknown'),('Extra wiring/protection allowance',700,1200,'https://www.lazada.co.th/tag/house-fuse-box/','Increment beyond proof, including added protected PV branches; complete BOM price still open')]
BATT=(4250,5000)
def total(rows):return sum(x[1] for x in rows),sum(x[2] for x in rows)
def money(a,b=None):
 b=a if b is None else b
 ba=f'฿{a:,}' if a==b else f'฿{a:,}–{b:,}'
 us=f'≈${round(a/RATE):,}' if a==b else f'≈${round(a/RATE):,}–{round(b/RATE):,}'
 return f'{ba} <small>{us}</small>'
def rows_md(rows):
 return '| Purchase | Allowance | Source / basis |\n|---|---|---|\n'+'\n'.join(f'| {n} | {money(a,b)} | [{note}]({url}) |' for n,a,b,url,note in rows)+'\n'
def budget_markdown():
 a,b=total(PROOF);c,d=total(EXPAND)
 return f'''### Stage 1 · Revised base window, mesh and rain-barrier provision

| Installer item | Known earlier amount / quote status |
|---|---|
| Main window and six plastic-pet-mesh carriers | {money(15000)}; final specification repriced as R |
| Existing awning removal | {money(1500)} |
| Backing/support plates, fillers, retaining strips, carrier seals and drainage | Include final agreed scope in revised window quote R; not assumed free |
| New-window installation | Included or extra I: installer to confirm |

**Known stage 1 baseline: {money(16500)} + R + I.** No separate polycarbonate-sheet allowance. Stage 1 alone is not a claim that the unfinished solar/rain assembly already excludes rain. A mesh-only opening remains unsuitable for away-use rain protection until all required barriers are installed and tested.

### Stage 2 · One populated carrier and complete minimum DC proof

{rows_md(PROOF)}
**Stage 2 equipment allowance: {money(a,b)} + L2 + D2.** D2 includes unpriced proof-order delivery/tax. Uses one shared MPPT from the outset; do not add a temporary PWM controller or charge for a second controller later. Mechanical support is in the revised window quote. A complete proof includes fitting/removal, charging, battery storage, regulated 12 V and 24 V, protected circuits and small-light operation after dark. Unpopulated positions remain mesh-only, so this proof does not establish full-opening rain exclusion. A very small battery is usable only if its charge-current limit and test loads are verified.

### Stage 3 · Populate the other five carriers; upgrade only what is needed

{rows_md(EXPAND)}
**Stage 3 before storage change: {money(c,d)} + L3 + D3.** Reuse all six base carriers, shared MPPT and existing DC converters. No new solar-carrier set is purchased.

[Conditional battery replacement](https://www.lazada.co.th/products/pdp-i5706343045.html): **{money(*BATT)}**, example one 12.8 V 50 Ah LiFePO4 pack with BMS, bought through the Thailand market. Replace the AGM; do not parallel the chemistries. More PV alone does not dictate more storage. Keep the AGM only with suitable charging limits and sufficient capacity. Verify the replacement battery's permitted charging current. **Stage 3 with this replacement allowance: {money(c+BATT[0],d+BATT[1])} + L3 + D3.**

### Cumulative planning totals

| Scope | Known/allowance total | Additional unknowns |
|---|---|---|
| Stage 1 + one-panel complete proof | {money(16500+a,16500+b)} | R + I + L2 + D2 |
| All six populated, before conditional battery replacement | {money(16500+a+c,16500+b+d)} | R + I + L2 + L3 + D2 + D3 |
| All six populated, including battery replacement allowance | {money(16500+a+c+BATT[0],16500+b+d+BATT[1])} | R + I + L2 + L3 + D2 + D3 |

**Known six-panel checkout alternative:** if all six panels are bought in the single checkout already shown, panel cost is {money(3595)} delivered, including its ฿439 shipping. Buy five early and store them during proof; do not buy them again in stage 3. Using that checkout, full-window + all-six equipment + conditional battery replacement becomes **{money(16500+a+c+BATT[0]+439,16500+b+d+BATT[1]+439)} + R + I + L2 + L3 + other equipment delivery/tax**. Do not add PV delivery again. Split-order delivery may differ. These are incomplete planning allowances, not a ready-to-order verified kit; complete protection/BOM pricing remains open.

'''
def comparison_markdown():
 s=(P.parent/'2026-11-09-condo-639-balcony-screen-frame.md').read_text()
 return s.split('## Solar layout comparison',1)[1].split('## Updated generation, value and payback',1)[0]
def pricing():
 import markdown
 s=budget_markdown()
 first,rest=s.split('### Stage 3',1)
 comparison=comparison_markdown()
 render=lambda t:markdown.markdown(t,extensions=['tables'])
 return '<section class="current-page"><h1>8 · Current six-carrier budget</h1><p>Planning rate ฿35/$1. R = revised window quote less ฿15,000; I = installation if extra; L/D = labour/unpriced delivery and tax.</p>'+render(first)+'</section><section class="current-page"><h1>8b · Expansion and totals</h1>'+render('### Stage 3'+rest)+'</section><section class="current-page comparison"><h1>9 · Solar alternatives · comparison only</h1>'+render(comparison)+'</section>'
if __name__=='__main__':print(budget_markdown())
