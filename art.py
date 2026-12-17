from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import io,resvg_py,numpy as np,cv2
from xml.etree import ElementTree as ET
def vector(file):
 root=ET.parse(file).getroot()
 for n in root.iter():n.attrib.update({k.split('}')[-1]:v for k,v in n.attrib.items()})
 if root.tag!='vector':return
 def visit(el):
  s=''
  for node in el:
   a=node.attrib
   if node.tag=='group':
    x=a.get('pivotX','0');y=a.get('pivotY','0')
    s+=f"""<g transform="translate({a.get('translateX',0)} {a.get('translateY',0)}) translate({x} {y}) rotate({a.get('rotation',0)}) scale({a.get('scaleX',1)} {a.get('scaleY',1)}) translate({-float(x)} {-float(y)})">{visit(node)}</g>"""
   if node.tag=='path':
    def color(k):
     if k not in a:return 'none'
     v=a[k];return '#'+v[-6:] if v.startswith('#') else 'white'
    s+=f"""<path d="{a.get('pathData','')}" fill="{color('fillColor')}" fill-opacity="{a.get('fillAlpha',1)}" fill-rule="{'evenodd' if a.get('fillType')=='1' else 'nonzero'}" stroke="{color('strokeColor')}" stroke-width="{a.get('strokeWidth',0)}"/>"""
  return s
 return Image.open(io.BytesIO(resvg_py.svg_to_bytes(svg_string=f"""<svg xmlns="http://www.w3.org/2000/svg" width="640" height="640" viewBox="0 0 {root.get('viewportWidth')} {root.get('viewportHeight')}">{visit(root)}</svg>""")))
def get(i,key):
 f=Path('build/art')/str(i)
 for ext in ['xml','png']:
  p=f/(key+'.'+ext)
  if not p.exists():continue
  try:
   a=vector(p) if ext=='xml' else Image.open(p)
   if a and a.getbbox():return a.convert('RGBA')
  except Exception:pass
def sheet():
 im=Image.new('RGB',(10*132,15*57),'#555660');d=ImageDraw.Draw(im)
 for i in range(141):
  x=i%10*132;y=i//10*57
  d.text((x,y),str(i))
  for j,k in enumerate(['monochrome','foreground','main']):
   a=get(i,k)
   if not a and j==1:a=get(i,'bitmap') or get(i,'inset') or get(i,'animated-vector')
   if not a:continue
   a=a.crop(a.getbbox());a.thumbnail((36,36))
   im.paste(a,(x+18+j*37,y+11),a)
 im.save('build/check.png')
if __name__=='__main__':sheet()
