from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parent
im=Image.new("RGB",(1200,340),"#040008");d=ImageDraw.Draw(im)
for x in range(20,1200,40):d.line((x,0,x,340),fill="#1b1221")
for y in range(20,340,40):d.line((0,y,1200,y),fill="#1b1221")
for y in range(1,340,8):d.line((0,y,1200,y),fill="#100b16")
for xy in [[(20,55),(20,20),(243,20)],[(957,20),(1180,20),(1180,55)],[(20,283),(20,320),(243,320)],[(957,320),(1180,320),(1180,283)]]:d.line(xy, fill="#aaff00",width=3)
fontdir=Path(r"C:\Windows\Fonts")
def font(size,bold=False):return ImageFont.truetype(str(fontdir/("consolab.ttf" if bold else "consola.ttf")),size)
def text(x,y,s,size,c,bold=False):d.text((x,y),s,font=font(size,bold),fill=c)
text(42,31,"ESQUIZOAI // SUB VELUM",16,"#aaff00");text(925,31,"BUILD : v0.6 / LAB",16,"#ffb000")
# Three offset layers represent the caption under perturbation; not random noise.
text(46,70,"LA HIJA",91,"#ff2020",True);text(38,66,"LA HIJA",91,"#00b32c",True);text(42,68,"LA HIJA",91,"#fff0f0",True)
d.rectangle((41,117,445,119),fill="#aaff00")
d.line((42,172,521,172),fill="#00ff41",width=2)
text(42,187,"INTELIGENCIA LOCAL.",23,"#aaff00",True)
text(42,226,"Recursos limitados / preguntas sin límite.",17,"#fff0f0")
text(42,275,"EL LOKO AKRATA × PSYCHO-DOT + ...",15,"#ffb000")
left=[(630,97),(630,142),(630,187),(630,232),(630,277)]
mid=[(770,107),(770,167),(770,232)]
right=[(930,82),(930,137),(930,192),(930,252),(930,307)]
end=[(1035,152),(1035,207),(1035,262)]
for i,j,k in [(0,0,0),(1,0,1),(2,1,1),(3,2,2),(4,2,3),(0,1,3),(4,1,0),(1,2,4),(3,0,4)]:
    d.line((left[i],mid[j],right[k]),fill="#237544",width=2)
for i,j in [(0,0),(1,0),(2,1),(3,1),(4,2)]:
    a,b=right[i],end[j]
    for t in range(0,10,2):
        def pt(k):return (a[0]+(b[0]-a[0])*k/10,a[1]+(b[1]-a[1])*k/10)
        d.line((pt(t),pt(t+1)),fill="#ffb000",width=2)
for pts,r in [(left,7),(mid,11),(right,7)]:
    for x,y in pts:d.ellipse((x-r,y-r,x+r,y+r),fill="#040008",outline="#aaff00",width=3)
for x,y in end:d.rectangle((x-9,y-9,x+9,y+9),fill="#040008",outline="#ffb000",width=2)
text(630,310,"49 > 16 > 24",13,"#aaff00")
text(767,310,"CPU / 1208",13,"#fff0f0")
text(1032,298,"VOZ: PILOTO",13,"#ffb000")
im.save(p/"hija.png")
