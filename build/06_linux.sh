set -ex
export DEBIAN_FRONTEND=noninteractive
apt-get update >/dev/null && apt-get install -y libx11-dev libxcursor-dev libxinerama-dev libgl1-mesa-dev libglu1-mesa-dev libasound2-dev libpulse-dev libudev-dev libxi-dev libxrandr-dev libwayland-dev pulseaudio-utils mesa-utils >/dev/null
cd /work/godot-platform-switch/build/godot
python3 -m SCons platform=linuxbsd target=template_debug arch=x86_64 vulkan=no opengl3=yes wayland=no object_dir=build/obj_linux -j$(nproc) > /root/linux_build.log 2>&1
ls -la bin/
# godot-midi linux .so
cd /work/godot-midi
python3 -m SCons platform=linux target=template_debug -j$(nproc) > /root/midi_linux.log 2>&1
find . -name "*.so" -newer /root/linux_build.log
echo LINUX_DONE
