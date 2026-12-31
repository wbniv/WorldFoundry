// Android app module — delegates native build to the repo-root CMakeLists.txt
// so Linux and Android share one build definition. AGP bundles the resulting
// libwf_game.so into the APK automatically.

plugins {
    id("com.android.application")
}

android {
    namespace = "org.worldfoundry.wf_game"
    compileSdk = 34
    ndkVersion = "26.2.11394342"

    // cd.iff is stored, never deflated: a backward AAsset seek in a deflated asset re-inflates
    // it from byte 0. See android/screensaver/build.gradle.kts and docs/level-building.md
    // "Load time on Android: bundle compression and level position".
    androidResources {
        noCompress += ".iff"
    }

    defaultConfig {
        applicationId = "org.worldfoundry.wf_game"
        minSdk        = 21
        targetSdk     = 34
        versionCode   = 7   // above 6: the Chromecast already holds an aquarium build with code 6 (2026-10-10)
        versionName   = "0.5"
        // Each game flavor can choose an orientation; the default follows the device.
        manifestPlaceholders["gameOrientation"] = "unspecified"

        ndk {
            // arm64 for phones and the Chromecast 4K, armeabi-v7a for the Chromecast HD: its SoC
            // (Amlogic S805X2) runs a 32-bit-only Android build (adb: ABIs armeabi-v7a,armeabi),
            // so an arm64-only APK cannot even be installed there (verified 2026-10-01).
            abiFilters += setOf("arm64-v8a", "armeabi-v7a")
        }
    }

    // One app per game, all from the same native library and Java glue
    // (docs/plans/2026-09-30-aquarium-chromecast.md). A flavor differs only in
    // its applicationId (so the apps install side by side), its assets/cd.iff
    // (src/<flavor>/assets/) and its launcher label, icons and TV banner
    // (src/<flavor>/res/ overriding src/main/res/). The native build config is
    // identical across flavors, so AGP configures and compiles CMake once per
    // build type and every flavor packages the same libwf_game.so.
    flavorDimensions += "game"
    productFlavors {
        create("snowgoons") {
            dimension = "game"
            // The original app: keeps the pre-flavor applicationId and label.
            // Since docs/plans/2026-10-01-split-cd-iff-one-app-per-game.md it
            // bundles the snowgoons-only cd.iff, so it boots snowgoons (the
            // multi-level desktop cd.iff booted SMB W1-1, its TOC level 0).
        }
        // Opt-in standalone study. Its generated bundle is outside the games pack.
        if (project.hasProperty("mapleLevel")) {
            create("maple") {
                dimension = "game"
                applicationIdSuffix = ".maple"
                manifestPlaceholders["gameOrientation"] = "landscape"
            }
        }
        if (project.hasProperty("impastoLevel")) {
            create("impasto") {
                dimension = "game"
                applicationIdSuffix = ".impasto"
                manifestPlaceholders["gameOrientation"] = "landscape"
            }
        }
        create("condo") {
            dimension = "game"
            applicationIdSuffix = ".condo"      // org.worldfoundry.wf_game.condo
            versionNameSuffix   = "-condo"
        }
        // docs/plans/2026-10-01-split-cd-iff-one-app-per-game.md: W1-1..W1-4,
        // one game that chains (the flag/axe ActBoxes write TOC 1, 2, 3, 0).
        create("smb") {
            dimension = "game"
            applicationIdSuffix = ".smb"        // org.worldfoundry.wf_game.smb
            versionNameSuffix   = "-smb"
        }
        create("qbert") {
            dimension = "game"
            applicationIdSuffix = ".qbert"      // org.worldfoundry.wf_game.qbert
            versionNameSuffix   = "-qbert"
        }
    }

    externalNativeBuild {
        cmake {
            path = file("../../CMakeLists.txt")
            version = "3.22.1+"
        }
    }

    buildTypes {
        create("diagnostic") {
            initWith(getByName("release"))
            signingConfig = signingConfigs.getByName("debug")
            isDebuggable = true
            versionNameSuffix = "-diagnostic"
            matchingFallbacks += "release"
            externalNativeBuild {
                cmake {
                    arguments += listOf("-DCMAKE_BUILD_TYPE=Release", "-DWF_RUNTIME_DIAGNOSTICS=ON")
                }
            }
        }
        // docs/plans/2026-11-13-android-input-latency.md: a release build plus the input
        // probe (WF_INPUT_PROBE). Same debug-keystore signature and versionCode as release,
        // so it installs over a release APK and the release APK installs back over it.
        create("inputprobe") {
            initWith(getByName("release"))
            signingConfig = signingConfigs.getByName("debug")
            versionNameSuffix = "-inputprobe"
            matchingFallbacks += "release"
            externalNativeBuild {
                cmake {
                    arguments += listOf("-DCMAKE_BUILD_TYPE=Release", "-DWF_INPUT_PROBE=ON")
                }
            }
        }
        getByName("debug") {
            // AGP's default: CMake passes -DCMAKE_BUILD_TYPE=Debug, which in
            // our CMakeLists maps to -O0 -g for the wf_game target.
            externalNativeBuild {
                cmake {
                    arguments += "-DCMAKE_BUILD_TYPE=Debug"
                }
            }
        }
        getByName("release") {
            isMinifyEnabled = false
            // Sideload-signed with the debug keystore so `task build-apk`
            // produces an installable APK without a real signing config.
            // Flip this back to true (and add a signingConfig) once we have
            // a distribution pipeline.
            signingConfig = signingConfigs.getByName("debug")
            isDebuggable = false
            externalNativeBuild {
                cmake {
                    // Full release: -O3 + thin LTO + section GC + ICF.
                    // See wf_game target's generator-expression flags in
                    // the repo-root CMakeLists.txt.
                    arguments += "-DCMAKE_BUILD_TYPE=Release"
                }
            }
        }
    }

    compileOptions {
        // Java code (LogViewerActivity) targets 1.8 — fine for minSdk 21.
        sourceCompatibility = JavaVersion.VERSION_1_8
        targetCompatibility = JavaVersion.VERSION_1_8
    }

    packaging {
        jniLibs {
            // Keep symbols until we have a real obfuscation/strip pipeline.
            useLegacyPackaging = true
        }
    }

    // Override the AGP default (app-<flavor>-debug.apk) so the file uploaded to
    // Drive and downloaded on the phone shows up as, e.g.,
    // "worldfoundry-condo-debug.apk" (in apk/<flavor>/<buildType>/).
    applicationVariants.all {
        val variant = this
        outputs.all {
            (this as com.android.build.gradle.internal.api.BaseVariantOutputImpl)
                .outputFileName = "worldfoundry-${variant.flavorName}-${variant.buildType.name}.apk"
        }
    }

    // Asset pipeline (Phase 3 step 5): Gradle bundles src/<flavor>/assets/
    // into that flavor's APK (src/main/assets/ is empty). Every asset is a
    // symlink to a locally generated bundle (run task bundles-build first):
    //   snowgoons: cd.iff → wflevels/snowgoons-cd.iff (task build-cd-iff-snowgoons;
    //     snowgoons is TOC level 0, so level0.mid now plays over it),
    //     plus level0.mid + florestan-subset.sf2 — the loose MIDI + soundfont
    //     are a dev shortcut; the real remediation is docs/plans/2026-04-18-
    //     audio-assets-from-iff.md (move audio inside cd.iff).
    //   condo: cd.iff → wflevels/condo-cd.iff (task build-cd-iff-condo; the
    //     condo_639_640 standalone level, docs/plans/2026-10-01-condo-chromecast.md).
    //   smb: cd.iff → wflevels/smb-cd.iff (task build-cd-iff-smb). No MIDI or soundfont.
    //   qbert: cd.iff → wflevels/qbert-cd.iff (task build-cd-iff-qbert). Silent: the
    //     engine loads Q*bert's SFX from desktop paths (game.cc), absent on Android.
}

// Every assembled APK must pass the same native-library check before Gradle
// reports success. A failed verifier fails the assemble invocation, including
// aggregate assembleDebug/assembleRelease builds that include this variant.
android.applicationVariants.all {
    val variant = this
    val name = variant.name.replaceFirstChar { it.uppercase() }
    val apk = layout.buildDirectory.file(
        "outputs/apk/${variant.flavorName}/${variant.buildType.name}/worldfoundry-${variant.flavorName}-${variant.buildType.name}.apk")
    val verify = tasks.register<Exec>("verify${name}ApkPageAlignment") {
        commandLine("python3", rootProject.file("../scripts/check-apk-page-alignment.py"), apk.get().asFile)
    }
    tasks.matching { it.name == "assemble$name" }.configureEach { finalizedBy(verify) }
}
