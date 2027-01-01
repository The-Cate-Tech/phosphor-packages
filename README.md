# Phosphor packages

One command, and the Phosphor apps show up in GNOME Software and in KDE's Discover on Rocky, AlmaLinux and RHEL 10
and on Fedora (64-bit PCs), where you can install them and get their updates.

```
sudo dnf install https://the-cate-tech.github.io/phosphor-packages/phosphor-repo.rpm
```

Then open **Software** on GNOME or **Discover** on KDE and search for **Phosphor**. If it was already open, close it and
open it again; GNOME's keeps running in the background, so run `gnome-software --quit` first. The first time, it can
take a few minutes to fetch the list.

Or install every app at once:

```
sudo dnf install @phosphor
```

The first time, `dnf` shows the signing key and asks whether to trust it. Answer `y` if its fingerprint is the one in
[KEY-FINGERPRINT](KEY-FINGERPRINT).

**The list of apps, with pictures of their icons:** https://the-cate-tech.github.io/phosphor-packages

- **Updates** come with your other updates, in Software or Discover, or with `sudo dnf upgrade`. The apps never check for updates
  themselves. Your system does, and that asks GitHub for the list of packages like any other repository. So that you
  don't wait a day for it, `phosphor-refresh` looks once an hour whether that list has changed (about 3 KB, nothing about
  you, not on metered connections). Off: `systemctl --user mask --now phosphor-refresh.timer`.
- **Go back one version:** `sudo dnf downgrade` and the package name.
- **Stop using it:** `sudo dnf remove phosphor-repo`. The apps stay installed.

## For the maintainer

```
./phosphor-packages setup            once
./phosphor-packages audit FILE.rpm   is this package ready for the store?
./phosphor-packages add phosphor-files
./phosphor-packages rebuild          after changing listings/
./phosphor-packages check
./phosphor-packages refresh
./phosphor-packages watch            a notification with a Publish button when an app has a new release
```

`phosphor-release APP --publish` runs `add` by itself. What a package needs: [STANDARDS.md](STANDARDS.md).
Why it works this way: [DECISIONS.md](DECISIONS.md).
To see an RPM in GNOME Software and KDE Discover before it is published: [tests/store/README.md](tests/store/README.md).
To check every app's entry after publishing: `python3 tests/store/catalogue.py`.

## Only the RPMs

An AppImage or tarball copy hides the RPM's menu entry and never updates. `rpm-only` lists such copies;
`rpm-only --go` moves them into a dated folder in your home. It deletes nothing and leaves your data alone.

## Fedora, EPEL and COPR

Where each app stands, with spec files and the steps: [fedora/README.md](fedora/README.md).

## AI assistance

Written with AI assistance (Claude, by Anthropic). Dennis Godowsky decides what it does and answers for it. Details: [AI-POLICY.md](AI-POLICY.md).

## Licence

This repository's own files are GPL-3.0-or-later, except the store listings in `listings/`, which are CC0-1.0 as each
file says. Every app has its own licence, stated in its package and shown in the store.
