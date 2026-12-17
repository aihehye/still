package in.maniteja.clearhome;

import android.graphics.*;
import android.graphics.drawable.*;

final class Glass {
    static void calendar(Bitmap target){
        target.eraseColor(0);
        Canvas c=new Canvas(target);
        Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);
        p.setColor(Color.WHITE);p.setTextAlign(Paint.Align.CENTER);
        p.setTextSize(37);p.setTypeface(Typeface.DEFAULT_BOLD);
        c.drawText(java.time.LocalDate.now().getDayOfWeek().getDisplayName(java.time.format.TextStyle.SHORT,java.util.Locale.ENGLISH).toUpperCase(),108,61,p);
        p.setTextSize(123);p.setTypeface(Typeface.create("sans-serif-light",Typeface.NORMAL));
        c.drawText(String.valueOf(java.time.LocalDate.now().getDayOfMonth()),108,171,p);
    }
    static void camera(Bitmap target){
        Canvas canvas=new Canvas(target);
        target.eraseColor(Color.TRANSPARENT);
        Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);
        Path path=new Path();path.setFillType(Path.FillType.EVEN_ODD);
        path.addRoundRect(36,65,180,163,19,19,Path.Direction.CW);
        path.addCircle(108,113,33,Path.Direction.CW);
        path.addCircle(156,82,6,Path.Direction.CW);
        canvas.drawPath(path,p);
        canvas.drawRoundRect(76,50,140,72,10,10,p);
        canvas.drawCircle(108,113,24,p);
    }
    static final int SIZE=216;
    static LinearGradient light(int top,int bottom) {
        return new LinearGradient(25,0,170,SIZE,top,bottom,Shader.TileMode.CLAMP);
    }
    static Bitmap render(Drawable icon,String label) {
        Bitmap out=Bitmap.createBitmap(SIZE,SIZE,Bitmap.Config.ARGB_8888);
        Canvas c=new Canvas(out);
        Paint p=new Paint(Paint.ANTI_ALIAS_FLAG|Paint.FILTER_BITMAP_FLAG);
        Bitmap mask=null;
        try {
            if(icon instanceof AdaptiveIconDrawable) {
                AdaptiveIconDrawable a=(AdaptiveIconDrawable)icon;
                if(a.getMonochrome()!=null) mask=extract(a.getMonochrome());
                if(mask==null && a.getForeground()!=null) mask=extract(a.getForeground());
            }
            if(mask==null && icon!=null) mask=extract(icon);
        }catch(RuntimeException ignored){}
        p.setShader(light(0xfff5f8fc,0xffb4c1cb));
        
        if(mask==null){
            p.setTextSize(126); p.setTextAlign(Paint.Align.CENTER);
            p.setTypeface(Typeface.DEFAULT_BOLD);
            c.drawText(label.isEmpty()?"?":label.substring(0,1).toUpperCase(),108,153,p);
        }else{
            float scale=158f/Math.max(mask.getWidth(),mask.getHeight());
            float x=mask.getWidth()*scale/2,y=mask.getHeight()*scale/2;
            c.drawBitmap(mask,null,new RectF(108-x,108-y,108+x,108+y),p);
        }
        return out;
    }
    // Preserve filled alpha. For flattened artwork, isolate colors distinct from the background.
    static Bitmap extract(Drawable d) {
        int n=288;
        Bitmap b=Bitmap.createBitmap(n,n,Bitmap.Config.ARGB_8888);
        d.setBounds(0,0,n,n);
        d.draw(new Canvas(b));
        int[] pixels=new int[n*n];
        b.getPixels(pixels,0,n,0,0,n,n);
        int bg=pixels[n/2+n*(n/10)];
        int opaque=0;
        for(int v:pixels) if((v>>>24)>180) opaque++;
        boolean flat=opaque>pixels.length*.68;
        int l=n,t=n,r=-1,bot=-1,count=0;
        for(int i=0;i<pixels.length;i++){
            int v=pixels[i],alpha=v>>>24,x=i%n,y=i/n;
            if(flat) {
                int diff=Math.max(Math.abs(Color.red(v)-Color.red(bg)),Math.max(Math.abs(Color.green(v)-Color.green(bg)),Math.abs(Color.blue(v)-Color.blue(bg))));
                alpha=alpha*Math.min(255,Math.max(0,(diff-28)*3))/255;
            }
            pixels[i]=alpha<<24;
            if(alpha<50) continue;
            l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);bot=Math.max(bot,y);count++;
        }
        if(count<120)return null;
        float coverage=(float)count/((r-l+1)*(bot-t+1));
        if(coverage>.91 || (coverage>.74 && coverage<.82 && Math.abs((r-l)-(bot-t))<6)){
            // POCO sometimes supplies an already masked full-color circle.
            // Retain the image's internal contrast instead of tracing the outer mask.
            b.getPixels(pixels,0,n,0,0,n,n);
            int lo=255,hi=0;
            for(int i=0;i<pixels.length;i++){
                int v=pixels[i],a=v>>>24;
                int lum=(Color.red(v)*3+Color.green(v)*6+Color.blue(v))/10;
                if(a>180){lo=Math.min(lo,lum);hi=Math.max(hi,lum);}
                pixels[i]=(a<<24)|lum;
            }
            if(hi-lo<25)return coverage>.74 && coverage<.82?null:b.extractAlpha();
            for(int i=0;i<pixels.length;i++){
                int a=pixels[i]>>>24;
                int lum=Math.max(0,Math.min(255,((pixels[i]&255)-lo)*255/(hi-lo)));
                pixels[i]=(a*(32+lum*223/255)/255)<<24;
            }
        }
        b.setPixels(pixels,0,n,0,0,n,n);
        return Bitmap.createBitmap(b,l,t,r-l+1,bot-t+1).extractAlpha();
    }
}
