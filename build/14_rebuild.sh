set -e
cd /work/godot-platform-switch
B="/mnt/d/Documentos_Estudos/códigos/Protótipos/Lightners Live Plus for Switch/switch/build-scripts"
GAME="/mnt/d/Documentos_Estudos/códigos/Protótipos/Lightners Live Plus for Switch/Deltarune Lightners Live Plus.pck"
git checkout -- platform-overlay
python3 "$B/gen_port_data.py" "$GAME" "$B/hash_cache.json" "$B/runtime/llp_port_data.gen.h"
python3 "$B/patch_runtime.py" /work/godot-platform-switch
./build.sh godot release > /root/r6_rel.log 2>&1 || { grep -n "error" /root/r6_rel.log | head -20; tail -20 /root/r6_rel.log; exit 1; }
echo RELEASE_OK
./build.sh godot debug > /root/r6_dbg.log 2>&1 || { grep -n "error" /root/r6_dbg.log | head -20; exit 1; }
echo DEBUG_OK
grep -c "Switch port\] Charts" build/godot/bin/godot.switch.template_release.arm64
