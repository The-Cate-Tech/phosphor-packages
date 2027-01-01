# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Dennis Walter Godowsky
# COPR (https://copr.fedorainfracloud.org) runs this to make a source package. In the COPR project, one
# package for each app: type SCM, method "make srpm", clone URL of this repository, and as Spec File
# for example  fedora/phosphor-disk/phosphor-disk.spec
outdir ?= $(CURDIR)
srpm:
	test -n "$(spec)" || { echo "set the Spec File in COPR"; exit 1; }
	dnf -y install rpm-build rpmdevtools cargo-rpm-macros python3-devel
	mkdir -p /tmp/phosphor-sources
	spectool -g -C /tmp/phosphor-sources "$(spec)"
	rpmbuild -bs "$(spec)" --define "_sourcedir /tmp/phosphor-sources" --define "_srcrpmdir $(outdir)"
.PHONY: srpm
