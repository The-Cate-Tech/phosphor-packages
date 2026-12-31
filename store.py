# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Dennis Godowsky
"""The app store side of the repository: what GNOME Software and KDE Discover show.

A store doesn't look inside an RPM before it is installed. It reads a catalogue in the
repository's index: one entry per app, plus the icons. This file reads each app's own listing
(metainfo, desktop file, icons) out of its RPM, checks it against the store guidelines, and
writes that catalogue.
"""

import colorsys
import datetime
import gzip
import io
import re
import shutil
import subprocess
import tarfile
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ORIGIN = "phosphor"
CACHED = 64   # the one icon size the repository can carry (see catalogue)
FAMILY = "Phosphor"      # the first word of every app's name (P15)
KEEP = re.compile(r"usr/share/(metainfo|appdata|applications)/[^/]+\.(xml|desktop)$|usr/share/icons/hicolor/(\d+x\d+|scalable)/apps/[^/]+$")
CATEGORIES = {"AudioVideo", "Audio", "Video", "Development", "Education", "Game", "Graphics", "Network", "Office", "Science", "Settings", "System", "Utility"}
# What a standard Rocky, Alma or RHEL 10 has switched on. EPEL and CRB are off until someone adds them.
EL_REPOS = "baseos,appstream"


def unpack(rpm, into):
    """The listing files of an RPM. Reads the cpio stream itself, so big packages never touch the disk."""
    into = Path(into)
    p = subprocess.Popen(["rpm2cpio", str(rpm)], stdout=subprocess.PIPE)
    links, f = {}, p.stdout
    while True:
        head = f.read(110)
        if len(head) < 110 or head[:5] != b"07070":
            raise ValueError(f"can't read the contents of {Path(rpm).name}")
        size, nlen, mode = int(head[54:62], 16), int(head[94:102], 16), int(head[14:22], 16)
        name = f.read(nlen + (-(110 + nlen)) % 4)[:nlen - 1].decode()
        if name == "TRAILER!!!":
            break
        name = name.removeprefix("./").lstrip("/")
        want, left, data = bool(KEEP.match(name)), size + (-size) % 4, []
        while left:
            block = f.read(min(left, 1 << 20))
            if not block:
                raise ValueError(f"{Path(rpm).name} is cut short")
            left -= len(block)
            if want:
                data.append(block)
        if want and size:
            data = b"".join(data)[:size]
            if mode & 0o170000 == 0o120000:
                links[name] = data.decode()
                continue
            (into / name).parent.mkdir(parents=True, exist_ok=True)
            (into / name).write_bytes(data)
    while p.stdout.read(1 << 20):
        pass
    p.wait()
    for name, target in links.items():
        real = (into / name).parent / Path(target).name
        if real.is_file():
            shutil.copyfile(real, into / name)


def desktop_entry(path):
    got, section = {}, ""
    for line in Path(path).read_text().splitlines():
        if line.startswith("["):
            section = line
        elif section == "[Desktop Entry]" and "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            got[k.strip()] = v.strip()
    return got


class Listing:
    """One app's store listing: its metainfo, its desktop file and its icons."""

    def __init__(self, files, package, version, override=None):
        files = Path(files)
        self.package, self.version = package, version
        found = sorted(files.glob("usr/share/metainfo/*.xml")) + sorted(files.glob("usr/share/appdata/*.xml"))
        self.source = Path(override) if override else (found[0] if found else None)
        self.xml = ET.parse(self.source).getroot() if self.source else None
        name = self.text("launchable") or ""
        entry = files / "usr/share/applications" / name
        self.launchable, self.desktop = name, desktop_entry(entry) if name and entry.is_file() else None
        icon = (self.desktop or {}).get("Icon", "")
        self.icons, self.svg = {}, None
        for p in files.glob("usr/share/icons/hicolor/*/apps/*"):
            if icon and p.stem == icon:
                if p.suffix == ".png":
                    self.icons[int(p.parts[-3].split("x")[0])] = p
                elif p.suffix == ".svg":
                    self.svg = p

    def text(self, tag):
        e = self.xml.find(tag) if self.xml is not None else None
        return " ".join("".join(e.itertext()).split()) if e is not None else None

    def brand(self):
        return {c.get("scheme_preference"): (c.text or "").strip() for c in self.xml.findall("branding/color[@type='primary']")}


