# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Dennis Walter Godowsky
#
# For Fedora and COPR: built from the release's source against Fedora's own crates,
# nothing vendored. The RPM for RHEL 10 has its own spec, in the app's repository.
%bcond check 1


Name:           phosphor-network
Version:        0.1.2
Release:        1%{?dist}
Summary:        Wi-Fi hotspot that can only leave through your VPN
# The app is GPL-3.0-or-later; the rest is what %%{cargo_license_summary} lists for the
# crates linked into it. LICENSE.dependencies has them one by one.
License:        GPL-3.0-or-later AND MIT AND (MIT OR Apache-2.0) AND (Unlicense OR MIT)
URL:            https://github.com/The-Cate-Tech/phosphor-network
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

ExclusiveArch:  x86_64 aarch64

BuildRequires:  cargo-rpm-macros >= 26
BuildRequires:  pkgconfig(gtk4) >= 4.14
BuildRequires:  pkgconfig(libadwaita-1) >= 1.5
BuildRequires:  desktop-file-utils
Requires:       gtk4 >= 4.14
Requires:       libadwaita >= 1.5
# GTK 4 stops at start without it but never asks for it.
Requires:       libglvnd-gles
Requires:       NetworkManager
Requires:       NetworkManager-wifi
Requires:       wpa_supplicant
# NetworkManager starts it to give hotspot devices their addresses.
Requires:       dnsmasq
Requires:       iw
Requires:       nftables
Requires:       iproute
Requires:       polkit
Requires:       util-linux

%description
Phosphor Network turns your PC's wired connection into a Wi-Fi hotspot whose
traffic can only reach the internet through your VPN. If the VPN drops,
devices lose internet instead of falling back to your real IP address. DNS
goes through the tunnel, IPv6 is closed, and a panic switch cuts everything.
Connected devices are listed with data used and can be blocked with one
click. Works with any Wi-Fi adapter whose driver supports AP mode. No
telemetry; the app makes no network connections of its own.

%prep
%autosetup -p1
rm -f Cargo.lock
%cargo_prep

%generate_buildrequires
%cargo_generate_buildrequires -t

%build
export PHOSPHOR_NETWORK_HELPER=%{_libexecdir}/phosphor-network-helper
%cargo_build -- --workspace
%{cargo_license_summary}
%{cargo_license} > LICENSE.dependencies

%check
%if %{with check}
%cargo_test -- --workspace
%endif

%install
install -Dm755 target/release/phosphor-network %{buildroot}%{_bindir}/phosphor-network
install -Dm755 target/release/phosphor-network-helper %{buildroot}%{_libexecdir}/phosphor-network-helper
install -Dm644 data/io.github.the_cate_tech.PhosphorNetwork.policy %{buildroot}%{_datadir}/polkit-1/actions/io.github.the_cate_tech.PhosphorNetwork.policy
install -Dm644 data/io.github.the_cate_tech.PhosphorNetwork.desktop %{buildroot}%{_datadir}/applications/io.github.the_cate_tech.PhosphorNetwork.desktop
install -Dm644 data/io.github.the_cate_tech.PhosphorNetwork.metainfo.xml %{buildroot}%{_metainfodir}/io.github.the_cate_tech.PhosphorNetwork.metainfo.xml
install -Dm644 data/icons/hicolor/scalable/apps/io.github.the_cate_tech.PhosphorNetwork.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/io.github.the_cate_tech.PhosphorNetwork.svg
for z in 16 24 32 48 64 128 256 512; do
  install -Dm644 data/icons/hicolor/${z}x${z}/apps/io.github.the_cate_tech.PhosphorNetwork.png %{buildroot}%{_datadir}/icons/hicolor/${z}x${z}/apps/io.github.the_cate_tech.PhosphorNetwork.png
done
desktop-file-validate %{buildroot}%{_datadir}/applications/io.github.the_cate_tech.PhosphorNetwork.desktop

# The hotspot and its rules must not outlive the program that controls them
%preun
if [ $1 -eq 0 ]; then
  nmcli connection down id "Phosphor Hotspot" >/dev/null 2>&1 || :
  %{_libexecdir}/phosphor-network-helper clear >/dev/null 2>&1 || :
fi

%files
%license LICENSE LICENSE.dependencies
%doc README.md CHANGELOG.md TRADEMARKS.md docs/*.md
%{_bindir}/phosphor-network
%{_libexecdir}/phosphor-network-helper
%{_datadir}/polkit-1/actions/io.github.the_cate_tech.PhosphorNetwork.policy
%{_datadir}/applications/io.github.the_cate_tech.PhosphorNetwork.desktop
%{_metainfodir}/io.github.the_cate_tech.PhosphorNetwork.metainfo.xml
%{_datadir}/icons/hicolor/*/apps/io.github.the_cate_tech.PhosphorNetwork.*

%changelog
* Fri Jan 01 2027 Dennis Walter Godowsky <328848235+The-Cate-Tech@users.noreply.github.com> - 0.1.2-1
- First package for Fedora
