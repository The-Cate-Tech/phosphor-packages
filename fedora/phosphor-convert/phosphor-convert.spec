# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Dennis Walter Godowsky
#
# For Fedora and COPR: built from the release's source against Fedora's own crates,
# nothing vendored. The RPM for RHEL 10 has its own spec, in the app's repository.
%bcond check 1
%global app_id io.github.the_cate_tech.PhosphorConvert

Name:           phosphor-convert
Version:        0.1.1
Release:        1%{?dist}
Summary:        Offline file converter: pick what you want, not a format
# The app is GPL-3.0-or-later; the rest is what %%{cargo_license_summary} lists for the
# crates linked into it. LICENSE.dependencies has them one by one.
License:        GPL-3.0-or-later AND MIT AND (MIT OR Apache-2.0) AND (Unlicense OR MIT)
URL:            https://github.com/The-Cate-Tech/phosphor-convert
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildRequires:  cargo-rpm-macros >= 26
BuildRequires:  make
BuildRequires:  pkgconfig(gtk4) >= 4.14
BuildRequires:  pkgconfig(libadwaita-1) >= 1.5
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib

Requires:       gtk4 >= 4.14
Requires:       libadwaita >= 1.5
Requires:       hicolor-icon-theme
# Every engine is optional; Convert shows what each one unlocks.
Recommends:     (ffmpeg-free or ffmpeg)
Recommends:     ImageMagick
Recommends:     pandoc
Recommends:     libheif-tools
Suggests:       flatpak

%description
Phosphor Convert turns videos, audio, pictures and documents into what you need
without uploading anything: smaller for email or Discord, plays on any phone,
make it a PDF, pull the audio out, iPhone photos to JPG and more. It runs
FFmpeg, ImageMagick, Pandoc, LibreOffice and libheif from your own system and
shows every command it runs. No telemetry, no network code.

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
# %%license below installs these itself
rm -rf %{buildroot}%{_datadir}/licenses/phosphor-convert

%check
%if %{with check}
%cargo_test
%endif
desktop-file-validate %{buildroot}%{_datadir}/applications/%{app_id}.desktop
appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/%{app_id}.metainfo.xml

%files
%license LICENSE LICENSE.dependencies THIRD-PARTY.md TRADEMARKS.md
%doc README.md CHANGELOG.md docs/DECISIONS.md docs/LICENSING.md
%{_bindir}/phosphor-convert
%{_datadir}/applications/%{app_id}.desktop
%{_metainfodir}/%{app_id}.metainfo.xml
%{_datadir}/icons/hicolor/*/apps/%{app_id}.*

%changelog
* Fri Jan 01 2027 Dennis Walter Godowsky <328848235+The-Cate-Tech@users.noreply.github.com> - 0.1.1-1
- First package for Fedora
