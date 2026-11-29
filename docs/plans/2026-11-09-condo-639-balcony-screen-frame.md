# Condo 639 balcony: six removable mesh carriers with solar/rain assemblies

**Current design proposal:** a black aluminium perimeter frame, 45 mm deep, with no permanent mullions, and six identical inward-removable carriers using the installer's existing plastic pet mesh. Each carrier can accept a supported narrow solar module and a complete rain barrier while leaving the mesh fitted. Separate polycarbonate weather sheets and four additional solar carriers are excluded from the current purchase scope. Mounting and rain sealing are proposals requiring installer confirmation, not proven fabrication details.

Review the [current specification PDF](../rfq/2026-11-29-639-balcony-screen-frame-spec-v5.pdf) ([HTML](../rfq/2026-11-29-639-balcony-screen-frame-spec-v5.html)). It contains the frame requirements, all mounting/electrical diagrams and current budget in one document. [Earlier solar research](2026-11-11-condo-639-balcony-solar-research.md) is historical evidence, not current instructions. The [closeout checklist](2026-11-29-condo-639-balcony-design-closure.md) tracks outstanding proof.

## Goals and measured opening

Use mesh or an open view when wanted. Use all six completed solar/rain assemblies to exclude rain while away; solar may also be used while Will is present. The grass-covered balcony needs at least 99% rain exclusion; mesh alone does not meet that goal. Solar generation can be disabled electrically without reversing or removing panels. The separate balcony side window provides ventilation; do not introduce an unnecessary vent slot into the rain barrier.

| Item | Basis |
|---|---|
| Opening | Will measured 2680 mm wide × 1110 mm high, pony-wall cap to ledge soffit |
| Location/exposure | West-facing opening, sixth floor, approximately 16 m above ground; afternoon sun, rain and wind |
| Pony-wall cap | 100 mm deep; proposed frame depth 45 mm |
| Head ledge | 350 mm inward projection, outer edge flush with outside wall; shading depends on actual module setback |
| Carriers | Six equal interchangeable positions; no permanent vertical bars remain when all carriers are out |
| Mesh | Plastic/nonmetallic pet mesh already provided by installer; no new mesh selection |
| Confirmed earlier price | Six-frame/window quote ฿15,000 <small>≈$429</small>; revised price required for final specification |
| Removal / installation | Awning removal ฿1,500 <small>≈$43</small>; whether new-window installation is included remains open |

## Mechanical interface and attachment

One revised window quote must cover the eventual carrier, support plate, retaining strips, seals, latches, rail/jamb joints and drainage specification. No separate assumed mounting surcharge or new carrier purchase is included. The four-extra-carrier design is retained only in the cost comparison.

| Requirement | Installer to demonstrate |
|---|---|
| Fixed perimeter | Black powder-coated aluminium, proposed 45 mm depth; suitable anchorage for the 2680 mm span and site wind loads; corrosion-resistant compatible fixings |
| Six carriers | Actual seated widths/heights including rebates, overlaps, gasket compression and clearances; interchangeable left/right joint profiles or clearly identified jamb adapters |
| Removal | Release, lift and tilt inward with full hardware, support plate, PV junction box and cable sweep; a middle carrier removable with neighbours fitted; last-in/first-out order where joints require it |
| Retention | Each carrier latches independently to continuous head/sill channels; anti-lift and positive outward retention; no reliance on an adjacent carrier |
| Mesh protection | Secure mesh attachment and no insect/pigeon paths at joints/perimeter; preserve the existing 1 mm maximum-gap requirement. Pet mesh does not establish fall protection |
| Rain barrier | Complete solar/backing/filler assembly seals all remaining gaps, carrier joints, jambs and perimeter; compatible gaskets and drained sill; head drip, sealed corners and exterior discharge; brush seals alone are insufficient |
| Proposed solar attachment | Flexible panel → rigid support plate → fixed stops and screw-on retaining strips → aluminium carrier. Mesh has its own groove and carries no solar load |
| Module to plate | Only manufacturer-approved adhesive/bonding or existing mounting holes. Do not drill the solar laminate. Actual attachment, plate material/stiffness and thermal/UV suitability remain open |
| Plate to carrier | Retaining-strip screws engage aluminium; capture the plate margins without crushing the PV. Shop specifies screw engagement, spacing, corrosion compatibility and wind/handling suitability |
| Weather proof | All six finished assemblies fitted; spray every joint, edge and corner and record whether the balcony side stays dry. No claim of rain-tightness before this test |

