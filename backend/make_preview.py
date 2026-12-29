"""Build the original silent sample once. No user data enters the encoder."""
import math
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from imageio_ffmpeg import get_ffmpeg_exe

W,H=960,540
font=lambda size:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',size)
small,headline,body=font(16),font(72),font(24)
base=Image.new('RGB',(W,H))
pen=ImageDraw.Draw(base)
for y in range(H):
    pen.line((0,y,W,y),fill=(20+y//35,17+y//34,42+y//15))
encoder=subprocess.Popen([get_ffmpeg_exe(),'-loglevel','error','-f','rawvideo','-pix_fmt','rgb24',
    '-s','960x540','-r','24','-i','-','-an','-c:v','libvpx-vp9','-deadline','realtime',
    '-cpu-used','5','-threads','3','-pix_fmt','yuv420p','-crf','29','-b:v','0','/sample.webm'],stdin=subprocess.PIPE)
for n in range(144):
    t=n/144
    phase=2*math.pi*t
    pulse=(1-math.cos(phase))/2
    image=base.copy()
    glow=Image.new('L',image.size)
    g=ImageDraw.Draw(glow)
    x=695+int(22*math.sin(phase))
    g.ellipse((x-160,50,x+160,380),fill=int(92+82*pulse))
    g.ellipse((x-170,379,x+170,436),fill=255)
    image.paste((206,139,254),(0,0,W,H),glow.filter(ImageFilter.GaussianBlur(66)))
    d=ImageDraw.Draw(image)
    d.line((0,414,W,414),fill='#77648e')
    d.ellipse((x-150,395,x+150,452),fill='#231834')
    d.ellipse((x-84,388,x+84,431),fill='#9984b0')
    d.ellipse((x-84,384,x+84,425),fill='#e6d7f2')
    d.rounded_rectangle((x-14,206,x+14,407),radius=10,fill='#b09cbe')
    d.rectangle((x-11,215,x-4,404),fill='#fff3ff')
    y=int(236-24*pulse)
    d.pieslice((x-138,y-138,x+138,y+138),180,360,fill='#f6f1ff')
    d.ellipse((x-138,y-19,x+138,y+19),fill='#c8abcd')
    d.ellipse((x-126,y-15,x+126,y+15),fill=(255,204+int(44*pulse),150+int(70*pulse)))
    d.text((52,45),'F R A M E W E L L    /    S I M U L A T E D',font=small,fill='#dbc9ff')
    d.text((50,174-int(8*pulse)),'Luna lamp',font=headline,fill='white')
    d.text((56,282),'A softer end to the day.',font=body,fill='#e1cff5')
    d.text((54,470),'FICTIONAL PRODUCT     •     SAMPLE FILM',font=small,fill='#c6b6e6')
    d.line((54,507,54+850*t,507),width=3,fill='#d5b3ff')
    encoder.stdin.write(image.tobytes())
encoder.stdin.close()
if encoder.wait():
    raise RuntimeError('Preview encoding failed')
