"""Diff two poe2-skilltree-export data.json files.

Usage: python scripts/diff_versions.py OLD_DATA_JSON NEW_DATA_JSON [--out diff.json]
"""
import json,re,sys,collections,argparse
ap=argparse.ArgumentParser();ap.add_argument('old');ap.add_argument('new');ap.add_argument('--out',default='diff.json');args=ap.parse_args()
a=json.load(open(args.old));b=json.load(open(args.new))
cl=lambda s:re.sub(r'\[([^\]|]+)\|([^\]]+)\]',r'\2',s).replace('[','').replace(']','')
def table(d):
    out={}
    for k,v in d['nodes'].items():
        if 'name' not in v: continue
        out[k]=(v['name'],tuple(cl(s) for s in v.get('stats',[])),v.get('ascendancyId',''),'K' if v.get('isKeystone') else 'N' if v.get('isNotable') else 'J' if v.get('isJewelSocket') else '')
    return out
A=table(a);B=table(b)
added=[k for k in B if k not in A];removed=[k for k in A if k not in B]
changed=[k for k in B if k in A and A[k][:2]!=B[k][:2]]
print('nodes',len(A),'->',len(B),'added',len(added),'removed',len(removed),'changed',len(changed))
asc_old={x['id']:x['name'] for c in a['classes'] for x in c['ascendancies'] if x.get('name')}
asc_new={x['id']:x['name'] for c in b['classes'] for x in c['ascendancies'] if x.get('name')}
print('asc added',set(asc_new.values())-set(asc_old.values()),'removed',set(asc_old.values())-set(asc_new.values()))
json.dump({'added':[(k,)+B[k][:1]+(list(B[k][1]),B[k][2],B[k][3]) for k in added],'removed':[(k,)+A[k][:1]+(list(A[k][1]),A[k][2],A[k][3]) for k in removed],'changed':[(k,A[k][0],list(A[k][1]),B[k][0],list(B[k][1]),B[k][2],B[k][3]) for k in changed]},open(args.out,'w'),indent=0)
c=collections.Counter((B[k][2] or 'tree',B[k][3]) for k in added);print('added by area',c.most_common(15))
c=collections.Counter((A[k][2] or 'tree',A[k][3]) for k in removed);print('removed by area',c.most_common(15))
c=collections.Counter((B[k][2] or 'tree') for k in changed);print('changed by area',c.most_common(15))
