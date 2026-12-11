"""Build docs/tree.json from GGG's poe2-skilltree-export.

Usage:
  python scripts/build_tree.py EXPORT_DIR [--old OLD_DATA_JSON] [--out docs] [--keywords KEYWORDS_JSON]

EXPORT_DIR is a clone of https://github.com/grindinggear/poe2-skilltree-export
--old is a data.json from an earlier tag, used to flag new and changed nodes.
"""
import json,re,sys,os,shutil,argparse,tempfile
ap=argparse.ArgumentParser()
ap.add_argument('export')
ap.add_argument('--old')
ap.add_argument('--out',default='docs')
ap.add_argument('--keywords',help='keywords.json from the RePoE poe2 export, for keyword tooltips')
args=ap.parse_args()
KWPATH=args.keywords
src=os.path.join(args.export,'data.json'); out=os.path.join(args.out,'tree.json')
diff_path=None
if args.old:
    import subprocess
    diff_path=os.path.join(tempfile.mkdtemp(),'diff.json')
    subprocess.run([sys.executable,os.path.join(os.path.dirname(__file__),'diff_versions.py'),args.old,src,'--out',diff_path],check=True)
d=json.load(open(src))
N=d['nodes']
def clean(s):
    s=re.sub(r'\[([^\]|]+)\|([^\]]+)\]',r'\2',s)
    s=re.sub(r'\[([^\]]+)\]',r'\1',s)
    s=re.sub(r'<[^>]*>','',s).replace('{','').replace('}','')
    return s
cls_names={}
for i,c in enumerate(d['classes']): cls_names[i]=c['name']
asc_names={}
for c in d['classes']:
    for a in c['ascendancies']:
        if a.get('name'): asc_names[a['id']]=(a['name'],c['name'])
SK=json.load(open(os.path.join(args.export,'assets','skills.json')))['frames']
ICONS=[];ICI={}
def icon(v):
    ic=v.get('icon','')
    if not ic: return -1
    for pre in (['keystoneActive'] if v.get('isKeystone') else ['notableActive'] if v.get('isNotable') else [])+['normalActive','notableActive','keystoneActive']:
        k=pre+':'+ic
        if k in SK:
            if k not in ICI:
                f=SK[k]['frame'];ICI[k]=len(ICONS);ICONS.append([f['x'],f['y'],f['w'],f['h']])
            return ICI[k]
    return -1
ids=[k for k,v in N.items() if 'x' in v]
idx={k:i for i,k in enumerate(ids)}
KWRE=re.compile(r'\[([A-Za-z][A-Za-z0-9]*)(?:\|[^\]]*)?\]')
KWUSED=set()
def kwlist(v):
    raw=list(v.get('stats',[]))
    for ve in v.get('variantEffects',[]) or []:
        ov=d['skillOverrides'].get(str(ve.get('effect')),{})
        raw+=ve.get('stats') or ov.get('stats') or []
    ks=[]
    for s in raw:
        for m in KWRE.finditer(s):
            if m.group(1) not in ks: ks.append(m.group(1))
    KWUSED.update(ks)
    return ks
VAR={}
for k in ids:
    for j,ve in enumerate(N[k].get('variantEffects',[]) or []):
        VAR[str(ve.get('effect'))]=[k,j]
def ucon(v):
    u=v.get('unlockConstraint')
    if not u: return -1
    s=str(u['nodes'][0])
    if s in idx: return idx[s]
    if s in VAR: return [idx[VAR[s][0]],VAR[s][1]]
    return -1
