@ifndef(DEFAULT_SKIP_UNREACHABLE)(@define DEFAULT_SKIP_UNREACHABLE 0)
    PROPERTY_SHEET_HEADER(Rendering,0)
    TYPEENTRYINT32(Skip unreachable lights,,0,1,DEFAULT_SKIP_UNREACHABLE,"",SHOW_AS_CHECKBOX|SHOW_AS_LIVE,"Use simpler GL shading where no local lights can reach the surface")
@ifdef(BEECH_WINTER_GROUND)(    TYPEENTRYINT32(Adaptive winter ground,,0,1,1,"",SHOW_AS_CHECKBOX|SHOW_AS_LIVE,"Divide the snow into smaller meshes around the lantern"))
    PROPERTY_SHEET_FOOTER
