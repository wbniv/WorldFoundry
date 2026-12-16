# wf_add_loading_assets(<target> <dir>): put a level loading screen's files into an Apple
# app bundle: <dir>/levels.manifest in Resources and <dir>/*.png in Resources/loading.
# The macOS and iOS hosts read them through NSBundle before the engine opens a level.
#
# CMake files *.manifest under "Windows manifest", and its Ninja and Makefile generators
# copy only headers and unclassified sources into a bundle, so MACOSX_PACKAGE_LOCATION
# alone left levels.manifest out of wf_game.app without an error (Codemagic build 55,
# 2026-12-15: "loading-ui: shown ... art=no"). HEADER_FILE_ONLY puts it back in a class
# that is copied. The Xcode generator (iOS) copies it as it is.
# Guard: tests/test_apple_loading_assets.py.
function(wf_add_loading_assets target dir)
    set(manifest "${dir}/levels.manifest")
    if(NOT EXISTS "${manifest}")
        message(FATAL_ERROR "WF_LOADING_ASSETS_DIR needs levels.manifest")
    endif()
    file(GLOB images CONFIGURE_DEPENDS "${dir}/*.png")
    target_sources(${target} PRIVATE "${manifest}" ${images})
    set_source_files_properties("${manifest}" PROPERTIES MACOSX_PACKAGE_LOCATION Resources)
    if(NOT CMAKE_GENERATOR STREQUAL "Xcode")
        set_source_files_properties("${manifest}" PROPERTIES HEADER_FILE_ONLY TRUE)
    endif()
    if(images)
        set_source_files_properties(${images} PROPERTIES MACOSX_PACKAGE_LOCATION Resources/loading)
    endif()
endfunction()
