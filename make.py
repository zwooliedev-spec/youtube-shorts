import json,sys,math,subprocess,os,numpy as np,soundfile as sf,cairocffi as C
from kokoro_onnx import Kokoro
W,H,F,SR=1080,1920,30,24000
ep=json.load(open(sys.argv[1])); mode=sys.argv[2]
HERE=os.path.dirname(os.path.abspath(__file__)); ST=ep.get('style',0)
INK=(.09,.08,.14); WH=(1,.985,.95)
PAL=[[(1,.80,.20),(.36,.80,.66),(1,.50,.40),(.55,.62,1)],[(.45,.78,1),(1,.72,.30),(.62,.85,.42),(1,.58,.72)],
 [(1,.60,.42),(.50,.72,1),(1,.82,.28),(.45,.82,.74)],[(.74,.66,1),(.55,.86,.52),(1,.66,.35),(.42,.80,.92)],[(.50,.86,.62),(1,.62,.66),(.52,.74,1),(1,.84,.34)]]
BG=PAL[ST%len(PAL)]; BG=BG+[BG[0]]; VOICE=['am_michael','af_heart','bf_emma','am_puck'][ST%4]
K=Kokoro(HERE+'/.cache/kokoro-v1.0.int8.onnx',HERE+'/.cache/voices-v1.0.bin')
def say(t):
    a,_=K.create(t,voice=VOICE,speed=1.05,lang='en-gb' if VOICE[0]=='b' else 'en-us')
    n=np.where(abs(a)>.01)[0]; return a[max(0,n[0]-300):n[-1]+1500]
CD=3.6; scenes=[];t=0
def add(**k):
    global t; k['t0']=t; t+=k['d']; scenes.append(k)
v=say(ep['hook_voice']); add(k='hook',v=v,d=.25+len(v)/SR+.35)
for i,r in enumerate(ep['riddles']):
    q=say(r.get('say',r['q'])); a=say(r['av']); tq=.55; tc=tq+len(q)/SR+.15; tr=tc+CD
    add(k='r',r=r,i=i,v=q,a=a,tq=tq,qd=len(q)/SR,tc=tc,tr=tr,d=tr+max(1.7,len(a)/SR+.9))
