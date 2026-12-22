package org.worldfoundry.screensaver;

import android.content.Context;
import android.content.SharedPreferences;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.LinearGradient;
import android.graphics.Paint;
import android.graphics.RectF;
import android.graphics.Shader;
import android.graphics.Typeface;
import android.text.TextPaint;
import android.text.TextUtils;
import android.view.View;

import org.json.JSONException;
import org.json.JSONObject;

import java.io.IOException;
import java.io.InputStream;
import java.util.Scanner;
import java.util.concurrent.ScheduledFuture;
import java.util.concurrent.ScheduledThreadPoolExecutor;
import java.util.concurrent.TimeUnit;

/** Passive TV surface. The native menu owns all navigation and launch decisions. */
final class TvPicker extends View {
    private final LevelCatalog catalog;
    private final SharedPreferences prefs;
    private final TextPaint paint = new TextPaint(Paint.ANTI_ALIAS_FLAG | Paint.FILTER_BITMAP_FLAG);
    private final ScheduledThreadPoolExecutor decoder = new ScheduledThreadPoolExecutor(1);
    private final LinearGradient background;
    private final int accent;
    private final JSONObject descriptions;
    private ScheduledFuture<?> request;
    private Bitmap preview;
    private String caption = "";
    private int cursor = -1, first, generation;
    private boolean settings;
    private static final int ROWS = 6;
    private static final int MUTED = 0xffc2d4df;

    TvPicker(Context context) {
        super(context);
        catalog = TankChoice.catalog(context);
        prefs = context.getSharedPreferences("launcher-picker", Context.MODE_PRIVATE);
        decoder.setRemoveOnCancelPolicy(true);
        setVisibility(GONE);
        try (InputStream in = context.getAssets().open("picker.json");
             Scanner scanner = new Scanner(in, "UTF-8").useDelimiter("\\A")) {
            JSONObject theme = new JSONObject(scanner.next());
            descriptions = theme.getJSONObject("descriptions");
            accent = Color.parseColor(theme.getString("accent"));
            background = new LinearGradient(0, 1080, 1920, 0,
                    Color.parseColor(theme.getString("background")),
                    Color.parseColor(theme.getString("gradient")), Shader.TileMode.CLAMP);
        } catch (IOException | JSONException e) {
            throw new IllegalStateException("Invalid picker theme", e);
        }
    }

    int initialCursor() {
        return Math.max(0, catalog.ids().indexOf(prefs.getString("focus", "")));
    }

    void show(int index, int top, boolean canEdit) {
        int ticket = ++generation;
        if (request != null) request.cancel(false);
        boolean immediate = cursor < 0;
        cursor = index;
        first = top;
        settings = canEdit;
        if (cursor < 0) {
            setVisibility(GONE);
            preview = null;
            caption = "";
            return;
        }
        setVisibility(VISIBLE);
        invalidate();
        String id = catalog.ids().get(index);
        prefs.edit().putString("focus", id).apply();
        request = decoder.schedule(() -> {
            Bitmap image = decode(id);
            post(() -> {
                if (ticket != generation) return;
                preview = image;
                caption = image == null ? catalog.menuName(index)
                        : descriptions.optString(id, catalog.menuName(index));
                invalidate();
            });
        }, immediate ? 0 : 200, TimeUnit.MILLISECONDS);
    }

    private Bitmap decode(String id) {
        try (InputStream input = getContext().getAssets().open("previews/" + id + ".webp")) {
            return BitmapFactory.decodeStream(input);
        } catch (IOException absent) {
            return null;
        }
    }

    void dispose() {
        show(-1, 0, false);
        decoder.shutdownNow();
    }

    private void text(Canvas c, String label, float x, float baseline, int size, int color,
                      boolean bold, int width) {
        paint.setColor(color);
        paint.setTypeface(bold ? Typeface.DEFAULT_BOLD : Typeface.DEFAULT);
        paint.setTextSize(size);
        c.drawText(TextUtils.ellipsize(label, paint, width, TextUtils.TruncateAt.END).toString(),
                x, baseline, paint);
    }

    @Override protected void onDraw(Canvas c) {
        if (cursor < 0) return;
        c.drawColor(Color.BLACK);
        float scale = Math.min(getWidth() / 1920f, getHeight() / 1080f);
        c.translate((getWidth() - 1920 * scale) / 2, (getHeight() - 1080 * scale) / 2);
        c.scale(scale, scale);
        paint.setShader(background);
        c.drawRect(0, 0, 1920, 1080, paint);
        paint.setShader(null);
        int count = catalog.size();
        text(c, catalog.title(), 96, 142, 64, Color.WHITE, true, 760);
        text(c, catalog.prompt(), 900, 140, 38, MUTED, false, 650);
        text(c, (cursor + 1) + " / " + count, 1630, 140, 40, accent, true, 200);
        paint.setColor(0x40ffffff);
        c.drawRect(96, 190, 1824, 192, paint);
        c.drawRect(96, 890, 1824, 892, paint);
        if (count > ROWS) {
            c.drawRect(818, 240, 826, 840, paint);
            paint.setColor(accent);
            c.drawRect(818, 240 + 600f * first / count, 826, 240 + 600f * (first + ROWS) / count, paint);
        }
        for (int i = first; i < Math.min(first + ROWS, count); ++i) {
            int y = 240 + (i - first) * 100;
            boolean focus = i == cursor;
            if (focus) {
                paint.setColor(accent);
                c.drawRoundRect(96, y, 790, y + 92, 12, 12, paint);
            }
            text(c, catalog.menuName(i), 120, y + 60, 40, focus ? 0xff08172b : Color.WHITE, focus, 650);
        }
        paint.setColor(Color.BLACK);
        c.drawRect(896, 240, 1824, 762, paint);
        if (preview != null) {
            float fit = Math.min(928f / preview.getWidth(), 522f / preview.getHeight());
            float w = preview.getWidth() * fit / 2, h = preview.getHeight() * fit / 2;
            c.drawBitmap(preview, null, new RectF(1360-w, 501-h, 1360+w, 501+h), paint);
        }
        text(c, caption, 896, 833, 32, MUTED, false, 928);
        String actions = "↑ ↓  Choose      " + (count > ROWS ? "← →  Page      " : "")
                + "OK  Start" + (settings ? "      Hold OK  Settings" : "");
        text(c, actions, 96, 986, 34, Color.WHITE, true, 1440);
        text(c, "Back  Exit", 1650, 986, 34, accent, true, 180);
    }
}
