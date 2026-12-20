#!/bin/bash
# Run after devkitPro pacman is installed in Ubuntu.
set -ex
S=/mnt/c/Users/aalen/AppData/Local/Temp/claude/s/561335844030/scratchpad/wsl
cd /work/godot-platform-switch
bash ./setup.sh
source ./config
source "$HOME/.cargo/env" || true
# static godot-midi
rm -rf /work/godot-static-switch/godot-midi
cp -r "$S/godot-midi-pkg" /work/godot-static-switch/godot-midi
sed -i 's/\r$//' /work/godot-static-switch/godot-midi/*
(cd /work/godot-static-switch && python3 -m SCons pkg=godot-midi -j"$(nproc)")
sed -i "s|^STATIC_EXT_DIR=.*|STATIC_EXT_DIR=\"/work/godot-static-switch/build/godot_midi\"|" ./config
# mesa + godot runtime (release)
./build.sh mesa
./build.sh godot release
ls -la build/
echo BUILD_DONE
