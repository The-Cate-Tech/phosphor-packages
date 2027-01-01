#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Dennis Walter Godowsky
# Gives each release that has no tag on GitHub its tag, at the commit its RPM was built from.
# Fedora, COPR and anyone else fetch the source by that tag. Needs gh, signed in. Changes nothing
# that exists: a tag that is already there is left as it is.
set -euo pipefail
while read -r repo tag commit; do
    if gh api "repos/The-Cate-Tech/$repo/git/ref/tags/$tag" >/dev/null 2>&1; then
        echo "there  $repo $tag"
    else
        sha=$(gh api "repos/The-Cate-Tech/$repo/commits/$commit" --jq .sha)
        gh api "repos/The-Cate-Tech/$repo/git/refs" -f ref="refs/tags/$tag" -f sha="$sha" >/dev/null
        echo "made   $repo $tag"
    fi
done <<'LIST'
phosphor-disk v0.1.0 904b738
phosphor-doctor v0.2.2 11d137d
phosphor-drivers v0.2.0 214f637
phosphor-help v0.1.0 9685b99
phosphor-host v0.1.0 9e1b21c
phosphor-notes v0.1.0 f086476
phosphor-rewind v0.2.0 c10bad7
phosphor-scan v0.1.1 8b2dc15
phosphor-share v0.1.0 b8c4e91
phosphor-shield v0.1.0 65e5802
phosphor-shot v0.1.0 22ac39d
phosphor-watch v0.2.0 0e2df00
LIST
