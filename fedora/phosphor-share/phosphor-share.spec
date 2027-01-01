# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Dennis Walter Godowsky
#
# For Fedora and COPR: built from the release's source against Fedora's own crates,
# nothing vendored. The RPM for RHEL 10 has its own spec, in the app's repository.
%bcond check 1
%global app_id io.github.the_cate_tech.PhosphorShare
# The window's libraries are recommended, not required (D11): on a server without a
# desktop the terminal program must still install and run.
%global __requires_exclude_from ^%{_libexecdir}/phosphor-share-window$

Name:           phosphor-share
Version:        0.1.0
Release:        1%{?dist}
Summary:        Send files between your own devices, without a cloud
# The app is GPL-3.0-or-later; the rest is what %%{cargo_license_summary} lists for the
# crates linked into it. LICENSE.dependencies has them one by one.
License:        GPL-3.0-or-later AND (Apache-2.0 AND ISC AND (MIT OR Apache-2.0)) AND (Apache-2.0 OR ISC OR MIT) AND BSD-3-Clause AND ISC AND MIT AND (MIT OR Apache-2.0) AND (Unlicense OR MIT)
URL:            https://github.com/The-Cate-Tech/phosphor-share
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildRequires:  cargo-rpm-macros >= 26
BuildRequires:  make
BuildRequires:  pkgconfig(gtk4) >= 4.14
BuildRequires:  pkgconfig(libadwaita-1) >= 1.5
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib

Requires:       hicolor-icon-theme
Recommends:     gtk4 >= 4.14
Recommends:     libadwaita >= 1.5
# GTK stops at start without it and doesn't ask for it.
Recommends:     libglvnd-gles
# "Let other devices reach this PC"
Recommends:     firewalld

%description
Sends files, folders and messages between your own devices over the local
network. No account, no cloud, no server in between. Works with other PCs that
have Phosphor Share, and with phones and PCs that have LocalSend. Other
devices see a nickname, not this computer's name. Nothing arrives without a
yes, except from devices you trust, which prove who they are with a key. Has a
window and a terminal mode. No telemetry.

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
%{buildroot}%{_bindir}/phosphor-share --selftest
desktop-file-validate %{buildroot}%{_datadir}/applications/%{app_id}.desktop
appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/%{app_id}.metainfo.xml

%files
%license LICENSE LICENSE.dependencies THIRD-PARTY.md TRADEMARKS.md
%doc README.md CHANGELOG.md DECISIONS.md PRIVACY.md SECURITY.md
%{_bindir}/phosphor-share
%{_libexecdir}/phosphor-share-window
%{_datadir}/applications/%{app_id}.desktop
%{_metainfodir}/%{app_id}.metainfo.xml
# Tells Phosphor Local AI that Share is here, and how it works. Shared by all Phosphor apps.
%dir %{_datadir}/phosphor
%dir %{_datadir}/phosphor/tools
%dir %{_datadir}/phosphor/guides
%{_datadir}/phosphor/tools/phosphor-share.json
%{_datadir}/phosphor/guides/phosphor-share.md
%{_mandir}/man1/phosphor-share.1*
%{_datadir}/icons/hicolor/*/apps/%{app_id}.*

%changelog
* Fri Jan 01 2027 Dennis Walter Godowsky <328848235+The-Cate-Tech@users.noreply.github.com> - 0.1.0-1
- First package for Fedora
