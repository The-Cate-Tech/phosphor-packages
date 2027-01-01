# SPDX-License-Identifier: GPL-3.0-or-later
%global appid io.github.the_cate_tech.Pt

Name:           phosphor-terminal
Version:        0.2.2
Release:        1%{?dist}
Summary:        Phosphor Terminal (Pt): run commands and containers

# Pt, Ptyxis and the icon: GPL-3.0-or-later. AppStream metadata: CC0-1.0.
License:        GPL-3.0-or-later AND CC0-1.0
URL:            https://github.com/The-Cate-Tech/pt
Source0:        %{url}/releases/download/v%{version}/pt-term-%{version}.tar.xz

BuildRequires:  gcc
BuildRequires:  meson >= 1.0
BuildRequires:  gettext
BuildRequires:  desktop-file-utils
BuildRequires:  appstream
BuildRequires:  libappstream-glib
BuildRequires:  pkgconfig(gtk4) >= 4.14
BuildRequires:  pkgconfig(libadwaita-1) >= 1.6
BuildRequires:  pkgconfig(vte-2.91-gtk4) >= 0.78
BuildRequires:  pkgconfig(json-glib-1.0)
BuildRequires:  pkgconfig(gio-unix-2.0)
BuildRequires:  pkgconfig(libportal-gtk4)

Requires:       hicolor-icon-theme
Requires:       dbus-common


%description
Phosphor Terminal, Pt for short, is a terminal for Linux with first-class
support for containers and the look of the Phosphor suite. It shows risky text
before it is pasted, can cover passwords and tokens while you share your
screen, and can show how busy your GPU is. It has no network code: no
telemetry, no update checks.

Pt is by Dennis Godowsky, a.k.a. Cate-Tech, and is based on Ptyxis by
Christian Hergert. The two can be installed side by side.

%prep
%autosetup -p1 -n pt-term-%{version}

%build
%meson
%meson_build

%install
%meson_install
%find_lang pt-term

%check
%meson_test

%files -f pt-term.lang
%license COPYING LICENSING.md TRADEMARKS.md
%doc README.md CHANGELOG.md
%{_bindir}/pt-term
%{_libexecdir}/pt-term-agent
%{_datadir}/applications/%{appid}.desktop
%{_datadir}/dbus-1/services/%{appid}.service
%{_datadir}/glib-2.0/schemas/%{appid}.gschema.xml
%{_datadir}/icons/hicolor/*/apps/%{appid}*
%{_datadir}/metainfo/%{appid}.metainfo.xml
%{_mandir}/man1/pt-term.1*

%changelog
* Wed Dec 23 2026 Dennis Godowsky <328848235+The-Cate-Tech@users.noreply.github.com> - 0.2.2-1
- Rename Tab: double click, Ctrl+Shift+R or the right-click menu.

* Wed Dec 23 2026 Dennis Godowsky <328848235+The-Cate-Tech@users.noreply.github.com> - 0.2.1-1
- Package renamed from pt-term to phosphor-terminal, so that it is listed with
  the other Phosphor apps. The command is still pt-term.

* Wed Dec 23 2026 Dennis Godowsky <328848235+The-Cate-Tech@users.noreply.github.com> - 0.2.0-1
- First packaged version. See CHANGELOG.md.