def audit(l):
    """(errors, warnings). Errors keep a package out of the repository. The numbers are Flathub's
    quality guidelines, which are the ones GNOME Software's own look is built around."""
    bad, soft = [], []
    if l.xml is None:
        return ["it has no metainfo file, so stores can't show it"], []
    name, summary = l.text("name") or "", l.text("summary") or ""
    if not name:
        bad.append("no name")
    elif not name.startswith(FAMILY + " "):
        bad.append(f'the name is "{name}"; every app is called "{FAMILY} Something", so one search finds them all')
    elif len(name) > 25:
        bad.append(f"the name is {len(name)} characters; the limit is 25")
    elif len(name) > 20:
        soft.append(f"the name is {len(name)} characters; stores may cut it after 20")
    if not summary:
        bad.append("no summary")
    else:
        if len(summary) > 35:
            bad.append(f"the summary is {len(summary)} characters; the limit is 35")
        if summary.endswith("."):
            bad.append("the summary ends with a full stop")
        if re.match(r"(a|an|the)\s", summary, re.I):
            bad.append("the summary starts with an article (a, an, the)")
        if not summary[0].isupper():
            bad.append("the summary doesn't start with a capital")
        if name and name.lower() in summary.lower():
            bad.append("the summary repeats the name")
        if re.search(r"\b(app|application|tool|client|GTK|Qt|Rust|Python)\b", summary, re.I):
            soft.append("the summary says what it is made of or calls itself an app; say what it does")
    d = l.xml.find("description")
    if d is None or not len(d):
        bad.append("no description")
    elif max([len(x) for x in d if x.tag in ("ul", "ol")], default=0) > 10:
        soft.append("a list in the description has more than 10 lines")
    dev = l.xml.find("developer")
    if dev is None or not dev.get("id") or dev.find("name") is None:
        bad.append("no <developer id=\"…\"><name>")
    for tag, why in (("project_license", "no licence"), ("metadata_license", "no licence for the listing itself"), ("content_rating", "no age rating (OARS)")):
        if l.xml.find(tag) is None:
            bad.append(why)
    urls = {u.get("type"): (u.text or "") for u in l.xml.findall("url")}
    for kind in ("homepage", "bugtracker"):
        if not urls.get(kind, "").startswith("https://"):
            bad.append(f"no https {kind} link")
    shots = l.xml.findall("screenshots/screenshot")
    if not shots:
        bad.append("no pictures")
    elif not any(s.get("type") == "default" for s in shots):
        bad.append("no picture is marked as the default")
    for s in shots:
        cap, img = s.find("caption"), s.find("image")
        if img is None or not (img.text or "").strip().startswith("https://"):
            bad.append("a picture has no https address")
        if cap is None or not (cap.text or "").strip():
            bad.append("a picture has no caption")
        elif cap.text.strip().endswith("."):
            soft.append(f"a caption ends with a full stop: {cap.text.strip()}")
    colors = l.brand()
    for scheme in ("light", "dark"):
        c = colors.get(scheme, "")
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", c):
            bad.append(f"no brand colour for the {scheme} style")
            continue
        _, light, sat = colorsys.rgb_to_hls(*(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)))
        if sat < .2 or not .1 < light < .95:
            bad.append(f"the {scheme} brand colour {c} is nearly black, white or grey")
    if colors.get("light") and colors.get("light") == colors.get("dark"):
        bad.append("the two brand colours are the same")
    releases = {r.get("version"): r for r in l.xml.findall("releases/release")}
    if l.version not in releases:
        bad.append(f"no release entry for {l.version}")
    elif releases[l.version].find("description") is None:
        bad.append(f"no release notes for {l.version}")
    if not l.launchable:
        bad.append("no <launchable>")
    elif l.desktop is None:
        bad.append(f"the listing starts {l.launchable}, which isn't in the package")
    else:
        main = [c for c in l.desktop.get("Categories", "").split(";") if c in CATEGORIES]
        if "AudioVideo" in main:        # Audio and Video only ever come with it
            main = [c for c in main if c not in ("Audio", "Video")]
        if not main:
            bad.append("the desktop file has no main category")
        elif len(main) > 1:
            soft.append(f"the desktop file has {len(main)} main categories ({', '.join(main)}); it shows up in each")
        if not l.svg and max(l.icons, default=0) < 256:
            bad.append("no icon of 256 pixels or more")
    if l.launchable and l.xml.find("id") is not None and l.launchable.removesuffix(".desktop") != l.text("id"):
        soft.append(f"the desktop file {l.launchable} isn't named after the app ID")
    if shutil.which("appstreamcli"):
        r = subprocess.run(["appstreamcli", "validate", "--no-net", "--explain", str(l.source)], capture_output=True, text=True)
        for line in r.stdout.splitlines():
            if re.match(r"\s*[EW]:", line):
                bad.append("appstreamcli: " + line.strip())
    return bad, soft


def missing_on_el10(rpm):
    """What a standard Rocky/RHEL 10 can't provide for this package. None if this computer can't tell."""
    try:
        if not re.search(r'PLATFORM_ID="platform:el10"', Path("/etc/os-release").read_text()):
            return None
    except OSError:
        return None

    def ask(*args):
        return subprocess.run(args, capture_output=True, text=True)
    needs = sorted({n for n in ask("rpm", "-qp", "--requires", str(rpm)).stdout.splitlines() if n and not n.startswith(("rpmlib(", "/bin/", "/usr/bin/", "config("))})
    own = {p.split(" = ")[0] for p in ask("rpm", "-qp", "--provides", str(rpm)).stdout.splitlines()}
    gone = []
    for n in needs:
        if re.split(r" [<>=]", n)[0] in own:
            continue
        r = ask("dnf", "-q", "repoquery", "--disablerepo=*", f"--enablerepo={EL_REPOS}", "--whatprovides", n)
        if r.returncode:
            return None
        if not r.stdout.strip():
            gone.append(n)
    return gone


