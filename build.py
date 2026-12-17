"""Run with Python 3.11+ and Pillow."""
import json, re, io, os
from urllib.request import Request,urlopen
from pathlib import Path
from PIL import Image, ImageOps
from html import escape

user='raychowdhury'
profile_api='https://api.github.com/users/'+user
def fetch(url,key):
    if os.getenv('LOCAL_SNAPSHOT'):
        return Path('/tmp/'+key).read_bytes()
    request=Request(url,headers={'User-Agent':'ray-profile'})
    token=os.getenv('GITHUB_TOKEN') if url==profile_api else None
    if token:
        # Do not forward the token if the API redirects this request.
        request.add_unredirected_header('Authorization','Bearer '+token)
    return urlopen(request,timeout=30).read()

profile=json.loads(fetch(profile_api,'user'))
photo=Image.open(io.BytesIO(fetch(profile['avatar_url'],'avatar')))
pixels=ImageOps.autocontrast(photo.convert('L').resize((40,40)),cutoff=2)
calendar=fetch('https://github.com/users/'+user+'/contributions','cal').decode()
days=sorted(dict(re.findall(r'data-date="([0-9-]+)"[^>]*data-level="([0-4])"',calendar)).items())[-365:]
if len(days)!=365: raise ValueError('Incomplete public contribution calendar')
levels=[int(v) for _,v in days]
active=''.join('1' if v else '0' for v in levels)
current=len(active.removesuffix('0').split('0')[-1])
best=max(map(len,active.split('0')))
font=dict(R=[30,17,17,30,20,18,17],A=[14,17,17,31,17,17,17],Y=[17,17,10,4,4,4,4],
 H=[17,17,17,31,17,17,17],N=[17,25,25,21,19,19,17],C=[15,16,16,16,16,16,15],
 O=[14,17,17,17,17,17,14],W=[17,17,17,21,21,21,10],D=[30,17,17,17,17,17,30],
 U=[17,17,17,17,17,17,14])
projects={'SynapseOps':'Connect APIs and data sources','PromptForge':'Turn tasks into structured prompts','selfmastery-30':'Build a habit in 30 days'}
alts={}
for theme in ['dark','light']:
    dark=theme=='dark'
    bg,ink,muted,grid,low,mid,high,accent=('#0c1520 #ecf6ff #a5b9ce #1d3040 #14545a #128675 #31c89d #94fbd3' if dark else '#f3f8fa #102537 #445e72 #dce9ec #99dace #49b7a2 #09806e #00534a').split()
    palette=[grid,low,mid,high,accent]
    def dot(x,y,s,c,delay):
        return f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{1 if s<8 else 2}" fill="{c}" style="animation-delay:{delay}ms"/>'
    def label(x,y,t,size=22,color=None,weight=500):
        return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color or ink}">{escape(str(t))}</text>'
    def save(name,w,h,body,alt):
        alts[name]=alt
        Path(f'cards/{name}-{theme}.svg').write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Arial, sans-serif">
<title>{escape(alt)}</title>
<style>@keyframes light{{from{{opacity:.12}}to{{opacity:1}}}}@media (prefers-reduced-motion:no-preference){{g rect{{animation:light .45s both}}}}</style>
<rect width="100%" height="100%" rx="18" fill="{bg}"/><g>{body}</g></svg>''')
    save('portrait',264,264,''.join(dot(12+x*6,12+y*6,5,palette[(pixels.getpixel((x,y)) if dark else 255-pixels.getpixel((x,y)))*5//256],(x+y)*13) for x in range(40) for y in range(40)),'Rayhan Chowdhury in contribution squares')
    body=''
    for row,word in enumerate(['RAYHAN','CHOWDHURY']):
        for y in range(7):
            for x in range(53):
                col,i=divmod(x,6)
                on=col<len(word) and i<5 and font[word[col]][y] & (16>>i)
                body+=dot(26+11*x,31+row*89+y*11,9,(accent if row==0 else high) if on else grid,row*470+x*17+y*8)
    save('name',634,264,body+label(26,232,'SOFTWARE ENGINEERING   /   NEW YORK',21,muted,700),'Rayhan Chowdhury · Software engineering · New York')
    def header(index,title,w):
        return label(26,40,f'0{index}   /   {title}',19,accent,700)+''.join(dot(w-104+x*13,23+y*13,10,palette[(x+y+index)%5],x*95+y*30) for x in range(6) for y in range(2))
    lines=['I build e-invoicing systems for the Middle East.','I’m exploring how AI can help teams check invoices','and connect tax software to ERP systems.']
    save('about',920,188,header(1,'ABOUT',920)+''.join(label(26,87+i*36,t,27) for i,t in enumerate(lines)),' '.join(lines))
    stack=[('Web','TypeScript · Angular · React · Node.js'),('Mobile & data','Swift · Python · Pandas · TensorFlow'),('Infrastructure','AWS · Docker · MySQL · Redis')]
    save('stack',920,206,header(2,'STACK',920)+''.join(label(26,89+43*i,k,23,muted)+label(255,89+43*i,v,25) for i,(k,v) in enumerate(stack)),' · '.join(v for k,v in stack))
    for name,index,title,values in [('stats',3,'GITHUB',[(profile['public_repos'],'Public repos'),(profile['followers'],'Followers'),(active.count('1'),'Active days')]),('streak',4,'STREAK',[(current,'Current'),(best,'Longest'),(active[-30:].count('1'),'Last 30 days')])]:
        body=header(index,title,452)
        for i,(n,k) in enumerate(values):
            body+=label(24+i*143,105,n,41,ink,700)+label(24+i*143,136,k,18,muted)
        body+=label(24,181,'Activity · 365 days' if name=='stats' else 'Days · 365-day window',17,muted)
        body+=label(317,181,days[-1][0],16,muted)
        save(name,452,205,body,title+' · '+', '.join(f'{k} {n}' for n,k in values)+' · 365-day window ending '+days[-1][0])
    save('projects',920,213,header(5,'SELECTED PROJECTS',920)+''.join(label(26,91+i*44,k,24,ink,700)+label(290,91+i*44,v,24,muted) for i,(k,v) in enumerate(projects.items())),' · '.join(k+' — '+v for k,v in projects.items()))

def picture(n,w):
    return f'<picture><source media="(prefers-color-scheme: dark)" srcset="./cards/{n}-dark.svg"><img width="{w}%" src="./cards/{n}-light.svg" alt="{escape(alts[n])}"></picture>'
rows=[picture('portrait',28)+' '+picture('name',67),picture('about',97),picture('stack',97),picture('stats',48)+' '+picture('streak',48),picture('projects',97)]
links=' · '.join(f'[{k}](https://github.com/{user}/{k})' for k in projects)
Path('README.md').write_text('\n\n'.join(rows+[links+' · [LinkedIn](https://linkedin.com/in/rayhan-chowdhury)'])+'\n')