The older 25 mm head lift, 18 mm sill dam, 25 mm outer stop and specific latch/joint sketches are unverified examples, not cutting dimensions. The shop must prove seated/lifted sections, inward removal and drainage. A 45 mm frame depth alone does not prove hardware fit.

For proportions only, 25 mm perimeter faces and 20 mm carrier edges produce approximately 438 × 1060 mm carrier envelopes and 398 × 1020 mm visible internal faces. These are not verified plate rebate sizes. A 330 × 810 mm panel fits the drawn face with space around it, but support, retainers, seals and connectors still need a dimensioned section.

![Six carriers with the proposed narrow panels](2026-11-09-condo-639-balcony-screen-frame/six-solar-layout.svg)

![Proposed plate, screws and retaining strips](2026-11-09-condo-639-balcony-screen-frame/six-solar-mounting-detail.svg)

To remove the supported solar assembly: open SW-PV, unplug the isolated branch, bring the whole carrier indoors, remove retaining strips from its outdoor face and lift out the supported plate/module assembly. Mesh stays fitted. Installer must demonstrate a workable sequence. Support plate and fillers may provide the rain barrier if properly selected, sealed and drained; this replaces the separate weather-sheet purchase, not the need for a physical rain barrier.

### Smaller module above the main panel · option, not selected

