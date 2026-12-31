"""Test-only edits both versions share: fixed view and light, no fill, no shared colour variants."""
p='wflevels/mondriaan_cuckoo_village/generate.py';t=open(p).read()
a='    **{"Editor Label": "Pier Boogie"},\n'
assert t.count(a)==1
t=t.replace(a,'    **{"Editor Label": "Pier Boogie", "Camera motion": "Still", "Hemisphere fill": 0, "Time of day": "Day"},\n')
i=t.index('direct["wf_Script"] = share_colors(');j=t.index('\n)\n',i)+3
t=t[:i]+'direct["wf_Script"] = director.script(indices, fields)\n'+t[j:]
t=t.replace('from model_colors import share_colors  # noqa: E402\n','')
open(p,'w').write(t)
