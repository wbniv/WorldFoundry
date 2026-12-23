plugins {
    id("com.android.application")
}

// docs/plans/2026-11-21-aquarium-menu-and-screensaver-launch.md, Phase 2: one roster per package.
// A package that adds its own catalogue copies its manifest the same way, into its own flavor.
val aquariumCatalogAssets = layout.buildDirectory.dir("generated/levelCatalog/aquarium/assets")
val copyAquariumLevelCatalog by tasks.registering(Copy::class) {
    from(rootProject.file("../wflevels/aquarium-menu.manifest"))
    rename { "levels.manifest" }
    into(aquariumCatalogAssets)
}
val aquariumLoadingAssets = layout.buildDirectory.dir("generated/loadingArt/aquarium/assets")
// The Aquarium's title screens, as clocksLoadingArt below: each tank's concept art (never an engine capture), one pair per line.
val aquariumLoadingArt = listOf(
    "docs/plans/2026-12-17-aquarium-title-concept-art/art/aquarium.png" to "loading/aquarium.png",
    "docs/plans/2026-12-17-aquarium-title-concept-art/art/aquarium_blue_shrimp.png" to "loading/aquarium_blue_shrimp.png",
    "docs/plans/2026-12-17-aquarium-title-concept-art/art/aquarium_betta.png" to "loading/aquarium_betta.png",
    "docs/plans/2026-12-17-aquarium-title-concept-art/art/aquarium_jellyfish.png" to "loading/aquarium_jellyfish.png",
    "docs/plans/2026-12-17-aquarium-title-concept-art/art/aquarium_lionfish.png" to "loading/aquarium_lionfish.png",
    "docs/plans/2026-12-17-aquarium-title-concept-art/art/aquarium_plants.png" to "loading/aquarium_plants.png",
    "docs/plans/2026-12-17-aquarium-title-concept-art/art/aquarium_arowana.png" to "loading/aquarium_arowana.png",
    "docs/plans/2026-12-17-aquarium-title-concept-art/art/aquarium_tiger_barbs.png" to "loading/aquarium_tiger_barbs.png",
    "docs/plans/2026-12-17-aquarium-title-concept-art/art/aquarium_thai_reef.png" to "loading/aquarium_thai_reef.png",
    "docs/plans/2026-12-17-aquarium-title-concept-art/art/aquarium_thai_reef_anime.png" to "loading/aquarium_thai_reef_anime.png",
    "docs/plans/2026-12-17-aquarium-title-concept-art/art/aquarium_sea_stars.png" to "loading/aquarium_sea_stars.png",
    "docs/plans/2026-12-17-aquarium-title-concept-art/art/aquarium_discus.png" to "loading/aquarium_discus.png",
    "docs/plans/2026-12-17-aquarium-title-concept-art/art/crabs.png" to "loading/crabs.png",
    "docs/plans/2026-12-17-aquarium-title-concept-art/art/seahorse_grid.png" to "loading/seahorse_grid.png",
)
val copyAquariumLoadingArt by tasks.registering(Copy::class) {
    aquariumLoadingArt.forEach { (source, asset) ->
        from(rootProject.file("../$source")) {
            rename { asset.substringAfterLast('/') }
            into(asset.substringBeforeLast('/', ""))
        }
    }
    into(aquariumLoadingAssets)
}
val crabsLoadingAssets = layout.buildDirectory.dir("generated/loadingArt/crabs/assets")
val copyCrabsLoadingArt by tasks.registering(Copy::class) {
    val (source, asset) = aquariumLoadingArt.single { it.second == "loading/crabs.png" }
    from(rootProject.file("../$source")) { into(asset.substringBeforeLast('/')) }
    into(crabsLoadingAssets)
}
// WF Clocks (docs/plans/2026-11-21-tide-harbour-clock.md): the same, from wflevels/clocks-menu.manifest.
// Test builds only (task build-clocks-two-entry-apk): -PwfClocksManifest=<manifest> and
// -PwfClocksAssets=<dir holding its cd.iff> replace the shipped roster and bundle for that build.
val clocksManifest = (findProperty("wfClocksManifest") as String?)?.let { file(it) }
    ?: rootProject.file("../wflevels/clocks-menu.manifest")
