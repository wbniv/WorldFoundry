"""Render the illustrated Markdown plan for local review. Requires Python Markdown."""
from pathlib import Path
import re
import tempfile

import markdown

art = Path(__file__).resolve().parent
plan = art.with_suffix('.md')
body = markdown.markdown(plan.read_text(), extensions=['tables', 'fenced_code', 'toc'])


def local_file(match):
    attribute, value = match.groups()
    return f'{attribute}="{(plan.parent / value).resolve().as_uri()}"'


# Keep in-document navigation local to the temporary HTML file.
body = re.sub(r'(src|href)="(?!#|\w+:)([^"]+)"', local_file, body)
site = (plan.parents[1] / 'release-2').as_uri()
markup = '''<!doctype html>
<html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>World Foundry 2.0 · Card artwork</title>
<link rel="stylesheet" href="SITE/style.css">
<style>
main {width:min(94%,1160px);margin:40px auto 100px}
h1 {font-size:clamp(40px,6vw,84px);line-height:1.12;letter-spacing:0}
h2 {margin-top:48px;padding-top:18px;border-top:3px solid var(--red)}
h3 {margin-top:32px;color:var(--bright);font-size:34px}
p,li {max-width:84ch}
a {color:var(--bright);text-decoration:underline;text-underline-offset:3px}
a[id],h3 {scroll-margin-top:24px}
table {width:100%;margin:18px 0;border-spacing:0;table-layout:fixed}
th,td {background:var(--panel);padding:14px;vertical-align:middle;text-align:left;border:1px solid var(--line)}
th {font-size:14px;color:var(--muted);letter-spacing:.05em}
td {color:var(--muted)}
td strong {color:var(--ink)}
td strong:first-child {display:inline-block;font-size:21px;margin-bottom:6px}
td img {display:block;width:100%;max-height:345px;object-fit:contain}
td img[width="138"] {height:310px}
td img[width="394"] {height:clamp(165px,22vw,287px);margin-bottom:10px}
td img+br {display:none}
img {max-width:100%;cursor:zoom-in}
td:empty {background:none}
pre {white-space:pre-wrap;overflow-wrap:anywhere;padding:16px;background:var(--panel)}
code {overflow-wrap:anywhere}
dialog {padding:0;width:min(96vw,1460px);max-width:96vw;max-height:96vh}
dialog img {clip-path:none;margin:0;max-height:76vh;object-fit:contain;cursor:zoom-out}
dialog form {display:flex;gap:16px;align-items:center;padding:12px}
dialog span {flex:1}
dialog button {position:static;padding:10px;color:var(--ink);background:var(--panel);border:1px solid var(--line);cursor:pointer}
@media(max-width:740px){
  main {margin-top:24px}
  table,tbody,tr,td {display:block;width:100%}
  td:empty {display:none}
  tr {margin-bottom:12px}
  thead {display:none}
  td:has(img[width="402"])::before {content:attr(data-name);display:block;margin-bottom:8px}
  td img[width="394"] {height:auto}
  dialog span {font-size:13px}
}
</style>
<main>BODY</main>
<dialog aria-label="Enlarged artwork">
<img alt="">
<form method="dialog"><span></span><button>Close</button></form>
</dialog>
<script>
// The single-column layout hides table headers, so anchor the section itself.
document.querySelectorAll('th a[id]').forEach(link=>{
  const heading=link.closest('table').previousElementSibling;
  heading.id=link.id;
  link.remove();
});
const dialog=document.querySelector('dialog');
const large=dialog.querySelector('img');
const images=Array.from(document.querySelectorAll('main img'));
function show(i) {
  const pic=images[i];
  large.src=pic.src;
  large.alt=pic.alt;
  dialog.querySelector('span').textContent=pic.alt;
  if(!dialog.open) dialog.showModal();
}
images.forEach((pic,i)=>{
  const cell=pic.closest('td');
  if(cell) cell.dataset.name=cell.closest('table').rows[0].cells[cell.cellIndex].textContent;
  pic.tabIndex=0;
  pic.setAttribute('role','button');
  pic.setAttribute('aria-label','Enlarge '+pic.alt);
  pic.onclick=()=>show(i);
  pic.onkeydown=e=>{
    if(e.key==='Enter'||e.key===' '){e.preventDefault();show(i)}
  };
});
large.onclick=()=>dialog.close();
</script>
</html>'''.replace('SITE/', site+'/').replace('BODY', body)

with tempfile.NamedTemporaryFile(mode='w', prefix='world-foundry-art-', suffix='.html',
                                 encoding='utf-8', delete=False) as output:
    output.write(markup)
    print(output.name)
