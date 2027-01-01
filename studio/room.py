"""Ray's studio. Self-contained SVG, drawn on a 576 x 258 pixel grid."""
import math
import random
from collections import defaultdict
from html import escape

FONT = dict(R=[30,17,17,30,20,18,17], A=[14,17,17,31,17,17,17],
 Y=[17,17,10,4,4,4,4], H=[17,17,17,31,17,17,17], N=[17,25,25,21,19,19,17],
 C=[15,16,16,16,16,16,15], O=[14,17,17,17,17,17,14], W=[17,17,17,21,21,21,10],
 D=[30,17,17,17,17,17,30], U=[17,17,17,17,17,17,14])

def render(data):
    out=[]
    add=out.append
    rand=random.Random(246)
    r=rand.randrange
    pick=rand.choice
    ink='#0c0c22'
    mint='#74ffe2'
    pink='#ff91bf'
    gold='#ffd48a'
    day=data['sky']=='day'
    dusk=data['sky']=='sunset'
    weather=data['weather']
    wet=weather in ('RAIN','SNOW','STORM')
    add('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 576 258" width="1728" height="774" shape-rendering="crispEdges" role="img">')
    add('<title>Rayhan Chowdhury · New York</title>')
    add('<desc>A cat sleeps beside two monitors overlooking Manhattan. '+escape((str(data['temp'])+'°F, ' if data['temp'] is not None else '')+weather)+' in New York. Recent public changes: '+escape(', '.join(a+' '+b for a,b in data['commits']))+'. Books: '+escape(', '.join(data['languages']))+'.</desc>')
    def rect(x,y,w,h,c,etc=''):
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" {etc}/>')
    def p(d,c,etc=''):
        add(f'<path fill="{c}" d="{d}" {etc}/>')
    def line(x,y,u,v,c,w=1):
        p(f'M{x} {y}L{u} {v}','none',f'stroke="{c}" stroke-width="{w}"')
    def g(attr):
        add('<g '+attr+'>')
    def end():
        add('</g>')
    def label(x,y,s,c,size=7,more=''):
        add(f'<text x="{x}" y="{y}" fill="{c}" font-family="DejaVu Sans Mono,monospace" font-size="{size}" font-weight="bold" {more}>{escape(str(s))}</text>')
    def dot(x,y,rad,c,etc=''):
        add(f'<circle cx="{x}" cy="{y}" r="{rad}" fill="{c}" {etc}/>')
    def star(x,y,c,k=2):
        rect(x-k,y,2*k+1,1,c)
        rect(x,y-k,1,2*k+1,c)
        if k>=3:rect(x-1,y-1,3,3,c)
    def gradient(name,colors,radial=False,horizontal=False):
        tag='radialGradient' if radial else 'linearGradient'
        attrs='' if radial or horizontal else ' x2="0" y2="1"'
        add(f'<{tag} id="{name}"{attrs}>')
        for i,color in enumerate(colors.split()):
            add(f'<stop offset="{i/(len(colors.split())-1):.3f}" stop-color="#{color[:6]}" stop-opacity="{int(color[6:] or "ff",16)/255:.3f}"/>')
        add(f'</{tag}>')
    def glow(x,y,w,h,name):
        add(f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{h}" fill="url(#{name})"/>')
    def batch(cells):
        for color,ds in cells.items():
            p(''.join(ds),color)
    def groupAnim(name,t=3,delay=0,n=0):
        step=f'steps({n})' if n else 'ease-in-out'
        g(f'style="animation:{name} {t}s {step} {delay}s infinite"')
    add("""<defs><clipPath id="view"><path d="M0 0H384V188H0Z"/></clipPath>
    <clipPath id="log"><path d="M275 137H406V180H275Z"/></clipPath>
    <style>
    @keyframes blink{0%,45%,100%{opacity:1}50%,95%{opacity:0}}
    @keyframes pulse{0%,100%{opacity:.35}50%{opacity:1}}
    @keyframes twinkle{0%,100%{opacity:.15}35%,60%{opacity:1}}
    @keyframes breathe{0%,100%{transform:translateY(0)}50%{transform:translateY(-2px)}}
    @keyframes steam{0%{opacity:0;transform:translate(0,0)}25%{opacity:.7}100%{opacity:0;transform:translate(4px,-14px)}}
    @keyframes ears{0%,76%,84%,100%{transform:translateY(0)}80%{transform:translateY(-2px)}}
    @keyframes streak{0%,63%{opacity:0;transform:translate(0,0)}66%{opacity:1}76%,100%{opacity:0;transform:translate(-78px,33px)}}
    @keyframes drift{0%{transform:translateX(-25px)}100%{transform:translateX(400px)}}
    @keyframes rain{to{transform:translate(-8px,40px)}}
    @keyframes snow{to{transform:translate(12px,40px)}}
    @keyframes traffic{to{transform:translateX(72px)}}

    @keyframes scroll{0%,24%{transform:translateY(0)}33%,57%{transform:translateY(-14px)}66%,90%{transform:translateY(-28px)}100%{transform:translateY(-42px)}}
    @media (prefers-reduced-motion: reduce){g{animation:none!important}.transient{opacity:0}}
    </style>""")
    sky=('15508e 3987ce 78c7f8 ffd6ab fff5cf' if day else
         '28245f 724698 e57391 ffb36e ffe3a4' if dusk else
         '0a1242 1e2366 493f99 9763be f99daf')
    if wet or weather in ('CLOUDY','FOG'):
        sky='32517a 6586ab 8bbad5 c9dbdf e0dddc' if day else '0c1539 212852 3a4683 67659d b188aa'
    gradient('sky',sky)
    gradient('glare','fffac7ac ffb23d00',True)
    gradient('rose','ff4eae70 ff3e9200',True)
    gradient('blue','31ebff66 447dff00',True)
    gradient('tint','0a0b3577 0a153c00',False,True)
    gradient('wall','322354 191631 161632',False,True)
    gradient('wood','985885 653866 342944 2d2341')
    gradient('river','444292 292662 161b47' if not day else '6793be 4972a5 364781')
    gradient('bezel','52416c 302544 14132d')
    gradient('lamp','ffe3a7dd ff7f4b00',True)
    gradient('screen','112641 0d1229')
    gradient('shine','ff9d77 ffb4b8 845ab5 56487f')
    gradient('title','fffde7 fff6da ffd9a4')
    add('</defs>')
    rect(0,0,576,258,ink)
    g('clip-path="url(#view)"')
    rect(0,0,390,147,'url(#sky)')
    rect(0,0,225,147,'url(#tint)')
    if not day:
        for i in range(92):
            x,y=r(1,382),r(0,110)
            if x<236 and 18<y<95:continue
            rect(x,y,1,1,pick(['#8d94e6','#eeceff','#bfbfea']))
        for i,(x,y) in enumerate([(249,42),(205,18),(366,66),(159,40),(268,13),(305,67),(16,12),(236,89),(359,21),(186,49)]):
            groupAnim('twinkle',pick([3,4,6]),-i*.65)
            star(x,y,pick([mint,'#fffad4','#ffb8dc']),i%3+1)
            end()
        g('class="transient"')
        groupAnim('streak',6)
        for n in range(18):
            rect(314+n*2,16-round(n*.85),2,1,'#fffbee',f'opacity="{1-n/18:.2f}"')
        star(314,16,'#fffed3')
        end();end()
    if not wet and weather not in ('CLOUDY','FOG'):
        mx,my=326,44
        glow(mx,my,45,45,'glare')
        if day or dusk:
            dot(mx,my,17,'#fff3bd')
            dot(mx,my,14,'#ffffe3')
        else:
            p('M330 28a16 16 0 1 0 12 22a14 14 0 0 1 -12 -22','#fff3bd')
            star(337,36,'#fff8cd',2)
    def cloud(x,y,w,c):
        g(f'transform="translate({x} {y})" opacity=".52"')
        p(f'M0 0h{w}v-2h-8v-3h-9v-2h-8v-3h-14v3h-8v4H7v2H0Z',c)
        rect(-7,1,w-11,1,c)
        rect(w-7,-2,18,1,c)
        end()
    for x,y,w in [(246,81,50),(341,72,64),(128,112,67),(18,123,74),(196,100,58),(293,91,99)]:
        cloud(x,y,w,'#fff2e4' if day or dusk else '#d090cf')
    if wet or weather in ('CLOUDY','FOG','PARTLY CLOUDY'):
        for xx in [205,284,327]:
            cloud(xx,47+xx%26,74,'#b1aacf' if not day else '#e5f0ff')
    # Tower beacons and a small aircraft travel above the river.
    groupAnim('drift',12,-7,425)
    p('M0 22h5l-4 -4h3l6 4h5l2 1l-2 1h-6l-6 3h-2l4 -3h-5l-2 -3h2Z','#adb3ed')
    groupAnim('blink',1);rect(-2,21,2,1,'#ff7761');end();end()
    rect(0,145,390,45,'url(#river)')
    for layer in range(3):
        cells=defaultdict(list)
        x=-4
        base=[145,150,156][layer]
        colors=(['#62659b','#444e89','#233667'] if day else ['#594888','#362d71','#171d4c'])
        while x<386:
            w=r(6,17)
            y=r([107,118,129][layer],base-6)
            if x<202:y=max(y,114+layer*5)
            col=colors[layer]
            rect(x,y,w,base-y,col)
            rect(x+2,y-r(1,5),w-5,6,col)
            rect(x,y,2,base-y,['#9680ab','#65589b','#3b3880'][layer])
            if r(4)==0:rect(x+4,y-8,1,9,col)
            for j in range(x+3,x+w-1,3):
                for yy in range(y+3,base-1,4):
                    if r(10)<(3 if day else 5):
                        cells[pick([gold,'#ff9197','#9de6fb','#847fc7','#9f80c8'] if not day else ['#86b3d8','#849bd3'])].append(f'M{j} {yy}h1v2h-1z')
            x+=w+r(0,3)
        batch(cells)
    # Stepped Art Deco crown on the Empire State Building.
    def empire(x,y):
        g(f'transform="translate({x} {y})"')
        rect(-1,-32,2,32,'#f8b99c')
        rect(0,-37,1,8,'#e0c3c3')
        groupAnim('blink',1.5);rect(-1,-38,3,2,'#ff6c77');end()
        for i,(w,h) in enumerate([(2,-23),(3,-16),(5,-10),(7,-5),(10,1),(12,13),(15,47)]):
            rect(-w,h,2*w,156-y-h,'#171943')
            rect(-w,h,2,156-y-h,'#bd7baa')
            rect(-w,h,2*w,1,'#ffc5ab')
            if i<5:rect(1-w,h+1,w,4,'#ffe393')
        for a in range(-9,10,3):
            for b in range(5,156-y,4):
                rect(a,b,1,2,pick([gold,'#ffab77','#51428d','#af92dd','#5752a3']))
        end()
    empire(241,89)
    for x,y,w in [(203,97,10),(283,83,14),(354,92,16),(55,115,11),(308,107,12),(170,120,16)]:
        rect(x,y,w,156-y,'#29265b')
        rect(x+1,y+1,2,155-y,'#765da1')
        rect(x,y,w,1,pink)
        for yi in range(y+3,154,4):
            rect(x+4,yi,w-6,1,pick(['#ffc589','#ae85c6','#554892','#8386d2']))
    # Waterfront, illuminated suspension cables and reflections.
    for i in range(220):
        x,y=r(0,380),r(157,188)
        rect(x,y,r(1,10),1,pick(['#58488b','#7677bd','#a7679a','#63569d','#293362']))
    for x in [12,57,126,166,208,239,282]:
        for i in range(10):
            rect(x+r(-6,6),157+i*3,r(2,9),1,pick(['#ffbf86','#ff82a7','#a581ca']),f'opacity="{1-i*.074:.2f}"')
    for x in (77,185):
        rect(x-6,117,4,53,'#171538')
        rect(x+3,117,4,53,'#171538')
        rect(x-6,119,13,4,'#251f47')
        for dx in [-6,3]:rect(x+dx,117,1,47,'#ef979d')
        rect(x-8,165,17,5,'#171538')
        rect(x-7,116,15,1,gold)
    for i in range(-31,270):
        y=round(119+28*(1-((i-23)%108-54)**2/2916)) if i<185 else round(119+29*(1-((i-260)/75)**2))
        if i%6==0:rect(i,y,1,151-y,'#302653')
        rect(i,y,1,1,'#ffc686')
        if i%6==0:rect(i,y-1,1,2,'#fff5ce')
    rect(0,150,267,5,'#181337')
    rect(0,151,267,1,'#c27695')
    groupAnim('traffic',6,0,72)
    for x in range(-72,266,72):
        for dx in (1,14,37,43,49):rect(x+dx,149,3,1,gold if dx<30 else pink)
    end()
    if wet:
        g('opacity=".7"')
        groupAnim('snow' if weather=='SNOW' else 'rain',3 if weather=='SNOW' else .5,0,20)
        for i in range(47):
            x,y=r(-20,420),r(-40,0)
            for a in range(6):
                if weather=='SNOW':rect(x+12*a,y+a*40,2,2,'#f2faff')
                else:line(x-8*a,y+40*a,x-8*a-1,y+40*a+5,'#bfe4ff')
        end();end()
    end()
    # Hand-set name, with an offset ink shadow.
    def title(s,x,y):
        ds=[]
        for i,ch in enumerate(s):
            for j,row in enumerate(FONT[ch]):
                for k in range(5):
                    if row & (16>>k):
                        ds.append(f'M{x+24*i+4*k} {y+j*4}h5v4h-5z')
        d=''.join(ds)
        p(d,'#171433','transform="translate(1 2)" stroke="#171433" stroke-width="2"')
        p(d,'url(#title)')
    title('RAYHAN',19,28)
    title('CHOWDHURY',19,62)
    rect(19,98,78+round(len((str(data['temp'])+'°F  ' if data['temp'] is not None else '')+weather)*4.9),12,'#111637','opacity=".88"')
    rect(23,102,4,4,mint)
    label(31,107,'NEW YORK',mint,8,'letter-spacing="0.55"')
    label(82,107,'/', '#8789bc',8)
    cond=(str(data['temp'])+'°F  ' if data['temp'] is not None else '')+weather
    label(92,107,cond,'#fff2d6',8)
    # Interior. A neon planet over a shelf of programming languages.
    rect(377,0,199,200,'url(#wall)')
    rect(372,0,9,191,ink)
    rect(373,0,1,190,'#a478bb')
    for x in range(393,576,36):
        rect(x,0,1,190,'#2b2447')
    rect(0,186,382,16,ink)
    rect(0,185,382,3,'#aa7fba')
    rect(0,188,382,2,'#694677')
    glow(458,42,82,69,'rose')
    g('transform="translate(451 38) rotate(-22)" shape-rendering="geometricPrecision"')
    for thick,opacity in [(8,.1),(4,.22),(1.6,1)]:
        add(f'<circle r="19" fill="none" stroke="#ff80bf" stroke-width="{thick}" opacity="{opacity}"/>')
        p('M-18 -6C-48 -4 -36 5 0 5S49 -4 18 -6','none',f'stroke="{mint}" stroke-width="{thick}" opacity="{opacity}"')
    end()
    for x,y,k in [(407,30,2),(416,15,1),(491,47,3),(489,13,2),(470,63,1)]:
        groupAnim('pulse',3,-x%3);star(x,y,pink if y%2 else gold,k);end()
    rect(386,96,182,6,ink);rect(385,94,183,3,'#996080')
    rect(388,94,177,1,'#ffac99')
    for x in [401,538]:rect(x,101,4,10,ink)
    colors=['#f5956f','#52c9ca','#fcce76','#9687ff','#ff7997','#75adff']
    for i,name in enumerate(data['languages'][:6]):
        x=395+i*18;h=[21,26,20,24,22,19][i]
        c=colors[i]
        rect(x,94-h,16,h,c)
        rect(x+1,95-h,14,h-2,'#1b1937','opacity=".55"')
        rect(x+1,91,14,1,c)
        rect(x+1,97-h,14,1,c)
        label(x+8,88,name[:4],'#fff7d9',6 if len(name)>3 else 7,'text-anchor="middle"')
    def leaf(x,y,dx,dy,c):
        p(f'M{x} {y}q{dx//3} {dy-3} {dx} {dy}Q{x+dx-1} {y-4} {x} {y}',c)
    def pot(x,y,w):
        p(f'M{x-w} {y-w}h{2*w}l-3 {w}h-{2*w-6}Z','#9c5464')
        rect(x-w,y-w,2*w,3,'#e89077')
        rect(x-w+3,y-w+3,5,w-4,'#bf6b64')
        rect(x-w,y-w,2*w,1,'#ffca85')
    for x,y,w in [(537,94,14)]:
        for i in range(26):
            dx=r(-23,24);dy=r(-31,-6)
            line(x,y-w,x+dx,y-w+dy,'#166263')
            leaf(x+dx//2,y-w+dy//2,dx//2,dy//2,pick(['#1e7775','#24a087','#60d197','#398a82','#1d5c69']))
        pot(x,y,w)
    for x,n in [(552,19),(562,12),(518,7)]:
        for i in range(n):
            y=73+6*i
            line(x,y,x+1,y+7,'#278781')
            leaf(x,y,(-1)**i*8,8,pick(['#1e7775','#24a087','#5abf8c']))
    # Wooden desk and display stands.
    rect(0,199,576,59,'url(#wood)')
    rect(0,199,576,2,'#ed9791')
    for i in range(145):
        rect(r(0,570),r(202,248),r(2,35),1,pick(['#f49698','#191835','#de7079']),'opacity=".2"')
    rect(0,247,576,11,ink)
    rect(0,246,576,2,'#b56277')
    rect(0,249,576,2,'#4b2d4b')
    glow(332,190,131,60,'blue')
    glow(468,198,104,53,'rose')
    def display(x,y,w,h):
        a=x+w//2
        rect(a-9,184,18,23,ink);rect(a-7,190,4,16,'#42395f')
        rect(a-25,206,50,4,ink);rect(a-24,205,47,1,'#a07599')
        rect(x-2,y-2,w+4,h+4,ink,'rx="4"')
        rect(x,y,w,h,'url(#bezel)','rx="2"')
        rect(x,y,w,1,'#b18eb1')
        rect(x+3,y+3,w-6,h-9,'url(#screen)')
        rect(x+6,y+h-4,2,1,mint)
        rect(a-5,y+h-4,10,1,'#605078')
    display(264,111,154,79)
    display(426,119,108,71)
    for i,c in enumerate([pink,gold,mint]):dot(275+i*6,121,1.5,c)
    label(300,124,'GIT LOG',mint,8,'letter-spacing="1"')
    label(405,124,'main','#94a0cf',7,'text-anchor="end"')
    rect(272,130,138,1,'#334563')
    g('clip-path="url(#log)"')
    groupAnim('scroll',12)
    for i,(repo,sha) in enumerate(data['commits']*2):
        y=146+14*i
        label(276,y,'›',mint,10)
        label(286,y,sha,gold,9)
        label(332,y,repo[:13],'#d1e5fa',9)
    end();end()
    label(435,132,'NEURAL NET',pink,7,'letter-spacing="0.6"')
    groupAnim('blink',1);rect(520,126,4,6,mint);end()
    nodes=[[(441+25*i,158+(2*j-n+1)*5) for j in range(n)] for i,n in enumerate([3,5,4,2])]
    for left,right in zip(nodes,nodes[1:]):
        for pt in left:
            for q in right:line(*pt,*q,pick(['#314673','#384776','#623f78']))
    for i,layer in enumerate(nodes):
        groupAnim('twinkle',3,-(3-.5*i))
        for x,y in layer:
            dot(x,y,3,'#443a7a');dot(x,y,2,[mint,'#8cb9ff',pink,gold][i])
        end()
    # Lit mechanical keyboard, mouse and a little speaker.
    p('M270 213H476L506 243H244Z','#201931')
    p('M287 216H389L404 236H275Z',ink)
    p('M287 215H389L404 233H275Z','#53527c')
    for j in range(4):
        for i in range(15):
            x=289+i*6+(i-7)*j//4
            c=pick(['#af94c5','#88b1dd','#c4aacf','#9384b8'])
            if i==0 or i==14:c=pink
            if j==3 and 4<=i<=10:c=mint
            rect(x,217+j*4,5+j//2,3,c)
    rect(308,229,47,3,mint)
    rect(428,219,16,16,ink,'rx="7"')
    rect(428,218,15,13,'#9d8fbe','rx="6"')
    rect(434,219,2,5,mint)
    rect(541,173,25,45,ink,'rx="2"')
    rect(543,175,20,40,'#312742')
    dot(553,185,5,ink);dot(553,185,2,pink)
    dot(553,203,9,'#19152c');dot(553,203,6,'#574061');dot(553,203,3,ink)
    pot(23,218,17)
    for i in range(24):
        dx,dy=r(-22,25),r(-34,-8)
        line(23,201,23+dx,201+dy,'#267376')
        leaf(23+dx//2,201+dy//2,dx//2,dy//2,pick(['#1e7775','#24a087','#60d197','#398a82','#1d5c69']))
    # Anglepoise and warm light falling over the sleeping tabby.
    glow(167,195,98,48,'lamp')
    for x,y,u,v in [(222,206,207,170),(207,170,177,160)]:
        line(x,y,u,v,ink,6);line(x,y,u,v,'#c57978',2)
        dot(u,v,4,ink);dot(u,v,2,'#ed966e')
    rect(205,205,33,5,ink);rect(207,205,29,2,'#f99970')
    glow(159,177,48,45,'lamp')
    dot(161,170,6,'#fff7c7')
    p('M164 154h11l5 8l-5 4l-3 9l-24 -10Z','#bf5665')
    p('M163 155h9l-12 10l-9 -2Z','#ff997a')
    line(148,165,172,175,gold,3)
    # Tail, body, ears, white socks, sleepy face.
    add('<ellipse cx="114" cy="226" rx="69" ry="6" fill="#30182e"/>')
    groupAnim('breathe',4,0,2)
    p('M61 220V205H66V199H73V194H83V191H106V194H114V198H126V223H64Z','#a84344','stroke="#391d35" stroke-width="3"')
    p('M62 217V205H67V199H74V195H84V192H105V195H113V199H125V216Z','#ee854b')
    p('M72 201V198H77V195H84V192H105V195H113V198H84V200Z','#ffbc66')
    for x in [84,95,106]:p(f'M{x} 195h5v7h-2v4h-2v-6h-1Z','#be5340')
    end()
    p('M72 224H56V220H51V212H56V209H60V214H70V216H103V220H107V225Z','#ed874d','stroke="#753446" stroke-width="2"')
    for x in [69,79,89]:rect(x,216,4,8,'#b54a39')
    rect(98,218,8,6,'#ffe0a1')
    groupAnim('ears',6,0,2)
    p('M116 210V191H120L128 199H142L150 191H154V213Z','#f49251','stroke="#683046" stroke-width="2"')
    p('M118 201V195L125 201ZM145 201L152 195V201Z','#d15a57')
    end()
    p('M113 203H118V200H151V203H156V217H152V222H118V218H113Z','#ffac60')
    p('M115 214H127V211H141V214H154V218H151V222H119V218H115Z','#ffe4b2')
    for x in [125,133,141]:rect(x,200,3,5,'#bf5941')
    for x in [120,140]:p(f'M{x} 209v2h7v-2h-2v1h-3v-1Z',ink)
    rect(132,214,4,2,'#894248')
    for x in [109,145]:
        rect(x,221,15,5,'#ffdfa1','rx="2"')
        rect(x,224,15,2,'#eea566')
    for i in range(2):
        groupAnim('steam',4,-i*2,14);label(158+i*5,199-i*6,'z','#fff7cf',8+i*2);end()
    # Coffee mug and steam.
    rect(194,214,10,11,'none','stroke="#eff6e0" stroke-width="3" rx="3"')
    rect(176,210,21,21,'#af98b4','rx="3"');rect(177,210,16,18,'#fff2cd')
    rect(177,210,19,2,'#7e4145')
    p('M181 217h3v2h2v-2h3v4h-2v2h-3v-2h-3Z','#dd5266')
    for i in range(2):
        groupAnim('steam',3,-1.5*i,12)
        p(f'M{183+i*5} 206l-2 -4l3 -4l-2 -5','none','stroke="#ffe3c9" stroke-width="1.5"')
        end()
    add('</svg>')
    return '\n'.join(out)
