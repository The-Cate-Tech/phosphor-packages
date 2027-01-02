# Updates and software managers: the suite's rule

Decided by Dennis Godowsky on 2026-12-30, for every Phosphor app that ships as an RPM. It replaces the dnf-only update
check of 2026-12-25. The targets are the Fedora and RHEL families (Fedora, RHEL, Rocky, Alma, CentOS Stream), on GNOME
and on KDE. Where Fedora's or Red Hat's own rules say something, their rule is ours.

Phosphor Mic 0.2.1 is the reference: `src/ui.rs` (`ask_system`, `update_from_packagekit`, `update_from_dnf`,
`open_software`) and its `docs/DECISIONS.md`, D-43.

## GNOME and KDE count the same

Decided by Dennis Godowsky on 2026-12-31: everything that comes out for the Phosphor suite is made for GNOME **and**
KDE. They are the two desktops that most newcomers meet, and somebody new can't be expected to know that an app was
only tried on the other one. Until then KDE was a target that came second.

1. **Both or neither.** A release, new or updated, waits until it has passed on both. A feature that only one desktop
   has gets its counterpart on the other, or the app says plainly, in its window, what to do there instead. It never
   shows a switch that does nothing.
2. **Listed in both stores:** found by "phosphor" in GNOME Software and in KDE Discover, with its own icon, its
   pictures and the right version.
3. **Works on both desktops:** it starts, opens files, opens other programs, and reads or changes settings. To know
   which desktop is running, ask `XDG_CURRENT_DESKTOP`. That GNOME's settings are installed proves nothing: a PC can
   have both desktops.
4. **Written for both:** instructions name both stores.
5. **Say what was tried.** TESTING names each desktop, and whether it was a real one or a container. "Not tried on
   KDE" is an honest line there, and a reason to wait with the release, not to leave the line out.

There is no separate GNOME or KDE repository to publish to. Both stores read the repositories that the PC has, so the
one Phosphor repository serves both, and `dnf` too. What differs is how each shows it, which is why both are looked at.

**Every app's entry, checked on 2026-12-31** with `tests/store/catalogue.py` against the live repository: all 33 apps
have a name that starts with Phosphor, a summary, a launcher, an icon in the archive that both stores read, and icon
and picture addresses that open.

**Known to work only on GNOME** (found the same day by searching the code of every app for GNOME's settings and
programs; not fixed yet, each goes into that app's next release):

| App | What | On KDE now |
|---|---|---|
| Phosphor Shot 0.1.0 | The Print key opens Shot | Not offered where GNOME isn't installed. With both desktops installed, it changes GNOME's key and says it worked |
| Phosphor Notes 0.1.0 | Super+Alt+N for a new note | The same |
| Phosphor Shield 0.1.0 | Does the screen lock by itself? Does the PC log in without a password? | Says that it can only read GNOME's lock. The login check only reads GDM's file, not SDDM's |

**Open:** Phosphor Petra Installer says that Rocky with GNOME is its only target. Whether it learns KDE or stays the
one named exception is Dennis's decision.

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
2. **Ask PackageKit first:** `pkcon -p get-updates`, with `LC_ALL=C` and no standard input. Updates are listed one
   per line, as `Kind  NAME-VERSION-RELEASE.ARCH (repository)`. Ours is the word that starts with `PACKAGE-` followed
   by a digit; cut the architecture off the end. **Don't believe the exit code by itself** (corrected 2027-01-01): it
   is 0 when the service can't be reached, and 5 both for "no updates" and for a repository it couldn't read. "Newest"
   needs all three: exit code 0 or 5, the line `Status: Finished`, and no message about a failure.
3. **Where that gives no clear answer, ask dnf:** `dnf --assumeno check-update --refresh PACKAGE`, with `LC_ALL=C`,
   the Phosphor repository first and then all enabled ones. **Without `-q`:** it hides the line "Ignoring
   repositories". 100 with our package listed: an update, version in the second column. If the messages say that a
   repository couldn't be read (dnf 4 names it; dnf 5 marks the trouble with `>>>`), say "couldn't check".
   **Never turn a skipped repository into "newest".**
   Both corrections were measured with Phosphor Local AI 0.21.0 on Rocky 10.3 (PackageKit 1.2.8, dnf 4.20) and Fedora
   45 (PackageKit 1.4.1, dnf 5.4). The code to copy, with the recorded answers as its tests, is `update_check.rs` in
   phosphor-disk (Rust) and `updates.py` in phosphor-show (Python). One case stays open: on Fedora, with the
   repository's key file missing, PackageKit says "no updates" and nothing else.
4. **Never** `-y`, never accept a key, never install, never ask for a password just to look, never ask GitHub (it can
   be ahead of the repository).
5. **To install, open the software manager's updates page:** `plasma-discover --mode update` on KDE (when
   `XDG_CURRENT_DESKTOP` contains KDE), `gnome-software --mode=updates` elsewhere, whichever of the two exists. With
   neither, show `sudo dnf upgrade PACKAGE`.

## Every software manager on these systems

