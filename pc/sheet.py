# sheet.py OUT.png DIR [columns]: all pictures of a run on one sheet
import sys,glob,os
from PIL import Image,ImageDraw
fs=sorted(glob.glob(sys.argv[2]+'/*.ppm'));c=int(sys.argv[3]) if len(sys.argv)>3 else 4;w,h=320,240
im=Image.new('RGB',(w*c,(h+12)*((len(fs)+c-1)//c)));d=ImageDraw.Draw(im)
for i,f in enumerate(fs):x,y=i%c*w,i//c*(h+12);im.paste(Image.open(f),(x,y+12));d.text((x+2,y),os.path.basename(f)[:-4],fill=(255,255,0))
im.save(sys.argv[1])
