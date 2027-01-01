# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Dennis Walter Godowsky
#
# For Fedora and COPR: built from the release's source with Fedora's own Python and Qt,
# nothing carried along. The RPM for RHEL 10 has its own spec, in the app's repository.
%global appid io.github.the_cate_tech.PhosphorCalculator

Name:           phosphor-calculator
Version:        0.2.0
Release:        1%{?dist}
Summary:        Calculator with exact sums, scientific keys and worked steps
License:        GPL-3.0-or-later
URL:            https://github.com/The-Cate-Tech/phosphor-calculator
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
BuildArch:      noarch

BuildRequires:  python3-devel
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib
BuildRequires:  python3dist(pytest)
BuildRequires:  python3-pyside6
Requires:       python3-pyside6
Requires:       hicolor-icon-theme

%description
Phosphor Calculator opens simple and stays simple. Sums are exact: 0.1 + 0.2
is 0.3, and 1/3 times 3 is 1. Each one goes on a history tape. One arrow opens
the scientific keys, and "Solve with steps" writes out the working for
equations, derivatives and integrals, with every line checked before it is
shown. It works fully offline and has no telemetry.

%prep
%autosetup -p1
# Fedora's python3-pyside6 has no Python metadata to ask for, so it is required by name
sed -i '/"PySide6-Essentials/d' pyproject.toml
# Licences of what the RHEL package carries; nothing of it is in this one
rm -rf licenses/python licenses/qt

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l phosphor_calculator phosphor_math
sh scripts/install-data.sh %{buildroot}%{_datadir}

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/%{appid}.desktop
appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/%{appid}.metainfo.xml
QT_QPA_PLATFORM=offscreen %pytest -q

%files -f %{pyproject_files}
%license TRADEMARKS.md
%doc README.md CHANGELOG.md docs/PRIVACY.md
%{_bindir}/phosphor-calculator
%{_datadir}/applications/%{appid}.desktop
%{_metainfodir}/%{appid}.metainfo.xml
%{_datadir}/icons/hicolor/*/apps/%{appid}.*

%changelog
* Fri Jan 01 2027 Dennis Walter Godowsky <328848235+The-Cate-Tech@users.noreply.github.com> - 0.2.0-1
- First package for Fedora
