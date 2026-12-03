# Candidata da campanha mínima

Esta candidata permite jogar a campanha dos cinco habitats e cinco pedras até o desfecho nas Terras Raras. Ela não representa o jogo completo: mapas distantes, partes da interface, música e textos secundários ainda reutilizam conteúdo da base.

## Construir a partir dos fontes

Em Ubuntu/WSL, a partir da raiz do repositório:

```bash
bash setup-linux.sh
```

No ambiente de desenvolvimento já preparado, uma reconstrução limpa equivalente é:

```bash
PATH=/workspace/deps-root/usr/bin:$PATH make -C pokefirered tidy
PATH=/workspace/deps-root/usr/bin:$PATH make -C pokefirered -j4 firered_rev1
sha1sum pokefirered/pokefirered_rev1.gba
```

O SHA-1 aprovado para esta candidata é `b5f652d5426d758d9005f522cbf94cadddd4c55d`. O arquivo `.gba` gerado é local e não deve ser adicionado ao GitHub.

## Conferir a candidata

```bash
python3 tools/check_minimum_campaign_release.py
python3 -O tools/check_minimum_campaign_release.py
python3 tests/test_minimum_campaign_release.py -v
python3 tests/test_build_ips.py -v
```

Os dois primeiros comandos exigem o build local aprovado e verificam as evidências da campanha, mapas, relatórios, capturas críticas e ausência de ROM completa ou saves no Git, inclusive com otimizações do interpretador. Os testes seguintes cobrem as falhas do gate e usam somente dados sintéticos para criação e aplicação de IPS.

## Jogar

Abra `pokefirered/pokefirered_rev1.gba` em um emulador GBA compatível, como mGBA, e escolha **Novo Jogo**. Saves de protótipos anteriores e estados rápidos criados em outros builds não são suportados.

O percurso mínimo esperado é:

1. conhecer Bia e escolher Capivágua, Ararafogo ou Tatupedra;
2. concluir a missão inicial e obter a Pedra das Águas;
3. atravessar Campo Cerrado, Caatinga, Mata Atlântica e Pantanal;
4. vencer os quatro guardiões e obter Raízes, Seca, Mata e Cheias;
5. entrar nas Terras Raras, enfrentar Tio Sam e revelar o santuário;
6. concluir o epílogo e, opcionalmente, viajar entre santuário e Vila da Floresta.

O save normal e **Continuar** foram validados depois de cada etapa com os três parceiros. O relatório consolidado está em `docs/minimum-campaign-release-validation.json`.

## Distribuição por IPS

O IPS final permanece não executado porque exige que o próprio usuário forneça localmente uma ROM FireRed Rev. 1 limpa e obtida legalmente. O projeto não baixa, armazena nem publica essa base. Quando ela estiver disponível, use uma pasta temporária fora do checkout e nunca adicione ROMs ou saves ao Git:

```bash
python3 tools/build_ips.py /caminho/FireRed-Rev1-limpa.gba \
  pokefirered/pokefirered_rev1.gba /tmp/BichosDoBrasil.ips
```

Antes de compartilhar o patch, ainda será necessário reaplicá-lo à base limpa, confirmar o SHA-1 aprovado e testar uma nova campanha no resultado reconstruído.
