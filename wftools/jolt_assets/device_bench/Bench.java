package org.worldfoundry.physicsbench;
import android.app.Activity; import android.os.*; import android.util.Log; import android.view.WindowManager; import android.widget.TextView; import java.io.*;
public class Bench extends Activity {
  static { System.loadLibrary("bench"); }
  static boolean started;
  static TextView view; static final StringBuilder text=new StringBuilder(); static final Handler main=new Handler(Looper.getMainLooper());
  native void run(String dir);
  static void line(String s){ Log.i("WFBENCH",s); main.post(()->{ text.append(s).append('\n'); view.setText(text); }); }
  @Override public void onCreate(Bundle b){ super.onCreate(b); getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
    view=new TextView(this); view.setTypeface(android.graphics.Typeface.MONOSPACE); view.setTextSize(13); view.setTextColor(0xffffffff); view.setPadding(50,30,50,30); view.setText(text); setContentView(view);
    if(started) return; started=true;
    new Thread(null,()->{ try { for(String f:getAssets().list("")) if(f.endsWith(".bin")) try(InputStream in=getAssets().open(f);OutputStream out=new FileOutputStream(new File(getFilesDir(),f))){ byte[] d=new byte[65536]; int n; while((n=in.read(d))>0) out.write(d,0,n);} 
      run(getFilesDir().getPath()); } catch(Throwable t){ line("FAILED "+t); } },"bench",8<<20).start(); }
}
