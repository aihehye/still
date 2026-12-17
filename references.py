from PIL import Image
import numpy as np,csv
from pathlib import Path
def measurements(a):
 y=np.asarray(a.convert("L"))
 # Sample the inner 84 percent of the tile to reduce corner and wallpaper contamination.
 b=int(round(y.shape[0]*.08));y=y[b:-b,b:-b]
 return np.percentile(y,[20,95]).round().astype(int)
def sample():
 samples=[]
 def add(file,stamp,names,xy,r):
  src=Image.open('build/'+file+'.png')
  for name,(x,y) in zip(names.split('|'),xy,strict=True):
   im=src.crop((x-r,y-r,x+r,y+r))
   low,high=measurements(im)
   samples.append((name,stamp,low,high,high-low,im))
 add('target','3:22','Notion|Layers|Keep|LocalSend|Waze|X|Instagram|TikTok|Studio|YouTube|WhatsApp|Messages|Chrome|Spotify',[(x,y) for y in [218,285,352,420,487] for x in [155,223]]+[(x,632) for x in [98,161,224,288]],26)
 add('399','6:39','Settings|Finance|Sports|Travel',[(99,43),(170,43),(99,114),(170,114)],28)
 add('1028','17:08','Amazon|News|Cube|Files|Heart|List',[(x,y) for y in [69,143,217] for x in [104,179]],29)
 add('389.4','6:29','Amex|bet365|CIBC|Yahoo|Scotia',[(75,193),(138,193),(201,192),(75,256),(138,255)],25)
 add('393','6:33','Netflix|TSN|Prime Video',[(71,191),(137,190),(202,189)],26)
 add('396','6:36','Uber Eats|Uber|Air Canada',[(68,188),(136,188),(204,188)],27)
 return samples
if __name__=='__main__':
 for t in sample():print(*t[:-1])
