from pack import *
import base64
def png(im):
 buf=io.BytesIO();im.save(buf,'PNG');return buf.getvalue()
def wallpaper():
 y,x=np.mgrid[0:1:1356j,0:1:610j]
 def fog(u,v,w,h):return np.exp(-((x-u)/w)**2-((y-v)/h)**2)
 # Oblique cloudy light with a darker pocket at the upper right.
 f=.56*fog(.282,.215,.337,.219)+.27*fog(.317,.118,.30,.081)
 f+=.185*fog(.13,.37,.19,.22)+.155*fog(.085,.59,.185,.29)
 f-=.085*fog(.558,.15,.125,.108)
 for j,level in enumerate([.155,.104,.115,.084,.054,.029]):
  f+=level*fog(.66-.03*np.sin(j),.211+j*.113,.197,.039)
 for j,level in enumerate([.385,.224,.12,.079]):
  f+=level*fog(.15+.028*np.sin(j*4),.81-j*.143,.141,.055)
 f+=.143*fog(.37,.378,.192,.22)+.049*fog(.68,.318,.31,.345)
 f+=.063*fog(.394,.312,.17,.136)-.041*fog(.36,.55,.16,.075)+.058*fog(.614,.495,.098,.043)
 rgb=np.array([3,10,18])+f[:,:,None]*[181,200,200]+fog(.3,.5,.39,.5)[:,:,None]*[3,10,13]
 return Image.fromarray(np.clip(rgb+np.random.default_rng(11).normal(0,1.1,(*x.shape,1)),0,255).astype('uint8')).resize((1220,2712),Image.Resampling.LANCZOS)
wall=wallpaper();wall.save(out/'Mist.png')
mock=wall.convert('RGBA')
def surface(box,r):
 layer=Image.new('RGBA',mock.size);d=ImageDraw.Draw(layer)
 d.rounded_rectangle(box,r,fill=(151,183,203,16),outline=(199,221,232,21),width=3)
 mock.alpha_composite(layer)
