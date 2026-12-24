@ifndef(DEFAULT_SKIP_UNREACHABLE)(@define DEFAULT_SKIP_UNREACHABLE 0)
    PROPERTY_SHEET_HEADER(Rendering,0)
    TYPEENTRYINT32(Skip unreachable lights,,0,1,DEFAULT_SKIP_UNREACHABLE,"",SHOW_AS_CHECKBOX|SHOW_AS_LIVE,"Use simpler GL shading where no local lights can reach the surface")
@ifdef(DEFAULT_SPECIALIZE_VERTEX_LIGHTING)(    TYPEENTRYINT32(Specialize vertex lighting,,0,1,DEFAULT_SPECIALIZE_VERTEX_LIGHTING,"",SHOW_AS_CHECKBOX|SHOW_AS_LIVE,"Use a dedicated GL shader for interpolated lighting"))
@ifdef(DEFAULT_FILTER_FIXTURES)(    TYPEENTRYINT32(Filter lights per draw,,0,1,DEFAULT_FILTER_FIXTURES,"",SHOW_AS_CHECKBOX|SHOW_AS_LIVE,"Limit each GL draw to secondary lights that can reach its meshes"))
@ifdef(BEECH_WINTER_GROUND)(    TYPEENTRYINT32(Adaptive winter ground,,0,1,1,"",SHOW_AS_CHECKBOX|SHOW_AS_LIVE,"Divide the snow into smaller meshes around the lantern"))
    PROPERTY_SHEET_FOOTER
