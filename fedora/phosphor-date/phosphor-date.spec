# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Dennis Walter Godowsky
#
# For Fedora and COPR. The RPM for RHEL 10 has its own spec, in the app's repository.
Name:           phosphor-date
Version:        0.2.0
Release:        1%{?dist}
Summary:        Private, local calendar and alarm clock
License:        GPL-3.0-or-later AND BSD-3-Clause
URL:            https://github.com/The-Cate-Tech/phosphor-date
Source0:        %{url}/releases/download/v%{version}/%{name}-%{version}.tar.gz
BuildArch:      noarch

BuildRequires:  make
BuildRequires:  python3-devel
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib
# %%check runs the app's own self-test, which loads GTK
BuildRequires:  python3-gobject
BuildRequires:  gtk4
BuildRequires:  libadwaita >= 1.5
BuildRequires:  tzdata
Requires:       python3 >= 3.11
Requires:       python3-gobject
Requires:       gtk4
Requires:       libadwaita >= 1.5
Requires:       gstreamer1-plugins-base
Requires:       gstreamer1-plugins-good
Requires:       hicolor-icon-theme
Requires:       rsms-inter-fonts
BuildRequires:  rsms-inter-fonts
# QR codes for pairing a phone. segno has no Fedora package yet; the copy is unmodified
Provides:       bundled(python3dist(segno)) = 1.6.6
# Only for Phosphor Link; not pulled in by itself
Suggests:       tailscale

%description
Phosphor Date is a calendar and alarm clock that keeps everything on your
computer: no account, no telemetry, no server. Date search narrows as you type
MM/DD/YYYY, alarms ring as urgent notifications, weather is opt-in from a
provider you choose, and Phosphor Link can ring your phone over your own
Tailscale network.

%prep
%autosetup

%build

%install
%make_install PREFIX=%{_prefix} PYTHON=%{__python3}
# %%license below installs these itself
rm -rf %{buildroot}%{_datadir}/licenses/phosphor-date
# Inter comes from Fedora's own font package
for f in Inter-Regular.ttf Inter-SemiBold.ttf; do
    ln -sf %{_datadir}/fonts/rsms-inter-fonts/$f %{buildroot}%{_datadir}/phosphor-date/fonts/$f
done
# starts faster, and nothing is left behind if root runs it
%py_byte_compile %{__python3} %{buildroot}%{_datadir}/phosphor-date

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/io.github.the_cate_tech.PhosphorDate.desktop
appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/io.github.the_cate_tech.PhosphorDate.metainfo.xml
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=%{buildroot}%{_datadir}/phosphor-date HOME=$PWD %{__python3} -m phosphor_date --selftest

%files
%license LICENSE THIRD-PARTY.md TRADEMARKS.md licenses/*
%doc README.md CHANGELOG.md docs/PRIVACY.md docs/LICENSING.md
%{_bindir}/phosphor-date
%{_datadir}/phosphor-date/
%{_datadir}/applications/io.github.the_cate_tech.PhosphorDate.desktop
%{_metainfodir}/io.github.the_cate_tech.PhosphorDate.metainfo.xml
%{_datadir}/icons/hicolor/*/apps/io.github.the_cate_tech.PhosphorDate.*

%changelog
* Wed Dec 23 2026 Dennis Walter Godowsky <328848235+The-Cate-Tech@users.noreply.github.com> - 0.2.0-1
- The event editor opens on RHEL and Rocky 10
- Alarm, Snooze, import and weather fixes; see CHANGELOG.md

* Fri Dec 18 2026 Dennis Walter Godowsky <328848235+The-Cate-Tech@users.noreply.github.com> - 0.1.0-1
- First release
