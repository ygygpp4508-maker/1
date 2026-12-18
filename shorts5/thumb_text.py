from PIL import Image, ImageDraw, ImageFont, ImageFilter
im=Image.open('/root/work/s5/thumb_raw.png').convert('RGB')
W,H=im.size
d=ImageDraw.Draw(im)
F='/root/work/s5/fonts/BlackHanSans-Regular.ttf'
def ctext(y,txt,size,fill,stroke=16):
    f=ImageFont.truetype(F,size); w=d.textlength(txt,font=f)
    d.text(((W-w)/2+8,y+10),txt,font=f,fill=(0,0,0),stroke_width=stroke,stroke_fill=(0,0,0))
    d.text(((W-w)/2,y),txt,font=f,fill=fill,stroke_width=stroke,stroke_fill=(15,10,30))
ctext(120,"꼴찌 능력",150,(255,255,255))
ctext(300,"1cm 뜨기의",190,(255,216,74))
ctext(520,"진짜 정체",190,(200,150,255))
# small tag bottom
f=ImageFont.truetype(F,70)
txt="랭킹 312위에서 1위로"
w=d.textlength(txt,font=f)
d.rounded_rectangle([(W-w)/2-40,H-300,(W+w)/2+40,H-190],30,fill=(255,216,74))
d.text(((W-w)/2,H-292),txt,font=f,fill=(30,20,10))
im.save('/mnt/project-files/5편_1cm_뜨기_능력이_최강인_세상/thumbnail/썸네일.jpg',quality=92)
