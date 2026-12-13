# Shadowrun em português brasileiro · Mega Drive

**Beta de tradução da edição americana de Shadowrun para Sega Genesis.** A campanha ainda está em revisão. É possível encontrar trechos em inglês, escolhas de palavras pouco naturais ou problemas de encaixe nas janelas.

**[Baixar o patch IPS atual](https://raw.githubusercontent.com/davidcarloss70-oss/Shadowrun-PTBR/main/Patches/Shadowrun-PTBR.ips)** · [Ver as 50 capturas de teste](Testes/) · [Como colaborar](#como-colaborar)

![Prólogo](Testes/04-bosque.png) ![Conversa no motel](Testes/14-divida.png)

![Gunderson](Testes/40-john.png) ![Missão no caderno](Testes/45-ativa.png)

## Como jogar

1. Confira se sua cópia de Shadowrun tem o tamanho e o CRC32 indicados abaixo. Descompacte o arquivo, se necessário.
2. Use um aplicador de IPS para aplicar apenas `Shadowrun-PTBR.ips` à ROM original. Salve o resultado como `Shadowrun-PTBR.bin`. O arquivo com o sufixo `-abertura` é uma prévia anterior e já está incluído na tradução atual.
3. Abra a cópia traduzida no emulador. Comece uma partida nova para evitar que um estado antigo do emulador aponte para textos reposicionados. Preserve um backup dos seus saves.

O repositório distribui o patch, os textos em português, as ferramentas e as capturas de teste. Cada jogador precisa da própria cópia do jogo.

| Arquivo ou edição | Identificação |
| --- | --- |
| Shadowrun (USA) | GM MK-1352 -00 |
| Tamanho da ROM antes e depois | 2.097.152 bytes |
| CRC32 original | `FBB92909` |
| SHA-256 original | `92a614491fc3ea12a6df32459cce08b48574b7b814e244c07eb860dc5c6edb7e` |
| SHA-256 da ROM traduzida | `af1d498c7bdd65185401fc3c8517bef727cdea5f18438d7dd8df3b67f6e48727` |
| SHA-256 do IPS | `b5dbb76de1eb9aafcc3f3f6bdb711cfd1bc1241b819ba835d3038aa0e340c720` |

## O que foi traduzido

- Abertura, escolha de classe, destinos do mapa e menus de início.
- Conversas, respostas do jogador, pistas, contratos, contatos, arquivos de missão e textos de encerramento.
- Partes da ficha, inventário, lojas, hotéis, hospitais, magias, Matrix e menus de salvar e carregar.

O [catálogo da campanha](Textos/campanha.json) tem **1.681 entradas**. Dessas, 544 passaram por revisão com o Codex e 1.137 ainda são traduções automáticas preliminares do Argos Translate. O [arquivo de interface](Textos/interface.json) reúne outros 484 campos. A [abertura e os menus iniciais](Textos/abertura.json) ficam separados. As contagens medem textos catalogados. A cobertura de todos os caminhos do jogo ainda é desconhecida.

Foram mantidos nomes próprios e termos como *decker*, *runner*, *credstick* e *nuyen*. A fonte recebeu nove letras adicionais. Acentos fora de `ã é á ç í ú ê ó õ` são simplificados no jogo, inclusive em maiúsculas. Os arquivos editáveis preservam a grafia em português.

## O que foi testado

No Genesis Plus GX, foram conferidos os três personagens iniciais, a abertura, o mapa, duas opções no motel, a ficha e páginas do caderno. O teste com o Samurai também cobriu um espaço vazio, a gravação e leitura de uma partida na mesma sessão e o retorno à rua.

Em Redmond, os testes incluíram o Jump House, a oferta de escolta de Gunderson, o registro da missão no caderno, o Jackal's Lantern, a loja da Ares, a estufa de Boris e um prédio abandonado. A sequência de imagens [39](Testes/39-jumpHouse.png) a [45](Testes/45-ativa.png) mostra o contrato até o aceite.

A campanha ainda não foi jogada até o fim. Faltam, em especial, concluir contratos de tipos diferentes, testar o uso da Matrix, conferir os eventos finais e verificar os saves após fechar o emulador. Consulte o [roteiro de revisão](Testes/ROTEIRO.md).

## Como colaborar

Ao relatar um problema, inclua uma captura, o local, o personagem e as escolhas que levaram até a tela. Informe a versão do patch e o emulador. Não envie a ROM.

Para editar, use Python 3.11 ou mais recente. Coloque sua cópia descompactada em `ROM/Shadowrun (USA).md`. Edite os textos em UTF-8 e execute, na raiz do projeto, os dois comandos abaixo.

```powershell
python Ferramentas/compilar.py
python Testes/testar.py
```

O compilador gera `ROM/Shadowrun-PTBR.bin` e `Patches/Shadowrun-PTBR.ips`. Não requer o modelo de tradução. Oito testes conferem a integridade da ROM, o checksum, a aplicação do IPS, a fonte, a interface, os endereços dos textos, as pistas da senha, os valores dinâmicos e a rejeição de dados inválidos.

Em `campanha.json`, altere o campo `pt`. Preserve os marcadores, a ordem dos parágrafos e os espaços reservados para valores. Registre a revisão em `origem`. Os campos `ponteiros`, `internos` e `fixar` identificam referências do jogo. Entradas sem ponteiros mantêm o endereço original e têm limite de tamanho. Em menus, preserve as molduras e linhas vazias.

## Créditos

Projeto e coordenação de [davidcarloss70-oss](https://github.com/davidcarloss70-oss). Extração, programação, tradução, revisão e testes com assistência do ChatGPT/Codex. O Argos Translate foi usado localmente para uma primeira tradução de parte dos textos. Projeto de fãs, sem vínculo oficial com os titulares dos direitos do jogo.
