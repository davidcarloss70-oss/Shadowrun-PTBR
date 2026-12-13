import hashlib
import json
from pathlib import Path
import struct
import sys
import unittest
import zipfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Ferramentas'))
import compilar as c

class LoteInicial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src=c.SOURCE.read_bytes()
        cls.tr=json.loads(c.TEXT.read_text(encoding='utf-8-sig'))
        cls.out=c.build(cls.src,cls.tr)

    def test_original(self):
        self.assertEqual(hashlib.sha256(self.src).hexdigest(),c.SHA)
        backup=c.SOURCE.with_suffix('.zip')
        if backup.exists():
            with zipfile.ZipFile(backup) as z:
                self.assertEqual(self.src,z.read(c.SOURCE.name))
        for data in (self.src,self.out):
            self.assertEqual(len(data),2097152)
            total=sum(x[0] for x in struct.iter_unpack('>H',data[512:]))
            self.assertEqual(total%65536,int.from_bytes(data[398:400],'big'))
        self.assertEqual(self.src[400:512],self.out[400:512])

    def test_patch(self):
        ips=c.IPS.read_bytes()
        self.assertEqual(ips[:5],b'PATCH')
        p=5
        dest=bytearray(self.src)
        while ips[p:p+3]!=b'EOF':
            addr=int.from_bytes(ips[p:p+3],'big')
            size=int.from_bytes(ips[p+3:p+5],'big')
            self.assertGreater(size,0)
            self.assertLessEqual(addr+size,len(dest))
            p+=5
            dest[addr:addr+size]=ips[p:p+size]
            p+=size
        self.assertEqual(p+3,len(ips))
        self.assertEqual(dest,self.out)
        self.assertEqual(dest,c.BIN.read_bytes())

    def test_prologo(self):
        a=c.START
        for line in self.tr['abertura']:
            pos=self.src.index(c.longword(a),0x5a900,0x5af22)
            addr=int.from_bytes(self.out[pos:pos+4],'big')
            self.assertTrue(c.START<=addr<c.END)
            self.assertEqual(self.out[addr:self.out.index(255,addr)],c.encode(line))
            a=self.src.index(255,a)+1
        self.assertEqual(a,c.END)
        for _,(a,_) in c.MENUS.items():
            s=self.src[a:self.src.index(255,a)]
            t=self.out[a:self.out.index(255,a)]
            self.assertEqual(s.count(128),t.count(128))
            self.assertEqual(s.count(92),t.count(92))

    def test_fonte(self):
        self.assertEqual(c.font(self.src),c.font(self.out))
        for addr in c.CALLS:
            self.assertEqual(self.out[addr:addr+6],b'\x4e\xb9'+c.longword(c.BASE))
        self.assertEqual(len(set(c.SLOTS.values())),len(c.SLOTS))

if __name__=='__main__':
    unittest.main(verbosity=2)
