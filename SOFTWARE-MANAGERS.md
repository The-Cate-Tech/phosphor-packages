# Updates and software managers: the suite's rule

Decided by Dennis Godowsky on 2026-12-30, for every Phosphor app that ships as an RPM. It replaces the dnf-only update
check of 2026-12-25. The targets are the Fedora and RHEL families (Fedora, RHEL, Rocky, Alma, CentOS Stream), on GNOME
and on KDE. Where Fedora's or Red Hat's own rules say something, their rule is ours.

Phosphor Mic 0.2.1 is the reference: `src/ui.rs` (`ask_system`, `update_from_packagekit`, `update_from_dnf`,
`open_software`) and its `docs/DECISIONS.md`, D-43.

## Why this exists

An app's "Check for Updates" has to give the same answer as the software manager on that PC, or it is worse than having
no button.

Until now every app ran `dnf -q --assumeno check-update --refresh --disablerepo=* --enablerepo=phosphor PACKAGE` and
read exit code 0 as "you have the newest". On 2026-12-30, on Rocky 10.3, with Phosphor Mic 0.1.1 installed and a
signed test repository offering 0.2.0:

| Who asked | How | Answer |
|---|---|---|
| root | that dnf command | exit 100, "0.2.0-1.el10". Right |
| an ordinary account | that dnf command | exit 0, no update shown. **Wrong** |
| an ordinary account | `pkcon -p get-updates` (PackageKit) | "Available phosphor-mic-0.2.0-1.el10.x86_64 (phosphor)". Right |

The live Phosphor repository gave an ordinary account the same wrong answer. The cause: our repository signs its index
(`repo_gpgcheck=1`), every account has its own dnf cache, the repository's key isn't in that cache, `--assumeno`
declines to add it, and dnf then skips the repository and still exits with 0. Apps are run by ordinary accounts, so
this was the normal case, not a corner.

## What was considered

| Option | Verdict | Why |
|---|---|---|
| Ask the system's package service (PackageKit), dnf as the fallback | **chosen** | It is the service the software managers themselves use, it holds the keys, it needs no password, and it doesn't care which repository the package came from (ours now, EPEL or Fedora later) |
| Keep dnf and let it accept the key (`-y`) | rejected | An app must not accept a signing key for the person. It also keeps the check tied to a repository called `phosphor` |
| Keep dnf as it was | rejected | Wrong answer for ordinary accounts |
| Remove the button, only offer "open the software manager" | kept in reserve | Closest to what distributions expect of packaged apps, but loses the version number in the app, which Dennis wants |

What the chosen option costs: PackageKit answers from its cache, so the answer can be as old as the last refresh (the
`phosphor-repo` package refreshes hourly). The app doesn't force a refresh, because that can ask for a password.

## The rule for the update check

1. **Only when the app runs from the RPM**, and only when the person clicks. The AppImage, the Flatpak and source
   builds update by their own means.
2. **Ask PackageKit first:** `pkcon -p get-updates`, with `LC_ALL=C` and no standard input. Exit code 5: nothing is
   waiting. Exit code 0: updates are listed, one per line, as `Kind  NAME-VERSION-RELEASE.ARCH (repository)`. Ours is
   the word that starts with `PACKAGE-` followed by a digit; cut the architecture off the end.
3. **Where that isn't there or fails, ask dnf:** `dnf -q --assumeno check-update --refresh PACKAGE`, with
   `LC_ALL=C`, across all enabled repositories. 0: newest. 100: an update, version in the second column. If dnf's
   messages contain "GPG" or "Ignoring repositories", it skipped a repository: say "couldn't check from this account".
   **Never turn a skipped repository into "newest".**
4. **Never** `-y`, never accept a key, never install, never ask for a password just to look, never ask GitHub (it can
   be ahead of the repository).
5. **To install, open the software manager's updates page:** `plasma-discover --mode update` on KDE (when
   `XDG_CURRENT_DESKTOP` contains KDE), `gnome-software --mode=updates` elsewhere, whichever of the two exists. With
   neither, show `sudo dnf upgrade PACKAGE`.

## Every software manager on these systems

"Tested" means with a Phosphor package, by the date given. Everything else is from the projects' own documentation or
general knowledge and is marked so. Nothing here was tested on Fedora itself yet.

