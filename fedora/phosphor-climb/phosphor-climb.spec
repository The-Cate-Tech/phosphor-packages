# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Dennis Walter Godowsky
#
# For Fedora and COPR: built from the release's source against Fedora's own crates,
# nothing vendored. The RPM for RHEL 10 has its own spec, in the app's repository.
%bcond check 1
%global app_id io.github.the_cate_tech.PhosphorClimb

Name:           phosphor-climb
Version:        0.2.0
Release:        1%{?dist}
Summary:        A game for getting certified, with checked drills (beta)
# The app is GPL-3.0-or-later; the rest is what %%{cargo_license_summary} lists for the
# crates linked into it. LICENSE.dependencies has them one by one.
License:        GPL-3.0-or-later AND MIT AND (MIT OR Apache-2.0) AND (Unlicense OR MIT)
URL:            https://github.com/The-Cate-Tech/phosphor-climb
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildRequires:  cargo-rpm-macros >= 26
BuildRequires:  make
BuildRequires:  pkgconfig(gtk4) >= 4.14
BuildRequires:  pkgconfig(libadwaita-1) >= 1.5
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib

Requires:       hicolor-icon-theme
Requires:       gtk4 >= 4.14
Requires:       libadwaita >= 1.5
# GTK stops at start without it and doesn't ask for it.
Requires:       libglvnd-gles
# Drills are checked over SSH.
Requires:       openssh-clients
Recommends:     phosphor-date
# The coach can start a model file with its llama-server.
Suggests:       phosphor-local-ai

%description
A beta. Red Hat's certifications as a mountain, from a first terminal to Red
Hat Certified Architect. Steps earn XP, ranks and badges, flash rounds take a
minute, three quests wait every day, weekly streaks forgive a missed week, and
you set the rewards. Drills are checked on a practice VM over SSH, and boss
fights are timed mock exams. Due dates go to Phosphor Date. A model on your
own PC can coach you, if you switch that on. Your own steps and add-on packs
make room for other goals. No account, no telemetry. Not affiliated with Red
Hat.

%prep
%autosetup -p1
rm -f Cargo.lock
%cargo_prep

%generate_buildrequires
%cargo_generate_buildrequires -t

%build
%cargo_build
%{cargo_license_summary}
%{cargo_license} > LICENSE.dependencies

%install
%make_install PREFIX=%{_prefix}

%check
%if %{with check}
%cargo_test
%endif
%{buildroot}%{_bindir}/phosphor-climb --selftest
desktop-file-validate %{buildroot}%{_datadir}/applications/%{app_id}.desktop
appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/%{app_id}.metainfo.xml

%files
%license LICENSE LICENSE.dependencies THIRD-PARTY.md TRADEMARKS.md
%doc README.md BETA.md CHANGELOG.md DECISIONS.md PRIVACY.md docs/PACKS.md
%{_bindir}/phosphor-climb
%{_datadir}/applications/%{app_id}.desktop
%{_metainfodir}/%{app_id}.metainfo.xml
%dir %{_datadir}/phosphor
%dir %{_datadir}/phosphor/tools
%dir %{_datadir}/phosphor/guides
%{_datadir}/phosphor/tools/phosphor-climb.json
%{_datadir}/phosphor/guides/phosphor-climb.md
%{_datadir}/icons/hicolor/*/apps/%{app_id}.*

%changelog
* Fri Jan 01 2027 Dennis Walter Godowsky <328848235+The-Cate-Tech@users.noreply.github.com> - 0.2.0-1
- First package for Fedora
