"""Checks the built jar against Minecraft's own command and registry data, then simulates the loot.
Usage: python tests/validate.py mods/oneblock-point-blank.jar"""
import json,re,sys,zipfile,random,collections
from net import get
MC='26.1.2'
def vanilla(name):
    return json.loads(get(f'https://raw.githubusercontent.com/misode/mcmeta/{MC}-summary/{name}/data.min.json'))
cmd=vanilla('commands'); reg=vanilla('registries')
z=zipfile.ZipFile(sys.argv[1]); installed=set(sys.argv[2].split(',')) if len(sys.argv)>2 and sys.argv[2] else None
files={n:z.read(n).decode() for n in z.namelist() if not n.endswith('.nbt')}; err=[]
J={}
for n,t in files.items():
    if n.endswith('.json'):
        try:J[n]=json.loads(t)
        except Exception as e: err.append((n,str(e)))
fn={n[len('data/obpb/function/'):-11] for n in files if n.endswith('.mcfunction')}
LT={n[len('data/obpb/loot_table/'):-5]:J[n] for n in J if '/loot_table/' in n}
TG={n[len('data/obpb/tags/item/'):-5]:J[n] for n in J if '/tags/item/' in n}
blocks=set(reg['block']);items=set(reg['item'])
strip=lambda s:s.replace('minecraft:','')
# ---- commands
objs=set(re.findall(r'objectives add (\S+)',files['data/obpb/function/load.mcfunction']))
def tok(s):  # split one arg respecting brackets/quotes
    d=0;q=None;i=0
    while i<len(s):
        c=s[i]
        if q:
            if c=='\\':i+=1
            elif c==q:q=None
        elif c in '"\'':q=c
        elif c in '[{':d+=1
        elif c in ']}':d-=1
        elif c==' ' and d==0:break
        i+=1
    return s[:i],s[i+1:] if i<len(s) else None
def arg(p,node,s):
    n={'minecraft:vec3':3,'minecraft:block_pos':3,'minecraft:vec2':2,'minecraft:column_pos':2,'minecraft:rotation':2}.get(p,1)
    if p in('brigadier:string',) and node.get('properties',{}).get('type')=='greedy':return s,None
    out=[];r=s
    for _ in range(n):
        if r is None:return None,None
        a,r=tok(r);out.append(a)
    a=out[0];ok=True
    if n>1: ok=all(re.fullmatch(r'[~^]?-?\d*(\.\d+)?',x) and x for x in out)
    elif p=='brigadier:integer':ok=bool(re.fullmatch(r'-?\d+',a))
    elif p in('brigadier:float','brigadier:double'):ok=bool(re.fullmatch(r'-?\d+(\.\d+)?',a))
    elif p=='brigadier:bool':ok=a in('true','false')
    elif p in('minecraft:entity',):ok=bool(re.fullmatch(r'@[aeprsn](\[.*\])?',a)) 
    elif p=='minecraft:score_holder':ok=a=='*' or bool(re.fullmatch(r'(@[aeprsn](\[.*\])?|#\w+)',a))
    elif p=='minecraft:objective':ok=a in objs
    elif p in('minecraft:int_range',):ok=bool(re.fullmatch(r'-?\d*(\.\.)?-?\d*',a))
    elif p=='minecraft:function':ok=a.startswith('obpb:') and a[5:] in fn
    elif p=='minecraft:loot_table':ok=a.startswith('obpb:') and a[5:] in LT
    elif p=='minecraft:block_state':ok=strip(a) in blocks
    elif p=='minecraft:block_predicate':ok=a=='#obpb:empty' or strip(a) in blocks
    elif p=='minecraft:component':
        try:json.loads(a)
        except Exception:ok=False
    elif p=='minecraft:swizzle':ok=set(a)<=set('xyz')
    elif p=='minecraft:operation':ok=a in('=','+=','-=','%=','*=','/=','<','>','><')
    elif p=='minecraft:dimension':ok=a in('minecraft:overworld','minecraft:the_nether','minecraft:the_end','obpb:arena')
    elif p in('minecraft:resource','minecraft:resource_location','minecraft:resource_key'):
        r_=node.get('properties',{}).get('registry','').replace('minecraft:','')
        ok= strip(a) in reg.get(r_,[strip(a)])
        if 'sound' in a or a.startswith('minecraft:ui'): ok=strip(a) in reg['sound_event']
    return (out,r) if ok else (None,None)
