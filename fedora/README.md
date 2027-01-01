# The suite on Fedora, EPEL, RHEL and RPM Fusion: where each app stands

Written on 2027-01-01. Nothing has been submitted anywhere yet. This folder holds what a submission needs: spec files in
Fedora's own style, a COPR recipe (`../.copr/Makefile`), and the review requests (`REVIEW-REQUESTS.md`).

The packages in the Phosphor repository are another thing. They are built for RHEL 10 and carry what EL 10 doesn't have.
Each app's own `packaging/rpm/` makes those.

## Ready for COPR and for a Fedora review

Built on Fedora 45 from these specs, against Fedora's own libraries and crates. None vendors a crate; Date carries one small Python library. Each app's tests run
in `%check`. Then all installed together on a second, fresh Fedora 45.

| Package | Made with | Notes |
|---|---|---|
| phosphor-date 0.2.0 | Python, GTK 4 | the smallest; the best first review. Carries `segno` (QR codes), which Fedora lacks, and declares it |
| phosphor-terminal 0.2.2 | C, GTK 4, VTE | a fork of Ptyxis. Expect the question why Ptyxis itself doesn't do; README has the answer. Needs release 0.2.2 |
| phosphor-lin2win 0.1.3 | Python, PySide6 | |
| phosphor-climb 0.2.0 | Rust, GTK 4 | |
| phosphor-convert 0.1.1 | Rust, GTK 4 | needs release 0.1.1. See "Other repositories" |
| phosphor-monitor 0.1.1 | Rust, GTK 4 | services stay off until someone turns them on |
| phosphor-disk 0.1.0 | Rust, GTK 4 | needs its tag. The health log timer stays off in Fedora until turned on |
| phosphor-share 0.1.0 | Rust, GTK 4 | needs its tag |
| phosphor-network 0.1.2 | Rust, GTK 4 | |
| phosphor-doctor 0.2.2 | Rust, GTK 4 | needs its tag. Its repairs were written for Rocky and RHEL; on Fedora it only starts, no repair was tried |
| phosphor-shield 0.1.0 | Rust, GTK 4 | needs its tag. The same: written for Rocky and RHEL |
| phosphor-local-ai 0.21.0 | Python, PySide6 | its spec is in the `phosphor` repository, `packaging/fedora/`. Built and tested there, not in this round. Needs release 0.21.0 |
| phosphor-u-desktop 0.1.0 | Python, PySide6 | its spec is in its own repository, `packaging/fedora/`. Built and tested there, not in this round |

**Tested:** x86_64, in containers. Date's window was also opened on a virtual display. The eight with a self-test passed it on the fresh system; Terminal, Lin2Win and
Network answered `--version`. **Not tested:** a real Fedora desktop, GNOME or KDE, clicking anything, other processors,
mock, Koji, COPR itself, Fedora 44 and Rawhide, EPEL 10.

## Waiting on something in Fedora

| Package | What's missing |
|---|---|
| phosphor-burn | `python3-pycdlib` 1.23. Fedora 45 has 1.20, and two of Burn's tests fail on it |
| phosphor-calculator | Fedora's `python3-qtawesome` comes without the Phosphor icon font that the buttons use. The app has to bring its own icons, as SVG |
| phosphor-rewind | a newer `rusqlite` crate than Fedora packages, or Rewind on the older one. It can use Fedora's `restic` instead of carrying one |
| phosphor-drivers | `petra-checks`, a crate from Doctor's repository, has to be packaged or merged in |
| phosphor-files | the `rphonetic` and `glib-unix` crates |
| phosphor-react | the `zocket` crate |
| phosphor-scan, phosphor-shot | the crates `sirocco` and `adler32furious`. Shot also carries libfacedetection |
| phosphor-search | the WebKitGTK crates (`webkit6`, `javascriptcore6`, `soup3`) |
| phosphor-traffic | the eBPF crates (`aya`, `aya-obj`) |
| phosphor-read | the crates `poppler-rs`, `libsecret` and `chacha20poly1305` |
| phosphor-text | the crates `sourceview5`, `libspelling` and two small ones |
| phosphor-notes, phosphor-help | the encryption crates (`age`, `hpke`, `chacha20poly1305`). Help also needs Doctor's and Share's crates |
| phosphor-watch, phosphor-film | both carry a changed GTK plugin for GStreamer; Watch also carries dav1d, Film a GStreamer Editing Services library |

Found by comparing each `Cargo.lock` with the crates in Fedora 45. These packages were not built for Fedora. Fedora allows
vendored crates only as a last resort, so "vendor them" is not the plan.

## A long way off

| Package | Why |
|---|---|
| phosphor-doc-doc, phosphor-sheets, phosphor-show | they carry LibreOffice as a finished program. Fedora builds everything from source. Fedora has LibreOfficeKit, so the way in is to run on the system's engine |
| phosphor-photo | `rawpy` and `lensfunpy` aren't in Fedora, and the RPM carries finished builds |
| phosphor-image | 41 crates are missing, mostly picture decoders |
| phosphor-mic | the `tract` family of crates, which runs its noise filter |
| phosphor-host | 24 crates are missing |
| phosphor-petra-installer | sets up Rocky and RHEL, and adds other repositories. Not a Fedora app |

## The routes

1. **COPR** is the place to start: anyone with a Fedora account can build there, and reviewers expect a build to look at.
2. **Fedora.** A Bugzilla review for each package. A first-time packager also needs a sponsor. The sponsor sponsors the
   person, not the package, so one small, clean package first is better than eleven at once.
3. **EPEL 10** comes after Fedora: a package has to be in Fedora first. Its dependencies must come from RHEL or EPEL. Whether
   EPEL 10 has the crates these apps need was not checked.
4. **RHEL** itself takes no submissions. Red Hat decides what goes in. Being in Fedora and EPEL is how a package gets seen.
5. **RPM Fusion** takes what Fedora can't for legal reasons, such as patented codecs. No Phosphor app is such a case: they
   use the codecs of the system and carry none. Sending them there would be turned down. What helps people there is that
   Film, Watch, React and Convert work with RPM Fusion's packages when those are installed.

## Questions a reviewer will ask

- **Other repositories.** Convert, Film, Watch, Image and Petra Installer show how to add RPM Fusion, or do it when asked. Ask
  Fedora's reviewers how far an app in Fedora may go here before submitting Convert.
- **The name.** OpenBMC uses `phosphor-` for many of its programs (phosphor-networkd, phosphor-host-ipmid). Fedora 45 has no
  package called `phosphor*`, so nothing collides today. Mention it in the first review.
- **AI.** Every app is written with AI assistance and says so: `AI-POLICY.md` in each repository. Fedora asks the person who
  submits to answer for all of it, so read the package before you submit it.
- **Processors.** The specs here don't limit the processor, apart from Network. Only x86_64 was built.

## Steps

1. Make the missing tags: `fedora/tag-releases.sh`.
2. Create a Fedora account and a Red Hat Bugzilla account with the same e-mail address.
3. In COPR, create a project, chroots fedora-45-x86_64 and fedora-rawhide-x86_64. Add each package as the Makefile's first
   lines say.
4. Install from COPR on a real Fedora, GNOME and KDE, and use the app.
5. File the first request from `REVIEW-REQUESTS.md`.
