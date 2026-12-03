# Bichos do Brasil

Aventura GBA em desenvolvimento, com animais brasileiros, cinco habitats e cinco pedras que abrem o caminho para as Terras Raras. O jogador escolhe Capivágua, Ararafogo ou Tatupedra e enfrenta os planos do magnata fictício Tio Sam.

## Continuar no Antigravity

Clone este repositório em `G:\duolingo\BichosDoBrasil` e abra essa pasta no Antigravity. Peça ao agente para ler `AGENTS.md` e `HANDOFF.md` e continuar pelas pendências. O código já está preparado: não é necessário clonar outra base nem aplicar patches.

```powershell
git clone https://github.com/elton2024br/teste.git G:\duolingo\BichosDoBrasil
```

Se a pasta já existir e contiver trabalho, preserve e inspecione antes de clonar ou substituir arquivos.

## Compilar

Use Ubuntu/WSL. Se ainda não houver distribuição instalada, configure-a no Windows primeiro. No terminal Ubuntu:

```bash
cd /mnt/g/duolingo/BichosDoBrasil
bash setup-linux.sh
```

O script instala dependências de compilação, constrói o compilador-fonte incluído em `agbcc/` e compila `pokefirered/`. Confira `logs/` em caso de falha. O script foi conferido sintaticamente; a execução no Windows/WSL ainda deve ser validada. A compilação foi realizada no ambiente Linux anterior.

## Pastas

- `pokefirered/`: fontes do jogo já alterados, baseados em pret/pokefirered.
- `agbcc/`: compilador-fonte usado pela base.
- `assets/`: artes-fonte e conversões atuais.
- `docs/egm/`: decisões e revisões de design.
- `tests/emulator/`: apoio aos testes no mGBA; adapte caminhos e confira as limitações do helper.
- `HANDOFF.md`: estado do desenvolvimento e pendências.

Os caminhos `project/docs`, `project/tools` ou `project/assets` nos documentos do pacote anterior correspondem agora a `docs`, `tools` e `assets` na raiz deste repositório. Caminhos `/workspace` são históricos e precisam de adaptação local.

## Estado real

Atualização da rotina 45: no SHA-1 `b5f652d5426d758d9005f522cbf94cadddd4c55d`, a matriz solo passou com maior diferença de 10 ciclos e mínimo de 37% de vida. O Pantanal ganhou 24 células de água contínua abaixo da ilha, eliminando a faixa bege e a pedra isolada do quadro sem tocar na entrada, agente, morador ou saída; os três parceiros concluíram toda a campanha e Capivágua repetiu derrota, recuperação e revanche nesse habitat. A clareira florida da Mata Atlântica da rotina 44 permanece presente. A matriz natural de dois membros continua validada no hash da rotina 42, quando Ararafogo terminou o Pantanal com 52% e a equipe com 73%. Veja `docs/campaign-balance-validation.json`, `docs/pantanal-checkpoint-validation.json` e `docs/natural-team-balance-validation.json`.

Atualização da rotina 46: um build limpo reproduziu o mesmo SHA-1 da rotina 45. `python3 tools/check_minimum_campaign_release.py` confere o tamanho de 16 MiB, o hash da ROM local, a matriz dos três parceiros, os mapas finais, todos os JSON de validação, oito montagens críticas e a ausência de ROM completa ou saves rastreados. Sete testes sintéticos também validam criação e aplicação IPS sem material comercial. O resultado e os limites estão em `docs/minimum-campaign-release-validation.json`; instruções em `docs/minimum-campaign-candidate.md`. A campanha mínima está pronta para validação como candidata, mas isso não significa jogo completo: o patch IPS ainda não foi gerado porque exige uma ROM-base FireRed Rev. 1 obtida legalmente pelo usuário, que não é armazenada nem baixada por este projeto.

Atualização da rotina 47: o gate deixou de depender de `assert`, portanto continua aplicando todas as verificações sob `python3 -O`. Três testes cobrem rejeição de falsa ROM em modo otimizado, erro explícito e formatos comuns de save/estado; `.sav`, `.srm`, `.dsv`, `.state`, `.sgm`, `.sa1` e `.ss0`–`.ss9` também estão protegidos pelo `.gitignore` e pela auditoria de arquivos rastreados. O gameplay e o SHA-1 da candidata não mudaram.

A intro tem capa amazônica própria, Bia e Tio Sam com novos retratos, apresentação de Capivágua e história das cinco pedras. Escolha de aparência/nome e save/Continue foram testados no mGBA. Veja os [prints da intro](docs/screenshots/intro/preview.png) e o [relatório de validação](docs/intro-validation.json). Parte da interface, personagens e música ainda usa a base original.

