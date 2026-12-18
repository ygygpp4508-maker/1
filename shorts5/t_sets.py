import sys; sys.path.insert(0,'.')
from sets import *
which=sys.argv[1]
reset((540,960),samples=8)
if which=="field":
    sky(); sun(rot=(R(50),0,R(140)))
    school_field(); stand_roof((-36,0,0))
    crowd_in_stand((-36,0,0),n=18)
    Char("h",SPEC["hajun"],loc=(-3,0,0),rot=-90); Char("r",SPEC["ryujin"],loc=(3,0,0),rot=90,expr="smirk")
    camera((0,-22,6),(0,0,2),lens=30)
elif which=="street":
    sky(); sun(rot=(R(55),0,R(-30)))
    neighborhood(); bungeoppang_stall((-2,-3.5,0.3)); bus_stop((7,-4.5,0.3)); clothesline((-9,-5,0.3))
    car((5,2,0),rot=90)
    Char("h",SPEC["hajun"],loc=(1,-3,0.3)); Char("s",SPEC["somi"],loc=(3,-3,0.3),expr="happy")
    camera((0,-16,3),(0,4,4),lens=26)
elif which=="hall":
    hallway([("1위  류진  ⚡번개","gold"),("2위  김도현  불꽃",""),("3위  박서윤  바람",""),("···","dots"),("312위  하준  1cm 뜨기","last")])
    sky(); Char("h",SPEC["hajun"],loc=(-1.5,1.5,0),rot=200)
    camera((0,-3.5,2.4),(0,4,3.2),lens=24)
elif which=="class":
    classroom(); sky()
    c=Char("r",SPEC["ryujin"],loc=(0,0,0.0),expr="smirk")
    camera((4,-7,3.5),(0,2,2),lens=24)
elif which=="room":
    bedroom(); cup((2.4,3.6,1.66))
    Char("h",SPEC["hajun"],loc=(1.6,1.8,0),rot=180,expr="angry")
    camera((-1,-4,3),(2,3,2),lens=26)
elif which=="hosp":
    hospital(); baby_basket((-3,2.2,1.05)); baby_basket((3,2.2,1.05),lift=0.1)
    Char("d",SPEC["doctor"],loc=(1.5,0.5,0)); Char("n",SPEC["nurse"],loc=(4.8,0.6,0)); Char("m",SPEC["mom"],loc=(-1.2,0.3,0),expr="worried")
    camera((0,-8,3.6),(1,2,2),lens=26)
elif which=="island":
    sky(top="#3a4f9a",hor="#ff9a5a",bottom="#ffcf8a"); sun(rot=(R(82),0,R(-60)),energy=3,color=(1,0.7,0.45))
    school_field(stands=False); sky_island((0,0,18))
    camera((0,-40,12),(0,0,16),lens=35)
render(f"/tmp/set_{which}.png")
