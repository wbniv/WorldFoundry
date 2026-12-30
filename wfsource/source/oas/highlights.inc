@* How the METL materials of a level take the light (docs/howto/shaders.md, "Use the runtime lights in your level").
@* Put a Metal sheet before it: one to four rows that pick a shader, for the groups of parts 0 to 3 in that order, under
@* any names. Define DEFAULT_REFLECTIONS to start with another value, or NO_RELIEF where the parts have no relief pictures.
@ifndef(DEFAULT_REFLECTIONS)(@define DEFAULT_REFLECTIONS 0)
	PROPERTY_SHEET_HEADER(Highlights,1)
	TYPEENTRYINT32(Highlight strength,,0,200,100,"",SHOW_AS_SLIDER|SHOW_AS_LIVE,"Per cent (needs Blinn-Phong, GGX or Brushed)",stepUp=>5)
	TYPEENTRYINT32(Highlight size,,5,100,35,"",SHOW_AS_SLIDER|SHOW_AS_LIVE,"Small is polished, large is satin (needs Blinn-Phong, GGX or Brushed)",stepUp=>5)
	TYPEENTRYINT32(Brushed stretch,,0,100,70,"",SHOW_AS_SLIDER|SHOW_AS_LIVE,"How far a highlight spreads across the grain (needs Brushed)",stepUp=>5)
	TYPEENTRYINT32(Grain,,0,1,0,"As made|Crossways",SHOW_AS_DROPMENU|SHOW_AS_LIVE,"As made runs along the rings and round the wheels (needs Brushed)")
	TYPEENTRYINT32(Metal colour,,0,100,70,"",SHOW_AS_SLIDER|SHOW_AS_LIVE,"How much a highlight takes the colour of the metal (needs Blinn-Phong, GGX or Brushed)",stepUp=>5)
	TYPEENTRYINT32(Steady small parts,,0,1,1,"",SHOW_AS_CHECKBOX|SHOW_AS_LIVE,"Keeps small highlights from flickering (needs Blinn-Phong, GGX or Brushed)")
@ifndef(NO_RELIEF)(	TYPEENTRYINT32(Relief,,0,100,0,"",SHOW_AS_SLIDER|SHOW_AS_LIVE,"Raised and cut parts catch the light: per cent (needs Blinn-Phong, GGX or Brushed)",stepUp=>5))
	TYPEENTRYINT32(Reflections,,0,100,DEFAULT_REFLECTIONS,"",SHOW_AS_SLIDER|SHOW_AS_LIVE,"The lamps mirrored as wide soft pools: per cent (needs Blinn-Phong, GGX or Brushed)",stepUp=>5)
	TYPEENTRYINT32(Cel bands,,2,8,3,"",SHOW_AS_SLIDER|SHOW_AS_LIVE,"Steps of light (needs Cel)")
	TYPEENTRYINT32(Watercolor wash,,0,100,100,"",SHOW_AS_SLIDER|SHOW_AS_LIVE,"Per cent (needs Watercolor)",stepUp=>5)
	PROPERTY_SHEET_FOOTER
