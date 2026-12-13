"""Primeiro lote PT-BR de Shadowrun (USA) para Mega Drive, revisão MK-1352."""
import hashlib
import json
import struct
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SHA='92a614491fc3ea12a6df32459cce08b48574b7b814e244c07eb860dc5c6edb7e'
TEXT=ROOT/'Textos/abertura.json'
SOURCE=ROOT/'ROM/Shadowrun (USA).md'
BIN=ROOT/'ROM/Shadowrun-PTBR.bin'
IPS=ROOT/'Patches/Shadowrun-PTBR-abertura.ips'
SLOTS=dict(zip('ãéáçíúê','@=+*#;&'))
BASE=0x1ffe36
# Apenas para o menu de início e as cenas do prólogo.
CALLS=(0x590b0,0x59d7c,0x5aad8,0x5af9c)
MENUS={'principal':(0xc1418,14),'dispensar':(0xc1499,13),'inicio':(0x1b6498,14),'classe':(0x1b64cf,11),'slots':(0x1b6518,6),
       'vazio':(0x1b6527,22),'carregado':(0x1b6577,22)}
START,END=0x5b7d8,0x5ba4c

def word(n):
    return struct.pack('>H',n)

def longword(n):
    return struct.pack('>I',n)

def encode(s):
    for ch in s:
        if ch not in SLOTS and not (32<=ord(ch)<=122 and ch not in SLOTS.values() and ch not in '[\\]^_' and ord(ch)!=96):
            raise ValueError(f'Caractere sem glifo neste lote: {ch!r}')
    return ''.join(SLOTS.get(ch,ch) for ch in s).encode('ascii')

def font(data):
 pos=0xc1064
 size=int.from_bytes(data[pos:pos+2],'big')+1
 pos+=2
 pixels=bytearray()
 while len(pixels)<size:
  flags=data[pos];pos+=1
  for bit in range(7,-1,-1):
   if len(pixels)>=size:break
   b=data[pos];pos+=1
   if not (flags>>bit)&1:
    pixels.append(b)
   elif b<128:
    pixels.extend([data[pos]]*(b+3));pos+=1
   else:
    dist=(data[pos]<<3)|((b>>4)&7);pos+=1
    for _ in range((b&15)+3):pixels.append(pixels[-dist])
 if len(pixels)!=size:raise ValueError('Fonte inválida')
 return pixels

def install_font(data,out):
    raw=font(data)
    def tile(ch):
        pos=0xc1320+2*(ord(ch)-32-4*(ord(ch)>=93))
        return int.from_bytes(data[pos:pos+2],'big')
    payload=bytearray()
    for ch,base in zip(SLOTS,'aeaciue'):
        i=(tile(base)-0x5ab)*32
        glyph=raw[i:i+32]
        if ch=='ç':
            glyph[28:32]=bytes.fromhex('000bb000')
        elif ch=='ã':
            glyph[:8]=bytes.fromhex('00bb00b0 0b00bb00')
        elif ch=='ê':
            glyph[:8]=bytes.fromhex('000bb000 00b00b00')
        else:
            glyph[:8]=bytes.fromhex('0000bb00 000bb000')
        payload+=word(tile(SLOTS[ch])*32)+glyph
    # 68000. Chama a carga normal da fonte e envia os novos glifos à VRAM.
    # Preserva SR, D0–D2 e A0. O jogo recarrega a fonte original fora do prólogo.
    code=bytearray.fromhex('4eb9 0000c0c2 40e7 46fc2700 48e7 e080 207c 00000000')
    code+=bytes([0x72,len(SLOTS)-1])
    next_char=len(code)
    code+=bytes.fromhex('3018 4eb9 00000e9c 7407')
    next_row=len(code)
    code+=bytes.fromhex('23d8 00c00000 51ca')
    code+=struct.pack('>h',next_row-len(code))
    code+=bytes.fromhex('51c9')
    code+=struct.pack('>h',next_char-len(code))
    code+=bytes.fromhex('4cdf 0107 46df 4e75')
    struct.pack_into('>I',code,18,BASE+len(code))
    block=code+payload
    if data[BASE:BASE+len(block)]!=b'\xff'*len(block): raise ValueError('Sem espaço para a fonte')
    out[BASE:BASE+len(block)]=block
    for p in CALLS:
        if data[p:p+6]!=bytes.fromhex('4eb9 0000c0c2'): raise ValueError('Carga de fonte inesperada')
        out[p+2:p+6]=longword(BASE)