nodes=[]
for k in ids:
    v=N[k]
    t=0
    if v.get('isKeystone'): t=2
    elif v.get('isJewelSocket'): t=3
    elif v.get('isMastery'): t=4
    elif v.get('classStartIndex') is not None: t=5
    elif v.get('isAscendancyStart'): t=6
    elif v.get('isNotable'): t=1
    elif v.get('isGenericAttribute'): t=7
    stats=[clean(s) for s in v.get('stats',[])]
    variants=[]
    for ve in v.get('variantEffects',[]) or []:
        ov=d['skillOverrides'].get(str(ve.get('effect')),{})
        label=ov.get('name') or (ve.get('grantedSkill') or {}).get('typeLine','') or 'Option'
        vs=[clean(s) for s in (ve.get('stats') or ov.get('stats') or [])]
        if ve.get('grantedSkill'): vs=['Grants skill: '+ve['grantedSkill'].get('typeLine','')]+vs
        variants.append([label,vs])
    if v.get('recipe'): stats.append('Anoint: '+', '.join(v['recipe']))
    name=v.get('name','')
    if t==5:
        si=v['classStartIndex']; name=' / '.join(cls_names[i] for i in si if i in cls_names)
    asc=v.get('ascendancyId','')
    if t==6 and asc in asc_names: name=asc_names[asc][0]
    nodes.append([round(v['x']),round(v['y']),t,name,stats,asc,1 if v.get('hideConnection') else 0, v.get('classStartIndex') or [], int(k), icon(v), (1 if v.get('isBlighted') else 0)|(2 if (v.get('isMultipleChoiceVariant') or v.get('isMultipleChoice')) else 0), ucon(v), variants, v.get('id',''), kwlist(v)])
edges=[];seen=set()
for k in ids:
    v=N[k]
    conn={c['to']:c for c in v.get('connections',[])}
    for o in v['out']:
        if o not in idx: continue
        w=N[o]
        if v.get('ascendancyId','')!=w.get('ascendancyId',''): continue
        key=tuple(sorted((k,o)))
        if key in seen: continue
        seen.add(key)
        arc=None
        c=conn.get(o)
        if c is None:
            c2={x['to']:x for x in w.get('connections',[])}.get(k)
            c=c2
        if c and c['orbit']!=0:
            arc=[round(c['orbitX']),round(c['orbitY'])]
        elif v['group']==w['group'] and v['orbit']==w['orbit'] and v['orbit']>0:
            g=d['groups'][str(v['group'])]; arc=[round(g['x']),round(g['y'])]
        e=[idx[k],idx[o]]
        if arc: e+=arc
        edges.append(e)
ascl=[[a,n,c] for a,(n,c) in asc_names.items()]
O=d['skillOverrides']
def ovr(pairs):
    out={}
    for k,v in (pairs or {}).items():
        o=O.get(str(v))
        if not o or k not in idx: continue
        base=N[k]
        oo=dict(o); oo['isNotable']=base.get('isNotable'); oo['isKeystone']=base.get('isKeystone')
        out[idx[k]]=[o.get('name',''),[clean(s) for s in o.get('stats',[])],icon(oo),kwlist(o)]
    return out
OV={}
for c in d['classes']:
    if c.get('overridePairs'): OV[c['name']]=ovr(c['overridePairs'])
    for a in c['ascendancies']:
        if a.get('overridePairs'): OV[a['id']]=ovr(a['overridePairs'])
CH={}
if diff_path:
    df=json.load(open(diff_path))
    for x in df['added']:
        if x[0] in idx: CH[idx[x[0]]]=1
    for x in df['changed']:
        if x[0] in idx: CH[idx[x[0]]]=[x[1],x[2]]
KWD={}
if KWPATH:
    KW=json.load(open(KWPATH))
    for k in sorted(KWUSED):
        e=KW.get(k) or {}
        if e.get('definition'): KWD[k]=[e.get('term') or k,re.sub(r'\s*\r?\n\s*',' ',clean(e['definition'])).strip()]
data={'kw':KWD,'ch':CH,'ov':OV,'icons':ICONS,'nodes':nodes,'edges':edges,'asc':ascl,'classes':[c['name'] for c in d['classes']]}
json.dump(data,open(out,'w'),separators=(',',':'))
print(len(nodes),len(edges))

for f in ['skills.webp','skills-disabled.webp','frame.webp']:
    shutil.copy(os.path.join(args.export,'assets',f),os.path.join(args.out,f))
print('wrote',out)
