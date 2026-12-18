import sys; sys.path.insert(0,'.')
from lib import *
reset((960,540),samples=12)
sky(); sun(); ground(color="#b9a27a")
names=["hajun","ryujin","somi","mom","doctor","nurse","coach"]
ex=["normal","smirk","happy","sad","surprised","normal","angry"]
for i,n in enumerate(names):
    c=Char(n,SPEC[n],loc=(-6+i*2,0,0),expr=ex[i])
    if i==1: c.pose(armR=(0,0,R(0)) ,head=(0,0,10))
for i in range(4):
    Char("s%d"%i,student(i),loc=(-4.5+i*3,4,0),expr="laugh")
camera((0,-14,3.2),(0,0,1.6),lens=35)
render("/tmp/chars.png")
