# Scripts de build

**🇧🇷 Português** · [🇺🇸 English](#english)

Estes são os scripts usados para gerar a release, exatamente como foram rodados: num Ubuntu 24.04 (WSL), como root, com o código em `/work`. Os caminhos `/mnt/d/...` e `/mnt/c/...` apontam para a máquina original; ajuste-os para a sua.

## Ordem

| Script | O que faz |
|---|---|
| `00_dkp.sh` | Instala o devkitPro pacman no Ubuntu (usa o instalador e a chave baixados de apt.devkitpro.org). |
| `02_build.sh` | Roda o `setup.sh` do godot-platform-switch, compila o godot-midi estático (pacote em `godot-midi-pkg/`) e depois o Mesa e o runtime. |
| `06_linux.sh` | Compila o Godot e o godot-midi para Linux (usados só para gerar a tabela de hashes e testar). |
| `16_hash.sh` | Gera `hash_cache.json` rodando a função de hash do próprio jogo sobre todos os charts (`make_hashgen_pck.py`). Opcional: a tabela já está aqui. |
| `14_rebuild.sh` | Gera `runtime/llp_port_data.gen.h` (`gen_port_data.py`), aplica `patch_runtime.py` e compila o runtime (release e debug). |
| `04_icon.py` | Monta o ícone de 256x256 a partir da logo do jogo. |
| `08_debug.sh` / `20_pack.sh` | Empacotam os `.nro` (release e debug) com `elf2nro`. |

## Repositórios usados

- https://github.com/bavvtm/godot-platform-switch (runtime Godot 4.7.2 para Switch)
- https://github.com/bavvtm/godot-static-switch (empacota GDExtensions como bibliotecas estáticas)
- https://github.com/nlaha/godot-midi (clone recursivo, com o godot-cpp)

## Arquivos

- `patch_runtime.py`: modificações no runtime: `-O2`, turbo de CPU nos carregamentos e o `llp_port.cpp`. Roda sobre um checkout limpo.
- `runtime/llp_port.cpp`: roda no console depois do `Main::setup2()`. Se o `.pck` do usuário mudou, monta o `LightnersLivePlus.switch.pck` a partir dele (ícones do Switch, patches de script e tabela de hashes) e o carrega por cima do jogo.
- `runtime/update_check.gd`: autoload que avisa quando sai uma versão nova do jogo (lê o feed do devlog no itch.io). Embutido no runtime pelo `gen_port_data.py`.
- `port_patches.py`: os patches de `GlobalVariables.gd` e `menu.gd`, como expressões regulares que capturam os nomes ofuscados.
- `gen_port_data.py`: junta os patches e a tabela de hashes (com o MD5 de cada chart) em `runtime/llp_port_data.gen.h`.
- `godot-midi-pkg/`: pacote do godot-static-switch para o godot-midi. O caminho registrado é `libgodot://godot_midi.switch.arm64` (o Godot 4.7 exige `libgodot://` para extensões estáticas).
- `pcktool.py`: leitor/gravador mínimo de arquivos PCK do Godot 4.
- `hash_cache.json`: hashes dos 167 charts da V1.7.1.2.

Atualizações do jogo não exigem recompilar: o console refaz o `.switch.pck` sozinho. Só é preciso mexer aqui se uma atualização mudar o código a ponto de os padrões de `port_patches.py` não baterem mais.

---

<a id="english"></a>

# Build scripts (English)

These are the scripts used to produce the release, exactly as they were run: on Ubuntu 24.04 (WSL), as root, with the code in `/work`. The `/mnt/d/...` and `/mnt/c/...` paths point to the original machine; adjust them to yours.

## Order

| Script | What it does |
|---|---|
| `00_dkp.sh` | Installs devkitPro pacman on Ubuntu (uses the installer and key downloaded from apt.devkitpro.org). |
| `02_build.sh` | Runs godot-platform-switch's `setup.sh`, builds the static godot-midi (package in `godot-midi-pkg/`), then Mesa and the runtime. |
| `06_linux.sh` | Builds Godot and godot-midi for Linux (used only to generate the hash table and for testing). |
| `16_hash.sh` | Generates `hash_cache.json` by running the game's own hash function over every chart (`make_hashgen_pck.py`). Optional: the table is already here. |
| `14_rebuild.sh` | Generates `runtime/llp_port_data.gen.h` (`gen_port_data.py`), applies `patch_runtime.py` and builds the runtime (release and debug). |
| `04_icon.py` | Builds the 256x256 icon from the game logo. |
| `08_debug.sh` / `20_pack.sh` | Package the `.nro` files (release and debug) with `elf2nro`. |

## Repositories used

- https://github.com/bavvtm/godot-platform-switch (Godot 4.7.2 runtime for Switch)
- https://github.com/bavvtm/godot-static-switch (packages GDExtensions as static libraries)
- https://github.com/nlaha/godot-midi (recursive clone, with godot-cpp)

## Files

- `patch_runtime.py`: runtime changes: `-O2`, CPU boost while loading, and `llp_port.cpp`. Runs on a clean checkout.
- `runtime/llp_port.cpp`: runs on the console after `Main::setup2()`. If the user's `.pck` changed, it builds `LightnersLivePlus.switch.pck` from it (Switch prompts, script patches and hash table) and mounts it on top of the game.
- `runtime/update_check.gd`: autoload that tells the player when a new game version is out (reads the itch.io devlog feed). Embedded in the runtime by `gen_port_data.py`.
- `port_patches.py`: the `GlobalVariables.gd` and `menu.gd` patches, as regular expressions that capture the obfuscated names.
- `gen_port_data.py`: bundles the patches and the hash table (with each chart's MD5) into `runtime/llp_port_data.gen.h`.
- `godot-midi-pkg/`: godot-static-switch package for godot-midi. The registered path is `libgodot://godot_midi.switch.arm64` (Godot 4.7 requires `libgodot://` for static extensions).
- `pcktool.py`: minimal reader/writer for Godot 4 PCK files.
- `hash_cache.json`: hashes of the 167 charts in V1.7.1.2.

Game updates don't require rebuilding: the console rebuilds the `.switch.pck` by itself. Changes here are only needed if an update changes the code so much that the `port_patches.py` patterns no longer match.
