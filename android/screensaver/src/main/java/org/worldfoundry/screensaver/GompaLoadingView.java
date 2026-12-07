package org.worldfoundry.screensaver;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.LinearGradient;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.RectF;
import android.graphics.Shader;
import android.os.SystemClock;
import android.util.Log;
import android.view.View;
import java.io.IOException;
import java.io.InputStream;

/** Cloudgate Gompa loading artwork with a continuously waving flag indicator. */
final class GompaLoadingView extends View {
    private static final int[] FLAG_COLORS = {
        Color.rgb(54, 111, 167), Color.rgb(237, 229, 209),
        Color.rgb(177, 55, 43), Color.rgb(62, 133, 94), Color.rgb(224, 180, 75)
    };
    private static final int FLAG_COUNT = 20;
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.FILTER_BITMAP_FLAG);
    private final Path path = new Path();
    private final Bitmap artwork;
    private final String title;
    private final boolean prayerFlags;
    private final long animationStart = SystemClock.uptimeMillis();
    private final LoadingProgress progressState = new LoadingProgress();
    private float progress = -1;
    private boolean failed;
    private long firstDrawMillis;
    private int drawCount;
    private boolean completionLogged;
    private final Runnable animationTick = new Runnable() {
        @Override public void run() {
            if (failed || !isAttachedToWindow() || getVisibility() != VISIBLE) return;
            invalidate();
            postDelayed(this, 67);
        }
    };

    @Override protected void onAttachedToWindow() {
        super.onAttachedToWindow();
        removeCallbacks(animationTick);
        postDelayed(animationTick, 67);
    }
    @Override protected void onDetachedFromWindow() {
        removeCallbacks(animationTick);
        super.onDetachedFromWindow();
    }

    GompaLoadingView(Context context, String levelId, String levelTitle) throws IOException {
        super(context);
        prayerFlags = "monastery_village".equals(levelId);
        title = prayerFlags ? "CLOUDGATE GOMPA" : levelTitle;
        BitmapFactory.Options options = new BitmapFactory.Options();
        options.inPreferredConfig = Bitmap.Config.RGB_565;
        Bitmap image = null;
        try (InputStream input = context.getAssets().open(prayerFlags ? "gompa-loading.png" : "loading/" + levelId + ".png")) {
            image = BitmapFactory.decodeStream(input, null, options);
            if (image == null) throw new IOException("Could not decode loading artwork for " + levelId);
        } catch (java.io.FileNotFoundException missing) {
            // Levels without artwork still get an indeterminate loading screen.
        }
        artwork = image;
        setImportantForAccessibility(IMPORTANT_FOR_ACCESSIBILITY_YES);
        setContentDescription(title + " loading");
    }

    /** A negative value means the current phase has no measurable total. */
    void setProgress(float value) {
        progress = progressState.update(value);
        setContentDescription(progress < 0 ? title + " loading" :
                title + " loading assets " + Math.round(progress * 100) + " percent");
        invalidate();
    }

    void setFailure() {
        failed = true;
        removeCallbacks(animationTick);
        setContentDescription(title + " could not load. Press Back or tap to exit.");
        invalidate();
    }

    @Override protected void onDraw(Canvas canvas) {
        super.onDraw(canvas);
        int width = getWidth(), height = getHeight();
        if (width <= 0 || height <= 0) return;
        if (firstDrawMillis == 0) {
            firstDrawMillis = SystemClock.uptimeMillis();
            Log.i("WFLoading", "artwork drawn uptime-ms=" + firstDrawMillis);
        }
        ++drawCount;
        if (progress >= 1 && !completionLogged) {
            completionLogged = true;
            long elapsed = SystemClock.uptimeMillis() - firstDrawMillis;
            Log.i("WFLoading", "completed indicator drawn; draws=" + drawCount + " draw-fps=" + (elapsed > 0 ? drawCount * 1000f / elapsed : 0));
        }
        canvas.drawColor(Color.rgb(14, 23, 31));
        float scale = artwork == null ? 1 : Math.min((float) width / artwork.getWidth(), (float) height / artwork.getHeight());
        float imageWidth = artwork == null ? width : artwork.getWidth() * scale, imageHeight = artwork == null ? height : artwork.getHeight() * scale;
        float left = (width - imageWidth) / 2, top = (height - imageHeight) / 2;
        RectF imageRect = new RectF(left, top, left + imageWidth, top + imageHeight);
        paint.setAlpha(255);
        if (artwork != null) canvas.drawBitmap(artwork, null, imageRect, paint);

        float unit = Math.max(1, imageWidth / 800f);
        float barBottom = imageRect.bottom - 25 * unit;
        float cordY = barBottom - 31 * unit;
        float startX = imageRect.left + 38 * unit, endX = imageRect.right - 38 * unit;
        paint.setShader(new LinearGradient(0, imageRect.bottom - 150 * unit, 0, imageRect.bottom,
                new int[]{Color.TRANSPARENT, 0xbb101719, 0xe6101719}, null, Shader.TileMode.CLAMP));
        canvas.drawRect(imageRect.left, imageRect.bottom - 150 * unit, imageRect.right, imageRect.bottom, paint);
        paint.setShader(null);
        paint.setColor(Color.rgb(250, 239, 216));
        paint.setTypeface(android.graphics.Typeface.create("sans-serif-medium", android.graphics.Typeface.BOLD));
        paint.setTextSize(21 * unit);
        canvas.drawText(title, startX, cordY - 35 * unit, paint);
        paint.setTypeface(android.graphics.Typeface.create("sans-serif", android.graphics.Typeface.NORMAL));
        paint.setTextSize(15 * unit);
        String label = failed ? "Could not load. Press Back or tap to exit." :
                progress < 0 ? "Loading…" : "Loading assets " + Math.round(progress * 100) + "%";
        canvas.drawText(label, startX, cordY - 13 * unit, paint);

        if (!prayerFlags) {
            paint.setColor(Color.rgb(226, 205, 164));
            canvas.drawRect(startX, cordY, startX + (endX - startX) * progressState.filled(), cordY + 5 * unit, paint);
            return;
        }

        path.reset();
        path.moveTo(startX, cordY);
        path.quadTo((startX + endX) / 2, cordY + 17 * unit, endX, cordY);
        paint.setColor(Color.rgb(226, 205, 164));
        paint.setStrokeWidth(2 * unit);
        paint.setStyle(Paint.Style.STROKE);
        canvas.drawPath(path, paint);
        paint.setStyle(Paint.Style.FILL);

        float seconds = (SystemClock.uptimeMillis() - animationStart) / 1000f;
        float spacing = (endX - startX) / FLAG_COUNT;
        float limit = progressState.filled() * FLAG_COUNT;
        for (int i = 0; i < FLAG_COUNT; ++i) {
            float x = startX + i * spacing;
            float position = (x - (startX + endX) / 2) / ((endX - startX) / 2);
            float y = cordY + 8.5f * unit * (1 - position * position);
            float wave = (float) Math.sin(seconds * 3.2 - i * .55) * 8 * unit;
            float fold = (float) Math.sin(seconds * 3.2 - i * .55 - 1.2) * 4 * unit;
            float flagWidth = spacing * .82f, flagHeight = 27 * unit;
            path.reset();
            path.moveTo(x, y);
            path.lineTo(x + flagWidth, y);
            path.cubicTo(x + flagWidth + fold, y + flagHeight * .3f,
                    x + flagWidth + wave * .55f, y + flagHeight * .7f,
                    x + flagWidth + wave, y + flagHeight);
            path.quadTo(x + flagWidth / 2 + wave + fold, y + flagHeight + 3 * unit - fold,
                    x + wave, y + flagHeight);
            path.cubicTo(x + wave * .55f, y + flagHeight * .7f,
                    x + fold, y + flagHeight * .3f, x, y);
            path.close();
            paint.setColor(FLAG_COLORS[i % FLAG_COLORS.length]);
            paint.setAlpha(65);
            canvas.drawPath(path, paint);
            if (limit > i) {
                canvas.save();
                float fraction = Math.min(1, limit - i);
                canvas.clipRect(x - 12 * unit, y - 2 * unit,
                        x + fraction * (flagWidth + 24 * unit) - 12 * unit, y + flagHeight + 10 * unit);
                paint.setAlpha(255);
                canvas.drawPath(path, paint);
                canvas.restore();
            }
        }
        paint.setAlpha(255);
    }
}
