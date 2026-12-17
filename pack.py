from art import *
from zipfile import ZipFile,ZIP_DEFLATED
import csv,hashlib
from PIL import ImageFilter
apps=Path('build/apps.txt').read_text().splitlines()
out=Path('Still-3');out.mkdir(exist_ok=True)
N=240
Y,X=np.mgrid[-1:1:complex(N),-1:1:complex(N)].astype('f')
clip=lambda v:np.clip(v,0,1)
def blur(v,s):return cv2.GaussianBlur(v,(0,0),s)
def rgba(rgb,a):return Image.fromarray((clip(np.dstack([rgb,a]))*255+.5).astype('uint8'))
def tint(l):return l[:,:,None]*np.array([.91,.97,1.],dtype='f')
def mat():
 # Distance to a continuous corner, in normalized tile coordinates.
 u=np.maximum(abs(X)-.45,0);v=np.maximum(abs(Y)-.45,0)
 d=.515-(u**2.5+v**2.5)**.4
 mask=clip(d*110+.5)
 def band(pos,width):return np.exp(-((d-pos)/width)**2)

 # Resolve the normal on straight edges too.
 nx=np.sign(X)*u**1.5;ny=np.sign(Y)*v**1.5
 dot=(nx*.63+ny*.78)/(np.hypot(nx,ny)+1e-6)
 top=clip(-dot);bottom=clip(dot)
 # Sparse specular arcs and a softer return on the opposite face.
 arcs=top**9+.84*bottom**11
 glint=band(.012,.010)*(.043+.116*dot**4+.245*arcs)
 lip=band(.033,.028)*(.026+.14*arcs)
 caustic=band(.085,.07)*(.012+.047*bottom**3)
 wash=.058+.047*Y**2+.017*Y+.018*np.exp(-((X+.62*Y+.67)/.39)**2)
 a=mask*clip(wash+glint+lip+caustic)
 base=rgba(tint(clip(.78+.17*arcs+.08*Y)),a)
 inner=rgba(tint(.07+0*X),mask*band(.062,.034)*(.035+.092*top**3))
 return Image.alpha_composite(base,inner),mask
plate,mask=mat()
def svg(body):
 return Image.open(io.BytesIO(resvg_py.svg_to_bytes(svg_string=f'<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 100 100"><g fill="white">{body}</g></svg>'))).convert('RGBA')
custom={
0:'<path fill-rule="evenodd" d="M5 34Q5 23 16 23H29L35 14H65L71 23H84Q95 23 95 34V74Q95 85 84 85H16Q5 85 5 74Z M50 31a23 23 0 1 0 .01 0 M82 32a4 4 0 1 0 .01 0"/><circle cx="50" cy="54" r="16"/>',
4:'<path d="M22 76Q6 64 6 46C6 -3 94 -3 94 46Q94 87 43 84L17 94Z"/>',
16:'<path d="M4 24Q4 14 13 14H36L48 26H86Q96 26 96 37V42H4Z" opacity=".6"/><rect x="4" y="36" width="92" height="51" rx="9"/>',
19:'<circle cx="50" cy="50" r="44" fill="none" stroke="white" stroke-width="8"/><path stroke="white" stroke-width="7" fill="none" stroke-linecap="round" d="M50 20V50L70 63"/>',
20:'<circle cx="50" cy="50" r="42" fill="none" stroke="white" stroke-width="7"/><circle cx="50" cy="50" r="28"/>',
28:'<path d="M10 23H42M26 7V39M60 23H92M14 62L38 86M38 62L14 86M60 68H92M60 81H92" stroke="white" stroke-width="8" stroke-linecap="round"/>',
29:'<rect x="9" y="4" width="82" height="20" rx="7" opacity=".65"/><path fill-rule="evenodd" d="M9 29H91V85Q91 96 80 96H20Q9 96 9 85Z M23 42V48H76V42Z M23 59V65H76V59Z M23 76V82H57V76Z"/>',
30:'<circle cx="68" cy="32" r="24" opacity=".62"/><path d="M23 85C-4 85 -5 48 19 46C25 12 70 20 72 48C102 48 102 85 77 85Z"/>',
32:'<path fill-rule="evenodd" d="M7 20H93V84Q93 94 83 94H17Q7 94 7 84Z M15 38V85H85V38Z"/><path d="M27 9V25M73 9V25" stroke="white" stroke-width="9" stroke-linecap="round"/>'+''.join(f'<circle cx="{x}" cy="{y}" r="5"/>' for x in [30,50,70] for y in [53,71]),
35:'<path d="M50 9V73M22 46L50 74L78 46M13 90H87" stroke="white" stroke-width="9" stroke-linecap="round" fill="none"/>',
63:'<circle cx="50" cy="50" r="42" fill="none" stroke="white" stroke-width="8"/><circle cx="50" cy="50" r="14"/><path d="M45 19H55L50 26ZM45 81H55L50 74Z"/>',
91:'<path fill-rule="evenodd" d="M5 5H95V95H5Z M16 23V43H36V23Z M64 23V43H84V23Z M40 43V53H30V81H40V70H60V81H70V53H60V43Z"/>',
116:'<path stroke="white" stroke-width="8" stroke-linejoin="round" fill="none" d="M8 48L50 10L92 48V90H8Z"/><circle cx="50" cy="59" r="14"/>',
}
def word(text):
 font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',150)
 a=Image.new('RGBA',(1100,250));ImageDraw.Draw(a).text((5,0),text,font=font,fill='white')
 return a
