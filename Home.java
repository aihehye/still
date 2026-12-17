package in.maniteja.clearhome;

import android.app.*;import android.util.LruCache;
import android.os.*;
import android.graphics.*;
import android.graphics.drawable.*;
import android.content.*;
import android.content.pm.*;
import android.view.*;
import android.view.inputmethod.InputMethodManager;
import android.widget.*;
import android.text.*;
import java.util.*;
import java.util.concurrent.*;

public class Home extends Activity {
    final ExecutorService worker=Executors.newSingleThreadExecutor();
    final LruCache<String,Bitmap> images=new LruCache<>(100);
    final ArrayList<Entry> apps=new ArrayList<>(), shown=new ArrayList<>();
    final RuntimeShader lens=new RuntimeShader(Optics.LENS);
    final String[] defaults={"notion.id","com.google.android.apps.bard","com.google.android.keep","org.localsend.localsend_app","com.openai.chatgpt","com.twitter.android","com.instagram.android","com.google.android.apps.youtube.music","com.google.android.apps.maps","com.google.android.youtube","com.whatsapp","com.google.android.apps.messaging","com.android.chrome","ls.bloomee.musicplayer"};
    FrameLayout root;
    LinearLayout desktop,drawer;
    EditText search;
    GridView grid;
    SharedPreferences prefs;
    int generation;
    float startX,startY;