surface((82,2318,1138,2610),123)
surface((499,2176,721,2254),39)
d=ImageDraw.Draw(mock);d.text((629,2214),'Search',anchor='mm',font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',38),fill='#a4b9c6')
d.ellipse((536,2199,560,2223),outline='#afc4ce',width=4);d.line((556,2219,568,2231),fill='#afc4ce',width=4)
d.rounded_rectangle((383,2670,837,2683),6,fill='#bbcbd4')
prefix='res/drawable-xxhdpi/'
data={};rows=[];tiles=[]
for i,app in enumerate(apps):
 im,key=icon(i);tiles.append(im)
 pkg=app.split('/')[0]
 name=pkg if i!=3 else 'com.android.contacts.activities.TwelveKeyDialer'
 assert name not in data
 data[name]=png(im)
 rows.append([i,app,name+'.png',key,hashlib.sha256(data[name]).hexdigest()])
for j,i in enumerate([125,36,74,134,95,104,77,13,9,15,106,4,1,119]):
 size=224 if j<10 else 202
 x,y=(470+280*(j%2),704+276*(j//2)) if j<10 else (229+(j-10)*254,2464)
 mock.alpha_composite(tiles[i].resize((size,size),Image.Resampling.LANCZOS),(x-size//2,y-size//2))
mock.convert('RGB').save(out/'Concept.png')
mock.thumbnail((360,800));mock.save('build/mock.png')
with open(out/'Coverage.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['index','launcher component','filename','source layer','sha256']);w.writerows(rows)
config=b'''<?xml version="1.0" encoding="utf-8"?>
<IconTransform>
  <PointsMapping>
    <Point fromX="0" fromY="0" toX="12" toY="12"/>
    <Point fromX="0" fromY="90" toX="12" toY="78"/>
    <Point fromX="90" fromY="90" toX="78" toY="78"/>
    <Point fromX="90" fromY="0" toX="78" toY="12"/>
  </PointsMapping>
  <IconFilters>
    <Filter name="GrayScale">
      <Param name="BlackColor" value="#98394855"/>
      <Param name="WhiteColor" value="#EBD3E3EB"/>
    </Filter>
  </IconFilters>
</IconTransform>'''
meta=b'''<?xml version="1.0" encoding="utf-8" standalone="no"?>
<MIUI-Theme>
  <title>Still 3</title>
  <designer>StillStudioMT</designer>
  <author>StillStudioMT</author>
  <version>3.0.0</version>
  <uiVersion>16</uiVersion>
  <miuiAdapterVersion>3</miuiAdapterVersion>
  <description>Dark frosted smoky glass icon pack for POCO X7 Pro (HyperOS 3)</description>
</MIUI-Theme>'''
mask_im=rgba(tint(np.ones_like(X)),mask)
mask_black=rgba(np.zeros((*X.shape,3),dtype='f'),mask)
folder_cover=Image.new('RGBA',(N,N),(0,0,0,0))
folder_light=Image.alpha_composite(plate,rgba(tint(.85+0*X),mask*.10))
def sized(im,s):
 return png(im if im.size==(s,s) else im.resize((s,s),Image.Resampling.LANCZOS))
buf=io.BytesIO()
with ZipFile(buf,'w',ZIP_DEFLATED) as z:
 for name,b in data.items():z.writestr(prefix+name+'.png',b)
 for bucket,dim in [('res/drawable-xxhdpi/',N),('res/drawable-nxhdpi/',168)]:
  z.writestr(bucket+'icon_background.png',sized(plate,dim))
  z.writestr(bucket+'icon_mask.png',sized(mask_black,dim))
  z.writestr(bucket+'icon_pattern.png',sized(mask_im,dim))
  z.writestr(bucket+'icon_folder.png',sized(plate,dim))
  z.writestr(bucket+'icon_folder_light.png',sized(folder_light,dim))
  z.writestr(bucket+'folder_icon_cover.png',sized(folder_cover,dim))
 z.writestr('transform_config.xml',config)
prev_full=mock.convert('RGB').resize((1080,2400),Image.Resampling.LANCZOS)
prev_small=prev_full.resize((360,800),Image.Resampling.LANCZOS)
with ZipFile(out/'Still-3.mtz','w',ZIP_DEFLATED) as z:
 z.writestr('description.xml',meta)
 z.writestr('icons',buf.getvalue())
 z.writestr('preview/preview_icons_0.png',png(prev_full))
 z.writestr('preview/preview_icons_small_0.png',png(prev_small))
with ZipFile(out/'Still-3.mtz') as z:
 assert not z.testzip() and set(z.namelist())=={'icons','description.xml','preview/preview_icons_0.png','preview/preview_icons_small_0.png'}
 ET.fromstring(z.read('description.xml'))
 with ZipFile(io.BytesIO(z.read('icons'))) as icons:
  assert not icons.testzip() and len(icons.namelist())==len(apps)+13
  ET.fromstring(icons.read('transform_config.xml'))
  for i,app,file,key,digest in rows:
   b=icons.read(prefix+file);assert hashlib.sha256(b).hexdigest()==digest
   a=Image.open(io.BytesIO(b));a.load();assert a.size==(240,240) and a.mode=='RGBA' and a.getpixel((0,0))[3]==0 and np.max(np.asarray(a)[:,:,3])>135
print(len(rows),'verified, unique:',len(set(data.values())))
sheet=Image.new('RGB',(1120,15*112),'#10212e')
for i,a in enumerate(tiles):
 a=a.resize((94,94),Image.Resampling.LANCZOS);sheet.paste(a,(i%10*112+9,i//10*112+8),a)
sheet.save(out/'All-icons.png')
def uri(a):
 return 'data:image/png;base64,'+base64.b64encode(png(a)).decode()
html='''<!doctype html><meta name="viewport" content="width=device-width, initial-scale=1"><style>*{box-sizing:border-box}body{margin:0;background:#08131c;color:#d8e6ee;font:14px system-ui}main{display:flex;align-items:center;justify-content:center;gap:22px;padding:18px}img{display:block;width:min(42vw,260px);border-radius:27px}small{display:block;text-align:center;margin:12px auto;color:#a8beca;letter-spacing:.08em}</style><main>'''
for title,pic in [('VIDEO · 3:22',Image.open('build/target.png').crop((43,50,338,689))),('STILL 3 · LOCAL PREVIEW',Image.open(out/'Concept.png').resize((610,1356)))]:
 html+=f'<div><img src="{uri(pic)}"><small>{title}</small></div>'
(out/'Compare.html').write_text(html+'</main>',encoding='utf8')