custom.update({
2:'<circle cx="50" cy="29" r="22"/><path d="M11 88Q11 58 50 58Q89 58 89 88Q89 94 82 94H18Q11 94 11 88"/>',
6:'<path d="M10 33L37 6L77 46L65 58L95 84L84 95L56 67L45 78Z"/><path opacity=".5" d="M5 47L15 38L40 83L31 92Z"/>',
17:'<circle cx="25" cy="25" r="12"/><path d="M4 80L33 44L62 80Z" opacity=".53"/><path d="M24 83L66 23L99 83Z"/>',
25:'<rect x="9" y="12" width="80" height="33" rx="10" opacity=".55"/><path fill-rule="evenodd" d="M6 30H93V79Q93 89 83 89H16Q6 89 6 79Z M64 49V70H93V49Z"/>',
33:'<path fill="none" stroke="white" stroke-width="7" stroke-linecap="round" d="M10 31V10H31M69 10H90V31M90 69V90H69M31 90H10V69M9 50H91"/>',
40:'<path fill-rule="evenodd" d="M50 4L90 17Q95 76 50 97Q5 76 10 17Z M57 17L30 55H47L42 82L71 42H53Z"/>',
89:'<circle cx="50" cy="50" r="44" stroke="white" fill="none" stroke-width="6"/><path d="M76 23L59 59L23 77L41 41Z"/><circle cx="50" cy="50" r="5" fill="black" opacity=".1"/>',
110:'<path d="M4 8H30V92H4ZM37 8H63V92H37ZM70 8H96V92H70Z" opacity=".54"/><path d="M21 8H45V57H21ZM55 8H79V57H55Z"/>',
131:'<path fill-rule="evenodd" d="M32 6H68V15H62V42L91 83Q96 94 84 94H16Q4 94 9 83L38 42V15H32Z M46 15H54V45L66 62H34L46 45Z"/>',
})
# Custom silhouettes for the four icons visible in the reference.
custom.update({
98:'<path d="M24 23L18 6L33 12L38 1L48 11L61 3L64 15Z"/><path fill-rule="evenodd" d="M15 35Q20 23 60 18Q69 17 70 26L18 42Z M20 46L69 30Q83 37 84 59L72 62Q66 71 81 73Q64 98 33 86L22 79Q48 80 44 61Q38 51 20 50Z M53 49a8 11 0 1 0 16 0a8 11 0 1 0 -16 0"/><ellipse cx="64" cy="49" rx="3" ry="5"/><path d="M39 63Q27 56 2 51Q9 76 32 73Q41 72 39 63Z" opacity=".78"/><path d="M75 64Q92 60 99 65Q96 71 75 69Z"/>',
112:'<path fill-rule="evenodd" d="M7 6H93Q92 75 50 98Q8 76 7 6Z M19 20H81L50 81Z"/><path d="M35 29H65L50 60Z" opacity=".68"/>',
119:''.join(f'<ellipse cx="50" cy="26" rx="16" ry="25" transform="rotate({j*45} 50 50)"/>' for j in range(8))+'<circle cx="50" cy="50" r="23"/>',
64:'<path d="M12 51L37 76L89 24" stroke="white" fill="none" stroke-width="14" stroke-linejoin="round" stroke-linecap="round"/>',
125:'<path fill-rule="evenodd" d="M3 10 Q3 5 9 5 L72 1 Q77 1 81 5 L96 18 Q99 20 99 26 V90 Q99 95 93 95 L25 99 Q19 99 16 94 L4 78 Q2 75 2 70 Z M9 11 L22 22 L90 18 L74 6 Z M8 19 L7 73 L20 90 L92 86 L92 24 L21 28 Z"/><path fill-rule="evenodd" d="M24 32 L88 28 V82 L24 86 Z M34 41 L49 40 L72 68 V43 L67 42 V38 L81 37 V41 L77 42 V77 L70 78 L44 48 V73 L50 74 V78 L34 79 V75 L39 74 V45 L34 45 Z"/>',
74:'<circle cx="50" cy="39" r="38"/><path opacity=".58" d="M33 69 Q33 57 50 57 Q67 57 67 69 V81 A17 17 0 0 1 33 81 Z"/>',
104:'<path fill-rule="evenodd" d="M1 4H33L55 33L80 4H94L62 42L100 96H68L43 62L14 96H0L36 53Z M21 14L73 86H81L29 14Z"/>',
77:'<g fill="none" stroke="white" stroke-width="9.6"><rect x="6" y="6" width="88" height="88" rx="26"/><circle cx="50" cy="50" r="21"/></g><circle cx="76" cy="24" r="6.3"/>'
})
def original(i):
 if i in {27,83,85,92,97,124}:return word({27:'Jio',83:'UCO',85:'T3',92:'K.',97:'rapido',124:'paytm'}[i]),'drawn'
 if i in {42,52,101,126}:return get(i,'main') or get(i,'foreground') or get(i,'monochrome'),'detail'

 if i in custom:return svg(custom[i]),'drawn'
 for k in ['monochrome','foreground','animated-vector','inset','bitmap','main']:
  a=get(i,k)
  if a:return a,k
 raise ValueError(i)
