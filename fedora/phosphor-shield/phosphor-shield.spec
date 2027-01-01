# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Dennis Walter Godowsky
#
# For Fedora and COPR: built from the release's source against Fedora's own crates,
# nothing vendored. The RPM for RHEL 10 has its own spec, in the app's repository.
%bcond check 1
%global app_id io.github.the_cate_tech.PhosphorShield
# The window's libraries are recommended, not required (D19): on a server without a
# desktop, or with a broken one, the terminal program must still install and run.
%global __requires_exclude_from ^%{_libexecdir}/phosphor-shield-window$

Name:           phosphor-shield
Version:        0.1.0
Release:        1%{?dist}
Summary:        Checks how safe a PC is and says what to do about it
# The app is GPL-3.0-or-later; the rest is what %%{cargo_license_summary} lists for the
# crates linked into it. LICENSE.dependencies has them one by one.
License:        GPL-3.0-or-later AND ((MIT OR Apache-2.0) AND Unicode-DFS-2016) AND MIT AND (MIT OR Apache-2.0) AND (Unlicense OR MIT)
URL:            https://github.com/The-Cate-Tech/phosphor-shield
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildRequires:  cargo-rpm-macros >= 26
BuildRequires:  make
BuildRequires:  pkgconfig(gtk4) >= 4.14
BuildRequires:  pkgconfig(libadwaita-1) >= 1.5
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib

Requires:       hicolor-icon-theme
Requires:       systemd
Requires:       polkit
Requires:       util-linux
Requires:       iproute
Requires:       procps-ng
# getenforce, setenforce
Requires:       libselinux-utils
Requires:       crypto-policies-scripts
Requires:       dnf
# dnf config-manager, to switch a source off
Requires:       dnf-plugins-core
Recommends:     mokutil
# Not pulled in: they'd start by themselves, and fwupd fetches from the internet (D24).
Suggests:       firewalld
Suggests:       fwupd
Recommends:     gtk4 >= 4.14
Recommends:     libadwaita >= 1.5
# GTK stops at start without it and doesn't ask for it.
Recommends:     libglvnd-gles

%description
Looks for missing security updates, known holes, open doors in the firewall,
services nobody uses, weak settings and signs of tampering, and says in plain
English what to do about each. Safe fixes show their commands first and most
can be taken back. Steps that can do real damage come with a warning and are
never run. Has a window and a terminal mode that works over SSH. No telemetry,
and a scan makes no network connection.

%prep
%autosetup -p1
rm -f Cargo.lock
%cargo_prep

%generate_buildrequires
%cargo_generate_buildrequires -t

%build
%cargo_build -- --workspace
%{cargo_license_summary}
%{cargo_license} > LICENSE.dependencies

%install
%make_install PREFIX=%{_prefix}
install -dm755 %{buildroot}%{_sharedstatedir}/phosphor-shield

%check
%if %{with check}
%cargo_test -- --workspace
%endif
%{buildroot}%{_bindir}/phosphor-shield --selftest
desktop-file-validate %{buildroot}%{_datadir}/applications/%{app_id}.desktop
appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/%{app_id}.metainfo.xml

%files
%license LICENSE LICENSE.dependencies THIRD-PARTY.md TRADEMARKS.md
%doc docs/CONNECTOR.md docs/WEEKLY.md README.md CHANGELOG.md DECISIONS.md PRIVACY.md SECURITY.md
%{_bindir}/phosphor-shield
%{_libexecdir}/phosphor-shield-window
%{_libexecdir}/phosphor-shield-helper
%{_datadir}/polkit-1/actions/%{app_id}.policy
%{_datadir}/applications/%{app_id}.desktop
%{_metainfodir}/%{app_id}.metainfo.xml
# Tells Phosphor Local AI that Shield is here. The folder is shared by all Phosphor apps.
%dir %{_datadir}/phosphor
%dir %{_datadir}/phosphor/tools
%{_datadir}/phosphor/tools/phosphor-shield.json
%{_mandir}/man1/phosphor-shield.1*
%{_datadir}/icons/hicolor/*/apps/%{app_id}.*
%dir %{_sharedstatedir}/phosphor-shield

%changelog
* Fri Jan 01 2027 Dennis Walter Godowsky <328848235+The-Cate-Tech@users.noreply.github.com> - 0.1.0-1
- First package for Fedora