val clocksBundleAssets = (findProperty("wfClocksAssets") as String?)?.let { file(it) }
    ?: file("src/clocks/assets")
val clocksCatalogAssets = layout.buildDirectory.dir("generated/levelCatalog/clocks/assets")
val clocksLoadingAssets = layout.buildDirectory.dir("generated/loadingArt/clocks/assets")
// Loading artwork, one (source, packaged asset) pair per level (HOWTO "Loading screens"). GompaLoadingView
// opens gompa-loading.jpg for monastery_village and loading/<level-id>.jpg for every other level; a level
// with no pair gets the neutral screen. scripts/check-screensaver-apk-assets.py and
// tests/test_loading_art.py read these pairs, so keep them one `"source" to "asset"` per line.
val clocksLoadingArt = listOf(
    "docs/plans/2026-12-17-aquarium-title-concept-art/art/minute_machine.png" to "loading/minute_machine.jpg",
    "docs/plans/2026-12-17-aquarium-title-concept-art/art/tide_harbour.png" to "loading/tide_harbour.jpg",
    "docs/plans/2026-11-23-train-loops/concept-mockup.png" to "loading/train_loops.jpg",
    "docs/plans/2026-11-24-bamboo-tipper-pond/concept-mockup.png" to "loading/bamboo_tipper_pond.jpg",
    "docs/plans/2026-11-24-triple-axis-tourbillon/concept-mockup.png" to "loading/triple_axis_tourbillon.jpg",
    "docs/plans/2026-11-21-cuckoo-village/whole-village.png" to "loading/cuckoo_village.jpg",
    "docs/plans/2026-11-24-moon-lantern/concept-mockup.png" to "loading/moon_lantern.jpg",
    "docs/plans/2026-11-24-metronome-forest/concept-mockup.png" to "loading/metronome_forest.jpg",
    "docs/plans/2026-11-24-lighthouse/concept-mockup.png" to "loading/lighthouse.jpg",
    "docs/plans/2026-12-17-aquarium-title-concept-art/art/anamorphic_shards.png" to "loading/anamorphic_shards.jpg",
    "docs/plans/2026-11-23-hour-tree/concept-mockup.png" to "loading/hour_tree.jpg",
    "docs/plans/2026-12-17-aquarium-title-concept-art/art/corolla_gauge.png" to "loading/corolla_gauge.jpg",
    "docs/plans/2026-11-24-dutch-cuckoo-village/whole-village.png" to "loading/dutch_cuckoo_village.jpg",
    "docs/plans/2026-11-24-mirror-haze/concept-mockup.png" to "loading/mirror_haze.jpg",
    "docs/plans/2026-11-23-globe-sun-ring/concept-mockup.png" to "loading/globe_sun_ring.jpg",
    "docs/plans/2026-11-24-lava-lamp-digits/concept-mockup.png" to "loading/lava_lamp.jpg",
    "docs/plans/2026-12-02-himalayan-monastery-cuckoo-village/bridge-view.png" to "gompa-loading.jpg",
    "docs/plans/2026-12-17-aquarium-title-concept-art/art/lantern_bridge.png" to "loading/lantern_bridge.jpg",
    "docs/plans/2026-12-02-icelandic-cuckoo-village/loading-1280x720.png" to "loading/iceland_cuckoo_village.jpg",
    "docs/plans/2026-12-20-shackleton-shift-cuckoo-village/shift.png" to "loading/shackleton_shift_cuckoo_village.jpg",
    "docs/plans/2026-12-20-bruegel-winter-village/loading.png" to "loading/bruegel_winter.jpg",
    "docs/plans/2026-12-21-faery-garden/loading.png" to "loading/faery_garden.jpg",
    "docs/plans/2026-12-22-gnome-cuckoo-village/art/day.png" to "loading/gnome_cuckoo_village.jpg",
    "docs/plans/2026-12-22-walden-pond/loading.png" to "loading/walden_pond.jpg",
    "docs/plans/2026-12-19-mondriaan-cuckoo-village/loading-1280x720.png" to "loading/mondriaan_cuckoo_village.jpg",
    "docs/investigations/cuckoo-village-concepts/van-gogh-auvers.png" to "loading/midnight_painters.jpg",
)
val encodeClocksLoadingArt by tasks.registering(Exec::class) {
    val encoder = rootProject.file("../scripts/clocks_loading_art.py")
    val sources = clocksLoadingArt.map { rootProject.file("../" + it.first) }
    inputs.property("jpegEncoder", providers.exec {
        commandLine("python3", encoder, "--version")
    }.standardOutput.asText)
    inputs.file(encoder)
    inputs.files(sources)
    inputs.property("mapping", clocksLoadingArt.map { it.toString() })
    outputs.dir(clocksLoadingAssets)
    commandLine("python3", encoder, clocksLoadingAssets.get().asFile)
    clocksLoadingArt.forEachIndexed { index, (_, asset) -> args(sources[index], asset) }
}
val adventAssets = (findProperty("wfAdventAssets") as String?)?.let { file(it) }
    ?: layout.buildDirectory.dir("advent-assets").get().asFile
