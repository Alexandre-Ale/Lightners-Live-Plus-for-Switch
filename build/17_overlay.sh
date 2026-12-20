set -e
B="/mnt/d/Documentos_Estudos/códigos/Protótipos/Lightners Live Plus for Switch/switch/build-scripts"
G="/mnt/d/Documentos_Estudos/códigos/Protótipos/Lightners Live Plus for Switch/Deltarune Lightners Live Plus.pck"
cp /work/hashgen/hash_cache.json "$B/hash_cache.json"
mkdir -p /work/overlay
python3 "$B/build_overlay.py" "$G" "$B/hash_cache.json" /work/overlay LightnersLivePlus /mnt/c/Users/aalen/AppData/Local/Temp/claude/s/561335844030/scratchpad/prompts/switch_sheet.png
ls -la /work/overlay; cat /work/overlay/LightnersLivePlus.switch.md5