Os três parceiros percorreram a campanha mínima na ROM atual: Floresta Amazônica, Campo Cerrado, Caatinga, Mata Atlântica, Pantanal e Terras Raras. As seis batalhas, as cinco pedras distintas, a recuperação entre habitats, o confronto final, o desfecho e save/Continue passaram nos três ramos. A matriz atual também limita a 20 ciclos a diferença entre parceiros em cada confronto; o maior valor observado foi 18 (`docs/campaign-balance-validation.json`). Derrota, recuperação, persistência, retorno e nova tentativa também passaram nos agentes do Cerrado, Caatinga, Mata Atlântica, Pantanal e no chefe para os três parceiros, com HP=1 preparado artificialmente (`docs/intermediate-habitat-defeat-validation.json`, `docs/fifth-habitat-defeat-validation.json` e `docs/campaign-final-defeat-validation.json`). Os adversários próprios são Lobo-guará, Asa-branca, Mico-leão, Tuiuiú ([captura](docs/screenshots/tuiuiu/preview.png)) e a Onça-pintada de Tio Sam ([captura](docs/screenshots/oncapinta/preview.png)); relatórios em `docs/*-validation.json`. O Campo Cerrado ganhou bebedouro, espigão rochoso e flores ao redor da missão ([captura](docs/screenshots/cerrado-bloom/preview.png)); a missão da Caatinga fica entre uma mesa rochosa seca e uma clareira ampliada ao sul ([captura](docs/screenshots/caatinga-expanded-clearing/preview.png)); a Mata Atlântica combina sombra, bosque elevado, flores e um riacho ao sul da missão ([captura](docs/screenshots/atlantic-southern-stream/preview.png)). No Pantanal, a ilha verde sob chuva é cercada por canal, lagoa e margem florida ([captura](docs/screenshots/pantanal-northern-lagoon/preview.png)); as partes distantes desses mapas continuam herdadas. Nas Terras Raras, duas lagoas cercam o círculo das pedras e a resolução revela o santuário com transição e fanfarra ([captura](docs/screenshots/rare-lands-lagoon/preview.png), [relatório](docs/rare-lands-lagoon-validation.json)). Depois do encerramento, o santuário permite permanecer no local ou [voltar à vila e refazer todo o percurso](docs/screenshots/sanctuary-village-return/preview.png); o fluxo está documentado em `docs/sanctuary-village-return-validation.json`. Veja também a [derrota/retorno](docs/screenshots/intermediate-defeats/preview.png). O HANDOFF identifica hashes e limites.

Três composições naturais de dois membros concluíram toda a campanha: Capivágua + Tatupedra ([capturas](docs/screenshots/natural-two-member-campaign/preview.png), [relatório](docs/natural-two-member-campaign-validation.json)), Ararafogo + Tatupedra (`docs/natural-ararafogo-two-member-campaign-validation.json`) e Tatupedra + Ararafogo (`docs/natural-tatupedra-two-member-campaign-validation.json`). Todas passaram por cuidador, troca obrigatória na primeira batalha, cinco pedras, Tio Sam, santuário e save/Continue com as identidades preservadas. As três também passaram por derrota dos dois membros, recuperação, Continue, retorno e revanche no Cerrado, Caatinga, Mata Atlântica e Pantanal (`docs/natural-team-intermediate-defeat-matrix-validation.json`); a matriz anterior de Capivágua inclui ainda Tio Sam, e as outras duas têm evidência separada do mesmo ciclo no chefe. O círculo final agora usa marcos próprios para as cinco pedras, incluindo ondas para Cheias antes de sua troca pelo santuário ([captura](docs/screenshots/rare-flood-marker/preview.png), [relatório](docs/rare-stone-markers-validation.json)). O envio de uma captura ao PC com equipe cheia passou em preparação artificial (`docs/full-party-capture-validation.json`). Equipes sintéticas de dois membros percorreram os quatro habitats posteriores com os três parceiros; as 12 recompensas restauraram HP, veneno e PP de ambos (`docs/team-recovery-validation.json`). A campanha mínima existe, mas não é uma versão final: os habitats posteriores à floresta inicial e partes do cenário das Terras Raras ainda usam mapas e arte provisórios; balanceamento, outros status e encerramento precisam de acabamento.

O encerramento agora inclui um epílogo curto sobre a recuperação dos cinco habitats, a proteção coletiva das pedras e a continuidade da jornada ([captura](docs/screenshots/campaign-epilogue/preview.png), [relatório](docs/campaign-epilogue-validation.json)). Ao voltar pelo santuário, a guia da vila reconhece o guardião e oferece viagem opcional de volta. Os dois sentidos podem ser recusados, e o caminho normal continua aberto. Epílogo, retorno bidirecional, recepção, travessia completa e derrota/revanche final passaram com Capivágua, Ararafogo e Tatupedra no mesmo build.

As mensagens de libertação e despedida foram traduzidas e a confirmação foi testada somente em cópia isolada, preservando o save de origem (`docs/village-release-validation.json`).

A mãe agora orienta procurar a guia antes da escolha e oferece descanso depois de receber o parceiro. Veja as [capturas da conversa](docs/screenshots/mom-dialogue/preview.png) e os limites do teste em `docs/mom-dialogue-validation.json`.

Não há ROM comercial completa nem saves neste repositório. Os pequenos binários multiboot em `pokefirered/data/` pertencem à estrutura da base e são necessários à compilação. Consulte os avisos e licenças dos projetos de origem; os direitos dos componentes de terceiros permanecem com seus titulares.
