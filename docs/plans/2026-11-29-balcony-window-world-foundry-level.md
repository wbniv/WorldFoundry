# Balcony window assembly as a World Foundry level object

Create a reusable, dimensionally faithful model of the proposed balcony window, its six mesh carriers, rain inserts, optional solar inserts and their attachments. Put it in a standalone World Foundry inspection level built from the editable baseline. Will should be able to examine both faces, isolate a carrier, see what holds each component, and compare assembled, removed and exploded states.

Status: implemented as a standalone native inspection level in `wflevels/balcony_window/`, with editable Blender source, shared settings controls and geometry verification. Native runtime capture and UI acceptance results are recorded below. Fabricator dimensions and installed solar economics remain separate open items.

## Sources, evidence and scope

The mechanical source of truth remains the [existing balcony design](2026-11-09-condo-639-balcony-screen-frame.md) and [current specification PDF](../rfq/2026-11-29-639-balcony-screen-frame-spec-v5.pdf). This plan describes how to represent that design, without replacing its unresolved fabricator dimensions with invented ones.

Read for this plan:

- [Level building](../level-building.md), especially the editable-baseline route, composition, scripts, cameras and texture/export conventions.
- [Authoring FAQ and troubleshooting](../level-design-troubleshooting.md), especially local versus world-space meshes, visibility, winding, small polygons and the updated thin-geometry warning.
- [Shipped actor types](../2026-05-03-oas-actor-types.md): compose Platform/StatPlat, Target, Director, Camera and CamShot actors rather than introduce a window engine class.
- [Baseline README](../../wflevels/baseline/README.md), [scene contract](../../wflevels/baseline/docs/scene-contract.md), [coordinate guide](../../wflevels/baseline/docs/coordinates-and-scale.md) and [build driver](../../wflevels/baseline/build.py).
- [Existing condo converter](../../wflevels/condo_639_640/blender_create_condo.py), for eventual placement in the condo; it imports a separate architectural source and is not the new level's scaffolding.
- [Shared UI design filter](/home/will/docs/howtos/alan-cooper-design-filter.md), applied to the inspection workflow below.

**Evidence:** opening 2680 W × 1110 H mm; six carriers; 100 mm maximum complete installed depth; outdoor plastic pet mesh; magnets between neighbouring carriers; rain sheets behind/inside mesh; existing 24 V LED strips and separately solar-powered strings. Solar remains optional. The current design uses independently removable outer screen and inner insert rows; preferred solar mode stores the screen and angles an internal tray inside a vertical mounting rim.

**Assumptions:** perimeter face 25 mm; carrier edges 20 mm; 100 mm total assembly depth; actual profile sections TBD; resulting carrier and clear-face dimensions. Exact extrusions, rebate, screen tensioning, mechanical retention, magnet hardware, seals, clips, fasteners and final rain cuts are not yet measured. Use explicit assumption metadata and diagrams rather than pretend they are fabrication drawings.

The reusable object includes the physical window and attachments. The inspection level additionally displays optional solar/DC equipment and wiring so the complete design can be understood. Electronics are separate scene objects, not attachments floating on the window. The implemented electrical scene depicts the separate DC build. The newly documented portable-station/UPS alternative is not yet modelled; no requirement to purchase lights is introduced. Neither alternative exports generation to building wiring.

## Selected solar panel and price evidence

**Proposed solar panel: Invictus SRF-ME-60, 60 W, 350 × 885 × 2 mm; six panels total 360 W.** Use the proposed **4.4° internal-tray tilt** within the 100 mm total assembly depth, conditional on the actual complete stack and rear connection envelope. The 50 W AI24Shop panel is an earlier comparison only, not a second active design choice. Rain protection is installed first on the same future-solar interface; solar procurement remains separate.

