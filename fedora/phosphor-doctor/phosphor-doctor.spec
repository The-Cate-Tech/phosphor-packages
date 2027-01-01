# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Dennis Walter Godowsky
#
# For Fedora and COPR: built from the release's source against Fedora's own crates,
# nothing vendored. The RPM for RHEL 10 has its own spec, in the app's repository.
%bcond check 1
%global app_id io.github.the_cate_tech.PhosphorDoctor
# The window's libraries are recommended, not required (D16): on a server without a
# desktop, or with a broken one, the terminal program must still install and run.
%global __requires_exclude_from ^%{_libexecdir}/phosphor-doctor-window$

Name:           phosphor-doctor
Version:        0.2.2
Release:        1%{?dist}
Summary:        Finds what is wrong with a PC, explains it, and shows the repair first
# The app is GPL-3.0-or-later; the rest is what %%{cargo_license_summary} lists for the
# crates linked into it. LICENSE.dependencies has them one by one.
License:        GPL-3.0-or-later AND ((MIT OR Apache-2.0) AND Unicode-DFS-2016) AND MIT AND (MIT OR Apache-2.0) AND (Unlicense OR MIT)
URL:            https://github.com/The-Cate-Tech/phosphor-doctor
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
Requires:       findutils
Requires:       iproute
# matchpathcon, getsebool; restorecon, setsebool; ausearch
Requires:       libselinux-utils
Requires:       policycoreutils
Requires:       audit
# dnf config-manager, to switch a broken source off
Requires:       dnf
Requires:       dnf-plugins-core
Recommends:     gtk4 >= 4.14
Recommends:     libadwaita >= 1.5
# GTK stops at start without it and doesn't ask for it.
Recommends:     libglvnd-gles
Recommends:     pciutils
# The internet test
Requires:       curl

%description
Reads what the PC already knows about itself and says in plain English what is
wrong: services, free space, drives, NVIDIA graphics, sound, network, updates,
SELinux, crashes. Every repair is one command, shown and explained before it
runs, and many can be taken back. Has a window and a terminal mode that works
without a desktop and over SSH. No telemetry.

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
install -dm755 %{buildroot}%{_sharedstatedir}/phosphor-doctor

%check
%if %{with check}
%cargo_test -- --workspace
%endif
%{buildroot}%{_bindir}/phosphor-doctor --selftest
desktop-file-validate %{buildroot}%{_datadir}/applications/%{app_id}.desktop
appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/%{app_id}.metainfo.xml

%files
%license LICENSE LICENSE.dependencies THIRD-PARTY.md TRADEMARKS.md
%doc docs/CONNECTOR.md README.md CHANGELOG.md DECISIONS.md PRIVACY.md SECURITY.md
%{_bindir}/phosphor-doctor
%{_libexecdir}/phosphor-doctor-window
%{_libexecdir}/phosphor-doctor-helper
%{_datadir}/polkit-1/actions/%{app_id}.policy
%{_datadir}/applications/%{app_id}.desktop
%{_metainfodir}/%{app_id}.metainfo.xml
# Tells Phosphor Local AI that Doctor is here. The folder is shared by all Phosphor apps.
%dir %{_datadir}/phosphor
%dir %{_datadir}/phosphor/tools
%{_datadir}/phosphor/tools/phosphor-doctor.json
%{_mandir}/man1/phosphor-doctor.1*
%{_datadir}/icons/hicolor/*/apps/%{app_id}.*
%dir %{_sharedstatedir}/phosphor-doctor

%changelog
* Fri Jan 01 2027 Dennis Walter Godowsky <328848235+The-Cate-Tech@users.noreply.github.com> - 0.2.2-1
- First package for Fedora
