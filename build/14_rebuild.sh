set -e
cd /work/godot-platform-switch
python3 "/mnt/d/Documentos_Estudos/códigos/Protótipos/Lightners Live Plus for Switch/switch/build-scripts/patch_runtime.py" /work/godot-platform-switch
./build.sh godot release > /root/r3_rel.log 2>&1 || { grep -n "error" /root/r3_rel.log | head -20; tail -20 /root/r3_rel.log; exit 1; }
echo RELEASE_OK
./build.sh godot debug > /root/r3_dbg.log 2>&1 || { grep -n "error" /root/r3_dbg.log | head -20; exit 1; }
echo DEBUG_OK
