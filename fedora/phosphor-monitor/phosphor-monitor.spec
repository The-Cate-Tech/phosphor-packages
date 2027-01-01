# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Dennis Walter Godowsky
#
# For Fedora and COPR: built from the release's source against Fedora's own crates,
# nothing vendored. The RPM for RHEL 10 has its own spec, in the app's repository.
%bcond check 1
%global app_id io.github.the_cate_tech.PhosphorMonitor
# The window's libraries are recommended, not required (D12): on a server without a
# desktop, or with a broken one, the terminal program must still install and run.
%global __requires_exclude_from ^%{_libexecdir}/phosphor-monitor-window$

Name:           phosphor-monitor
Version:        0.1.1
Release:        1%{?dist}
Summary:        Heat, power, apps and history of your PC, in plain English
# The app is GPL-3.0-or-later; the rest is what %%{cargo_license_summary} lists for the
# crates linked into it. LICENSE.dependencies has them one by one.
License:        GPL-3.0-or-later AND MIT AND (MIT OR Apache-2.0) AND (Unlicense OR MIT)
URL:            https://github.com/The-Cate-Tech/phosphor-monitor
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
Requires:       kmod
# Names of graphics cards
Requires:       hwdata
Requires:       systemd
%{?systemd_requires}
Recommends:     gtk4 >= 4.14
Recommends:     libadwaita >= 1.5
# GTK stops at start without it and doesn't ask for it.
Recommends:     libglvnd-gles
# Temperatures of drives, which this kernel can't read by itself
Recommends:     udisks2

%description
Folds hundreds of processes into the apps you know, sorts every sensor by the
part it belongs to, and says in words whether something is hot, full or slow,
and what sets the speed of a game or a render. Keeps a week of history if you
say yes. Has a window and a terminal mode that works without a desktop.
No telemetry.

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

%check
%if %{with check}
%cargo_test -- --workspace
%endif
%{buildroot}%{_bindir}/phosphor-monitor --selftest
desktop-file-validate %{buildroot}%{_datadir}/applications/%{app_id}.desktop
appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/%{app_id}.metainfo.xml

%post
%systemd_post phosphor-monitor-power.service

%preun
%systemd_preun phosphor-monitor-power.service
%systemd_user_preun phosphor-monitor-record.service
# The driver that "Turn on more sensors" loads goes with the app.
if [ $1 -eq 0 ]; then
    rm -f /etc/modules-load.d/phosphor-monitor.conf
fi

%postun
%systemd_postun_with_restart phosphor-monitor-power.service
%systemd_user_postun_with_restart phosphor-monitor-record.service

%files
%license LICENSE LICENSE.dependencies THIRD-PARTY.md TRADEMARKS.md
%doc README.md CHANGELOG.md DECISIONS.md PRIVACY.md SECURITY.md
%{_bindir}/phosphor-monitor
%{_libexecdir}/phosphor-monitor-window
%{_libexecdir}/phosphor-monitor-helper
%{_unitdir}/phosphor-monitor-power.service
%{_userunitdir}/phosphor-monitor-record.service
%{_datadir}/polkit-1/actions/%{app_id}.policy
%{_datadir}/applications/%{app_id}.desktop
%{_metainfodir}/%{app_id}.metainfo.xml
# Tells Phosphor Local AI that Monitor is here. The folder is shared by all Phosphor apps.
%dir %{_datadir}/phosphor
%dir %{_datadir}/phosphor/tools
%{_datadir}/phosphor/tools/phosphor-monitor.json
%dir %{_datadir}/phosphor/guides
%{_datadir}/phosphor/guides/phosphor-monitor.md
%{_mandir}/man1/phosphor-monitor.1*
%{_datadir}/icons/hicolor/*/apps/%{app_id}.*

%changelog
* Fri Jan 01 2027 Dennis Walter Godowsky <328848235+The-Cate-Tech@users.noreply.github.com> - 0.1.1-1
- First package for Fedora