def parse(node,s):
    if s is None or s=='': return bool(node.get('executable'))
    if 'redirect' in node: 
        node=cmd['children'][node['redirect'][0]]
    kids=node.get('children')
    if not kids:
        return False
    for k,c in kids.items():
        if c['type']=='literal':
            a,r=tok(s)
            if a==k:
                if k=='run' and not c.get('children') and 'redirect' not in c: return parse(cmd,r)
                if parse(c,r):return True
    for k,c in kids.items():
        if c['type']=='argument':
            a,r=arg(c['parser'],c,s)
            if a is not None and parse(c,r):return True
    return False
nc=0
for n,t in files.items():
    if not n.endswith('.mcfunction'):continue
    for i,l in enumerate(t.split('\n')):
        l=l.strip()
        if not l or l[0]=='#':continue
        if l[0]=='$':l=re.sub(r'\$\((\w+)\)',lambda m:'minecraft:overworld' if m[1]=='d' else '1.5',l[1:])
        nc+=1
        if not parse(cmd,l):err.append((n,i+1,l))
        for x in re.findall(r'type=([\w:]+)',l):
            if strip(x) not in reg['entity_type']:err.append((n,'entity',x))
for n,t in files.items():
    for x in re.findall(r'place template obpb:(\S+)',t):
        if f'data/obpb/structure/{x}.nbt' not in z.namelist():err.append((n,'missing arena piece',x))
# ---- tags/tables
for k,v in TG.items():
    for e in v['values']:
        if e.get('required') is not False:err.append((k,'not optional',e))
def tag(t):return [e['id'] for e in TG[t.split(':')[1]]['values'] if installed is None or e['id'].split(':')[1] in installed]
def roll(name,depth=0):
    o=[]
    for p in LT[name]['pools']:
        for _ in range(p['rolls']):
            L=[]
            for e in p['entries']:
                w=e.get('weight',1)
                if e['type']=='minecraft:tag' and e['expand']: L+=[(w,dict(e,one=i)) for i in tag(e['name'])]
                else:L.append((w,e))
            if not L:continue
            e=random.choices([x[1] for x in L],[x[0] for x in L])[0]
            if e['type']=='minecraft:loot_table':o+=roll(e['value'].split(':')[1],depth+1);continue
            c=1
            for f in e.get('functions',[]):c=f['count'] if isinstance(f['count'],int) else random.randint(f['count']['min'],f['count']['max'])
            if e['type']=='minecraft:item':o.append((e['name'],c))
            elif e['expand']:o.append((e['one'],c))
            else:o+=[(i,c) for i in tag(e['name'])]
    return o
for n,v in LT.items():
    for p in v['pools']:
        if not p['entries'] : err.append((n,'empty pool'))
        for e in p['entries']:
            if e['type']=='minecraft:item' and strip(e['name']) not in items:err.append((n,e['name']))
            if e['type']=='minecraft:tag' and e['name'].split(':')[1] not in TG:err.append((n,'tag',e['name']))
            if e['type']=='minecraft:loot_table' and e['value'].split(':')[1] not in LT:err.append((n,'ref',e['value']))
            if not isinstance(e.get('weight',1),int) or e.get('weight',1)<1:err.append((n,'weight',e))
guns={e['id'] for e in TG['all_guns']['values']};ammo={e['id'] for e in TG['all_ammo']['values']}
for n,v in LT.items():
    if not isinstance(v['pools'],list):err.append((n,'pools shape'));continue
    for p in v['pools']:
        if not isinstance(p['entries'],list):err.append((n,'entries shape'));continue
        for e in p['entries']:
            if not isinstance(e.get('functions',[]),list):err.append((n,'functions shape'))
for n,v in TG.items():
    if not isinstance(v['values'],list):err.append((n,'values shape'))
for l in ['setblock ~ ~ ~ minecraft:nope','execute if score #a obpb matches 1 runn say','loot give @s loot obpb:nope','gamerule keepInventory true']:
    assert not parse(cmd,l),l
print('files',len(files),'commands',nc,'tables',len(LT),'tags',len(TG),'errors',len(err));[print('  ',e) for e in err[:15]]
bad=len(err)
for ph in range(1,6):
    N=20000;c=collections.Counter();emp=0;lone=0;seen=set()
    for _ in range(N):
        d=roll(f'phase/{ph}');g=[i for i,_ in d if i in guns];a=[i for i,_ in d if i in ammo]
        seen|=set(g)
        if not d:emp+=1
        if g and not a:lone+=1
        c['gun+ammo' if g and a else 'ammo' if a else 'vanilla' if d and d[0][0].startswith('minecraft') else 'gear']+=1
    bad+=lone
    print('phase',ph,{k:f'{100*v/N:.1f}%' for k,v in c.most_common()},'empty',emp,'gun without ammo',lone,'different guns',len(seen))

if bad: sys.exit('FAILED: see the lines above')
print('All checks passed')
