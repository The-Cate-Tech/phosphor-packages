#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Dennis Godowsky
#
# Runs a program on a virtual display and takes a picture of the screen after a while.
# For looking at a software manager's window on a machine without a screen.
#
#   shot.sh OUT.png SECONDS COMMAND...        as an ordinary user
#
# Needs xwayland-run, mutter and ImageMagick. (Rocky and RHEL 10 have no Xvfb; xwfb-run is
# its replacement.) What the program printed is in OUT.png.log, the display's in OUT.png.xerr.
out="${1:?usage: shot.sh OUT.png SECONDS COMMAND...}"; wait="${2:?seconds}"; shift 2
export GDK_BACKEND=x11 GSK_RENDERER=cairo QT_QPA_PLATFORM=xcb QT_QUICK_BACKEND=software LIBGL_ALWAYS_SOFTWARE=1
# Without a desktop's portal service, GTK on Fedora waits half a minute for each portal.
export GDK_DEBUG="${GDK_DEBUG:-no-portals}"
export XDG_RUNTIME_DIR="/tmp/run-$(id -u)"; mkdir -p -m 700 "$XDG_RUNTIME_DIR"
# pkcon and the stores try to hand a proxy from the environment to PackageKit, which refuses it without a login session.
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY WAYLAND_DISPLAY
inner="$(mktemp)"
cat > "$inner" <<EOS
#!/bin/bash
"\$@" >"$out.log" 2>&1 &
app=\$!
sleep $wait
import -window root "$out"
kill \$app 2>/dev/null; sleep 1; kill -9 \$app 2>/dev/null
exit 0
EOS
chmod +x "$inner"
# xwfb-run wants each word of the display's options on its own, with the dash escaped.
dbus-run-session -- xwfb-run -c mutter -e "$out.xerr" -s "\\-geometry" -s 1280x900 -- "$inner" "$@" >/dev/null 2>&1
rm -f "$inner"
[ -s "$out" ] && echo "picture: $out"