    class Entry {
        ResolveInfo info;
        String key,name;
        Entry(ResolveInfo ri){
            info=ri;
            key=new ComponentName(ri.activityInfo.packageName,ri.activityInfo.name).flattenToShortString();
            name=ri.loadLabel(getPackageManager()).toString();
        }
    }
    int dp(int n){return Math.round(n*getResources().getDisplayMetrics().density);}
    LinearLayout column(int orientation){
        LinearLayout v=new LinearLayout(this);v.setOrientation(orientation);v.setGravity(Gravity.CENTER);return v;
    }
    GradientDrawable panel(int color,int radius){
        GradientDrawable d=new GradientDrawable();d.setColor(color);d.setCornerRadius(dp(radius));d.setStroke(dp(1),0x28ffffff);return d;
    }
    final BroadcastReceiver changes=new BroadcastReceiver(){
        public void onReceive(Context ctx,Intent i){refresh();}
    };
    public void onCreate(Bundle state){
        super.onCreate(state);
        prefs=getSharedPreferences("desk",MODE_PRIVATE);
        root=new FrameLayout(this);
        FrameLayout scene=new FrameLayout(this);
        scene.addView(Optics.backdrop(this));scene.addView(root);
        root.setOnApplyWindowInsetsListener((v,w)->{
            Insets s=w.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout()|WindowInsets.Type.ime());
            v.setPadding(s.left,s.top,s.right,s.bottom);
            return w;
        });
        desktop=column(1);root.addView(desktop);
        drawer=column(1);drawer.setBackgroundColor(0xe00d171e);
        drawer.setVisibility(View.GONE);root.addView(drawer);
        search=new EditText(this);
        search.setHint("Search apps");search.setSingleLine();search.setTextColor(Color.WHITE);
        search.setHintTextColor(0xbaffffff);search.setTextSize(16);search.setPadding(dp(18),0,dp(18),0);
        search.setBackground(panel(0x1cffffff,24));
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,dp(48));
        lp.setMargins(dp(16),dp(12),dp(16),dp(8));drawer.addView(search,lp);
        grid=new GridView(this);grid.setNumColumns(4);grid.setPadding(dp(7),dp(10),dp(7),dp(10));
        grid.setAdapter(new BaseAdapter(){
            public int getCount(){return shown.size();}
            public Entry getItem(int pos){return shown.get(pos);}
            public long getItemId(int pos){return pos;}
            public View getView(int pos,View old,ViewGroup g){
                Entry e=getItem(pos);
                LinearLayout v=column(1);
                ImageView icon=tile(e,58,true);
                v.addView(icon);
                TextView name=new TextView(Home.this);
                name.setText(e.name);name.setTextSize(12);name.setTextColor(0xeaffffff);
                name.setSingleLine();name.setEllipsize(TextUtils.TruncateAt.END);name.setGravity(Gravity.CENTER);
                v.addView(name,-1,dp(27));v.setPadding(dp(3),dp(6),dp(3),dp(8));
                return v;
            }
        });
        grid.setOnItemClickListener((parent,v,i,id)->launch(shown.get(i)));
        grid.setOnItemLongClickListener((parent,v,i,id)->pin(shown.get(i)));
        drawer.addView(grid,new LinearLayout.LayoutParams(-1,0,1));
        search.addTextChangedListener(new TextWatcher(){
            public void beforeTextChanged(CharSequence s,int a,int b,int c){}
            public void afterTextChanged(Editable s){filter();}
            public void onTextChanged(CharSequence s,int a,int b,int c){}
        });
        search.setOnEditorActionListener((v,id,event)->{if(!shown.isEmpty())launch(shown.get(0));return true;});
        setContentView(scene);
        getOnBackInvokedDispatcher().registerOnBackInvokedCallback(0,()->{
            if(drawer.isShown())closeDrawer();else moveTaskToBack(true);
        });
        IntentFilter f=new IntentFilter();f.addAction(Intent.ACTION_PACKAGE_ADDED);f.addAction(Intent.ACTION_PACKAGE_REMOVED);f.addAction(Intent.ACTION_PACKAGE_CHANGED);f.addDataScheme("package");
        registerReceiver(changes,f,RECEIVER_EXPORTED);
        registerReceiver(changes,new IntentFilter(Intent.ACTION_DATE_CHANGED),RECEIVER_NOT_EXPORTED);
        refresh();
    }
    void refresh(){
        int round=++generation;
        worker.execute(()->{
            ArrayList<Entry> list=new ArrayList<>();
            for(ResolveInfo r:getPackageManager().queryIntentActivities(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER),0)){
                if(!r.activityInfo.packageName.equals(getPackageName()))list.add(new Entry(r));
            }
            list.sort(Comparator.comparing(e->e.name,String.CASE_INSENSITIVE_ORDER));
            runOnUiThread(()->{
                if(round!=generation || isDestroyed())return;
                apps.clear();apps.addAll(list);images.evictAll();layoutDesk();filter();
            });
        });
    }
    void filter(){
        String q=search.getText().toString().trim().toLowerCase(Locale.ROOT);
        shown.clear();for(Entry e:apps)if(e.name.toLowerCase(Locale.ROOT).contains(q))shown.add(e);
        ((BaseAdapter)grid.getAdapter()).notifyDataSetChanged();
    }
    Entry slot(int i){
        String key=prefs.getString("slot"+i,defaults[i]);
        for(Entry e:apps)if(e.key.equals(key)||e.info.activityInfo.packageName.equals(key))return e;
        return null;
    }
    void layoutDesk(){
        desktop.removeAllViews();
        int w=getResources().getConfiguration().screenWidthDp;
        int h=getResources().getConfiguration().screenHeightDp;
        int size=Math.min(Math.round(w*.18f),Math.round(h*.083f));
        desktop.addView(new View(this),new LinearLayout.LayoutParams(1,0,1.5f));
        for(int row=0;row<5;row++){
            LinearLayout pair=column(0);
            for(int i=0;i<2;i++)pair.addView(tile(slot(row*2+i),size,false));
            desktop.addView(pair);
        }
        desktop.addView(new View(this),new LinearLayout.LayoutParams(1,0,.50f));
        TextView find=new TextView(this);find.setGravity(Gravity.CENTER);find.setText("Search");

        find.setTextSize(11);find.setTextColor(0xd4e3eef4);
        find.setBackground(panel(0x20a2c1cc,16));
        find.setOnClickListener(v->{openDrawer();search.requestFocus();search.postDelayed(()->getSystemService(InputMethodManager.class).showSoftInput(search,0),120);});
        desktop.addView(find,dp(66),dp(27));
        desktop.addView(new View(this),1,dp(14));
        LinearLayout dock=column(0);dock.setBackground(panel(0x1fa4bfcb,35));dock.setPadding(dp(5),dp(4),dp(5),dp(4));
        for(int i=10;i<14;i++)dock.addView(tile(slot(i),size,false));
        desktop.addView(dock,-2,-2);desktop.addView(new View(this),1,dp(14));
    }
    ImageView tile(Entry e,int size,boolean inGrid){
        ImageView v=new Optics.Lens(this,lens,inGrid);
        LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(dp(size),dp(size));
        int margin=inGrid?0:dp(Math.round(size*.124f));p.setMargins(margin,margin,margin,margin);v.setLayoutParams(p);
        if(e==null){v.setImageResource(android.R.drawable.ic_input_add);v.setOnClickListener(a->openDrawer());return v;}
        v.setContentDescription(e.name);if(!inGrid){v.setOnClickListener(a->launch(e));v.setOnLongClickListener(a->pin(e));}
        Bitmap cached=images.get(e.key);
        if(cached!=null)v.setImageBitmap(cached);
        else worker.execute(()->{
            Bitmap b=images.get(e.key);
            if(b==null){
                Drawable icon=null;
                try{
                    PackageManager pm=getPackageManager();
                    ActivityInfo a=e.info.activityInfo;
                    if(a.getIconResource()!=0)
                        icon=pm.getResourcesForApplication(a.applicationInfo).getDrawable(a.getIconResource(),null);
                }catch(Exception ignored){}
                if(icon==null)try{icon=e.info.loadIcon(getPackageManager());}catch(RuntimeException ignored){}
                b=Glass.render(icon,e.name);
                if(e.info.activityInfo.packageName.equals("com.android.camera"))Glass.camera(b);
                if(e.info.activityInfo.packageName.equals("com.xiaomi.calendar"))Glass.calendar(b);
                images.put(e.key,b);
            }
            Bitmap rendered=b;v.post(()->v.setImageBitmap(rendered));
        });
        return v;
    }
    boolean pin(Entry e){
        String[] names=new String[14];
        for(int i=0;i<14;i++){
            Entry prev=slot(i);
            names[i]=(i<10?"Row "+(1+i/2)+(i%2==0?" left":" right"):"Dock "+(i-9))+"   /   "+(prev==null?"Empty":prev.name);
        }
        new AlertDialog.Builder(this).setTitle("Place "+e.name).setItems(names,(dlg,i)->{
            prefs.edit().putString("slot"+i,e.key).apply();layoutDesk();closeDrawer();
        }).setNegativeButton("Cancel",null).show();return true;
    }
    void launch(Entry e){
        try{startActivity(Intent.makeMainActivity(ComponentName.unflattenFromString(e.key)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_RESET_TASK_IF_NEEDED));}
        catch(RuntimeException ex){Toast.makeText(this,"Could not open "+e.name,Toast.LENGTH_SHORT).show();refresh();}
    }
    void openDrawer(){drawer.setVisibility(View.VISIBLE);desktop.setVisibility(View.GONE);grid.requestFocus();}
    void closeDrawer(){
        getSystemService(InputMethodManager.class).hideSoftInputFromWindow(search.getWindowToken(),0);
        drawer.setVisibility(View.GONE);desktop.setVisibility(View.VISIBLE);search.setText("");grid.setSelection(0);
    }
    public boolean dispatchTouchEvent(MotionEvent ev){
        if(ev.getActionMasked()==MotionEvent.ACTION_DOWN){startX=ev.getX();startY=ev.getY();}
        if(ev.getActionMasked()==MotionEvent.ACTION_UP && Math.abs(ev.getX()-startX)<dp(100)){
            float dy=ev.getY()-startY;
            if((dy<-dp(55)&&desktop.isShown())||(dy>dp(75)&&drawer.isShown()&&!grid.canScrollVertically(-1))){
                MotionEvent cancel=MotionEvent.obtain(ev);cancel.setAction(MotionEvent.ACTION_CANCEL);super.dispatchTouchEvent(cancel);cancel.recycle();
                if(dy<0)openDrawer();else closeDrawer();return true;
            }
        }
        super.dispatchTouchEvent(ev);return true;
    }
    protected void onNewIntent(Intent intent){super.onNewIntent(intent);closeDrawer();}
    protected void onDestroy(){unregisterReceiver(changes);worker.shutdownNow();super.onDestroy();}
}
