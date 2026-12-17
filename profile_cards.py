"""Build the light and dark profile cards from public GitHub data."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from html import escape
from io import BytesIO
import json, os, random, urllib.request
from pathlib import Path
from PIL import Image, ImageOps

user = 'msuhaim491'
out = Path('assets/squares')
out.mkdir(parents=True, exist_ok=True)

def api(path, body=None):
    headers = {'Authorization': 'Bearer ' + os.environ['GH_TOKEN'], 'Content-Type': 'application/json'}
    req = urllib.request.Request('https://api.github.com/' + path, json.dumps(body).encode() if body else None, headers)
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)

info = api('users/' + user)
repos = api('users/' + user + '/repos?type=owner&per_page=100')
langs = Counter()
for r in repos:
    if not r['fork'] and r['name'] != user and not r['private']:
        langs.update(api('repos/' + r['full_name'] + '/languages'))
query = '{user(login:"msuhaim491"){contributionsCollection{contributionCalendar{weeks{contributionDays{contributionCount date}}}}}}'
weeks = api('graphql', {'query':query})['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
days = [d['contributionCount'] for w in weeks for d in w['contributionDays']]
best = run = 0
for n in days:
    run = run + 1 if n else 0
    best = max(run, best)
with urllib.request.urlopen(info['avatar_url'], timeout=30) as f:
    photo = ImageOps.fit(Image.open(BytesIO(f.read())).convert('L'), (88,88))
photo = ImageOps.autocontrast(photo, cutoff=2)
letters = ['01111 10000 10000 01110 00001 00001 11110', '10001 10001 10001 10001 10001 10001 01110', '10001 10001 10001 11111 10001 10001 10001', '01110 10001 10001 11111 10001 10001 10001', '111 010 010 010 010 010 111', '10001 11011 10101 10101 10001 10001 10001']

def rect(x,y,w,h,c,r=2):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" rx="{r}"/>'

def text(x,y,value,size=18,color=None,weight=500,anchor='start',mono=False):
    font = 'monospace' if mono else 'Arial, sans-serif'
    return f'<text x="{x}" y="{y}" fill="{color or ink}" font-family="{font}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>'

def appear(s,delay):
    return f'<g style="animation:build .38s {delay:.3f}s both">{s}</g>'

def save(name,h,s):
    style = '<style>@keyframes build{from{opacity:0;transform:translateY(5px)}to{opacity:1;transform:translateY(0)}}@media(prefers-reduced-motion:reduce){g{animation:none!important}}</style>'
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="{h}" viewBox="0 0 960 {h}">{style}' + rect(0,0,960,h,border,18) + rect(1,1,958,h-2,bg,17) + s + '</svg>'
    (out / f'{name}-{mode}.svg').write_text(svg, encoding='utf8')

def heading(label,right):
    return rect(30,25,11,11,red) + text(53,37,label,17,ink,700,mono=True) + text(930,37,right,15,muted,500,'end',True)

for mode in ['dark','light']:
    dark = mode == 'dark'
    bg,border,ink,muted,red,soft = ('#160e11','#452129','#ffefed','#d2a9aa','#ff525b','#37171d') if dark else ('#fff8f6','#f0d3d1','#311619','#815758','#c51930','#f9dfdd')
    rng = random.Random(491)
    groups = defaultdict(list)
    for y in range(88):
        for x in range(88):
            v = photo.getpixel((x,y))/255
            rgb = (int(44+211*v),int(5+95*v**1.6),int(15+92*v**1.6)) if dark else (int(116+139*v),int(5+229*v),int(22+206*v))
            groups[int((x+y)/6+rng.random()*9)].append(rect(20+x*3,20+y*3,2.86,2.86,'#%02x%02x%02x'%rgb,.35))
    s = ''.join(appear(''.join(g),i*.026) for i,g in groups.items())
    s += text(321,51,'MUHAMMAD',19,red,700,mono=True) + text(927,51,'@msuhaim491',16,muted,500,'end',True)
    pixels = set()
    pos = 0
    for glyph in letters:
        for y,row in enumerate(glyph.split()):
            for x,b in enumerate(row):
                if b=='1': pixels.add((pos+x,y))
        pos += len(row)+1
    for x in range(33):
        col = ''
        for y in range(7):
            c = rng.choice(['#ff3848','#ff5259','#f52e42','#ff7370'] if dark else ['#b91029','#e12335','#fa4451','#cc152c']) if (x,y) in pixels else soft
            col += rect(321+x*18.4,72+y*18.4,15.7,15.7,c,3)
        s += appear(col,.22+x*.031)
    s += appear(text(321,242,'Native Android & full-stack web developer',26,ink,700)+text(321,273,'Pakistan   /   Creator of SNJ Gold Rates',18,muted),.85)
    save('intro',304,s)
    s = heading('ABOUT ME','01 / PROFILE')
    rows = [('ANDROID','I build native apps with Kotlin and Jetpack Compose.','mobile'),('WEB','I use React and Node.js for storefronts and dashboards.','full stack'),('PUBLISHED','SNJ Gold Rates tracks prices and calculates jewellery costs.','Google Play'),('OFFLINE','PocketLedger keeps expense records on your device.','Room'),('BUSINESS','StockDesk connects inventory, sales and invoices.','SQLite'),('ORDERING','Dastarkhwan takes a meal from menu to checkout.','Workers')]
    for i,(key,line,tag) in enumerate(rows):
        y = 80+i*36
        s += appear(rect(30,y-13,10,10,red)+text(54,y,key,15,red,700,mono=True)+text(171,y,line,19)+text(930,y,tag,15,muted,500,'end',True),.12*i)
    save('about',288,s)
    s = heading('TECH STACK','02 / TOOLS')
    for i,(title,mark,color) in enumerate([('Kotlin','K','#9d55ff'),('Compose','◇','#28ab76'),('React','⚛','#168fb9'),('TypeScript','TS','#3178c6'),('Node.js','JS','#438348'),('SQLite','SQL','#2878ae'),('Firebase','▲','#df7600'),('Git','⑂','#e94c31')]):
        x = 81+i*114
        icon = rect(x-26,65,52,52,color,10)+text(x,100,mark,22 if len(mark)>1 else 32,'white',700,'middle')
        if i==2:
            icon = ''.join(f'<ellipse cx="{x}" cy="91" rx="26" ry="10" transform="rotate({a} {x} 91)" stroke="{color}" stroke-width="2.6" fill="none"/>' for a in (0,60,120))+rect(x-4,87,8,8,color,4)
        if i==7:
            icon = f'<g transform="translate({x} 91) rotate(45)">'+rect(-20,-20,40,40,color,4)+'<path d="M-20 -7H8M-7 -7V9" stroke="white" stroke-width="3"/>'+''.join(rect(a-4,b-4,8,8,'white',4) for a,b in [(-7,-7),(8,-7),(-7,9)])+'</g>'
        s += appear(icon+text(x,148,title,17,ink,600,'middle'),i*.1)
    save('tools',175,s)
    s = heading('GITHUB ACTIVITY','03 / LAST 12 MONTHS')
    for i,(val,label) in enumerate([(sum(days),'Contributions'),(sum(n>0 for n in days),'Active days'),(best,'Best streak · days'),(info['public_repos'],'Public repos')]):
        x = 32+i*229
        s += appear(text(x,102,val,43,red,700)+text(x,130,label,18,muted),i*.15)
    for i,w in enumerate(weeks):
        col = ''
        for j,d in enumerate(w['contributionDays']):
            n = d['contributionCount']
            col += rect(31+17*i,159+j*17,14,14,soft if not n else '#ff9090' if n<3 else '#ff5057' if n<10 else '#c61632',3)
        s += appear(col,i*.022)
    save('activity',303,s)
    s = heading('LANGUAGES','04 / PUBLIC CODE BY SIZE')
    for i,(name,count) in enumerate(langs.most_common(5)):
        y = 81+i*36
        pct = count/sum(langs.values())
        row = text(30,y,name,18)+text(930,y,f'{pct:.1%}',17,muted,600,'end',True)
        for j in range(40):
            row += rect(195+j*16,y-13,13,13,red if j<round(40*pct) else soft)
        s += appear(row,.12*i)
    save('languages',76+36*min(5,len(langs)),s)
    stamp = datetime.now(timezone.utc).strftime('%d %b %Y')
    save('footer',63,heading('SUHAIM  /  @msuhaim491','UPDATED  '+stamp.upper()))
