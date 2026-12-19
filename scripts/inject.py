import struct, os, math, shutil
path='work.hdi'
data=bytearray(open(path,'rb').read())
base=73728; bps=512; rsv=2; nf=2; spf=250; rootn=3072; spc=8
fat_off=base+rsv*bps; root_off=base+(rsv+nf*spf)*bps; data_off=root_off+rootn*32
clus_size=spc*bps
# FAT16 array
fat=[struct.unpack_from('<H',data,fat_off+i*2)[0] for i in range(spf*bps//2)]
def alloc_chain(nbytes):
    n=max(1,math.ceil(nbytes/clus_size))
    chain=[]
    for i in range(2,len(fat)):
        if fat[i]==0:
            chain.append(i)
            if len(chain)==n: break
    assert len(chain)==n, "no space"
    for a,b in zip(chain,chain[1:]): fat[a]=b
    fat[chain[-1]]=0xffff
    return chain
def write_data(chain, content):
    for idx,cl in enumerate(chain):
        chunk=content[idx*clus_size:(idx+1)*clus_size]
        off=data_off+(cl-2)*clus_size
        data[off:off+len(chunk)]=chunk
        if len(chunk)<clus_size:
            data[off+len(chunk):off+clus_size]=b'\x00'*(clus_size-len(chunk))
def entry(name,ext,attr,cl,size):
    e=bytearray(32)
    e[0:8]=name.encode().ljust(8,b' ')[:8]
    e[8:11]=ext.encode().ljust(3,b' ')[:3]
    e[11]=attr
    struct.pack_into('<H',e,26,cl)
    struct.pack_into('<I',e,28,size)
    return bytes(e)
# find free root slot
def root_free():
    for i in range(rootn):
        if data[root_off+i*32] in (0,0xe5):
            return i
    raise Exception('root full')
# create ALICE_T2 dir: one cluster initially, may need more for 42 files: 42*32=1344 <4096 ok
dir_chain=alloc_chain(clus_size)
dir_cl=dir_chain[0]
slot=root_free()
data[root_off+slot*32:root_off+slot*32+32]=entry('ALICE_T2','',0x10,dir_cl,0)
dir_entries=[]
dir_entries.append(entry('.','',0x10,dir_cl,0))
dir_entries.append(entry('..','',0x10,0,0))
files=sorted(os.listdir('installed'))
for fn in files:
    content=open(f'installed/{fn}','rb').read()
    chain=alloc_chain(len(content))
    write_data(chain,content)
    if '.' in fn:
        name,ext=fn.rsplit('.',1)
    else:
        name,ext=fn,''
    dir_entries.append(entry(name,ext,0x20,chain[0],len(content)))
    print(fn,len(content),'cluster',chain[0])
dir_content=b''.join(dir_entries)
write_data(dir_chain,dir_content)
# modify AUTOEXEC.BAT: find entry, replace content in place if fits cluster (256-> keep <4096, update size)
for i in range(rootn):
    e=data[root_off+i*32:root_off+i*32+32]
    if e[:11]==b'AUTOEXECBAT':
        cl=struct.unpack_from('<H',e,26)[0]
        orig_off=data_off+(cl-2)*clus_size
        orig=bytes(data[orig_off:orig_off+256])
        new=orig.rstrip(b'\x00')+b'\r\nA:\r\ncd \\ALICE_T2\r\ncall T2.BAT\r\n'
        # write into same cluster, update size
        data[orig_off:orig_off+clus_size]=new.ljust(clus_size,b'\x00')
        struct.pack_into('<I',data,root_off+i*32+28,len(new))
        print('AUTOEXEC new size',len(new))
        break
# write FATs
for copy in range(nf):
    off=base+(rsv+copy*spf)*bps
    for i,v in enumerate(fat):
        struct.pack_into('<H',data,off+i*2,v)
open(path,'wb').write(data)
print('done dir cluster',dir_cl)
