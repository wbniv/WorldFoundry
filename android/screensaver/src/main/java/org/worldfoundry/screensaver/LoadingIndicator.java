package org.worldfoundry.screensaver;

import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

/**
 * Which progress indicator each level's loading screen draws, and the lava-halo colours.
 * Plain Java (no Android types) so task test-screensaver-loading-state can check it.
 * A level not in STYLES gets the Night halo (variation 4.13, picked for Yule Lads' Cove, Will 2026-12-19, for every other
 * level). To give a level another style, add its id here.
 *
 * A screensaver (a DreamService) shows no loading screen at all, so nothing appears on the display until the level's first
 * frame: see shownIn.
 */
final class LoadingIndicator {
    enum Style { BAR, PRAYER_FLAGS, LAVA_HALO }

    /** Whether the loading screen (artwork, title and indicator) is shown: in the app, not in a screensaver. */
    static boolean shownIn(boolean screensaver) {
        return !screensaver;
    }

    static final Map<String, Style> STYLES;
    static {
        Map<String, Style> styles = new HashMap<>();
        styles.put("monastery_village", Style.PRAYER_FLAGS);       // Cloudgate Gompa, 2026-12-06
        styles.put("iceland_cuckoo_village", Style.LAVA_HALO);     // Yule Lads' Cove, variation 4.13 "Night halo"
        STYLES = Collections.unmodifiableMap(styles);
    }

    static Style forLevel(String levelId) {
        Style style = STYLES.get(levelId);
        return style == null ? Style.LAVA_HALO : style;
    }

    // Lava-halo tuning, in the view's `unit` (image width / 800) unless noted.
    static final float LAVA_WIDTH = 6.5f;          // the bright crack
    static final float LAVA_UNDER = 3f;            // extra width of the dark under-stroke
    static final float LAVA_GLOW_WIDTH = 3.4f;     // outermost glow stroke = LAVA_WIDTH * this
    static final int LAVA_GLOW_LAYERS = 3;         // glow strokes, evenly narrower, stacked for a soft edge
    static final int LAVA_GLOW_ALPHA = 34;         // alpha of each glow stroke, 0-255
    static final int GLOW_COLOR = 0xff7a1e;        // glow and halo tail colour, rgb(255,122,30), no alpha
    static final float LAVA_WOBBLE = 1.5f;         // crack waviness amplitude
    static final float LAVA_WAVE = 0.04f;          // waviness, radians per unit along the crack
    static final int CRUST_COLOR = 0xcc1e0e08;     // unreached dotted crust, rgba(30,14,8,.8)
    static final int HALO_EDGE = 0x00ff6414;       // halo fades to rgba(255,100,20,0)
    static final float HALO_RADIUS = 60f;          // head halo radius at full progress
    static final float HALO_CORE = 0.3f;           // where the halo turns from the head colour to the orange tail (0-1 of the radius)
    static final float HALO_TAIL = 0.6f;           // tail opacity at HALO_CORE, as a fraction of the centre opacity
    static final float HALO_RADIUS_EMPTY = 0.5f;   // fraction of HALO_RADIUS at no progress
    static final float HALO_ALPHA = 0.85f;         // halo centre opacity at full progress (0-1)
    static final float HALO_ALPHA_EMPTY = 0.6f;    // ... and at no progress
    static final float HALO_BREATH = 0.08f;        // radius breathing, fraction of the radius
    static final float CYCLE_RATE = 0.8f;          // colour oscillation, radians per second

    /** Colour-cycle phase 0..1 at time t seconds: sin(t * .8) * .5 + .5, as in variation 4.13. */
    static float phase(float seconds) {
        return (float) Math.sin(seconds * CYCLE_RATE) * .5f + .5f;
    }

    /** The three gradient stops along the lit crack (positions 0, .6, 1) for phase o, as ARGB. */
    static int[] lavaStops(float o) {
        return new int[] {hsl(4 + o * 20, .90f, .28f), hsl(14 + o * 20, 1f, .50f), hsl(40 + o * 18, 1f, .62f)};
    }

    static final float[] LAVA_POSITIONS = {0f, .6f, 1f};

    /** Opaque ARGB from hue in degrees, saturation and lightness in 0..1 (CSS hsl()). */
    static int hsl(float hue, float saturation, float lightness) {
        float h = ((hue % 360) + 360) % 360 / 360f;
        float q = lightness < .5f ? lightness * (1 + saturation) : lightness + saturation - lightness * saturation;
        float p = 2 * lightness - q;
        int r = Math.round(channel(p, q, h + 1f / 3) * 255);
        int g = Math.round(channel(p, q, h) * 255);
        int b = Math.round(channel(p, q, h - 1f / 3) * 255);
        return 0xff000000 | (r << 16) | (g << 8) | b;
    }

    private static float channel(float p, float q, float t) {
        if (t < 0) t += 1;
        if (t > 1) t -= 1;
        if (t < 1f / 6) return p + (q - p) * 6 * t;
        if (t < .5f) return q;
        if (t < 2f / 3) return p + (q - p) * (2f / 3 - t) * 6;
        return p;
    }

    private LoadingIndicator() {}
}
