add_library(wf_dream SHARED
    "${CMAKE_SOURCE_DIR}/android/screensaver/src/main/cpp/dream_host.cc"
    "${CMAKE_SOURCE_DIR}/android/screensaver/src/main/cpp/planted_bridge.cc")
target_link_libraries(wf_dream PRIVATE wfengine)
# NDK r26 defaults to 4 KiB LOAD segments; support 16 KiB page-size devices.
target_link_options(wf_dream PRIVATE
    "-Wl,-z,max-page-size=16384"
    "-Wl,-z,common-page-size=16384")
# Export only the JNI entry points the Java side calls (scripts/android_exports.py). Without
# this the library exported 3,961 symbols: the C++ runtime, zForth, the Rust core and every
# HAL call. scripts/release-gate.py (exports) checks the built library against the same list
# and against the native methods the Java sources declare.
set(WF_DREAM_EXPORT_MAP "${CMAKE_CURRENT_BINARY_DIR}/generated/wf_dream.exports.map")
file(MAKE_DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}/generated")
execute_process(
    COMMAND python3 "${CMAKE_SOURCE_DIR}/scripts/android_exports.py" --version-script wf_dream
    OUTPUT_FILE "${WF_DREAM_EXPORT_MAP}" RESULT_VARIABLE _wf_dream_export_map_rc)
if(NOT _wf_dream_export_map_rc EQUAL 0)
    message(FATAL_ERROR "scripts/android_exports.py --version-script wf_dream failed")
endif()
target_link_options(wf_dream PRIVATE "-Wl,--version-script=${WF_DREAM_EXPORT_MAP}" "-Wl,--undefined-version")
set_property(TARGET wf_dream APPEND PROPERTY LINK_DEPENDS "${WF_DREAM_EXPORT_MAP}")
# runtime_properties.hpp, for the Planted Tank launch-override adapter in dream_host.cc.
target_include_directories(wf_dream PRIVATE "${CMAKE_SOURCE_DIR}/engine")
target_compile_options(wf_dream PRIVATE
    -fpermissive -w -fno-rtti
    "-D__GAME__=\"wf_dream\""
    "-DERR_DEBUG(x)=")
