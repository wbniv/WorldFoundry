"""Render a catalogue snapshot without opening the repo or any game assets."""
import argparse
from html import escape
import json
from pathlib import Path

COLUMNS = ['Level', 'Manifest', 'MiB', 'Actors', 'Models', 'Triangles', 'Lit', 'Prelit',
           'Bends', 'Features', 'Shaders', 'PERM', 'Room', 'Phong', 'Geometry']
GUIDE = ('Each row represents a level ID. Screensaver variants have separate IDs. '
         'A dash means unavailable or unspecified. Sizes refer to standalone files. '
         'Actors come from source. PERM and Room show configured atlas dimensions in pixels. '
         'Geometry totals include hidden and duplicate packed models, so they can exceed a frame’s workload. '
         'Bends are shared edges with two lit faces in one material slot meeting at 3° to 75°. '
         'They are clues for review. Phong priorities are proposed review tasks, with A before B.')


def atlas(source, prefix):
    flags = source.get('atlas', {})
    w, h = (flags.get(prefix+'PAGE'+axis) for axis in 'XY')
    return f'{w}×{h}' if w and h else None


def values(row):
    source, packed, note = (row[k] or {} for k in ('source', 'packed', 'phong'))
    return [row['title'], ', '.join(row['manifests']),
            round(packed['bytes']/1048576, 3) if packed else None, source.get('actors'),
            len(packed['models']) if packed else None,
            *(packed.get(k) for k in ('triangles', 'lit', 'prelit', 'bends')),
            ', '.join(packed.get('features', [])), ', '.join(packed.get('shaders', [])),
            atlas(source, 'PERM'), atlas(source, ''), note.get('priority'), note.get('geometry')]


def display(value):
    return '—' if value is None or value == '' else str(value)


def markdown(rows):
    def line(items):
        return '| ' + ' | '.join(escape(display(x)).replace('|', r'\|').replace('\n', ' ') for x in items) + ' |'
    yield '# World Foundry level catalogue\n'
    yield GUIDE+'\n'
    yield line(['ID', *COLUMNS, 'Review'])
    yield line(['---'] * (len(COLUMNS)+2))
    for r in rows:
        yield line([r['id'], *values(r), (r['phong'] or {}).get('task')])


def details(row):
    source, packed, note = (row[k] or {} for k in ('source', 'packed', 'phong'))
    if note:
        yield '<p><b>Phong review</b> · ' + escape(note['task']) + '</p>'
    if source:
        yield '<p><b>Source</b> · wflevels/' + escape(source['folder']) + '/ · ' + escape(', '.join(source['files'])) + '</p>'
        if source['controls'] is not None:
            yield '<p><b>Settings</b> · ' + escape(', '.join(source['controls'])) + '</p>'
    if not packed:
        yield '<p>No packed standalone file in this snapshot.</p>'
        return
    yield f"""<p><b>{escape(packed['file'])}</b> · {escape(packed['origin'])} · {packed['bytes']:,} bytes
    · {packed['vertices']:,} vertices · {packed['textured_slots']:,} of {packed['slots']:,} material slots textured</p>
    <small>SHA-256 {escape(packed['sha256'])}</small>
    <table><tr><th>Model</th><th>Vertices</th><th>Lit</th><th>Prelit</th><th>Bends</th><th>Features</th><th>Shaders</th></tr>"""
    for m in sorted(packed['models'], key=lambda m: -m['bends']):
        yield '<tr>'+''.join('<td>'+escape(display(v))+'</td>' for v in
            [m['name'], m['vertices'], m['lit'], m['prelit'], m['bends'],
             ', '.join(m['features']), ', '.join(m['shaders'])])+'</tr>'
    yield '</table>'


