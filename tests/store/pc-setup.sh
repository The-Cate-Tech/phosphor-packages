#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Dennis Godowsky
#
# Makes a throwaway container or virtual machine "a PC with the Phosphor repository", from a
# test copy made by make-test-repo.py: serves the copy, installs the same .repo file and key
# the phosphor-repo package installs (only the address differs), and, where there is no
# systemd, starts the system services the software managers talk to. Run as root.
#
#   pc-setup.sh COPY [PORT]
#
# NEVER on a real PC: it replaces /etc/yum.repos.d/phosphor.repo and the repository's key.
set -e
COPY="${1:?usage: pc-setup.sh COPY [PORT]}"; PORT="${2:-8765}"
[ "$(id -u)" = 0 ] || { echo "as root, in a throwaway container or virtual machine"; exit 2; }
[ -f "$COPY/docs/rpm/repodata/repomd.xml.asc" ] || { echo "$COPY holds no test copy; run make-test-repo.py first"; exit 2; }
if ! [ -s /run/phosphor-test-http.pid ] || ! kill -0 "$(cat /run/phosphor-test-http.pid)" 2>/dev/null; then
    nohup python3 -m http.server "$PORT" --bind 127.0.0.1 -d "$COPY/docs" >/tmp/store-http.log 2>&1 &
    echo $! > /run/phosphor-test-http.pid
fi
cat > /etc/yum.repos.d/phosphor.repo <<EOR
[phosphor]
name=Phosphor apps (Cate-Tech)
baseurl=http://127.0.0.1:$PORT/rpm
enabled=1
gpgcheck=1
repo_gpgcheck=1
gpgkey=file:///etc/pki/rpm-gpg/RPM-GPG-KEY-phosphor
metadata_expire=6h
skip_if_unavailable=1
enabled_metadata=1
EOR
cp "$COPY/docs/RPM-GPG-KEY-phosphor" /etc/pki/rpm-gpg/RPM-GPG-KEY-phosphor
id tester >/dev/null 2>&1 || useradd -m tester
if [ -d /run/systemd/system ]; then
    echo "systemd is running here, so the system services start by themselves"
    exit 0
fi
[ -s /etc/machine-id ] || dbus-uuidgen --ensure=/etc/machine-id
mkdir -p /run/dbus
pgrep -x dbus-daemon >/dev/null || dbus-daemon --system --fork 2>/dev/null
sleep 1
pgrep -x polkitd >/dev/null || { nohup /usr/lib/polkit-1/polkitd --no-debug >/tmp/store-polkit.log 2>&1 & }
sleep 1
# The services fetch the other repositories too; a test network's proxy comes from this environment.
if [ -x /usr/bin/dnf5daemon-server ]; then
    pgrep -f dnf5daemon-server >/dev/null || { nohup env no_proxy=localhost,127.0.0.1 /usr/bin/dnf5daemon-server >/tmp/store-dnf5daemon.log 2>&1 & }
fi
pgrep -x packagekitd >/dev/null || { nohup env no_proxy=localhost,127.0.0.1 /usr/libexec/packagekitd >/tmp/store-packagekit.log 2>&1 & }
sleep 3
pgrep -a 'dbus-daemon|polkitd|packagekitd|dnf5daemon' | cut -c1-100