def build(data,tr):
    if hashlib.sha256(data).hexdigest()!=SHA: raise ValueError('ROM incompatível')
    out=bytearray(data)
    install_font(data,out)
    if len(tr['titulo'])!=11: raise ValueError('O título exige onze posições')
    out[0x1f8d:0x1f98]=encode(tr['titulo'])
    for name,(a,width) in MENUS.items():
        b=data.index(255,a)
        original=data[a:b].split(b'\x80')
        lines=iter(tr[name])
        rows=[]
        for row in original:
            if not row:
                rows.append(row)
                continue
            item=next(lines)
            if row.startswith(b'['):
                if item is not None: raise ValueError('Mantenha a moldura')
                rows.append(row)
            else:
                if not item or len(item)>width: raise ValueError(f'Limite de {width} em {name}: {item}')
                rows.append(encode(item))
        if list(lines): raise ValueError('Linhas extras em '+name)
        block=b'\x80'.join(rows)
        if len(block)>b-a: raise ValueError(f'{name} excede o bloco em {len(block)-b+a} bytes')
        out[a:b]=block.ljust(b-a,b'\xff')
    original=data[START:END].split(b'\xff')[:-1]
    block=bytearray()
    a=START
    for src,line in zip(original,tr['abertura'],strict=True):
        pos=data.index(longword(a),0x5a900,0x5af22)
        if data[pos-2:pos]!=b'\x43\xf9': raise ValueError('Referência inválida')
        col=(int.from_bytes(data[pos+6:pos+8],'big')%128)//2
        if not line or col+len(line)>39: raise ValueError('Linha extensa: '+line)
        out[pos:pos+4]=longword(START+len(block))
        block+=encode(line)+b'\xff'
        a+=len(src)+1
    if len(block)>END-START: raise ValueError('Sem espaço para o prólogo')
    out[START:END]=block.ljust(END-START,b'\xff')
    for name,addr,width,n,align in [('ficha',0xd1d28,17,22,str.center),('postura',0xd1a05,12,5,str.center),('dano',0xd1f5e,11,13,str.ljust)]:
        for i,s in zip(range(n),tr[name],strict=True):
            a=addr+(width+1)*i
            if len(s)>width or data[a+width]!=255:raise ValueError('Campo inválido: '+s)
            out[a:a+width]=align(s,width).encode('ascii')
    addresses={'c567e','c56a5','c56c9','c56e7','d198c','d19a8','d19b0','d1f58','116962','1167eb','1168a3','1168fc','1169b8','1169e9','103a17','104feb','103a55','f4134','103a7a','103b93','103bbf','f41a1','f4241','f42c1','c1471','c2896','c28e4'}
    if set(tr['textos'])!=addresses: raise ValueError("Endereços de diálogo alterados")
    for key,s in tr['textos'].items():
        a=int(key,16)
        b=data.index(255,a)
        src=data[a:b]
        raw=s.encode('ascii').replace(b'\n',b'\x80')
        if src.count(128)!=raw.count(128) or raw.count(b'<')!=src.count(b'<') or raw.count(b'>')!=src.count(b'>'):
            raise ValueError('Marcadores incorretos em '+key)
        if len(raw)>b-a: raise ValueError(f'{key} excede o limite em {len(raw)-b+a} bytes')
        out[a:b]=raw.ljust(b-a,b'\xff')
    for i,s in zip(range(7),tr['mapa'],strict=True):
        a=0xd446e+i*30
        if len(s)>18 or data[a+18]!=255:raise ValueError('Nome de destino inválido')
        out[a:a+18]=s.center(18).encode('ascii')
    out[0xfe5cc:0xfe5d0]=b'MAIS'
    if len(out)!=len(data): raise ValueError('Tamanho incorreto')
    out[398:400]=word(sum(x[0] for x in struct.iter_unpack('>H',out[512:]))&0xffff)
    return bytes(out)

def patch(src,dst):
    buf=bytearray(b'PATCH')
    p=0
    while p<len(src):
        if src[p]==dst[p]:
            p+=1
            continue
        start=p
        while p<len(src) and src[p]!=dst[p] and p-start<65535:
            p+=1
        buf+=start.to_bytes(3,'big')+word(p-start)+dst[start:p]
    return bytes(buf+b'EOF')

if __name__=='__main__':
    data=SOURCE.read_bytes()
    out=build(data,json.loads(TEXT.read_text(encoding='utf-8-sig')))
    blob=patch(data,out)
    BIN.write_bytes(out)
    IPS.write_bytes(blob)
    print('ROM',hashlib.sha256(out).hexdigest(),'IPS',len(blob),'bytes')
