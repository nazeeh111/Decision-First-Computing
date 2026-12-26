"""Verify the bundled histogram against the lab's public pcap without writing payloads."""
import sys,json,struct,hashlib
from pathlib import Path
if not __debug__:
    raise RuntimeError('assertions required')
data=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(data).hexdigest()=='6dc755f29699215e6c1ac99cd0830a7e1a01b9ee4fd81468c0fc6c3da8e59bc9'
assert data[:4]==b'\xd4\xc3\xb2\xa1' and struct.unpack_from('<I',data,20)[0]==195
off=24
sizes=[]
hist=[0]*16
while off<len(data):
    _,_,length,total=struct.unpack_from('<4I',data,off)
    off+=16
    assert total==length and off+length<=len(data)
    fcs=0
    for octet in data[off:off+length]:
        hist[octet&15]+=1
        hist[octet>>4]+=1
        fcs^=octet
        for _ in range(8):
            fcs=(fcs>>1)^(0x8408 if fcs&1 else 0)
    assert fcs==0
    sizes.append(length)
    off+=length
assert json.loads(Path(__file__).with_name('capture.json').read_text())==dict(frames=sizes,psdu_symbols=hist)
print('Verified',len(sizes),'frames, all FCS valid,',sum(hist),'symbols')
