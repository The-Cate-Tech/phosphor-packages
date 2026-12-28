# Decisions

- **P1. Plain files on GitHub, no server.** GitHub Pages holds the index (a few kilobytes); the RPMs are
  files on this repository's releases, because Pages and git are no place for 250 MB files. Nothing to
  run, patch or pay for. The cost: if GitHub is down, so are updates.
- **P2. Signed copies.** The app's own release stays as it was published. This repository takes that RPM,
  checks it against the release's SHA256SUMS, signs a copy and offers the copy. So apps released before
  this existed can be added without touching their releases. The signed file has a different checksum.
- **P3. Both the packages and the index are signed,** and `dnf` checks both. Whoever got into the GitHub
  account still could not hand out a changed package or an altered list. They could hold back updates.
- **P4. The key never leaves Dennis's computer and his offline backup.** No GitHub workflow signs anything,
  because the key would then have to be on GitHub. RSA 4096, which every supported system accepts. It
  doesn't expire: an expired key would stop updates for everyone who added the repository.
- **P5. The newest two versions of each app are listed,** so `sudo dnf downgrade` can undo a bad update.
- **P6. One repository for EL10 and Fedora.** The apps ship one RPM for both.
- **P7. People add it by installing a small package, `phosphor-repo`.** It holds the address and the key. One command,
  nothing to edit, removable, and it can be updated like anything else. The key has to be a file on the computer: with a
  web address in `gpgkey`, PackageKit on Rocky 10.3 skips a repository with a signed index and only says so in its log,
  so the apps never appeared in GNOME Software while `dnf` worked (found by testing, 2026-12-23).
- **P8. The index carries a store catalogue** (`appstream` and `appstream-icons`). Without it GNOME Software can update
  the apps but not show them. It is made from each app's own listing. Icons are also offered from the web page, because
  Rocky's PackageKit doesn't unpack the icon archive.
- **P9. The standards block.** A package that breaks [STANDARDS.md](STANDARDS.md) stays out. Dennis asked for every app to
  meet the store guidelines, now and in later releases, and a rule nobody enforces wears off.
- **P10. Descriptions in the store are in English only.** A catalogue needs whole translated descriptions, and Pt's
  inherited ones are partly translated. Names and summaries keep their translations.
- **P11. RPMs on an `rpm-VERSION` branch count when the app has no published RPM.** Pt and Phosphor React were first
  shared that way. Once the app's Releases page has an RPM, that one is used.
- **P12. `@phosphor` installs every app in the repository.** Meant for a new computer.
- **P13. Store listings are CC0-1.0, the rest of this repository GPL-3.0-or-later.** The icons and names on the page are
  the apps' own; each app's TRADEMARKS file covers them.
- **P14. A package that says it replaces an older name takes its place.** Pt's package became `phosphor-terminal` on
  2026-12-23, because "pt-term" is lost among hundreds of results and Dennis wants every app found by searching for
  "phosphor". The old name leaves the index, the store and `@phosphor`; `sudo dnf upgrade` swaps it by itself. Going back
  to a version under the old name means installing that RPM from the app's own release. New apps are called
  `phosphor-SOMETHING` from the start.
- **P15. `audit` enforces the names.** An app whose shown name doesn't start with "Phosphor", or whose package doesn't
  start with `phosphor-`, stays out. Lin2Win becomes Phosphor Lin2Win (`phosphor-lin2win`), Petra Setup becomes Phosphor
  Petra Installer. Names may be 25 characters instead of the guideline's 20, because that last one is 24; above 20 the
  audit only warns.
- **P16. Publishing ends by refreshing the store on this computer.** GNOME Software looks at repositories once a day (and
  not on a metered connection or in power saver), so a new app seemed missing right after a release. `add` and `rebuild`
  now wait until GitHub serves the new index, then run `pkcon refresh force` and `gnome-software --quit`. It can't fail a
  release. Other computers keep Software's daily check: `phosphor-repo` installs no background job, because PackageKit
  can only refresh every repository at once, and hourly downloads on other people's computers aren't ours to decide.
