# The store check: see an RPM in GNOME Software and KDE Discover before it is published

SOFTWARE-MANAGERS.md asks for this before every release (item 3 of its checklist). These three scripts make it a
short job, on a machine without a screen. First used for Phosphor Search 0.1.0 on 2026-12-31, on Rocky Linux 10.3 and
on Fedora 45, each in a container.

What it shows: the listing is found, with the app's own icon, its pictures and the right version, and the package
installs through the software manager's own service with the signature checks on.

What it can't show: a real desktop, a real person clicking, the live repository, an update from one version to the
next (give it two RPMs of the same app for that), and the pictures at their real addresses when `TEST_SHOTS` is used.

After publishing, `python3 tests/store/catalogue.py` checks the entries of every app in the live repository, without a
store: names, icons, and that every picture's address opens.

## How it works

`make-test-repo.py` builds a copy of this repository that holds only the RPMs you give it, with the repository
tool's own code: the audit, the signing, the catalogue and the index are the real ones. It signs with a throwaway key
that it makes. `pc-setup.sh` serves that copy and installs the same `.repo` file and key the `phosphor-repo` package
installs; only the address differs. `shot.sh` runs a window on a virtual display and takes a picture.

**Only in a throwaway container or virtual machine.** `pc-setup.sh` replaces the repository's `.repo` file and key.

## On Rocky Linux 10

A `rockylinux/rockylinux:10` container started with `--privileged`, as root. EPEL and CRB are needed for KDE Discover.

```bash
dnf -y install epel-release dnf-plugins-core && dnf config-manager --set-enabled crb
dnf -y install gnome-software PackageKit plasma-discover appstream python3-createrepo_c rpm-sign gnupg2 \
    mutter dbus-daemon dbus-x11 xwayland-run xorg-x11-server-Xwayland ImageMagick polkit sudo procps-ng \
    adwaita-icon-theme breeze-icon-theme
```

Make the copy and the test repository (here in `/t`; the RPM is `/t/app.rpm`):

```bash
git clone --depth 1 https://github.com/The-Cate-Tech/phosphor-packages /t/pp && rm -rf /t/pp/.git
mkdir -m 700 /t/gnupg
export GNUPGHOME=/t/gnupg PHOSPHOR_REPO_CACHE=/t/cache
export PHOSPHOR_REPO_SITE=http://127.0.0.1:8765 PHOSPHOR_REPO_FILES=http://127.0.0.1:8765/files
python3 /t/pp/tests/store/make-test-repo.py /t/pp /t/app.rpm
bash /t/pp/tests/store/pc-setup.sh /t/pp
```

For an app whose repo isn't public yet, its pictures don't open and `phosphor-packages add` would refuse it. To see
the listing anyway, copy the pictures to `/t/pp/docs/shots/` and set `TEST_SHOTS=http://127.0.0.1:8765/shots` before
`make-test-repo.py`.

Ask the package service, then look at both windows (ID is the app's ID, such as
`io.github.the_cate_tech.PhosphorSearch`):

```bash
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY
LC_ALL=C pkcon -p refresh force
LC_ALL=C pkcon -p search name phosphor
mkdir -m 777 /t/shots && cd /tmp
sudo -u tester -H /t/pp/tests/store/shot.sh /t/shots/gnome-search.png 45 gnome-software --search=phosphor
sudo -u tester -H /t/pp/tests/store/shot.sh /t/shots/gnome-page.png 55 gnome-software --details=ID
sudo -u tester -H /t/pp/tests/store/shot.sh /t/shots/kde-search.png 60 plasma-discover --search phosphor
sudo -u tester -H /t/pp/tests/store/shot.sh /t/shots/kde-page.png 60 plasma-discover --application appstream://ID
```

Install through the service and look again:

```bash
LC_ALL=C pkcon -y -p install PACKAGE
sudo -u tester -H /t/pp/tests/store/shot.sh /t/shots/gnome-installed.png 50 gnome-software --mode=installed
```

## On Fedora

A `fedora:45` container, the same way. Fedora's GNOME Software asks the dnf5 service, not PackageKit, and
`pc-setup.sh` starts both.

```bash
dnf -y install gnome-software plasma-discover PackageKit appstream xwayland-run xorg-x11-server-Xwayland \
    ImageMagick mutter polkit dbus-daemon dbus-x11 sudo procps-ng adwaita-icon-theme breeze-icon-theme
```

Build the test repository on Rocky (the tool needs EL10 for one of its checks) and serve the same folder to the
Fedora container, or copy it over; then `pc-setup.sh`, the `pkcon` lines and the pictures as above. Before the
pictures, `dnf --setopt=optional_metadata_types=appstream makecache --refresh` brings the catalogue and the icon in
the way Fedora's GNOME Software does.

## What went wrong the first time, so it doesn't again

- Rocky and RHEL 10 have no Xvfb. `xwfb-run` from `xwayland-run` replaces it, and wants the display's size as
  `-s "\\-geometry" -s 1280x900`.
- With a proxy in the environment, `pkcon` fails with "The proxy could not be set". Unset it for `pkcon` and the
  windows; the services keep it.
- `plasma-discover --application` wants `appstream://ID`. With the bare ID it says the app isn't in any repository,
  which looks like a broken listing and isn't.
- On Fedora, GNOME Software waits half a minute for each desktop portal that isn't there. `shot.sh` sets
  `GDK_DEBUG=no-portals`.
- Discover says "Discover is Offline" in a container without NetworkManager. The page behind it is right.
- Discover's button reads "Install from Rocky Linux" for a package from any dnf repository. That is its name for the
  package service, not something a repository sets.
- In a test network that only lets https out, Fedora's `fedora-cisco-openh264` repository (plain http) stops every
  install. Add `--disablerepo=fedora-cisco-openh264`.
- Never `pkill -f` with words that are also on your own command line.

## A package that gets a new name

Give `make-test-repo.py` the last RPM under the old name and the first under the new one. The copy must list only the new
name: in the line it prints at the end the old file is still named (it is kept for going back), but
`docs/rpm/repodata/*-primary.xml.gz`, the catalogue and `comps.xml` hold the new name alone. Then install the old RPM by
hand on the test PC (`dnf -y install ./old.rpm`), refresh, and let the service update it:

```bash
LC_ALL=C pkcon -p refresh force
LC_ALL=C pkcon -p get-updates
LC_ALL=C pkcon -y -p update
rpm -q OLD-NAME NEW-NAME
```

First used for Phosphor Docs 0.1.3 (`phosphor-doc-doc` to `phosphor-docs`, 2027-01-01).

If the app's repository was renamed too, try it once more with two versions of the old package whose entries carry
two repository names, as the real list may (P28). `TEST_APPS` sets that, and the catalogue must still hold the app once:

```bash
export TEST_APPS='{"old-1.0-1.el10.x86_64.rpm": "new-repo", "old-1.1-1.el10.x86_64.rpm": "old-repo"}'
```

An RPM taken from the live repository carries the real key's signature; take it off the copy first
(`rpmsign --delsign COPY.rpm`), or the test's own signing stops.
