# Maria Editor Agent — renders a 9:16 Short: voiceover + synced big captions + soft music.
# usage: python3 render.py spec.json voice.mp3 out.mp4 [ffmpeg_path] [font_path]
import sys,json,math,random,subprocess,wave,os,numpy as np
from PIL import Image,ImageDraw,ImageFont
spec=json.load(open(sys.argv[1]));VOICE=sys.argv[2];OUT=sys.argv[3]
FF=sys.argv[4] if len(sys.argv)>4 else 'ffmpeg'
FONT=sys.argv[5] if len(sys.argv)>5 else '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
W,H,FPS=1080,1920,30
def dur(p):
    r=subprocess.run([FF,'-i',p],capture_output=True,text=True).stderr
    t=r.split('Duration: ')[1].split(',')[0].split(':');return int(t[0])*3600+int(t[1])*60+float(t[2])
VD=dur(VOICE);D=VD+1.2
lines=spec['lines'];w=[max(8,len(l)) for l in lines];tot=sum(w);t=0.25;times=[]
for x in w:d=(VD-0.25)*x/tot;times.append((t,t+d));t+=d
P=spec.get('palette',["#0b0f1e","#1c1140","#ffcc33","#36d1dc"]);hx=lambda h:tuple(int(h[i:i+2],16) for i in (1,3,5))
B1,B2,A1,A2=map(hx,P);KW=set(k.lower() for k in spec.get('keywords',[]))
random.seed(spec.get('seed',7));parts=[(random.random()*W,random.random()*H,random.uniform(1.5,4),random.uniform(15,60)) for _ in range(55)]
F=lambda s:ImageFont.truetype(FONT,s);ease=lambda x:1-(1-max(0,min(1,x)))**3
yy=np.linspace(0,1,H)[:,None,None];BG=(np.array(B1)*(1-yy)+np.array(B2)*yy).astype('uint8')
BG=np.repeat(BG,W,1);BGI=Image.fromarray(BG)
def wrap(d,words,f,maxw=940):
    rows=[[]]
    for wd in words:
        test=' '.join(rows[-1]+[wd])
        if rows[-1] and d.textlength(test,font=f)>maxw:rows.append([wd])
        else:rows[-1].append(wd)
    return rows
def frame(i):
    tt=i/FPS;s=1+0.04*tt/D
    im=BGI.resize((int(W*s),int(H*s))).crop((int(W*(s-1)/2),int(H*(s-1)/2),int(W*(s-1)/2)+W,int(H*(s-1)/2)+H))
    d=ImageDraw.Draw(im,'RGBA')
    for x,y,r,v in parts:
        y2=(y-v*tt)%H;d.ellipse([x-r,y2-r,x+r,y2+r],fill=A2+(60,))
    d.rectangle([0,0,int(W*tt/D),12],fill=A1)
    d.text((W/2,150),spec.get('brand','SMART AI HACKS PK'),font=F(38),fill=(255,255,255,170),anchor='mm')
    cur=None
    for k,(a,b) in enumerate(times):
        if a<=tt<b+0.15:cur=k
    if tt>=VD:cur=None
    if cur is not None:
        a,b=times[cur];words=lines[cur].split();size=104 if len(lines[cur])<28 else 88 if len(lines[cur])<48 else 74
        f=F(size);rows=wrap(d,words,f);lh=size*1.25;y0=H/2-len(rows)*lh/2+lh/2
        per=(b-a)*0.6/max(1,len(words));n=0
        for r,row in enumerate(rows):
            rw=d.textlength(' '.join(row),font=f);x=W/2-rw/2
            for wd in row:
                k=ease((tt-a-n*per)/0.18)
                if k>0:
                    clean=wd.lower().strip('.,!?\'"')
                    col=A1 if (clean in KW or (cur==0 and n==len(words)-1)) else (255,255,255)
                    yo=(1-k)*40
                    d.text((x,y0+r*lh+yo),wd,font=f,fill=col+(int(255*k),),anchor='lm',stroke_width=6,stroke_fill=(0,0,0,int(200*k)))
                x+=d.textlength(wd+' ',font=f);n+=1
    if tt>=VD-0.2:
        k=ease((tt-VD+0.2)/0.4)
        d.rounded_rectangle([240,860,840,1060],50,fill=A1+(int(240*k),))
        d.text((W/2,960),'FOLLOW',font=F(96),fill=B1+(int(255*k),),anchor='mm')
        d.text((W/2,1150),'One smart hack daily · 7 PM',font=F(46),fill=(255,255,255,int(230*k)),anchor='mm')
    return im
# soft music pad
sr=44100;n=int(sr*D);tm=np.arange(n)/sr;mus=np.zeros(n)
ch=[[220,261.6,329.6],[174.6,220,261.6],[196,246.9,293.7],[164.8,207.7,246.9]];seg=D/4
for c,fr in enumerate(ch):
    m=(tm>=c*seg)&(tm<(c+1)*seg+0.5);env=np.clip(np.minimum((tm-c*seg)/0.8,((c+1)*seg+0.5-tm)/0.8),0,1)
    for f0 in fr:mus+=m*env*np.sin(2*np.pi*f0*tm)*0.12
kick=np.zeros(n);beat=0.5
for b in np.arange(0,D,beat*2):
    i=int(b*sr);L=min(n-i,int(sr*0.3));tk=np.arange(L)/sr;kick[i:i+L]+=np.sin(2*np.pi*(45+60*np.exp(-tk*25))*tk)*np.exp(-tk*10)*0.5
mus=mus+kick;mus=mus/np.max(np.abs(mus))*0.9
wv=wave.open('/tmp/_mus.wav','w');wv.setnchannels(1);wv.setsampwidth(2);wv.setframerate(sr);wv.writeframes((mus*32767).astype('<i2').tobytes());wv.close()
p=subprocess.Popen([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',VOICE,'-i','/tmp/_mus.wav',
 '-filter_complex','[1:a]adelay=250|250,volume=1.0[v];[2:a]volume=0.13[m];[v][m]amix=inputs=2:duration=longest:normalize=0[a]',
 '-map','0:v','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-t',f'{D:.2f}',OUT],stdin=subprocess.PIPE)
for i in range(int(D*FPS)):p.stdin.write(frame(i).convert('RGB').tobytes())
p.stdin.close();p.wait();print('OK',round(D,2))
