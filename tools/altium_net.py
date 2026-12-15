import json, collections, sys
recs=json.load(open('/tmp/work/recs.json'))
def f(r,k):
    return int(r.get(k,0))+int(r.get(k+'_FRAC',0))/100000.0
comps={}
for idx,r in enumerate(recs):
    if r.get('RECORD')=='1': comps[idx-1]=dict(r=r,des=None,pins=[],params={})
for idx,r in enumerate(recs):
    o=r.get('OWNERINDEX')
    if o is None: continue
    o=int(o)
    if o in comps:
        c=comps[o]
        if r.get('RECORD')=='34': c['des']=r.get('TEXT')
        if r.get('RECORD')=='41': c['params'][r.get('NAME')]=r.get('TEXT')
        if r.get('RECORD')=='2': c['pins'].append(r)
pts=[]  # (x,y,des,pin)
mode=sys.argv[1] if len(sys.argv)>1 else 'end'
for o,c in comps.items():
    cp=c['r'].get('CURRENTPARTID','1'); dm=c['r'].get('DISPLAYMODE','0')
    for p in c['pins']:
        if p.get('OWNERPARTID','1') not in (cp,'-1'): continue
        if p.get('OWNERPARTDISPLAYMODE','0')!=dm: continue
        x,y=f(p,'LOCATION.X'),f(p,'LOCATION.Y'); L=f(p,'PINLENGTH')
        rot=int(p.get('PINCONGLOMERATE','0'))&3
        dx,dy=[(1,0),(0,1),(-1,0),(0,-1)][rot]
        if mode=='end': ex,ey=x+dx*L,y+dy*L
        else: ex,ey=x,y
        pts.append((round(ex,2),round(ey,2),c['des'],p.get('DESIGNATOR'),p.get('NAME')))
# union find
par={}
def F(a):
    par.setdefault(a,a)
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
def U(a,b): par[F(a)]=F(b)
segs=[]
for r in recs:
    if r.get('RECORD')=='27':
        n=int(r['LOCATIONCOUNT'])
        P=[(round(f(r,'X%d'%i),2),round(f(r,'Y%d'%i),2)) for i in range(1,n+1)]
        for a,b in zip(P,P[1:]): segs.append((a,b)); U(('p',)+a,('p',)+b)
def onseg(pt,s):
    (x1,y1),(x2,y2)=s; x,y=pt
    if x1==x2==x and min(y1,y2)<=y<=max(y1,y2): return True
    if y1==y2==y and min(x1,x2)<=x<=max(x1,x2): return True
    return False
special=[]
for r in recs:
    t=r.get('RECORD')
    if t in('17','25','29'):
        pt=(round(f(r,'LOCATION.X'),2),round(f(r,'LOCATION.Y'),2))
        special.append((t,pt,r.get('TEXT')))
allpts=set([(p[0],p[1]) for p in pts]+[s[1] for s in special])
# endpoints touching segment middle: Altium connects wire endpoint on wire only with junction, but pins/labels on wire connect; be lenient: endpoints-of-wire on other seg interior need junction
junc=set(s[1] for s in special if s[0]=='29')
ends=set(a for s in segs for a in s)
for pt in allpts|ends:
    for s in segs:
        if onseg(pt,s):
            if pt in ends and pt not in s and pt not in junc and pt not in allpts: continue
            U(('p',)+pt,('p',)+s[0])
names=collections.defaultdict(set)
for t,pt,txt in special:
    if t in('17','25'): names[F(('p',)+pt)].add(txt)
# merge same names
byname={}
for k,v in list(names.items()):
    for n in v:
        if n in byname: U(k,byname[n])
        else: byname[n]=k
nets=collections.defaultdict(list)
for x,y,d,pn,nm in pts:
    nets[F(('p',x,y))].append((d,pn,nm))
nm2={}
for k,v in names.items(): nm2.setdefault(F(k),set()).update(v)
out=[]
single=0
for k,v in nets.items():
    if len(v)==1 and not nm2.get(k): single+=1
    out.append({'names':sorted(nm2.get(k,[])),'pins':sorted(['%s.%s'%(d,p) for d,p,_ in v])})
json.dump(out,open('/tmp/work/nets_%s.json'%mode,'w'),indent=0)
print(mode,'nets',len(out),'singletons',single,'pins',len(pts))
comp={c['des']:{'comment':c['params'].get('Comment'),'value':c['params'].get('Value'),'lib':c['r'].get('LIBREFERENCE'),'desc':c['r'].get('COMPONENTDESCRIPTION')} for c in comps.values()}
json.dump(comp,open('/tmp/work/comps.json','w'),indent=0,ensure_ascii=False)
