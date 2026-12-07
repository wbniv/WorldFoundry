plugins { id("com.android.application") }
android {
 namespace = "org.worldfoundry.screensaver"
 compileSdk = 34
 defaultConfig {
  applicationId = "org.worldfoundry.game.aquarium"
  minSdk = 21
  targetSdk = 34
  versionCode = 4
  versionName = "0.4"
  ndk { abiFilters += "armeabi-v7a" }
 }
 flavorDimensions += "dream"
 productFlavors { create("aquarium") { dimension = "dream" } }
 buildTypes { getByName("release") { signingConfig = signingConfigs.getByName("debug"); isDebuggable = false } }
 compileOptions { sourceCompatibility = JavaVersion.VERSION_1_8; targetCompatibility = JavaVersion.VERSION_1_8 }
}