# ---- the catalogue --------------------------------------------------------------------


def png(listing, size, to):
    if size in listing.icons:
        shutil.copyfile(listing.icons[size], to)
        return True
    source = listing.svg or (listing.icons[max(listing.icons)] if listing.icons else None)
    if not source:
        return False
    try:
        import gi
        gi.require_version("GdkPixbuf", "2.0")
        from gi.repository import GdkPixbuf
        GdkPixbuf.Pixbuf.new_from_file_at_size(str(source), size, size).savev(str(to), "png", [], [])
        return True
    except Exception:       # no pixbuf loader for this file: the other size still shows
        return False


def component(l, icon_dir, site):
    c = ET.fromstring(ET.tostring(l.xml))
    c.set("type", "desktop-application")
    for tag in ("pkgname", "icon", "categories", "keywords", "metadata_license", "developer_name", "translation"):
        for e in c.findall(tag):
            c.remove(e)
    # A catalogue wants whole translated descriptions, not translated paragraphs side by side.
    # Partly translated ones would show gaps, so descriptions are in English here.
    lang = "{http://www.w3.org/XML/1998/namespace}lang"
    for d in c.iter("description"):
        for box in list(d.iter()):
            for e in [e for e in box if e.get(lang)]:
                box.remove(e)
    pkg = ET.Element("pkgname")
    pkg.text = l.package
    c.insert(1, pkg)
    ident = l.text("id")
    folder = icon_dir / f"{CACHED}x{CACHED}"
    folder.mkdir(parents=True, exist_ok=True)
    if png(l, CACHED, folder / f"{ident}.png"):
        ET.SubElement(c, "icon", type="cached", width=str(CACHED), height=str(CACHED)).text = f"{ident}.png"
    # A second source for the icon, and the larger size: the web page's copy.
    ET.SubElement(c, "icon", type="remote", width="128", height="128").text = f"{site}/icons/{l.package}.png"
    for tag, one, key in (("categories", "category", "Categories"), ("keywords", "keyword", "Keywords")):
        values = [v for v in (l.desktop or {}).get(key, "").split(";") if v and v not in ("GTK", "GNOME", "Qt", "Core")]
        if tag == "keywords" and not any(v.lower() == ORIGIN for v in values):
            values.append(ORIGIN)       # so one search finds the whole suite
        if values:
            box = ET.SubElement(c, tag)
            for v in values:
                ET.SubElement(box, one).text = v
    for r in c.findall("releases/release"):
        if r.get("date"):
            day = datetime.datetime.fromisoformat(r.attrib.pop("date")).replace(tzinfo=datetime.timezone.utc)
            r.set("timestamp", str(int(day.timestamp())))
    return c


def catalogue(listings, into, site):
    """Writes appstream.xml.gz and appstream-icons-64x64.tar.gz into the repodata folder.

    The icon archive has to be exactly this (P22): gzip'd, "icons-64x64" in its name, the PNGs
    at the top level. dnf's library hands the file to libappstream, which takes the size from
    the name and refuses anything else, and then no icon reaches /var/cache/swcatalog, where
    KDE Discover and GNOME Software look. One archive means one size: dnf's library fetches only
    the type named `appstream-icons`. The 128 pixel icon comes from the web page."""
    root = ET.Element("components", version="1.0", origin=ORIGIN)
    with tempfile.TemporaryDirectory() as d:
        icons = Path(d)
        for l in listings:
            root.append(component(l, icons, site))
        ET.indent(root, " ")
        xml = Path(into) / "appstream.xml.gz"
        xml.write_bytes(gzip.compress(b'<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="utf-8"), mtime=0))
        tar = Path(into) / f"appstream-icons-{CACHED}x{CACHED}.tar.gz"
        raw = io.BytesIO()
        with tarfile.open(fileobj=raw, mode="w") as t:
            for p in sorted((icons / f"{CACHED}x{CACHED}").glob("*.png")):
                info = tarfile.TarInfo(p.name)
                info.size, info.mode = p.stat().st_size, 0o644
                t.addfile(info, io.BytesIO(p.read_bytes()))
        tar.write_bytes(gzip.compress(raw.getvalue(), mtime=0))
    return xml, tar


def group(names):
    """The package group behind `sudo dnf install @phosphor`: every app at once."""
    rows = "".join(f'      <packagereq type="mandatory">{n}</packagereq>\n' for n in names)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE comps PUBLIC "-//Red Hat, Inc.//DTD Comps info//EN" "comps.dtd">
<comps>
  <group>
    <id>phosphor</id>
    <name>Phosphor apps</name>
    <description>Every Phosphor app by Cate-Tech</description>
    <default>false</default>
    <uservisible>true</uservisible>
    <packagelist>
{rows}    </packagelist>
  </group>
</comps>
"""
