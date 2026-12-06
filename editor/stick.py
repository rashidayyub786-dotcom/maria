# Maria Editor Agent — 3D-shaded stickman Shorts. usage: python3 stick.py spec.json voice.mp3 out.mp4 [ffmpeg] [font]
import sys,json,math,random,subprocess,wave,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
spec=json.load(open(sys.argv[1]));VOICE=sys.argv[2];OUT=sys.argv[3]
FF=sys.argv[4] if len(sys.argv)>4 else 'ffmpeg';FONT=sys.argv[5] if len(sys.argv)>5 else '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
W,H,FPS=1080,1920,30;FLOOR=1500
def dur(p):
    r=subprocess.run([FF,'-i',p],capture_output=True,text=True).stderr;t=r.split('Duration: ')[1].split(',')[0].split(':');return int(t[0])*3600+int(t[1])*60+float(t[2])
VD=dur(VOICE);D=VD+1.4
lines=[s['text'] for s in spec['scenes']];w=[max(10,len(l)) for l in lines];tot=sum(w);t=0.25;T=[]
for x in w:d=(VD-0.25)*x/tot;T.append((t,t+d));t+=d
F=lambda s:ImageFont.truetype(FONT,s);ease=lambda x:1-(1-max(0,min(1,x)))**3
S,C,PI=math.sin,math.cos,math.pi
def sh(c,k):return tuple(max(0,min(255,int(v*k))) for v in c)
BODY=(235,238,245)
def limb(d,a,b,th,col):
    d.line([a,b],fill=sh(col,.55),width=th+6);[d.ellipse([p[0]-(th+6)/2,p[1]-(th+6)/2,p[0]+(th+6)/2,p[1]+(th+6)/2],fill=sh(col,.55)) for p in (a,b)]
    d.line([a,b],fill=col,width=th);[d.ellipse([p[0]-th/2,p[1]-th/2,p[0]+th/2,p[1]+th/2],fill=col) for p in (a,b)]
    o=th*0.22;d.line([(a[0]-o,a[1]-o),(b[0]-o,b[1]-o)],fill=sh(col,1.12),width=max(3,th//3))
def ball(d,c,r,col):
    for k in range(14,0,-1):
        f=k/14;rr=r*f;cx=c[0]-r*0.25*(1-f);cy=c[1]-r*0.3*(1-f)
        d.ellipse([cx-rr,cy-rr,cx+rr,cy+rr],fill=sh(col,0.6+0.5*(1-f)))
def P(o,ang,L):return (o[0]+L*S(ang),o[1]+L*C(ang))   # ang 0 = straight down
def fig(d,hip,torso=0.0,arms=((0.3,0.2),(-0.3,-0.2)),legs=((0.1,0),(-0.1,0)),col=BODY,shadow=True,scale=1.0,prop=None):
    k=scale;neck=(hip[0]+170*k*S(torso),hip[1]-170*k*C(torso));head=(neck[0]+60*k*S(torso),neck[1]-60*k*C(torso))
    if shadow:d.ellipse([hip[0]-110*k,FLOOR-14,hip[0]+110*k,FLOOR+14],fill=(0,0,0,70))
    J={}
    for i,(a1,a2) in enumerate(legs):
        kn=P(hip,a1,112*k);ft=P(kn,a1+a2,112*k);J['leg%d'%i]=(kn,ft)
    for i,(a1,a2) in enumerate(arms):
        el=P(neck,a1,92*k);hd=P(el,a1+a2,88*k);J['arm%d'%i]=(el,hd)
    th=int(26*k)
    kn,ft=J['leg1'];limb(d,hip,kn,th,sh(col,.85));limb(d,kn,ft,th,sh(col,.85))
    el,hd=J['arm1'];limb(d,neck,el,th-4,sh(col,.85));limb(d,el,hd,th-4,sh(col,.85))
    limb(d,hip,neck,th+8,col)
    kn,ft=J['leg0'];limb(d,hip,kn,th,col);limb(d,kn,ft,th,col)
    if prop:prop(d,J)
    el,hd=J['arm0'];limb(d,neck,el,th-4,col);limb(d,el,hd,th-4,col)
    ball(d,head,50*k,col);return J,head
TINT=random.Random(spec.get('seed',7)).choice([(1,1,1),(1.1,0.95,0.9),(0.9,1,1.1),(1.05,0.9,1.1),(0.95,1.08,0.95)])
def room(im,d,c1,c2,fl):
    c1=sh(c1,1)*0+tuple(min(255,int(a*b)) for a,b in zip(c1,TINT));c2=tuple(min(255,int(a*b)) for a,b in zip(c2,TINT))
    a=np.linspace(0,1,FLOOR)[:,None,None];top=(np.array(c1)*(1-a)+np.array(c2)*a)
    im.paste(Image.fromarray(np.repeat(top,W,1).astype('uint8')),(0,0))
    b=np.linspace(0,1,H-FLOOR)[:,None,None];fb=(np.array(fl)*(1-0.4*b));im.paste(Image.fromarray(np.repeat(fb,W,1).astype('uint8')),(0,FLOOR))
    for x in range(-600,W+600,180):d.line([(W/2+(x-W/2)*0.35,FLOOR),(x,H)],fill=sh(fl,.85),width=3)
def box(d,x0,y0,x1,y1,col,depth=30):
    d.polygon([(x0,y0),(x0+depth,y0-depth),(x1+depth,y0-depth),(x1,y0)],fill=sh(col,1.2));d.polygon([(x1,y0),(x1+depth,y0-depth),(x1+depth,y1-depth),(x1,y1)],fill=sh(col,.7))
    d.rectangle([x0,y0,x1,y1],fill=col)
def walk(t,sp=6,amp=0.5):
    s=S(t*sp);return dict(arms=((-amp*s,0.3),(amp*s,0.3)),legs=((amp*s,max(0,-s)*0.6),(-amp*s,max(0,s)*0.6)))
# ---------- scenes ----------
def sc_alarm(im,d,u,t):
    room(im,d,(40,50,95),(90,80,140),(70,55,60));box(d,520,1260,1000,1400,(150,90,70));d.rectangle([520,1220,1000,1262],fill=(240,240,250))
    box(d,140,1330,300,1500,(120,80,60),20);sk=8*S(t*60) if (t%1)<0.6 else 0
    ball(d,(220+sk,1270),48,(230,60,60));d.ellipse([196+sk,1246,244+sk,1294],fill=(250,250,250));d.line([(220+sk,1270),(220+sk,1252)],fill=(20,20,20),width=4);d.line([(220+sk,1270),(234+sk,1272)],fill=(20,20,20),width=4)
    if (t%1)<0.6:
        for r in (70,95):d.arc([220-r,1270-r,220+r,1270+r],200,340,fill=(255,220,80),width=6)
    fig(d,(760,1205),torso=-PI/2+0.05,arms=((-PI/2-0.2,0.4),(-PI/2-0.3,0.2)),legs=((-PI/2,0),(-PI/2,0.05)),shadow=False)
    d.rectangle([640,1150,1000,1225],fill=(90,110,200));d.text((900,1080),'Z z z',font=F(60),fill=(255,255,255,200),anchor='mm')
def sc_phone(im,d,u,t):
    room(im,d,(25,30,60),(50,40,90),(60,50,70));box(d,240,1260,840,1420,(160,60,80));box(d,240,1110,840,1270,(190,80,100),20)
    J,h=fig(d,(540,1260),torso=-0.25,arms=((PI-0.9,-1.6),(PI-1.1,-1.4)),legs=((-1.4,1.4),(-1.3,1.4)),shadow=False)
    hd=J['arm0'][1];d.rounded_rectangle([hd[0]-22,hd[1]-60,hd[0]+22,hd[1]+10],8,fill=(30,30,40));d.rectangle([hd[0]-17,hd[1]-54,hd[0]+17,hd[1]+2],fill=(120,200,255))
    for r in range(260,40,-40):d.ellipse([hd[0]-r,hd[1]-r,hd[0]+r,hd[1]+r],fill=(120,200,255,12))
def sc_drop(im,d,u,t):
    room(im,d,(60,60,70),(110,110,120),(80,80,85));fail=u>0.45
    def db(d,J):
        a=J['arm0'][1];b=J['arm1'][1];y=FLOOR-20 if fail else (a[1]+b[1])/2;x0,x1=(400,680) if fail else (a[0]-20,b[0]+20)
        d.line([(x0,y),(x1,y)],fill=(90,90,100),width=14);[box(d,x-28,y-60,x+28,y+60,(50,50,60),10) for x in (x0,x1)]
    if not fail:fig(d,(540,1275),torso=0.15+0.05*S(t*30),arms=((-0.2,0.0),(0.2,0.0)),legs=((0.5,-0.5),(-0.5,0.5)),prop=db)
    else:fig(d,(540,1300),torso=0.9,arms=((0.3,0.1),(-0.1,0.1)),legs=((0.7,-1.2),(-0.4,0.9)),prop=db);d.text((540,780),'...',font=F(120),fill=(255,255,255,180),anchor='mm')
def sc_getup(im,d,u,t):
    room(im,d,(70,90,130),(120,140,180),(90,75,70));box(d,520,1260,1000,1400,(150,90,70));d.rectangle([520,1220,1000,1262],fill=(240,240,250))
    k=ease(u*1.3);fig(d,(420+120*(1-k),1275-60*(1-k)),torso=-1.2*(1-k),arms=((0.2,0.1),(-0.2,0.1)),legs=((0.1-1.2*(1-k),1.2*(1-k)),(-0.1,0)))
    cx=420;d.ellipse([cx-110,560,cx+30,660],fill=(110,110,130));d.ellipse([cx-40,530,cx+110,650],fill=(120,120,140))
    for i in range(6):x=cx-90+i*35;y=680+((t*600+i*70)%220);d.line([(x,y),(x-8,y+30)],fill=(150,190,255),width=5)
def sc_walk(im,d,u,t):
    room(im,d,(240,170,90),(250,210,150),(120,100,80))
    off=(t*260)%360
    for x in range(-360,W+360,360):box(d,x-off+80,1100,x-off+230,1500,(200,140,90),25)
    fig(d,(540,1275+abs(S(t*6))*-10),torso=0.12,**walk(t))
def sc_stairs(im,d,u,t):
    room(im,d,(40,120,170),(140,210,230),(80,90,100))
    for i in range(7):box(d,120+i*130,1500-i*110,1080,1500-(i-1)*110 if i else 1500,(170,175,190),20)
    k=u;i=k*5;x=180+i*130;y=1276-i*110-10*abs(S(t*9))
    fig(d,(x,y),torso=0.3,**walk(t,9,0.8));ball(d,(940,420),70,(255,210,80))
def sc_lift(im,d,u,t):
    room(im,d,(30,30,40),(70,60,90),(70,70,80));k=ease((u-0.15)/0.5)
    def db(d,J):
        a=J['arm0'][1];b=J['arm1'][1];y=(a[1]+b[1])/2
        d.line([(a[0]-40,y),(b[0]+40,y)],fill=(120,120,130),width=14);[box(d,x-28,y-60,x+28,y+60,(220,170,40),10) for x in (a[0]-40,b[0]+40)]
    up=k;fig(d,(540,1275),torso=0,arms=((-0.25-(PI-0.5)*up*1.0+0.0,0.0),(0.25+(PI-0.5)*up,0.0)),legs=((0.35,-0.35),(-0.35,0.35)),prop=db)
    if k>0.95:
        for j in range(10):a=j*PI/5+t;r=330+20*S(t*8);d.line([(540+r*C(a),640+r*S(a)),(540+(r+50)*C(a),640+(r+50)*S(a))],fill=(255,220,90),width=8)
def sc_follow(im,d,u,t):
    room(im,d,(20,20,40),(60,40,100),(50,40,70));fig(d,(540,1275),torso=0,arms=((PI-0.4+0.25*S(t*8),0.2),(0.3,0.2)),legs=((0.15,0),(-0.15,0)))
def sc_laptop(im,d,u,t):
    room(im,d,(30,40,70),(60,70,110),(80,65,60));box(d,560,1230,1000,1270,(150,105,70),25);d.rectangle([600,1270,620,1500],fill=(110,80,55));d.rectangle([940,1270,960,1500],fill=(110,80,55))
    d.polygon([(700,1230),(860,1230),(880,1100),(720,1100)],fill=(40,40,50));d.polygon([(728,1222),(852,1222),(868,1110),(736,1110)],fill=(110,200,255))
    for r in range(220,30,-40):d.ellipse([800-r,1160-r,800+r,1160+r],fill=(110,200,255,10))
    ty=6*S(t*25);box(d,380,1280,560,1310,(90,90,100),10);fig(d,(470,1275),torso=0.25,arms=((1.2+0.1*S(t*25),0.3),(1.3-0.1*S(t*25+1),0.2)),legs=((1.4,-1.4),(1.3,-1.4)),shadow=False)
    for i in range(3):d.text((780+i*30,1060-((t*80+i*40)%120)),'1 0'[i] if i<3 else '',font=F(30),fill=(150,230,255,160))
def bot(d,x,y,k=1.0,t=0):
    box(d,x-55*k,y-130*k,x+55*k,y-30*k,(200,210,230),14);d.ellipse([x-30*k,y-105*k,x-10*k,y-85*k],fill=(60,220,255));d.ellipse([x+10*k,y-105*k,x+30*k,y-85*k],fill=(60,220,255))
    d.line([(x,y-130*k),(x,y-160*k)],fill=(200,210,230),width=6);ball(d,(x,y-165*k),12*k,(255,90,90));box(d,x-45*k,y-25*k,x+45*k,y+60*k,(170,180,205),12)
    d.line([(x-45*k,y),(x-90*k,y+30*k+15*S(t*10))],fill=(170,180,205),width=int(16*k));d.line([(x+45*k,y),(x+90*k,y+30*k-15*S(t*10))],fill=(170,180,205),width=int(16*k))
def sc_robot(im,d,u,t):
    room(im,d,(20,60,90),(40,110,150),(60,80,95));fig(d,(330,1275),torso=-0.05,arms=((PI-0.5,0.2),(0.3,0.2)),legs=((0.12,0),(-0.12,0)))
    bot(d,720,1390+8*S(t*6),1.3,t)
    for i in range(4):
        y=1180-((t*240+i*90)%380);d.rounded_rectangle([860,y,950,y+60],10,fill=(255,255,255,200));d.line([(875,y+20),(935,y+20)],fill=(80,80,90),width=5);d.line([(875,y+38),(915,y+38)],fill=(80,80,90),width=5)
def sc_think(im,d,u,t):
    room(im,d,(50,40,80),(90,70,130),(70,60,75));fig(d,(540,1275),torso=0.02,arms=((PI-0.3,-2.6),(0.3,0.2)),legs=((0.12,0),(-0.12,0)))
    k=ease(u*2);r=70*k
    if k>0:
        for j in range(12):a=j*PI/6+t;d.line([(540+(r+30)*C(a),760+(r+30)*S(a)),(540+(r+60)*C(a),760+(r+60)*S(a))],fill=(255,220,90,int(255*k)),width=7)
        ball(d,(540,760),r,(255,215,80));box(d,515,760+r-5,565,760+r+30,(150,150,160),5)
def sc_clock(im,d,u,t):
    room(im,d,(60,30,40),(120,60,70),(70,50,55));cx,cy=540,820;ball(d,(cx,cy),190,(240,240,245));d.ellipse([cx-165,cy-165,cx+165,cy+165],fill=(250,250,252))
    for j in range(12):a=j*PI/6;d.line([(cx+140*S(a),cy-140*C(a)),(cx+160*S(a),cy-160*C(a))],fill=(40,40,50),width=6)
    a=t*3;d.line([(cx,cy),(cx+130*S(a),cy-130*C(a))],fill=(220,40,40),width=8);a=t*0.3;d.line([(cx,cy),(cx+90*S(a),cy-90*C(a))],fill=(30,30,40),width=12)
    fig(d,(540,1300),torso=0.6,arms=((0.4,0.3),(-0.1,0.2)),legs=((0.6,-1.0),(-0.3,0.8)))
def sc_books(im,d,u,t):
    room(im,d,(40,70,60),(80,120,100),(90,75,60))
    for i,c in enumerate([(200,60,60),(60,120,200),(230,180,60),(90,170,90),(160,80,180)]):box(d,700,1500-(i+1)*55,960,1500-i*55-2,c,18)
    def bk(d,J):
        a=J['arm0'][1];b=J['arm1'][1];x=(a[0]+b[0])/2;y=(a[1]+b[1])/2;d.polygon([(x-80,y-20),(x,y),(x,y-110),(x-80,y-130)],fill=(250,250,240));d.polygon([(x+80,y-20),(x,y),(x,y-110),(x+80,y-130)],fill=(235,235,225))
    fig(d,(420,1275),torso=0.05,arms=((-1.6,-0.9),(-1.4,-1.0)),legs=((0.12,0),(-0.12,0)),prop=bk)
def sc_coins(im,d,u,t):
    room(im,d,(20,50,40),(40,100,70),(60,70,60));jx,jy=760,1500;d.rounded_rectangle([jx-110,jy-260,jx+110,jy],30,fill=(200,230,255,120),outline=(230,240,255),width=6)
    lvl=int(200*u);d.rounded_rectangle([jx-100,jy-10-lvl,jx+100,jy-10],20,fill=(240,190,40))
    for i in range(5):y=(t*700+i*150)%520+700;ball(d,(jx+(i-2)*25,min(y,jy-lvl-20)),24,(250,200,50))
    fig(d,(400,1275),torso=0.05,arms=((1.3,0.4),(0.3,0.2)),legs=((0.12,0),(-0.12,0)))
SC=dict(laptop=sc_laptop,robot=sc_robot,think=sc_think,clock=sc_clock,books=sc_books,coins=sc_coins,alarm=sc_alarm,phone=sc_phone,drop=sc_drop,getup=sc_getup,walk=sc_walk,stairs=sc_stairs,lift=sc_lift,follow=sc_follow)
KW=set(k.lower() for k in spec.get('keywords',[]));A1=(255,204,51)
def caption(d,txt,a,tt):
    words=txt.split();size=86 if len(txt)<34 else 72;f=F(size);rows=[[]]
    for wd in words:
        if rows[-1] and d.textlength(' '.join(rows[-1]+[wd]),font=f)>960:rows.append([wd])
        else:rows[-1].append(wd)
    y0=380;n=0
    for r,row in enumerate(rows):
        x=W/2-d.textlength(' '.join(row),font=f)/2
        for wd in row:
            k=ease((tt-a-n*0.09)/0.15)
            if k>0:
                col=A1 if wd.lower().strip('.,!?\'"') in KW else (255,255,255)
                d.text((x,y0+r*size*1.2+(1-k)*25),wd,font=f,fill=col+(int(255*k),),anchor='lm',stroke_width=7,stroke_fill=(0,0,0,int(220*k)))
            x+=d.textlength(wd+' ',font=f);n+=1
def frame(i):
    tt=i/FPS;im=Image.new('RGB',(W,H));d=ImageDraw.Draw(im,'RGBA')
    k=next((j for j,(a,b) in enumerate(T) if a<=tt<b),len(T)-1);a,b=T[k]
    if tt<T[0][0]:a,b=0,T[0][1]
    u=min(1,max(0,(tt-a)/(b-a)));SC[spec['scenes'][k]['scene']](im,d,u,tt)
    d.rectangle([0,0,int(W*tt/D),12],fill=A1);d.text((W/2,200),spec.get('brand','SMART AI HACKS PK'),font=F(36),fill=(255,255,255,170),anchor='mm')
    if tt<VD+0.1:caption(d,lines[k],a,tt)
    else:
        q=ease((tt-VD)/0.4);d.rounded_rectangle([240,560,840,740],50,fill=A1+(int(240*q),));d.text((W/2,650),'FOLLOW',font=F(92),fill=(20,20,40,int(255*q)),anchor='mm')
        d.text((W/2,820),'One smart hack daily · 7 PM',font=F(46),fill=(255,255,255,int(230*q)),anchor='mm')
    if tt-a<0.12 and k>0:d.rectangle([0,0,W,H],fill=(255,255,255,int(160*(1-(tt-a)/0.12))))
    return im
sr=44100;n=int(sr*D);tm=np.arange(n)/sr;mus=np.zeros(n);ch=[[220,261.6,329.6],[174.6,220,261.6],[196,246.9,293.7],[164.8,207.7,246.9]];seg=D/4
for c,fr in enumerate(ch):
    m=(tm>=c*seg)&(tm<(c+1)*seg+0.5);env=np.clip(np.minimum((tm-c*seg)/0.8,((c+1)*seg+0.5-tm)/0.8),0,1)
    for f0 in fr:mus+=m*env*np.sin(2*np.pi*f0*tm)*0.12
for b in np.arange(0,D,1.0):
    i=int(b*sr);L=min(n-i,int(sr*0.3));tk=np.arange(L)/sr;mus[i:i+L]+=np.sin(2*np.pi*(45+60*np.exp(-tk*25))*tk)*np.exp(-tk*10)*0.5
mus=mus/np.max(np.abs(mus))*0.9;wv=wave.open('/tmp/_mus.wav','w');wv.setnchannels(1);wv.setsampwidth(2);wv.setframerate(sr);wv.writeframes((mus*32767).astype('<i2').tobytes());wv.close()
p=subprocess.Popen([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',VOICE,'-i','/tmp/_mus.wav',
 '-filter_complex','[1:a]adelay=250|250[v];[2:a]volume=0.13[m];[v][m]amix=inputs=2:duration=longest:normalize=0[a]',
 '-map','0:v','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-t',f'{D:.2f}',OUT],stdin=subprocess.PIPE)
for i in range(int(D*FPS)):p.stdin.write(frame(i).tobytes())
p.stdin.close();p.wait();print('OK',round(D,2))
