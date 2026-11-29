"""Single budget calculation for the current six-carrier design and shared plan/PDF."""
from pathlib import Path
RATE=35
P=Path(__file__).resolve().parent
def money(a,b=None):
 b=a if b is None else b
 ba=f'฿{a:,}' if a==b else f'฿{a:,}–{b:,}'
 us=f'≈${round(a/RATE):,}' if a==b else f'≈${round(a/RATE):,}–{round(b/RATE):,}'
 return f'{ba} <small>{us}</small>'
def budget_markdown():
 return """**Alternative electronics:** portable-station/UPS prices and 2S3P wiring are compared near the front of the specification. Station and separate-MPPT/battery totals replace one another; do not add both.

### Stage 1 · Base window and rain inserts; common solar-ready interface

| Installer item | Reference / quote status |
|---|---|
| Six independent screens, 100 mm total perimeter and common inner insert seats | Earlier window quote ฿15,000 <small>≈$429</small>; revised scope and price R required |
| Existing awning removal | ฿1,500 <small>≈$43</small> |
| New-window installation | Included or extra I: confirm |
| Rain sheets | HomePro two-sheet benchmark ฿1,718 <small>≈$49</small>; Lazada earlier example ฿900 <small>≈$26</small>, exact checkout pending |

Known window/removal baseline **฿16,500 <small>≈$471</small> + R + I**. Common insert shoes/catches, seals and drainage belong in the revised base quote. Later filled solar cassettes are a separate quote; do not assume the original price includes them.

### Stage 2 · One Invictus 60 W cassette and complete minimum DC proof

Let **p** be the delivered price of one exact Invictus SRF-ME-60 and **P** the delivered six-panel quote. Greek retail is €69.60 per panel, approximately ฿2,588 <small>≈$74</small>, before Thailand freight/import costs; do not substitute the old 50 W checkout.

| Additional equipment | Allowance / source basis |
|---|---|
| Shared 40 A MPPT | ฿1,500–2,500 <small>≈$43–71</small>; generic allowance, compare Max's quote |
| Small AGM proof battery, only with safe charge limit | ฿725–1,100 <small>≈$21–31</small>; verify exact unit |
| Regulated 12 V buck–boost | ฿250–500 <small>≈$7–14</small> |
| Regulated 24 V boost | ฿300–650 <small>≈$9–19</small> |
| Starter wiring/protection | ฿300–600 <small>≈$9–17</small>; complete BOM still unpriced |

Proof hardware allowance **฿3,075–5,350 <small>≈$88–153</small> + p**, plus one finished cassette, installation and other delivery/tax. Existing 24 V LED strips are reused with no new-light purchase. Solar-powered strings remain voltage/control-TBD. A loaded 12 V demonstration needs a compatible existing load. Proof includes charging, storage, isolation and battery-fed operation after dark, not just panel output.

### Stage 3 · Five more Invictus cassettes and conditional storage change

Five further exact modules and five filled cassettes: **quote required**. Extra wiring/protection allowance **฿700–1,200 <small>≈$20–34</small>**. Conditional AGM replacement by one 12.8 V 50 Ah LiFePO4/BMS pack **฿4,250–5,000 <small>≈$121–143</small>**, bought through the Thailand market. Do not parallel unlike chemistries. More panels alone do not determine storage capacity; use actual loads and charging limits.

### Cumulative planning totals · selected 360 W system

| Scope | Equipment allowance, before solar-cassette fabrication/labour and other delivery/tax |
|---|---|
| Staged AGM proof then LiFePO4 replacement | **P + ฿8,025–11,550** |
| Direct to one LiFePO4 pack; avoid temporary AGM purchase | **P + ฿7,300–10,450** |
| Window/removal plus direct-to-LiFePO4 equipment | **P + ฿23,800–26,950 + R + I**, plus filled-cassette quote and other labour/delivery |

P remains a delivered quote, not zero. At the Greek VAT-inclusive six-panel shelf reference of approximately ฿15,525 <small>≈$444</small>, direct solar/DC equipment illustrates **฿22,825–25,975 <small>≈$652–742</small>**, before Thailand freight/import and the other unknowns. The earlier 50 W kit totals are not the selected system's cost. Shared revised-window items are charged once, not repeated as a guessed mounting fee. Electronics remain allowances until the complete BOM is verified.

"""
def comparison_markdown():
 s=(P.parent/'2026-11-09-condo-639-balcony-screen-frame.md').read_text()
 return s.split('## Solar layout comparison',1)[1].split('## Updated generation, value and payback',1)[0]
def pricing():
 import markdown
 s=budget_markdown()
 first,rest=s.split('### Stage 3',1)
 comparison, validated=comparison_markdown().split("### Validated panel-size comparison",1)
 render=lambda t:markdown.markdown(t,extensions=['tables'])
 return '<section class="current-page"><h1>8 · Selected Invictus 60 W: base and proof</h1><p>Selected 60 W modules; delivered prices and cassette fabrication remain quotation items. Compare rain-only and avoided costs near the front. Planning rate ฿35/$1. R = revised window quote less ฿15,000; I = installation if extra; L/D = labour/unpriced delivery and tax.</p>'+render(first)+'</section><section class="current-page"><h1>8b · Selected 360 W expansion and totals</h1>'+render('### Stage 3'+rest)+'</section><section class="current-page comparison"><h1>9 · Solar alternatives · comparison only</h1>'+render(comparison)+'</section><section class="current-page comparison"><h1>9a · Documented fitting-panel comparison</h1>'+render(validated)+'</section>'
if __name__=='__main__':print(budget_markdown())
