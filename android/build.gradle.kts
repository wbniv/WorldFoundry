// Top-level build file. Module configuration is per-module; the one thing configured here is
// the rule that has to hold for every module, including one added later: the release gate.

plugins {
    id("com.android.application") version "8.5.2" apply false
}

// Release gate (docs/plans/2026-12-29-release-gate.md, "Follow-up: the gate inside Gradle").
// Every release APK is checked by scripts/release-gate.py inside the Gradle build that makes
// it, so `scripts/android-gradle.sh assembleClocksRelease` typed by hand is gated exactly like `task
// build-clocks-apk`. For each variant of build type "release" in each application module:
//
//   package<Variant>  --finalizedBy-->  releaseGate<Variant>  <--dependsOn--  assemble<Variant>
//                                                             <--dependsOn--  install<Variant>
//
// - The gate hangs off the task that writes the APK, so every route to an APK passes it:
//   assemble, install, an aggregate assembleRelease, or package<Variant> named directly.
// - It also depends on that task: when packaging fails the gate does not run on a stale APK.
// - It declares no outputs, so it runs every time, also when the APK is up to date.
// - An APK that fails is renamed <name>.apk.failed-release-gate (--set-aside), so a failed
//   build leaves nothing at the path an install job would take; the next build repackages.
// - There is no property that turns it off. Gradle's own `-x releaseGate<Variant>` remains,
//   and shows in the command line that was typed.
//
// Debug variants and the app's diagnostic and inputprobe build types are not releases and are
// not gated. tests/test_release_gate.py pins this block.
//
// Build stamp (docs/plans/2026-12-29-android-apk-container-build.md). Every release variant also
// carries assets/wf-build-stamp.json, which says where it was built. The gate's container-build
// check reads it, so a release APK that Gradle built on a host FAILS the gate: use
// scripts/android-gradle.sh. WF_BUILD_IMAGE is set by docker/Dockerfile.android-build.
abstract class WfBuildStamp : DefaultTask() {
    @get:Input abstract val image: Property<String>
    @get:Input abstract val ndk: Property<String>
    @get:Input abstract val jdk: Property<String>
    @get:OutputDirectory abstract val outputDir: DirectoryProperty

    @TaskAction
    fun write() {
        val stamp = linkedMapOf(
            "container" to image.get().isNotEmpty(),
            "image" to image.get(),
            "ndk" to ndk.get(),
            "jdk" to jdk.get(),
        )
        outputDir.file("wf-build-stamp.json").get().asFile
            .writeText(groovy.json.JsonOutput.prettyPrint(groovy.json.JsonOutput.toJson(stamp)) + "\n")
    }
}

subprojects {
    plugins.withId("com.android.application") {
        val android = extensions.getByType(com.android.build.gradle.AppExtension::class.java)
        val components = extensions.getByType(
            com.android.build.api.variant.ApplicationAndroidComponentsExtension::class.java)
        components.onVariants(components.selector().withBuildType("release")) { variant ->
            val stamp = tasks.register<WfBuildStamp>("wfBuildStamp${variant.name.replaceFirstChar { it.uppercase() }}") {
                description = "Writes wf-build-stamp.json, where the ${variant.name} APK was built, into its assets."
                image.set(providers.environmentVariable("WF_BUILD_IMAGE").orElse(""))
                ndk.set(provider { android.ndkVersion })
                jdk.set(providers.systemProperty("java.version"))
            }
            variant.sources.assets?.addGeneratedSourceDirectory(stamp, WfBuildStamp::outputDir)
        }

        val repo = rootProject.file("..")
        android.applicationVariants.all {
            val variant = this
            if (variant.buildType.name != "release") return@all
            val cap = variant.name.replaceFirstChar { it.uppercase() }
            val gate = tasks.register<Exec>("releaseGate$cap") {
                group = "verification"
                description = "Release gate on the ${variant.name} APK (scripts/release-gate.py binary): fails the build when a check fails."
                dependsOn(variant.packageApplicationProvider)
                workingDir = repo
                commandLine("python3", "scripts/release-gate.py", "binary", "--set-aside")
                // Asked at execution time: a module may rename its APK (android/app does).
                argumentProviders.add(CommandLineArgumentProvider {
                    variant.outputs.map { it.outputFile.relativeTo(repo).path }
                })
            }
            variant.packageApplicationProvider.configure { finalizedBy(gate) }
            variant.assembleProvider.configure { dependsOn(gate) }
            tasks.matching { it.name == "install$cap" }.configureEach { dependsOn(gate) }
        }
    }
}
