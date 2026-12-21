<p align="center">
  <img src="assets/icon256.jpg" width="160" alt="Lightners Live Plus">
</p>

<h1 align="center">Deltarune: Lightners Live Plus — Nintendo Switch</h1>

<p align="center">
  Port homebrew não oficial de <a href="https://ezioeagle.itch.io/lightners-live-plus"><b>Deltarune: Lightners Live Plus</b></a> (por <b>EzioEagle</b>) para o Nintendo Switch.
</p>

> [!IMPORTANT]
> **Os arquivos do jogo não vêm aqui.** A release traz só o motor (Godot) compilado para o Switch. Você precisa baixar o jogo de graça na [página oficial do itch.io](https://ezioeagle.itch.io/lightners-live-plus) e copiar o arquivo `.pck` dele para o cartão SD.
>
> Este é um projeto de fã, sem ligação com EzioEagle, Toby Fox, a equipe de DELTARUNE ou a Nintendo.

**🇧🇷 Português** · [🇺🇸 English](#english)

---

# Português

## O que funciona

- O jogo completo: todos os mapas, minigames, configurações, skins e saves.
- Música e charts MIDI (o plugin **godot-midi** foi compilado direto dentro do executável).
- Controles do Switch (portátil, Joy-Con e Pro Controller), com **ícones de botão do Switch** no lugar dos de Xbox.
- **Mapas e skins customizados** (mods), lidos da pasta do jogo no cartão SD.
- Carregamento otimizado para o processador do Switch.
- **Aviso de versão nova** do jogo ao abrir, com instruções de como atualizar.

Testado na versão **V1.7.1.2** do jogo. Versões mais novas também devem funcionar: veja [Atualizar o jogo](#atualizar-o-jogo).

---

## Instalação (passo a passo)

**Você precisa de:** um Switch com custom firmware (Atmosphère) e o Homebrew Menu, e um PC para copiar os arquivos.

### 1. Baixe as duas coisas

1. **O port:** na aba [Releases](../../releases), baixe `LightnersLivePlus-Switch.zip`.
2. **O jogo:** em [ezioeagle.itch.io/lightners-live-plus](https://ezioeagle.itch.io/lightners-live-plus), baixe a versão de **Windows** e extraia.

### 2. Monte a pasta

1. Extraia o `LightnersLivePlus-Switch.zip`. Ele já vem com a estrutura certa:
   ```
   switch/
   └── LightnersLivePlus/
       ├── LightnersLivePlus.nro
       └── args.txt
   ```
2. Da pasta do jogo que você baixou, copie o arquivo **`Deltarune Lightners Live Plus.pck`** para dentro de `switch/LightnersLivePlus/`.
3. **Renomeie** esse arquivo para **`LightnersLivePlus.pck`** (tem que ter o mesmo nome do `.nro`).
4. Copie também as pastas **`Custom Maps`** e **`Custom Skins`** do jogo para dentro de `switch/LightnersLivePlus/`. Sem a `Custom Maps`, o PC do café dá erro.

No final, fica assim:
```
switch/
└── LightnersLivePlus/
    ├── LightnersLivePlus.nro
    ├── LightnersLivePlus.pck          <- o jogo, renomeado
    ├── args.txt
    ├── Custom Maps/
    └── Custom Skins/
```

### 3. Copie para o cartão SD

Copie a pasta `switch` para a **raiz** do cartão SD. Se o Windows perguntar, aceite juntar com a pasta `switch` que já existe.

### 4. Abra o jogo

Abra o Homebrew Menu **em modo de jogo completo**: segure **R** e abra qualquer jogo instalado. Depois escolha **Lightners Live Plus**.

> [!WARNING]
> **Não abra pelo Álbum.** Ali o homebrew tem pouca memória e o jogo não roda.

A **primeira abertura demora** (cerca de 1 minuto de tela preta depois do logo do Godot). Nela o port monta os ajustes do Switch a partir do seu jogo (o arquivo `LightnersLivePlus.switch.pck` que aparece na pasta) e compila os shaders. As próximas aberturas são bem mais rápidas.

---

<a id="atualizar-o-jogo"></a>
## Atualizar o jogo

Se o Switch estiver conectado à internet, o port avisa ao abrir o jogo quando sai uma versão nova. Uma mensagem aparece no topo da tela por alguns segundos, com a versão nova, a versão instalada e o endereço para baixar. Para isso, ele lê o feed do devlog do jogo no itch.io; não envia nenhum dado seu. Sem internet, ou se o itch.io não responder, nada aparece e o jogo segue normal. Para desligar o aviso, tire o `#` da linha `# --llp-no-update-check` no `args.txt`.

Quando o EzioEagle lançar uma versão nova:
1. Baixe a versão nova no itch.io.
2. No cartão SD, substitua o `LightnersLivePlus.pck` pelo `.pck` novo (renomeado do mesmo jeito).
3. Se quiser, atualize também as pastas `Custom Maps` e `Custom Skins`.

Pronto. Na próxima abertura, o port percebe que o jogo mudou e monta de novo os ajustes do Switch, mantendo os **ícones de botão do Switch**. Os charts que mudaram na atualização têm o hash calculado uma vez no console, então essa primeira abertura demora um pouco mais. Seus saves e recordes continuam na pasta `data`.

Se uma atualização mudar demais o código do jogo, o port pula só os ajustes de velocidade (o jogo carrega mais devagar), mas os ícones do Switch continuam. Se isso acontecer, abra uma issue.

---

## Atalho na tela inicial (forwarder)

Um *forwarder* é um ícone na tela inicial do Switch que abre o `.nro` direto, sem passar pelo Homebrew Menu. Como roda como um jogo normal, também tem a memória completa.

> [!CAUTION]
> Instalar forwarders (NSP) exige **sigpatches** e pode resultar em **banimento** do console se ele ficar online com o sysNAND. O recomendado é usar só no **emuMMC** e com o 90DNS ou Incognito ativado. Faça por sua conta e risco.

**Pelo PC, com o [NTON](https://pypi.org/project/nton/):**
1. Instale o Python e rode: `pip install nton`
2. Gere o forwarder apontando para o `.nro` (use o caminho do `.nro` no seu PC, numa cópia da pasta com a mesma estrutura do SD):
   ```
   nton build "D:/switch/LightnersLivePlus/LightnersLivePlus.nro"
   ```
   Siga as instruções da [documentação do NTON](https://pypi.org/project/nton/) para nome, ícone e chaves (`prod.keys`, extraídas do **seu** console com o Lockpick_RCM).
3. Copie o `.nsp` gerado para o SD e instale com o seu instalador de NSP (DBI, Goldleaf, etc.).

**Direto no Switch, com o [switch-nsp-forwarder](https://gamebrew.org/wiki/Switch-NSP-Forwarder):** é um homebrew que gera o forwarder no próprio console. Abra ele, escolha `sdmc:/switch/LightnersLivePlus/LightnersLivePlus.nro` e instale o NSP gerado.

> [!NOTE]
> O forwarder aponta para o caminho exato do `.nro` no cartão. Se você mudar a pasta de lugar ou de nome, gere o forwarder de novo.

---

## Controles

O mapeamento segue a **posição** dos botões. Confirmar é o botão de baixo, que no Switch é o **B**.

| Ação | Botão |
|---|---|
| Confirmar | **B** |
| Cancelar / correr | **A** |
| Modo 8-bit / menu | **Y** |
| Sair / apagar save | **X** |
| Trocar abas | **L / R** |
| Pausa | **+** |
| Mover | Direcional ou analógico esquerdo |

---

## Mods (mapas e skins customizados)

Copie cada mapa (uma pasta com `.mid`, `.ogg`/`.mp3`, `.png` e `.txt`) para `Custom Maps/` e cada skin (uma pasta com os PNGs e o `Settings.txt`) para `Custom Skins/`, dentro de `sdmc:/switch/LightnersLivePlus/`.

- Os mapas aparecem no **PC** do café, e as skins no **armário**.
- Para o jogo ver mods novos, feche e abra de novo.
- Na primeira abertura depois de adicionar um mapa, o jogo calcula o "hash" dele, e isso deixa a abertura um pouco mais lenta. O resultado fica salvo em `data/switch_custom_hash_cache.json`, e as próximas aberturas são rápidas. Os hashes são os mesmos do PC, então os recordes continuam compatíveis.

---

## Problemas comuns

| Problema | Solução |
|---|---|
| Tela preta por muito tempo na primeira vez | É normal (shaders). Espere uns 2 minutos. |
| Erro ou fecha sozinho ao abrir | Confira se o `.pck` foi renomeado para `LightnersLivePlus.pck` e está na mesma pasta do `.nro`. Abra pelo modo de jogo completo, não pelo Álbum. |
| Ícones de Xbox | Confira se o arquivo `LightnersLivePlus.switch.pck` foi criado na pasta. Se não, apague o `LightnersLivePlus.switch.md5` e abra o jogo de novo. Se continuar, use a versão DEBUG e abra uma issue com o `godot_log.txt`. |
| Erro no PC do café | Falta a pasta `Custom Maps`. |
| Quero um log de erros | Use a versão `LightnersLivePlus-Switch-DEBUG.zip` da release. Ela grava o `godot_log.txt` na pasta do jogo. |

---

## Como o port funciona

- **Motor:** o jogo é feito em Godot 4.6. O executável do Switch é o runtime [godot-platform-switch](https://github.com/bavvtm/godot-platform-switch) (Godot 4.7.2 para libnx, com vídeo pelo Mesa/GLES3), que carrega o `.pck` original sem alterações.
- **MIDI:** o jogo depende do plugin nativo [godot-midi](https://github.com/nlaha/godot-midi), que no PC é uma DLL. Ele foi compilado como biblioteca estática ARM64 com o [godot-static-switch](https://github.com/bavvtm/godot-static-switch) e embutido no `.nro`, registrado como `libgodot://godot_midi.switch.arm64`.
- **Ajustes no runtime** (`build/patch_runtime.py`):
  - compilação com `-O2`;
  - modo de CPU turbo (1785 MHz) durante os carregamentos;
  - `build/runtime/llp_port.cpp`: monta o `LightnersLivePlus.switch.pck` **no próprio console**, a partir do `.pck` do usuário, e o carrega por cima do jogo. Ele é refeito sozinho sempre que o `.pck` muda (atualização do jogo).
- **O `.switch.pck`** contém:
  - os ícones de botão do Switch, redesenhados a partir do pixel art de Xbox do próprio jogo;
  - pequenos patches em `GlobalVariables.gd` e `menu.gd`. Como o código do jogo é ofuscado e os nomes podem mudar a cada versão, os trechos são encontrados por expressões regulares (`build/port_patches.py`);
  - uma tabela com os hashes dos charts, calculados no PC com a mesma função do jogo, para o Switch não ler 30 MB de MIDI ao abrir o menu. Cada hash só é usado se o MD5 do chart for o mesmo da V1.7.1.2; charts novos ou alterados são calculados uma vez no console e guardados num cache no cartão SD;
  - um cache dos hashes dos mapas customizados, também salvo no cartão SD;
  - `update_check.gd` (`build/runtime/update_check.gd`), registrado como autoload: compara a versão gravada nos scripts do jogo com a do post mais recente do devlog e mostra o aviso.
- Nenhum arquivo do jogo vai na release: tudo é gerado a partir da cópia do próprio usuário.
- A pasta [`build/`](build) tem todos os scripts usados. Veja [`build/README.md`](build/README.md).

---

## Créditos

**Deltarune: Lightners Live Plus**, conforme os créditos do próprio jogo:
- **[EzioEagle](https://ezioeagle.itch.io)**: criou o jogo e os covers usados como músicas alternativas.
- **Lateasusual**: um asset, conselhos de programação e testes.
- Dois amigos de EzioEagle, que testaram o jogo.
- **SpriterMike**: a maioria dos sprites das skins Cooking, Dark World, Mafia, Shootout e Suziezilla.
- **_imbit**: recriações dos sprites da "fun gang".
- **orodelta** e **rvpine**: recriações dos sprites do palco.
- **Toby Fox e a equipe de DELTARUNE**: criaram DELTARUNE (as músicas e personagens originais são deles).
- **Godot Foundation e os contribuidores do Godot**: o motor.
- **Godot Midi Plugin**: leitura dos arquivos MIDI.

**Port para o Switch:**
- **[Bavv (bavvtm)](https://github.com/bavvtm)**: o runtime [godot-platform-switch](https://github.com/bavvtm/godot-platform-switch) e o [godot-static-switch](https://github.com/bavvtm/godot-static-switch), a base de todo este port.
  - Que por sua vez agradece a **[Stary2001](https://github.com/Stary2001/godot)** (port do Godot 3.5 para libnx), **[danfromtico](https://github.com/danfromtico/mesa-switch)** (Mesa NVK para o Switch) e **[DemoxDev](https://github.com/DemoxDev/godot-switch-template)** (documentação e shims POSIX).
- **[Nathan Laha (nlaha)](https://github.com/nlaha/godot-midi)**: o plugin godot-midi.
- **[devkitPro](https://devkitpro.org)** e **[switchbrew](https://github.com/switchbrew/libnx)**: devkitA64, libnx e as ferramentas de homebrew.
- **[DanyBOMB](https://github.com/DanyBOMB/Godot4.6.3Project2nro)**: o Godot4.6.3Project2nro, que levou ao runtime usado aqui.
- **[WolffsRoom](https://github.com/WolffsRoom/DeltaruneLightnersVita)**: o port para PS Vita, que inspirou este.

As licenças de todo o código de terceiros estão em [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). O código próprio deste port (scripts em `build/`) é MIT ([LICENSE](LICENSE)).

---

<a id="english"></a>

# English

Unofficial homebrew port of <a href="https://ezioeagle.itch.io/lightners-live-plus"><b>Deltarune: Lightners Live Plus</b></a> (by <b>EzioEagle</b>) for the Nintendo Switch.

> [!IMPORTANT]
> **The game files are not included.** The release contains only the engine (Godot) built for the Switch. You need to download the game for free from the [official itch.io page](https://ezioeagle.itch.io/lightners-live-plus) and copy its `.pck` file to your SD card.
>
> This is a fan project, not affiliated with EzioEagle, Toby Fox, the DELTARUNE team or Nintendo.

## What works

- The full game: every map, minigame, setting, skin and save.
- Music and MIDI charts (the **godot-midi** plugin is compiled right into the executable).
- Switch controls (handheld, Joy-Con and Pro Controller), with **Switch button prompts** instead of the Xbox ones.
- **Custom maps and skins** (mods), read from the game folder on the SD card.
- Loading optimized for the Switch's CPU.
- **New version notice** at launch, with instructions on how to update.

Tested with game version **V1.7.1.2**. Newer versions should work too: see [Updating the game](#updating-the-game).

---

## Installation (step by step)

**You need:** a Switch running custom firmware (Atmosphère) with the Homebrew Menu, and a PC to copy the files.

### 1. Download two things

1. **The port:** from the [Releases](../../releases) tab, download `LightnersLivePlus-Switch.zip`.
2. **The game:** from [ezioeagle.itch.io/lightners-live-plus](https://ezioeagle.itch.io/lightners-live-plus), download the **Windows** version and extract it.

### 2. Set up the folder

1. Extract `LightnersLivePlus-Switch.zip`. It already has the right structure:
   ```
   switch/
   └── LightnersLivePlus/
       ├── LightnersLivePlus.nro
       └── args.txt
   ```
2. From the game folder you downloaded, copy **`Deltarune Lightners Live Plus.pck`** into `switch/LightnersLivePlus/`.
3. **Rename** that file to **`LightnersLivePlus.pck`** (it must have the same name as the `.nro`).
4. Also copy the game's **`Custom Maps`** and **`Custom Skins`** folders into `switch/LightnersLivePlus/`. Without `Custom Maps`, the café PC throws an error.

In the end it looks like this:
```
switch/
└── LightnersLivePlus/
    ├── LightnersLivePlus.nro
    ├── LightnersLivePlus.pck          <- the game, renamed
    ├── args.txt
    ├── Custom Maps/
    └── Custom Skins/
```

### 3. Copy to the SD card

Copy the `switch` folder to the **root** of the SD card. If Windows asks, merge it with the existing `switch` folder.

### 4. Launch the game

Open the Homebrew Menu **in title-override mode**: hold **R** while opening any installed game. Then pick **Lightners Live Plus**.

> [!WARNING]
> **Don't launch it from the Album.** Homebrew has little memory there and the game won't run.

The **first launch takes a while** (about a minute of black screen after the Godot logo). The port builds the Switch tweaks from your game (the `LightnersLivePlus.switch.pck` file that shows up in the folder) and compiles the shaders. Later launches are much faster.

---

<a id="updating-the-game"></a>
## Updating the game

If the Switch is online, the port tells you at launch when a new version is out. A message shows at the top of the screen for a few seconds, with the new version, the installed version and where to download it. It reads the game's itch.io devlog feed and sends none of your data. Offline, or if itch.io doesn't answer, nothing shows and the game runs normally. To turn the notice off, remove the `#` from the `# --llp-no-update-check` line in `args.txt`.

When EzioEagle releases a new version:
1. Download the new version from itch.io.
2. On the SD card, replace `LightnersLivePlus.pck` with the new `.pck` (renamed the same way).
3. Optionally, update the `Custom Maps` and `Custom Skins` folders too.

That's it. On the next launch, the port notices the game changed and rebuilds the Switch tweaks, keeping the **Switch button prompts**. Charts changed by the update are hashed once on the console, so that first launch takes a bit longer. Your saves and high scores stay in the `data` folder.

If an update changes the game's code too much, the port skips only the speed tweaks (the game loads slower), but the Switch prompts stay. If that happens, please open an issue.

---

## Home screen shortcut (forwarder)

A *forwarder* is an icon on the Switch home screen that opens the `.nro` directly, without going through the Homebrew Menu. Since it runs like a regular game, it also gets full memory.

> [!CAUTION]
> Installing forwarders (NSP) requires **sigpatches** and can get your console **banned** if it goes online on sysNAND. It's recommended to use it only on **emuMMC** with 90DNS or Incognito enabled. Do it at your own risk.

**On PC, with [NTON](https://pypi.org/project/nton/):**
1. Install Python and run: `pip install nton`
2. Build the forwarder pointing to the `.nro` (use the `.nro` path on your PC, in a copy of the folder with the same structure as the SD card):
   ```
   nton build "D:/switch/LightnersLivePlus/LightnersLivePlus.nro"
   ```
   Follow the [NTON documentation](https://pypi.org/project/nton/) for the name, icon and keys (`prod.keys`, dumped from **your** console with Lockpick_RCM).
3. Copy the generated `.nsp` to the SD card and install it with your NSP installer (DBI, Goldleaf, etc.).

**On the Switch itself, with [switch-nsp-forwarder](https://gamebrew.org/wiki/Switch-NSP-Forwarder):** a homebrew app that builds the forwarder on the console. Open it, choose `sdmc:/switch/LightnersLivePlus/LightnersLivePlus.nro` and install the generated NSP.

> [!NOTE]
> The forwarder points to the exact path of the `.nro` on the SD card. If you move or rename the folder, build the forwarder again.

---

## Controls

Buttons follow the **position** of the Xbox layout the game uses, and the on-screen prompts show the Switch letter. Confirm is the bottom button, which is **B** on the Switch.

| Action | Button |
|---|---|
| Confirm | **B** |
| Cancel / run | **A** |
| 8-bit mode / menu | **Y** |
| Quit / delete save | **X** |
| Switch tabs | **L / R** |
| Pause | **+** |
| Move | D-pad or left stick |

---

## Mods (custom maps and skins)

Copy each map (a folder with `.mid`, `.ogg`/`.mp3`, `.png` and `.txt`) into `Custom Maps/` and each skin (a folder with the PNGs and `Settings.txt`) into `Custom Skins/`, inside `sdmc:/switch/LightnersLivePlus/`.

- Maps show up on the café **PC**, and skins in the **closet**.
- For the game to see new mods, close it and open it again.
- On the first launch after adding a map, the game computes its "hash", which makes that launch a bit slower. The result is saved to `data/switch_custom_hash_cache.json`, so later launches are fast. The hashes are the same as on PC, so high scores stay compatible.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| Long black screen on the first launch | That's normal (shaders). Wait about 2 minutes. |
| Error or crash on launch | Check that the `.pck` was renamed to `LightnersLivePlus.pck` and sits in the same folder as the `.nro`. Launch in title-override mode, not from the Album. |
| Xbox prompts | Check that `LightnersLivePlus.switch.pck` was created in the folder. If not, delete `LightnersLivePlus.switch.md5` and launch the game again. If it persists, use the DEBUG build and open an issue with `godot_log.txt`. |
| Error on the café PC | The `Custom Maps` folder is missing. |
| I want an error log | Use `LightnersLivePlus-Switch-DEBUG.zip` from the release. It writes `godot_log.txt` to the game folder. |

---

## How the port works

- **Engine:** the game is made in Godot 4.6. The Switch executable is the [godot-platform-switch](https://github.com/bavvtm/godot-platform-switch) runtime (Godot 4.7.2 for libnx, with video through Mesa/GLES3), which loads the original `.pck` unchanged.
- **MIDI:** the game relies on the native [godot-midi](https://github.com/nlaha/godot-midi) plugin, which is a DLL on PC. It was compiled as a static ARM64 library with [godot-static-switch](https://github.com/bavvtm/godot-static-switch) and embedded in the `.nro`, registered as `libgodot://godot_midi.switch.arm64`.
- **Runtime tweaks** (`build/patch_runtime.py`):
  - built with `-O2`;
  - CPU boost mode (1785 MHz) while loading;
  - `build/runtime/llp_port.cpp`: builds `LightnersLivePlus.switch.pck` **on the console itself**, from the user's `.pck`, and mounts it on top of the game. It is rebuilt automatically whenever the `.pck` changes (game update).
- **The `.switch.pck`** contains:
  - Switch button prompts, redrawn from the game's own Xbox pixel art;
  - small patches to `GlobalVariables.gd` and `menu.gd`. Since the game's code is obfuscated and names may change between versions, the patch sites are found with regular expressions (`build/port_patches.py`);
  - a table with the chart hashes, computed on PC with the game's own function, so the Switch doesn't read 30 MB of MIDI when opening the menu. Each hash is only used if the chart's MD5 matches V1.7.1.2; new or changed charts are hashed once on the console and cached on the SD card;
  - a cache for custom map hashes, also saved to the SD card;
  - `update_check.gd` (`build/runtime/update_check.gd`), registered as an autoload: compares the version stored in the game's scripts with the latest devlog post and shows the notice.
- No game files ship in the release: everything is generated from the user's own copy.
- The [`build/`](build) folder has every script used. See [`build/README.md`](build/README.md).

---

## Credits

**Deltarune: Lightners Live Plus**, as listed in the game's own credits:
- **[EzioEagle](https://ezioeagle.itch.io)**: created the game and the covers used as alternate music.
- **Lateasusual**: an asset, coding advice and testing.
- Two of EzioEagle's friends, who tested the game.
- **SpriterMike**: most of the sprites for the Cooking, Dark World, Mafia, Shootout and Suziezilla skins.
- **_imbit**: recreations of the "fun gang" sprites.
- **orodelta** and **rvpine**: recreations of the stage sprites.
- **Toby Fox and the DELTARUNE team**: created DELTARUNE (the original music and characters are theirs).
- **Godot Foundation and Godot's contributors**: the engine.
- **Godot Midi Plugin**: MIDI file parsing.

**Switch port:**
- **[Bavv (bavvtm)](https://github.com/bavvtm)**: the [godot-platform-switch](https://github.com/bavvtm/godot-platform-switch) runtime and [godot-static-switch](https://github.com/bavvtm/godot-static-switch), the foundation of this whole port.
  - Who in turn credits **[Stary2001](https://github.com/Stary2001/godot)** (Godot 3.5 libnx port), **[danfromtico](https://github.com/danfromtico/mesa-switch)** (Mesa NVK for Switch) and **[DemoxDev](https://github.com/DemoxDev/godot-switch-template)** (documentation and POSIX shims).
- **[Nathan Laha (nlaha)](https://github.com/nlaha/godot-midi)**: the godot-midi plugin.
- **[devkitPro](https://devkitpro.org)** and **[switchbrew](https://github.com/switchbrew/libnx)**: devkitA64, libnx and the homebrew tools.
- **[DanyBOMB](https://github.com/DanyBOMB/Godot4.6.3Project2nro)**: Godot4.6.3Project2nro, which led to the runtime used here.
- **[WolffsRoom](https://github.com/WolffsRoom/DeltaruneLightnersVita)**: the PS Vita port, which inspired this one.

Licenses for all third-party code are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). This port's own code (scripts in `build/`) is MIT ([LICENSE](LICENSE)).
