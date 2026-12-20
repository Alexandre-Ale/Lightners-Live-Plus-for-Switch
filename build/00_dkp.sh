#!/bin/bash
set -ex
G="/mnt/d/Documentos_Estudos/códigos/Protótipos/Lightners Live Plus for Switch"
mkdir -p /usr/share/keyring
cp "$G/devkitpro-pub.gpg" /usr/share/keyring/devkitpro-pub.gpg
cp "$G/install-devkitpro-pacman" /tmp/idp && sed -i 's/\r$//' /tmp/idp
export DEBIAN_FRONTEND=noninteractive
sed -i 's/apt-get install /apt-get install -y /' /tmp/idp
bash /tmp/idp
ln -sf /opt/devkitpro/pacman/bin/pacman /usr/local/bin/dkp-pacman 2>/dev/null || true
command -v dkp-pacman
echo DKP_OK
