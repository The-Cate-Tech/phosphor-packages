# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Dennis Walter Godowsky
#
# For Fedora and COPR: built from the release's source against Fedora's own crates,
# nothing vendored. The RPM for RHEL 10 has its own spec, in the app's repository.
%bcond check 1
%global app_id io.github.the_cate_tech.PhosphorDisk
# The window's libraries are recommended, not required (D16): on a server without a
# desktop, or with a broken one, the terminal program must still install and run.
%global __requires_exclude_from ^%{_libexecdir}/phosphor-disk-window$

Name:           phosphor-disk
Version:        0.1.0
Release:        1%{?dist}
Summary:        Drive health in plain English, a space map, and cleanup that asks
# The app is GPL-3.0-or-later; the rest is what %%{cargo_license_summary} lists for the
# crates linked into it. LICENSE.dependencies has them one by one.
License:        GPL-3.0-or-later AND MIT AND (MIT OR Apache-2.0) AND (Unlicense OR MIT)
URL:            https://github.com/The-Cate-Tech/phosphor-disk
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildRequires:  cargo-rpm-macros >= 26
BuildRequires:  make
BuildRequires:  pkgconfig(gtk4) >= 4.14
BuildRequires:  pkgconfig(libadwaita-1) >= 1.5
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib

BuildRequires:  systemd-rpm-macros

Requires:       hicolor-icon-theme
Requires:       polkit
Requires:       smartmontools
Requires:       util-linux
Requires:       dnf
Requires:       systemd
%{?systemd_requires}
Recommends:     gtk4 >= 4.14
Recommends:     libadwaita >= 1.5
# GTK stops at start without it and doesn't ask for it.
Recommends:     libglvnd-gles
# The Trash on other drives
Recommends:     gvfs

%description
Asks every drive how it is and says it in plain English, notices when
something gets worse over time, draws a map of what is using space, and lists
what can be cleaned up. Each cleanup is one command, shown first, and nothing
is deleted until you say yes. Never formats or partitions. Has a window and a
terminal mode that works without a desktop. No telemetry.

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
install -dm755 %{buildroot}%{_sharedstatedir}/phosphor-disk

# Which services start by themselves is decided in Fedora's own presets, not here
rm -rf %{buildroot}%{_presetdir}

%check
%if %{with check}
%cargo_test -- --workspace
%endif
%{buildroot}%{_bindir}/phosphor-disk --selftest
desktop-file-validate %{buildroot}%{_datadir}/applications/%{app_id}.desktop
appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/%{app_id}.metainfo.xml

%post
%systemd_post phosphor-disk-log.timer

%preun
%systemd_preun phosphor-disk-log.timer

%postun
%systemd_postun phosphor-disk-log.timer

%files
%license LICENSE LICENSE.dependencies THIRD-PARTY.md TRADEMARKS.md
%doc README.md CHANGELOG.md DECISIONS.md PRIVACY.md SECURITY.md
%{_bindir}/phosphor-disk
%{_libexecdir}/phosphor-disk-window
%{_libexecdir}/phosphor-disk-helper
%{_unitdir}/phosphor-disk-log.service
%{_unitdir}/phosphor-disk-log.timer
%{_datadir}/polkit-1/actions/%{app_id}.policy
%{_datadir}/applications/%{app_id}.desktop
%{_metainfodir}/%{app_id}.metainfo.xml
# Tells Phosphor Local AI that Disk is here. The folder is shared by all Phosphor apps.
%dir %{_datadir}/phosphor
%dir %{_datadir}/phosphor/tools
%{_datadir}/phosphor/tools/phosphor-disk.json
%{_mandir}/man1/phosphor-disk.1*
%{_datadir}/icons/hicolor/*/apps/%{app_id}.*
%dir %{_sharedstatedir}/phosphor-disk
%ghost %attr(0644,root,root) %{_sharedstatedir}/phosphor-disk/health.jsonl
%ghost %attr(0644,root,root) %{_sharedstatedir}/phosphor-disk/cleaned.jsonl
%ghost %attr(0644,root,root) %{_sharedstatedir}/phosphor-disk/health.lock
%ghost %attr(0644,root,root) %{_sharedstatedir}/phosphor-disk/cleanup.lock

%changelog
* Fri Jan 01 2027 Dennis Walter Godowsky <328848235+The-Cate-Tech@users.noreply.github.com> - 0.1.0-1
- First package for Fedora
