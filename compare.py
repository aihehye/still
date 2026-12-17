from pathlib import Path
import base64,io,csv,zipfile
from PIL import Image
import numpy as np
def url(data):return 'data:image/png;base64,'+base64.b64encode(data).decode()
def pic(a):
 b=io.BytesIO();a.save(b,format='PNG');return url(b.getvalue())
ref=pic(Image.open('build/target.png').crop((43,50,338,689)))
w=Image.open('Still-3/Mist.png').resize((440,978));wide=Image.new('RGB',(1320,978));wide.paste(w,(440,0));flip=w.transpose(Image.Transpose.FLIP_LEFT_RIGHT);wide.paste(flip);wide.paste(flip,(880,0));wall=pic(wide)
def strip(folder):
 z=zipfile.ZipFile(io.BytesIO(zipfile.ZipFile(folder+'/'+folder+'.mtz').read('icons')))
 rows=list(csv.reader(open(folder+'/Coverage.csv')))[1:]
 sheet=Image.new('RGBA',(240*7,480))
 for n,i in enumerate([125,36,74,134,95,104,77,13,9,15,106,4,1,119]):
  im=Image.open(io.BytesIO(z.read('res/drawable-xxhdpi/'+rows[i][2])))
  sheet.paste(im,(240*(n%7),240*(n//7)))
 a=np.asarray(Image.open(io.BytesIO(z.read('res/drawable-xxhdpi/icon_background.png'))))
 y,x=np.mgrid[-1:1:240j,-1:1:240j]
 print(folder,np.median(a[:,:,3][x*x+y*y<.5])/255)
 return pic(sheet)
a,b=strip('Still-2'),strip('Still-3')
icons=''
for j in range(14):
 x,y=(470+280*(j%2),704+276*(j//2)) if j<10 else (229+(j-10)*254,2464)
 icons+=f'<i style="left:{x/12.2}%;top:{y/27.12}%;width:{(224 if j<10 else 202)/12.2}%;background-position:{(j%7)*100/6}% {j//7*100}%"></i>'
html="""<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><style>
*{box-sizing:border-box}body{background:#080f15;color:#d6e4ee;margin:0;font:14px system-ui}main{max-width:570px;margin:auto;padding:14px}
section{display:flex;gap:4%;align-items:end}article{width:48%;text-align:center}header{font-size:11px;letter-spacing:1.6px;margin:6px 0 13px}img,.phone{width:100%;aspect-ratio:1220/2712;display:block;position:relative;overflow:hidden;border-radius:11%/5%}
.phone{background:url(WALL) center/300% 100%;container-type:inline-size}i{position:absolute;transform:translate(-50%,-50%);aspect-ratio:1;background-image:url(NEW);background-size:700% 200%}.old i{background-image:url(OLD)}
.dock,.search{position:absolute;border:1px solid #ceeaff15;background:#97b7cb10;border-radius:10cqw;left:6.7%;width:86.6%;top:85.47%;height:10.77%}.search{width:18.2%;left:40.9%;top:80.24%;height:2.9%;font-size:3.3cqw;display:grid;place-items:center;color:#c2d3dd}
footer{display:flex;align-items:center;gap:10px;margin-top:16px;flex-wrap:wrap}input{flex:1;min-width:65px;accent-color:#b4d3e2}button{color:inherit;background:#172733;padding:8px 12px;border:1px solid #334656;border-radius:18px;cursor:pointer}label,button{font:12px system-ui}
</style><main><section><article><header>VIDEO · 3:22</header><img alt="Video reference" src="REF"></article><article><header id="version">STILL 3 · PREVIEW</header><div class="phone" id="phone"><div class="dock"></div><div class="search">⌕ Search</div>ICONS</div></article></section>
<footer><label for="shift">Move wallpaper</label><input id="shift" type="range" min="-55" max="55" value="0"><button id="swap">Show Still 2</button><button id="reset">Reset</button></footer></main>
<script>
const phone=document.querySelector('#phone'),slider=document.querySelector('#shift'),swap=document.querySelector('#swap');
function update(){phone.style.backgroundPosition=(50-slider.value/2)+'% center';const old=phone.classList.contains('old');swap.textContent=old?'Show Still 3':'Show Still 2';document.querySelector('#version').textContent=old?'STILL 2 · SAME WALLPAPER':'STILL 3 · PREVIEW'}
slider.oninput=update;swap.onclick=()=>{phone.classList.toggle('old');update()};document.querySelector('#reset').onclick=()=>{slider.value=0;phone.classList.remove('old');update()}
</script>"""
html=html.replace('ICONS',icons).replace('SAME WALLPAPER','SAME BACKDROP').replace('WALL)',wall+')').replace('NEW)',b+')').replace('OLD)',a+')').replace('REF"',ref+'"')
Path('Still-3/Compare.html').write_text(html,encoding='utf8')
cards=[]
for title,src,coords,size in [
 ('Video · 3:22','build/target.png',[(155,218),(155,285),(223,352),(155,420)],32),
 ('Still 2','Still-2/Concept.png',[(470,704),(470,980),(750,1256),(470,1532)],133),
 ('Still 3','Still-3/Concept.png',[(470,704),(470,980),(750,1256),(470,1532)],133)]:
 im=Image.open(src)
 cards.append('<article><h3>'+title+'</h3>'+''.join('<img alt="'+name+'" src="'+pic(im.crop((x-size,y-size,x+size,y+size)))+'">' for name,(x,y) in zip(['Notion','Keep','X','Instagram'],coords))+'</article>')
Path('Still-3/Details.html').write_text("""<!doctype html><meta name="viewport" content="width=device-width, initial-scale=1"><style>*{box-sizing:border-box}body{margin:0;background:#09131b;color:#c0d1da;font:14px system-ui}main{display:flex;justify-content:center;gap:clamp(10px,3vw,28px);padding:14px 0 22px}h3{text-align:center;font:500 14px system-ui;margin:0 0 14px}article:last-child h3{color:white;font-weight:700}img{display:block;width:min(28vw,132px);margin-top:6px;border-radius:12px}</style><main>"""+''.join(cards)+'</main>',encoding='utf8')
