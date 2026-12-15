import sys,struct
sys.path.insert(0,'tools')
from wp6dump import *
b=open(sys.argv[1],'rb').read()
h,pk=parse(b)
sel=[int(x) for x in sys.argv[2:]]
for p in pk:
    if p['pid'] not in sel: continue
    d=p['data']
    print('=== PID',p['pid'],'type 0x%02x'%p['type'],'flags %02x use %d size %d'%(p['flags'],p['use'],p['size']))
    for i in range(0,len(d),16):
        row=d[i:i+16]
        print('%04x  %-48s %s'%(i,' '.join('%02x'%x for x in row),''.join(chr(x) if 32<=x<127 else '.' for x in row)))
