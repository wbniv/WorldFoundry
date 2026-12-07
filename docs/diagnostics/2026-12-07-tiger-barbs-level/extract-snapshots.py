from pathlib import Path
import base64,collections,json,re,sys
log=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
rows=collections.defaultdict(dict);counts={};errors=[]
for line in log.read_text(errors='replace').splitlines():
 if 'TigerBarbsSnapshot' not in line:continue
 m=re.search(r'TigerBarbsSnapshot:\s+([a-z0-9-]+)\s+(\d+)/(\d+)\s+([A-Za-z0-9+/=]+)$',line)
 if not m:errors.append(line[:300]);continue
 label,idx,count,piece=m.group(1),int(m.group(2)),int(m.group(3)),m.group(4)
 if label in counts and counts[label]!=count:raise ValueError('conflicting part counts: '+label)
 counts[label]=count
 if idx in rows[label]:raise ValueError('duplicate part: '+label)
 rows[label][idx]=piece
summary={}
for label,parts in sorted(rows.items()):
 count=counts[label];missing=sorted(set(range(count))-set(parts));summary[label]={'parts':len(parts),'expected':count,'missing':missing}
 if not missing:
  data=base64.b64decode(''.join(parts[i] for i in range(count)),validate=True);(out/(label+'.jpg')).write_bytes(data);summary[label]['bytes']=len(data)
(out/'summary.json').write_text(json.dumps({'snapshots':summary,'errors':errors},indent=2)+'\n')
print(json.dumps({'snapshots':summary,'errors':errors},indent=2))
