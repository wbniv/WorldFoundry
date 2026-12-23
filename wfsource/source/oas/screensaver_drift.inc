@* Optional framing for any level. Append after the existing sheets to keep field IDs stable.
    PROPERTY_SHEET_HEADER(Screensaver,1)
    TYPEENTRYINT32(Screen drift,,0,3,3,"Off|Pan|Zoom|Pan + zoom",SHOW_AS_RADIOBUTTONS|SHOW_AS_LIVE,"Move the frame while keeping the camera eye fixed")
    TYPEENTRYINT32(Drift amount,,0,100,80,"",SHOW_AS_SLIDER|SHOW_AS_LIVE,"Percent of the maximum movement and crop. Zero restores the original view")
    TYPEENTRYINT32(Drift speed,,25,200,100,"",SHOW_AS_SLIDER|SHOW_AS_LIVE,"Percent of normal framing speed. The clock keeps real time")
    PROPERTY_SHEET_FOOTER
