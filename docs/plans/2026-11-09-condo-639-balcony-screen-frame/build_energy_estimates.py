"""Recalculate current generation and payback scenarios from saved PVGIS output."""
from pathlib import Path
import json
P=Path(__file__).resolve().parent
D=json.loads((P/'pvgis-300w-west-vertical.json').read_text())
Y=D['outputs']['totals']['fixed']['E_y']
RATE_LOW=(3+.1623)*1.07
RATE_HIGH=(4.3583+.1623)*1.07
PANEL_COST=3595
KIT_LOW,KIT_HIGH=11620,15145
# Nominal electricity escalation and module degradation are sensitivity inputs, not forecasts.
def first_payback(cost,tariff,growth,battery_cost,usable=.75,years=25):
 balance=-cost
 for year in range(1,years+1):
  if year>1 and (year-1)%10==0:balance-=battery_cost
  balance+=Y*usable*.995**(year-1)*tariff*(1+growth)**(year-1)
  if balance>=0:return str(year)
 return '>25'
def markdown():
 layouts=[('One-panel proof',50),('Six narrow modules · current base',300),('Six main + six upper 5 W modules · optional',330),('Four extra carriers / eight modules · comparison',400)]
 rows='\n'.join(f'| {name} | {w} W | {Y*w/300:.0f} kWh | {Y*w/300/365:.2f} kWh |' for name,w in layouts)
 scenarios=[]
 for f in [1,.75,.5,.25]:
  lo,hi=Y*f*RATE_LOW,Y*f*RATE_HIGH
  scenarios.append(f'| {f:.0%} | {Y*f:.0f} kWh | ฿{lo:,.0f}–{hi:,.0f} | {PANEL_COST/hi:.1f}–{PANEL_COST/lo:.1f} years | {KIT_LOW/hi:.1f}–{KIT_HIGH/lo:.1f} years |')
 sens='\n'.join(f'| {g:.0%}/year | {first_payback(PANEL_COST,RATE_HIGH,g,0)}–{first_payback(PANEL_COST,RATE_LOW,g,0)} | {first_payback(KIT_LOW,RATE_HIGH,g,4250)} to {first_payback(KIT_HIGH,RATE_LOW,g,5000)} |' for g in [0,.02,.04])
 return f'''## Updated generation, value and payback

A fresh [PVGIS 5.3 API calculation](https://re.jrc.ec.europa.eu/api/v5_3/PVcalc?lat=13.70&lon=100.55&peakpower=0.3&loss=14&angle=90&aspect=90&pvtechchoice=crystSi&mountingplace=free&raddatabase=PVGIS-ERA5&outputformat=json) gives **{Y:.2f} kWh/year for 300 W**, approximately **{Y/365:.2f} kWh/day averaged over a year**, before additional off-grid storage/conversion losses or unused generation. This replaces the old 400 W / 268 kWh-year statement as the current design estimate. Saved [API response](2026-11-09-condo-639-balcony-screen-frame/pvgis-300w-west-vertical.json) and [calculation script](2026-11-09-condo-639-balcony-screen-frame/build_energy_estimates.py) make the assumptions reproducible.

Inputs: 13.70° N, 100.55° E; vertical (90° tilt), due west (PVGIS aspect +90°); crystalline silicon, ERA5 radiation database, free-standing thermal model and 14% system-loss input. See [PVGIS API definitions](https://joint-research-centre.ec.europa.eu/photovoltaic-geographical-information-system-pvgis/using-pvgis-5/api-non-interactive-service_en). This is a model, not measured flexible-panel performance or a daily guarantee. Actual setback/soffit shade, neighbouring obstructions, hotter backing-plate mounting, advertised wattage accuracy and electrical mismatch may lower output. No clear polycarbonate layer is assumed in front of the cells.

| Layout | Advertised nameplate | Model potential / year | Average potential / day |
|---|---|---|---|
{rows}

For savings, use the **marginal electricity displaced**, not the whole bill's average or a solar export rate. Government [September 2026 residential structure](https://www.thaigov.go.th/th/news/168276) gives ฿3.00/kWh for the first 200 units and ฿4.3583 above 400; [published September–December Ft](https://www.pea.co.th/our-services/tariff/ft) is ฿0.1623/kWh. With 7% VAT, the scenarios use **฿{RATE_LOW:.2f}–{RATE_HIGH:.2f}/kWh**. An intermediate consumption band lies between these cases; recheck Will's actual marginal bill tariff and future Ft before treating this as savings. Fixed service charges are not avoided. A new DC application that would otherwise stay off creates useful service, not a bill saving.

The net-use fraction below combines time fitted/enabled, curtailment when the battery is full, extra battery/DC conversion losses and the portion actually consumed instead of grid energy. Do not apply a second arbitrary loss to the same factor. Example: enabled for half the year with 80% additional efficiency/use gives a 40% net-use fraction. Seasonal timing may differ from this simple scaling.

| Net-use fraction of model potential | Grid energy displaced / year | Annual bill saving | Simple payback: panels only | Simple payback: staged solar/DC hardware |
|---|---|---|---|---|
{chr(10).join(scenarios)}

Panel-only cost is **฿3,595 <small>≈$103</small> delivered**. Staged solar/DC hardware is **฿11,620–15,145 <small>≈$332–433</small>**, using the six-module single checkout, shared MPPT, both regulated outputs, proof AGM and later LiFePO4-replacement allowance, plus the current wiring allowances; existing lights are reused without a new-light purchase allowance. This excludes extra solar-specific mechanical cost in the revised window quote, labour and other equipment delivery/tax. The base window and awning removal are common non-solar work, so are excluded from solar-only payback; do not assume the solar-specific portion of the revised quote is zero. The complete BOM is not yet price-verified. Avoided separate-sheet cost is not additionally credited because the replacement support/barrier quote is unknown.

Simple payback holds output and tariff flat and excludes replacement/maintenance. For an explicit longer-term sensitivity, the next table uses **75% net use**, 0.5%/year module degradation, annual electricity-price growth of 0/2/4%, battery replacement at the start of years 11 and 21 (฿4,250–5,000 each), and no discounting or maintenance. It reports the first year of cumulative cost recovery within a 25-year calculation; >25 means no crossing in that horizon. These assumptions are scenarios, not a warranty, lifetime claim or prediction. Later replacement can reduce the balance again.

| Electricity-price scenario | Panels-only recovery year, high-to-low tariff | Solar/DC hardware recovery year, favourable to conservative |
|---|---|---|
{sens}

At 75% net use the system supplies about **{Y*.75:.0f} kWh/year** to existing loads. Independence and useful DC service may justify the system even when bill savings alone give a long recovery time; the figures above leave that choice visible rather than claiming a fast return.

'''
if __name__=='__main__':print(markdown())
