# Shadowrun em português brasileiro · Mega Drive

**Beta de tradução da edição americana de Shadowrun para Sega Genesis.** Todos os textos do catálogo de campanha passaram por revisão com assistência de IA. A campanha completa ainda precisa ser validada em jogo. Podem restar textos em inglês fora do catálogo, escolhas de palavras pouco naturais e problemas de encaixe.

**[Baixar o patch IPS atual](https://raw.githubusercontent.com/davidcarloss70-oss/Shadowrun-PTBR/main/Patches/Shadowrun-PTBR.ips)** · **[Editor para Windows](https://raw.githubusercontent.com/davidcarloss70-oss/Shadowrun-PTBR/main/ShadowrunTradutor.exe)** · [Ver capturas de teste](Testes/) · [Como colaborar](#como-colaborar)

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
| SHA-256 da ROM traduzida | `96c102892337f14e82f5a7e2bc0741d5ef0a061a343f71f3c341fa72b92447b4` |
| SHA-256 do IPS | `360d7b10b59717164293ee7b042c2b9840d89c3a389a4f7ab8a708eb6e9a8601` |

## O que foi traduzido

- Abertura, escolha de classe, destinos do mapa e menus de início.
- Conversas, respostas do jogador, pistas, contratos, contatos, arquivos de missão e textos de encerramento.
- Partes da ficha, inventário, lojas, hotéis, hospitais, magias, Matrix e menus de salvar e carregar.

O [catálogo da campanha](Textos/campanha.json) tem **1.681 entradas**. As 1.137 traduções preliminares do lote anterior foram comparadas com o inglês da ROM e reescritas em português brasileiro pelo Codex. As 544 entradas já revisadas também foram incluídas na compilação. O [arquivo de interface](Textos/interface.json) reúne outros 557 campos. A [abertura e os menus iniciais](Textos/abertura.json) ficam separados. O editor reúne 2.344 entradas, incluindo a abertura e os menus. A cobertura de todos os caminhos do jogo ainda é desconhecida.

Foram mantidos nomes próprios e termos como *decker*, *runner*, *credstick* e *nuyen*. A fonte recebeu dez letras adicionais. Acentos fora de `ã é á ç í ú ê ó õ à` são simplificados no jogo, inclusive em maiúsculas. Os arquivos editáveis preservam a grafia em português.

## O que foi testado

No Genesis Plus GX, foram conferidos os três personagens iniciais, a abertura, o mapa, duas opções no motel, a ficha e páginas do caderno. O teste com o Samurai também cobriu um espaço vazio, a gravação e leitura de uma partida na mesma sessão e o retorno à rua. Em outro processo do emulador, a partida foi retomada a partir da memória de cartucho salva, sem carregar um estado de emulação.

Em Redmond, os testes incluíram o Jump House, a oferta de escolta de Gunderson, o registro da missão no caderno, o Jackal's Lantern, a loja da Ares, a estufa de Boris e um prédio abandonado. A sequência de imagens [39](Testes/39-jumpHouse.png) a [45](Testes/45-ativa.png) mostra o contrato até o aceite.

A campanha ainda não foi jogada até o fim. Faltam, em especial, concluir contratos de tipos diferentes, testar o uso da Matrix, conferir os eventos finais e testar partidas longas com diferentes formações. Consulte o [roteiro de revisão](Testes/ROTEIRO.md).

## Editor de tradução para Windows

O [ShadowrunTradutor.exe](https://raw.githubusercontent.com/davidcarloss70-oss/Shadowrun-PTBR/main/ShadowrunTradutor.exe) funciona no Windows de 64 bits sem instalar Python. Ele inclui os textos em português e o compilador. É distribuído sem assinatura digital. Salve-o numa pasta em que possa gravar arquivos.

1. Use **Ctrl+F** para buscar por palavra ou endereço. A busca ignora acentos. Filtre por categoria ou situação.
2. Para exibir o inglês, escolha **Arquivo → Selecionar ROM original** ou coloque a ROM compatível em `ROM/Shadowrun (USA).md` ao lado do executável.
3. Edite o texto à direita. **Ctrl+S** grava o rascunho em `Edicoes/pt-BR.json`. A gravação anterior fica em `Edicoes/pt-BR.anterior.json`. O menu Editar permite restaurar o texto publicado ou o último texto salvo.
4. Use **F5** para conferir o espaço e as referências. Corrija os avisos antes de gerar a edição. A validação não substitui a conferência visual no jogo.
5. **Ctrl+Enter** produz `Edicoes/Shadowrun-PTBR-editado.bin` e `Edicoes/Shadowrun-PTBR-editado.ips`. Os arquivos originais do projeto ficam intactos. Para compartilhar a revisão, envie o JSON exportado ou o IPS.

O editor altera os textos. O desenho das letras é definido em [compilar.py](Ferramentas/compilar.py).

## Como colaborar

Ao relatar um problema, inclua uma captura, o local, o personagem e as escolhas que levaram até a tela. Informe a versão do patch e o emulador. Não envie a ROM.

Para editar pelo código-fonte, use Python 3.11 ou mais recente. Coloque sua cópia descompactada em `ROM/Shadowrun (USA).md`. Edite os textos em UTF-8 e execute, na raiz do projeto, os comandos abaixo.

```powershell
python Ferramentas/compilar.py
python Testes/testar.py
python Testes/editor_test.py
python Ferramentas/editor.py
```

O compilador gera `ROM/Shadowrun-PTBR.bin` e `Patches/Shadowrun-PTBR.ips`. Não requer o modelo de tradução. Cinco testes do editor exercitam busca, gravação, restauração, validação e geração em pasta temporária. Oito testes do compilador conferem a integridade da ROM, o checksum, a aplicação do IPS, a fonte, a interface, os endereços dos textos, as pistas da senha, os valores dinâmicos e a rejeição de dados inválidos.

Em `campanha.json`, altere o campo `pt`. Preserve os marcadores, a ordem dos parágrafos e os espaços reservados para valores. Identifique a revisão em `origem`. Os campos `ponteiros`, `internos` e `fixar` identificam referências do jogo. Entradas sem ponteiros mantêm o endereço original e têm limite de tamanho. Em menus, preserve as molduras e linhas vazias.

### Gerar o executável a partir do código

Na raiz do repositório, com PyInstaller e Tkinter disponíveis, execute em PowerShell. A versão publicada foi gerada com Python 3.11 e PyInstaller 6.22.3.

```powershell
python -m PyInstaller --onefile --windowed --name ShadowrunTradutor --add-data "Textos/abertura.json;Textos" --add-data "Textos/interface.json;Textos" --add-data "Textos/campanha.json;Textos" Ferramentas/editor.py
```

O resultado fica em `dist/`. O comando inclui apenas os arquivos JSON de tradução junto ao programa.

## Créditos

Projeto e coordenação de [davidcarloss70-oss](https://github.com/davidcarloss70-oss). Extração, programação, tradução, revisão e testes com assistência do ChatGPT/Codex. O Argos Translate foi usado localmente para uma primeira tradução de parte dos textos. Projeto de fãs, sem vínculo oficial com os titulares dos direitos do jogo.

## Crédito na abertura

A versão atual do patch mostra [davidcarloss70-oss](https://github.com/davidcarloss70-oss) por cerca de dois segundos antes da abertura original. Para obter a atualização, aplique o IPS atual à ROM original limpa.

![Crédito da tradução](credito.png)
