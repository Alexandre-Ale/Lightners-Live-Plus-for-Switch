set -e
B="/mnt/d/Documentos_Estudos/códigos/Protótipos/Lightners Live Plus for Switch/switch/build-scripts"
G="/mnt/d/Documentos_Estudos/códigos/Protótipos/Lightners Live Plus for Switch/Deltarune Lightners Live Plus.pck"
mkdir -p /work/hashgen && cd /work/hashgen
cp /work/run/game.x86_64 hashgen.x86_64
cp /work/run/libgodotmidi.linux.template_debug.x86_64.so .
python3 "$B/make_hashgen_pck.py" "$G" hashgen.pck /work/hashgen/hash_cache.json
export GODOT_SILENCE_ROOT_WARNING=1
timeout 300 ./hashgen.x86_64 --headless 2>&1 | grep -E "HASHES|ERROR|SCRIPT" | head
python3 -c "import json;d=json.load(open('/work/hashgen/hash_cache.json'));print(len(d));print(list(d.items())[:2])"
