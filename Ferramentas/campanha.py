"""Reinsere textos com endereços absolutos, mantendo os textos fixos no lugar."""
import json
import re
from pathlib import Path

CATALOGO = Path(__file__).resolve().parents[1] / 'Textos/campanha.json'
VALORES = {0xfe312, 0xff9bd, 0x1060e0, 0x106171, 0x1158b7}


def ler():
    return {int(k, 16): v for k, v in json.loads(CATALOGO.read_text(encoding='utf-8-sig')).items()}


def moeda(texto):
    return [i for i, c in enumerate(texto) if c == 36]


def aplicar(data, out, codificar, registros=None):
    registros = ler() if registros is None else registros
    livres, blocos, posicoes = [], {}, {}
    fim = 0
    for a, item in sorted(registros.items()):
        if a < fim or a < 512:
            raise ValueError(f'Bloco sobreposto em {a:x}')
        fim = data.index(255, a) + 1
        original = data[a:fim-1]
        novo = codificar(item['pt'])
        if any(0xc2700<=p<0xc2900 for p in item['ponteiros']) and max(map(len,novo.split(bytes([128]))))>24:
            raise ValueError(f'Limite de 24 colunas no caderno em {a:x}')
        if not novo or re.findall(b'[<>$]', original) != re.findall(b'[<>$]', novo):
            raise ValueError(f'Marcadores em {a:x}')
        if a in VALORES and moeda(original) != moeda(novo):
            raise ValueError(f'Valor fora do lugar em {a:x}')
        if len(novo) > max(252, len(original)) or (0x103a0e <= a < 0x105114 and len(novo) > 64):
            raise ValueError(f'Texto longo em {a:x}')
        for i in item.get('fixar', []):
            if not (novo[i-1:i] in (b' ', b'.') and novo[i:i+1].strip()):
                raise ValueError(f'Confira o início do trecho em {a:x}+{i}')
        blocos[a] = novo + b'\xff'
        if not item['ponteiros']:
            if len(novo) > len(original):
                raise ValueError(f'{a:x} tem limite de {len(original)} bytes')
            posicoes[a] = a
        elif livres and livres[-1][1] == a:
            livres[-1][1] = fim
        else:
            livres.append([a, fim])
        out[a:fim] = b'\xff' * (fim-a)

    # O 68000 usa endereços absolutos. Só blocos com referências conhecidas
    # entram na redistribuição. A SRAM continua começando em 0x200000.
    for a in sorted(blocos, key=lambda k: (-len(blocos[k]), k)):
        if a in posicoes:
            continue
        n = len(blocos[a])
        local = min((b for b in livres if b[1]-b[0] >= n),
                    key=lambda b: (b[1]-b[0], b[0]), default=None)
        if local is None:
            raise ValueError(f'Sem espaço contíguo para {a:x} ({n} bytes)')
        posicoes[a] = local[0]
        local[0] += n

    def remapear(refs, antes, depois):
        for p in refs:
            if data[p:p+4] != antes.to_bytes(4, 'big') or out[p:p+4] != data[p:p+4]:
                raise ValueError(f'Referência inesperada em {p:x}')
            out[p:p+4] = depois.to_bytes(4, 'big')

    for a, item in registros.items():
        dst = posicoes[a]
        bloco = blocos[a]
        out[dst:dst+len(bloco)] = bloco
        remapear(item['ponteiros'], a, dst)
        for chave, refs in item.get('internos', {}).items():
            offset = int(chave)
            if data[a+offset-1] != 128:
                raise ValueError(f'Início de parágrafo inválido em {a:x}')
            indice = data[a:a+offset].count(128)
            i = 0
            for _ in range(indice):
                i = bloco.index(128, i) + 1
            remapear(refs, a+offset, dst+i)
    return posicoes
