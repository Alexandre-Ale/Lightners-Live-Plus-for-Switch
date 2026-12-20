# Scripts de build

Estes são os scripts usados para gerar a release, exatamente como foram rodados: num Ubuntu 24.04 (WSL), como root, com o código em `/work`. Os caminhos `/mnt/d/...` e `/mnt/c/...` apontam para a máquina original; ajuste-os para a sua.

## Ordem

| Script | O que faz |
|---|---|
| `00_dkp.sh` | Instala o devkitPro pacman no Ubuntu (usa o instalador e a chave baixados de apt.devkitpro.org). |
| `02_build.sh` | Roda o `setup.sh` do godot-platform-switch, compila o godot-midi estático (pacote em `godot-midi-pkg/`) e depois o Mesa e o runtime. |
| `14_rebuild.sh` | Aplica `patch_runtime.py` e recompila o runtime (release e debug). |
| `06_linux.sh` | Compila o Godot e o godot-midi para Linux (usados só para gerar a tabela de hashes e testar). |
| `16_hash.sh` | Gera `hash_cache.json` rodando a função de hash do próprio jogo sobre todos os charts (`make_hashgen_pck.py`). |
| `17_overlay.sh` / `24_overlay_to_sd.sh` | Gera o `LightnersLivePlus.switch.pck` e o `.switch.md5` com `build_overlay.py`. |
| `04_icon.py` | Monta o ícone de 256x256 a partir da logo do jogo. |
| `08_debug.sh` / `05_nro.sh` / `20_pack.sh` | Empacotam os `.nro` (release e debug) com `elf2nro`. |

## Repositórios usados

- https://github.com/bavvtm/godot-platform-switch (runtime Godot 4.7.2 para Switch)
- https://github.com/bavvtm/godot-static-switch (empacota GDExtensions como bibliotecas estáticas)
- https://github.com/nlaha/godot-midi (clone recursivo, com o godot-cpp)

## Arquivos

- `patch_runtime.py`: modificações no runtime (`-O2`, turbo de CPU nos carregamentos, carregamento do `.switch.pck`). Idempotente.
- `godot-midi-pkg/`: pacote do godot-static-switch para o godot-midi. O caminho registrado é `libgodot://godot_midi.switch.arm64` (o Godot 4.7 exige `libgodot://` para extensões estáticas).
- `build_overlay.py`: gera o `.switch.pck` a partir do `.pck` do jogo. Faz pequenos patches em `GlobalVariables.gd` e `menu.gd`, adiciona `hash_cache.json` e os ícones do Switch (`make_switch_prompts.py`).
- `pcktool.py`: leitor/gravador mínimo de arquivos PCK do Godot 4.
- `hash_cache.json`: hashes dos 167 charts da V1.7.1.2.

Se o jogo for atualizado, é preciso regerar `hash_cache.json` e o `.switch.pck` (`16_hash.sh` e depois `17_overlay.sh`). Os patches de `build_overlay.py` falham de forma explícita se o código do jogo mudar.