| Seller / exact model status | Listed panel price | Six panels, before Thailand freight/import costs |
|---|---|---|
| [Smart Cover: SRF-ME-60](https://www.smart-cover.gr/en/product/pv-semi-flexible-panel-invictus-srf-me-60-60w-12v-mono-dimensions-885-x-350-x-2-mm/) | €69.60 including Greek VAT; approximately **฿2,588 <small>≈$74</small>** each | €417.60; approximately **฿15,525 <small>≈$444</small>** |
| Smart Cover's displayed VAT-exclusive reference | €56.13; approximately **฿2,087 <small>≈$60</small>** each | €336.78; approximately **฿12,520 <small>≈$358</small>**; export VAT removal not confirmed |
| [E-kiriazis: SRF-MH-60](https://www.e-kiriazis.gr/ell/product/Fotovoltaiko-imieykampto-panel-INVICTUS-ETFE-60W-12V), same published footprint/electrical datasheet; designation differs | €95.00; approximately **฿3,532 <small>≈$101</small>** each | €570; approximately **฿21,191 <small>≈$605</small>**; confirm ME/MH identity before treating as the same supplied variant |

Public prices checked 29 November. The exact-model reference is a Greek retail offer, **not a delivered Thailand quote**. The supplier's local delivery estimate is not a Thailand lead time. Thailand shipping, tax, import charges, export VAT treatment, six-unit availability and warranty handling remain unconfirmed. No exact Thai/HomePro/Lazada offer or directly priced Chinese equivalent was validated. Do not substitute an arbitrary 60 W panel that is too wide. Currency basis: [ECB 27 November, €1 = ฿37.177](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/eurofxref-graph-thb.en.html); planning ฿35/$1 for small USD equivalents.

At Smart Cover's VAT-inclusive shelf reference, the six modules alone cost about **4.3 times** the earlier ฿3,595 delivered 50 W set. The 60 W tilted model produces about 19.2% more than that earlier tilted alternative; its extra displaced-electricity value is only about ฿104–149/year at the existing 75% use/tariff assumptions. Thus the new price evidence is material: better output is not automatically better payback. Selection for geometry does not commit to buying at this foreign retail price.

**Selected-panel budget:** let P be the delivered price for six exact 60 W modules. Direct-to-LiFePO4 equipment allowance = **P + ฿7,300–10,450** for the earlier non-panel allowances, plus unpriced mechanical/labour/equipment-delivery changes. P remains TBD. Using the VAT-inclusive foreign shelf reference solely as an illustration gives **฿22,825–25,975 <small>≈$652–742</small>**, before those additional costs. Do not reuse the old 50 W kit totals as the selected 60 W price. The old staged budget/payback tables remain explicitly labelled benchmarks pending a delivered quote.

**Separate-component electrical reference (station alternative uses 2S3P below):** six parallel 60 W modules; Vmp 19 V, Imp 3.16 A, Voc 22.8 V, Isc 3.48 A each; six-panel nominal Imp 18.96 A and Isc 20.88 A. Datasheet maximum series fuse rating 10 A is a ceiling, not the selected branch fuse. Verify branch/trunk protection, temperature-adjusted voltage, hot Vmp charging headroom and battery charge-current limit. A 360 W array is below the reference controller's 520 W/12 V power rating; the complete electrical match still requires verification.

## Portable power station and UPS alternative

**Decision status:** compare an all-in-one portable power station against the separate MPPT/battery/DC build before purchasing electronics. No station is selected or ordered. It combines battery/BMS, solar MPPT, AC inverter and USB outputs; do not add the separate battery and MPPT budget again. Rain-first window construction and the future cassette interface remain the same.

### Prices, storage and UPS value

| Alternative / source | Advertised station price | Battery | Continuous AC | PV input limit |
|---|---|---|---|---|
| [RIVER 3 Plus, HomePro](https://www.homepro.co.th/p/1298663) / [Thai distributor](https://th.ecoflow.com/en/c/all) | ฿9,990–10,990 <small>≈$285–314</small> | 286 Wh regional reference | 600 W | 220 W; 11–55 V, 13 A |
| [DELTA 3, Thai distributor](https://th.ecoflow.com/en/products/delta-3) | ฿30,990 <small>≈$885</small> | 1,024 Wh | 1,800 W | 500 W; 11–60 V, 15 A |
| [BLUETTI AC70P, ProCamping](https://www.procampingthailand.com/product-page/bluetti-ac70p-portable-power-station-1000w-864wh-4-3a) | ฿19,900 <small>≈$569</small>; listed out of stock | 864 Wh | 1,000 W | 500 W; 12–58 V, 10 A; array approval not established |

These are advertised price references checked 29 November, not guaranteed checkout prices; HomePro indexed listings vary, distributor stock listings can conflict, and Will's discounts remain separate. Planning conversion ฿35/$1. DELTA 3 costs **฿20,000–21,000 extra <small>≈$571–600</small>** over RIVER 3 Plus; it also buys about 3.6 times the battery storage and three times the continuous AC output. DELTA 3 Plus's second PV input is unnecessary for this 360 W array. Do not spend this premium solely to avoid solar clipping without valuing the larger battery and appliance backup.

**Budget alternatives:** let P remain the delivered price of all six panels. Station equipment is **P + ฿9,990–10,990** for RIVER 3 Plus, or **P + ฿30,990** for DELTA 3, plus PV combining/isolation/protection/adapters, any 24 V conversion, filled cassettes and installation/delivery. The separate-component reference remains **P + ฿7,300–10,450**, supplying DC without the station's AC UPS capability. These alternatives replace one another; they are not additive. One-panel proof uses delivered panel price p instead of P; the same station may serve a later array subject to its limits. Include the common window/removal cost only once.

**UPS benefit:** connect the station's AC input to an existing wall outlet and plug selected appliances into its AC outputs. In mains bypass they receive wall power; on an outage the station transfers to its battery. RIVER 3 Plus and DELTA 3 advertise approximately 10 ms / under-10-ms standby UPS switching; this is not zero-transfer-time online UPS operation. Confirm the exact Thai SKU and backed-up load. Solar connects to its separate PV input. Automatic solar priority, mains top-up and backup reserve depend on model/settings; UPS capability alone does not establish solar-first energy savings. Sources: [RIVER UPS FAQ](https://www.ecoflow.com/us/support/faq?category=ecoflow-river-3-plus&page=2), [DELTA UPS FAQ](https://www.ecoflow.com/us/support/faq?category=ecoflow-delta-3-plus).

### Six-panel wiring and installation boundary

**Proposed station wiring: 2S3P**, two panels in each series string, three strings in parallel. Both positive and negative string ends join their respective buses; each string spans one matched pair. This replaces the six-parallel layout only for the station alternative. Existing separate-MPPT diagrams and the implemented level remain the separate-component reference, not a station installation drawing.

| At module standard test conditions | Six parallel, separate-MPPT reference | 2S3P station proposal |
|---|---|---|
| Array rated power | 360 W | 360 W |
| Vmp / Imp | 19 V / 18.96 A | 38 V / 9.48 A |
| Voc / Isc | 22.8 V / 20.88 A | 45.6 V / 10.44 A |

[DELTA 3's published 11–60 V, 15 A, 500 W input](https://manuals.ecoflow.com/us/product/delta-3-portable-power-station?lang=en_US) accommodates these nominal figures. Final cold Voc, current allowance, wiring, branch protection, connectors and isolation still require the supplied module data. Three panels in series would already give 68.4 V Voc at standard conditions: do not use 3S with these stations. Rewiring does not change the 360 W nameplate total.

[RIVER 3 Plus's published input](https://manuals.ecoflow.com/us/product/river-3-plus?lang=en_US1%2F43) accommodates the nominal 2S3P voltage/current, but its charger remains capped at 220 W. **Ask EcoFlow to confirm that this exact 360 W / 45.6 V Voc / 10.44 A Isc array is permitted, including temperature-adjusted limits and warranty, before purchase.** It is a candidate, not a verified installation. AC70P's 10 A specification is close to operating current and below array Isc; its 500 W label alone does not establish compatibility.

**Energy comparison:** 360 W is rated module power, not continuous balcony output. A 220 W charger would clip only when available charging power exceeds its limit; shade, temperature, battery fullness and loads also matter. The current 190.86 kWh/year net-use illustration is not recalculated for clipping, station standby losses or mains top-up. Do not call the loss 140 W all day or 39% of annual energy. Station-specific annual harvest remains unquantified. Count UPS usefulness separately from electricity-bill payback.

**Existing loads:** use USB directly where suitable. Existing 24 V strips need a correctly sized regulated 24 V converter from the station's DC outlet, or their existing AC adapter. Do not treat a 12 V car outlet or USB-C as a native fixed 24 V supply. Existing solar strings still need voltage/control identification. No new lights are budgeted.

**Connection and approval scope:** wall outlet → station AC input; PV array → station PV input; station outputs → plug-in loads. The station must not feed a wall outlet, distribution board or household circuit. Wall charging/UPS bypass is allowed in this alternative; exporting PV/battery power or operating a generation inverter in parallel with the building supply is excluded. This corrects the earlier blanket wording “no grid connection”: the requirement is no generation backfeed/grid parallel operation.

Will confirms condo juristic-person approval is not required for these windows; it is not an open task or quotation prerequisite. For ordinary plug-in UPS use, no special utility interconnection permission is expected: this is an inference from the manufacturer's standby/bypass arrangement and [MEA's generator-paralleling application scope](https://solarpv.mea.or.th/), not an explicit portable-device permit ruling. The [ERC notification-procedure announcement of 4 April 2025](https://www.erc.or.th/web-upload/200xf869baf82be74c18cc110e974eea8d5c/202504/m_news/9090/3208/file_download/294e20e3e486183044458cf5bc6535f2.pdf), clauses 5(1)(a)–(b), covers generation connected to utility/other networks; it does not by itself prove that every solar installation is free of all filings. No grid-parallel application or condo approval step is added for the plug-in design.

- [x] Compare station prices, UPS benefit and 2S3P nominal calculations.
- [x] Record Will's window-approval clarification and distinguish wall charging from generation backfeed.
- [ ] Confirm exact station SKU, permitted array, solar/mains priority, low-load timeout, outage behaviour and final delivered accessory price before purchase.

## Geometric contract and diagrams

Keep source dimensions in millimetres in one manifest. Use X across the opening, Z up and Y inward toward the balcony. Set the local origin at the exterior opening's lower-left corner. The installed depth envelope is **0 ≤ Y ≤ 100 mm**; nothing crosses outside Y = 0. Model the architectural opening separately from the portable assembly.

| Item | Proposed dimensions / representation | Confidence |
|---|---|---|
| Opening | 2680 × 1110 mm | Measured design input |
| Fixed perimeter | 25 mm front face assumed; complete assembly uses ≤100 mm depth | Actual independent seat sections TBD |
| Six equal carriers C1–C6 | 438.333… × 1058 mm; pitch = 2630/6 | Proposed 2 mm screen head gap; derive from actual perimeter |
| Carrier clear face | 398.333… × 1018 mm | Derived from assumed 20 mm edges |
| Rain sheet | 6 mm hollow UV polycarbonate candidate | Final blank size/rebate TBD; do not copy solar backing cut size |
| Optional solar backing | 418.333… × 1040 × 2 mm aluminium | Existing proposal, not rain-sheet order size |
| Selected optional solar PV | Invictus 350 × 885 × 2 mm, nominal 60 W | Documented product; exact variant, sourcing/mounting unresolved |
| Clips / magnets / lower supports | Separate named parts and attachment points | Hardware profiles, counts and centres TBD |

The physical diagrams below use uniform geometric scales. SVG enlargement in the browser does not establish a paper reproduction scale; labelled dimensions and scale bars govern. Small hardware represented by markers is explicitly identified as such. Exploded offsets are display transforms and are excluded from installed-envelope checks.

![Dimensioned six-carrier front elevation](2026-11-29-balcony-window-level/front-elevation.svg)

![Scaled independent screen and insert rows](2026-11-29-balcony-window-level/shared-insert-side-sections.svg)

![Current vertical rim and tilted solar tray](2026-11-29-balcony-window-level/shared-insert-solar-3d.svg)

No drawings or meshes should quietly thicken the 6 mm sheet, widen a carrier, exaggerate tilt or inflate tiny screws to make them visible. A detail camera magnifies the whole view. An explicitly labelled symbol may identify unresolved hardware. Generate the selected 4.4°/885 mm internal-tray pose from the shared geometric equations below, with assumed 20 mm complete stacks; enforce ≤100 mm including every fitting. Do not tilt the outer mounting rim. Earlier whole-carrier/outdoor-face poses are superseded.

## Shared rain/solar interface · optimise light and power within 100 mm

**Current recommendation:** one perimeter assembly using the full **100 mm total front-to-back envelope**, with six outer screen carriers and six independently supported inner insert positions. The inner position takes a flat rain insert now and a removable angled solar cassette later. Provide the common seats, lower shoes, positive head catches, joint seals and drainage now; buy only rain inserts initially. Future solar cassettes reuse these interfaces without replacing the perimeter or screen frames. Magnets remain between neighbouring screen carriers; they are not solar supports. No permanent internal mullions are introduced.

This revises the earlier rain-to-screen-carrier clips and outdoor solar cassette. **Screen and insert have separate load paths into the head/sill/perimeter.** Rain-sheet header/footer shoes or edge adapters present the same mounting datums as the future cassette rim; the sheet need not receive a heavy solar frame now. No fixings pass through mesh. Each insert is removable inward with neighbouring inserts fitted. Flat rain inserts and angled solar cassettes are mutually exclusive at each position.

### Operating arrangement and depth allocation

| State | Outer screen position | Inner insert position | Removal / light |
|---|---|---|---|
| Normal mesh-only | Screen fitted | Empty | Maximum screened daylight and view |
| Rain protection | Screen fitted | Flat rain insert | Release head catches; lift from lower shoes and bring insert inward; screen stays fitted |
| Solar, preferred for output | Screen removed and stored inside | Angled PV cassette, with sealed solid fillers | Vacated front space permits greater tilt and avoids mesh shading; cassette must close rain/insect gaps itself |
| Solar with screen retained | Screen fitted | Alternative reduced-tilt cassette pose | Optional study, not the preferred output configuration; mesh shading and clearance require separate assessment |

Use Y = 0 at the exterior wall face, increasing inward. The dimensional allocation is a **design target**, not a verified extrusion or hardware order: screen frame/seat within Y0–25; common insert mounting rim near Y30; no installed part outside Y0–100. Screen-removed solar tray may reach forward of its vertical mounting rim into the vacated screen position, but its frontmost corner stays at Y5 or deeper. Reserve Y95–100 at the back and Y0–5 at the front; cable bends, boxes, catches and manufacturing tolerance must fit the remaining allocation. A thicker component reduces the angle; do not silently remove clearances.

**A vertical outer cassette rim with an internally angled tray is preferable to tilting the whole window or mounting rim.** Fixed wedge sides/top/bottom close the gap from rim to tray; a head drip, sealed corners and bottom discharge manage runoff. The top leans inward, so the cells face outward and slightly upward. Its outer rim uses the same rain-insert seats and gasket contact. Final tray span, PV attachment, ventilation, support stiffness, wind rating, rim size and all clearances depend on the actual panel and fabricator section. A 30 mm-thick rigid module cannot use the 20 mm-stack angle unaltered.

### Depth maths and working angles

For a panel/support assembly of length **L** measured along the tilted surface, total normal thickness **T**, and tilt **θ** from vertical:

- Depth used: **D = L sin θ + T cos θ**.
- Projected height: **H = L cos θ + T sin θ**.
- With front corner at Y5 and rear design limit Y95: **D ≤ 90 mm**.
- Maximum geometric tilt: **θmax = asin(90 / √(L² + T²)) − atan(T / L)**, on the small-angle branch.
- If the screen stays and forces the tray's front corner to Y30 instead, **D ≤ 65 mm**. Hardware at head/sill must be checked separately; the optical gap is not automatically the track width.

| Panel/support length L | Stack T | Geometric max, screen removed | Working angle | Depth D | Furthest rear point | Projected height H |
|---|---|---|---|---|---|---|
| Earlier 50 W comparison, 810 mm | 20 mm assumed complete tray stack | 4.963° | **4.8°** | **87.71 mm** | **Y92.71 mm** | 808.83 mm |
| Selected Invictus 60 W, 885 mm | 20 mm assumed complete tray stack | 4.541° | **4.4°** | **87.84 mm** | **Y92.84 mm** | 883.93 mm |
| Full-height 1040 mm study; no higher-wattage product assumed | 20 mm | 3.862° | **3.8°** | **88.88 mm** | **Y93.88 mm** | 1039.04 mm |

For example, 810 sin(4.8°) + 20 cos(4.8°) = **87.71 mm**; adding its 5 mm front setback gives **92.71 mm**, within the rear design limit of 95 mm. These angles are conditional upper-working targets, not structurally approved settings. Projected height must fit the cassette's actual aperture plus feet, fillers and retention; the 1040 mm study has particularly little spare height.

| Stack T | 810 mm maximum tilt, no screen / retained screen | 885 mm maximum tilt, no screen / retained screen |
|---|---|---|
| 10 mm | 5.672° / 3.895° | 5.189° / 3.564° |
| 20 mm | 4.963° / 3.187° | 4.541° / 2.916° |
| 30 mm | 4.254° / 2.479° | 3.892° / 2.268° |

Reference elevations above the opening sill: outer screen starts at Z25; cassette rim/rain insert at Z35; PV tray at Z65 (30 mm above cassette bottom). These are geometric study positions, not measured rail/catch clearances. The 1040 mm study cannot use the same Z65 base: start it at Z35 and confirm edge hardware fits.

The 20 mm allowance includes the panel, support/ribs and any rear equipment occupying that part of the envelope. It is not the thickness of the laminate alone. Use the actual junction-box and cable minimum bend dimensions before choosing an angle. If equipment cannot fit, reduce tilt or move it to a documented edge pocket entirely within the same 100 mm envelope.

![Scaled rain and optimised solar side sections](2026-11-29-balcony-window-level/shared-insert-side-sections.svg)

![3D vertical shared rim and internally angled solar tray](2026-11-29-balcony-window-level/shared-insert-solar-3d.svg)

### Power comparison and what is actually being optimised

Prefer more verified watts in the usable face, unobstructed cells, suitable bypass layout and adequate cooling before pursuing a fraction of a degree. Removing the screen in solar mode addresses both light obstruction and depth. Keep mesh-only as the normal state when daylight/view is the goal: opaque solar modules cannot also provide the rain sheet's transmitted daylight.

New PVGIS calculations use the same location, due-west orientation, ERA5, crystalline silicon, free-standing thermal model and 14% loss as the existing vertical reference. Only tilt and nameplate scaling change. These are **unobstructed plane comparisons**, not forecasts of the new recessed assembly: head ledge, side reveals, wedge shadows, mounting temperature, time fitted, actual output and partial-shade response remain separate. The earlier whole-cassette 3° shading calculation is not a validated correction for this tray geometry. The new simple head-shadow check uses opening head Z1110, panel bottom Z65 and front setback Y5. For a due-west vertical section with solar profile angle α, the highest unshaded surface coordinate is **u = (1110 − 65 − 5 tan α) / (cos θ + sin θ tan α)**; clamp shaded fraction **(L − u)/L** to 0–1. With the stated 350 mm inward soffit, both working candidates have zero direct-beam area shade at profile angles 30°, 45° and 60°. At 75°, the geometric shaded fractions are about **3.19% for 810 mm/4.8°** and **9.64% for 885 mm/4.4°**. These are geometric samples, not annual energy corrections: cell strings/bypass diodes, diffuse sky loss, side shadows and sun direction matter. Thus maximum feasible tilt is a candidate, not proof of the best installed annual yield.

| Actual fitting panel option | Array | Vertical potential / year | Working tilt | Tilted potential / year | Potential tilt gain | At 75% net use |
|---|---|---|---|---|---|---|
| Earlier advertised 50 W × six | 300 W, output unverified | 195.94 kWh | 4.8° | **213.50 kWh** | **8.96%** | **160.13 kWh/year** |
| Selected Invictus 60 W × six | 360 W, sourced price TBD | 235.13 kWh | 4.4° | **254.48 kWh** | **8.23%** | **190.86 kWh/year** |

The 60 W/4.4° option has about **19.2% more modelled annual potential** than 50 W/4.8°, despite its smaller angle, and about **29.9% more** than the former 300 W vertical reference. At the existing planning marginal tariffs, the 75% scenarios are approximately ฿542–775/year and ฿646–923/year respectively. Larger angle does not win over higher power by itself. Compare delivered module/cassette costs before selection; no new solar purchase is authorised or assumed.

Sources and reproducibility: [50 W product](https://ai24shop.com/product/38314); [60 W product/datasheet lead](https://www.smart-cover.gr/en/product/pv-semi-flexible-panel-invictus-srf-me-60-60w-12v-mono-dimensions-885-x-350-x-2-mm/); saved [4.8° PVGIS response](2026-11-29-balcony-window-level/solar-fit/pvgis-4.8.json), [4.4° response](2026-11-29-balcony-window-level/solar-fit/pvgis-4.4.json), [geometry results](2026-11-29-balcony-window-level/solar-fit/geometry.json) and [calculation/diagram generator](2026-11-29-balcony-window-level/build_solar_fit.py). Quoted electrical power does not prove installed performance.

### Tracks, support and quotation

Use a full-depth head/sill/perimeter arrangement with **independent lift-out screen and insert seats**, rather than two roller-running systems as the default. Six panels across cannot all slide clear on only two rows: without extra parking space they stack over one another. Lift-out supports avoid that extra hardware and preserve the depth for tilt. Screen and insert positions remain separate even though they share the outer perimeter frame. Supply positive head retention and lower locating/weight-bearing shoes for each insert; do not rely on magnets or gravity alone against suction. Side joints use removable seals/overlaps, not new fixed mullions. Catch profiles/counts and carrier/insert loads must be specified by the fabricator; lightweight screen clips are not automatically solar-rated.

**Verified track sizes are examples, not selected parts:** Häfele's [Thai catalogue](https://hafelethailand.com/wp-content/uploads/2026/01/AH-DIY-2025_For-web.pdf), printed pages 155/157 (PDF pages 159/161), draws 499.40.072/.073/.074/.076 at **22 mm wide × 22.5 mm high**, and 499.40.042/.043/.044/.046 at **31 mm wide × 33 mm high**. HomePro lists approximately 25 × 25 mm and 32 × 32 mm for corresponding products; use the actual manufacturer section/sample for fit, not rounded retailer dimensions or the internal channel. Catalogue lengths include 2/3/4/6 m; a continuous 3 m piece can be cut to the opening span where suitable. Roller weight capacity is not wind/suction/weather suitability. These door tracks need no purchase in the preferred lift-out design.

Ask for one revised base-window quote including the 100 mm perimeter, separate screen and insert support, common future-solar mounting datums, seals/drainage and current rain-sheet retention. Separately identify the later cost of six solar cassettes, their filled wedges/supports, added rated retention if required, cable provisions and electronics. Existing ฿15,000 window and rain-material amounts remain reference baselines, not confirmation these changes are included. Reserve/mark future cable routes now; do not buy solar hardware or cut unverified PV blanks. Before fabrication the shop must give a section proving seat interchangeability, full depth, inward removal, outward drainage and both load paths. No new carrier set or assumed mounting fee is added to totals without a quote.

## Reusable assembly and attachment model

Use an authoring collection/prefab named `BalconyWindow639`, containing the following hierarchy. This is a reusable content assembly, not a new C++ actor type. Blender parenting organises the source; runtime attachment follows explicit transforms and scripts, not an assumption that Blender parent constraints survive export.

```mermaid
flowchart TD
    A[BalconyWindow639: shared dimensions and local origin] --> P[Fixed perimeter and seating stops]
    A --> C[Six independent carriers C1–C6]
    C --> M[Plastic pet mesh fixed to each carrier]
    A --> I[Six independent inner insert seats: rim, shoes, head catches]
    I --> R[Flat rain insert]
    I --> S[Same rim: wedge cassette and internally angled PV tray]
    C --> N[Side magnets: carrier to neighbouring carrier]
    P --> K[Mechanical carrier retention at head/sill/perimeter]
    A --> L[Labels and dimension overlays]
    D[Director: derives each part pose from carrier state] --> C
    D --> L
```

The hierarchy must communicate these distinct interfaces:

1. **Perimeter to building:** fixed frame, intended anchors, sill/drain path and exterior plane. Show anchor locations as unresolved until a real section exists. No permanent internal mullions are introduced between the six carriers.
2. **Carrier to perimeter:** independent mechanical seating/retention, outward stop/overlap and intentional inward removal. Side magnets do not replace these retainers.
3. **Mesh to carrier:** fixed nonmetallic pet mesh; show its actual edge attachment as TBD until the installer identifies the construction. Do not invent magnetic screen mounting or replace it with metal mesh.
4. **Carrier to neighbour:** paired side magnet attachment markers on adjacent carrier edges. Exploding C3 must show the interfaces with C2 and C4; do not draw magnetic links through the building perimeter.
5. **Rain insert to fixed perimeter:** independent lower shoes and positive head catches support the sheet through its header/footer or edge adapters. The adapters match the later solar cassette mounting datums. Removal leaves screen fitted and moves the insert inward. No mesh or neighbouring-carrier load path.
6. **Solar cassette to independent insert seats:** the vertical rim reuses rain-insert head/sill datums. Only the internal panel tray tilts, with sealed wedge infill and strain relief. Preferred power mode removes the screen independently and uses its vacated depth. Demonstrate isolated-branch disconnection and inward cassette removal without taking neighbouring screens/inserts out.

Retain important manufactured components as independent meshes/actors when they move, need identification or demonstrate an interface. Merge fixed extrusion segments and repeated static hardware when this preserves selection/detail meaning. Give exported assets short stable names under the documented 31-byte limit; use descriptive labels in the manifest/UI.

Mesh appearance: translucent-looking pet mesh needs an engine-verified cutout material or coarse representation with a clear material label. Avoid millions of modelled fibres. Render the nominal hollow polycarbonate as a 6 mm envelope with indicative flutes in texture/detail, not false solid material. Optional perforation studies stay hidden by default and explicitly unselected. Do not claim physical rain, suction or wind simulation from visual animation.

## Level, cameras and controls

**Starting level:** copy the reviewed editable baseline to a dedicated `wflevels/balcony_window/` scene. Preserve its runtime infrastructure and build contract. Remove/exclude demonstration teapots, sample obstacles, gallery labels and sample settings owners from this level through an explicit export policy. Preserve the original baseline files. Keep only infrastructure/settings needed by the inspection scene, with exactly one Director and a correctly enclosing Room.

**Primary use:** Will inspecting the assembly on a desktop to understand size, mounting and handling; secondary use is explaining the same design to the fabricator. Default to mesh-only, fitted, from inside. Provide an unobstructed ground/inspection bay and a scale reference, rather than require a walk through the full condo before seeing the object. A separate in-context placement in the existing condo level comes after standalone acceptance and uses the same manifest/assembly generator.

Camera choices: inside overview, outside overview, oblique 3D, one-carrier detail, head/sill retention, neighbour magnet junction, rain-sheet clip detail and solar cable/retention detail. Each should have a real world target, correct CamShot bootstrap, unclipped near plane and room margins covering exploded components. Dimensioned front/section captures use an orthographic authoring render unless the runtime has a verified orthographic camera route; a perspective engine capture must never be labelled a scaled elevation.

![Concrete inspection-controls mockup](2026-11-29-balcony-window-level/inspection-mockup.svg)

Use the existing level-settings form for changes; do not create a new mouse orbit/picking interface as a prerequisite. Proposed level-owned settings:

| Group | Controls | Intended effect |
|---|---|---|
| Configuration | Mesh only / Rain + screen / Invictus 60 W solar, screen removed | Choose an assembly alternative; 60 W is optional and not a purchase decision |
| Inspection | Whole window / C1–C6; camera/detail choice | Highlight selected carrier and show meaningful attachment labels |
| Presentation | Fitted / Exploded; labels; dimensions | Explain relationships without altering installed dimensions |
| Handling | Fitted / Release / Lift / Remove inward / Return, for the selected insert or carrier | Ordered, time-based movement with separate screen tilt and insert lift paths |
| Optional solar | Enabled / PV isolated; electronics/wiring view | Show isolation state and separate battery-fed loads |

Start with discrete poses; smooth animation is secondary and uses the same transforms. The level should not allow an “insert removed” pose to leave its clips visually engaged. Mesh-only hides rain/solar inserts, not the screen carriers. Rain mode fits both independent rows. Preferred solar mode removes the corresponding outer screen; prevent a full-angle tray from intersecting a retained screen. Any screen-retained solar study needs its own smaller angle and shading label. All-carrier mode applies presentation choices consistently; selecting C3 changes only C3's handling state. Reset returns to mesh-only fitted view. These are reversible local inspection changes, with no sending, ordering or physical-device control.

```mermaid
flowchart LR
    O[Open level: mesh-only inside overview] --> F[Open shared settings]
    F --> C[Choose configuration, carrier and view]
    C --> R[Review draft in settings]
    R -->|Cancel| O
    R -->|Apply / Back| V[Show applied assembly and labels]
    V --> D[Detail or exploded view]
    D --> H[Show release and inward removal sequence]
    H --> V
    V -->|Reset| O
```

On repeated edits, Cancel restores the last applied state, not necessarily the initial state. Do not consume movement keys behind an open settings form. Document keyboard/remote bindings from the actual host; baseline hold-A/OK opens settings, but desktop bindings must be checked in runtime. Stop input on focus loss, and preserve separate meanings for form Back, Cancel and application exit. Settings persistence across launches is not assumed.

### Optional solar and existing lights

Display the six PV branches, isolation/protection, shared MPPT, battery/BMS, regulated 12 V and 24 V circuits, fuses, switches and returns from the electrical design. Exact internal equipment geometry and wire routing remain schematic until hardware is selected. Label every electrical diagram as functional rather than physically scaled when conductor routes are illustrative. Reuse the existing electrical SVGs as reference boards, with interactive component emphasis only if supported by existing primitives.

The 24 V branch feeds Will's existing LED strips. Existing mini-solar-powered strings are a separate available load whose voltage and control circuit need checking. Do not attach them to either output by assumption. No new test-light purchase is implied. Isolation opens the PV path; an enabled battery-load circuit may remain on. The PV upstream of isolation remains live in daylight. Panel rotation is not the on/off control. The implemented scene has no inverter or grid tie; the documented station alternative includes an internal AC inverter and optional wall charging, without generation backfeed.

## Implementation work and file layout

Implemented file layout (see the [level README](../../wflevels/balcony_window/README.md)):

- `wflevels/balcony_window/window-spec.json`: millimetres, confidence/source references, part IDs, attachment relationships, named variants, and installed/inspection transforms. Preserve unresolved values as absent/TBD; never use an unknown zero as a true dimension.
- `wflevels/balcony_window/build_window.py`: reusable assembly generator with separate architecture/context, mesh-only, rain and solar collections; exports an editable `.blend` and part inventory.
- `wflevels/balcony_window/build.py`: level-local baseline-derived export/cook/package driver writing only this level's outputs. The existing baseline builder has baseline-specific output paths and settings owners: do not run it unchanged and overwrite baseline products.
- `wflevels/balcony_window/scripts/window.fth`: configuration/pose state and per-part transforms, using exporter-resolved named actor references instead of hard-coded actor indices.
- Level settings schema/bindings through the existing settings-owner mechanism; generate from the level's source of truth, with consumers for every actionable setting. No inert controls.
- `wflevels/balcony_window/README.md`, geometry/pose verification and a Taskfile adapter for `balcony:build`, `balcony:verify`, `balcony:run` and `balcony:capture`. These commands are available through `Taskfile.balcony.yml`.
- Evidence under `docs/diagnostics/balcony-window/`: inventory, bounds, applied states, tool/build hashes, actual engine captures and a short removal demonstration.

Use one dimension source for Blender meshes, runtime poses, labels and exported inventory. Convert mm to authoring units once. The implemented scale is **100 WF units = 1 model metre**, uniformly for all geometry and transforms; the baseline coordinate guide calls its metre interpretation provisional, so verify export/runtime bounds rather than assert universal engine scale. Put a dimensioned one-metre reference beside the assembly. If small geometry hits conversion thresholds, first use texture/symbol representation for microscopic detail; only consider a documented uniform scene scale after measuring the failure. Do not distort individual parts.

All movable components use local-space meshes with explicit actor origins/pivots. Compute carrier transforms and child transforms from the manifest for each pose; verify export does not bake world coordinates into a mesh later translated as an absolute position. Visibility values follow the documented engine convention, not generic boolean assumptions. Bind all references through the exporter/catalog and validate them after export.

## Dated work agenda

### 29 November 2026 — planning and source review

- [x] Read repository instructions, baseline contracts, actor index, authoring guide, relevant FAQ and existing mechanical/electrical design.
- [x] Record the reusable assembly, uncertain dimensions, proposed views/controls and implementation boundaries.
- [x] Include scaled front/depth diagrams, 3D exploded geometry, control mockup and state/assembly diagrams.
- [x] Open this plan through the established Markdown browser renderer.

### Next implementation session — export and scale proof

- [x] Create the dedicated baseline-derived scene without changing baseline assets or the main bundle.
- [x] Export one accurate carrier, 6 mm sheet, one attachment marker and a one-metre reference; inspect local bounds and runtime visibility from both sides.
- [ ] Verify camera switching, small-face thresholds, face winding, texture/alpha behaviour and the room envelope using existing tools. Thinness alone is not a proven cause of missing faces; follow the FAQ's updated findings.
- [ ] Choose and record mesh/cutout representation on evidence. Preserve geometry even when close inspection requires a new camera.

### After export proof — assembly and interaction

- [x] Generate perimeter, all six carriers, mesh, rain insert and every distinct attachment interface, with TBD metadata visible in detail views.
- [x] Add the selected Invictus 60 W solar configuration, their support/retention and cable paths without implying final selection.
- [ ] Connect actual settings to reversible fitted/exploded/removal poses and cameras; finish inside and outside views before decorative context.
- [ ] Add separate solar/DC inspection objects and existing-light labels; preserve electrical isolation states.
- [ ] Capture evidence and update this plan with actual results and remaining geometric uncertainties.

### Conditional follow-up

- [ ] Place the same generated assembly into the existing condo scene after checking actual architectural opening placement; resolve any mismatch visibly rather than stretch the object to fit.
- [ ] Package Android/TV only if requested as a target. Use `task chromecast:devices` and `task chromecast:queue`, then one complete coordinator-owned job, watch and evidence. Service downtime has no direct-device fallback. Device tests are authorized, but this planning task does not need a device session.
- [ ] Add final fabricator dimensions when available, regenerate views and rerun geometric checks.

## Acceptance and review

- [ ] Independent screen/rain/solar variants use common insert datums, model the full 100 mm frame and validate all geometry/cable boxes against Y0–100.
- [ ] Numeric side/3D captures reproduce the depth and projected-height equations and saved geometry; no full-angle solar pose intersects a fitted screen.
- [ ] Exported bounds reproduce 2680 × 1110 mm opening and six equal pitches; current assumptions are visibly labelled. No cumulative rounded-pitch drift.
- [ ] Every installed variant, including tilt, complete hardware and cable envelope, remains inside the exterior face and the 100 mm maximum. Unknown hardware prevents a verified-fit claim.
- [ ] Rain sheet is behind/inside pet mesh. Its lower supports, hand-turn clips and inward removal are understandable in both assembled and exploded views.
- [ ] Neighbour magnets and independent perimeter retention are visibly different interfaces. Fixed mesh stays with its carrier.
- [ ] Independent solar removal releases its own head/sill interface and moves the cassette inward; screens are stored separately for output mode. Exploded parts cannot be mistaken for installed protrusions.
- [ ] Named cameras expose head, sill, carrier joins, clips and connections; no backface, clipping or zero-position export errors obscure the attachment explanation.
- [ ] Mesh-only, rain, each solar variant, individual-carrier handling, Apply/Cancel and Reset work in the actual engine. Input does not leak from settings into movement.
- [ ] Existing 24 V strips are shown on their proper branch; strings remain voltage-TBD; PV isolation and battery-load states match the electrical design.
- [ ] Evidence contains actual World Foundry captures, not Blender renders presented as runtime proof. Label exploded spacing, perspective and functional wiring appropriately.
- [ ] An editable assembly, reproducible level build, part inventory and concise authoring README are delivered. Only the pre-authorized value-only BalconySettings holder/registration is added; no unrelated engine behavior or baseline asset changes.

**Design-filter review:** the main risk is a visually attractive model that still fails to explain attachment and removal. Defaulting to the inside mesh view, naming components, separating configurations and providing focused detail cameras addresses that risk. A second risk is false dimensional certainty; source/confidence metadata and unresolved hardware markers remain visible. Reuse of the existing settings form avoids a new input workflow. Disposition: implemented native inspection and export/geometry checks pass within the documented acceptance boundary; generic settings-form Apply/Cancel and actual shop hardware remain open. The value-only BalconySettings holder/registration uses the standing authorization for level settings. Any need beyond that existing mechanism requires a separate concrete proposal under repository instructions.

## Implementation evidence · 29 November 2026

- [x] Standalone level and editable Blender source built from the baseline infrastructure; baseline source and main CD manifest remain unchanged.
- [x] Six independent screen/rain/Invictus positions, head/sill seats, side-seal strips, lower shoes, catches and neighbour-magnet markers implemented.
- [x] Physical geometry verifier passes all fitted parts inside 100 mm, selected 60 W projection at 92.84 mm, correct width/pitch, minimum polygon area and independent removal states.
- [x] Nine settings fields consumed by the director; eight cameras and named actor references exported.
- [x] Procedural mesh/cell/label textures are cooked and rendered in the actual native engine.
- [x] Twelve native scenarios and live readbacks recorded in the evidence directory.
- [ ] Generic settings-form Apply/Cancel keyboard acceptance remains unverified; use verified direct keys/launch properties.
- [ ] In-context condo placement, Android/TV packaging and actual fabricator dimensions remain follow-ups; they are not needed to inspect this standalone level.

The close-inspection revision uses a uniform **100 units/metre** authoring scale, retaining all physical proportions and a dimensioned one-metre ruler. Small parts are not individually inflated. Hardware shapes and mesh/cell texture remain indicative, with dimensional confidence recorded in the manifest.

### Implemented inspection controls and acceptance boundary

Native direct controls: 2 configuration, 3 view, 4 fitted/exploded, 5 fitted/release/lift/remove/return, 6 whole window/C1–C6, 7 labels, 8 PV connection and 9 battery-fed strips. Keys are edge-triggered, with the same part/pose logic as launch properties. The shared form is present and renders, but its automated keyboard Apply probe did not establish a configuration change; that specific Apply/Cancel scenario remains open. No shared UI engine code was changed to work around it. Use direct keys or launch overrides for the delivered inspection level. Actual Forth compilation, settings read consumption, property-change override, held-key edges and 100-frame stability are checked in the repository's script VM as well as native captures.

### Final runtime preview

[Native acceptance evidence](../diagnostics/balcony-window/README.md) records twelve passing scenarios and exact build hashes.

![World Foundry native selected solar view](../diagnostics/balcony-window/solar-oblique.png)

![World Foundry native mesh-only view](../diagnostics/balcony-window/mesh-inside.png)

![World Foundry native selected insert removed](../diagnostics/balcony-window/rain-removed.png)

## Close inspection revision · zoom and attachment fit

**Goal/context:** Will needs to inspect how real layers meet, rather than only see a whole-window render. Evidence: the existing eight presets lack user-controlled zoom/orbit; the screen and cassette use solid indicative hardware and the exploded insert moves as one group. Hardware section dimensions remain assumptions. Apply the [shared design filter](/home/will/docs/howtos/alan-cooper-design-filter.md) to this local inspection workflow; no external effects or approval step.

**Scenario:** choose rain or solar, select C1–C6, choose head/sill/joint detail, zoom to millimetre features and rotate around the target. Toggle cutaway to expose seats; explode layers to trace engagement, then restore fitted geometry. Reset must recover a useful view without changing the chosen configuration.

```text
HEAD / C3                         FITTED • CUTAWAY OFF
             [retainer / edge / seat at the same scale]
       ↑ closer  ↓ farther     ← / → orbit
       0 reset camera   hold 0 cutaway   4 explode layers
       3 next detail    6 next carrier    2 rain / solar
```

```mermaid
flowchart LR
 A[Choose configuration and carrier] --> B[Choose head / sill / joint / carrier view]
 B --> C[Zoom and orbit around attachment]
 C --> D[Toggle cutaway or explode layers]
 D --> E[Compare fitted engagement]
 C --> R[0 resets camera]
 R --> B
```

**Proposed behaviour:** arrows continuously zoom/orbit using elapsed time; zoom is bounded and never changes physical geometry. Camera targets track the selected carrier and exploded positions. Cutaway hides selected large covers/fillers while keeping edges, support and catches visible. Split exploded spacing shows sheet versus rim/filler/PV; it is inspection displacement, not a fabrication dimension. Head/sill/perimeter profiles use readable provisional folded geometry and catches distinguish the fixed base from the rotating tab. No shared engine code changes are required.

**Acceptance:** verify zoom limits/reset, held input and orbit using actual exported Forth; native captures of fitted, cutaway and exploded head/sill/solar edge views; inspect images for visible engagement, clipping and selectable C1/C6 alignment. Preserve the 100 mm installed envelope and minimum export triangle area. Existing electrical scene remains the separate DC reference.

- [x] Implement and verify close inspection controls and decomposed views. Geometry and exported-script checks pass; native close inspection evidence is linked below.

The uniform 100-units/metre scene scale fixes the native renderer's fixed one-unit near plane: it now represents 10 mm, rather than the old scene's 100 mm. Context, cameras, labels and one-metre ruler use the same conversion. Camera distance is bounded at 25 mm from the focus target; physical geometry is not individually exaggerated. The native near-plane source is `wfsource/source/gfx/gl/display.cc` (`SetProjection`, near = 1). Actual profile/load/attachment dimensions remain provisional. Detail views default to C3 when Whole window is selected; C6's neighbour view focuses its left joint with C5.

### Close inspection evidence

The initial close captures exposed native near-plane clipping, rather than a missing catch or an incorrect selected-carrier datum. Readbacks confirmed the camera target matched the selected catch. The first 10-units/metre build clipped everything within 100 mm; uniform 100-units/metre conversion reduces that to 10 mm. Native target actors remain the existing class, and the assembly stays at its authored position: no recentering workaround or engine edit is used.

The one-metre ruler, all context meshes, labels and camera poses are converted uniformly; fog bounds now sit beyond the window inspection area. The source inspection inventory includes cutaway render duplicates in addition to manufactured-part representations; do not use its raw object count as a purchasing quantity.

![Catch fixed base and turn tab at the rain-sheet edge](../diagnostics/balcony-window/head-close-cutaway.png)

![Released catch tab, with fixed base unchanged](../diagnostics/balcony-window/head-close-released.png)

![Lower bearing and retaining lip, cutaway and orbited](../diagnostics/balcony-window/sill-close-cutaway.png)

![Rim, fillers and solar tray separated for inspection](../diagnostics/balcony-window/solar-layers-exploded.png)

These images show the proposed provisional geometry at native resolution; the runtime supplies continuous zoom/orbit. Section hardware is not a measured supplier product or approved load-rated assembly.

The solar cutaway targets the side-edge/support stack rather than the empty central opening. Magnet-height screen-frame cutaways remove the inward skin to expose the indicative embedded magnet; no corresponding hole is specified in the manufactured frame. This preserves the distinction between explanatory section geometry and proposed parts.

**Close-inspection acceptance:** final geometry/exported-script checks pass. Nine native scenarios pass on the final bundle: the normal mesh overview and eight fitted/released/cutaway/exploded attachment checks. Camera/target readbacks and screenshots are retained in `docs/diagnostics/balcony-window/acceptance.json`; the earlier full runtime capture belongs to its recorded prior bundle hash. Visual review confirms the catch/tab, lower lip, panel edge and exposed magnet are present. Generic settings-form Apply remains unverified; the direct keys are tested. This resolves the zoom/occlusion issue; fabrication geometry remains conditional on actual supplier sections.

## Labelled attachment and removal revision · 30 November 2026

**Goal and evidence:** Will needs to identify parts, understand their interfaces and see a physically possible removal sequence. Existing close views have no attached part keys, and Handling jumps from release directly inward. The original 10 mm shoe lip needs more lift than the head flange permits. Opening dimensions are measured; hardware profiles are proposed. Apply the [shared design filter](/home/will/docs/howtos/alan-cooper-design-filter.md).

**Proposed interface:** two head retainers, two padded lower shoes, a common 10 mm finished edge cap, 6 mm lip capture, 8 mm lift and 10 mm available head space. Use an open-underneath head service profile with fixed hardware above Z1085, pivots at Z1095 and two-sided receivers on each insert. The released cams clear the raised receiver; both pressure and suction act through the receiver, not a fixed downstand obstructing the screen path. Rain gets slim edge caps/ties with a 6 mm sheet; the future solar rim presents the same bearing/contact surfaces. The cassette's material/support and hardware load capacities still need supplier confirmation. No condo approval task is introduced.

```text
HEAD / C3                                  P = PROPOSED
      B pivot/base ─ A hand-turn tab
                         C common edge cap
┌────────────────────────────────────────────────────────┐
│ HEAD: A tab · B fixed pivot/base · C common cap          │
│ P: 10 mm cap; 6 mm capture; lift 8; remaining gap 2 mm   │
│ 2 LIFT: clear the lips before moving inward             │
│ 5 NEXT STEP · 7 LABELS · hold 0 CUTAWAY                   │
└────────────────────────────────────────────────────────┘
```

```mermaid
flowchart LR
 A[Fitted and locked] -->|5| B[Release both retainers]
 B -->|5| C[Lift 8 mm clear of 6 mm lips]
 C -->|5| D[Bring supported insert inward]
 D -->|5| E[Return and lower into shoes]
 E -->|5| A
 S[Solar: isolate and disconnect unloaded PV branch first] --> B
```

**Interaction:** readable camera-facing legends name the keyed on-part callouts and distinguish P dimensions from measured opening sizes. Keep annotations readable during zoom/orbit. 5 advances five explicit states; movements interpolate with time, lift before withdrawal, and return inward displacement before lowering. The fitted position is recoverable. Exploded display and removal steps are mutually exclusive. Screen handling first requires the inner insert removed, then releases four own locks, tilts the top inward 150 mm and lifts 18 mm; rain/solar handling leaves the screen supports fixed. Electrical isolation is illustrative and must never imply that an illuminated PV module is dead.

**Acceptance:** verify two retainer locations, matching rain/PV bearing faces, 100 mm installed envelope, 8 mm lift clearance under the head and over the lip, movement ordering and reseating, selected-carrier scope, independent screen retention, labels at different zoom/orbit positions, and actual native captures of every step. The labelled mounting specification and scaled section diagrams must agree with the geometry. Installer returns actual section/hardware details and a revised itemized quote; proposed targets are not an order-to-cut list.

- [x] Implement labelled close views, ordered removal poses and common mounting details.
- [x] Verify geometry, exported scripts, six native scenarios plus five keyboard-step captures, and rebuilt 40-page brief. Inspected new pages 12–15 for boundaries and section-label overlap.

### Screen clearance and current attachment detail

Current nominal screen carrier height is **1058 mm**, with a proposed **2 mm head gap** inside the 1060 mm opening between perimeter faces. Clear mesh face is 398.333… × 1018 mm. The screen lies at Y5–25 behind the outward stops, and pivots about its inner lower corner after all four of its own locks release and the inner insert is removed. Two upper and two lower cams retain the screen independently of neighbour magnets. Lower cams swing below the Z25 bearing datum; their thumb turns are accessible from the inward sill service bay. Its top moves 150 mm inward (about 8.15°), then the carrier lifts 18 mm to clear the inner insert shoes before withdrawal. Return reaches the screen seating plane while tilted/raised, lowers, then rotates back and locks. This differs from the rain/solar insert's straight 8 mm lift. No individual physical feature is enlarged for explanation.

The native legends use A tab, B fixed base/pivot, C common cap/rim, D padded bearing, E retaining lip, F neighbour magnet, G edge seal and J PV laminate. On-part keys track moving parts; the screen and insert dimension witnesses retain true physical lengths. The PV cutaway distinguishes the 2 mm laminate from the assumed complete support stack. The shared interface and quotation schedule are in the [physical mounting specification](2026-11-09-condo-639-balcony-screen-frame.md#current-shared-mounting-specification).

### Current revision evidence

[Acceptance and build hashes](../diagnostics/balcony-window/acceptance.json) cover 171 physical parts and six native scenarios, plus the five keyboard-step captures. Earlier overview/close captures retain their own archived acceptance hashes. The actual exported Forth passes ordered lift/withdraw/return, screen tilt/lift/return, key debounce, zoom/orbit and stability checks.

![Native labelled head attachment](../diagnostics/balcony-window/labelled-head.png)

![Native lower lip and lifted insert](../diagnostics/balcony-window/labelled-sill-lift.png)

![Native screen removal](../diagnostics/balcony-window/screen-removal.png)

### Flickering label fix · 30 November

Will's native screenshot shows diagonal breakup where the world-space equipment labels overlap. The cropped-atlas aspect ratios make their boards taller than the previous fixed baseline spacing; the control labels overlap too. Goal: readable, stable labels while zooming and orbiting. Apply the shared design filter's visual communication and context checks: preserve the existing controls, lay out rows from their actual quad heights with a gap, and stop part-key leaders before their cards. This changes annotation layout only. Acceptance: reject intersecting coplanar world-label bounds, rerun the exported script/geometry checks and inspect native oblique/zoomed views.

Native validation also exposed an unbounded projection of hidden/behind-camera part keys during startup. Hidden keys now park at the camera annotation plane; visible keys are clipped to that plane's bounds. The room envelope includes the permitted far zoom/orbit so the annotation actors remain valid. Latch shafts end inside their thumb handles rather than flush with visible handle faces. These corrections are level content; no engine changes.

- [x] Actual text-quad bounds and visible handle faces pass overlap checks.
- [x] Exported-script checks pass, including bounded annotations across three configurations/eight views.
- [x] Three native oblique/close scenarios pass; twelve successive review frames contain the rendered scene. Equipment labels, header/control rows and latch handle inspected visually. Current evidence/hashes: [flicker fix acceptance](../diagnostics/balcony-window/label-acceptance.json).

### Review before commit · 2026‑12‑15

The labelled mounting, ordered removal and flicker fix above were finished on 30 November and left uncommitted. They were reviewed and committed on 2026‑12‑15 with the bundle that was tested then (`8341145ad0480300…`, the hash in the acceptance record).

| Check, all in containers | Result |
|---|---|
| `verify.py` on the working tree and on a copy without `build/` | PASS: 171 parts, 16 geometry checks and the exported script |
| Full rebuild from source in a throwaway copy | PASS: every mesh, the script and the label textures are identical. The level differs only in the standard settings added since: Show framerate defaults to on, and Mipmapping is new |
| Committed bundle on the engine built 2026‑12‑15, rain mode, inside view and carrier detail | PASS: both render, no script, assertion or memory error |
| Mounting sections and both sets of drawings regenerated | PASS: identical files |

**Fixed:** `verify.py` stopped in a fresh checkout because nothing created its ignored `build/script-vm` folder.

**Not checked again:** the keyboard removal steps on the current engine. Their native run (`sequence-acceptance.json`) is from a bundle before the flicker fix; the exported-script check covers the same order on this one. The brief's PDF was not rebuilt.

**Open:** the committed bundle predates Mipmapping; the next `task balcony:build` adds it.
