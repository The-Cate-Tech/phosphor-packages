#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Dennis Godowsky
"""Is every app in the live repository ready for GNOME Software and KDE Discover?

Both read the same catalogue, so this reads it too: names, summaries, launchers, the icon
archive, and whether every icon's and picture's address opens. It changes nothing.

    python3 tests/store/catalogue.py [ADDRESS]      needs curl, and zstd for some indexes

It can't see how a store draws a page. README.md here has the steps for looking at both.
"""
import concurrent.futures
import gzip
import io
import re
import subprocess
import sys
import tarfile
import xml.etree.ElementTree as ET

BASE = (sys.argv[1] if len(sys.argv) > 1 else "https://the-cate-tech.github.io/phosphor-packages/rpm").rstrip("/") + "/"


def get(url):
    return subprocess.run(["curl", "-fsSL", "-m", "60", url], check=True, capture_output=True).stdout


def unpacked(data):
    if data[:2] == b"\x1f\x8b":
        return gzip.decompress(data)
    if data[:4] == b"\x28\xb5\x2f\xfd":
        return subprocess.run(["zstd", "-dc"], input=data, check=True, capture_output=True).stdout
    return data


def opens(url):
    r = subprocess.run(["curl", "-sSL", "-m", "60", "-r", "0-200", "-o", "/dev/null", "-w", "%{http_code} %{content_type}", url],
                       capture_output=True, text=True).stdout
    return r if not (r.startswith(("200", "206")) and "image" in r) else ""


def main():
    index = get(BASE + "repodata/repomd.xml").decode()
    parts = {m[1]: m[2] for m in re.finditer(r'<data type="([^"]+)">.*?href="([^"]+)"', index, re.S)}
    packages = set(re.findall(r"<name>([^<]+)</name>", unpacked(get(BASE + parts["primary"])).decode()))
    archive = tarfile.open(fileobj=io.BytesIO(get(BASE + parts["appstream-icons"])))
    icons = {n.rsplit("/", 1)[-1] for n in archive.getnames()}
    bad, addresses, listed, ids = {}, [], set(), {}
    for app in ET.fromstring(unpacked(get(BASE + parts["appstream"]))):
        package = app.findtext("pkgname") or app.findtext("id")
        problems = bad.setdefault(package, [])
        if package in listed or app.findtext("id") in ids:
            problems.append(f"listed more than once (app ID {app.findtext('id')}, also under {ids.get(app.findtext('id'), package)})")
        listed.add(package)
        ids.setdefault(app.findtext("id"), package)
        name = next((n.text for n in app.findall("name") if not n.attrib), "")
        remote = [i.text for i in app.findall("icon") if i.get("type") == "remote"]
        pictures = [i.text for i in app.iter("image") if i.get("type") in ("source", None)]
        for wrong, text in [
            (not name.startswith("Phosphor"), f"its name is {name!r}"),
            (not app.findtext("summary"), "no summary"),
            (app.find("launchable") is None, "no launcher"),
            (not any(i.text in icons for i in app.findall("icon") if i.get("type") == "cached"), "its icon isn't in the archive"),
            (not remote, "no icon address"),
            (not pictures, "no pictures"),
        ]:
            if wrong:
                problems.append(text)
        addresses += [(package, u) for u in remote + pictures]
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        for (package, url), answer in zip(addresses, pool.map(lambda a: opens(a[1]), addresses)):
            if answer:
                bad[package].append(f"{url} answers {answer}")
    for package in sorted(packages - listed - {"phosphor-repo"}):
        bad[package] = ["no store entry"]
    for package, problems in sorted(bad.items()):
        print(f"{'FIX ' if problems else 'ok  '} {package}{': ' if problems else ''}{'; '.join(problems)}")
    wrong = sum(map(bool, bad.values()))
    print(f"{len(bad)} apps, {len(addresses)} addresses looked at, {wrong} with something to fix")
    return 1 if wrong or not bad else 0


if __name__ == "__main__":
    sys.exit(main())
