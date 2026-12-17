from references import *
from zipfile import ZipFile
import io,base64,json
root=Path('Still-3')
def uri(im):
 buf=io.BytesIO();im.save(buf,'PNG')
 return 'data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()
refs=sample()
with open(root/'Video.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['tile','time','p20','p95','spread']);w.writerows([t[:-1] for t in refs])
h='''<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><style>
*{box-sizing:border-box}body{margin:0;color:var(--text,#8295a5);font:14px system-ui}main{max-width:750px;margin:auto;padding:6px 0}
h2{display:none}p{color:inherit;margin:0 0 14px;line-height:1.45}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(80px,1fr));gap:10px 6px}figure{color:#ddebf3;margin:0;text-align:center;padding:8px 0;background:#111f2b;border-radius:12px}figure img{width:58px;border-radius:11px}small{display:block;color:#abbfcc;font-size:11px;margin:4px auto}b{font-weight:550;font-size:12px}button,input{font:inherit;color:#deebfa;background:#172937;border:1px solid #405463;padding:7px 10px;border-radius:9px}button{cursor:pointer}nav{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0}input{min-width:110px;width:155px}.deck{display:grid;grid-template-columns:repeat(auto-fit,minmax(var(--cell,61px),1fr));padding:8px 4px;background:#10212e;border-radius:14px}.deck button{padding:5px 0;border:0;background:none;display:grid;justify-items:center}.deck button:hover{outline:1px solid #aac8dc}.deck img{display:block;width:var(--size,48px)}.deck small{font-size:10px;color:#c1d3df;margin:2px 0 0}.light .deck{background:#96acb3}.light .deck small{color:#152839}#focus{display:flex;align-items:center;gap:8px;min-height:105px;overflow-wrap:anywhere}#focus img{padding:8px;width:96px;background:#10212e;border-radius:13px}#focus img+img{background:#96acb3}#focus span{font-size:12px;min-width:0}</style>'''
refhtml=h+'<main><h2>35 tiles from the video</h2><p>Each crop shows the darker and brighter tones inside the tile on a 0–255 scale (20th and 95th percentiles). Times identify the source frames.</p><section>'
for name,t,lo,hi,d,im in refs:
 refhtml+=f'<figure><img src="{uri(im)}"><br><b>{name}</b><small>{lo} – {hi}</small><small>{t}</small></figure>'
(root/'Reference.html').write_text(refhtml+'</section></main>',encoding='utf8')
rows=list(csv.reader(open(root/'Coverage.csv')))[1:]
zip=ZipFile(io.BytesIO(ZipFile(root/'Still-3.mtz').read('icons')))
stats=[];imgs=[]
for i,component,file,*_ in rows:
 im=Image.open(io.BytesIO(zip.read('res/drawable-xxhdpi/'+file)))
 samples=[]
 for sz in (32,48,64):
  for bg in ('#10212e','#96acb3'):
   b=Image.new('RGBA',(sz,sz),bg);b.alpha_composite(im.resize((sz,sz),Image.Resampling.LANCZOS))
   lo,hi=measurements(b);samples.append(int(hi-lo))
 stats.append([int(i)+1,component]+samples)
 imgs.append([int(i)+1,component,uri(im.resize((132,132),Image.Resampling.LANCZOS))])
with open(root/'Contrast.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['number','component','32 dark','32 light','48 dark','48 light','64 dark','64 light']);w.writerows(stats)
print(sorted([(t[4],t[5],t[0]) for t in stats])[:18])
html=h+'''<main><h2>Still 3 · All 141 icons</h2><p>Tap an icon to inspect it on both backgrounds. Numbers match the contrast report.</p>
<nav><button id="mode">Light background</button><button id="size">48 px</button><button id="sort">Lowest contrast first</button><input aria-label="Find app" placeholder="App or number" id="query"></nav><div id="focus"></div><div class="deck"></div></main>
<script>const icons=ICONS,spreads=STATS,deck=document.querySelector('.deck'),query=document.querySelector('#query'),mode=document.querySelector('#mode'),size=document.querySelector('#size'),sort=document.querySelector('#sort');let px=48,low=false,light=false;
function inspect([id,key,img]){let box=document.querySelector('#focus');box.innerHTML='<img src="'+img+'"><img src="'+img+'"><span><b>'+id+' · '+key.split('/')[0]+'</b><br>Dark / light spread at '+px+' px<br>'+spreads[id-1].slice(2+(px-32)/8,4+(px-32)/8).join(' / ')+'</span>'}
function render(){let list=icons.filter(([id,key])=>key.toLowerCase().includes(query.value.toLowerCase())||id+''===query.value);let c=2+(px-32)/8+Number(light);if(low)list.sort((a,b)=>spreads[a[0]-1][c]-spreads[b[0]-1][c]);deck.replaceChildren();deck.style.setProperty('--size',px+'px');deck.style.setProperty('--cell',(px+12)+'px');for(const item of list){let b=document.createElement('button');b.title=item[1];b.innerHTML='<img alt="'+item[1]+'" src="'+item[2]+'"><small>'+item[0]+'</small>';b.onclick=()=>inspect(item);deck.append(b)}if(list.length)inspect(list[0]);else document.querySelector('#focus').textContent='No match'}
query.oninput=render;mode.onclick=()=>{light=!light;document.body.classList.toggle('light',light);mode.textContent=light?'Dark background':'Light background';render()};size.onclick=()=>{px=px===48?32:px===32?64:48;size.textContent=px+' px';render()};sort.onclick=()=>{low=!low;sort.textContent=low?'Original order':'Lowest contrast first';render()};render();inspect(icons[104]);</script>'''
(root/'Gallery.html').write_text(html.replace('STATS',json.dumps(stats)).replace('ICONS',json.dumps(imgs)),encoding='utf8')
