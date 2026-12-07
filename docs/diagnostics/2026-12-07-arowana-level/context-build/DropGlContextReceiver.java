package org.worldfoundry.wf_game;

import android.util.Log;

/** Test-only invocation of the native diagnostic hook in the activity process. */
public final class DropGlContextReceiver {
    private static native void nativeDropGlContext();
    public static void request() {
        Log.i("ArowanaDiag", "Requesting one diagnostic GL context drop");
        nativeDropGlContext();
    }
}
