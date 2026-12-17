package in.maniteja.clearhome;

import android.content.Context;
import android.graphics.*;
import android.view.View;
import android.widget.ImageView;

final class Optics {
    static final String SKY=String.join("\n",
        "uniform float2 viewport;",
        "float glow(float2 p,float2 center,float2 width){float2 q=(p-center)/width;return exp(-dot(q,q));}",
        "float3 sky(float2 uv){",
        " float2 p=uv/viewport;",
        " float f=0.62*glow(p,float2(.19,.28),float2(.27,.25))",
        " +.40*glow(p,float2(.30,.11),float2(.24,.09))",
        " +.23*glow(p,float2(.11,.54),float2(.19,.36))",
        " +.22*glow(p,float2(.13,.82),float2(.115,.071))",
        " +.11*glow(p,float2(.12,.665),float2(.10,.055));",
        " float bands=.5+.5*cos(47.*p.y-2.*p.x);",
        " f+=glow(p,float2(.61,.39),float2(.25,.37))*(.043+.106*bands);",
        " f*=.90+.10*smoothstep(.0,.09,p.x);",
        " return float3(.021,.052,.091)+float3(.755,.824,.815)*f+float3(.009,.039,.052)*glow(p,float2(.35,.4),float2(.52,.49));",
        "}");
    static final String LENS=SKY+String.join("\n",
        "uniform float2 origin; uniform float edge; uniform float dim;",
        "half4 main(float2 px){",
        " float2 p=(px/edge-.5)*2.;",
        " float2 a=abs(p);",
        " float2 b=max(a-.47,0.);",
        " float d=.515-pow(pow(b.x,2.32)+pow(b.y,2.32),1./2.32);",
        " float coverage=smoothstep(-.007,.008,d);",
        " float bevel=exp(-abs(d)*15.);",
        " float2 n=normalize(sign(p)*b+float2(.0001));",
        " float spec=dot(n,float2(-.52,-.854));",
        " float3 base=sky(origin+px-p*edge*(.10+bevel*.22));",
        " float3 col=base*dim+float3(.078,.095,.11)+.029*p.y+.024*dot(p,p);",
        " float rim=exp(-abs(d-.019)*86.);",
        " col+=rim*(.055+.23*pow(abs(spec),4.)) + bevel*(.020+.046*max(0.,spec));",
        " col-=.022*exp(-abs(d-.105)*18.);",
        " return half4(col*coverage,coverage);",
        "}");
    static View backdrop(Context ctx){
        return new View(ctx){
            final RuntimeShader sky=new RuntimeShader(SKY+
                "half4 main(float2 p){float grain=fract(52.982*fract(dot(p,float2(.06711,.00584))))-.5;return half4(sky(p)+grain*.011,1.);}");
            final Paint paint=new Paint();
            protected void onDraw(Canvas canvas){
                sky.setFloatUniform("viewport",getWidth(),getHeight());
                paint.setShader(sky);canvas.drawPaint(paint);
            }
        };
    }
    static class Lens extends ImageView {
        final RuntimeShader shader;
        final Paint paint=new Paint(Paint.ANTI_ALIAS_FLAG);
        final int[] pos=new int[2];
        final boolean inGrid; Lens(Context ctx,RuntimeShader shader,boolean inGrid){
            super(ctx);this.shader=shader;this.inGrid=inGrid;
            setColorFilter(0xffd4e1e5,PorterDuff.Mode.SRC_IN);
            setImageAlpha(218);
        }
        protected void onDraw(Canvas canvas){
            getLocationInWindow(pos);shader.setFloatUniform("dim",inGrid?.21f:.87f);
            shader.setFloatUniform("viewport",getRootView().getWidth(),getRootView().getHeight());
            shader.setFloatUniform("origin",pos[0],pos[1]);
            shader.setFloatUniform("edge",(float)getWidth());
            paint.setShader(shader);canvas.drawPaint(paint);
            super.onDraw(canvas);
        }
        protected void drawableStateChanged(){
            super.drawableStateChanged();
            float scale=isPressed()?.91f:1f;
            animate().scaleX(scale).scaleY(scale).setDuration(isPressed()?75:175).start();
        }
    }
}
