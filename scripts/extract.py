import struct, os, sys
def extract(fn):
    data=open(fn,'rb').read(); bps=1024; rsv=1; nf=2; spf=2; root=192
    fat_off=rsv*bps; root_off=(rsv+nf*spf)*bps; data_off=root_off+root*32
    fat=data[fat_off:fat_off+spf*bps]
    def nextcl(c):
        v=struct.unpack_from('<H',fat,c*3//2)[0]
        return (v>>4) if c&1 else (v&0xfff)
    out={}
    for i in range(root):
        e=data[root_off+i*32:root_off+i*32+32]
        if e[0]==0: break
        if e[0]==0xe5 or e[11]&0x18: continue
        name=e[:8].decode('cp932',errors='replace').strip(); ext=e[8:11].decode('cp932',errors='replace').strip()
        cl=struct.unpack_from('<H',e,26)[0]; size=struct.unpack_from('<I',e,28)[0]
        buf=b''
        while 2<=cl<0xff8:
            buf+=data[data_off+(cl-2)*bps:data_off+(cl-1)*bps]; cl=nextcl(cl)
        out[f"{name}.{ext}"]=buf[:size]
    return out
os.makedirs('lzh',exist_ok=True)
for n in range(1,12):
    for k,v in extract(f'game/DISK{n:02d}.HDM').items():
        if k.endswith('.LZH'):
            open(f'lzh/{k}','wb').write(v); print(k,len(v))
