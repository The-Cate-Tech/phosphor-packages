# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Dennis Walter Godowsky
#
# For Fedora and COPR: built from the release's source with Fedora's own Python and Qt,
# nothing carried along. The RPM for RHEL 10 has its own spec, in the app's repository.

Name:           phosphor-lin2win
Version:        0.1.3
Release:        1%{?dist}
Summary:        Create bootable install USBs
License:        GPL-3.0-or-later
URL:            https://github.com/The-Cate-Tech/Lin2Win
Source0:        %{url}/archive/v%{version}/Lin2Win-%{version}.tar.gz
BuildArch:      noarch

BuildRequires:  python3-devel
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib
BuildRequires:  python3dist(pytest)
BuildRequires:  python3dist(packaging)
BuildRequires:  python3dist(pyyaml)
BuildRequires:  python3-pyside6
BuildRequires:  wimlib-utils
Requires:       python3-pyside6
Requires:       udisks2
Requires:       dosfstools
Requires:       wimlib-utils
Requires:       hicolor-icon-theme
Provides:       lin2win = %{version}-%{release}

%description
Phosphor Lin2Win turns a Windows ISO from Microsoft into a bootable UEFI
install USB on Linux, and writes Linux live ISOs too. Windows files are copied
onto FAT32 unchanged; an install.wim over 4 GiB is split into .swm parts, the
method Microsoft documents. Nothing is bypassed or added. Every USB is read
back and checked. Only USB drives are offered, and Lin2Win never runs as root:
udisks2 and polkit do the privileged steps.

%prep
%autosetup -p1 -n Lin2Win-%{version}
# Fedora's python3-pyside6 has no Python metadata to ask for, so it is required by name
sed -i '/"PySide6-Essentials/d' pyproject.toml

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l lin2win
install -Dpm644 data/lin2win.desktop %{buildroot}%{_datadir}/applications/lin2win.desktop
sed -i 's|^Exec=.*|Exec=lin2win|' %{buildroot}%{_datadir}/applications/lin2win.desktop
install -Dpm644 data/lin2win.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/lin2win.svg
for s in 48 128 256 512; do
    install -Dpm644 data/lin2win-$s.png %{buildroot}%{_datadir}/icons/hicolor/${s}x${s}/apps/lin2win.png
done
install -d %{buildroot}%{_metainfodir}
sed 's|io.github.the_cate_tech.Lin2Win.desktop|lin2win.desktop|' \
    data/io.github.the_cate_tech.Lin2Win.metainfo.xml > %{buildroot}%{_metainfodir}/io.github.the_cate_tech.Lin2Win.metainfo.xml

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/lin2win.desktop
appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/io.github.the_cate_tech.Lin2Win.metainfo.xml
QT_QPA_PLATFORM=offscreen %pytest -q tests

%files -f %{pyproject_files}
%license TRADEMARKS.md
%doc README.md CHANGELOG.md
%{_bindir}/lin2win
%{_datadir}/applications/lin2win.desktop
%{_metainfodir}/io.github.the_cate_tech.Lin2Win.metainfo.xml
%{_datadir}/icons/hicolor/*/apps/lin2win.*

%changelog
* Fri Jan 01 2027 Dennis Walter Godowsky <328848235+The-Cate-Tech@users.noreply.github.com> - 0.1.3-1
- First package for Fedora