val copyClocksLevelCatalog by tasks.registering(Copy::class) {
    from(clocksManifest)
    rename { "levels.manifest" }
    into(clocksCatalogAssets)
}

android {
    namespace = "org.worldfoundry.screensaver"
    compileSdk = 34
    ndkVersion = "26.2.11394342"

    // Every flavor's level bundles (cd.iff, menu-cd.iff) are stored, never deflated. The
    // engine seeks around in them through AAsset, and Android serves a deflated asset with a
    // streaming inflater that restarts from byte 0 on every backward seek: 11.5 s of a 14 s
    // load for the last level of the Clocks pack on cast1. scripts/check-screensaver-apk-assets.py
    // enforces it. docs/level-building.md "Load time on Android: bundle compression and level position".
    androidResources {
        noCompress += ".iff"
    }

    defaultConfig {
        minSdk = 21
        targetSdk = 34
        ndk {
            abiFilters += setOf("arm64-v8a", "armeabi-v7a")
        }
    }

    flavorDimensions += "dream"
    productFlavors {
        create("aquarium") {
            dimension = "dream"
            applicationId = "org.worldfoundry.game.aquarium"   // org.worldfoundry.game.{{name}}, Will 2026-11-22 (was org.worldfoundry.screensaver)
            versionCode = 4
            versionName = "0.4"
        }
        create("cathedral") {
            dimension = "dream"
            applicationId = "org.worldfoundry.game.signalcathedral"
            versionCode = 1
            versionName = "0.1"
        }
        create("choir") {
            dimension = "dream"
            applicationId = "org.worldfoundry.game.crabchoir"
            versionCode = 3
            versionName = "0.3"
        }
        create("crabs") {
            dimension = "dream"
            applicationId = "org.worldfoundry.game.crabs"
            versionCode = 2
            versionName = "0.2"
        }
        create("seahorse") {
            dimension = "dream"
            applicationId = "org.worldfoundry.seahorsegrid"
            versionCode = 1
            versionName = "0.1"
        }
        create("clocks") {                 // WF Clocks: every clock of wflevels/clocks-menu.manifest
            dimension = "dream"
            applicationId = "org.worldfoundry.game.clocks"
            versionCode = 1
            versionName = "0.1"
        }
        create("advent") {
            dimension = "dream"
            applicationId = "org.worldfoundry.game.advent"
            versionCode = 1
            versionName = "0.1"
        }
        create("tidespike") {              // Tide Harbour Phase 0 spike: throwaway, one APK for four levels
            dimension = "dream"
            applicationId = "org.worldfoundry.tidespike"
            versionCode = 1
            versionName = "0.1"
        }
        create("lavaspike") {              // Lava lamp Phase 0/6 device runs: throwaway, the tidespike activities on the lava lamp bundle
            dimension = "dream"
            applicationId = "org.worldfoundry.lavaspike"
            versionCode = 1
            versionName = "0.1"
        }
        create("planted") {
            dimension = "dream"
            applicationId = "org.worldfoundry.plantedtank"
            versionCode = 1
            versionName = "0.1"
        }
    }

    externalNativeBuild {
        cmake {
            path = file("../../CMakeLists.txt")
            version = "3.22.1+"
        }
    }

    buildTypes {
        getByName("debug") {
            externalNativeBuild {
                cmake {
                    arguments += "-DCMAKE_PROJECT_wf_game_INCLUDE=${projectDir}/dream-project-hook.cmake"
                    targets += "wf_dream"
                }
            }
        }
        getByName("release") {
            // As the game app's release (android/app/build.gradle.kts): signed with the
            // debug keystore so it installs by sideload, not debuggable, and the native
            // code built as CMake Release (-O3 + thin LTO for wfengine, Jolt and zforth).
            // A Debug Dream ran the reef at about 3 FPS on cast1 (2026-11-09).
            signingConfig = signingConfigs.getByName("debug")
            isDebuggable = false
            externalNativeBuild {
                cmake {
                    arguments += "-DCMAKE_PROJECT_wf_game_INCLUDE=${projectDir}/dream-project-hook.cmake"
                    arguments += "-DCMAKE_BUILD_TYPE=Release"
                    targets += "wf_dream"
                }
            }
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_1_8
        targetCompatibility = JavaVersion.VERSION_1_8
    }

    // The aquarium flavor's level roster: wflevels/aquarium-menu.manifest, copied (never checked
    // in twice) into generated assets as levels.manifest, which LevelCatalog reads at runtime.
    sourceSets.getByName("aquarium").assets.srcDir(aquariumCatalogAssets)
    sourceSets.getByName("aquarium").assets.srcDir(aquariumLoadingAssets)
    sourceSets.getByName("clocks").assets.setSrcDirs(listOf(clocksBundleAssets, clocksCatalogAssets, clocksLoadingAssets))
    // Same activity, JNI receiver and eight-band contract, separate package and level.
    sourceSets.getByName("cathedral") {
        java.srcDir("src/choir/java")
        assets.srcDir(layout.buildDirectory.dir("cathedral-assets"))
    }
    sourceSets.getByName("choir").assets.srcDir(layout.buildDirectory.dir("choir-assets"))
    sourceSets.getByName("crabs").assets.srcDir(layout.buildDirectory.dir("crabs-assets"))
    sourceSets.getByName("crabs").assets.srcDir(crabsLoadingAssets)
    sourceSets.getByName("advent").assets.srcDir(adventAssets)
    // Lava lamp device runs (docs/plans/2026-11-26-lava-lamp.md, Phase 0 and 6): the tidespike activities (level 0 of
    // the bundle; N720 draws a fixed 1280 x 720 surface) on build/lavaspike-assets/cd.iff, packed by
    // wflevels/lava_lamp/device_apk.sh. The tidespike package is retired in the coordinator's registry.
    sourceSets.getByName("lavaspike") {
        java.srcDir("src/tidespike/java")
        res.srcDir("src/tidespike/res")
        manifest.srcFile("src/tidespike/AndroidManifest.xml")
        assets.srcDir(layout.buildDirectory.dir("lavaspike-assets"))
    }
}

tasks.named("preBuild") { dependsOn(copyAquariumLevelCatalog, copyClocksLevelCatalog) }
tasks.matching { it.name.startsWith("mergeClocks") && it.name.endsWith("Assets") }
    .configureEach { dependsOn(encodeClocksLoadingArt) }
tasks.matching { it.name.contains("Clocks") && it.name.contains("lintVital", ignoreCase = true) }
    .configureEach { dependsOn(encodeClocksLoadingArt) }
tasks.matching { it.name.startsWith("mergeAquarium") && it.name.endsWith("Assets") }
    .configureEach { dependsOn(copyAquariumLoadingArt) }
tasks.matching { it.name.contains("Aquarium") && it.name.contains("lintVital", ignoreCase = true) }
    .configureEach { dependsOn(copyAquariumLoadingArt) }
tasks.matching { it.name.startsWith("mergeCrabs") && it.name.endsWith("Assets") }
    .configureEach { dependsOn(copyCrabsLoadingArt) }
tasks.matching { it.name.contains("Crabs") && it.name.contains("lintVital", ignoreCase = true) }
    .configureEach { dependsOn(copyCrabsLoadingArt) }

// Include the instrument panel only in explicitly requested lab builds.
if (providers.gradleProperty("soundCheck").orNull == "true")
    android.sourceSets.getByName("choir").java.srcDir("src/soundCheck/java")