"Tested" means with a Phosphor package, by the date given. Everything else is from the projects' own documentation or
general knowledge and is marked so. On Fedora there is one test so far: Phosphor Search 0.1.0 in a Fedora 45
container on 2026-12-31, from a test copy of this repository (see "A first look at Fedora" below). Nothing was tried on
a real Fedora desktop.

| Software manager | Where you meet it | How it gets RPM information | State for Phosphor |
|---|---|---|---|
| GNOME Software | RHEL, Rocky, Alma 10 desktops | PackageKit, which uses dnf's library | Tested on Rocky 10.3: search, page, icon, pictures, updates (2026-12-23 to 12-27) |
| GNOME Software | Fedora Workstation 44 and later | Its own dnf5 plugin, no longer PackageKit ([Fedora discussion](https://discussion.fedoraproject.org/t/about-gnome-softwares-integration-with-packagekit-and-dnf/191528)) | One test, in a container (2026-12-31, Fedora 45, GNOME Software 51.1): found by "phosphor", own icon, pictures, shown as installed. Not on a real desktop. `pkcon` may be missing or stale there, so step 3 answers. A third step that asks the dnf5 daemon is not written yet |
| KDE Discover | Fedora KDE; RHEL family with KDE from EPEL | PackageKit (on Fedora 44 with a dnf5 backend, [Fedora change](https://fedoraproject.org/wiki/Changes/PackageKit-DNF5)), and the shared AppStream catalogue in /var/cache/swcatalog | Tested on Rocky 10.3 with Discover 6.7.5 from the live repository (2026-12-31): search shows 33 Phosphor apps, and Phosphor Image's page has its icon, pictures, version and Install button. Nobody clicked; no real KDE desktop |
| Cockpit (web console, "Software updates") | RHEL family servers | PackageKit | Not tested. It lists package updates by name; needs nothing from us |
| `dnf` in a terminal | everywhere | directly | Tested throughout on Rocky 10.3. Fedora 45's dnf5: one test in a container (2026-12-31): it installed Phosphor Search from a signed test copy of this repository, with the key and signature checks on |
| dnfdragora | some Fedora spins | a dnf service | Not checked |
| COSMIC Store | Fedora COSMIC | believed to be PackageKit plus Flatpak | Not checked |
| Atomic desktops (Silverblue, Kinoite, Bazzite and its Bazaar store), RHEL image mode | Fedora Atomic, bootc systems | Apps come as **Flatpaks**, in practice from Flathub. RPMs are layered only by people who know why | Our repository doesn't reach these people. The route is a Flathub listing; our listings are already written to Flathub's guidelines (STANDARDS.md) |
| Red Hat Satellite, Insights | managed RHEL fleets | Administrators mirror repositories and push updates | Not tested. Needs only what we already are: an ordinary signed dnf repository |

Two things follow from this table:

* **Flathub is the biggest gap.** It is the one catalogue GNOME Software, Discover and the atomic desktops all show.
* **Fedora needs its own builds.** This repository carries builds made on and for RHEL 10. The usual route to Fedora
  builds, and the usual step before official Fedora packaging, is COPR. Not scoped yet. One RHEL 10 build has been
  tried on Fedora as it is (Phosphor Search 0.1.0 on Fedora 45, see below): it installed and its tests passed. That is
  one small app with few libraries, not a promise for the others.

## The rule for being visible (GNOME Software and KDE Discover)

* The listing rules in STANDARDS.md stay as they are; both managers read the same AppStream data.
* Every app's catalogue entry has a **remote** icon (an https address) as well as cached ones, and pictures at https
  addresses on the app's `main` branch.
* **The repository's icon file has to be in the one layout libappstream accepts** (found and fixed 2026-12-30, P22).
  dnf's library hands the file to libappstream, which takes the icon size from the file's name. The repository
  published `...-appstream-icons.tar.gz` with `64x64/` and `128x128/` folders inside; libappstream answered "Unable to
  find valid icon size in icon tarball name", no icon reached /var/cache/swcatalog, and KDE Discover showed a generic
  icon for every Phosphor app. It accepts a gzip'd tar with `icons-64x64` in its name and the PNGs at the top level,
  and dnf's library fetches only the type named exactly `appstream-icons`, so the repository carries one size, 64
  pixels; the 128 pixel icon is the remote one.
  Tested on Rocky 10.3 with this repository's real index of that evening (29 apps), signed, served locally: with the
  old layout 0 icons were installed; with the new one 29, and both KDE Discover 6.7.5 and GNOME Software 47.5 showed
  every app's own icon with no network at all. The nine apps visible in the two windows each showed an icon carrying their own name; the rest were
  counted, not looked at. Not tested then: pictures in Discover (the test had no network), Fedora.
  On 2026-12-31, with Phosphor Search in a test copy of the repository, Discover showed the pictures on Rocky 10.3 and
  on Fedora 45 (the pictures were served from the test machine, because the app's repo wasn't public yet).
  The steps and scripts for this check are in `tests/store/`.
  It takes effect when the index is next built: `git -C ~/Documents/phosphor-packages pull`, then
  `phosphor-packages rebuild`. (Pull first: `rebuild` loads its own code before it pulls.)

## Fedora: on the roadmap

**2027-01-01:** items 2 and 4 have started. Spec files for eleven apps, a COPR recipe and the gap list are in
[fedora/](fedora/README.md). Nothing was submitted, and no real Fedora desktop was used.

Decided by Dennis on 2026-12-30: RHEL and its family stay the main target, because bringing enterprise Linux to
ordinary users is the point of the suite. Fedora comes second and is tested when the hardware for it is set up.

1. **Two Fedora virtual machines** (Workstation and KDE) on the Rocky NAS with the Ryzen 8700G, through KVM and
   Cockpit; the NAS itself stays on Rocky. Each gets a clean snapshot to roll back to.
2. **Fedora builds through COPR**, from the same spec files, for the current Fedora releases and EPEL 10. Not scoped:
   which apps build there as they are, and what the bundled parts (Local AI's Python and Qt, vendored Rust crates) need.
3. **A third step in the update check for Fedora 44 and later**: ask the dnf5 daemon where PackageKit isn't there.
4. **Read Fedora's packaging guidelines against the suite** and write the gap list (item 6 of the checklist below).
5. **Flathub**, for the atomic desktops and for visibility in both stores everywhere.

Until item 1 exists, nothing counts as tested on a real Fedora desktop.

### A first look at Fedora (2026-12-31, a container, one app)

Done by Claude while checking Phosphor Search 0.1.0 for release. A `fedora:45` container, not a desktop: no systemd,
no login session, no screen, an ordinary user for everything that isn't an install. The repository was a test copy
made with this repository's own tool (`tests/store/`), holding that one package, signed with a throwaway key and
served from the same machine.

| What | How it went |
|---|---|
| `dnf install phosphor-search` (dnf5 5.4), index and package signature checks on | installs the RHEL 10 build; asks to import the key once |
| The catalogue and the icon through dnf5's appstream plugin | both arrive in /var/cache/swcatalog, so the icon file's layout (P22) suits dnf5 too |
| GNOME Software 51.1, which uses its dnf5 plugin (there is no PackageKit plugin in the package) | found by "phosphor", own icon, the page with both pictures, "Installed" |
| KDE Discover 6.8.4 | the app's page: icon, version 0.1.0-1.el10, pictures, Launch |
| PackageKit 1.4.1, dnf5 backend: `pkcon search name phosphor` | lists it as installed from "phosphor" |
| The app itself, with Fedora's GTK 4.24, libadwaita 1.10 and WebKitGTK 2.54.5 | its self-test and its 16-check proof pass (the swap check is skipped in a container) |

The same day, a second fresh Fedora 45 container got the **live** repository, the way the web page says:

| What | How it went |
|---|---|
| `sudo dnf install https://the-cate-tech.github.io/phosphor-packages/phosphor-repo.rpm` (version 2) | installs; dnf5 imports the key from the file, accepts the signed index and lists every app |
| Can Fedora 45 meet what every app requires? `dnf install --assumeno 'phosphor-*'`, so nothing was installed | all but one. **Phosphor Read 0.1.2 can't be installed on Fedora 45:** it requires `libqpdf.so.29`, and Fedora 45 has `libqpdf.so.30` (qpdf 12.4). dnf offers Read 0.1.1 in its place. Read needs a Fedora build |

That second table is about requirements only. It doesn't say that any other app starts or works on Fedora. The
`phosphor-refresh` timer in the setup package wasn't looked at there (no login session in a container).

Not looked at: an update from one version to the next, the update check's answer on Fedora (Phosphor Search has no
update button), a second app running, Fedora 44 or 46, an Atomic desktop, a real screen.

## For every change to an app, from now on

Before a change to any Phosphor app is released:

1. **Update check.** If the app has one and it still follows the old dnf-only rule, bring it to the rule above in the
   same release. No release is made only for this.
2. **Looking costs nothing.** Nothing the app does to *look* (updates, status, hardware) asks for a password, accepts
   a key or installs anything.
3. **Both stores, or it doesn't go out.** Check the listing in GNOME Software **and** in KDE Discover (Rocky 10 with `plasma-discover` from
   EPEL is enough): found by "phosphor", own icon, pictures, the right version. `tests/store/README.md` has the steps
   for doing this before the app is published, on a machine without a screen.
4. **Both desktops, or it doesn't go out.** Anything that opens another program (software manager, file manager,
   settings) or touches the desktop's own settings has a KDE answer as well as a GNOME one, and a plain fallback. See
   "GNOME and KDE count the same" above.
5. **Standard repositories only.** Requires from BaseOS and AppStream, as STANDARDS.md says.
6. **Fedora's rules.** The spec and the sources follow Fedora's packaging guidelines where they speak. (A gap list for
   the suite against the current guidelines is to be written; until then this item means: don't add anything a
   distribution would have to patch out, such as a self-updater or a downloaded binary.)
7. **Write it down.** The app's DECISIONS gets an entry that points here, and its TESTING says which software
   managers and desktops were really tried and which weren't.