def glyph(i):
 im,key=original(i);im=im.crop(im.getbbox())
 a=np.asarray(im).astype('f')/255
 al=a[:,:,3];rgb=a[:,:,:3];l=rgb@np.array([.26,.62,.12],dtype='f')
 if i==119:
  yy,xx=np.mgrid[0:1:complex(al.shape[0]),0:1:complex(al.shape[1])]
  g=al*(1-clip(np.minimum(xx-.38,(.70-xx)*.63-abs(yy-.5))*160))
 elif key=='drawn':g=al
 elif key=='detail':g=al*(.12+.88*clip((1-l if np.mean(l)>.6 else l)*1.15))
 elif i==3:g=clip((rgb[:,:,0]-.55)*3)*al
 elif i==46:g=al*(.18+.82*l)
 elif i in [2,3,27,40,53,54,64,85,90,93,107,109,122,131,132,128,55,97,82,83,124,25,114]:
  bg=np.median(rgb[:max(1,len(rgb)//12)],axis=(0,1))
  g=clip(np.linalg.norm(rgb-bg,axis=2)*1.3)*al
 elif i in [48,49,56,62,76,80,81,87,99,110,113,115,129]:
  g=(.13+.87*clip((l-np.percentile(l,8))/(np.percentile(l,94)-np.percentile(l,8)+.001)))*al
 elif i in [6,17,33,89,84,86]:g=clip(np.linalg.norm(rgb-rgb[0,0],axis=2)*1.7)*al
 elif key=='monochrome':g=al
 else:g=al*(.66+.34*l)
 if g.max()<.08:g=al
 g=clip(g/g.max())
 ys,xs=np.where(g>.15);g=g[ys.min():ys.max()+1,xs.min():xs.max()+1]
 size={125:.765,77:.768,104:.64,15:.78,74:.745,134:.77,106:.76,95:.74,1:.79,51:.74,2:.65,3:.72}.get(i,.735)
 h,w=g.shape;scale=N*size/max(h,w);w,h=round(w*scale),round(h*scale)
 mat=np.zeros((N,N),'f');x=(N-w)//2;y=(N-h)//2
 mat[y:y+h,x:x+w]=cv2.resize(g,(w,h),interpolation=cv2.INTER_AREA if scale<1 else cv2.INTER_CUBIC)
 return clip(mat),key
def optical(g):
 # Correct optical size using occupied area, not the app name.
 ink=float(g.mean())
 scale=float(np.clip((.202/max(ink,.01))**.12,.936,1.112))
 m=cv2.getRotationMatrix2D((119.5,119.5),0,scale)
 g=clip(cv2.warpAffine(g,m,(N,N),flags=cv2.INTER_CUBIC))
 # Give fine strokes more body without filling the holes of dense symbols.
 weight=float(clip((.183-ink)/.12))
 if weight:
  g+=weight*(cv2.dilate(g,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))-g)*.76
 # Re-expand compressed tonal ranges in photographic and multitone art.
 # Avoid strengthening the antialiased outline of binary glyphs.
 mid=np.mean((g>.08)&(g<.94))
 if mid>.13:
  anchor=np.percentile(g,94)
  pivot=min(.53,anchor*.65)
  contrast=clip((g-pivot)/(max(.12,anchor-pivot))*.57+.43)
  g=.28*g+.72*contrast*clip(g*14)
 return g

def icon(i):
 g,k=glyph(i);g=optical(g)
 a=blur(g,1.13)
 # A narrow ink mark loses contrast when downsampled. Estimate that loss
 # at drawer size, and adjust the paint before adding highlights.
 small=cv2.resize(a,(46,46),interpolation=cv2.INTER_AREA)
 loss=float(clip(1-np.percentile(small,96)))
 density=float(clip((a.mean()-.10)/.31))
 h=blur(a,2.8);dy,dx=np.gradient(h)
 slope=.52*dx+.86*dy
 well=.119-.059*density+.04*loss
 cavity=clip(1.18-.55*(X**2+Y**2)-.28*Y)
 recess=rgba(np.broadcast_to(np.array([.006,.075,.146]),(N,N,3)),mask*well*cavity)
 body=Image.alpha_composite(plate,recess)
 # The lower edge catches the light; the middle stays transparent.
 reflection=mask*(.035*clip(Y+.08)+.017*np.exp(-((Y-.63-.21*X)/.46)**2))
 body=Image.alpha_composite(body,rgba(tint(.79+0*X),reflection))
 shadow=rgba(tint(.021+0*X),np.roll(blur(a,5),3,axis=0)*(.166-.084*density))
 # A nearly opaque mid-silver surface holds highlights within a narrow range
 # over dark and light wallpaper. Partial tones retain fine interior detail.
 strength=clip(.907-.028*density+.066*loss+.18*slope)
 l=clip(.799-.026*density+.051*loss-.024*Y-.011*X+.012*np.cos(4*Y+X)+slope*.40)
 col=rgba(tint(l),a*strength)
 return Image.alpha_composite(Image.alpha_composite(body,shadow),col),k
if __name__=='__main__':
 sheet=Image.new('RGB',(1000,15*105),'#101e29');d=ImageDraw.Draw(sheet)
 for i in range(141):
  im,k=icon(i);im.thumbnail((88,88));x=i%10*100;y=i//10*105
  sheet.paste(im,(x+6,y),im);d.text((x+40,y+87),str(i))
 sheet.save('build/review.png')
