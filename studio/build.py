"""Build the profile images. Only public, unauthenticated read endpoints."""
import argparse
from collections import Counter
from datetime import datetime
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import quote
from urllib.request import urlopen, Request
import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo
from room import render

HERE = Path(__file__).resolve().parent
USER = 'raychowdhury'
API = 'https://api.github.com'
NY = ZoneInfo('America/New_York')
METEO = ('https://api.open-meteo.com/v1/forecast?latitude=40.7128&longitude=-74.0060'
         '&current=temperature_2m,weather_code,is_day&daily=sunrise,sunset'
         '&temperature_unit=fahrenheit&timezone=America%2FNew_York&forecast_days=1')
SHORT = {'Python':'PY','TypeScript':'TS','Swift':'SW','JavaScript':'JS','Shell':'SH',
         'Jupyter Notebook':'IPYN','Kotlin':'KT','Rust':'RS','Ruby':'RB','Dart':'DART',
         'Objective-C':'OBJC','Dockerfile':'DOCK','C++':'C++'}

def fetch(url):
    request=Request(url,headers={'User-Agent':'raychowdhury-profile-studio'})
    with urlopen(request, timeout=12) as response:
        return response.read().decode('utf-8')

def getjson(url):
    return json.loads(fetch(url))

def conditions(code):
    if code == 0: return 'CLEAR'
    if code in (1,2): return 'PARTLY CLOUDY'
    if code == 3: return 'CLOUDY'
    if code in (45,48): return 'FOG'
    if 71<=code<=77 or code in (85,86): return 'SNOW'
    if 51<=code<=67 or 80<=code<=82: return 'RAIN'
    if code>=95: return 'STORM'
    return ''

def sky(now):
    try:
        forecast=getjson(METEO)
        current=forecast['current']
        times=forecast['daily']
        sunrise,sunset=[datetime.fromisoformat(times[t][0]).replace(tzinfo=NY) for t in ('sunrise','sunset')]
        if sunset.date()!=now.date():
            raise ValueError('Calendar rollover')
        period='day' if current['is_day'] else 'night'
        if min(abs((now-t).total_seconds()) for t in (sunrise,sunset))<=3200:
            period='sunset'
        return dict(sky=period,weather=conditions(current['weather_code']),temp=round(current['temperature_2m']))
    except (OSError,ValueError,KeyError,TypeError,IndexError):
        period='day' if 7<=now.hour<18 else 'night'
        return dict(sky=period,weather=period.upper(),temp=None)

def calendar(html):
    days={}
    for tag in re.findall(r'<td\b[^>]*>',html,re.I):
        fields=dict(re.findall(r'data-(date|level)="([0-9-]+)"',tag))
        if 'date' in fields and fields.get('level') in list('01234'):
            days[fields['date']]=int(fields['level'])
    dates=sorted(days)[-365:]
    if len(dates)<365: return {}
    runs=''.join('1' if days[k] else '0' for k in dates)
    return dict(active=runs.count('1'),best=max(map(len,runs.split('0'))),ending=dates[-1])

def public_data():
    profile=getjson(f'{API}/users/{USER}')
    result=dict(repos=int(profile['public_repos']),followers=int(profile['followers']))
    repos=[]
    for page in range(1,11):
        rows=getjson(f'{API}/users/{USER}/repos?type=owner&sort=pushed&direction=desc&per_page=100&page={page}')
        repos.extend(x for x in rows if x.get('private') is False and x['name']!=USER and not x.get('fork'))
        if len(rows)<100: break
    langs=Counter(x['language'] for x in repos if x.get('language'))
    result['languages']=[SHORT.get(k,k.upper()[:4]) for k,_ in langs.most_common(6)]
    changes=[]
    for repo in [v for v in repos if v.get('size')][:10]:
        name=repo['name']
        try:
            tip=getjson(f'{API}/repos/{USER}/{quote(name,safe="")}/commits?per_page=1')[0]
            sha=tip['sha']
            if re.fullmatch(r'[a-f0-9]{40}',sha):
                changes.append((tip['commit']['committer']['date'],name,sha[:7]))
        except (OSError,ValueError,KeyError,TypeError,IndexError):
            continue
        if len(changes)==3: break
    if len(changes)!=3: raise RuntimeError('Missing public commits. Retaining prior render.')
    result['commits']=[[name,sha] for _,name,sha in sorted(changes,reverse=True)]
    try:
        result.update(calendar(fetch(f'https://github.com/users/{USER}/contributions')))
    except (OSError,ValueError):
        pass
    result.update(sky(datetime.now(NY)))
    return result

def stats(data):
    fields=[('Public repos',data['repos']),('Followers',data['followers'])]
    if 'active' in data:
        fields.extend([('Active days',data['active']),('Best streak',str(data['best'])+' d')])
    description=', '.join(k+' '+str(v) for k,v in fields)
    note='365 DAYS  /  '+data['ending'] if 'active' in data else 'PUBLIC PROFILE'
    parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 127" width="1600" height="254" font-family="DejaVu Sans Mono, monospace">',
           '<title>'+escape(description+' · '+note)+'</title>',
           '<rect width="800" height="127" rx="9" fill="#13152e"/>',
           '<path d="M22 18h6v6h-6zM29 11h6v6h-6zM29 25h6v6h-6zM36 18h6v6h-6z" fill="#73ffe2"/>',
           '<text x="53" y="27" font-size="16" font-weight="bold" letter-spacing="1" fill="#73ffe2">GITHUB ACTIVITY</text>',
           f'<text x="775" y="27" text-anchor="end" font-size="15" fill="#b8b8db">{note}</text>']
    for i,(k,v) in enumerate(fields):
        x=24+i*800//len(fields)
        if i:parts.append(f'<path d="M{x-22} 49v56" stroke="#3d395e" stroke-width="2"/>')
        c=['#ffe0a1','#ff98bf','#7ff1d4','#c4aeff'][i]
        parts.append(f'<text x="{x}" y="79" font-weight="bold" font-size="36" fill="{c}">{v}</text>')
        parts.append(f'<text x="{x}" y="107" font-size="19" fill="#e5e5ff">{k}</text>')
    return '\n'.join(parts+['</svg>'])

def build(data):
    files={'window.svg':render(data),'activity.svg':stats(data)}
    for svg in files.values(): ET.fromstring(svg)
    for name,svg in files.items():
        (HERE/name).write_text(svg+'\n',encoding='utf-8')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--sample',action='store_true')
    args=parser.parse_args()
    data=json.loads((HERE/'sample.json').read_text()) if args.sample else public_data()
    build(data)
    print('Sample' if args.sample else 'Public refresh', json.dumps(data,sort_keys=True))
    if data['temp'] is None:
        print('::warning::Weather unavailable. Showing local time of day only.')
    if 'active' not in data:
        print('::warning::Incomplete calendar. Showing profile totals only.')
