# python kontakt.py ut.png höjd fil...  – kontaktkarta över färdiga bilder
import sys; from PIL import Image
h=int(sys.argv[2]); L=[Image.open(f).convert('RGB') for f in sys.argv[3:]]; L=[i.resize((round(i.width*h/i.height),h),Image.LANCZOS) for i in L]; rad=[]; b=0; cur=[]
for i in L:
    if b+i.width>1980: rad.append(cur); cur=[]; b=0
    cur.append(i); b+=i.width+8
rad.append(cur); W=max(sum(i.width+8 for i in r) for r in rad); S=Image.new('RGB',(W,(h+8)*len(rad)),'white')
for y,r in enumerate(rad):
    x=0
    for i in r: S.paste(i,(x,y*(h+8))); x+=i.width+8
S.save(sys.argv[1]); print(S.size)
