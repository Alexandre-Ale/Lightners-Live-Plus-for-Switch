set -ex
cd /work/godot-platform-switch
./build.sh godot debug > /root/debug_build.log 2>&1 || { tail -30 /root/debug_build.log; exit 1; }
T=/mnt/c/Users/aalen/AppData/Local/Temp/claude/s/561335844030/scratchpad
OUT="/mnt/d/Documentos_Estudos/códigos/Protótipos/Lightners Live Plus for Switch/switch/DIAGNOSTICO/LightnersLivePlus"
mkdir -p "$OUT"
D=/opt/devkitpro/tools/bin
$D/nacptool --create "Lightners Live Plus (debug)" "EzioEagle (port Switch homebrew)" "1.0-debug" /work/nro/game_dbg.nacp
$D/elf2nro build/godot/bin/godot.switch.template_debug.arm64 /work/nro/LightnersLivePlus_dbg.nro --icon=$T/icon/icon256.jpg --nacp=/work/nro/game_dbg.nacp --romfsdir=/work/nro/romfs
cp /work/nro/LightnersLivePlus_dbg.nro "$OUT/LightnersLivePlus.nro"
ls -la "$OUT"
