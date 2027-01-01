# What every Phosphor RPM has to meet

`phosphor-packages audit FILE.rpm` checks all of this. A line marked **fix** keeps the package out of the repository;
a **note** is worth improving. The numbers come from Flathub's quality guidelines, which GNOME Software's pages are
designed around, so the same listing will do for Flathub later.

## It installs

- Everything it requires is in BaseOS or AppStream, which is what a standard Rocky has switched on. Something from CRB
  or EPEL can only be `Recommends`, and the app must say how to get it. (Phosphor Read 0.1.0 required `qpdf`, which is
  in CRB, and could not be installed at all on a standard Rocky.)
- The package is called `phosphor-SOMETHING`, so that a search for "phosphor" shows every app together. A package that gets
  a new name has `Provides:` and `Obsoletes:` for the old one. The app's repository may be renamed with it (P27).
- The published release has a `SHA256SUMS`, and one RPM per package. A second copy without a version in its name is
  ignored.

## The store can show it

The RPM contains `/usr/share/metainfo/<app id>.metainfo.xml`, a desktop file and icons. In the metainfo:

| | |
|---|---|
| Name | starts with **Phosphor**, the desktop file's `Name=` too: "Phosphor React", "Phosphor Lin2Win". Up to 20 characters; 25 is the hard limit |
| Summary | up to 35 characters; starts with a capital; no full stop; no "A" or "The" first; doesn't repeat the name; says what you do with it, not what it's made of |
| Description | present; lists up to 10 lines |
| Pictures | at least one, one marked `default`, each with a caption without a full stop. The app's real window with believable content, on `main` in the app's repository so the address keeps working |
| Brand colours | `light` and `dark`, both clearly coloured, not the same. The suite uses `#8ff0b5` and `#17613c`; Lin2Win `#a9c5ff` and `#24478f` |
| Release notes | an entry **with text** for the version being released |
| Developer | `<developer id="io.github.the_cate_tech"><name>Dennis Godowsky (Cate-Tech)</name></developer>` |
| Links | `homepage` and `bugtracker`, both https |
| Age rating | `<content_rating type="oars-1.1"/>` |
| Launchable | names the desktop file that is really in the package |
| Icon | 256 pixels or more, or an SVG |

One main category in the desktop file. `appstreamcli validate` finds no errors or warnings.

## It behaves with the software manager

The full rule, with the reasons, is in [SOFTWARE-MANAGERS.md](SOFTWARE-MANAGERS.md). In short: an app's update check
asks PackageKit, then dnf; it never accepts a key, installs anything or asks for a password to look; it opens Discover
on KDE and GNOME Software elsewhere; and every release is made for GNOME and KDE alike and waits until it has passed
on both (Dennis, 2026-12-31). `audit` can't check this, so it is on the checklist in that file.

## Licensing

- `project_license` in the metainfo is the app's own licence (GPL-3.0-or-later). The spec's `License:` also names the
  licences of everything bundled or linked in.
- The listing itself (`metadata_license`) is CC0-1.0, because stores copy and combine listings.
- Pictures show only our own app with made-up content: no one else's logos, photos, documents or accounts.

## A listing that was published too thin

Published RPMs are never changed. If one has an incomplete listing, a better one goes in `listings/PACKAGE.metainfo.xml`
here, and the same text goes into the app's repository for its next release. As soon as an RPM's own listing passes, the
file here is ignored and can be deleted.