| Software manager | Where you meet it | How it gets RPM information | State for Phosphor |
|---|---|---|---|
| GNOME Software | RHEL, Rocky, Alma 10 desktops | PackageKit, which uses dnf's library | Tested on Rocky 10.3: search, page, icon, pictures, updates (2026-12-23 to 12-27) |
| GNOME Software | Fedora Workstation 44 and later | Its own dnf5 plugin, no longer PackageKit ([Fedora discussion](https://discussion.fedoraproject.org/t/about-gnome-softwares-integration-with-packagekit-and-dnf/191528)) | **Not tested.** `pkcon` may be missing or stale there, so step 3 answers. A third step that asks the dnf5 daemon is not written yet |
| KDE Discover | Fedora KDE; RHEL family with KDE from EPEL | PackageKit (on Fedora 44 with a dnf5 backend, [Fedora change](https://fedoraproject.org/wiki/Changes/PackageKit-DNF5)), and the shared AppStream catalogue in /var/cache/swcatalog | Tested on Rocky 10.3 with Discover 6.7.5 (2026-12-30): found by name and summary; **generic icon** until the repository's icon file is fixed, see below |
| Cockpit (web console, "Software updates") | RHEL family servers | PackageKit | Not tested. It lists package updates by name; needs nothing from us |
| `dnf` in a terminal | everywhere | directly | Tested throughout on Rocky 10.3. Fedora's dnf5: not tested |
| dnfdragora | some Fedora spins | a dnf service | Not checked |
| COSMIC Store | Fedora COSMIC | believed to be PackageKit plus Flatpak | Not checked |
| Atomic desktops (Silverblue, Kinoite, Bazzite and its Bazaar store), RHEL image mode | Fedora Atomic, bootc systems | Apps come as **Flatpaks**, in practice from Flathub. RPMs are layered only by people who know why | Our repository doesn't reach these people. The route is a Flathub listing; our listings are already written to Flathub's guidelines (STANDARDS.md) |
| Red Hat Satellite, Insights | managed RHEL fleets | Administrators mirror repositories and push updates | Not tested. Needs only what we already are: an ordinary signed dnf repository |

Two things follow from this table:

* **Flathub is the biggest gap.** It is the one catalogue GNOME Software, Discover and the atomic desktops all show.
* **Fedora needs its own builds.** This repository carries builds made on and for RHEL 10. The usual route to Fedora
  builds, and the usual step before official Fedora packaging, is COPR. Not scoped yet.

## The rule for being visible (GNOME Software and KDE Discover)

* The listing rules in STANDARDS.md stay as they are; both managers read the same AppStream data.
* Every app's catalogue entry has a **remote** icon (an https address) as well as cached ones, and pictures at https
  addresses on the app's `main` branch.
* **Open, found 2026-12-30:** the repository publishes its icons as one uncompressed tar with `64x64/` and `128x128/`
  folders. dnf's library hands that file to libappstream, which refuses it ("Can not process files of this type"), so
  no icon reaches /var/cache/swcatalog and Discover shows a generic one. libappstream accepts a gzip'd tar whose name
  contains `icons-64x64` with the PNGs at the top level. A test repository built that way
  (`modifyrepo_c --compress --compress-type=gz --mdtype=appstream-icons appstream-icons-64x64.tar repodata`) put the
  icon in place and Discover showed it. dnf's library fetches only the types named exactly `appstream` and
  `appstream-icons`, so there is room for one size. Still to do: build the index that way in this tool, then check
  GNOME Software (P18's icon step may become unnecessary) and pictures in Discover.

## For every change to an app, from now on

Before a change to any Phosphor app is released:

1. **Update check.** If the app has one and it still follows the old dnf-only rule, bring it to the rule above in the
   same release. No release is made only for this.
2. **Looking costs nothing.** Nothing the app does to *look* (updates, status, hardware) asks for a password, accepts
   a key or installs anything.
3. **Both stores.** Check the listing in GNOME Software **and** in KDE Discover (Rocky 10 with `plasma-discover` from
   EPEL is enough): found by "phosphor", own icon, pictures, the right version.
4. **Both desktops.** Anything that opens another program (software manager, file manager, settings) has a KDE
   answer as well as a GNOME one, and a plain fallback.
5. **Standard repositories only.** Requires from BaseOS and AppStream, as STANDARDS.md says.
6. **Fedora's rules.** The spec and the sources follow Fedora's packaging guidelines where they speak. (A gap list for
   the suite against the current guidelines is to be written; until then this item means: don't add anything a
   distribution would have to patch out, such as a self-updater or a downloaded binary.)
7. **Write it down.** The app's DECISIONS gets an entry that points here, and its TESTING says which software
   managers and desktops were really tried and which weren't.
