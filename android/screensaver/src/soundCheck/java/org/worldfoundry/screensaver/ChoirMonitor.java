package org.worldfoundry.screensaver;

import android.os.Bundle;
import android.os.SystemClock;
import android.view.KeyEvent;
import android.view.Gravity;
import android.widget.FrameLayout;
import android.widget.TextView;

/** Optional lab build. All audio and test generation remain in Homeboard. */
public final class ChoirMonitor extends TextView implements ChoirActivity.Inspector, Runnable {
    private final ChoirActivity host;
    private final float[] values = new float[10];
    private final String[] history = new String[100];
    private final String[] frozen = new String[100];
    private final int[] tags = new int[32];
    private final float[][] sent = new float[32][];
    private int size;
    private int received, count, offset = -1, command;
    private long last, tick;
    private float phase;
    private String label = "Waiting for Homeboard";
    private final String[] names = {"Red","Spider","Male fiddler","Ghost","Decorator","Female fiddler","Blue","Bubbler"};

    public ChoirMonitor(ChoirActivity host) {
        super(host);
        this.host = host;
        setBackgroundColor(0xdd081320);
        setTextColor(0xff84f3d1);
        setGravity(Gravity.CENTER);
        setTextSize(15);
        setPadding(12, 8, 12, 8);
        host.addContentView(this, new FrameLayout.LayoutParams(-1,-2,Gravity.BOTTOM));
        setOnClickListener(v -> key(KeyEvent.KEYCODE_DPAD_CENTER));
        setOnLongClickListener(v -> key(KeyEvent.KEYCODE_DPAD_LEFT));
        post(this);
    }

    public void report(Bundle data) {
        data.putInt("received", received);
        data.putInt("applied", Math.round(values[8]));
        data.putFloatArray("response", values.clone());
        data.putInt("command", command);
        command = 0;
    }
    public void receive(Bundle data) {
        received = data.getInt("seq");
        tags[received%32]=received;
        sent[received%32]=data.getFloatArray("bands");
        label = data.getString("label", "Live");
        last = SystemClock.elapsedRealtime();
    }
    public void run() {
        ChoirActivity.nativeReport(values);
        long now = SystemClock.elapsedRealtime();
        if (phase != values[9]) { phase = values[9]; tick = now; }
        int peak = 0;
        for (int i=1; i<8; i++) if (values[i] > values[peak]) peak = i;
        String state = last == 0 ? "Connecting" : now-last >= 300 ? "Link expired"
                : tick == 0 ? "Starting level" : now-tick > 600 ? "Level stalled"
                : values[peak] < .01f ? "At rest" : names[peak]+" "+Math.round(100*values[peak])+"%";
        int applied = Math.round(values[8]);
        String comparison = "Awaiting level feedback";
        if (applied > 0 && applied == tags[applied%32]) {
            float[] input = sent[applied%32];
            int lead = 0;
            for(int i=1; i<8; i++) if(input[i] > input[lead]) lead=i;
            comparison = "Sent "+names[lead]+" "+Math.round(100*input[lead])+"%    Applied "+Math.round(100*values[lead])+"%";
        }
        history[count++ % 100] = label+"    "+comparison+"\n"+"   •   "+state+"   •   RX "+received+"   Level "+Math.round(values[8])
                +"   "+(last == 0 ? "—" : (now-last)+" ms");
        if (offset < 0) setText(history[(count-1)%100]+"\n← Reference    OK Freeze    ↓ Sweep    ↑ Drop link");
        postDelayed(this,100);
    }
    public boolean key(int code) {
        if (code == KeyEvent.KEYCODE_DPAD_CENTER || code == KeyEvent.KEYCODE_ENTER) {
            offset = offset < 0 ? 0 : -1;
            if (offset == 0) {
                size = Math.min(count,100);
                for(int i=0;i<size;i++) frozen[i]=history[(count-1-i)%100];
            }
        } else if (code == KeyEvent.KEYCODE_DPAD_LEFT || code == KeyEvent.KEYCODE_DPAD_RIGHT) {
            if (offset < 0) { host.setResult(ChoirActivity.RESULT_OK); host.finish(); }
            else offset = Math.max(0,Math.min(size-1,offset+(code == KeyEvent.KEYCODE_DPAD_LEFT ? 1 : -1)));
        } else if (code == KeyEvent.KEYCODE_DPAD_DOWN) command = 1;
        else if (code == KeyEvent.KEYCODE_DPAD_UP) command = 4;
        else return false;
        if (offset >= 0 && count > 0) setText("FROZEN   "+frozen[offset]+"\n← → History    OK Resume");
        return true;
    }
    public void stop() { removeCallbacks(this); }
}
