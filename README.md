# ARA 880 Escape Rooms

![Demonstração do ARA 880: os cadeados da porta abrindo um a um](assets/demo.gif)

<img src="assets/logo.svg" alt="Logo do ARA 880: porta de madeira com relógio e cadeado de latão" width="128">

> **Seis cadeados, sessenta minutos, uma porta — e o relógio não espera.**

Agente local e privado da família ARA (8xx Criação & Mídia) para
**projetar e jogar escape rooms**: cadeia de enigmas com
dependências, tempo estimado pelo caminho crítico, dicas graduadas
com custo e validação de solução com pontuação. Roda 100% na sua
máquina, só com a biblioteca padrão do Python — sem rede, sem
telemetria, sem dependências.

## O que ele faz

- **Cadeia de enigmas com dependências** — cada enigma declara de
  quais depende; a sala é validada (ids únicos, dependências
  existentes, sem ciclos, dificuldade 1–5, exatamente 3 dicas
  graduadas por enigma) e ganha uma **ordem sugerida** topológica.
- **Tempo estimado de verdade** — soma sequencial, **caminho
  crítico** (a cadeia mais longa, que não dá para paralelizar) e
  estimativa para a equipe: o caminho crítico inteiro mais as
  ramificações divididas entre os jogadores. Sai também a folga, o
  veredito (*folgado*, *apertado* ou *estoura o relógio*), o
  **gargalo** da sala e o nível geral.
- **Dicas graduadas** — três níveis por enigma (*leve*, *média*,
  *entrega*); cada dica pedida soma **+2 min** ao tempo efetivo e
  tira 25 pontos.
- **Validação de solução** — resposta certa em enigma **bloqueado**
  não abre o cadeado: as dependências mandam. A comparação ignora
  acento, caixa e pontuação (`latao` abre o cadeado do *latão*).
  No fim: cadeados abertos, próximo enigma, próxima dica, tempo
  efetivo, se escapou e a pontuação (base por dificuldade − dicas
  + bônus de 10 pontos por minuto restante).
- **Porta trancada jogável** — página local com a porta de madeira,
  correntes, seis cadeados de latão que abrem de verdade, placa de
  enigmas e **relógio regressivo** de ponteiros. As respostas nunca
  vão para o navegador: a validação acontece no servidor local.

## Demonstração

`./bin/ara880 demo` joga a sala fictícia *O Cofre do Relojoeiro*
(dados fixos, offline, sempre a mesma saída):

```text
Sala: O Cofre do Relojoeiro (6 enigmas, 4 jogadores, limite 60 min)
  ordem sugerida: fechadura-entrada → gaveta-secreta → mapa-parede → relogio-parado → cofre-engrenagens → porta-final
  soma sequencial 52 min · caminho crítico 37 min (fechadura-entrada → relogio-parado → cofre-engrenagens → porta-final)
  tempo estimado 40.8 min · folga 19.2 min · veredito: folgado
  gargalo: O cofre de engrenagens (12 min, dificuldade 4/5) · nível avançado (média 3.17)
  dicas: 18 graduadas, +2 min cada
Partida em 'O Cofre do Relojoeiro': cadeados 6/6 abertos
  fechadura-entrada: resolvido
  gaveta-secreta: resolvido
  mapa-parede: resolvido
  relogio-parado: resolvido
  cofre-engrenagens: resolvido
  porta-final: resolvido
  dicas usadas 4 (+8 min) · tempo efetivo 52/60 min · restante 8 min
  pontos: base 1900 − dicas 100 + bônus 80 = 1880
  ESCAPOU! A porta se abriu.
```

![Print da porta trancada com relógio regressivo e placa de enigmas](assets/print.png)

![Gráfico de minutos por enigma, com o caminho crítico em destaque](assets/grafico.svg)

## Como rodar

Requer Python 3.10+ (só biblioteca padrão).

```bash
./bin/ara880 demo                                # demonstração offline
./bin/ara880 analisar exemplo/sala.json          # tempo, gargalo, veredito
./bin/ara880 analisar exemplo/sala.json --json   # idem, em JSON
./bin/ara880 validar exemplo/sala.json           # valida as respostas do arquivo
./bin/ara880 dica exemplo/sala.json cofre-ancora 2   # dica média (+2 min)
./bin/ara880 grafico                             # regera assets/grafico.svg
./bin/ara880 serve                               # http://127.0.0.1:8800
./bin/ara880 --version
```

Uma sala é um JSON com `nome`, `tempo_limite_min`, `jogadores` e
`enigmas` (cada um com `id`, `titulo`, `dificuldade`, `minutos`,
`depende_de`, `pista`, `resposta` e 3 `dicas`). Veja
[`exemplo/sala.json`](exemplo/sala.json) — *A Biblioteca Submersa*,
com respostas e dicas usadas para o comando `validar`.

## Interface web

Em `http://127.0.0.1:8800` (só localhost) fica a **porta trancada**:
tábuas de madeira, cintas de ferro, duas correntes e seis cadeados
de latão numerados, ao lado do relógio regressivo de ponteiros e da
placa de enigmas. Clique num cadeado, leia a pista, tente a
resposta: se as dependências estiverem resolvidas e a resposta
bater, o arco do cadeado gira e ele abre. Pedir dica desconta
2 minutos do relógio. Abrindo os seis dentro do tempo, a porta
gira nas dobradiças e o placar fecha a partida.

## API JSON

| Rota | O que faz |
|---|---|
| `GET /api/health` | `{"ok": true, "agente": "ara880", "porta": 8800}` |
| `GET /api/demo` | sala da demo (sem respostas), análise e partida simulada |
| `POST /api/analisar` | `{sala, respostas?, dicas_usadas?, tempo_gasto_min?}` → análise (e validação, se houver respostas) |
| `POST /api/validar` | `{sala?, respostas, dicas_usadas?, tempo_gasto_min?}` → estado dos cadeados e pontuação (sem `sala`, usa a da demo) |
| `POST /api/dica` | `{sala?, enigma, nivel}` → dica graduada com custo |

## Testes

```bash
make test    # 19 testes: análise, dicas, solução, demo, gráfico, CLI e servidor
make check   # testes + gráfico byte a byte
```

## Privacidade

Tudo roda na sua máquina: servidor só em `127.0.0.1`, sem rede
externa, sem CDN, sem telemetria e sem fontes de fora. As salas que
você projeta — respostas incluídas — ficam nos seus arquivos; na
página jogável, as respostas da sala da demo nunca são enviadas ao
navegador.

## Licença

MIT © 2026 allyxzs. Veja [LICENSE](LICENSE).
