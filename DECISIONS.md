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
- **P17. `phosphor-repo` 2 looks for news every hour** (Dennis, 2026-12-27; replaces the end of P16). New versions have to
  appear in GNOME Software by themselves, on every computer that added the repository. A timer of the logged-in user runs
  `phosphor-refresh`: it fetches `repomd.xml` (about 3 KB) and only when that has changed runs `pkcon refresh force`. That
  answers P16's objection: other repositories are read again only when Phosphor published something, not hourly. It asks
  the same server for the same file as dnf's own hourly timer, sends nothing about the person, needs no root, skips metered connections, and
  `systemctl --user mask --now phosphor-refresh.timer` turns it off. Tested on Rocky 10.3 with this repository's real
  indexes: an open Software window showed the update without being restarted.
- **P18. The refresh also puts the icons in place.** GNOME Software on Rocky 10 fetches a web icon only after drawing the
  page and doesn't draw it again, so a new app showed a blue diamond the first time. `phosphor-refresh` saves the icons
  under the names Software looks for (SHA-1 of the address, then the file name). If Software ever changes that, the blue
  diamond is back for one view and nothing else breaks.
- **P19. Publishing is offered, never automatic.** Local AI 0.19.1 waited three days on GitHub because nobody ran `add`.
  `phosphor-packages watch` looks every hour on Dennis's computer and shows a notification with a Publish button. It
  can't go further alone: signing needs the key's passphrase (P4), and that question should follow a click, not appear
  out of nowhere.
- **P20. Every app that isn't for Android goes in here,** each new build of it, with its own icon showing in GNOME Software,
  unless Dennis says otherwise for that app (2026-12-27).
- **P21. One rule for update checks and software managers, in SOFTWARE-MANAGERS.md** (Dennis, 2026-12-30). Apps ask
  PackageKit and fall back to dnf; they never accept a key and never call a skipped repository "newest". Found with
  Phosphor Mic: dnf run by an ordinary account skips this signed repository and still exits with 0. KDE Discover is a
  target next to GNOME Software, and Fedora's and Red Hat's rules are ours. That file has the evidence, the options
  that were turned down, every software manager we know of on these systems, and the checklist for each change.
- **P22. The icon archive is `appstream-icons-64x64.tar.gz`, flat, one size** (2026-12-30). It was
  `appstream-icons.tar.gz` with a folder per size, which libappstream refuses ("Unable to find valid icon size in icon
  tarball name"): no icon reached /var/cache/swcatalog, KDE Discover showed a generic icon for every app, and GNOME
  Software only had icons because of P18's workaround and the remote icon. The size has to be in the file's name, the
  PNGs at the top level, and dnf's library fetches only the one type `appstream-icons`, so there is one size. Tested
  with the real signed index of that day on Rocky 10.3: 0 icons installed before, 29 after, shown by Discover 6.7.5
  and GNOME Software 47.5 without any network. P18's icon step stays for now: it also covers PCs that haven't
  refreshed, and removing it wasn't tested. Details in SOFTWARE-MANAGERS.md.
- **P23. RHEL first, Fedora on the roadmap** (Dennis, 2026-12-30). The list is in SOFTWARE-MANAGERS.md.
- **P24. The store check can be repeated from this repository** (2026-12-31). `tests/store/` builds a throwaway copy
  of the repository around any RPM with the tool's own code and a throwaway key, makes a container "a PC with the
  repository", and takes pictures of GNOME Software and KDE Discover on a virtual display. Made for Phosphor Search
  0.1.0, because SOFTWARE-MANAGERS.md asks for this look before every release and each chat had been working it out
  again. `make-test-repo.py` refuses a real clone, so the throwaway key's name can't land in the real one. The same
  run gave the first Fedora results (Fedora 45, a container); they are in SOFTWARE-MANAGERS.md.
- **P25. GNOME and KDE count the same** (Dennis, 2026-12-31). Everything that comes out for the suite is made for both,
  because they are the two desktops most newcomers meet. A release waits until it has passed on both; before, KDE came
  second. The rule and the three known gaps (Shot, Notes, Shield) are in SOFTWARE-MANAGERS.md. The web page and the
  README now name Discover next to GNOME Software. `tests/store/catalogue.py` checks every app's entry in the live
  repository: names, icons, and that every picture's address opens.
- **P26. Fedora's packages have their own folder, `fedora/`** (2027-01-01). Spec files in Fedora's style for the eleven apps
  that build on Fedora 45 from its own libraries and crates, with nothing vendored; two more in `fedora/waiting/` that need
  something from Fedora first. They are kept here and not in the apps' repositories, because `rpmbuild -ta` needs exactly one
  spec in a source archive. `.copr/Makefile` makes the source packages. `fedora/README.md` has the state of every app and the
  order of the steps, `fedora/REVIEW-REQUESTS.md` the texts. This tool and the `rpm/` index never touch the folder. Written and
  tested by Claude in containers; nothing was submitted.
- **P27. A replaced package name goes by name alone** (2027-01-01). Phosphor Doc-Docs became Phosphor Docs: the package
  is `phosphor-docs`, and for the first time an app's repository was renamed together with its package. P14's rule looked
  for the old name only among versions recorded under the same repository. Those are recorded under the old repository's
  name, so both names would have stayed in the index, the store and `@phosphor`, with one app ID between them. Now a
  package that any newer package says it replaces leaves, whichever repository its entry names. No package in the index
  on that day would be treated differently (checked against the live index: only `lin2win` and `pt-term` are replaced
  names, and both were gone already). The old entry in `packages.json` also carries the repository's new name,
  `phosphor-docs`, so that a copy of this tool from before the change does the same. Tested with
  `tests/store` on Rocky 10.3, with the last RPM under the old name and the first under the new: the tool as it was listed
  both package names, twice in the store under one app ID, twice in `@phosphor` and twice on the web page; with the change
  only `phosphor-docs` is left, and an old package alone stays listed. PackageKit 1.2.8 then updated a PC from the old
  package to the new one, and GNOME Software 47.5 and Discover 6.7.5 each showed one entry. Checked before the push for
  private details (names, addresses, host names, home paths, keys): none in the change.
- **P28. One line of versions per package name** (2027-01-01, the same afternoon). P27 gave the old entry of Phosphor
  Docs the repository's new name and left it at that. Minutes before the rename, 0.1.2 was added under the old
  repository name, so the two versions of one package stood under two repository names. The index builder grouped
  versions by repository and package name together, and at the next `add` (Phosphor Shield, 14:51) the store catalogue
  and the web page listed Phosphor Doc-Docs twice, once from each version. dnf was not affected: the same two RPMs were
  in the index as before. Now versions are grouped by the package's name alone, so what an entry says about its
  repository can't split an app again; both entries carry the new repository name; and `tests/store/catalogue.py`,
  which is run after every publish, reports an app that is listed more than once (it used to fold the two into one and
  say ok). The mistake was Claude's: P27 was tested with one old version, and the case of two versions recorded under
  two repository names wasn't thought of. Tested with `tests/store` on Rocky 10.3: the tool as it was, given the public
  0.1.1 and 0.1.2 recorded as they were, lists the app twice; with the change, once; with 0.1.3 added, only
  `phosphor-docs`. The live list put itself right at 15:13 the same day, when 0.1.3 was added and the old name left
  (P27), so the app was listed twice for 22 minutes and this change needs no rebuild. It is here so that it can't
  happen to the next renamed repository.
