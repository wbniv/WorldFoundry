from shots import *
V=R+'variants/two.iff';D={'Time of day':2,'Camera drift':1,'Metal':2}
go([(f'two-{k}','',V,[(str(i),t,{**D,**v}) for i,t in enumerate(('10:06:07.5','10:06:15.0','10:06:22.5','10:06:52.5'))]) for k,v in {'flat':{},'brushed':{'Rings':6}}.items()])