def html(rows):
    yield '''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Level catalogue · World Foundry</title>
<style>
body{margin:0;background:#faf8f1;color:#153438;font:15px/1.5 system-ui}
header{background:#143d40;color:white;padding:24px 3vw}h1{font:2.5em Georgia;margin:0}
p{max-width:100ch}nav{padding:14px 3vw;display:flex;gap:10px;flex-wrap:wrap;align-items:center}
input,select,button{font:inherit;color:inherit;background:white;border:1px solid #acc5bb;border-radius:5px;padding:6px}
button,select,summary{cursor:pointer}button{font-weight:650}output{font-weight:bold}
main{overflow:auto;max-height:70vh}table{border-spacing:0;width:100%;font-size:14px;font-variant-numeric:tabular-nums}
th,td{padding:8px 10px;text-align:left;vertical-align:top;border-bottom:1px solid #d4ddd8}
thead th{position:sticky;top:0;background:#dbe8df;z-index:2;white-space:nowrap}
th[aria-sort=ascending] button:after{content:" ↑"}th[aria-sort=descending] button:after{content:" ↓"}th button{background:none;border:0;padding:0}td:first-child{min-width:185px;background:#f1f3eb;position:sticky;left:0}
thead th:first-child{left:0;z-index:3}td:last-child{min-width:185px}tr:hover td{background:#e6efea}
small{display:block;overflow-wrap:anywhere;color:#486262}td.num{text-align:right}tbody>tr>td:nth-child(14){font-weight:bold;color:#016454}
article{padding:0 3vw 24px}article div{overflow:auto;max-height:50vh}article:empty{display:none}
@media print{@page{size:A3 landscape;margin:10mm}nav,header p{display:none}main,article div{overflow:visible;max-height:none}
th,td,td:first-child,td:last-child,thead th{position:static;min-width:0;font-size:8pt;white-space:normal;overflow-wrap:anywhere;padding:2px}
tr{break-inside:avoid}table{table-layout:fixed}button{padding:0;border:none;text-align:left}thead th:first-child{width:14%}thead th:last-child{width:15%}thead th:nth-child(2){width:8%}thead th:nth-child(10){width:8%}thead th:nth-child(11){width:8%}header{padding:0;color:black}}
</style><header><h1>World Foundry · Level catalogue</h1>
<p>Search levels, model names, settings or shader codes. Select a column to sort and a level to inspect its models.</p></header>
<nav><input id="search" aria-label="Search" placeholder="Search the catalogue">'''
    for key, label, choices in [('group', 'All manifests', sorted({g for r in rows for g in r['manifests']})),
                                ('rank', 'All Phong priorities', ['A','B','Hold','Control']),
                                ('build', 'All builds', ['Packed','Missing'])]:
        yield f'<select id="{key}" aria-label="{label}"><option value="">{label}</option>'
        yield ''.join('<option>'+escape(x)+'</option>' for x in choices)+'</select>'
    yield '<button id="reset">Reset</button><button onclick="print()">Print / PDF</button><output></output></nav>'
    yield '<article id="detail"></article><main><table><thead><tr>'
    yield ''.join('<th><button>'+name+'</button></th>' for name in COLUMNS)+'</tr></thead><tbody>'
    for r in rows:
        cells = values(r)
        yield '<tr><td><button>'+escape(cells[0])+'</button><small>'+escape(r['id'])+'</small>'
        yield '<template><h2>'+escape(cells[0])+'</h2><div>'
        yield from details(r)
        yield '</div></template></td>'
        for cell in cells[1:]:
            attr = ' class="num"' if isinstance(cell, (float, int)) else ''
            yield '<td'+attr+'>'+escape(display(cell))+'</td>'
        yield '</tr>'
    yield '</tbody></table></main><footer style="padding:0 3vw"><p>'+escape(GUIDE)+'</p></footer>'
    yield '''<script>
const byId=id=>document.getElementById(id), body=document.querySelector('tbody'), rows=[...body.rows];
const filters=['search','group','rank','build'].map(byId), panel=byId('detail');
function closePanel(){panel.textContent=''}
for(const row of rows){
 const tpl=row.querySelector('template');
 row.words=(row.textContent+' '+tpl.content.textContent).toLowerCase();
 row.querySelector('button').onclick=()=>{
   closePanel();const close=document.createElement('button');close.textContent='Close details';close.onclick=closePanel;
   panel.append(close,tpl.content.cloneNode(true));panel.scrollIntoView({block:'start'});
 };
}
function apply(){
 closePanel();const [query,group,rank,build]=filters.map(x=>x.value);let count=0;
 for(const row of rows){
  const c=row.cells;
  row.hidden=!row.words.includes(query.trim().toLowerCase()) ||
   (!!group && !c[1].textContent.split(', ').includes(group)) ||
   (!!rank && rank!==c[13].textContent) ||
   (!!build && build!==(c[2].textContent==='—'?'Missing':'Packed'));
  if(!row.hidden)count++;
 }
 document.querySelector('output').textContent=count+' of '+rows.length;
}
filters.forEach(x=>x.oninput=apply);byId('reset').onclick=()=>{filters.forEach(x=>x.value='');apply()};
let column=-1,dir=1;
const collator=new Intl.Collator('en',{numeric:true});
document.querySelectorAll('thead button').forEach((btn,i)=>btn.onclick=()=>{
 dir=column===i?-dir:1;column=i;
 const val=r=>r.cells[i].textContent;
 rows.sort((a,b)=>{
  const x=val(a),y=val(b);
  if(x==='—'||y==='—')return (x==='—')-(y==='—');
  return dir*(a.cells[i].classList.contains('num')?Number(x)-Number(y):collator.compare(x,y));
 });
 body.append(...rows);document.querySelector('main').scrollTop=0;
 document.querySelectorAll('thead th').forEach(t=>t.removeAttribute('aria-sort'));
 btn.parentNode.setAttribute('aria-sort',dir===1?'ascending':'descending');
});
apply();
</script></html>'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    data = json.loads(args.snapshot.read_text())
    if data.get('schema') != 1:
        parser.error('Expected catalogue schema 1')
    renderer = {'.html': html, '.md': markdown}.get(args.output.suffix)
    if not renderer:
        parser.error('Choose .html or .md output')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text('\n'.join(renderer(data['levels']))+'\n')
    print(args.output)


if __name__ == '__main__':
    main()
