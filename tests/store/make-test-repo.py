#!/usr/bin/python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Dennis Godowsky
"""Builds a throwaway copy of the Phosphor repository that holds the given RPMs.

It uses the repository tool's own code for the audit, the signing, the store catalogue and the
index, so what a software manager is shown in the test is what it will be shown for real. The
copy is signed with a throwaway key that this script makes, never with the real one.

    make-test-repo.py COPY RPM...

COPY is a copy of this repository WITHOUT its .git folder (the script changes KEY-FINGERPRINT
and docs/ in it, and refuses a real clone). Set these first, as tests/store/README.md shows:

    GNUPGHOME             an empty folder (mode 700) for the throwaway key
    PHOSPHOR_REPO_CACHE   an empty folder
    PHOSPHOR_REPO_SITE    where COPY/docs will be served, e.g. http://127.0.0.1:8765
    PHOSPHOR_REPO_FILES   $PHOSPHOR_REPO_SITE/files
    TEST_SHOTS            optional: an address to use for the store pictures in place of the
                          app's own, for an app whose repo isn't public yet. Put the pictures
                          in COPY/docs/shots and pass $PHOSPHOR_REPO_SITE/shots.
    TEST_APPS             optional: JSON that gives, for an RPM's file name, the repository name its
                          entry in the list carries. Without it that is the package's own name.
                          For an app whose repository was renamed (DECISIONS P28).
"""
import importlib.machinery
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

if len(sys.argv) < 3:
    sys.exit(__doc__)
copy, rpms = Path(sys.argv[1]).resolve(), [Path(p).resolve() for p in sys.argv[2:]]
if (copy / ".git").exists():
    sys.exit(f"{copy} is a real clone. Use a copy without .git: this script writes a throwaway key's name into it.")
for name in ("GNUPGHOME", "PHOSPHOR_REPO_CACHE", "PHOSPHOR_REPO_SITE", "PHOSPHOR_REPO_FILES"):
    if not os.environ.get(name):
        sys.exit(f"{name} isn't set. See the top of this file.")

sys.path.insert(0, str(copy))
loader = importlib.machinery.SourceFileLoader("pp", str(copy / "phosphor-packages"))
pp = importlib.util.module_from_spec(importlib.util.spec_from_loader("pp", loader))
loader.exec_module(pp)


def secret_keys():
    listed = subprocess.run(["gpg", "--batch", "--list-secret-keys", "--with-colons"], capture_output=True, text=True).stdout
    return [l.split(":")[9] for l in listed.splitlines() if l.startswith("fpr:")]


if not secret_keys():
    subprocess.run(["gpg", "--batch", "--pinentry-mode", "loopback", "--passphrase", "", "--quick-generate-key",
                    "Phosphor TEST key (throwaway) <test@invalid>", "rsa3072", "sign", "never"], check=True)
fpr = secret_keys()[0]
(pp.HERE / "KEY-FINGERPRINT").write_text(fpr + "\n")
pp.WEB.mkdir(exist_ok=True)
(pp.WEB / "RPM-GPG-KEY-phosphor").write_bytes(subprocess.run(["gpg", "--batch", "--export", "--armor", fpr], capture_output=True, check=True).stdout)
print("throwaway key:", fpr)

pp.CACHE.mkdir(parents=True, exist_ok=True)
packages, apps = [], json.loads(os.environ.get("TEST_APPS") or "{}")
for rpm in rpms:
    name, version = pp.facts(rpm)
    print(f"\n{rpm.name}: what `phosphor-packages add` would say")
    print("    it may go in" if pp.inspect(rpm) else "    it would stay out until the lines marked fix are dealt with")
    ready = pp.CACHE / rpm.name
    shutil.copy(rpm, ready)
    pp.sign(ready, fpr)
    tag = f"{name}-v{version}"
    served = pp.WEB / "files" / tag      # the index says the file is at FILES/tag/file
    served.mkdir(parents=True, exist_ok=True)
    shutil.copy(ready, served / rpm.name)
    packages.append({"app": apps.get(rpm.name, name), "tag": tag, "file": rpm.name, "sha256": pp.sha256(ready)})

if os.environ.get("TEST_SHOTS"):
    real = pp.listing

    def listing(rpm):
        l, bad, soft = real(rpm)
        for image in l.xml.findall("screenshots/screenshot/image"):
            image.text = os.environ["TEST_SHOTS"] + "/" + image.text.strip().rsplit("/", 1)[-1]
        return l, bad, soft

    pp.listing = listing

pp.build_index(packages, fpr)
print("\nThe test copy is in", pp.WEB, "with these packages:", ", ".join(p["file"] for p in packages))
