set -e
# Packages the release and debug .nro (run after 14_rebuild.sh).
T=/mnt/c/Users/aalen/AppData/Local/Temp/claude/s/561335844030/scratchpad
SW="/mnt/d/Documentos_Estudos/códigos/Protótipos/Lightners Live Plus for Switch/switch"
D=/opt/devkitpro/tools/bin
B=/work/godot-platform-switch/build/godot/bin
$D/elf2nro $B/godot.switch.template_release.arm64 /work/nro/LightnersLivePlus.nro --icon=$T/icon/icon256.jpg --nacp=/work/nro/game.nacp --romfsdir=/work/nro/romfs >/dev/null
$D/elf2nro $B/godot.switch.template_debug.arm64 /work/nro/LightnersLivePlus_dbg.nro --icon=$T/icon/icon256.jpg --nacp=/work/nro/game_dbg.nacp --romfsdir=/work/nro/romfs >/dev/null
cp /work/nro/LightnersLivePlus.nro "$SW/LightnersLivePlus/"
cp /work/nro/LightnersLivePlus_dbg.nro "$SW/DIAGNOSTICO/LightnersLivePlus/LightnersLivePlus.nro"
ls -la "$SW/LightnersLivePlus" "$SW/DIAGNOSTICO/LightnersLivePlus"
