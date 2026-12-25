from shots import *
J=[(f"{t.replace(':','').replace('.','')}-{n}",t,{'Time of day':d}) for t in ('10:08:00.0','10:09:00.0','10:10:00.0','10:11:00.0') for n,d in (('day',2),('night',4))]+[('local','22:05:00.0',{})]
go([('old',*OLD,J),('rep',*OLD,J),('new',*NEW,J)])
for n,_,_ in J:
    diff('old-'+n,'rep-'+n);diff('old-'+n,'new-'+n)
