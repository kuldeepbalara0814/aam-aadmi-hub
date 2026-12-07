from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
H=os.path.dirname(os.path.abspath(__file__)); F=H+"/../../fonts/Mukta-ExtraBold.ttf"
g=Image.open(H+"/google.png").convert("RGB")
bg=g.resize((1080,int(g.height*1080/g.width))).crop((0,0,1080,1920)).filter(ImageFilter.GaussianBlur(6))
bg=Image.blend(bg,Image.new("RGB",(1080,1920),(190,10,25)),0.78); d=ImageDraw.Draw(bg)
def f(s): return ImageFont.truetype(F,s,layout_engine=ImageFont.Layout.RAQM)
def txt(y,t,s,col,x=480,maxw=840,st=10):
    while d.textlength(t,font=f(s))>maxw: s-=4
    d.text((x,y),t,font=f(s),fill=col,anchor="mm",stroke_width=st,stroke_fill=(15,5,5))
d.rounded_rectangle((60,235,470,345),55,fill=(255,208,0)); d.text((265,290),"ठगी अलर्ट",font=f(66),fill=(15,5,5),anchor="mm")
txt(470,"अस्पताल का",150,"white"); txt(650,"नंबर नकली?",170,(255,216,0))
bar=g.crop((0,0,850,135)).resize((840,133)); d.rounded_rectangle((54,770,906,915),30,fill="white"); bg.paste(bar,(60,776))
d.rounded_rectangle((430,1010,930,1450),44,fill=(255,216,0),outline=(15,5,5),width=10)
for y,t,s,c in ((1090,"एक APK",100,(15,5,5)),(1235,"खाता",140,(200,0,20)),(1370,"खाली!",140,(200,0,20))):
    d.text((680,y),t,font=f(s),fill=c,anchor="mm")
bg.save(H+"/cover.png")
