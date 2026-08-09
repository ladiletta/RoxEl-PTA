#!/usr/bin/env zsh
#
# tools/dev.sh — adapter for the `blam` shell function.
#
# Some machines define a `blam` shell function in ~/.zshrc that walks up from
# the current directory looking for `tools/dev.sh` and runs it. That's a
# per-repo dispatcher: one word, and it does the right thing for whichever
# project you happen to be standing in.
#
# This repo's real script lives at the project root as `blam`. This file is
# just the hook that lets the dispatcher find it, so `blam test`, `blam shots`
# and everything else work inside this project with no extra setup.
#
# Not the place to add behavior — edit ../blam instead.
#
set -euo pipefail

SELF="${0:A}"
exec "${SELF:h:h}/blam" "$@"
