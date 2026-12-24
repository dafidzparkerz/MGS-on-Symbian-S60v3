#!/usr/bin/env python3
"""icon.py PICTURE [x y size]: the icon, cut from a picture of the running game (Snake's portrait on the codec screen, 320 x 240, taken with a `shot` line of pc/go.sh) and only scaled.
The picture comes from the owner's disc: neither it nor symbian/data/icon.bmp belongs in anything published."""
import os,sys
from PIL import Image,ImageDraw
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../symbian/data/'); a=[int(v) for v in sys.argv[2:5]] or [236,46,54]; n=68; S=4
Image.open(sys.argv[1]).convert('RGB').crop((a[0],a[1],a[0]+a[2],a[1]+a[2])).resize((n,n),Image.LANCZOS).save(D+'icon.bmp')
m=Image.new('L',(n*S,n*S)); ImageDraw.Draw(m).rounded_rectangle((3*S,3*S,(n-3)*S-1,(n-3)*S-1),13*S,fill=255); m.resize((n,n),Image.LANCZOS).save(D+'icon_mask.bmp')