v=say(ep['outro_voice']); add(k='outro',v=v,d=.25+len(v)/SR+1.0)
T=t
# ---- sound
def audio():
    N=int((T+.1)*SR); m=np.zeros(N); fx=np.zeros(N); vo=np.zeros(N)
    def put(b,x,s,g=1.):
        s=int(s*SR); e=min(N,s+len(x)); b[s:e]+=g*x[:e-s]
    def tone(f,d,dec,h=(1,.3,.1)):
        n=np.arange(int(d*SR))/SR; return sum(a*np.sin(2*np.pi*f*(j+1)*n) for j,a in enumerate(h))*np.exp(-n*dec)*np.minimum(1,n*300)
    mid=lambda n:440*2**((n-69)/12); beat=60/112
    ch=[[57,60,64],[53,57,60],[48,55,64],[55,59,62]]
    for b in range(int(T/beat)+1):
        c=ch[(b//4)%4]
        if b%2==0: put(m,tone(mid(c[0]-12),.5,6),b*beat,.5)
        for j in (0,1): put(m,tone(mid(c[(b*2+j)%3]+12),.3,11),(b+j/2)*beat,.22)
        n=np.random.default_rng(b).normal(size=int(.04*SR)); put(m,np.diff(n,prepend=0)*np.exp(-np.arange(len(n))/200),(b+.5)*beat,.07)
    for s in scenes:
        t0=s['t0']
        if s['k']!='r': put(vo,s['v'],t0+.25)
        else:
            put(vo,s['v'],t0+s['tq']); put(vo,s['a'],t0+s['tr']+.12)
            for j in range(3): put(fx,tone(660,.12,40),t0+s['tc']+j*1.2,.5); put(fx,tone(500,.1,50),t0+s['tc']+j*1.2+.6,.3)
            for j,n in enumerate((72,76,79,84)): put(fx,tone(mid(n),.7,6),t0+s['tr']+j*.06,.28)
        if t0: 
            n=np.random.default_rng(1).normal(size=int(.35*SR)); n=np.convolve(n,np.ones(12)/12,'same')*np.hanning(len(n)); put(fx,n,t0-.15,.35)
    env=np.convolve((abs(vo)>.02).astype(float),np.ones(6000)/6000,'same'); m*=.34*(1-.6*np.minimum(1,env*2))
    x=vo/abs(vo).max()*.85+m*.6+fx*.4; x=np.tanh(x*1.05); x[-int(.3*SR):]*=np.linspace(1,0,int(.3*SR))
    sf.write('a.wav',x,SR)
# ---- drawing
cl=lambda x:max(0,min(1,x))
def back(x):
    x=cl(x); c=1.9
    return 0 if x==0 else 1+(c+1)*(x-1)**3+c*(x-1)**2
def eo(x): return 1-(1-cl(x))**3
def font(c,s,f='Archivo Black'): c.select_font_face(f); c.set_font_size(s)
def text(c,s,x,y,size,col=INK,a=1,sc=1):
    font(c,size); e=c.text_extents(s); c.save(); c.translate(x,y); c.scale(max(sc,.001)); c.move_to(-e[0]-e[2]/2,size*.36); c.set_source_rgba(*col,a); c.show_text(s); c.new_path(); c.restore()
def rr(c,x,y,w,h,r):
    c.new_sub_path()
    for cx,cy,a in((x+w-r,y+r,-90),(x+w-r,y+h-r,0),(x+r,y+h-r,90),(x+r,y+r,180)): c.arc(cx,cy,r,math.radians(a),math.radians(a+90))
    c.close_path()
def fs(c,col,lw=12): c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(lw); c.stroke()
def bg(c,col,t):
    c.set_source_rgb(*col); c.paint(); c.save(); c.set_source_rgba(1,1,1,.13); p=ST%3
    if p==0:
        c.translate(W/2,1180); c.rotate(t*.06)
        for i in range(12): c.move_to(0,0); c.arc(0,0,1700,i*math.pi/6,(i+.5)*math.pi/6); c.close_path()
    elif p==1:
        o=(t*22)%180
        for a in range(-1,8):
            for b in range(-1,13): c.new_sub_path(); c.arc(a*180+(b%2)*90+o,b*180+o,46,0,7)
    else:
        o=(t*30)%240
        for i in range(-10,12): x=i*240+o; c.move_to(x,0); c.line_to(x+120,0); c.line_to(x+120+900,H); c.line_to(x+900,H); c.close_path()
    c.fill(); c.restore()
def wrap(c,s,size,mw):
    font(c,size); L=[];cur=[]
    for w in s.split():
        if cur and c.text_extents(' '.join(cur+[w]))[4]>mw: L.append(cur);cur=[]
        cur.append(w)
    return L+[cur]
def clock(c,t):
    for s in(-1,1):
        c.move_to(s*130,190); c.line_to(s*185,275); c.set_line_width(38); c.set_line_cap(1); c.set_source_rgb(*INK); c.stroke()
        c.save(); c.rotate(s*.62+math.sin(t*50)*.03*(t<.8)); c.arc(0,-270,75,math.pi,0); c.close_path(); fs(c,(1,.45,.38)); c.restore()
    c.arc(0,0,240,0,7); fs(c,(1,.45,.38),14); c.arc(0,0,190,0,7); fs(c,WH,12)
    c.set_source_rgb(*INK)
    for i in range(12):
        c.save(); c.rotate(i*math.pi/6); c.rectangle(-5,-172,10,26 if i%3 else 42); c.fill(); c.restore()
    for a,l,w in((t*2.2,135,16),(t*.18+5.2,88,24)):
        c.save(); c.rotate(a); c.move_to(0,0); c.line_to(0,-l); c.set_line_width(w); c.set_line_cap(1); c.stroke(); c.restore()
    c.arc(0,0,20,0,7); c.fill()
def towel(c,t):
    rr(c,-330,-270,660,34,17); fs(c,(.98,.78,.3)); w=math.sin(t*3)*14
    c.move_to(-210,-275); c.line_to(210,-275); c.curve_to(215,-60,205+w,60,215+w,200); c.curve_to(80+w,225,-60+w,175,-205+w,200); c.curve_to(-215+w,60,-205,-60,-210,-275); c.close_path(); p=c.copy_path(); fs(c,WH)
    c.save(); c.append_path(p); c.clip(); c.set_source_rgb(.33,.45,.95)
    for y,h in((60,42),(122,16)):
        c.move_to(-240,y); c.curve_to(-60+w,y-22,80+w,y+22,250,y); c.line_to(250,y+h); c.curve_to(80+w,y+h+22,-60+w,y+h-22,-240,y+h); c.close_path(); c.fill()
    c.restore(); c.append_path(p); c.set_source_rgb(*INK); c.set_line_width(12); c.stroke()
    for i,x in enumerate((-140,10,150)):
        f=(t*.9+i*.37)%1; y=235+f*130; s=30*min(1,f*5)*(1-max(0,f-.8)*5)
        if s>1:
            c.move_to(x,y-s*1.5); c.curve_to(x+s*.4,y-s*.6,x+s,y-s*.1,x+s,y+s*.3); c.arc(x,y+s*.3,s,0,math.pi); c.curve_to(x-s,y-s*.1,x-s*.4,y-s*.6,x,y-s*1.5); c.close_path(); fs(c,(.33,.62,1),8)
def sheep(c,t):
    for i in range(9):
        k=back((t-.05-i*.09)/.3)
        if k<=0: continue
        c.save(); c.translate((i%3-1)*255,(i//3-1)*200+10-abs(math.sin(t*5+i))*10*(t>1)); c.scale(k*.92)
        c.set_source_rgb(*INK); c.set_line_width(17); c.set_line_cap(1)
        for x in(-42,-14,26,52): c.move_to(x,40); c.line_to(x,84); c.stroke()
        P=[(-62,-6,34),(-32,-40,38),(16,-46,38),(56,-14,36),(40,24,34),(-4,34,34),(-46,26,32)]
        for x,y,r in P: c.new_sub_path(); c.arc(x,y,r+8,0,7)
        c.fill(); c.set_source_rgb(*WH)
        for x,y,r in P: c.new_sub_path(); c.arc(x,y,r,0,7)
        c.fill(); c.rectangle(-50,-30,95,55); c.fill()
        c.save(); c.translate(78,-24); c.rotate(.25); c.scale(1,1.3); c.arc(0,0,30,0,7); c.restore(); c.set_source_rgb(*INK); c.fill()
        c.set_source_rgb(*WH); c.arc(84,-34,8,0,7); c.fill(); c.restore()
_ic={}
def icon(name):
    # any picture from the Noto emoji set, e.g. "candle", "piano", "snowman"
    if name not in _ic:
        import cairosvg,io
        d=json.load(open(HERE+'/.cache/node_modules/@iconify-json/noto/icons.json')); k=name
        while k not in d['icons'] and k in d.get('aliases',{}): k=d['aliases'][k]['parent']
        svg=f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 128 128" width="430" height="430">{d["icons"][k]["body"]}</svg>'
        _ic[name]=C.ImageSurface.create_from_png(io.BytesIO(cairosvg.svg2png(svg.encode())))
    im=_ic[name]
    def draw(c,t):
        c.arc(0,0,290,0,7); fs(c,WH,14); c.save(); c.rotate(math.sin(t*4)*.07); c.set_source_surface(im,-215,-215); c.paint(); c.restore()
    return draw
ART=dict(clock=clock,towel=towel,sheep=sheep)
def scene(c,n,t,T0):
    s=scenes[n]; bg(c,BG[n],T0)
    if s['k']=='hook':
        c.save(); c.translate(W/2,1010); c.rotate(math.sin(T0*3)*.05); text(c,'3',0,0,760,WH,1,1+.03*math.sin(T0*6)); c.restore()
        text(c,ep['hook'][0],W/2,390,190); text(c,ep['hook'][1],W/2,570,170)
        k=back((t-.9)/.35)
        if k>0: c.save(); c.translate(W/2,1430); c.scale(k); rr(c,-390,-68,780,136,68); c.set_source_rgb(*INK); c.fill(); text(c,ep['hook_sub'],0,0,66,WH); c.restore()
    elif s['k']=='outro':
        for i,l in enumerate(ep['outro']): text(c,l,W/2,500+i*155,132,INK,1,back((t-.1-i*.12)/.35))
        for i in range(4):
            k=back((t-.8-i*.12)/.3)
            if k>0: c.save(); c.translate(W/2-345+i*230,1110); c.scale(k); rr(c,-92,-92,184,184,40); fs(c,WH); text(c,f'{i}/3',0,0,78); c.restore()
        k=back((t-1.5)/.35)
        if k>0: c.save(); c.translate(W/2,1370); c.scale(k); rr(c,-450,-65,900,130,65); c.set_source_rgb(*INK); c.fill(); text(c,ep['outro_sub'],0,0,56,WH); c.restore()
    else:
        r=s['r']; font(c,54); lb=f"{s['i']+1}/3   {r['level']}"; w=c.text_extents(lb)[4]+100
        rr(c,W/2-w/2,215,w,100,50); c.set_source_rgb(*INK); c.fill(); text(c,lb,W/2,265,54,WH)
        size=104 if len(r['q'])<45 else 86; L=wrap(c,r['q'],size,900); lh=size*1.17; y=600-(len(L)-1)*lh/2
        tot=len(r['q']); pos=0
        for ln in L:
            font(c,size); sp=size*.27; ws=[c.text_extents(w)[4] for w in ln]; x=W/2-(sum(ws)+sp*(len(ws)-1))/2
            for w,ww in zip(ln,ws):
                k=eo((t-s['tq']-pos/tot*s['qd'])/.18); pos+=len(w)+1
                if k>0: font(c,size); c.move_to(x,y+size*.36+(1-k)*30); c.set_source_rgba(*INK,k); c.show_text(w); c.new_path()
                x+=ww+sp
            y+=lh
        cy=1190
        if t<s['tr']:
            u=cl((t-s['tc'])/CD); c.save(); c.translate(W/2,cy); c.scale(max(.001,back((t-.25)/.4)))
            c.arc(0,0,235,0,7); c.set_source_rgb(*WH); c.fill(); c.set_line_width(36); c.arc(0,0,235,0,7); c.set_source_rgba(*INK,.18); c.stroke()
            c.set_line_cap(1); c.arc(0,0,235,-math.pi/2+u*2*math.pi,1.5*math.pi+.001); c.set_source_rgb(*INK)
            if u<1: c.stroke()
            c.new_path()
            if t<s['tc']: c.rotate(math.sin(t*4)*.12); text(c,'?',0,0,300)
            else:
                b=(t-s['tc'])%1.2; text(c,str(max(1,3-int((t-s['tc'])/1.2))),0,0,270,INK,1,1+.25*(1-eo(b/.25)))
            c.restore()
        else:
            u=t-s['tr']; c.save(); c.translate(W/2,cy-45); k=max(.001,back(u/.4)); c.scale(k*(.8 if r["art"]=="sheep" else .88)); (ART.get(r['art']) or icon(r['art']))(c,u); c.restore()
            k=back((u-.1)/.35); 
            if k>0:
                font(c,120); az=min(120,120*830/c.text_extents(r['a'])[4]); font(c,az); w=c.text_extents(r['a'])[4]+110; c.save(); c.translate(W/2,1560 if not r['why'] else 1525); c.rotate(-.03); c.scale(k); rr(c,-w/2,-90,w,180,36); fs(c,WH); text(c,r['a'],0,0,az); c.restore()
            if r['why']: text(c,r['why'],W/2,1668,50,INK,eo((u-.8)/.3))
S=C.ImageSurface(C.FORMAT_RGB24,W,H)
def frame(T0):
    n=max(i for i,s in enumerate(scenes) if s['t0']<=T0+1e-6); c=C.Context(S); t=T0-scenes[n]['t0']
    if n and t<.4:
        p=scenes[n-1]; scene(c,n-1,p['d']+t,T0); c.arc(W/2,1180,eo(t/.4)*1500+1,0,7); c.clip()
    scene(c,n,t,T0); return S
assert T<58,'too long for a Short'
print('seconds',round(T,1),[(round(s['t0'],2),round(s['d'],2)) for s in scenes])
if mode=='stills':
    import cv2; o=[]
    for x in [1.8]+[scenes[i]['t0']+scenes[i][k]+d for i in(1,2,3) for k,d in(('tc',.5),('tr',1.5))]+[T-.5]:
        a=np.ndarray((H,W,4),np.uint8,buffer=frame(x).get_data())[:,:,:3].copy(); o.append(cv2.resize(a,(432,768),interpolation=cv2.INTER_AREA))
    cv2.imwrite('sheet.png',np.vstack([np.hstack(o[:4]),np.hstack(o[4:])]))
else:
    audio(); out=sys.argv[3]
    p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr0 -s {W}x{H} -r {F} -i - -i a.wav -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -af loudnorm=I=-14:TP=-1.5 -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart tmp.mp4'.split(),stdin=subprocess.PIPE)
    for i in range(int(T*F)): p.stdin.write(bytes(frame(i/F).get_data()))
    p.stdin.close(); assert p.wait()==0; os.rename('tmp.mp4',out)
