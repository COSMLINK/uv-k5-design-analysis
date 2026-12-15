import olefile, struct, sys, json, collections
o=olefile.OleFileIO(sys.argv[1])
d=o.openstream('FileHeader').read()
recs=[];i=0
while i<len(d):
    n=struct.unpack('<H',d[i:i+2])[0]; typ=d[i+3]; body=d[i+4:i+4+n]; i+=4+n
    if typ!=0: recs.append({'_bin':True}); continue
    s=body.rstrip(b'\0').decode('latin1')
    r={}
    for kv in s.split('|'):
        if '=' in kv:
            k,v=kv.split('=',1); r[k.upper()]=v
    recs.append(r)
json.dump(recs,open(sys.argv[2],'w'))
c=collections.Counter(r.get('RECORD') for r in recs); print(c)
