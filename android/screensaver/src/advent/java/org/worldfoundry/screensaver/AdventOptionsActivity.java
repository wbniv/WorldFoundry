package org.worldfoundry.screensaver;

import android.app.Activity;
import android.os.Bundle;
import android.widget.LinearLayout;
import android.widget.Switch;
import android.widget.TextView;

/** The Android screensaver settings entry; the choice is shared by both modes. */
public final class AdventOptionsActivity extends Activity {
    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        LinearLayout layout = new LinearLayout(this);
        layout.setOrientation(LinearLayout.VERTICAL);
        int pad = (int) (24 * getResources().getDisplayMetrics().density);
        layout.setPadding(pad, pad, pad, pad);
        TextView title = new TextView(this);
        title.setText("Advent Calendar");
        title.setTextSize(24);
        layout.addView(title);
        Switch snowfall = new Switch(this);
        snowfall.setText("Snowfall");
        snowfall.setChecked(AdventPreferences.snow(this));
        snowfall.setOnCheckedChangeListener((button, checked) -> AdventPreferences.setSnow(this, checked));
        layout.addView(snowfall);
        setContentView(layout);
    }
}
