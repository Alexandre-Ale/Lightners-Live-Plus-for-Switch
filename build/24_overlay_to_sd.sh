set -e
SW="/mnt/d/Documentos_Estudos/códigos/Protótipos/Lightners Live Plus for Switch/switch"
B="$SW/build-scripts"
G="/mnt/d/Documentos_Estudos/códigos/Protótipos/Lightners Live Plus for Switch/Deltarune Lightners Live Plus.pck"
python3 "$B/build_overlay.py" "$G" "$B/hash_cache.json" /work/overlay LightnersLivePlus
for d in "$SW/LightnersLivePlus" "$SW/DIAGNOSTICO/LightnersLivePlus"; do cp /work/overlay/LightnersLivePlus.switch.pck /work/overlay/LightnersLivePlus.switch.md5 "$d/"; done
ls -la "$SW/LightnersLivePlus"
