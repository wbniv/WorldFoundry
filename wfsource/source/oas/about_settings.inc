@*============================================================================
@* about_settings.inc: the read-only About sheet of a level's settings
@*============================================================================
@*
@* A holder that has an About sheet ends with
@*	@include about_settings.inc
@* after global_settings.inc and just before TYPEFOOTER, so the sheet is last and no field id moves.
@* The field holds nothing: the level's name, version and a small picture are in its 'ABUT' chunk
@* (scripts/about_art.py), and the forms draw them (engine/about_card.h, Control::About). It is never
@* SHOW_AS_LIVE, so it is read-only everywhere. Help strings must not contain commas.
@* docs/plans/2026-12-12-gompa-about-sheet.md.
@*============================================================================

	PROPERTY_SHEET_HEADER(About,0)
@*	--------------------------------
	TYPEENTRYINT32(About,,0,0,0,"",SHOW_AS_ABOUT,"The name and version of this level and a small picture of its concept art")
	PROPERTY_SHEET_FOOTER
