# Shadowrun • Mega Drive em português brasileiro

Primeira prévia local da tradução para a edição americana de Genesis. A maior parte da campanha continua em inglês.

## Como jogar

Abra [Shadowrun-PTBR.bin](ROM/Shadowrun-PTBR.bin) no emulador de Mega Drive. Para reconstruir a prévia, aplique [o patch IPS](Patches/Shadowrun-PTBR-abertura.ips) uma vez sobre uma cópia da ROM americana original. Para evitar incompatibilidades com estados salvos, inicie um novo jogo.

| Identificação | Valor |
| --- | --- |
| Edição | Shadowrun (USA), GM MK-1352 -00 |
| Tamanho | 2.097.152 bytes |
| CRC32 original | FBB92909 |
| SHA-256 original | 92a614491fc3ea12a6df32459cce08b48574b7b814e244c07eb860dc5c6edb7e |
| SHA-256 da prévia | 6cb0265eb31e23dbe272846cbff42c107d7899f44b4dc149d2db617152c70e5f |

## O que está em português

- Comando de início, menu inicial, escolha da classe, carregamento e as 22 linhas do prólogo.
- Nomes de destinos no mapa, textos iniciais do motel e opções da primeira conversa com o gerente.
- Parte da ficha, menu principal, caderno e algumas pistas.

![Prólogo](Testes/04-bosque.png) ![Motel](Testes/13-gerente.png)

## Como reproduzir

A partir da raiz do projeto, com Python 3.11 e a ROM descompactada em `ROM/Shadowrun (USA).md`, edite [abertura.json](Textos/abertura.json) e execute os comandos abaixo.

```powershell
python Ferramentas/compilar.py
python Testes/testar.py
```

As rotinas da abertura e da seleção inicial recebem sete glifos adicionais. Os outros blocos iniciais usam o alfabeto original. Os valores nulos dos menus preservam a moldura. Mantenha os controles e a ordem das mensagens.

## Testes e próximos passos

No Genesis Plus GX, a verificação incluiu o início como Samurai, o prólogo, o mapa e os dois caminhos da conversa inicial no motel, além do acesso à rua, à ficha e ao caderno. Também foi conferida a tentativa de carregar uma partida em um espaço vazio. As [24 capturas](Testes/) permitem comparar telas futuras.

Os quatro testes automáticos conferem o arquivo original, o checksum do Mega Drive, a aplicação do IPS, os ponteiros do prólogo, as molduras e a carga da fonte. Ainda falta testar a recuperação de uma partida real e os demais caminhos da campanha.

A próxima etapa é mapear a fonte e os marcadores das demais janelas, concluir a ficha e o inventário e trabalhar nos diálogos, trabalhos e pistas de Seattle. Os termos Decker, runner, credstick e nuyen foram mantidos neste lote.
