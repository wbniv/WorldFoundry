@* Shared growth controls. The measuring scene starts young and the pond starts mature.
    PROPERTY_SHEET_HEADER(Growth,1)
    TYPEENTRYINT32(Growth speed,,0,6,3,"Paused|0.25x|0.5x|1x|2x|4x|8x",SHOW_AS_SLIDER|SHOW_AS_LIVE,"Change growth rate without restarting the tree")
    TYPEENTRYINT32(Initial age,,0,120,DEFAULT_MAPLE_AGE,"",SHOW_AS_SLIDER|SHOW_AS_LIVE,"Changing this value seeks to a growth age in seconds")
    TYPEENTRYINT32(Seed,,0,65535,42,"",SHOW_AS_NUMBER|SHOW_AS_LIVE,"Choose the orientation and wind phase and restart growth")
    TYPEENTRYBOOLEAN(Random seed on entry,,0,SHOW_AS_CHECKBOX,"Choose a variation when entering the level")
    PROPERTY_SHEET_FOOTER
    PROPERTY_SHEET_HEADER(Tree,0)
    TYPEENTRYBOOLEAN(Wood,,1,SHOW_AS_CHECKBOX|SHOW_AS_LIVE,"Show trunk and branches")
    TYPEENTRYBOOLEAN(Leaves,,1,SHOW_AS_CHECKBOX|SHOW_AS_LIVE,"Show leaves outside winter")
    TYPEENTRYBOOLEAN(Early leaves,,1,SHOW_AS_CHECKBOX|SHOW_AS_LIVE,"Show the individual leaf pairs on the Garden tree")
    TYPEENTRYBOOLEAN(Tip leaves,,1,SHOW_AS_CHECKBOX|SHOW_AS_LIVE,"Show the main textured shoots at Garden branch tips")
    TYPEENTRYBOOLEAN(Leaf sprays,,1,SHOW_AS_CHECKBOX|SHOW_AS_LIVE,"Add extra textured shoots between leaves")
    TYPEENTRYINT32(Leaf cards,,0,1,0,"Square|Trimmed",SHOW_AS_RADIOBUTTONS|SHOW_AS_LIVE,"Trim transparent borders on Garden shoots without thinning the crown")
    TYPEENTRYINT32(Leaf colour,,0,3,2,"Summer|Spring|Autumn|Winter",SHOW_AS_RADIOBUTTONS|SHOW_AS_LIVE,"Preview a season without changing growth")
    TYPEENTRYBOOLEAN(Sway,,1,SHOW_AS_CHECKBOX|SHOW_AS_LIVE,"Let growing shoots move in a breeze")
    PROPERTY_SHEET_FOOTER
