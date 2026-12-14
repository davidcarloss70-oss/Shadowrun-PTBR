"""Modelo do editor. Importa apenas textos, nunca ponteiros de terceiros."""
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import unicodedata
import compilar as c
from campanha import VALORES

FROZEN = getattr(sys, 'frozen', False)
ROOT = Path(sys.executable).parent if FROZEN else c.ROOT
DATA = (Path(sys._MEIPASS) if FROZEN else ROOT) / 'Textos'
BASE = DATA/'abertura.json'
LABELS = dict(inicio='Início', menus='Menus', roteiro='História', falas='Diálogos',
              pistas='Caderno', respostas='Respostas', matrix='Matrix', loja='Lojas e itens',
              fixos='Interface', cenas='Créditos')
LIMITES = {'ficha':17,'postura':12,'dano':11,'mapa':18,'titulo':11}


def norm(s):
    return ''.join(x for x in unicodedata.normalize('NFD',s.casefold())
                   if not unicodedata.combining(x))


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def atomic(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        temp=Path(f.name)
        try:
            f.write(content)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            f.close()
            temp.unlink(missing_ok=True)
            raise
    try:
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def text(tr,key):
    k,i=key
    return tr[k][i]


def title(key):
    k,i=key
    return LABELS[k]+'  '+(i.replace('_',' ') if '_' in i else '0x'+i.upper())


def category(a,default):
    if 0x5ca90<=a<0x5d0dd:return 'cenas'
    if 0xc2800<=a<0xc6700:return 'pistas'
    if 0x103a0e<=a<0x105114:return 'respostas'
    if 0xe2f00<=a<0xe4700 or 0x166500<=a<0x166b00:return 'matrix'
    if 0x1aa000<=a<0x1ad000 or 0xd4500<=a<0xd5500:return 'loja'
    if 0x5c500<=a<0x5c780 or 0xf5b00<=a<0xfde46:return 'roteiro'
    return default


class Project:
    def __init__(self,root=ROOT):
        self.folder=Path(root)/'Edicoes'
        self.file=self.folder/'pt-BR.json'
        self.original=load(BASE)
        self.ui=load(DATA/'interface.json')
        self.catalog=load(DATA/'campanha.json')
        self.base={k:{} for k in LABELS}
        self.en={}
        self.rom=None
        self.sources={}
        for section,group in self.original.items():
            if section=='titulo':
                self.put('inicio','titulo_1',group,('titulo',None))
                continue
            for i,t in (group.items() if isinstance(group,dict) else enumerate(group)):
                if t is None:continue
                label=str(i).zfill(6) if isinstance(i,str) else f'{section}_{i+1:02d}'
                k='inicio' if section in ('abertura','inicio','classe','slots','vazio','carregado') else 'menus'
                self.put(k,label,t,(section,i))
        for code,r in self.catalog.items():
            self.put(category(int(code,16),'falas'),code,r['pt'],('campanha',code))
        for code,t in self.ui.items():
            self.put(category(int(code,16),'fixos'),code,t,('interface',code))
        self.keys=[(k,i)for k,entries in self.base.items()for i in entries]
        self.tr=copy.deepcopy(self.base)
        if self.file.exists():self.import_json(self.file)
        self.saved=copy.deepcopy(self.tr)
        auto=Path(root)/'ROM'/c.SOURCE.name
        if auto.exists() and hashlib.sha256(auto.read_bytes()).hexdigest()==c.SHA:self.open_rom(auto)

    def put(self,k,i,s,source):
        if i in self.base[k]:raise ValueError(f'Entrada duplicada {k} {i}')
        self.sources[k,i]=source
        self.base[k][i]=s

    def open_rom(self,path):
        raw=path.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=c.SHA:
            raise ValueError('Use a ROM original Shadowrun (USA), 2 MiB, CRC32 FBB92909.')
        def get(a):
            return raw[a:raw.index(255,a)].decode('latin1').replace('\x80','\n')
        en={}
        intro=raw[c.START:c.END].split(b'\xff')
        for key,(g,i) in self.sources.items():
            if g in ('campanha','interface','textos'):s=get(int(i,16))
            elif g=='titulo':s=raw[0x1f8d:0x1f98].decode('ascii')
            elif g=='abertura':s=intro[i].decode('ascii')
            elif g in c.MENUS:s=[x for x in get(c.MENUS[g][0]).split('\n') if x][i]
            else:
                base,step={'mapa':(0xd446e,30),'ficha':(0xd1d28,18),'postura':(0xd1a05,13),'dano':(0xd1f5e,12)}[g]
                s=get(base+i*step)
            en[key]=s
        self.rom=raw
        self.en=en

    def set(self,key,s):
        k,i=key
        self.tr[k][i]=s

    def import_json(self,path):
        obj=load(path)
        if not isinstance(obj,dict) or set(obj)!=set(self.base):
            raise ValueError('Selecione um JSON de revisão exportado pelo editor do Shadowrun.')
        for k,items in self.base.items():
            if not isinstance(obj[k],dict) or set(items)!=set(obj[k]) or any(type(x)!=str for x in obj[k].values()):
                raise ValueError('Entradas incompatíveis em '+LABELS[k])
        self.tr=obj

    def limit(self,key):
        g,i=self.sources[key]
        if g=='campanha':
            if not self.catalog[i]['ponteiros']:
                return len(self.en[key]) if self.rom else None
            return 64 if key[0]=='respostas' else 252
        if g in ('interface','textos'):
            return len(self.en[key]) if self.rom else None
        if g in c.MENUS:return c.MENUS[g][1]
        if g=='abertura':return 39
        return LIMITES[g]

    def info(self,key):
        t=text(self.tr,key)
        cap=self.limit(key)
        return f'{len(t)}'+(f' de {cap}' if cap else '')+f' caracteres   ·   {t.count(chr(10))+1} linhas'

    def problem(self,key):
        t=text(self.tr,key)
        old=text(self.base,key)
        if t==old:return ''
        g,i=self.sources[key]
        if not t.strip():return 'O texto está vazio.'
        if '\r' in t:return 'Use apenas quebras de linha simples.'
        if re.findall(r'[<>$%{}]',t)!=re.findall(r'[<>$%{}]',old):return 'Mantenha os marcadores do original.'
        if g=='interface' and ('$' in old or int(i,16) in range(0xe38c6,0xe3a85)):
            if list(map(len,t.split('\n')))!=list(map(len,old.split('\n'))):
                return 'Preserve a largura das linhas com campos de dados.'
        if g=='titulo' and len(t)!=11:return 'O título exige 11 caracteres.'
        cap=self.limit(key)
        if cap and len(t)>cap:return f'O texto excede o limite de {cap} caracteres.'
        if g!='campanha' or self.catalog[i].get('internos'):
            if old.count('\n')!=t.count('\n'):return 'Preserve as quebras de linha.'
        if g=='campanha' and (key[0]=='pistas' or any(0xc2700<=p<0xc2900 for p in self.catalog[i]['ponteiros'])) and max(map(len,t.split('\n')))>24:return 'Use até 24 caracteres por linha no caderno.'
        if g=='campanha' and 0xc52e3<=int(i,16)<=0xc5521 and old[-9:]!=t[-9:]:
            return 'Preserve a pista de senha no fim da mensagem.'
        if g=='campanha' and self.catalog[i].get('fixar'):
            for n in self.catalog[i]['fixar']:
                if len(t[:n].rstrip())!=len(old[:n].rstrip()) or t[n-1:n]!=' ' or not t[n:n+1].strip():
                    return 'Preserve o alinhamento do trecho interno.'
        if g in ('campanha','interface') and (int(i,16) in VALORES or int(i,16)==0x114754 or (g=='interface' and '$' in old)):
            def money(s):
                return [(n,x.index('$')) for n,x in enumerate(s.split('\n')) if '$' in x]
            if money(t)!=money(old):return 'Preserve a linha e a coluna de cada preço.'
        try:
            for a,b in zip(old.split('\n'),t.split('\n')):
                if '[' in a or '{' in a:
                    if a!=b:return 'Preserve a moldura ou o símbolo especial.'
                elif g=='abertura' or g=='titulo' or g in c.MENUS:c.encode(b)
                else:c.mensagem(b)
            if g=='campanha':c.mensagem(t)
        except ValueError as e:return str(e)
        return ''

    def issues(self):
        return {title(k):e for k in self.keys if (e:=self.problem(k))}

    def save(self):
        if self.file.exists():atomic(self.folder/'pt-BR.anterior.json',self.file.read_bytes())
        atomic(self.file,(json.dumps(self.tr,ensure_ascii=False,indent=2)+'\n').encode())
        self.saved=copy.deepcopy(self.tr)

    def verify(self):
        if self.rom is None:raise ValueError('Selecione uma ROM compatível.')
        problems=self.issues()
        if problems:
            k=next(iter(problems))
            raise ValueError(k+' — '+problems[k])
        tr=copy.deepcopy(self.original)
        cat=copy.deepcopy(self.catalog)
        ui=self.ui.copy()
        for key,(g,i) in self.sources.items():
            s=text(self.tr,key)
            if g=='campanha':cat[i]['pt']=s
            elif g=='interface':ui[i]=s
            elif g=='titulo':tr[g]=s
            else:tr[g][i]=s
        return c.build(self.rom,tr,registros={int(k,16):v for k,v in cat.items()},interface=ui)

    def outputs(self):
        return tuple(self.folder/('Shadowrun-PTBR-editado.'+ext)for ext in ('bin','ips'))

    def generate(self):
        out=self.verify()
        ips=c.patch(self.rom,out)
        rom,patch=self.outputs()
        self.save()
        atomic(rom,out)
        atomic(patch,ips)
        return rom,patch
