"""Draw one of the six mesh carriers at the existing elevation's example proportions."""
from pathlib import Path

# Same example as the established elevation: 25 mm perimeter face, 20 mm sash edges.
# Physical rebates/engagement and manufacturing clearance still require shop sections.
opening_w,opening_h,face,edge=2680,1110,25,20
w=(opening_w-2*face)/6
h=opening_h-2*face
k=0.18
pw,ph,se=w*k,h*k,edge*k
y=78
s=['''<svg id="weather-sheet-loading" xmlns="http://www.w3.org/2000/svg" width="1200" height="365" viewBox="0 0 1200 365"><defs><pattern id="weather-petmesh" width="5" height="5" patternUnits="userSpaceOnUse"><path d="M0 0H5M0 0V5" stroke="#8a9b99" stroke-width=".55"/></pattern><marker id="weather-slide-arrow" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0L7 3.5L0 7" fill="none" stroke="#0057b8" stroke-width="1.4"/></marker></defs><style>#weather-sheet-loading text{font:18px sans-serif;fill:#172b38}#weather-sheet-loading .head{font-weight:bold;font-size:22px}#weather-sheet-loading .step{font-weight:bold;font-size:19px}#weather-sheet-loading .dim{font-size:16px;fill:#536975}#weather-sheet-loading .guide{fill:none;stroke:#536975;stroke-width:1}#weather-sheet-loading .move{fill:none;stroke:#0057b8;stroke-width:3;marker-end:url(#weather-slide-arrow)}</style><rect width="1200" height="365" fill="#f4f7f6"/><text x="24" y="28" class="head">Same mesh carrier · removable weather sheet · mesh stays fitted</text><text x="24" y="52">ONE of the SIX mesh carriers: tall and narrow, shown at the existing elevation’s example proportions.</text>''']
def carrier(x,weather=False):
    s.append(f'<rect x="{x}" y="{y}" width="{pw:.3f}" height="{ph:.3f}" fill="#171e22"/>')
    s.append(f'<rect x="{x+se:.3f}" y="{y+se:.3f}" width="{pw-2*se:.3f}" height="{ph-2*se:.3f}" fill="'+('#b7a98e' if weather else '#dfece9')+'"/>')
    s.append(f'<rect x="{x+se:.3f}" y="{y+se:.3f}" width="{pw-2*se:.3f}" height="{ph-2*se:.3f}" fill="url(#weather-petmesh)" opacity="'+('.45' if weather else '1')+'"/>')
for x in [150,535]:carrier(x)
carrier(960,True)
# Dimensions refer to the illustrative envelope only, not fabrication cuts.
s.append(f'<path d="M138 {y}H127V{y+ph:.3f}H138" class="guide"/><text x="101" y="{y+ph/2:.3f}" text-anchor="middle" transform="rotate(-90 101 {y+ph/2:.3f})" class="dim">≈ 1060 mm example</text>')
s.append(f'<path d="M150 {y+ph+9:.3f}V{y+ph+18:.3f}H{150+pw:.3f}V{y+ph+9:.3f}" class="guide"/><text x="{150+pw/2:.3f}" y="{y+ph+37:.3f}" text-anchor="middle" class="dim">≈ 438 mm</text>')
# A loose sheet remains portrait and the same size as the illustrated receiving pocket.
s.append(f'<path d="M{535+se:.3f} {y+se:.3f}H{535+pw-se:.3f}V{y+ph-se:.3f}H{535+se:.3f}" fill="none" stroke="#0057b8" stroke-width="1.4"/>')
s.append(f'<rect x="{535+pw+26:.3f}" y="{y+se:.3f}" width="{pw-2*se:.3f}" height="{ph-2*se:.3f}" fill="#b7a98e" fill-opacity=".8" stroke="#796846" stroke-width="1.1"/>')
s.append(f'<path d="M{535+pw+15:.3f} 179H{535+pw-9:.3f}" class="move"/>')
s.append(f'<rect x="958" y="{y}" width="6" height="{ph:.3f}" fill="#0057b8"/>')
s.append('<path d="M295 182H370" class="move"/><path d="M795 182H870" class="move"/>')
s.append('<text x="175" y="326" text-anchor="middle" class="step">1 · Mesh only</text><text x="624" y="326" text-anchor="middle" class="step">2 · Slide sheet into second groove</text><text x="1000" y="326" text-anchor="middle" class="step">3 · Retain and seal</text>')
s.append('<text x="24" y="352" class="dim">Example: 2680 × 1110 opening, 25 mm perimeter faces. Shop confirms actual rebates, cut sizes, loading edge and rain seals.</text></svg>')
p=Path(__file__).parent/'weather-sheet-in-mesh.svg'
p.write_text('\n'.join(s))
print(p)
