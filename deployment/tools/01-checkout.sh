#!/usr/bin/env bash
# Fetch one or more tested components without touching an existing worktree.
set -euo pipefail
lock=$(dirname -- "$0")/../versions.lock
if (( $# < 1 )); then
  echo "usage: $0 NEW_DIRECTORY [SSO Portal Compute Usage AI Ayakaleaf Ayakaleaf-toolkit BMC Toolkit]" >&2
  exit 2
fi
dest=$1
shift
if (( $# == 0 )); then set -- SSO Portal Compute Usage AI Ayakaleaf BMC; fi
for repo in "$@"; do
  case "$repo" in
    SSO|Portal|Compute|Usage|AI|Ayakaleaf|Ayakaleaf-toolkit|BMC|Toolkit) ;;
    *) echo "Unknown component: $repo" >&2; exit 2 ;;
  esac
done
mkdir -- "$dest"
for repo in "$@"; do
  rev=$(awk -v r="$repo" '$1==r {print $3}' "$lock")
  [[ "$rev" =~ ^[0-9a-f]{40}$ ]]
  dir="$dest/$repo"
  git init -q -- "$dir"
  git -C "$dir" remote add origin "https://github.com/adm-cube-infra/$repo.git"
  git -C "$dir" fetch -q --depth=1 origin "$rev"
  git -C "$dir" checkout -q --detach FETCH_HEAD
  test "$(git -C "$dir" rev-parse HEAD)" = "$rev"
  if [[ $repo == Toolkit ]]; then test -x "$dir/bin/up"; else test -s "$dir/Deploy.md"; fi
  printf '%s %s\n' "$repo" "$rev"
done
