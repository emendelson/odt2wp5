#!/usr/bin/env python3
"""wp6dump: dump a WordPerfect 6.x file: header, prefix packets, body codes.
usage: wp6dump.py FILE [--packets] [--body] [--raw]"""
import sys, struct

FIXED = {0xF0:4,0xF1:5,0xF2:3,0xF3:3,0xF4:3,0xF5:3,0xF6:4,0xF7:4,0xF8:4,0xF9:5,0xFA:5,0xFB:6,0xFC:6,0xFD:8,0xFE:8}

def u16(b,o): return struct.unpack_from('<H',b,o)[0]
def u32(b,o): return struct.unpack_from('<I',b,o)[0]

def parse(b):
    assert b[:4]==b'\xffWPC', 'not WP file'
    doc=u32(b,4); prod,ftype,maj,mn=b[8],b[9],b[10],b[11]
    idxptr=u16(b,14) or 16
    hdr=dict(doc=doc,prod=prod,ftype=ftype,maj=maj,min=mn,enc=u16(b,12),idxptr=idxptr)
    n=u16(b,idxptr+2)
    pk=[]
    for i in range(n-1):
        o=idxptr+14+14*i
        flags,typ=b[o],b[o+1]
        use,hide=u16(b,o+2),u16(b,o+4)
        size,off=u32(b,o+6),u32(b,o+10)
        pk.append(dict(pid=i+1,flags=flags,type=typ,use=use,hide=hide,size=size,off=off,data=b[off:off+size]))
    return hdr,pk

def hexs(d,max=64):
    s=' '.join('%02x'%x for x in d[:max])
    return s+(' ...(+%d)'%(len(d)-max) if len(d)>max else '')

def utf16z(d,o):
    s=''
    while o+1<len(d):
        c=u16(d,o); o+=2
        if c==0: break
        s+=chr(c)
    return s,o

def body(b,start,end=None):
    end=end or len(b)
    i=start; out=[]; text=''
    def flush():
        nonlocal text
        if text: out.append('TEXT %r'%text); text=''
    while i<end:
        c=b[i]
        if c==0: i+=1; continue
        if 0x20<=c<0x7F or c==0x20: text+=chr(c); i+=1; continue
        flush()
        if c<0xD0:
            out.append('%04x  single 0x%02X'%(i,c)); i+=1
        elif c<0xF0:
            sub=b[i+1]; size=u16(b,i+2)
            seg=b[i:i+size]
            flags=seg[4]; p=5; pids=[]
            if flags&0x80:  # prefix-ID bit assumed bit7
                pass
            # figure out via generator: PREFIX_ID bit; detect by size consistency
            out.append('%04x  VAR %02X/%02X size=%d flags=%02x  %s'%(i,c,sub,size,flags,hexs(seg[5:-3],80)))
            i+=size
        else:
            n=FIXED.get(c,1)
            out.append('%04x  FIX %s'%(i,hexs(b[i:i+n])))
            i+=n
    flush()
    return out

if __name__=='__main__':
    f=sys.argv[1]; b=open(f,'rb').read()
    hdr,pk=parse(b)
    print('header',hdr,'size',len(b))
    if '--packets' in sys.argv or len(sys.argv)==2:
        for p in pk:
            print('PID %2d type=0x%02x flags=%02x use=%d size=%4d off=%04x  %s'%(p['pid'],p['type'],p['flags'],p['use'],p['size'],p['off'],hexs(p['data'],40)))
    if '--body' in sys.argv or len(sys.argv)==2:
        for l in body(b,hdr['doc']): print(l)