Moving the main panel down could make room for a smaller upper module. The illustrative 1020 mm internal height minus 810 mm leaves 210 mm total for the upper module, supports, separation and all clearances. [NS THAI](https://www.nsthai.com/solar-panel) lists a 5 W module, 325 × 155 × 15 mm, at ฿210 each <small>≈$6</small>. A 50 W + 5 W stack is 965 mm high, leaving 55 mm for all remaining details, and would advertise 330 W over six carriers. Six upper modules add ฿1,260 <small>≈$36</small> before delivery. Its 350 × 235 mm 10 W module would make a 1045 mm stack and does not fit the example. These are fit leads, not a selected upgrade; actual electrical matching and extra mounting remain open.

## Solar and electrical design

Current module candidate: [AI24Shop exact panel-only variant, 810*330 50w 18v rear usb+dc interface](https://ai24shop.com/product/38314). Six units advertise 300 W. Will's checkout shows ฿3,156 for modules plus ฿439 shipping, **฿3,595 delivered <small>≈$103</small>**, with quoted delivery 5–10 days. This is checkout evidence, not an order confirmation. The controller-bundled variant is unnecessary for the shared-controller concept.

**Unresolved panel data:** the listing's operating/open-circuit voltage and generic short-circuit-current figures are inconsistent. Obtain the exact variant's raw DC output circuit, Vmp, Voc, Isc, polarity, connector, reverse-current/fuse limits, outdoor rating and mounting instructions. Do not substitute the NS THAI panel's electrical data. Six-parallel wiring remains conditional on that evidence; do not combine USB outputs or per-panel charge-controller outputs.

Use a standalone 12.8 V battery bank with BMS for LiFePO4, one shared MPPT, protected positive/negative buses, external load cutoff and independent regulated 12 V and 24 V converters. No inverter or connection supplying household mains/grid wiring. Battery is purchased through the Thailand market, not brought by Max. Capacity follows load watts, hours, reserve and allowed charging current; six PV modules do not automatically require more batteries.

### MPPT controller verified reference

Reference **EPEVER XTRA4210N G3 BLE**, not yet ordered or price-verified. [Manufacturer manual v1.8](https://www.epever.com/wp-content/uploads/2024/01/XTRA-N-G3-BLE-Manual-EN-V1.8.pdf), §§2.3 and 6:

| Parameter | Verified reference |
|---|---|
| Battery charge rating | 40 A maximum; this is not the automatic setting to use for a small battery |
| Maximum PV input current | 40 A; aggregate array Isc must not exceed it |
| PV charging power | 520 W with 12 V battery; 1040 W with 24 V battery |
| Maximum PV open-circuit voltage | 92 V at 25°C; 100 V at minimum operating temperature |
| MPPT operating range | Battery voltage + 2 V to 72 V; check hot-panel Vmp and startup against actual panel |
| Battery types | 4S/8S LiFePO4 and supported lead-acid profiles; explicitly configure lithium voltage/profile |
| Adjustable charge current | Confirmed in the manufacturer's [G3 brochure](https://device.report/m/110fc4019b8cd65709a6ddfc16ad870f82e34c9989fe6204bd343479a8f8461a); exact minimum/range not established from primary documents |
| Connectivity | BLE model provides app access without separate Bluetooth accessory; ask seller for the current-limit setting/range screenshot |

Request a same-model China price for Max's possible 25 December 2026 arrival. No drastic saving has been verified. Taobao search: EPEVER XTRA4210N G3 BLE 40A MPPT 太阳能充电控制器. Generic search: 真MPPT 40A 12V 24V 太阳能充电控制器 磷酸铁锂 充电电流可调.

### Operating modes

| Mode | SW-PV | Load switches | Result |
|---|---|---|---|
| Harvest / charge | Closed, with battery connected and controller configured | As wanted | Solar can charge battery and support DC loads |
| No solar charging or delivered power | Open | As wanted | Panels stay facing outward; battery can still supply DC loads |
| Solar off and application loads off | Open | Off | No solar delivery; controller/converter standby draw may remain |

Illuminated panel wiring upstream of SW-PV still carries open-circuit voltage. Reversing or covering panels is unnecessary for Will's confirmed no-charging/no-solar-delivery goal. Follow the selected controller's battery → load → PV connection sequence, disconnect in reverse, and keep protective fusing close to the battery. Site protective earthing and surge protection follow equipment instructions; PE is not a mains power feed.

![PV branches, isolation and shared MPPT](2026-11-09-condo-639-balcony-screen-frame/six-solar-array-wiring.svg)

![Battery, fuses, cutoff and both DC converters](2026-11-09-condo-639-balcony-screen-frame/six-solar-battery-dc-wiring.svg)

![Fused, switched DC loads and return paths](2026-11-09-condo-639-balcony-screen-frame/six-solar-load-connections.svg)

## Installer confirmation and three-stage pricing

Planning exchange rate: ฿35 per US$1. Public prices/allowances are not Will's discounted checkout prices. Unknown quotes are not zero. R is the change from the earlier ฿15,000 six-frame quote; I is installation if extra; L and D are labour and unpriced delivery/tax. Backing, fillers, rain seals and final mechanical support belong in the revised window quote R. Separate polycarbonate purchases and an automatic ฿6,000 extra-carrier purchase are removed.

### Stage 1 · Revised base window, mesh and rain-barrier provision

| Installer item | Known earlier amount / quote status |
|---|---|
| Main window and six plastic-pet-mesh carriers | ฿15,000 <small>≈$429</small>; final specification repriced as R |
| Existing awning removal | ฿1,500 <small>≈$43</small> |
| Backing/support plates, fillers, retaining strips, carrier seals and drainage | Include final agreed scope in revised window quote R; not assumed free |
| New-window installation | Included or extra I: installer to confirm |

**Known stage 1 baseline: ฿16,500 <small>≈$471</small> + R + I.** No separate polycarbonate-sheet allowance. Stage 1 alone is not a claim that the unfinished solar/rain assembly already excludes rain. A mesh-only opening remains unsuitable for away-use rain protection until all required barriers are installed and tested.

### Stage 2 · One populated carrier and complete minimum DC proof

| Purchase | Allowance | Source / basis |
|---|---|---|
| One narrow 50 W panel | ฿526 <small>≈$15</small> | [Panel-only variant; proof-order delivery unknown](https://ai24shop.com/product/38314) |
| Shared 40 A-class MPPT | ฿1,500–2,500 <small>≈$43–71</small> | [Generic allowance, not a verified EPEVER price; compare China quote](https://www.epever.com/wp-content/uploads/2024/01/XTRA-N-G3-BLE-Manual-EN-V1.8.pdf) |
| Small 12 V 20 Ah AGM proof battery | ฿725–1,100 <small>≈$21–31</small> | [Verify actual AGM SKU, charge profile/current and controller limit; not a lithium selection](https://www.lazada.co.th/tag/lithium-battery-12v-20ah/) |
| Regulated 12 V buck–boost | ฿250–500 <small>≈$7–14</small> | [Size input range, continuous watts and cooling to loads](https://www.lazada.co.th/tag/automatic-buck-boost-converter-module/) |
| Regulated 24 V boost | ฿300–650 <small>≈$9–19</small> | [Shared 12.8 V battery input; verify supported loads](https://www.lazada.co.th/tag/dc-to-dc-12/) |
| Starter wiring/protection allowance | ฿300–600 <small>≈$9–17</small> | [Only an allowance: price the complete fuses, isolators, buses, LVD, SPD, enclosure and connectors before ordering](https://www.lazada.co.th/tag/house-fuse-box/) |
| Small DC proof lights/test loads | ฿100–250 <small>≈$3–7</small> | [Both outputs tested after dark; room-lighting quantity not specified](https://www.homepro.co.th/m/search?q=led+light+strip) |

**Stage 2 equipment allowance: ฿3,701–6,126 <small>≈$106–175</small> + L2 + D2.** D2 includes unpriced proof-order delivery/tax. Uses one shared MPPT from the outset; do not add a temporary PWM controller or charge for a second controller later. Mechanical support is in the revised window quote. A complete proof includes fitting/removal, charging, battery storage, regulated 12 V and 24 V, protected circuits and small-light operation after dark. Unpopulated positions remain mesh-only, so this proof does not establish full-opening rain exclusion. A very small battery is usable only if its charge-current limit and test loads are verified.

### Stage 3 · Populate the other five carriers; upgrade only what is needed

| Purchase | Allowance | Source / basis |
|---|---|---|
| Five further narrow 50 W modules | ฿2,630 <small>≈$75</small> | [Reuse carriers and MPPT; split-order delivery unknown](https://ai24shop.com/product/38314) |
| Extra wiring/protection allowance | ฿700–1,200 <small>≈$20–34</small> | [Increment beyond proof, including added protected PV branches; complete BOM price still open](https://www.lazada.co.th/tag/house-fuse-box/) |

**Stage 3 before storage change: ฿3,330–3,830 <small>≈$95–109</small> + L3 + D3.** Reuse all six base carriers, shared MPPT and existing DC converters. No new solar-carrier set is purchased.

[Conditional battery replacement](https://www.lazada.co.th/products/pdp-i5706343045.html): **฿4,250–5,000 <small>≈$121–143</small>**, example one 12.8 V 50 Ah LiFePO4 pack with BMS, bought through the Thailand market. Replace the AGM; do not parallel the chemistries. More PV alone does not dictate more storage. Keep the AGM only with suitable charging limits and sufficient capacity. Verify the replacement battery's permitted charging current. **Stage 3 with this replacement allowance: ฿7,580–8,830 <small>≈$217–252</small> + L3 + D3.**

### Cumulative planning totals

| Scope | Known/allowance total | Additional unknowns |
|---|---|---|
| Stage 1 + one-panel complete proof | ฿20,201–22,626 <small>≈$577–646</small> | R + I + L2 + D2 |
| All six populated, before conditional battery replacement | ฿23,531–26,456 <small>≈$672–756</small> | R + I + L2 + L3 + D2 + D3 |
| All six populated, including battery replacement allowance | ฿27,781–31,456 <small>≈$794–899</small> | R + I + L2 + L3 + D2 + D3 |

**Known six-panel checkout alternative:** if all six panels are bought in the single checkout already shown, panel cost is ฿3,595 <small>≈$103</small> delivered, including its ฿439 shipping. Buy five early and store them during proof; do not buy them again in stage 3. Using that checkout, full-window + all-six equipment + conditional battery replacement becomes **฿28,220–31,895 <small>≈$806–911</small> + R + I + L2 + L3 + other equipment delivery/tax**. Do not add PV delivery again. Split-order delivery may differ. These are incomplete planning allowances, not a ready-to-order verified kit; complete protection/BOM pricing remains open.

## Solar layout comparison

Compare these alternatives before settling the specifications. The six-across alternatives reuse the existing mesh carriers, subject to the installer confirming a workable removable solar-panel interface with mesh retained. Include that interface in the eventual revised window specification and request **one revised window quote**; do not add a separate assumed mounting charge. The four wider carriers are an alternative, not a committed purchase.

| Solar layout | PV modules | Rated output | Panel purchase cost | Additional solar-carrier cost | Panels + additional carriers, excluding revised base window and DC equipment |
|---|---|---|---|---|---|
| Six existing carriers, Lumira | 6 × 30 W, one per carrier; 350 × 530 mm each | 180 W (45% of four-carrier output) | ฿1,740 <small>≈$50</small> at listed ฿290 each <small>≈$8</small> | No separate carrier purchase; include reuse requirements in revised window quote | **฿1,740 <small>≈$50</small>** |
| Six existing carriers, NS THAI / SUNKET SKT 50M10 | 6 × 50 W, one per carrier; 395 × 630 × 25 mm, 2.7 kg each | 300 W (75%) | Supplier price required | No separate carrier purchase; include reuse requirements in revised window quote | **6 × confirmed module price** |
| Six existing carriers, flexible retail lead (not NS THAI) | 6 × advertised 50 W; 330 × 810 mm each; [AI24Shop exact 50 W variant](https://ai24shop.com/product/38314) | Advertised 300 W (75%); output unverified | ฿526 each <small>≈$15</small>; six ฿3,156 + shipping ฿439 | No separate carrier purchase; include required backing and retention in revised window specification and quote | **Checkout ฿3,595 delivered <small>≈$103</small>; output unverified** |
| Four new wider carriers, earlier design | 8 × 50 W, two per carrier | 400 W (100%) | ฿4,000–6,800 <small>≈$114–194</small>, planning allowance | Approximately ฿6,000 <small>≈$171</small> for all four, as recalled by Will | **฿10,000–12,800 <small>≈$286–366</small>** |

Sources: [Lumira 30 W listed price and dimensions](https://www.thaisolarsystem.com/product/766/แผงโซล่าเซลล์-30w-mono-lumira); [NS THAI 50 W dimensions, price on enquiry](https://www.nsthai.com/solar-panel-50w); [earlier four-carrier panel listing](https://www.lazada.co.th/products/pdp-i5139655802.html). Public prices are references; Will will compare actual discounts. Delivery and any unconfirmed tax are additional. Planning conversion: ฿35/$1.

**NS THAI datasheet checked:** [SUNKET SKT 50M10, 30-cell version](https://www.nsthai.com/download_files/Solar/NS50W.pdf): 50 W, 395 × 630 × 25 mm, 2.7 kg per module (six: 16.2 kg, excluding carriers); Vmp 18.48 V, Imp 2.71 A, Voc 21.24 V, Isc 2.85 A; IP67 junction box, 50 cm MC4-compatible leads. No price or warranty term is given. The [manufacturer also publishes a 32-cell version under the same model name](https://sunket.com/wp-content/uploads/2025/03/SKT50M10-1.pdf), 665 mm tall and 3.2 kg; match the supplied variant to its actual datasheet before fabrication.

**AI24Shop checkout evidence supplied by Will:** six panel-only units total ฿3,156, plus ฿439 shipping, giving **฿3,595 delivered <small>≈$103</small>**; quoted delivery 5–10 days. This is a checkout estimate, not an order confirmation. Delivered average is approximately ฿599 per panel <small>≈$17</small>. Against the four-carrier budget of ฿10,000–12,800, this is **฿6,405–9,205 less <small>≈$183–263</small>**, before differences in revised window quotes, electrical equipment and any delivery still excluded from the four-carrier estimate. The advertised 300 W remains 75% of the four-carrier design's 400 W; the screenshot confirms price, not panel performance. No separate bundled controller is included or needed per panel in the shared-controller concept.

**Retail search for the six-across 50 W option.** The exact NS THAI 630 × 395 × 25 mm rigid model still has no published retail price: its [price table](https://www.nsthai.com/solar-panel) explicitly says enquire. No matching HomePro or Lazada offer with both confirmed narrow dimensions and a variant-specific price was found. The [AI24Shop flexible alternative](https://ai24shop.com/product/38314) lists the exact “810*330 50w 18v rear usb+dc interface” variant at ฿526 <small>≈$15</small>; the headline price is for another size. This is a supplier-advertised lead, not a verified 50 W equivalent: the page gives identical operating and open-circuit voltages plus a generic 10 A short-circuit current, so obtain a variant-specific datasheet, outdoor rating, warranty and actual output evidence before selecting it. Its listed dimensions fit within the provisional opening, but backing, mesh clearance, connections and retention still need a workable specification. Do not replace the NS THAI price-pending entry with this different product's price. A [Lumira 50 W listing](https://www.pbasupply.net/home/product2/?id=3944) advertises ฿365 <small>≈$10</small>, but [another retailer's dimensions for that model](https://www.thaiwatersystem.com/product/254/lumira-solar-panel-50w-18v-mono) are 450 × 670 mm: too wide for the current six-across example. It is not a narrow-panel price match.

The previously recorded eight-module discounted checkout would make the four-carrier alternative **฿8,740 <small>≈$250</small>** including its approximate carrier cost; that historical checkout is not a current offer. The six-carrier Lumira panel cost is **฿8,260–11,060 <small>≈$236–316</small>** below the four-carrier budget comparison, before differences in the revised window quotes. All options still need battery-backed regulated 12 V / 24 V electronics and wiring; these are excluded from this table. Rated-output percentages assume comparable exposure and do not establish delivered daily energy.

## Updated generation, value and payback

A fresh [PVGIS 5.3 API calculation](https://re.jrc.ec.europa.eu/api/v5_3/PVcalc?lat=13.70&lon=100.55&peakpower=0.3&loss=14&angle=90&aspect=90&pvtechchoice=crystSi&mountingplace=free&raddatabase=PVGIS-ERA5&outputformat=json) gives **195.94 kWh/year for 300 W**, approximately **0.54 kWh/day averaged over a year**, before additional off-grid storage/conversion losses or unused generation. This replaces the old 400 W / 268 kWh-year statement as the current design estimate. Saved [API response](2026-11-09-condo-639-balcony-screen-frame/pvgis-300w-west-vertical.json) and [calculation script](2026-11-09-condo-639-balcony-screen-frame/build_energy_estimates.py) make the assumptions reproducible.

Inputs: 13.70° N, 100.55° E; vertical (90° tilt), due west (PVGIS aspect +90°); crystalline silicon, ERA5 radiation database, free-standing thermal model and 14% system-loss input. See [PVGIS API definitions](https://joint-research-centre.ec.europa.eu/photovoltaic-geographical-information-system-pvgis/using-pvgis-5/api-non-interactive-service_en). This is a model, not measured flexible-panel performance or a daily guarantee. Actual setback/soffit shade, neighbouring obstructions, hotter backing-plate mounting, advertised wattage accuracy and electrical mismatch may lower output. No clear polycarbonate layer is assumed in front of the cells.

| Layout | Advertised nameplate | Model potential / year | Average potential / day |
|---|---|---|---|
| One-panel proof | 50 W | 33 kWh | 0.09 kWh |
| Six narrow modules · current base | 300 W | 196 kWh | 0.54 kWh |
| Six main + six upper 5 W modules · optional | 330 W | 216 kWh | 0.59 kWh |
| Four extra carriers / eight modules · comparison | 400 W | 261 kWh | 0.72 kWh |

For savings, use the **marginal electricity displaced**, not the whole bill's average or a solar export rate. Government [September 2026 residential structure](https://www.thaigov.go.th/th/news/168276) gives ฿3.00/kWh for the first 200 units and ฿4.3583 above 400; [published September–December Ft](https://www.pea.co.th/our-services/tariff/ft) is ฿0.1623/kWh. With 7% VAT, the scenarios use **฿3.38–4.84/kWh**. An intermediate consumption band lies between these cases; recheck Will's actual marginal bill tariff and future Ft before treating this as savings. Fixed service charges are not avoided. A new DC application that would otherwise stay off creates useful service, not a bill saving.

The net-use fraction below combines time fitted/enabled, curtailment when the battery is full, extra battery/DC conversion losses and the portion actually consumed instead of grid energy. Do not apply a second arbitrary loss to the same factor. Example: enabled for half the year with 80% additional efficiency/use gives a 40% net-use fraction. Seasonal timing may differ from this simple scaling.

| Net-use fraction of model potential | Grid energy displaced / year | Annual bill saving | Simple payback: panels only | Simple payback: staged solar/DC hardware |
|---|---|---|---|---|
| 100% | 196 kWh | ฿663–948 | 3.8–5.4 years | 12.4–23.2 years |
| 75% | 147 kWh | ฿497–711 | 5.1–7.2 years | 16.5–31.0 years |
| 50% | 98 kWh | ฿331–474 | 7.6–10.8 years | 24.7–46.4 years |
| 25% | 49 kWh | ฿166–237 | 15.2–21.7 years | 49.5–92.9 years |

Panel-only cost is **฿3,595 <small>≈$103</small> delivered**. Staged solar/DC hardware is **฿11,720–15,395 <small>≈$335–440</small>**, using the six-module single checkout, shared MPPT, both regulated outputs, proof AGM and later LiFePO4-replacement allowance, plus the current wiring/test-load allowances. This excludes extra solar-specific mechanical cost in the revised window quote, labour and other equipment delivery/tax. The base window and awning removal are common non-solar work, so are excluded from solar-only payback; do not assume the solar-specific portion of the revised quote is zero. The complete BOM is not yet price-verified. Avoided separate-sheet cost is not additionally credited because the replacement support/barrier quote is unknown.

Simple payback holds output and tariff flat and excludes replacement/maintenance. For an explicit longer-term sensitivity, the next table uses **75% net use**, 0.5%/year module degradation, annual electricity-price growth of 0/2/4%, battery replacement at the start of years 11 and 21 (฿4,250–5,000 each), and no discounting or maintenance. It reports the first year of cumulative cost recovery within a 25-year calculation; >25 means no crossing in that horizon. These assumptions are scenarios, not a warranty, lifetime claim or prediction. Later replacement can reduce the balance again.

| Electricity-price scenario | Panels-only recovery year, high-to-low tariff | Solar/DC hardware recovery year, favourable to conservative |
|---|---|---|
| 0%/year | 6–8 | >25 to >25 |
| 2%/year | 5–7 | 20 to >25 |
| 4%/year | 5–7 | 17 to >25 |

At 75% net use the system supplies about **147 kWh/year** to existing loads. Independence and useful DC service may justify the system even when bill savings alone give a long recovery time; the figures above leave that choice visible rather than claiming a fast return.

## Acceptance and remaining decisions

- [x] Current scope consolidated: six base mesh carriers; supported solar/rain assemblies; separate polycarbonate-sheet purchases and four additional solar carriers removed from the current scope.
- [x] Mesh remains fitted; plastic pet mesh is already provided by installer.
- [x] Solar-off goal confirmed: no charging or solar delivery; open SW-PV with panels facing outward.
- [x] Controller ratings checked; complete diagrams and mounting proposal embedded in the existing PDF.
- [ ] Confirm actual frame, jamb and joint sections; seated/lifted dimensions and full inward removal.
- [ ] Choose support plate/filler material and confirm manufacturer-approved panel attachment and wind/handling support.
- [ ] Obtain one revised itemized window quote covering the chosen support/seal details, and installation inclusion.
- [ ] Verify flexible-module raw DC Vmp/Voc/Isc, rear interface, connector, polarity, reverse-current/fuse limit and outdoor durability.
- [ ] Obtain China MPPT price and current-limit setting/range screenshot before ordering.
- [ ] Size battery, DC converters, wire gauges, fuse ratings, isolation, surge protection and earthing to the actual equipment, loads and run lengths; price the full BOM.
- [ ] Decide whether a smaller upper module is worth adding; it is excluded from the current base solar cost and wiring.
- [ ] Demonstrate complete energy-chain proof and record installed retention, handling and six-assembly water tests.

Design review: Will's goal is a removable screen/solar/rain system with simple independent controls and no separate carrier purchase. Observed evidence is the measured opening, earlier quote, module listings and checkout, and controller documents; mounting, weather performance and panel compatibility are assumptions pending proof. Scenarios are mesh-only, open view, one-module DC proof, six completed sealed solar assemblies, and solar disabled while battery loads remain available. The embedded diagrams show objects, attachment/load path and electrical states before fabrication, following the shared [design filter](/home/will/docs/howtos/alan-cooper-design-filter.md). Acceptance requires one understandable current specification without obsolete alternatives appearing as required purchases.
