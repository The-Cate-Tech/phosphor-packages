# Review requests, ready to paste

For Red Hat Bugzilla, product Fedora, component Package Review. One request for each package. Replace `FAS` with the
Fedora account name and the two addresses with those of the COPR build. File the first one, get sponsored, then the others.

Dennis files these himself, after reading the spec and trying the package: whoever submits answers for it.

## First request: Phosphor Date

**Summary:** `Review Request: phosphor-date - Private, local calendar and alarm clock`

```
Spec URL: https://download.copr.fedorainfracloud.org/results/FAS/phosphor/…/phosphor-date.spec
SRPM URL: https://download.copr.fedorainfracloud.org/results/FAS/phosphor/…/phosphor-date-0.2.0-1.fc45.src.rpm

Description:
Phosphor Date is a calendar and alarm clock that keeps everything on your computer: no account, no telemetry, no server.
Date search narrows as you type MM/DD/YYYY, alarms ring as urgent notifications, weather is opt-in from a provider you
choose, and an Android phone can ring for the alarms you send it, over your own Tailscale network.

Fedora Account System Username: FAS

This is my first package and I need a sponsor. I am the upstream author.

Pure Python with GTK 4 and libadwaita from Fedora, noarch. The Inter font comes from rsms-inter-fonts. One library is
carried: segno 1.6.6 (BSD-3-Clause, unmodified), for the QR code that pairs a phone, because Fedora doesn't have it. The
spec declares it as bundled. If you prefer, I will package segno first. %check runs the program's self-test. Built in COPR: LINK

Two things to say up front:
- The program is written with AI assistance (Claude, by Anthropic), disclosed in AI-POLICY.md and in the commits. I am
  responsible for it.
- Other apps of mine are called phosphor-something too. OpenBMC also uses "phosphor-" for its programs. Nothing in Fedora
  has the name now; if you see a problem, I would like to hear it on this first one.
```

Set the field **Blocks** to `FE-NEEDSPONSOR`. Only on the first request.

## The others

Each uses the same form. Summary line, and what to point out:

| Package | Summary | Point out |
|---|---|---|
| phosphor-terminal | Phosphor Terminal (Pt): run commands and containers | a fork of Ptyxis, with its authors credited; what differs is in docs/DIFFERENCES.md. Installs next to Ptyxis |
| phosphor-lin2win | Create bootable install USBs | never runs as root, udisks2 and polkit do the writing. `python3-pyside6` is required by name because it has no Python metadata |
| phosphor-climb | A game for getting certified, with checked drills (beta) | not made or endorsed by Red Hat; no real exam questions |
| phosphor-convert | Offline file converter: pick what you want, not a format | shows how to add RPM Fusion for codecs. Ask about this first |
| phosphor-monitor | Heat, power, apps and history of your PC, in plain English | its services stay off until turned on |
| phosphor-disk | Drive health in plain English, a space map, and cleanup that asks | a helper that runs as root through polkit, one job for each permission |
| phosphor-share | Send files between your own devices, without a cloud | speaks LocalSend's protocol |
| phosphor-network | Wi-Fi hotspot that can only leave through your VPN | a helper that runs as root through polkit; `%preun` takes the hotspot down |
| phosphor-doctor | Finds what is wrong with a PC, explains it, and shows the repair first | try its repairs on Fedora before filing |
| phosphor-shield | Checks how safe a PC is and says what to do about it | try its advice on Fedora before filing |
| phosphor-local-ai | Chat, talk and draw with offline AI | uses Fedora's llama.cpp and whisper.cpp, downloads no programs. Spec in the `phosphor` repository |

For the Rust apps, add this line to the description:

```
Built from source with cargo-rpm-macros against the crates in Fedora, nothing vendored. The license tag comes from %cargo_license_summary.
```

## Messages for people at Red Hat

Nobody outside Fedora's review can let a package in, so don't ask for that. Useful questions to ask a contact:

- Do you know a packager sponsor who would look at a small GTK 4 package from an upstream author?
- Who looks after GTK 4 and Rust apps in EPEL 10?
- What would make these apps useful on RHEL workstations that isn't there now?
