# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Dennis Walter Godowsky
#
# For Fedora and COPR: built from the release's source with Fedora's own Python and Qt,
# nothing carried along. The RPM for RHEL 10 has its own spec, in the app's repository.
%global appid io.github.the_cate_tech.PhosphorBurn

Name:           phosphor-burn
Version:        0.2.0
Release:        1%{?dist}
Summary:        Archive files to Blu-ray and M-DISC
License:        GPL-3.0-or-later
URL:            https://github.com/The-Cate-Tech/phosphor-burn
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
BuildArch:      noarch

BuildRequires:  python3-devel
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib
BuildRequires:  python3dist(pytest)
BuildRequires:  python3dist(packaging)
BuildRequires:  python3-pyside6
BuildRequires:  xorriso
Requires:       python3-pyside6
# 1.20, which Fedora 45 has, fails on long names and unusual file names
Requires:       python3dist(pycdlib) >= 1.23
Requires:       xorriso
Requires:       udisks2
Requires:       util-linux
Requires:       hicolor-icon-theme

%description
Drag files onto the disc, see how much of it they take, and press Burn.
Afterwards Phosphor Burn reads the disc back and checks every file against the
checksum list stored on the disc itself.

It knows which discs can never be erased and asks first, asks the computer to
stay awake while it burns, and remembers which file is on which disc. Data
discs only. No account, no telemetry, no network code.

%prep
%autosetup -p1
# Fedora's python3-pyside6 has no Python metadata to ask for, so it is required by name
sed -i '/"PySide6-Essentials/d' pyproject.toml

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l phosphor_burn
install -Dpm644 data/%{appid}.desktop %{buildroot}%{_datadir}/applications/%{appid}.desktop
install -Dpm644 data/%{appid}.metainfo.xml %{buildroot}%{_metainfodir}/%{appid}.metainfo.xml
install -Dpm644 data/phosphor-burn.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/%{appid}.svg
for s in 48 256; do
    install -Dpm644 data/phosphor-burn-$s.png %{buildroot}%{_datadir}/icons/hicolor/${s}x${s}/apps/%{appid}.png
done

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/%{appid}.desktop
appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/%{appid}.metainfo.xml
QT_QPA_PLATFORM=offscreen %pytest -q tests

%files -f %{pyproject_files}
%license TRADEMARKS.md THIRD-PARTY.md
%doc README.md CHANGELOG.md docs/BUS.md
%{_bindir}/phosphor-burn
%{_datadir}/applications/%{appid}.desktop
%{_metainfodir}/%{appid}.metainfo.xml
%{_datadir}/icons/hicolor/*/apps/%{appid}.*

%changelog
* Fri Jan 01 2027 Dennis Walter Godowsky <328848235+The-Cate-Tech@users.noreply.github.com> - 0.2.0-1
- First package for Fedora
