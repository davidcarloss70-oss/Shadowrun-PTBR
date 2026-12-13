import hashlib
import json
from pathlib import Path
import struct
import sys
import unittest
import zipfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Ferramentas'))
import compilar as c

class Traducao(unittest.TestCase):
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


    def test_campanha(self):
        tab=c.campanha.ler()
        orig=set()
        gravado=set()
        for a,item in tab.items():
            b=self.src.index(255,a)
            orig.update(range(a,b+1))
            refs=item["ponteiros"]
            destino=a if not refs else int.from_bytes(self.out[refs[0]:refs[0]+4],'big')
            for p in refs:
                self.assertEqual(self.src[p:p+4],c.longword(a))
                self.assertEqual(self.out[p:p+4],c.longword(destino))
            bloco=c.mensagem(item["pt"])+b'\xff'
            self.assertEqual(self.out[destino:destino+len(bloco)],bloco,hex(a))
            trecho=set(range(destino,destino+len(bloco)))
            self.assertTrue(gravado.isdisjoint(trecho),hex(a))
            gravado.update(trecho)
            for off,usos in item.get('internos',{}).items():
                n=self.src[a:a+int(off)].count(128)
                i=sum(len(linha)+1 for linha in bloco.split(b'\x80')[:n])
                for p in usos:
                    self.assertEqual(self.src[p:p+4],c.longword(a+int(off)))
                    self.assertEqual(self.out[p:p+4],c.longword(destino+i))
            if 0xc2896<=a<0xc6170:
                self.assertLessEqual(max(map(len,item['pt'].split('\n'))),24)
            self.assertIn(item["origem"],("automática","revisada"))
        self.assertLessEqual(gravado,orig)
        self.assertEqual(self.out[0x28bc:0x28c2],b'\x4e\xf9'+c.longword(c.BASE))

    def test_interface(self):
        campos=json.loads((c.ROOT/'Textos/interface.json').read_text(encoding='utf-8-sig'))
        for chave,texto in campos.items():
            a=int(chave,16)
            b=self.src.index(255,a)
            s=self.src[a:b]
            novo=self.out[a:self.out.index(255,a)]
            self.assertEqual(len(texto),len(novo),chave)
            self.assertLessEqual(len(novo),len(s))
            for x,y,pt in zip(s.split(b'\x80'),novo.split(b'\x80'),texto.split('\n'),strict=True):
                self.assertEqual(y,x if b'[' in x else c.mensagem(pt),chave)
            if a==0xf3da3:
                self.assertEqual(s.index(b'$'),novo.index(b'$'))
                self.assertEqual([len(x) for x in s.split(b'\x80')],[len(x) for x in novo.split(b'\x80')])

    def test_pistas_e_valores(self):
        tab=c.campanha.ler()
        pistas=['']*9
        for a in (0xc52e3,0xc5368,0xc5402,0xc548c,0xc5521):
            senha=self.src[a:self.src.index(255,a)][-9:].decode()
            self.assertTrue(tab[a]['pt'].endswith(senha))
            for i,ch in enumerate(senha):
                if ch!='-':
                    pistas[i]=ch
        self.assertEqual(''.join(pistas),self.src[0xc1952:0xc195b].decode())
        for a in c.campanha.VALORES:
            self.assertEqual(c.campanha.moeda(self.src[a:self.src.index(255,a)]),
                             c.campanha.moeda(self.out[a:self.out.index(255,a)]))
        for a in (0x114754,0x1060e0,0x106171,0xff9bd,0xfe312,0x1158b7):
            def posicao(bloco):
                return [(i,linha.index(b'$')) for i,linha in enumerate(bloco.split(b'\x80')) if b'$' in linha]
            self.assertEqual(posicao(self.src[a:self.src.index(255,a)]),
                             posicao(self.out[a:self.out.index(255,a)]),hex(a))

    def test_dados_invalidos(self):
        with self.assertRaises(ValueError):
            c.build(b'\0'+self.src[1:] if self.src[0] else b'\1'+self.src[1:],self.tr)
        teste=c.campanha.ler()
        teste[0x116962]['pt']='<'+('X'*150)+'>'
        with self.assertRaises(ValueError):
            c.campanha.aplicar(self.src,bytearray(self.src),c.mensagem,teste)
        teste=c.campanha.ler()
        teste[0xc5774]['ponteiros']=[0]
        with self.assertRaises(ValueError):
            c.campanha.aplicar(self.src,bytearray(self.src),c.mensagem,teste)

if __name__=='__main__':
    unittest.main(verbosity=2)
