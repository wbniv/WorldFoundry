#include <android/asset_manager_jni.h>
#include <android/bitmap.h>
#include <cstring>
#include "decode.h"

extern "C" JNIEXPORT jboolean JNICALL
Java_org_worldfoundry_artprobe_Probe_unpack(JNIEnv* env, jclass, jobject manager,
                                            jstring path, jobject bitmap, jint kind) {
    auto* assets = AAssetManager_fromJava(env, manager);
    const char* name = env->GetStringUTFChars(path, nullptr);
    auto* asset = AAssetManager_open(assets, name, AASSET_MODE_BUFFER);
    env->ReleaseStringUTFChars(path, name);
    if (!asset) return false;
    AndroidBitmapInfo info{};
    void* pixels = nullptr;
    const auto* src = static_cast<const unsigned char*>(AAsset_getBuffer(asset));
    const size_t size = AAsset_getLength(asset);
    bool ok = false;
    if (src && !AndroidBitmap_getInfo(env, bitmap, &info) &&
        info.format == ANDROID_BITMAP_FORMAT_RGB_565 && info.stride == info.width*2 &&
        !AndroidBitmap_lockPixels(env, bitmap, &pixels)) {
        auto* dst = static_cast<unsigned char*>(pixels);
        const size_t n = info.stride * info.height;
        try {
            if (kind == 3) {
                if (size != n) throw std::runtime_error("bad length");
                std::memcpy(dst, src, n);
            } else {
                decode(src, size, dst, n);
                if (kind == 5)
                    for (size_t i = info.stride; i < n; ++i) dst[i] += dst[i-info.stride];
            }
            ok = true;
        } catch (const std::exception&) { ok = false; }
        AndroidBitmap_unlockPixels(env, bitmap);
    }
    AAsset_close(asset);
    return ok;
}
